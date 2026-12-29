"""Guards for the two-session migration study."""
import tempfile
from pathlib import Path
import unittest

from bench.migracion.estudio import calendario, exclusivo, validar, resumen
from bench.migracion.latencia import CONTROLES, MODOS


class Estudio(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(mode=m, iteration=i, n=100, warmup=i < 0, ms=9999 if i < 0 else i+1,
                 build="imagemagick 7", cpu_ms=10, peak_bytes=1234, accounting="job",
                 bytes=249600, controls=list(CONTROLES), properties=[dict(ancho=200, alto=200,
                 tiene_alfa=True, n_imagenes=1)], python="3.13.13", input_sha256="abc",
                 output_sha256="def", plan_ms=.01, verify_ms=.1, run_ms=.5)
            for i, m in calendario(30)
        ]

    def test_excluye_coordinadores_concurrentes(self):
        from bench.migracion.informe_estudio import activo
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(activo(Path(tmp)))
            with exclusivo(Path(tmp)):
                self.assertTrue(activo(Path(tmp)))
                with self.assertRaises(OSError):
                    with exclusivo(Path(tmp)):
                        self.fail("Concurrent study")
            with exclusivo(Path(tmp)):
                pass

    def test_rotacion_y_calentamientos(self):
        self.assertEqual(len(self.rows), 132)
        self.assertEqual([r["mode"] for r in self.rows[12:16]], list(MODOS))
        self.assertEqual([r["mode"] for r in self.rows[16:20]], list(MODOS[1:]+MODOS[:1]))
        result = resumen(self.rows, 100, 30)
        self.assertEqual(result["python"]["p50"], 15.5)
        self.assertEqual(result["python"]["p95"], 29)
        self.assertEqual(result["python"]["peak_bytes"], 1234)
        self.assertEqual(result["python"]["plan_pct"], round(100*.01/15.5, 3))

    def test_rechaza_serie_incompleta_o_duplicada(self):
        for rows in (self.rows[:-1], self.rows + self.rows[:1], self.rows[::-1]):
            with self.assertRaises(ValueError):
                validar(rows, 100, 30)

    def test_rechaza_mezcla_de_controles_y_metricas(self):
        for field, value in (("output_sha256", "wrong"), ("input_sha256", "wrong"),
                             ("warmup", True), ("build", "other"), ("n", 1), ("bytes", 0),
                             ("controls", []), ("properties", []), ("peak_bytes", 0),
                             ("cpu_ms", -1), ("ms", float("nan")), ("accounting", "other")):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validar(self.rows[:-1] + [dict(self.rows[-1], **{field: value})], 100, 30)


class Informe(unittest.TestCase):
    def test_omite_fila_parcial(self):
        import json
        from bench.migracion.informe_estudio import leer
        with tempfile.TemporaryDirectory() as tmp:
            config = dict(rounds=30, sizes=[100], sessions=1, systems=["windows"])
            Path(tmp, "config.json").write_text(json.dumps(config), encoding="utf8")
            Path(tmp, "windows-1-100.part").write_bytes(b'{"iteration":-3}\n{"iteration":')
            self.assertEqual(leer(Path(tmp)), ({}, {"windows-1-100": 1}, 132))

    def test_no_emite_decision_con_datos_parciales(self):
        from bench.migracion.informe_estudio import comparar
        self.assertEqual(comparar({}), [])

    def test_exige_misma_mejora_en_cada_sesion(self):
        from bench.migracion.informe_estudio import comparar
        from copy import deepcopy
        base = dict(count=30, p50=100, p95=100, peak_bytes=100)
        case = {"metrics": {"python": base, "rust": dict(base, p50=80, p95=105)}}
        series = {f"{system}-{session}-{n}": deepcopy(case)
                  for session in (1,2) for system in ("linux","windows") for n in (1,100,1000)}
        self.assertEqual(comparar(series)[0], (1, True, False, True))
        rust = series["linux-2-1"]["metrics"]["rust"]
        rust.update(p50=81, peak_bytes=60, p95=106)
        self.assertEqual(comparar(series)[0], (1, False, False, False))
        series.pop("linux-1-1000")
        self.assertEqual(comparar(series), [])
