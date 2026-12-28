"""Offline acceptance tests for the cross-language reference."""
import copy
import unittest
from pathlib import Path

from bench.migracion.referencia import casos, comparar, normalizar


class Referencia(unittest.TestCase):
    def test_normalizar_conserva_perdidas(self):
        original = {"job_id": "abc", "ms": 4.5, "aviso": "loss", "publicado": True,
                    "saltos": [{"motor": "ffmpeg", "cobertura": {"5_escritura": True},
                                "hallazgos": [{"regla": "V7", "esperado": 2, "observado": 1}]}]}
        normalized = normalizar(original)
        for path, value in [
            (("aviso",), ""), (("publicado",), False),
            (("saltos", 0, "cobertura", "5_escritura"), False),
            (("saltos", 0, "hallazgos", 0, "observado"), 2),
            (("saltos", 0, "hallazgos", 0, "regla"), "V8"),
        ]:
            altered = copy.deepcopy(original)
            parent = altered
            for key in path[:-1]:
                parent = parent[key]
            parent[path[-1]] = value
            self.assertNotEqual(normalized, normalizar(altered))
        self.assertEqual(original["job_id"], "abc")
        self.assertEqual(normalized, normalizar(dict(original, job_id="xyz", ms=0)))

    def test_prefijo_y_duracion(self):
        base = Path.cwd() / "trial"
        value = normalizar({"entrada": str(base / "a.png"), "sondeo_ms": 200,
                            "duracion_ms": 1300, "salida": str(base) + "-copy"}, base)
        self.assertEqual(value, {"entrada": "<run>/a.png", "sondeo_ms": 200,
                                 "duracion_ms": 1300, "salida": str(base) + "-copy"})

    def test_comparar_incompletos(self):
        self.assertTrue(comparar({"a": 1}, {}))
        self.assertTrue(comparar({"a": 1}, {"a": 2}))
        self.assertTrue(comparar({}, {"a": 1}))
        self.assertFalse(comparar({"a": 1}, {"a": 1}))

    def test_casos_y_superficies(self):
        items = casos()
        self.assertEqual(len({v["id"] for v in items}), 9)
        self.assertEqual({s for v in items for s in v["interfaces"]},
                         {"cli", "http", "mcp", "watcher"})
