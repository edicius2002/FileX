"""Guards for the comparison, independent of the Rust and ImageMagick builds."""
from copy import deepcopy
import unittest

from bench.migracion.ronda4 import casos, comparar


def informe(modo):
    series = []
    for nombre, n, w, fase, rep in casos():
        lector = dict(llamadas=n, bytes_leidos=n * 20, errores=[])
        perfil = dict(alfa={"png": lector, "webp": lector},
                      cruce={"llamadas_vp8l": n} if modo == "pyo3" else None)
        series.append(dict(nombre=nombre, n=n, trabajadores=w, fase=fase,
                           ms=list(range(1, rep + 1)), pico_bytes=100,
                           perfiles=[deepcopy(perfil) for _ in range(rep)] if fase == "perfil" else []))
    return dict(modo=modo, plataforma="Windows", motor="test", python="3", memoria="job",
                referencias={"alpha": ["hash", {"veredicto": "ok"}]}, series=series)


class ComparacionR4(unittest.TestCase):
    def setUp(self):
        self.base = informe("python")
        self.cand = informe("pyo3")

    def test_separa_calentamiento_y_perfil(self):
        self.cand["series"][1]["ms"] = [t * .75 for t in range(1, 21)]
        filas = comparar(self.base, self.cand)
        self.assertEqual(len(filas), 5)
        self.assertEqual(filas[0]["p50_ms"], [10.5, 7.875])
        self.assertEqual(filas[0]["p95_ms"], [19, 14.25])
        self.assertEqual(filas[0]["p50_ms_ahorro_pct"], 25)

    def test_rechaza_diferencia_contrato_o_entorno(self):
        for key in ("motor", "python", "plataforma", "memoria", "referencias", "modo"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                comparar(self.base, dict(self.cand, **{key: None}))

    def test_exige_serie_y_perfiles_completos(self):
        with self.assertRaises(ValueError):
            comparar(self.base, dict(self.cand, series=self.cand["series"][:-1]))
        for informe in (self.base, self.cand):
            informe["series"][-1]["perfiles"].clear()
        with self.assertRaises(ValueError):
            comparar(self.base, self.cand)

    def test_exige_tiempos_validos(self):
        for valor in (0, float("nan"), float("inf"), -1):
            self.cand["series"][1]["ms"][0] = valor
            with self.assertRaises(ValueError):
                comparar(self.base, self.cand)

    def test_exige_lectura_equivalente_y_cruce_real(self):
        perfil = next(s for s in self.cand["series"] if s["fase"] == "perfil")["perfiles"][0]
        for key, valor in (("errores", ["fallo"]), ("bytes_leidos", 1), ("llamadas", 0)):
            lector = perfil["alfa"]["webp"]
            previo, lector[key] = lector[key], valor
            with self.assertRaises(ValueError):
                comparar(self.base, self.cand)
            lector[key] = previo
        perfil["cruce"]["llamadas_vp8l"] = 0
        with self.assertRaises(ValueError):
            comparar(self.base, self.cand)
