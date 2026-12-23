"""Puntuación del ensayo R7 sin red, pesos, PDF ni GPU."""
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from scripts import evaluar_r7_ocr as banco


def caja(x, y):
    return [(x, y), (x + 40, y), (x + 40, y + 10), (x, y + 10)]


class Inventarios(TestCase):
    plano = banco.Plano(("codigos", "fechas", "importes"), (100, 200), 5, 55)
    filas = [["001", "02/03/2024", "1,234.00"], ["002", "", "1,234.00"]]
    cajas = [caja(0, 0), caja(100, 0), caja(200, 0), caja(0, 50), caja(200, 50)]
    textos = ["001", "02/03/2024", "1,234.00", "002", "1,234.00"]

    def test_orden_y_repeticiones(self):
        r = banco.evaluar(self.filas, self.plano, self.textos, self.cajas, [0, 3, 1, 2, 4])
        self.assertEqual((r["filas_exactas"], r["celdas_exactas"], r["en_orden"]), (0, 5, 4))
        self.assertEqual(r["campos"]["importes"]["exactas"], 2)
        self.assertFalse(r["orden_exacto"])
        self.assertNotIn("1,234.00", json.dumps(r))
        s = banco.evaluar(self.filas, self.plano, self.textos, self.cajas, [3, 4, 0, 1, 2])
        self.assertEqual((s["filas_exactas"], s["campos"]["importes"]["en_orden"]), (2, 1))

    def test_fecha_signo_separador_y_ceros(self):
        for i, valor in ((0, "1"), (1, "03/02/2024"), (2, "-1,234.00"), (2, "1.234,00")):
            with self.subTest(valor=valor):
                textos = self.textos.copy()
                textos[i] = valor
                r = banco.evaluar(self.filas, self.plano, textos, self.cajas, range(5))
                self.assertEqual((r["filas_exactas"], r["celdas_exactas"]), (1, 4))

    def test_hueco_o_caja_duplicada(self):
        for x, ocupadas in ((100, 1), (200, 0)):
            cajas = self.cajas + [caja(x, 50)]
            r = banco.evaluar(self.filas, self.plano, self.textos + ["1,234.00"], cajas, range(6))
            self.assertEqual((r["vacias_ref"], r["vacias_con_caja"]), (1, ocupadas))
            self.assertEqual(r["filas_exactas"], 1)
            self.assertFalse(r["orden_exacto"])

    def test_orden_de_prosa_independiente_de_errores_de_texto(self):
        plano = banco.Plano(("lineas", "lineas"), (100,), 5, 105)
        filas = [[f"Parte {i}", f"Sección {i}"] for i in range(3)]
        textos = [t for f in filas for t in f]
        cajas = [caja(j * 150, i * 50) for i in range(3) for j in range(2)]
        textos[0] = "Parte X"
        for funcion, correcto in ((banco.sidecar._leer_columnas, True), (banco.ordenar, False)):
            orden = banco.indices(funcion, textos, cajas)
            r = banco.evaluar(filas, plano, textos, cajas, orden, prosa=True)
            self.assertEqual(r["orden_exacto"], correcto)
            self.assertEqual(r["celdas_exactas"], 5)

    def test_rechaza_perdida_de_lineas(self):
        with self.assertRaises(ValueError):
            banco.indices(lambda textos, cajas: textos[0], self.textos, self.cajas)

    def test_rechaza_pdf_distinto_antes_de_invocar_ghostscript(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(banco.subprocess, "run") as gs:
            pdf = Path(tmp) / "otro.pdf"
            pdf.write_bytes(b"%PDF-1.6")
            with self.assertRaises(ValueError):
                banco.inventario(pdf, "bn2019", "gs", Path(tmp))
            gs.assert_not_called()
