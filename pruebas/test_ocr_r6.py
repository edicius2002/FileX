"""Synthetic checks for the offline OCR rules. No models or private fixtures."""

import unittest

from bench.scripts.ocr_r6 import auditoria, chino, cpu, htr


class Campos(unittest.TestCase):
    def test_linea_edad(self):
        for lectura, esperado in [("23", "23"), ("23?", "28"), ("1234", "28")]:
            self.assertEqual(
                cpu.elegir("edad", "28", {"trocr_linea": lectura}, 1)[0], esperado
            )
        self.assertIsNone(cpu.elegir("edad", "28", {"trocr_linea": "23"}, 0)[0])

    def test_independencia(self):
        lecturas = {"tess_6": "44", "tess_7": "44"}
        self.assertIsNone(cpu.elegir("numero", "", lecturas, 1)[0])
        lecturas["otro"] = "44"
        self.assertEqual(cpu.elegir("numero", "", lecturas, 1)[0], "44")
        self.assertEqual(cpu.elegir("numero", "55", lecturas, 1)[0], "55")
        self.assertIsNone(cpu.elegir("salida", "55", lecturas, 1)[0])

    def test_ampliacion(self):
        lecturas = {"rapid": "12/34", "rapid_segunda": "1234"}
        self.assertEqual(cpu.elegir("ingreso", "12", lecturas, 1)[0], "12")
        lecturas["otro"] = "12-34"
        self.assertEqual(cpu.elegir("ingreso", "12", lecturas, 1)[0], "12/34")

    def test_prioridad(self):
        puntos, motivos = cpu.prioridad("numero", "", "", {}, "candidata", False, [])
        self.assertIn("sin_franja", motivos)
        self.assertGreater(
            puntos, cpu.prioridad("numero", "22", "22", {}, "candidata", True, [])[0]
        )


class Columnas(unittest.TestCase):
    def test_vecinos(self):
        filas = {
            i: {"origen": v, "Easy_car": str(i + 1), "Tess_car": ""}
            for i, v in enumerate("012345678")
        }
        self.assertEqual(chino.alinear(filas, 4)[0], 1)
        self.assertEqual(chino.alinear(filas, 0)[0], 0)
        for fila in filas.values():
            fila["origen"] = ""
        self.assertEqual(chino.alinear(filas, 4)[0], 0)

    def test_contexto(self):
        self.assertEqual(chino.funcion("第", "式", "期"), "ordinal")
        self.assertEqual(chino.funcion("", "式", "元"), "numeral")
        datos = {
            "antes": "式",
            "objetivo": "式",
            "uso": "numeral",
            "delta": 0,
            "estable": True,
            "votos": 3,
            "trazo": "separacion",
            "easy": "弋",
            "tess": "式",
            "hanzi": "",
            "base": "",
            "ndl": "弐",
            "par": False,
        }
        self.assertEqual(chino.decidir(**datos)[0], "弍")
        for cambio in (
            {"estable": False},
            {"uso": chino.funcion("", "式", "樣")},
            {"votos": 1},
            {"delta": 1},
            {"trazo": "unido"},
        ):
            self.assertEqual(chino.decidir(**(datos | cambio))[0], "")

    def test_desfase(self):
        args = ("甲", "乙", "otro", 1, True, 0, "", "乙", "乙", "", "", "")
        self.assertEqual(chino.decidir(*args, True)[0], "乙")
        self.assertEqual(chino.decidir(*args, False)[0], "")


class Auditoria(unittest.TestCase):
    def setUp(self):
        self.f = {
            i: {
                "estado": estado,
                "letra": letra,
                "origen": "甲",
                "clave": "p",
                "mixta": "0",
                "desplazada": "0",
                "varios_importes": "0",
                "corte_r3": "0",
                "corte": "0",
                "adjudicada": "0",
            }
            for i, (estado, letra) in enumerate(
                [("Legible", "甲"), ("Legible", "乙"), ("Blanco", ""), ("Ilegible", "")]
            )
        }

    def test_parcial(self):
        r = auditoria.comparar(self.f, {0: "", 1: "乙"})
        self.assertEqual(
            (
                r["aciertos_directos"],
                r["aciertos_con_respaldo"],
                r["abstenciones"],
                r["omitidas"],
            ),
            (1, 2, 3, 2),
        )
        self.assertTrue(r["sin_regresion_observada"])

    def test_bloqueos(self):
        r = auditoria.comparar(self.f, {0: "乙", 2: "乙", 3: "乙"})
        self.assertEqual(r["bloqueos"]["perdidos"], [0])
        self.assertEqual(r["bloqueos"]["nuevo_texto_en_blanco"], [2])
        self.assertEqual(r["bloqueos"]["cambio_sin_referencia"], [3])
        for invalido in ({6: "乙"}, {1: "甲乙"}, {1: " "}):
            with self.assertRaises(ValueError):
                auditoria.comparar(self.f, invalido)


class Manuscritos(unittest.TestCase):
    def test_dictamen(self):
        r = {"id": "x", "bloqueado": "0", "conflicto_previo": False}
        par = {
            (rol, "x"): {"borrador": False, "estado": "leido", "literal": t, "duda": ""}
            for rol, t in zip(htr.ROLES, ["a", "b", "a"])
        }
        self.assertEqual(htr.dictamen(r, par, {}), ("falta_justificacion", True))
        z = par["adjudicacion", "x"]
        z["duda"] = "Trazo visible"
        self.assertEqual(htr.dictamen(r, par, {}), ("leido", True))
        z["borrador"] = True
        self.assertEqual(htr.dictamen(r, par, {})[0], "borrador")
        del par["adjudicacion", "x"]
        self.assertEqual(htr.dictamen(r, par, {})[0], "falta_adjudicacion")

    def test_ctc(self):
        self.assertFalse(htr.objetivo("aa", {"a": 1}, 2)["apto"])
        self.assertTrue(htr.objetivo("aa", {"a": 1}, 3)["apto"])
        self.assertFalse(htr.objetivo("b", {"a": 1}, 3)["apto"])

    def test_cer(self):
        filas = [
            {"literal": a, "prediccion": b, "id_origen": 1}
            for a, b in [("é", "e\u0301"), ("abc", "ac"), ("", "z")]
        ]
        r = htr.resumen(filas)
        self.assertEqual(
            (r["cer"], r["exactos"], r["blancos"], r["fp"], r["fichas_exactas"]),
            (0.25, 1, 1, 1, 0),
        )
        self.assertIsNone(htr.resumen([])["cer"])


try:
    from bench.scripts.ocr_r6 import segmentar
except ModuleNotFoundError as error:
    if error.name not in ("numpy", "cv2"):
        raise
    segmentar = None


@unittest.skipIf(segmentar is None, "Optional NumPy and OpenCV")
class Pixeles(unittest.TestCase):
    def test_franjas(self):
        for tipo, ancho, i, g in segmentar.sinteticos():
            with self.subTest(tipo=tipo, ancho=ancho, i=i):
                cajas = [
                    z["caja"]
                    for z in segmentar.lineas(g)["zonas"]
                    if z["nivel"] == "candidata"
                ]
                if tipo == "negativo":
                    self.assertFalse(cajas)
                else:
                    self.assertTrue(any(y <= 57 < v for _, y, _, v in cajas))

    def test_barras(self):
        g = segmentar.np.full((40, 40), 255, dtype="uint8")
        self.assertEqual(chino.barras(g), 0)
        g[[3, 16, 29], 3:33] = 0
        g[3:35, 32] = 0
        self.assertEqual(chino.barras(g), 3)
