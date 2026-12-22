"""El parecido de los cuadros es una medida y no cambia el veredicto del motor."""
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from filex.grafo import Arista, Grafo
from filex.motores import Ghostscript, ImageMagick
from scripts.medir_gif import comparar_cuadros, ejecutar, imagenes, miniaturas


class OrdenDeCuadros(TestCase):
    def test_preferir_tiff_para_preservar_las_paginas_de_pdf(self):
        for destino in ("ico", "bmp"):
            with self.subTest(destino=destino):
                pares = [Arista("pdf", "png", "ghostscript", coste=1),
                         Arista("png", destino, "imagemagick", coste=1)]
                sin_tiff = Grafo(pares).camino("pdf", destino)
                self.assertIn("páginas", sin_tiff.aviso)
                rodeo = pares + [Arista("png", "tif", "imagemagick"),
                                 Arista("tif", destino, "imagemagick")]
                self.assertEqual(Grafo(rodeo).camino("pdf", destino).camino.formatos,
                                 ["pdf", "png", destino])
                disponibles = pares + [Arista("pdf", "tif", "ghostscript", coste=100),
                                       Arista("tif", destino, "imagemagick", coste=100)]
                ruta = Grafo(disponibles).camino("pdf", destino)
                self.assertEqual(ruta.camino.formatos, ["pdf", "tif", destino])

    @skipUnless(shutil.which("magick") and shutil.which(Ghostscript().binario),
                "faltan ImageMagick o Ghostscript")
    def test_las_paginas_de_pdf_y_tiff_reproducen_el_cuadro_completo(self):
        base = Path(self.enterContext(TemporaryDirectory()))
        gif = base / "rectangulos.gif"
        ejecutar("magick", "-size", "160x90", "xc:red",
                 "(", "+clone", "-fill", "blue", "-draw", "rectangle 80,0 159,89", ")",
                 "(", "+clone", "-fill", "lime", "-draw", "rectangle 0,0 79,89", ")",
                 "-layers", "OptimizeFrame", str(gif))
        self.assertIn(b"80x90", ejecutar("magick", str(gif), "-format", "%wx%h ", "info:"))
        referencia = miniaturas([gif], 3, recomponer=True)
        for ext in ("pdf", "tif"):
            with self.subTest(ext=ext):
                salida = base / ("cuadros." + ext)
                ejecutar(*ImageMagick().orden(str(gif), str(salida), {}))
                datos = imagenes(salida, Ghostscript().binario, referencia)
                self.assertEqual(datos["dimensiones"], {"160x90": 3})
                self.assertEqual(datos["comparacion"]["misma_posicion"], 3)
                self.assertLess(datos["comparacion"]["error_medio_rgb"], 1)

    def test_la_distancia_mide_el_orden_sin_confundir_repeticiones(self):
        ref = [bytes([0, 0, 0]), bytes([30, 0, 0]), bytes([90, 0, 0])]
        control = comparar_cuadros(ref, ref)
        self.assertEqual(control["misma_posicion"], 3)
        self.assertEqual(control["error_medio_rgb"], 0)
        invertido = comparar_cuadros(ref, ref[::-1])
        self.assertEqual(invertido["cuadros_gif_mas_cercanos"], [[3], [2], [1]])
        self.assertEqual(invertido["misma_posicion"], 1)
        self.assertEqual(invertido["error_medio_rgb"], 20)
        repetidos = comparar_cuadros(ref[:1] * 2, ref[:1] * 2)
        self.assertEqual(repetidos["empates"], 2)
        self.assertEqual(repetidos["misma_posicion"], 0)

    def test_una_salida_unica_no_acredita_una_secuencia(self):
        muestra = comparar_cuadros([b"a", b"b", b"c"], [b"c"])
        self.assertEqual(muestra["cuadros_gif_mas_cercanos"], [[3]])
        self.assertIsNone(muestra["misma_posicion"])
        self.assertIsNone(muestra["error_medio_rgb"])
        for datos in ([], [b""], [b"ab"]):
            with self.assertRaises(ValueError):
                comparar_cuadros([b"a"], datos)
