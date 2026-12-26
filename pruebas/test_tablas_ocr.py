"""Controles locales del ensayo de tablas. No requieren PDF, Pillow ni OCR."""

import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from filex import sidecar
from scripts import evaluar_tablas_ocr as tablas
from scripts.ensayar_filas_ocr import ordenar


class TablasOCR(TestCase):
    def test_importes_en_columnas_desiguales_con_desnivel_mayor_que_una_fila(self):
        # Referencia de cinco líneas con alturas, anchos y márgenes distintos.
        # El último importe de cada línea queda por encima del rótulo anterior.
        filas = [
            ("A", "1", "27.00", "27.00"),
            ("B", "2", "6.25", "12.50"),
            ("C", "", "", "0.00"),
            ("D", "1", "14.00", "14.00"),
            ("E", "4", "3.50", "14.00"),
        ]
        textos, cajas = [], []
        for x, y, ancho, alto, columna in zip(
                (20, 205, 443, 610), (45, 36, 24, 17), (55, 13, 42, 48),
                (15, 11, 12, 13), zip(*filas), strict=True):
            for i, texto in enumerate(columna):
                if texto:
                    cima = y + 26 * i
                    cajas.append([(x, cima), (x + ancho, cima),
                                  (x + ancho, cima + alto), (x, cima + alto)])
                    textos.append(texto)
        esperado = [t for fila in filas for t in fila if t]
        self.assertEqual(ordenar(textos, cajas).splitlines(), esperado)

    def test_tabla_inclinada_con_huecos_y_cifras_repetidas(self):
        # Una caja por celda impresa, lectura por columnas y tres huecos
        # sin caja. La referencia se fija antes de alterar la geometría.
        filas = [
            ["Norte", "51.20", "", "83.00", "51.20"],
            ["Centro", "", "26.00", "40.25", "83.00"],
            ["Sur", "12.50", "31.20", "", "12.50"],
        ]
        esperado = [t for fila in filas for t in fila if t]
        for desnivel in (-3.5, 0, 3.5):
            with self.subTest(desnivel=desnivel):
                textos, cajas = [], []
                for j, columna in enumerate(zip(*filas)):
                    for i, texto in enumerate(columna):
                        if texto:
                            x, y = 65 * j, 20 + 23 * i + desnivel * j
                            cajas.append([(x, y), (x + 24, y), (x + 24, y + 10), (x, y + 10)])
                            textos.append(texto)
                self.assertEqual(sidecar._leer_filas(textos, cajas).splitlines(), esperado)

    def test_filas_inclinadas_con_repeticiones_y_orden_de_entrada_por_columna(self):
        textos, cajas = [], []
        for columna in range(9):
            for fila in range(3):
                x = columna * 110
                y = fila * 15 + columna * 2
                cajas.append([(x, y), (x + 35, y), (x + 35, y + 10), (x, y + 10)])
                textos.append(str(fila) if columna else "Fila " + str(fila))
        esperado = [dato for i in range(3) for dato in ["Fila " + str(i)] + [str(i)] * 8]
        self.assertEqual(ordenar(textos, cajas).splitlines(), esperado)
        self.assertEqual(sidecar._leer_filas(textos, cajas).splitlines(), esperado)

    def test_sin_geometria_completa_conserva_las_lineas(self):
        for cajas in (None, [], [[(0, 0)] * 4]):
            self.assertEqual(ordenar(["A", "B"], cajas), "A\nB")
            self.assertEqual(sidecar._leer_filas(["A", "B"], cajas), "A\nB")

    def test_cajas_invalidas_no_descartan_celdas(self):
        for x in (None, float("nan"), float("inf")):
            cajas = [[(0, 0), (x, 0), (x, 10), (0, 10)]] * 3
            self.assertEqual(sidecar._leer_filas(["A", "B", "A"], cajas), "A\nB\nA")
            self.assertEqual(ordenar(["A", "B", "A"], cajas), "A\nB\nA")

    def test_subtotales_por_decada_y_tamano_de_referencias(self):
        poblacion = list(tablas.referencia(11).values())
        densidad = list(tablas.referencia(12).values())
        self.assertEqual(len(poblacion), 12)
        self.assertEqual(len(densidad), 12)
        self.assertTrue(all(len(f) == 12 for f in poblacion))
        self.assertTrue(all(len(f) == 2 for f in densidad))
        for grupo in (poblacion[:7], poblacion[7:]):
            for columna in zip(*grupo):
                total, *estados = [int(v.replace(",", "")) for v in columna]
                self.assertEqual(total, sum(estados))

    def test_serie_correcta_sin_asociacion_no_acredita_filas(self):
        ref = {"New York": ["5,012", "5.0"], "Maine": ["7", "9"]}
        ok = tablas.evaluar(ref, "NEW   YORK..... 5,012\n5.0 Maine 7 9")
        self.assertEqual(ok["filas_exactas"], 2)
        self.assertTrue(ok["etiquetas_en_orden"])
        mal = tablas.evaluar(ref, "New York Maine 5,012 5.0 7 9")
        self.assertEqual(mal["filas_exactas"], 0)
        self.assertTrue(mal["secuencia_exacta"])
        self.assertNotIn("Maine", json.dumps(mal))

    def test_orden_de_filas_independiente_de_su_contenido(self):
        ref = {"A": ["4", "8"], "B": ["9", "8"]}
        r = tablas.evaluar(ref, "B 9 8 A 4 8")
        self.assertEqual((r["filas_exactas"], r["presentes"], r["en_orden"]), (2, 4, 2))
        self.assertFalse(r["etiquetas_en_orden"])
        self.assertFalse(r["secuencia_exacta"])

    def test_repeticion_insercion_ausencia_y_signos(self):
        ref = {"A": ["5.0", "5.0"]}
        for texto in ("A 5.0", "A 5.0 +5.0", "A 5,0 5.0", "A 5.0 5.0 5.0", "", "A A 5.0 5.0"):
            with self.subTest(texto=texto):
                m = tablas.evaluar(ref, texto)
                self.assertEqual(m["filas_exactas"], 0)
                self.assertLessEqual(m["en_orden"], m["presentes"])
                self.assertLessEqual(m["presentes"], 2)

    def test_rechaza_pdf_ajeno_antes_del_rasterizado(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(tablas.subprocess, "run") as gs:
            pdf = Path(tmp) / "otro.pdf"
            pdf.write_bytes(b"%PDF-1.6")
            with self.assertRaises(ValueError):
                tablas.preparar(pdf, "gs", Path(tmp))
            gs.assert_not_called()
