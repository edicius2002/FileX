"""Controles degradados independientes del veredicto de cada salto."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

from filex.grafo import Arista, Grafo
from filex.nucleo import FileX, Salto
from scripts.auditar_cadenas import Auditar, _palm, auditar, comparar, marcadores


class Contenido(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_importes_y_orden_de_filas(self):
        texto = "1 FileX 2026\n2 Prueba 15"
        self.assertTrue(marcadores("csv", texto)["coincide"])
        for control in (texto.replace("2026", "20260"), texto.replace("15", "16"),
                        "2 Prueba 15\n1 FileX 2026", "1 FileX 15\n2 Prueba 2026"):
            self.assertFalse(marcadores("xlsx", control)["coincide"])

    def test_pendientes_compara_el_plan_completo_y_repite_diferencias(self):
        from scripts.matriz_rutas import pendientes
        plan = [{"origen": o, "destino": "png", "pasos": [{"motor": "actual"}]}
                for o in ("tex", "docx", "md", "odt", "epub", "odp")]
        anterior = [dict(f, resultado={"estado": "ejecutada", "contenido": "coincide"})
                    for f in plan[:-1]]
        anterior[1]["pasos"] = [{"motor": "alternativo"}]
        anterior[2]["resultado"]["contenido"] = "diferencia"
        anterior[3]["resultado"]["estado"] = "fallo"
        anterior[4]["resultado"]["contenido"] = "sin_referencia"
        self.assertEqual(pendientes(plan, {"pares": anterior}), plan[1:])

    def test_epub_descarta_metadatos_y_partes_ajenas_al_lomo(self):
        salida = self.base / "salida.epub"
        for cifra in ("2026", "2027"):
            with ZipFile(salida, "w") as z:
                z.writestr("META-INF/container.xml",
                           '<container><rootfile full-path="EPUB/content.opf"/></container>')
                z.writestr("EPUB/content.opf", '<package><manifest><item id="a" href="c.xhtml"/>'
                           '</manifest><spine><itemref idref="a"/></spine></package>')
                z.writestr("EPUB/c.xhtml", "<html><head><title>FileX 2026</title></head>"
                           f"<body>FileX {cifra} Texto de prueba</body></html>")
                z.writestr("EPUB/huerfana.xhtml", "FileX 2026 Texto de prueba")
            r = auditar("md", salida, [], None, None, False)
            self.assertEqual(r["coincide"], cifra == "2026")

    def test_palm_no_basta_con_encontrar_una_frase_en_los_bytes(self):
        with self.assertRaises(ValueError):
            _palm(b"FileX 2026 Texto de prueba" * 10, 8)

    def test_png_sin_referencia_necesita_lectura_independiente(self):
        with patch("scripts.auditar_cadenas.shutil.which", return_value=__file__), \
                patch("scripts.auditar_cadenas._ejecutar") as leer:
            for cifra in ("2026", "20260"):
                leer.return_value = f"FileX {cifra} Texto de prueba".encode()
                d = auditar("md", self.base / "salida.png", [], None, None, False)
                self.assertEqual(d["coincide"], cifra == "2026")
                self.assertEqual(d["prueba"], "marcadores por OCR")

    def test_pagina_equivocada_blanca_o_ambigua(self):
        a, b = b"\xff"*99 + b"\x00", b"\x00" + b"\xff"*99
        self.assertTrue(comparar([a, b], [a], primera=True)["coincide"])
        self.assertTrue(comparar([a], [a], primera=True)["coincide"])
        for control in ([b], [b"\xff"*100], [a, b]):
            self.assertFalse(comparar([a, b], control, primera=True)["coincide"])
        self.assertFalse(comparar([a, a], [a], primera=True)["coincide"])

    def test_sin_lector_no_atribuye_contenido_a_una_imagen_sin_referencia(self):
        with patch("scripts.auditar_cadenas._leer_raster", side_effect=AssertionError):
            r = auditar("md", self.base / "salida.png", [], None, None, False,
                        sin_ocr=True)
        self.assertIsNone(r["coincide"])

    def test_sin_lector_mantiene_el_contraste_rgb_de_jpeg(self):
        with patch("scripts.auditar_cadenas._leer_raster", side_effect=AssertionError), \
                patch("scripts.auditar_cadenas._miniaturas", return_value=[bytes(100)]):
            r = auditar("md", self.base / "salida.jpg", [self.base / "previo.png"],
                        None, None, False, sin_ocr=True)
        self.assertTrue(r["coincide"])
        self.assertNotIn("texto", r)

    def _oficina(self, formato, texto="FileX 2026 Texto de prueba"):
        fx = Auditar.__new__(Auditar)
        fx.origen = "md" if formato == "pptx" else "epub"
        fx.intermedios, fx.sin_ocr, fx.p1 = [], True, False
        fx.motores = {m: SimpleNamespace(binario=m, disponible=True)
                      for m in ("ghostscript", "imagemagick")}
        png = Arista(formato, "png", "doc_libreoffice")
        pdf = Arista(formato, "pdf", "doc_libreoffice")
        fx.grafo = Grafo([png, pdf])
        entrada = self.base / f"temporal.{formato}"
        with ZipFile(entrada, "w") as z:
            nombre = "ppt/slides/slide1.xml" if formato == "pptx" else "word/document.xml"
            z.writestr(nombre, f"<doc><t>{texto}</t></doc>")
        referencia = Salto(pdf, rc=0, veredicto="ok_parcial", ruta="referencia.pdf")
        return fx, png, entrada, referencia

    def test_png_oficina_contrasta_el_pdf_sin_publicarlo_ni_ocultar_perdidas(self):
        blanco = b"\xff" * 100
        tinta = bytes(4) + blanco[4:]
        for formato in ("docx", "pptx"):
            fx, png, entrada, referencia = self._oficina(formato)
            for antes, final, esperado in (([tinta], tinta, True), ([tinta], blanco, False),
                                           ([tinta], tinta[::-1], False), ([tinta, tinta], tinta, False)):
                salida = Salto(png, rc=0, veredicto="ok", ruta="final.png")
                temporales = []
                with patch.object(FileX, "_un_salto", side_effect=[salida, referencia]) as convertir, \
                        patch("scripts.auditar_cadenas._rasterizar", return_value=["ref.png"]), \
                        patch("scripts.auditar_cadenas._miniaturas", side_effect=[antes, [final]]), \
                        patch("scripts.auditar_cadenas._leer_raster", side_effect=AssertionError):
                    actual = fx._un_salto(png, str(entrada), "final.png", {},
                                           ultimo=True, timeout=90, temporales=temporales)
                self.assertIs(actual, salida)
                self.assertIs(fx.detalle["coincide"], esperado)
                self.assertEqual(fx.detalle["veredicto_pdf"], "ok_parcial")
                self.assertEqual(convertir.call_args.args[:2], (referencia.arista, str(entrada)))
                self.assertFalse(convertir.call_args.kwargs["ultimo"])
                self.assertIs(convertir.call_args.kwargs["temporales"], temporales)

    def test_png_oficina_texto_perdido_o_referencia_inconclusa(self):
        def medir():
            return fx._png_oficina(png, str(entrada), self.base / "salida.png", 90, [])

        fx, png, entrada, ref = self._oficina("docx", "FileX 2026")
        self.assertFalse(medir()["coincide"])
        fx, png, entrada, ref = self._oficina("pptx")
        with patch.object(FileX, "_un_salto", return_value=ref) as convertir:
            fx.motores["ghostscript"].disponible = False
            self.assertIsNone(medir()["coincide"])
            convertir.assert_not_called()
            fx.motores["ghostscript"].disponible = True
            with patch("scripts.auditar_cadenas._rasterizar", side_effect=OSError):
                self.assertIsNone(medir()["coincide"])
            with patch("scripts.auditar_cadenas._rasterizar", return_value=["ref.png"]), \
                    patch("scripts.auditar_cadenas._miniaturas", return_value=[b"\xff" * 100]):
                self.assertIsNone(medir()["coincide"])
            ref.veredicto = "fallo"
            self.assertIsNone(medir()["coincide"])

    def test_desorden_repeticion_truncado_y_jpg(self):
        a, b = b"\x40"*100, b"\x42"*100
        self.assertTrue(comparar([a, b], [a, b])["coincide"])
        for control in ([b, a], [a, a], [a], [b], [a, b, b]):
            self.assertFalse(comparar([a, b], control)["coincide"])
        self.assertTrue(comparar([a, b], [b], jpg_video=True)["coincide"])
        self.assertFalse(comparar([a, b], [a], jpg_video=True)["coincide"])

    @unittest.skipUnless(shutil.which("magick"), "falta ImageMagick")
    def test_permutar_cuadros_y_cambiar_un_pixel_ico(self):
        gif, tif, ico = [self.base / f"muestra.{ext}" for ext in ("gif", "tif", "ico")]

        def magick(*args):
            subprocess.run(["magick", *args], check=True, timeout=30)

        magick("-size", "48x32", "xc:red", "xc:blue", gif)
        magick(gif, "-coalesce", tif)
        magick(gif, "-coalesce", "-type", "TrueColorAlpha", ico)

        def leer(ruta):
            return auditar("mp4", ruta, [gif], "magick", None, False)["coincide"]

        self.assertTrue(leer(tif))
        self.assertTrue(leer(ico))
        magick(gif, "-coalesce", "-reverse", tif)
        self.assertFalse(leer(tif))
        datos = bytearray(ico.read_bytes())
        inicio = int.from_bytes(datos[18:22], "little")
        datos[inicio + 40] ^= 1
        ico.write_bytes(datos)
        self.assertFalse(leer(ico))
