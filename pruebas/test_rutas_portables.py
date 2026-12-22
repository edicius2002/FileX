"""Planificación portable y contraste del PCM cuando hay FFmpeg disponible."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from filex import motores, perfiles
from filex.certificacion import _fuente_ffmpeg
from filex.confinamiento import _EntradaConfinada
from filex.grafo import NOMINAL, REAL, Arista, Grafo
from filex.invocacion import Resultado
from filex.motor_contenedor import LibreOfficeEnContenedor
from filex.motores import FFmpeg
from filex.nucleo import FileX


class Calidad(unittest.TestCase):
    def test_extraer_audio_selecciona_la_pista_que_lee_el_verificador(self):
        m = FFmpeg()
        for ext in m._AUDIO:
            with self.subTest(ext=ext):
                argv = m.orden("entrada.mp4", "salida." + ext, {})
                self.assertEqual(argv[argv.index("-map") + 1], "0:a:0")

    def test_el_gif_animado_no_sirve_como_puente_a_una_secuencia(self):
        g = Grafo(FFmpeg()._aristas() + motores.ImageMagick()._aristas())
        for o in FFmpeg._VIDEO:
            self.assertIn("gif", g.alcanzables(o))
            self.assertIn("webp", g.alcanzables(o))
            for d in ("png", "bmp"):
                self.assertNotIn(d, g.alcanzables(o))
                self.assertFalse(g.camino(o, d).hay)
                self.assertIn("fotograma", g.camino(o, d).motivo)
                self.assertTrue(g.camino("gif", d).hay)
        g.añadir(Arista("mp4", "png", "otro"))
        self.assertIn("png", g.alcanzables("mp4"))
        self.assertEqual(g.camino("mp4", "png").camino.formatos, ["mp4", "png"])

    def test_ffmpeg_sin_sondeo_no_introduce_mp3_al_extraer_audio(self):
        # En otro equipo los pares de referencia conservan estado real, y
        # otros pares vuelven a sin_sondear. El coste favorecía dos saltos.
        g = Grafo(FFmpeg()._aristas())
        for destino in ("wav", "flac"):
            with self.subTest(destino=destino):
                d = g.camino("mp4", destino)
                self.assertEqual(d.camino.formatos, ["mp4", destino])
                self.assertFalse(d.aviso)

    def test_el_coste_no_compensa_introducir_perdidas(self):
        g = Grafo([
            Arista("png", "tif", "lento", coste=12),
            Arista("png", "jpg", "rapido", estado=REAL),
            Arista("jpg", "tif", "rapido", estado=REAL),
        ])
        d = g.camino("png", "tiff")
        self.assertEqual(d.camino.formatos, ["png", "tif"])
        self.assertIn("jpg", d.rechazados[0][1])
        self.assertIn("pierde", d.rechazados[0][1])

    def test_se_mantiene_la_ruta_si_es_la_unica_y_se_avisa(self):
        g = Grafo([
            Arista("mp4", "wav", "ffmpeg", estado=NOMINAL),
            Arista("mp4", "mp3", "ffmpeg", estado=REAL),
            Arista("mp3", "wav", "ffmpeg", estado=REAL),
        ])
        d = g.camino("mp4", "wav")
        self.assertEqual(d.camino.formatos, ["mp4", "mp3", "wav"])
        self.assertIn("mp3", d.aviso)

    def test_no_se_penaliza_la_codificacion_final_pedida(self):
        g = Grafo([Arista("mp4", "mp3", "ffmpeg", estado=REAL)])
        d = g.camino("mp4", "mp3")
        self.assertEqual(d.camino.coste, 1)
        self.assertFalse(d.aviso)


@unittest.skipUnless(shutil.which("ffmpeg"), "no hay ffmpeg")
class FidelidadAudio(unittest.TestCase):
    """Dos tonos distintos, con la segunda pista marcada como predeterminada."""

    def _pcm(self, ruta, bits, pista=0):
        formato = f"s{bits}le"
        return subprocess.check_output([
            "ffmpeg", "-v", "error", "-nostdin", "-i", str(ruta),
            "-map", f"0:a:{pista}", "-c:a", "pcm_" + formato,
            "-f", formato, "pipe:1",
        ], timeout=30)

    def test_pcm_de_la_primera_pista_con_y_sin_certificacion(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(base / "cache")))
        fuente = base / "dos-pistas.mp4"
        argv = _fuente_ffmpeg("ffmpeg", fuente)
        argv[-1:-1] = ["-disposition:a:0", "0", "-disposition:a:1", "default"]
        subprocess.run(argv, check=True, timeout=30)
        referencia = {"wav": self._pcm(fuente, 16), "flac": self._pcm(fuente, 24)}
        self.assertTrue(all(referencia.values()))
        self.assertTrue(referencia["wav"] != self._pcm(fuente, 16, 1))

        m = FFmpeg()
        m.sondear()
        # Certificar solo los pares bajo prueba y su alternativa con pérdida.
        m.aristas = [a for a in m._aristas()
                     if a.origen in {"mp4", "mp3"} and a.destino in {"mp3", "wav", "flac"}]
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[m]))
        for cache in (False, True):
            if cache:
                perfiles.procesar(FileX(), [m])
            perfiles.aplicar(m)
            self.assertEqual(bool(m.certificados), cache)
            fx = FileX()
            for ext, bits in (("wav", 16), ("flac", 24)):
                with self.subTest(cache=cache, ext=ext):
                    if cache:
                        self.assertIn(m.certificados[f"mp4>{ext}"]["veredicto"],
                                      perfiles.POSITIVOS)
                    destino = base / f"salida-{cache}.{ext}"
                    c = fx.convertir(str(fuente), str(destino))
                    self.assertTrue(c.ok, c.motivo)
                    self.assertEqual(len(c.saltos), 1)
                    pcm = self._pcm(destino, bits)
                    self.assertEqual(len(pcm), len(referencia[ext]))
                    self.assertTrue(pcm == referencia[ext], f"PCM de {bits} bits diferente")


class Catalogo(unittest.TestCase):
    def setUp(self):
        with patch("filex.nucleo._motores.sondear_todos", return_value=[]), \
                patch("filex.nucleo.barrer_huerfanos"):
            self.fx = FileX()
        cadena = ["csv", "xlsx", "html", "md", "pptx", "odp"]
        self.fx.grafo = Grafo([
            *(Arista(o, d, "prueba") for o, d in zip(cadena, cadena[1:])),
            Arista("csv", "csv", "prueba", estado=REAL),
            Arista("csv", "pdf", "prueba", estado=NOMINAL),
            Arista("pdf", "png", "prueba", estado=REAL),
            Arista("html", "xlsx", "prueba", estado=REAL),
        ])

    def test_destinos_coincide_con_planificar_incluso_con_ciclos(self):
        destinos = self.fx.destinos(".CSV")
        self.assertEqual(destinos, ["html", "md", "pptx", "xlsx"])
        for d in {a.destino for a in self.fx.grafo.aristas}:
            with self.subTest(destino=d):
                self.assertEqual(self.fx.planificar("a.CSV", "b." + d).hay, d in destinos)

    def test_no_se_anuncia_un_camino_vacio_ni_entre_alias(self):
        d = self.fx.planificar("x.htm", "y.html")
        self.assertFalse(d.hay)
        self.assertIn("mismo formato", d.motivo)

    def test_salto_adicional_requiere_ampliar_el_limite(self):
        d = self.fx.planificar("a.csv", "b.odp")
        self.assertFalse(d.hay)
        self.assertIn("5 saltos", d.motivo)
        self.assertIn("4", d.motivo)
        self.assertTrue(self.fx.grafo.camino("csv", "odp", max_saltos=5).hay)

    def test_al_aparecer_una_alternativa_real_se_vuelven_alcanzables(self):
        self.fx.grafo.añadir(Arista("csv", "pdf", "otro", estado=REAL))
        self.assertIn("png", self.fx.destinos("csv"))
        self.assertEqual(self.fx.planificar("a.csv", "b.png").camino.formatos,
                         ["csv", "pdf", "png"])

    def test_todos_los_pares_del_catalogo_de_adaptadores(self):
        # Comprueba la planificación en cualquier instalación. La ejecución
        # y el contrato de salida corresponden a la certificación de motores.
        clases = list(motores.MOTORES) + motores._descubrir()
        g = Grafo([a for cls in clases for a in cls()._aristas()])
        self.fx.grafo = g
        extensiones = sorted({a.origen for a in g.aristas} | {a.destino for a in g.aristas})
        self.assertIn("odp", extensiones)
        for o in extensiones:
            anunciados = self.fx.destinos(o)
            posibles = [d for d in extensiones if self.fx.planificar("x." + o, "y." + d).hay]
            self.assertEqual(anunciados, posibles, f"destinos incoherentes para {o}")


class EntradaDeContenedor(unittest.TestCase):
    """Se comprueba el argv real de Docker sin arrancar un contenedor."""

    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.entrada = self.base / "original.docx"
        self.entrada.write_bytes(b"otro contenido")
        self.salida = self.base / "convertido.pdf"
        validada = self.base / "validada.docx"
        validada.write_bytes(b"contenido validado\x00\x1a\r\n")
        # Tras resolver el nombre, una reapertura por ruta leería otros bytes.
        # Se simula la divergencia en ambos sistemas sin necesitar symlinks.
        fd = os.open(validada, os.O_RDONLY | getattr(os, "O_BINARY", 0))
        self.segura = self.enterContext(_EntradaConfinada(
            fd, str(self.entrada), str(self.entrada)))
        m = LibreOfficeEnContenedor()
        m.ruta = "docker"
        m.imagen = "sin-ejecutar"
        m.aristas = m._aristas()
        with patch("filex.nucleo._motores.sondear_todos", return_value=[m]), \
                patch("filex.nucleo.barrer_huerfanos"):
            self.fx = FileX()
        self.enterContext(patch.object(self.fx, "_abrir_entrada", return_value=self.segura))

    def test_monta_la_copia_del_descriptor_y_limpia_si_el_motor_falla(self):
        def invocar(argv, *, timeout, cwd):
            montaje = argv[argv.index("--mount") + 1]
            self.assertTrue(montaje.endswith(",target=/ent/salida.docx,readonly"))
            self.copia = Path(montaje.split("source=")[1].split(",target=")[0])
            self.assertEqual(self.copia.suffix, ".docx")
            self.assertNotIn(self.copia.parent, (self.base, Path(cwd)))
            self.assertEqual(self.copia.read_bytes(), b"contenido validado\x00\x1a\r\n")
            return Resultado(argv, 1, 0)

        with patch("filex.nucleo.invocacion.ejecutar", side_effect=invocar):
            c = self.fx.convertir(str(self.entrada), str(self.salida))
        self.assertEqual(c.motivo, "el_motor_rechazo_la_conversion")
        self.assertFalse(self.copia.parent.exists())
        self.assertIsNone(self.segura.fd)
        self.assertFalse(self.salida.exists())

    def test_si_falla_la_copia_no_reabre_la_ruta_ni_deja_residuos(self):
        def fallar(origen, destino):
            self.copia = Path(destino.name)
            destino.write(b"parcial")
            raise OSError("sin espacio")

        with patch("filex.nucleo.shutil.copyfileobj", side_effect=fallar), \
                patch("filex.nucleo.invocacion.ejecutar") as invocar:
            c = self.fx.convertir(str(self.entrada), str(self.salida))
        invocar.assert_not_called()
        self.assertFalse(c.ok)
        self.assertIn("copia", c.motivo)
        self.assertIsNone(self.segura.fd)
        self.assertFalse(self.copia.parent.exists())
        self.assertFalse(self.salida.exists())
