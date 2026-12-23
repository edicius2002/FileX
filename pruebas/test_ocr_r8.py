"""Controles de la reserva escaneada R8 sin motores ni descargas."""
from decimal import Decimal
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from scripts import evaluar_r8_ocr as banco


def caja(x, y):
    return [(x, y), (x + 30, y), (x + 30, y + 10), (x, y + 10)]


class Escaneos(TestCase):
    filas = [("001", "", None, "3.00"), ("002", "", None, "3.00")]
    plano = banco.Plano(("codigos", "huecos", "productos", "importes"), (100, 200, 300), 5, 55)
    cajas = [caja(x, y) for y in (0, 50) for x in (0, 200, 300)]
    textos = ["001", "Producto A", "3.00", "002", "Producto B", "3.00"]

    def test_referencia_del_inventario(self):
        self.assertEqual(len(banco.FILAS), 13)
        for fila in banco.FILAS:
            self.assertEqual(len(fila), len(banco.TABLA.campos))
            self.assertEqual(fila[2], "")
            self.assertRegex(fila[3], r"^\d{12}$")
            cantidad = int(fila[5])
            precio, total = [Decimal(v.replace(",", "")) for v in fila[7:9]]
            self.assertEqual(precio * cantidad, total)

    def test_posicion_y_literal_son_independientes(self):
        textos = ["1", *self.textos[1:]]
        r = banco.evaluar(self.filas, self.plano, textos, self.cajas, range(6))
        self.assertTrue(r["orden_exacto"])
        self.assertEqual(r["campos"]["codigos"]["exactas"], 1)
        self.assertNotIn("productos", r["campos"])
        self.assertNotIn("Producto A", json.dumps(r))
        s = banco.evaluar(self.filas, self.plano, self.textos, self.cajas, [3, 4, 5, 0, 1, 2])
        self.assertEqual(s["en_orden"], 3)
        self.assertEqual(s["campos"]["importes"], dict(ref=2, exactas=2, en_orden=1))

    def test_partida_ausente_hueco_y_caja_fuera(self):
        textos = ["001", "Producto A", "3.", "00", "002", "ruido", "3.00", "pie"]
        cajas = self.cajas[:3] + [caja(350, 0), caja(0, 50), caja(100, 50),
                                  caja(300, 50), caja(300, 100)]
        r = banco.evaluar(self.filas, self.plano, textos, cajas, range(8))
        self.assertFalse(r["orden_exacto"])
        self.assertEqual((r["partidas"], r["ausentes"], r["cajas_fuera"]), (1, 1, 1))
        self.assertEqual((r["vacias"], r["vacias_con_caja"]), (2, 1))
        self.assertEqual(r["campos"]["importes"]["exactas"], 1)

    def test_subsecuencia_de_prosa_a_dos_columnas(self):
        *_, filas, plano = banco.MUESTRAS["dos"]
        cajas = [caja(x, y) for y in range(20, 420, 50) for x in (0, 1150)]
        textos = ["Una línea completa"] * len(cajas)
        for funcion, esperado in [(banco.sidecar._leer_columnas, 16), (banco.ordenar, 9)]:
            orden = banco.indices(funcion, textos, cajas)
            r = banco.evaluar(filas, plano, textos, cajas, orden, prosa=True)
            self.assertEqual(r["en_orden"], esperado)
            self.assertEqual(r["orden_exacto"], esperado == 16)
            self.assertFalse(r["campos"])

    def test_pdf_distinto_no_llega_al_rasterizador(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(banco.subprocess, "run") as gs:
            pdf = Path(tmp) / "otro.pdf"
            pdf.write_bytes(b"%PDF-1.7")
            for doc in banco.MUESTRAS:
                with self.assertRaises(ValueError):
                    banco.preparar(pdf, doc, "gs", Path(tmp))
            gs.assert_not_called()
