"""Planificación portable y contrastes de audio y documentos con motores reales."""
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zipfile

from filex import invocacion, motores, perfiles
from filex.certificacion import _fuente_ffmpeg, _Muestras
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


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class DocumentosEnDocker(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.base / "cache")))
        self.fx = FileX(raices_lectura=[str(self.base)])
        self.pandoc = self.fx.motores.get("doc_pandoc")
        if not self.pandoc or not self.pandoc.disponible:
            self.skipTest("falta Pandoc en Docker")

    def comprobar_copia(self, sustituir):
        # Sin simular el descriptor, el montaje ni la ejecución de Pandoc.
        # Ordenar el cambio después de copiar y antes de lanzar Docker elimina
        # la dependencia de tiempos y no mide escrituras durante la propia copia.
        entrada = self.base / "nota.md"
        destino = self.base / "nota.txt"
        inicial = b"Original937 con 12345 unidades.\n"
        nuevo = b"Actualizado672 con 23014 unidades.\n"
        entrada.write_bytes(inicial)
        reemplazo = self.base / "nueva.md"
        reemplazo.write_bytes(nuevo)
        orden = self.pandoc.orden
        copias = []
        denegada = False

        def observar(ruta, *args, **kwargs):
            nonlocal denegada
            copia = Path(ruta)
            copias.append(copia)
            self.assertNotEqual(copia, entrada)
            if sustituir:
                try:
                    hilo.submit(reemplazo.replace, entrada).result(timeout=10)
                except PermissionError:
                    if os.name != "nt":
                        raise
                    denegada = True
            else:
                hilo.submit(entrada.write_bytes, nuevo).result(timeout=10)
            self.assertEqual(entrada.read_bytes(), inicial if denegada else nuevo)
            self.assertEqual(copia.read_bytes(), inicial)
            return orden(ruta, *args, **kwargs)

        with ThreadPoolExecutor(max_workers=1) as hilo, \
                patch.object(self.pandoc, "orden", side_effect=observar):
            c = self.fx.convertir(str(entrada), str(destino), timeout=90)
        self.assertTrue(c.ok, c.motivo)
        self.assertEqual(len(copias), 1)
        self.assertFalse(copias[0].parent.exists())
        self.assertEqual(destino.read_bytes().strip(), inicial.strip())
        if denegada:
            # Distinguir la protección del descriptor de una ruta sin permisos.
            reemplazo.replace(entrada)
            self.assertEqual(entrada.read_bytes(), nuevo)
            self.skipTest("Windows impidió sustituir la entrada abierta")

    def test_pandoc_lee_copia_si_se_actualiza_el_contenido(self):
        self.comprobar_copia(sustituir=False)

    def test_pandoc_lee_copia_si_se_sustituye_la_entrada(self):
        self.comprobar_copia(sustituir=True)

    def test_tabla_de_csv_y_xlsx_conserva_celdas_y_orden_en_pptx(self):
        # D9 ve los separadores de Markdown. Comprobar la tabla como matriz
        # permite distinguir su ausencia de la pérdida de una fila o columna.
        libreoffice = self.fx.motores.get("doc_libreoffice")
        if not libreoffice or not libreoffice.disponible:
            self.skipTest("falta LibreOffice en Docker")
        muestras = _Muestras(self.fx, "doc_libreoffice", self.base, 90)
        ruta = ["csv", "xlsx", "html", "md", "pptx"]
        pares = set(zip(ruta, ruta[1:]))
        self.fx.grafo = Grafo([a for m in (libreoffice, self.pandoc) for a in m.aristas
                               if (a.origen, a.destino) in pares])
        esperado = [["id", "producto", "cantidad"], ["1", "FileX", "2026"],
                    ["2", "Prueba", "15"]]
        ns = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
        for i, origen in enumerate(ruta[:2]):
            with self.subTest(origen=origen):
                entrada, motivo = muestras.obtener(origen)
                self.assertIsNotNone(entrada, motivo)
                destino = self.base / (origen + ".pptx")
                c = self.fx.convertir(str(entrada), str(destino), timeout=90)
                self.assertTrue(c.ok, c.motivo)
                self.assertEqual(c.camino.formatos, ruta[i:])
                with zipfile.ZipFile(destino) as z:
                    diapo = ET.fromstring(z.read("ppt/slides/slide1.xml"))
                tablas = list(diapo.iter(ns + "tbl"))
                self.assertEqual(len(tablas), 1)
                celdas = [["".join(t.text or "" for t in celda.iter(ns + "t"))
                           for celda in fila.findall(ns + "tc")]
                          for fila in tablas[0].findall(ns + "tr")]
                self.assertEqual(celdas, esperado)

    def test_txt_a_pptx_por_odt_conserva_texto_y_cifra(self):
        libreoffice = self.fx.motores.get("doc_libreoffice")
        if not libreoffice or not libreoffice.disponible:
            self.skipTest("falta LibreOffice en Docker")
        entrada, motivo = _Muestras(self.fx, "doc_libreoffice", self.base, 90).obtener("txt")
        self.assertIsNotNone(entrada, motivo)
        for puente in ("html", "docx"):
            with self.subTest(puente=puente):
                ruta = ["txt", "odt", puente, "md", "pptx"]
                pares = set(zip(ruta, ruta[1:]))
                self.fx.grafo = Grafo([a for m in (libreoffice, self.pandoc) for a in m.aristas
                                       if (a.origen, a.destino) in pares])
                destino = self.base / (puente + ".pptx")
                c = self.fx.convertir(str(entrada), str(destino), timeout=90)
                self.assertTrue(c.ok, c.motivo)
                self.assertEqual(c.camino.formatos, ruta)
                with zipfile.ZipFile(destino) as z:
                    diapo = ET.fromstring(z.read("ppt/slides/slide1.xml"))
                etiqueta = "{http://schemas.openxmlformats.org/drawingml/2006/main}t"
                texto = "".join(t.text or "" for t in diapo.iter(etiqueta))
                self.assertIn("FileX 2026", texto)
                self.assertIn("Texto de prueba para la conversion de documentos.", texto)

    def test_contenido_de_las_alternativas_documentales(self):
        muestras = _Muestras(self.fx, "doc_pandoc", self.base, 90)
        for origen, ruta, motor in (
            ("docx", ["docx", "md", "txt"], "doc_pandoc"),
            ("epub", ["epub", "html"], "doc_pandoc"),
            ("epub", ["epub", "pdf"], "doc_calibre"),
        ):
            with self.subTest(ruta=ruta):
                if motor not in self.fx.motores or not self.fx.motores[motor].disponible:
                    self.skipTest(f"falta {motor}")
                if ruta[-1] == "pdf" and not self.fx.motores["ghostscript"].disponible:
                    self.skipTest("falta Ghostscript para leer texto PDF")
                entrada, motivo = muestras.obtener(origen)
                self.assertIsNotNone(entrada, motivo)
                # Los costes de la instalación pueden elegir otras rutas válidas.
                pares = set(zip(ruta, ruta[1:]))
                self.fx.grafo = Grafo([a for a in self.fx.motores[motor].aristas
                                       if (a.origen, a.destino) in pares])
                destino = self.base / ("resultado." + ruta[-1])
                c = self.fx.convertir(str(entrada), str(destino), timeout=90)
                self.assertTrue(c.ok, c.motivo)
                self.assertEqual(c.camino.formatos, ruta)
                if ruta[-1] == "pdf":
                    txt = self.base / "extraido.txt"
                    subprocess.run([self.fx.motores["ghostscript"].binario, "-q", "-dBATCH",
                                    "-dNOPAUSE", "-dSAFER", "-sDEVICE=txtwrite",
                                    f"-sOutputFile={txt}", str(destino)], check=True, timeout=30)
                    destino = txt
                texto = " ".join(destino.read_text(encoding="utf-8").split())
                self.assertIn("Texto de prueba para la conversion de documentos.", texto)


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class TextoDeCalibre(unittest.TestCase):
    """La relectura con Calibre es un control externo al contrato de FileX."""

    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.base / "cache")))
        self.fx = FileX(raices_lectura=[str(self.base)])
        self.motor = self.fx.motores.get("doc_calibre")
        if not self.motor or not self.motor.disponible:
            self.skipTest("falta Calibre en Docker")

    def convertir_directa(self, entrada, salida):
        par = (entrada.suffix[1:], salida.suffix[1:])
        self.fx.grafo = Grafo([a for a in self.motor.aristas if (a.origen, a.destino) == par])
        c = self.fx.convertir(str(entrada), str(salida), timeout=90)
        self.assertTrue(c.ok, c.motivo)
        self.assertEqual(c.camino.formatos, list(par))
        return salida

    def releer(self, libro):
        # El lector admite MOBI y AZW3 a TXT fuera del catálogo del producto.
        # Mantener el montaje de entrada de solo lectura y la red desactivada.
        with tempfile.TemporaryDirectory() as carpeta:
            cmd = ["ebook-convert", f"/ent/{libro.name}", "/trabajo/lectura.txt"]
            argv = self.motor._argv_docker(str(libro), carpeta, libro.name, cmd, tope=75)
            r = invocacion.ejecutar(argv, cwd=carpeta, timeout=90)
            if r.agotado:
                self.motor.parar()
            self.assertTrue(r.ok, r.motivo)
            texto = (Path(carpeta) / "lectura.txt").read_text(encoding="utf-8-sig")
            return " ".join(texto.split())

    def test_cinco_pares_con_cifra_original_y_alterada(self):
        referencia = "Café de Piura con 12345 unidades. Té de Cusco con 23014 unidades."
        for variante, esperado in (("original", referencia),
                                   ("alterada", referencia.replace("12345", "12346"))):
            carpeta = self.base / variante
            carpeta.mkdir()
            fuente = carpeta / "fuente.html"
            fuente.write_text('<!doctype html><html><head><meta charset="utf-8">'
                              f'<title>Inventario</title></head><body><p>{esperado}</p></body></html>',
                              encoding="utf-8")
            epub = self.convertir_directa(fuente, carpeta / "fuente.epub")
            # Reutilizar los dos primeros libros como fuentes de las otras tres aristas.
            libros = {"epub": epub}
            for origen, destino in (("epub", "azw3"), ("epub", "mobi"),
                                    ("azw3", "epub"), ("mobi", "epub"), ("mobi", "azw3")):
                with self.subTest(variante=variante, origen=origen, destino=destino):
                    salida = carpeta / f"desde-{origen}.{destino}"
                    self.convertir_directa(libros[origen], salida)
                    libros.setdefault(destino, salida)
                    texto = self.releer(salida)
                    self.assertIn(esperado, texto)
                    self.assertEqual(referencia in texto, variante == "original")
