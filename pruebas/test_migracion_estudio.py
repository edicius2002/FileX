"""Guards for the two-session migration study."""
import csv
import tempfile
from pathlib import Path
import unittest

from bench.migracion.estudio import calendario, exclusivo, validar, resumen
from bench.migracion.latencia import CONTROLES, MODOS


class Estudio(unittest.TestCase):
    def test_trabajador_interrumpido_identifica_lote_y_turno(self):
        from bench.migracion.estudio import respuesta
        for line in ("", "salida inesperada"):
            with self.assertRaisesRegex(RuntimeError, "http.*1000.*15"):
                respuesta(line, "http", 1000, 15)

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
    def test_resultados_publicados_cubren_las_doce_series(self):
        path = Path(__file__).resolve().parents[1] / "bench/migracion/estudio.csv"
        with path.open(encoding="utf8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        expected = {(s, i, n, m) for s in ("windows", "linux") for i in ("1", "2")
                    for n in ("1", "100", "1000") for m in MODOS}
        self.assertCountEqual(((r["platform"], r["session"], r["images"], r["mode"])
                               for r in rows), expected)
        for row in rows:
            self.assertEqual(int(row["count"]), 30)
            self.assertEqual(int(row["bytes"]), 2496 * int(row["images"]))
            self.assertGreaterEqual(float(row["p95"]), float(row["p50"]))
            self.assertGreater(int(row["peak_bytes"]), 0)
            self.assertEqual(row["accounting"], "job" if row["platform"] == "windows" else "cgroup_v2")
            if row["mode"] == "python":
                total = sum(float(row[k]) for k in ("plan_pct", "run_pct", "verify_pct"))
                self.assertTrue(0 < total <= 100)

    def test_omite_fila_parcial(self):
        import json
        from bench.migracion.informe_estudio import leer
        with tempfile.TemporaryDirectory() as tmp:
            config = dict(rounds=30, sizes=[100], sessions=1, systems=["windows"])
            Path(tmp, "config.json").write_text(json.dumps(config), encoding="utf8")
            Path(tmp, "windows-1-100.part").write_bytes(b'{"iteration":-3}\n{"iteration":')
            self.assertEqual(leer(Path(tmp)), ({}, {"windows-1-100": 1}, 132))

    def test_no_emite_decision_con_datos_parciales(self):
        from bench.migracion.informe_estudio import comparar, exportar
        self.assertEqual(comparar({}), [])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "partial.csv"
            with self.assertRaises(ValueError):
                exportar({}, path)
            self.assertFalse(path.exists())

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
