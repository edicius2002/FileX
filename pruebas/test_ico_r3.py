"""Ajuste de tamaño y conservación de las imágenes al escribir ICO."""
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from filex import motores, verificador
from filex.nucleo import FileX


class OrdenICO(unittest.TestCase):
    def test_el_ajuste_individual_no_admite_intercambiar_paginas_tiff(self):
        entrada = dict(firma="tiff", categoria="imagen", n_imagenes=2,
                       dimensiones_tiff=[(16, 32), (640, 320)])
        salida = dict(firma="ico", categoria="desconocida", n_imagenes=2,
                      dimensiones_ico=[(256, 128), (16, 32)])
        pedido = dict(destino="ico", params={"limite_ico": 256})
        def falla():
            return any(h["severidad"] == "fallo"
                       for h in verificador.punto4_pedido(salida, entrada, pedido))
        self.assertTrue(falla())
        salida["dimensiones_ico"].reverse()
        self.assertFalse(falla())
        entrada["recuento_incompleto"] = True
        self.assertTrue(falla())

    def test_el_limite_es_exclusivo_de_ico_y_se_declara(self):
        motor = motores.ImageMagick()
        argv, declarado = motor.orden("a.GIF", "b.ICO", {})
        self.assertEqual(declarado, {"limite_ico": 256})
        self.assertLess(argv.index("-coalesce"), argv.index("-resize"))
        self.assertEqual(argv[argv.index("-resize") + 1], "256x256>")
        argv = motor.orden("a.gif", "b.png", {"ancho": 320})
        self.assertNotIn("-coalesce", argv)
        self.assertEqual(argv[argv.index("-resize") + 1], "320x")

    def test_rechaza_medidas_fuera_de_rango(self):
        for eje in ("ancho", "alto"):
            for valor in (0, 257, -1, True, "64!", 2.5):
                with self.subTest(eje=eje, valor=valor), self.assertRaisesRegex(ValueError, eje):
                    motores.ImageMagick().orden("a.png", "b.ico", {eje: valor})


def _magick(*args):
    return subprocess.check_output(["magick", "-limit", "thread", "4", *args],
                                   stdin=subprocess.DEVNULL, timeout=30)


@unittest.skipUnless(shutil.which("magick"), "falta ImageMagick")
class Iconos(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.base / "cache"),
                                     MAGICK_OCL_DEVICE="OFF"))
        motor = motores.ImageMagick()
        motor.sondear()
        motor.aristas = motor._aristas()
        with patch.object(motores, "sondear_todos", return_value=[motor]):
            self.fx = FileX()

    def convertir(self, fuente, medidas, **pedido):
        salida = fuente.with_suffix(".ico")
        c = self.fx.convertir(str(fuente), str(salida), pedido, timeout=30)
        self.assertTrue(c.ok, c.motivo)
        # Contrastar ICONDIR con la relectura de cada imagen por el decodificador.
        with salida.open("rb") as f:
            self.assertEqual(struct.unpack("<HHH", f.read(6)), (0, 1, len(medidas)))
            entradas = [f.read(16) for _ in medidas]
        self.assertEqual([(e[0] or 256, e[1] or 256) for e in entradas], medidas)
        reales = _magick(salida, "-format", "%wx%h ", "info:").decode("ascii").split()
        self.assertEqual(reales, [f"{w}x{h}" for w, h in medidas])
        return salida, [h["mensaje"] for h in c.saltos[-1].hallazgos if h["severidad"] == "aviso"]

    def test_respeta_los_tamanos_validos_y_reduce_solo_si_hace_falta(self):
        for original, esperado in (("16x32", (16, 32)), ("256x256", (256, 256)),
                                   ("320x180", (256, 144)), ("1240x1754", (181, 256))):
            with self.subTest(original=original):
                fuente = self.base / f"{original}.png"
                _magick("-size", original, "xc:red", fuente)
                _, avisos = self.convertir(fuente, [esperado])
                reducido = original != "%dx%d" % esperado
                self.assertEqual(any("256" in m for m in avisos), reducido)

    def test_conserva_alfa_de_png_con_paleta(self):
        fuente = self.base / "alfa.png"
        _magick("-size", "16x16", "xc:rgba(255,0,0,0.5)", fuente)
        salida, _ = self.convertir(fuente, [(16, 16)])
        alfa = _magick(salida, "-depth", "8", "rgba:-")[3::4]
        self.assertEqual(len(alfa), 256)
        self.assertTrue(all(127 <= a <= 128 for a in alfa))

    def test_medidas_explicitas(self):
        for original, pedido in (("640x320", {"ancho": 64}), ("320x160", {"alto": 32}),
                                 ("32x16", {"ancho": 64, "alto": 32})):
            with self.subTest(original=original, pedido=pedido):
                fuente = self.base / f"{original}.png"
                _magick("-size", original, "xc:blue", fuente)
                self.convertir(fuente, [(64, 32)], **pedido)

    def test_no_publica_si_el_otro_eje_impide_la_medida_pedida(self):
        fuente = self.base / "apaisada.png"
        _magick("-size", "640x320", "xc:blue", fuente)
        salida = fuente.with_suffix(".ico")
        c = self.fx.convertir(str(fuente), str(salida), {"alto": 200}, timeout=30)
        self.assertFalse(c.ok)
        self.assertFalse(salida.exists())
        self.assertTrue(any(h["regla"] == "I1" for h in c.saltos[-1].hallazgos))

    def test_gif_optimizado_conserva_cuadros_recompuestos_y_orden(self):
        fuente = self.base / "parcial.gif"
        _magick("-size", "320x180", "xc:red",
                "(", "+clone", "-fill", "blue", "-draw", "rectangle 160,0 319,179", ")",
                "(", "+clone", "-fill", "lime", "-draw", "rectangle 0,0 159,179", ")",
                "-layers", "OptimizeFrame", fuente)
        self.assertIn(b"160x180", _magick(fuente, "-format", "%wx%h ", "info:"))
        salida, avisos = self.convertir(fuente, [(256, 144)] * 3)
        self.assertTrue(any("animación" in m for m in avisos))
        rgb = _magick(salida, "-depth", "8", "rgb:-")
        rojo, azul, verde = (255, 0, 0), (0, 0, 255), (0, 255, 0)
        for i, (izq, der) in enumerate(((rojo, rojo), (rojo, azul), (verde, azul))):
            inicio = (144 * i + 72) * 256 * 3
            fila = rgb[inicio:inicio + 256 * 3]
            self.assertEqual((tuple(fila[:3]), tuple(fila[-3:])), (izq, der))

    def test_tiff_de_dos_paginas_ajusta_cada_una_por_separado(self):
        fuente = self.base / "paginas.tif"
        _magick("-size", "16x32", "xc:blue", "-size", "640x320", "xc:red", fuente)
        salida, avisos = self.convertir(fuente, [(16, 32), (256, 128)])
        self.assertTrue(any("reducida" in m for m in avisos))
        rgb = _magick(salida, "-depth", "8", "rgb:-")
        self.assertEqual((rgb[:3], rgb[-3:]), (bytes.fromhex("0000ff"), bytes.fromhex("ff0000")))
