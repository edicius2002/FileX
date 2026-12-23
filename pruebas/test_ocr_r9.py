"""Controles R9 sin escaneos, motores ni red."""
from decimal import Decimal
from unittest import TestCase

from scripts import evaluar_r9_ocr as banco


def caja(x, y):
    return [(x - 5, y - 4), (x + 5, y - 4), (x + 5, y + 4), (x - 5, y + 4)]


class TablasEscaneadas(TestCase):
    def test_huecos_y_total_impreso(self):
        vacias = []
        diferencias = {}
        for i, fila in enumerate(banco.INVENTARIO, 1):
            if not fila[2]:
                vacias.append(i)
            else:
                self.assertRegex(fila[2], r"^0\d{4}$")
                self.assertTrue(fila[3].endswith(fila[2]))
            precio, total = [Decimal(v.replace(",", "")) for v in fila[7:9]]
            delta = precio * int(fila[5]) - total
            if delta:
                diferencias[i] = delta
        self.assertEqual(vacias, [1, 2, 3, 4, 5, 9, 10])
        self.assertEqual(diferencias, {10: Decimal("0.02")})

    def test_rotulos_de_dos_lineas_sin_huecos_ficticios(self):
        *_, filas, plano = banco.MUESTRAS["sur"]
        cifras = [fila[1:] for fila in filas if len(fila) > 1]
        sumas = [sum(int(v.replace(",", "")) for v in col) for col in zip(*cifras, strict=True)]
        self.assertEqual(sumas, [1903332, 2547506, 3219959, 3861204])
        cajas = [caja(x, 19 + i * 25) for i, fila in enumerate(filas)
                 for x in (200, 500, 650, 800, 950)[:len(fila)]]
        textos = [t or "línea" for fila in filas for t in fila]
        orden = list(range(len(cajas)))
        r = banco.r8.evaluar(filas, plano, textos, cajas, orden)
        self.assertEqual((r["posiciones"], r["vacias"], r["partidas"]), (37, 0, 0))
        self.assertTrue(r["orden_exacto"])
        orden[:2] = [1, 0]
        s = banco.r8.evaluar(filas, plano, textos, cajas, orden)
        self.assertEqual(s["en_orden"], 36)
        self.assertEqual(s["campos"]["poblacion"]["exactas"], 28)

    def test_particiones_y_duplicados_no_son_aciertos_literales(self):
        filas = [("820,377",), ("820,377",)]
        plano = banco.Plano(("totales",), (), 10, 40)
        cajas = [caja(10, 10), caja(50, 10), caja(10, 40), caja(10, 40)]
        textos = ["820,", "377", "820,377", "820,377"]
        for orden, recuperables in [([0, 1, 2, 3], 1), ([1, 0, 2, 3], 0)]:
            r = banco.r8.evaluar(filas, plano, textos, cajas, orden, fragmentos=True)
            self.assertEqual(r["en_orden"], 2)
            self.assertFalse(r["orden_exacto"])
            self.assertEqual(r["campos"]["totales"], dict(
                ref=2, exactas=0, en_orden=0, partidas=2, recuperables=recuperables))
