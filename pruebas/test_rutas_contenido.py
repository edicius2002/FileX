"""Contrastes de contenido. El catálogo sin sondas selecciona la ruta, no el oráculo."""
from contextlib import redirect_stderr, redirect_stdout
import io
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from filex import cli, motores, verificador
from filex.certificacion import _fuente_ffmpeg
from filex.grafo import Arista, Grafo, REAL
from filex.nucleo import FileX
from filex.servicio import COMPLETADO, Servicio, Trabajos


class Intermedios(unittest.TestCase):
    def test_pagina_de_presentacion_necesita_pdf_aunque_png_directo_sea_mas_barato(self):
        with patch("filex.nucleo._motores.sondear_todos", return_value=[]):
            fx = FileX()
        for origen in ("pptx", "odp"):
            fx.grafo = Grafo([Arista(origen, "png", "doc_libreoffice"),
                              Arista(origen, "pdf", "doc_libreoffice", coste=20),
                              *motores.Ghostscript()._aristas()])
            entrada = "original." + origen
            self.assertEqual(fx.planificar(entrada, "a.png").camino.formatos, [origen, "png"])
            p = fx.planificar(entrada, "a.png", {"pagina": 2})
            self.assertEqual(p.camino.formatos, [origen, "pdf", "png"])
            for valor in (0, -1, 2**31, True, 1.5, "1", None):
                self.assertFalse(fx.planificar(entrada, "a.png", {"pagina": valor}).hay)
            self.assertFalse(fx.planificar(entrada, "a.png", {"pagina": 1, "fotograma": 2}).hay)
            self.assertFalse(fx.planificar(entrada, "a.pdf", {"pagina": 1}).hay)

    def test_evitar_cuantizar_o_aplanar_antes_del_destino_final(self):
        g = Grafo(motores.FFmpeg()._aristas() + motores.ImageMagick()._aristas()
                  + motores.Ghostscript()._aristas())
        for origen, destino, puente, riesgo in (
            ("flac", "m4a", "wav", "16 bits"),
            ("mp3", "m4a", "wav", "16 bits"),
            ("mp3", "opus", "wav", "16 bits"),
            ("mp3", "opus", "flac", "redondear"),
            ("png", "tif", "pdf", "alfa"),
        ):
            with self.subTest(origen=origen, destino=destino):
                d = g.camino(origen, destino)
                self.assertEqual(d.camino.formatos, [origen, destino])
                self.assertFalse(d.aviso)
                self.assertTrue(any(c.formatos == [origen, puente, destino] and riesgo in motivo
                                    for c, motivo in d.rechazados))

    def test_preferir_pcm16_a_un_intermedio_mp3_si_no_hay_ruta_directa(self):
        g = Grafo([
            Arista("mkv", "mp3", "ffmpeg", estado=REAL),
            Arista("mp3", "flac", "ffmpeg", estado=REAL),
            Arista("mkv", "wav", "ffmpeg", coste=20),
            Arista("wav", "flac", "ffmpeg"),
        ])
        d = g.camino("mkv", "flac")
        self.assertEqual(d.camino.formatos, ["mkv", "wav", "flac"])
        self.assertIn("16 bits", d.aviso)
        self.assertFalse(g.camino("mkv", "wav").aviso)

    def test_un_wav_de_otro_motor_no_hereda_la_limitacion_de_ffmpeg(self):
        g = Grafo([Arista("flac", "wav", "otro"), Arista("wav", "m4a", "ffmpeg")])
        self.assertFalse(g.camino("flac", "m4a").aviso)


def _ejecutar(*args, datos=None):
    return subprocess.run(args, input=datos, stdin=subprocess.DEVNULL if datos is None else None,
                          stdout=subprocess.PIPE, timeout=30, check=True).stdout


def _pcm(ruta, bits, pista=0):
    formato = f"s{bits}le"
    return _ejecutar("ffmpeg", "-nostdin", "-v", "error", "-i", str(ruta),
                     "-map", f"0:a:{pista}", "-c:a", "pcm_" + formato,
                     "-f", formato, "pipe:1")


