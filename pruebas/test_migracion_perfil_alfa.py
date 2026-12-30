"""Check R4 accounting without invoking a conversion engine."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from bench.migracion.casos_alfa import WEBP, png
from bench.migracion.estudio import perfil
from bench.migracion.perfil_alfa import perfil_alfa
from filex import contrato, verificador


class PerfilAlfa(unittest.TestCase):
    def setUp(self):
        raiz = Path(self.enterContext(TemporaryDirectory()))
        self.src = raiz / "a.png"
        self.dst = raiz / "a.webp"
        self.src.write_bytes(png(16, 16, "parcial"))
        self.dst.write_bytes(WEBP)

    def verificar(self):
        resultado = contrato.verificar(str(self.dst), str(self.src), {"destino": "webp"}, None)
        del resultado["ms"]
        return resultado

    def test_acumula_solo_lectores_i2_con_perfil_y_adaptador(self):
        base = self.verificar()
        uso = {}
        with (perfil(uso),
              patch.object(verificador, "_vp8l_decodificar", wraps=verificador._vp8l_decodificar) as vp8l,
              perfil_alfa() as datos):
            verificador._alfa_min_png(self.src, acotado=True)
            for _ in range(2):
                self.assertEqual(self.verificar(), base)
        self.assertEqual(vp8l.call_count, 2)
        self.assertEqual(json.loads(json.dumps(datos, allow_nan=False)), datos)
        self.assertLessEqual(sum(d["total_ms"] for d in datos.values()), uso["verify_ms"])
        for fmt, ruta in (("png", self.src), ("webp", self.dst)):
            fila = datos[fmt]
            self.assertEqual(fila["llamadas"], 2)
            self.assertEqual(fila["errores"], [])
            self.assertEqual(fila["bytes_leidos"], 2 * ruta.stat().st_size)
            self.assertGreater(fila["lectura_ms"], 0)
            self.assertGreater(fila["decodificacion_ms"], 0)
            self.assertAlmostEqual(fila["total_ms"], fila["lectura_ms"] + fila["decodificacion_ms"])

    def test_omite_webp_con_png_opaco_y_sonda_previa(self):
        self.src.write_bytes(png(16, 16, "opaco"))
        previa = dict(alfa_no_trivial=False, alfa_no_evaluable="previo")
        with perfil_alfa() as datos:
            self.verificar()
            self.assertIs(verificador._medir_alfa_i2(self.dst, previa, verificador._alfa_min_webp),
                          previa)
        self.assertEqual(datos["png"]["llamadas"], 1)
        self.assertEqual(datos["webp"], dict(llamadas=0, total_ms=0, lectura_ms=0,
                                            bytes_leidos=0, decodificacion_ms=0, errores=[]))

    def test_conserva_motivos_y_limite_de_lectura(self):
        with perfil_alfa() as datos:
            self.src.write_bytes(b"")
            verificador._medir_alfa_i2(self.src, {}, verificador._alfa_min_png)
            self.dst.write_bytes(WEBP[:-1])
            verificador._medir_alfa_i2(self.dst, {}, verificador._alfa_min_webp)
            self.dst.write_bytes(WEBP)
            with patch.object(verificador, "_MAX_PIXELES_I2", 255):
                verificador._medir_alfa_i2(self.dst, {}, verificador._alfa_min_webp)
            with patch.object(verificador, "_MAX_BYTES_I2", 16):
                verificador._medir_alfa_i2(self.dst, {}, verificador._alfa_min_webp)
        self.assertEqual(datos["png"]["errores"], ["IHDR ilegible"])
        self.assertEqual(datos["webp"]["errores"], ["WebP demasiado grande o incompleto",
                                                   "WebP fuera del presupuesto de píxeles",
                                                   "WebP demasiado grande o incompleto"])
        self.assertEqual(datos["webp"]["bytes_leidos"], len(WEBP) - 1 + len(WEBP) + 17)

    def test_usa_una_sola_apertura_y_restaura_tras_excepcion(self):
        medir = verificador._medir_alfa_i2
        with patch.object(verificador, "open", create=True, wraps=open) as abrir:
            with self.assertRaises(RuntimeError), perfil_alfa() as datos:
                verificador._medir_alfa_i2(self.src, {}, verificador._alfa_min_png)
                raise RuntimeError
            self.assertIs(verificador.open, abrir)
            abrir.assert_called_once_with(self.src, "rb")
        self.assertIs(verificador._medir_alfa_i2, medir)
        self.assertEqual(datos["png"]["bytes_leidos"], self.src.stat().st_size)
