"""Keep the checked-in baseline complete even on hosts without external engines."""
import csv
import json
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

from filex import motores
from filex.nucleo import FileX
from filex.servicio import Servicio, Trabajos
from bench.migracion.directas import rows
from bench.migracion.referencia import ROOT, V1, casos, comparar, normalizar


class Contrato(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.observed = json.loads((V1 / "windows.json").read_text("utf-8"))

    def test_exact_case_set(self):
        keys = [f"{case['id']}/{surface}" for case in casos() for surface in case["interfaces"]]
        self.assertCountEqual(keys, self.observed.keys())
        self.assertEqual(normalizar(self.observed), self.observed)
        for case in casos():
            for surface in case["interfaces"]:
                key = f"{case['id']}/{surface}"
                item = self.observed[key]
                self.assertIs(item["publicado"], case["publicado"], key)
                self.assertEqual(item["resultado"]["veredicto"] == "fallo", not item["publicado"])
                if surface == "cli":
                    self.assertEqual(item["rc"], int(not case["publicado"]))
                    self.assertEqual(item["resultado"]["ok"], case["publicado"])
                if surface in ("http", "mcp"):
                    self.assertEqual(item["inicio"]["job_id"], item["resultado"]["job_id"])
                    self.assertEqual(item["resultado"]["estado"], "completed")

    def test_mutation_changes_only_affected_case(self):
        altered = normalizar(self.observed)
        altered["tracks/cli"]["resultado"]["saltos"][0]["cobertura"]["5_escritura"] = False
        self.assertEqual(comparar(self.observed, altered), ["tracks/cli"])

    def test_warnings_and_failures(self):
        for name in ("png16", "mixed"):
            result = self.observed[f"{name}/cli"]["resultado"]
            self.assertEqual(result["veredicto"], "aviso")
            self.assertTrue(any(step["hallazgos"] for step in result["saltos"]))
        self.assertNotEqual(self.observed["truncated/cli"]["resultado"]["motivo"],
                            self.observed["busy/cli"]["resultado"]["motivo"])

    def test_live_service_plans_the_reference_image(self):
        engine = motores.ImageMagick()
        engine.ruta = "magick"
        engine.aristas = engine._aristas()
        with (TemporaryDirectory() as tmp,
              patch("filex.motores.sondear_todos", return_value=[engine]),
              patch("filex.nucleo.barrer_huerfanos", return_value={})):
            service = Servicio(FileX([tmp]), Trabajos(tmp))
            decision = service.despachar("list_targets", {
                "formato_origen": "png", "formato_destino": "webp"})
        self.assertTrue(decision["posible"])
        for surface in ("mcp", "http"):
            recorded = self.observed[f"alpha/{surface}"]["inicio"]
            for field in ("camino", "motores"):
                self.assertEqual(decision[field], recorded[field])

    def test_missing_direct_evidence(self):
        plan = {"instalacion": {"m": "1"}, "pares": [
            {"tipo": "directa", "origen": "png", "destino": "webp",
             "pasos": [{"motor": "m", "parametros": "default"}]}]}
        motor = {"entorno": {"build": "1"}, "aristas": {}}
        with self.assertRaises(ValueError):
            rows(plan, {"motores": {"m": motor}})

    def test_measured_pairs(self):
        base = ROOT / "bench/migracion"
        with (base / "directas.csv").open(encoding="utf8") as f:
            edges = list(csv.DictReader(f))
        self.assertEqual(len(edges), 235)
        direct = {(r["origen"], r["destino"]) for r in edges if r["seleccion"]}
        self.assertEqual(len(direct), 218)
        with (base / "encadenadas.csv").open(encoding="utf8") as f:
            steps = list(csv.DictReader(f))
        multi = {(r["origen"], r["destino"]) for r in steps}
        self.assertEqual(len(steps), len(multi))
        self.assertEqual(len(multi), 261)
        self.assertEqual(len(direct | multi), 479)
        self.assertTrue(all(r["estado"] == "ejecutada" and r["contenido"] in
                            {"coincide", "pagina_unica", "cuadro_unico"} for r in steps))