def _error_pcm24(flotantes, pcm24):
    """Máximo error por muestra en unidades de un paso PCM24, canales intercalados."""
    if not pcm24 or len(pcm24) % 3 or len(flotantes) != 4 * (len(pcm24) // 3):
        raise ValueError("cuentas de muestras incompatibles")
    return max(abs(f * (1 << 23) - int.from_bytes(pcm24[i:i+3], "little", signed=True))
               for (f,), i in zip(struct.iter_unpack("<f", flotantes), range(0, len(pcm24), 3)))


class _Contenido(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.base / "cache")))

    def sistema(self, *clases):
        elegidos = [cls() for cls in clases]
        for m in elegidos:
            m.sondear()
            if not m.disponible:
                self.skipTest(f"falta {m.nombre}")
            # Simula una instalación sin mediciones de este build.
            m.aristas = m._aristas()
        with patch("filex.nucleo._motores.sondear_todos", return_value=elegidos):
            return FileX()

    def convertir(self, fx, entrada, salida):
        c = fx.convertir(str(entrada), str(salida), timeout=30)
        self.assertTrue(c.ok, c.motivo)
        self.assertTrue(salida.is_file())
        self.assertEqual(len(c.saltos), c.camino.saltos)
        for s in c.saltos[:-1]:
            self.assertFalse(Path(s.ruta).exists())
        return c.camino.formatos


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "falta FFmpeg")
class Audio(_Contenido):
    def test_a6_pcm16_ampliado_a_flac24_rellena_con_ceros(self):
        fuente, salida = self.base / "tono.wav", self.base / "ampliado.flac"
        _ejecutar(*_fuente_ffmpeg("ffmpeg", fuente))
        _ejecutar("ffmpeg", "-nostdin", "-v", "error", "-i", str(fuente),
                  "-c:a", "flac", "-sample_fmt", "s32", str(salida))
        entrada = verificador.sondear_en_proceso(str(fuente))
        destino = verificador.sondear_en_proceso(str(salida))
        self.assertEqual(entrada["pistas"][0]["profundidad_bits"], 16)
        self.assertEqual(destino["pistas"][0]["profundidad_bits"], 24)
        pcm = _pcm(salida, 24)
        self.assertTrue(any(pcm) and pcm == _pcm(fuente, 24))
        self.assertFalse(any(pcm[::3]))
        avisos = verificador.punto4_pedido(destino, entrada, {"destino": "flac"})
        self.assertTrue(any(h["regla"] == "A6" and h["severidad"] == "aviso" for h in avisos))

    def test_a6_flac_conserva_la_precision_de_la_decodificacion_a_pcm24(self):
        fx = self.sistema(motores.FFmpeg)
        for ext in ("m4a", "mov", "mp4", "webm"):
            with self.subTest(origen=ext):
                fuente, salida = self.base / f"tono.{ext}", self.base / f"{ext}.flac"
                _ejecutar(*_fuente_ffmpeg("ffmpeg", fuente))
                self.assertEqual(self.convertir(fx, fuente, salida), [ext, "flac"])
                # La profundidad del contenedor no mide la del audio decodificado.
                # Usar los flotantes antes de redondear a PCM y la primera pista.
                flotantes = _ejecutar("ffmpeg", "-nostdin", "-v", "error", "-i", str(fuente),
                                       "-map", "0:a:0", "-f", "f32le", "pipe:1")
                pcm = _pcm(salida, 24)
                self.assertTrue(pcm == _pcm(fuente, 24), "difiere del PCM24 directo")
                self.assertLessEqual(_error_pcm24(flotantes, pcm), 1)

                # El control degradado conserva los mismos 16 bits superiores y
                # anuncia FLAC24, pero pierde los ocho bits bajos de cada muestra.
                degradado = self.base / f"degradado-{ext}.flac"
                truncado = bytearray(pcm)
                truncado[::3] = bytes(len(pcm) // 3)
                _ejecutar("ffmpeg", "-nostdin", "-v", "error", "-f", "s24le", "-ar", "48000",
                          "-ac", "2", "-i", "pipe:0", "-c:a", "flac", str(degradado), datos=truncado)
                for ruta in (salida, degradado):
                    pista, = verificador.sondear_en_proceso(str(ruta))["pistas"]
                    self.assertEqual((pista["profundidad_bits"], pista["canales"],
                                      pista["sample_rate"]), (24, 2, 48000))
                control = _pcm(degradado, 24)
                self.assertTrue(control == truncado, "el control no conservó el PCM truncado")
                self.assertGreater(_error_pcm24(flotantes, control), 1)

    def test_cinco_contenedores_multipista_a_wav_y_flac(self):
        fx = self.sistema(motores.FFmpeg)
        for ext in motores.FFmpeg._VIDEO:
            with self.subTest(origen=ext):
                fuente = self.base / f"dos pistas.{ext}"
                argv = _fuente_ffmpeg("ffmpeg", fuente)
                argv[-1:-1] = ["-disposition:a:0", "0", "-disposition:a:1", "default"]
                _ejecutar(*argv)
                primero = _pcm(fuente, 16)
                self.assertTrue(primero and primero != _pcm(fuente, 16, pista=1))
                for destino, bits in (("wav", 16), ("flac", 24)):
                    with self.subTest(destino=destino):
                        salida = self.base / f"{ext}.{destino}"
                        self.assertEqual(self.convertir(fx, fuente, salida), [ext, destino])
                        referencia = primero if bits == 16 else _pcm(fuente, 24)
                        self.assertTrue(_pcm(salida, bits) == referencia, "PCM distinto")

    def test_mkv_flac_wav_conserva_la_primera_pista_pcm16(self):
        fx = self.sistema(motores.FFmpeg)
        # Instalación sin extracción directa a WAV. Los dos saltos se ejecutan.
        fx.grafo = Grafo([a for a in fx.grafo.aristas
                          if (a.origen, a.destino) != ("mkv", "wav")])
        fuente, salida = self.base / "dos.mkv", self.base / "salida.wav"
        argv = _fuente_ffmpeg("ffmpeg", fuente)
        argv[-1:-1] = ["-c:a", "pcm_s16le", "-disposition:a:0", "0",
                       "-disposition:a:1", "default"]
        _ejecutar(*argv)
        referencia = _pcm(fuente, 16)
        self.assertTrue(referencia and referencia != _pcm(fuente, 16, pista=1))
        self.assertEqual(self.convertir(fx, fuente, salida), ["mkv", "flac", "wav"])
        self.assertTrue(_pcm(salida, 16) == referencia, "PCM distinto tras dos saltos")

    def test_flac_24_a_m4a_no_silencia_una_senal_tenue(self):
        fx = self.sistema(motores.FFmpeg)
        fuente, salida = self.base / "tenue.flac", self.base / "salida.m4a"
        control = self.base / "directa.m4a"
        # Todas las muestras están en los ocho bits que pierde el WAV PCM16.
        datos = b"".join(int(120 + 99 * math.sin(2 * math.pi * 997 * i / 48000))
                         .to_bytes(3, "little") for i in range(48000))
        _ejecutar("ffmpeg", "-nostdin", "-v", "error", "-f", "s24le", "-ar", "48000",
                  "-ac", "1", "-i", "pipe:0", "-c:a", "flac", str(fuente), datos=datos)
        _ejecutar("ffmpeg", "-nostdin", "-v", "error", "-i", str(fuente),
                  "-map", "0:a:0", "-vn", "-c:a", "aac", "-b:a", "192k", str(control))
        referencia = _pcm(control, 24)
        self.assertTrue(any(referencia))
        self.assertEqual(self.convertir(fx, fuente, salida), ["flac", "m4a"])
        self.assertTrue(_pcm(salida, 24) == referencia, "difiere de AAC directo")

    def test_mp3_a_opus_y_m4a_coinciden_con_la_codificacion_directa(self):
        fx = self.sistema(motores.FFmpeg)
        fuente = self.base / "tono.mp3"
        _ejecutar(*_fuente_ffmpeg("ffmpeg", fuente))
        disponibles = _ejecutar("ffmpeg", "-hide_banner", "-encoders")
        for ext, codec in (("m4a", "aac"), ("opus", "libopus")):
            with self.subTest(destino=ext):
                if codec.encode() not in disponibles:
                    self.skipTest(f"falta el codificador {codec}")
                salida, control = self.base / f"salida.{ext}", self.base / f"directa.{ext}"
                _ejecutar("ffmpeg", "-nostdin", "-v", "error", "-i", str(fuente),
                          "-map", "0:a:0", "-vn", "-c:a", codec, "-b:a", "192k", str(control))
                referencia = _pcm(control, 24)
                self.assertTrue(any(referencia))
                self.assertEqual(self.convertir(fx, fuente, salida), ["mp3", ext])
                self.assertTrue(_pcm(salida, 24) == referencia, "difiere de la ruta directa")


class Imagen(_Contenido):
    def test_png_tif_conserva_rgba16(self):
        fx = self.sistema(motores.ImageMagick, motores.Ghostscript)
        fuente, salida = self.base / "rgba.png", self.base / "rgba.tif"
        _ejecutar("magick", "-size", "64x48", "gradient:red-blue", "-alpha", "set",
                  "-channel", "A", "-evaluate", "set", "55%", "+channel", "-depth", "16",
                  "PNG64:" + str(fuente))

        def rgba(p):
            return _ejecutar("magick", str(p), "-depth", "16", "rgba:-")

        self.assertEqual(self.convertir(fx, fuente, salida), ["png", "tif"])
        self.assertEqual(len(rgba(fuente)), 64 * 48 * 8)
        self.assertTrue(rgba(fuente) == rgba(salida), "se alteró RGBA16")

    def _comprobar_bandas(self, salida, ancho, alto):
        tam = _ejecutar("magick", "identify", "-format", "%w %h", str(salida))
        self.assertEqual(tam, f"{ancho} {alto}".encode("ascii"))
        rgb = _ejecutar("magick", str(salida), "-depth", "8", "rgb:-")
        self.assertEqual(len(rgb), ancho * alto * 3)
        # AVIF y WebP con pérdida pueden redondear canales incluso en áreas planas.
        margen = 8 if salida.suffix in (".avif", ".webp") else 0
        for x, color in [(ancho // 4, b"\xff\x00\x00"), (3 * ancho // 4, b"\x00\x00\xff")]:
            i = (alto // 2 * ancho + x) * 3
            for real, esperado in zip(rgb[i:i+3], color):
                self.assertAlmostEqual(real, esperado, delta=margen, msg=f"x={x}, RGB={rgb[i:i+3]}")

    def _pdf_bandas(self, fx, ancho, alto):
        fuente = self.base / "figura.pdf"
        _ejecutar(fx.motores["ghostscript"].binario, "-q", "-dBATCH", "-dNOPAUSE",
                  "-dSAFER", "-sDEVICE=pdfwrite", f"-sOutputFile={fuente}", "-c",
                  f"<< /PageSize [{ancho} {alto}] >> setpagedevice "
                  f"1 0 0 setrgbcolor 0 0 {ancho/2} {alto} rectfill "
                  f"0 0 1 setrgbcolor {ancho/2} 0 {ancho/2} {alto} rectfill showpage")
        return fuente

    def _cadenas_png(self, fx, fuente, destinos, ancho, alto):
        origen = fuente.suffix[1:]
        formatos = _ejecutar("magick", "-list", "format")
        for ext in destinos:
            with self.subTest(origen=origen, destino=ext):
                salida = self.base / f"salida.{ext}"
                plan = fx.planificar(str(fuente), str(salida))
                self.assertTrue(plan.hay, plan.motivo)
                if plan.camino.formatos != [origen, "png", ext]:
                    self.skipTest(f"el plan eligió {plan.camino.formatos}")
                if ext in ("avif", "webp") and ext.upper().encode() not in formatos:
                    self.skipTest(f"ImageMagick sin {ext}")
                if ext == "pdf":
                    gs = motores.Ghostscript().binario
                    if not shutil.which(gs):
                        self.skipTest("falta Ghostscript para contrastar el PDF")
                self.assertEqual(self.convertir(fx, fuente, salida), plan.camino.formatos)
                if ext == "pdf":
                    raster = self.base / "vuelta.png"
                    _ejecutar(gs, "-q", "-dBATCH", "-dNOPAUSE", "-dSAFER",
                              "-sDEVICE=png16m", "-r150", f"-sOutputFile={raster}", str(salida))
                    salida = raster
                self._comprobar_bandas(salida, ancho, alto)

    def test_png_por_centimetro_respeta_dpi_al_escribir_pdf(self):
        fx = self.sistema(motores.ImageMagick, motores.Ghostscript)
        fuente = self.base / "centimetros.png"
        _ejecutar("magick", "-size", "300x150", "xc:red", "-units", "PixelsPerCentimeter",
                  "-density", "40", str(fuente))
        self.assertEqual(_ejecutar("magick", "identify", "-format", "%U", str(fuente)),
                         b"PixelsPerCentimeter")
        pdf = self.base / "pulgadas.pdf"
        vuelta = self.base / "vuelta.png"
        for pedido, esperado in (({}, b"300 150"), ({"dpi": 75}, b"600 300")):
            c = fx.convertir(str(fuente), str(pdf), pedido)
            self.assertTrue(c.ok, c.motivo)
            _ejecutar(fx.motores["ghostscript"].binario, "-q", "-dBATCH", "-dNOPAUSE",
                      "-dSAFER", "-sDEVICE=png16m", "-r150", f"-sOutputFile={vuelta}", str(pdf))
            self.assertEqual(_ejecutar("magick", "identify", "-format", "%w %h", str(vuelta)),
                             esperado)

    def test_pdf_via_png_conserva_posiciones_y_colores(self):
        fx = self.sistema(motores.ImageMagick, motores.Ghostscript)
        fx.grafo = Grafo([a for a in fx.grafo.aristas if a.origen != "pdf" or a.destino == "png"])
        # A 150 ppp, el ancho coincide con el máximo que admite el directorio ICO.
        fuente = self._pdf_bandas(fx, 122.88, 61.44)
        self._cadenas_png(fx, fuente, ("bmp", "avif", "gif", "webp", "ico"), 256, 128)

    def test_pdf_a4_a_ico_avisa_si_debe_reducir_y_conserva_las_bandas(self):
        fx = self.sistema(motores.ImageMagick, motores.Ghostscript)
        fx.grafo = Grafo([a for a in fx.grafo.aristas if a.origen != "pdf" or a.destino == "png"])
        fuente = self._pdf_bandas(fx, 595, 842)
        salida = self.base / "pagina.ico"
        plan = fx.planificar(str(fuente), str(salida))
        self.assertTrue(plan.hay, plan.motivo)
        if plan.camino.formatos != ["pdf", "png", "ico"]:
            self.skipTest(f"el plan eligió {plan.camino.formatos}")
        grande = fx.convertir(str(fuente), str(salida), timeout=30)
        self.assertTrue(grande.ok, grande.motivo)
        self.assertEqual(grande.veredicto, "aviso")
        self._comprobar_bandas(salida, 181, 256)
        primero, ultimo = grande.saltos
        self.assertEqual((primero.veredicto, ultimo.arista.destino), ("ok", "ico"))
        self.assertTrue(any(h["regla"] == "I1" and h["severidad"] == "aviso"
                            for h in ultimo.hallazgos))
        self.assertFalse(Path(primero.ruta).exists())
        salida = self.base / "baja.ico"
        reducido = fx.convertir(str(fuente), str(salida), pedido={"dpi": 20}, timeout=30)
        self.assertTrue(reducido.ok, reducido.motivo)
        self.assertFalse(any(h["regla"] == "I1" for h in reducido.saltos[-1].hallazgos))
        self._comprobar_bandas(salida, 165, 234)

    def _pdf_tres_paginas(self, fx):
        fuente = self.base / "paginas.pdf"
        _ejecutar(fx.motores["ghostscript"].binario, "-q", "-dBATCH", "-dNOPAUSE",
                  "-dSAFER", "-sDEVICE=pdfwrite", f"-sOutputFile={fuente}", "-c",
                  "<< /PageSize [144 72] >> setpagedevice " +
                  " ".join(f"{color} setrgbcolor 0 0 144 72 rectfill showpage"
                           for color in ("1 0 0", "0 1 0", "0 0 1")))
        return fuente

    def test_pagina_en_cli_y_servicio(self):
        fx = self.sistema(motores.Ghostscript)
        entrada = str(self._pdf_tres_paginas(fx))
        salida = self.base / "cli.png"
        args = [entrada, str(salida), "--pagina", "2"]
        with patch("filex.cli.FileX", return_value=fx), redirect_stdout(io.StringIO()), \
                redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(["plan", *args]), 0)
            self.assertEqual(cli.main(["convertir", *args, "--params", '{"pagina": 1}']), 2)
            self.assertIn("una sola vez", err.getvalue())
            self.assertFalse(salida.exists())
            self.assertEqual(cli.main(["convertir", *args]), 0)
        servicio = Servicio(fx, Trabajos(str(self.base / "trabajos")))
        otra = self.base / "servicio.png"
        self.assertNotIn("job_id", servicio.convert(entrada, str(otra), parametros={"pagina": 0}))
        r = servicio.convert(entrada, str(otra), parametros={"pagina": 2})
        self.assertEqual(r["camino"], ["pdf", "png"])
        trabajo = servicio.trabajos.get(r["job_id"])
        trabajo.hilo.join(30)
        self.assertEqual(trabajo.estado, COMPLETADO)
        self.assertTrue(salida.read_bytes() == otra.read_bytes())
        rgb = _ejecutar("magick", str(otra), "-depth", "8", "rgb:-")
        self.assertTrue(rgb == bytes.fromhex("00ff00") * (300 * 150))

    def test_pdf_a_bmp_seleccion_y_aviso(self):
        fx = self.sistema(motores.ImageMagick, motores.Ghostscript)
        fuente = self._pdf_tres_paginas(fx)
        for pagina, color in enumerate(("ff0000", "ff0000", "00ff00", "0000ff")):
            with self.subTest(pagina=pagina):
                salida = self.base / f"pagina-{pagina}.bmp"
                pedido = {"pagina": pagina} if pagina else {}
                c = fx.convertir(str(fuente), str(salida), pedido)
                self.assertTrue(c.ok, c.motivo)
                self.assertEqual(c.camino.formatos, ["pdf", "tif", "bmp"])
                self.assertEqual(any(h["regla"] == "P1" and h["severidad"] == "aviso"
                                     for h in c.saltos[0].hallazgos), pagina == 0)
                rgb = _ejecutar("magick", str(salida), "-depth", "8", "rgb:-")
                self.assertTrue(rgb == bytes.fromhex(color) * (300 * 150))

    def test_pdf_no_concatena_imagenes_y_advierte_al_elegir_la_primera(self):
        fx = self.sistema(motores.Ghostscript)
        fuente = self._pdf_tres_paginas(fx)
        for ext in ("jpg", "png"):
            with self.subTest(ext=ext):
                salida = self.base / ("pagina." + ext)
                paginas = []
                for n in (1, 2, 3):
                    c = fx.convertir(str(fuente), str(salida), {"pagina": n})
                    self.assertEqual(c.veredicto, "ok", c.motivo)
                    paginas.append(salida.read_bytes())
                self.assertEqual(len(set(paginas)), 3)
                c = fx.convertir(str(fuente), str(salida))
                self.assertTrue(c.ok, c.motivo)
                self.assertTrue(salida.read_bytes() == paginas[0], "salida distinta de la primera página")
                self.assertEqual(c.veredicto, "aviso")
                self.assertTrue(any(h["regla"] == "P1" for h in c.saltos[0].hallazgos))
                invalida = fx.convertir(str(fuente), str(salida), {"pagina": 4})
                self.assertFalse(invalida.ok)
                self.assertTrue(salida.read_bytes() == paginas[0])

    def test_pagina_invalida_no_publica(self):
        fx = self.sistema(motores.ImageMagick, motores.Ghostscript)
        fuente = self._pdf_tres_paginas(fx)
        salida = self.base / "anterior.bmp"
        salida.write_bytes(b"original")
        for pagina in (0, -1, True, 1.5, "2", None, 2**32, 4):
            with self.subTest(pagina=pagina):
                c = fx.convertir(str(fuente), str(salida), {"pagina": pagina})
                self.assertFalse(c.ok)
                self.assertEqual(salida.read_bytes(), b"original")
        c = fx.convertir(str(salida), str(self.base / "x.png"), {"pagina": 1})
        self.assertIn("pagina", c.motivo)
        self.assertFalse(c.saltos)

    def test_pdf_via_tiff_a_ico_conserva_las_tres_paginas_en_orden(self):
        fx = self.sistema(motores.ImageMagick, motores.Ghostscript)
        fuente, salida = self._pdf_tres_paginas(fx), self.base / "paginas.ico"
        self.assertEqual(self.convertir(fx, fuente, salida), ["pdf", "tif", "ico"])
        medidas = _ejecutar("magick", "identify", "-format", "%wx%h ", str(salida))
        self.assertEqual(medidas.split(), [b"256x128"] * 3)
        rgb = _ejecutar("magick", str(salida), "-depth", "8", "rgb:-")
        esperado = b"".join(bytes.fromhex(c) * (256 * 128) for c in ("ff0000", "00ff00", "0000ff"))
        self.assertTrue(rgb == esperado, "falta una página o se alteró su color u orden")

    def test_svg_via_png_conserva_posiciones_y_colores(self):
        fx = self.sistema(motores.ImageMagick)
        if b"SVG" not in _ejecutar("magick", "-list", "format") and not shutil.which("rsvg-convert"):
            self.skipTest("ImageMagick sin lector SVG y falta el delegado rsvg-convert")
        fuente = self.base / "figura.svg"
        fuente.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="40">'
            '<rect width="80" height="40" fill="#ff0000"/>'
            '<rect x="40" width="40" height="40" fill="#0000ff"/></svg>', encoding="ascii")
        self._cadenas_png(fx, fuente, ("bmp", "avif", "gif", "ico", "tif", "pdf"), 80, 40)


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class Documentos(_Contenido):
    def setUp(self):
        super().setUp()
        self.fx = FileX()
        if not {"doc_libreoffice", "doc_pandoc"}.issubset(m.nombre for m in self.fx.disponibles):
            self.skipTest("faltan los contenedores de LibreOffice o Pandoc")
        self.fuente = self.base / "tabla.csv"
        self.fuente.write_text("producto,importe\nARROZ937,12345\nPAPA672,23014\n", encoding="utf-8")

    def comprobar_importes(self, salida):
        ruta = self.convertir(self.fx, self.fuente, salida)
        lineas = salida.read_text(encoding="utf-8").splitlines()
        filas = [linea.replace("|", " ").split() for linea in lineas
                 if "ARROZ937" in linea or "PAPA672" in linea]
        self.assertEqual(filas, [["ARROZ937", "12345"], ["PAPA672", "23014"]], ruta)
        return ruta

    def test_png_directo_avisa_por_diapositivas_incluso_ocultas(self):
        md = self.base / "presentacion.md"
        for n in (1, 2):
            md.write_text("# Uno\n\n123\n" + "\n---\n\n# Dos\n\n987\n" * (n - 1), encoding="utf8")
            pptx = self.base / f"{n}.pptx"
            self.convertir(self.fx, md, pptx)
        doble = self.base / "2.pptx"
        oculta = self.base / "oculta.pptx"
        with ZipFile(doble) as origen, ZipFile(oculta, "w") as copia:
            for nombre in origen.namelist():
                datos = origen.read(nombre)
                if nombre == "ppt/slides/slide2.xml":
                    datos = datos.replace(b"<p:sld ", b'<p:sld show="0" ', 1)
                    self.assertIn(b'show="0"', datos)
                copia.writestr(nombre, datos)
        # Aislar el paso directo con independencia de los sondeos instalados.
        self.fx.grafo = Grafo([a for a in self.fx.grafo.aristas if a.motor == "doc_libreoffice"
                               and (a.origen, a.destino) == ("pptx", "png")])
        salida = self.base / "salida.png"
        for entrada in (self.base / "1.pptx", doble, oculta):
            with self.subTest(entrada=entrada.name):
                c = self.fx.convertir(str(entrada), str(salida))
                self.assertTrue(c.ok, c.motivo)
                self.assertEqual(c.camino.formatos, ["pptx", "png"])
                self.assertEqual(c.veredicto, "ok" if entrada.stem == "1" else "aviso")
                if entrada.stem != "1":
                    aviso, = (h for h in c.saltos[0].hallazgos if h["regla"] == "P1")
                    self.assertEqual((aviso["esperado"], aviso["obtenido"]), (2, 1))

    def test_pptx_pagina_png_elige_la_segunda_y_protege_el_destino(self):
        if not any(m.nombre == "ghostscript" for m in self.fx.disponibles):
            self.skipTest("falta Ghostscript")
        md = self.base / "original.md"
        md.write_text("# Uno\n\n123\n\n---\n\n# Dos\n\n987\n", encoding="utf8")
        pptx, salida = md.with_suffix(".pptx"), md.with_suffix(".png")
        self.convertir(self.fx, md, pptx)
        imagenes = []
        for n in (1, 2):
            c = self.fx.convertir(str(pptx), str(salida), {"pagina": n})
            self.assertEqual(c.veredicto, "ok", c.motivo)
            self.assertEqual(c.camino.formatos, ["pptx", "pdf", "png"])
            imagenes.append(salida.read_bytes())
        self.assertTrue(imagenes[0] != imagenes[1])
        self.assertFalse(self.fx.convertir(str(pptx), str(salida), {"pagina": 3}).ok)
        self.assertTrue(salida.read_bytes() == imagenes[1])

    def test_pptx_via_pdf_no_concatena_diapositivas(self):
        if "ghostscript" not in self.fx.motores or not self.fx.motores["ghostscript"].disponible:
            self.skipTest("falta Ghostscript")
        md = self.base / "diapositivas.md"
        md.write_text("# PRIMERA\n\n123456\n\n---\n\n# SEGUNDA\n\n987654\n", encoding="utf-8")
        pptx = md.with_suffix(".pptx")
        self.convertir(self.fx, md, pptx)
        # Aislar el recorrido que concatenaba imágenes sin depender de tiempos locales.
        self.fx.grafo = Grafo([a for a in self.fx.grafo.aristas if
                               (a.origen, a.destino) in {("pptx", "pdf"), ("pdf", "jpg")}])
        salida = pptx.with_suffix(".jpg")
        def extraer(pedido):
            c = self.fx.convertir(str(pptx), str(salida), pedido)
            self.assertTrue(c.ok, c.motivo)
            self.assertEqual(c.camino.formatos, ["pptx", "pdf", "jpg"])
            self.assertEqual(c.veredicto, "ok" if pedido else "aviso")
            return salida.read_bytes()
        primera = extraer({"pagina": 1})
        segunda = extraer({"pagina": 2})
        self.assertTrue(primera != segunda)
        self.assertTrue(extraer({}) == primera)

    def test_tabla_csv_conserva_importes_con_los_costes_de_la_instalacion(self):
        self.comprobar_importes(self.base / "elegida.txt")

    def test_tabla_csv_conserva_asociacion_de_importes_en_tres_y_cuatro_saltos(self):
        # Aislar cada alternativa. Los tiempos de los sondeos cambian el puente preferido.
        for puente, destino in (("md", "md"), ("md", "txt"), ("epub", "txt")):
            cadena = ["csv", "xlsx", "html", puente]
            if destino != puente:
                cadena.append(destino)
            with self.subTest(ruta=cadena):
                pares = set(zip(cadena, cadena[1:]))
                self.fx.grafo = Grafo([a for nombre in ("doc_libreoffice", "doc_pandoc")
                                       for a in self.fx.motores[nombre].aristas
                                       if (a.origen, a.destino) in pares])
                salida = self.base / f"via-{puente}.{destino}"
                self.assertEqual(self.comprobar_importes(salida), cadena)
