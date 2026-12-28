"""Regression checks for the multi-step release report. No engines required."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


def _module():
    path = (
        Path(__file__).resolve().parents[1] / "bench/comparativa-2026/resumir_rutas.py"
    )
    spec = importlib.util.spec_from_file_location("resumir_rutas", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


report = _module()


class ResumenRutas(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.build = {"doc_pandoc": "one", "doc_libreoffice": "two"}
        self.steps = [
            {"motor": "doc_pandoc", "destino": "pptx"},
            {"motor": "doc_libreoffice", "destino": "png"},
        ]
        self.route = {
            "origen": "md",
            "destino": "png",
            "pasos": self.steps,
            "grupo": "A3",
            "tipo": "encadenada",
        }
        self.plan = {"instalacion": self.build, "pares": [self.route]}

    def save(self, name, content="coincide", match=True, **changes):
        result = {
            "estado": "ejecutada",
            "contenido": content,
            "veredicto": "ok",
            "auditoria": {"coincide": match},
            "saltos": [dict(s, rc=0, veredicto="ok", reglas=[]) for s in self.steps],
            **changes,
        }
        path = self.base / name
        data = {
            "instalacion": self.build,
            "sin_ocr": True,
            "pares": [dict(self.route, resultado=result)],
        }
        path.write_text(json.dumps(data), encoding="utf8")
        return path

    def test_previous_is_not_evidence_of_a_match(self):
        old = self.save("old", "sin_referencia", None)
        rows = report.collect(self.plan, [old])
        self.assertFalse(report.failed(rows, require_reference=False))
        self.assertTrue(report.failed(rows, require_reference=True))
        new = self.save("new")
        rows = report.collect(self.plan, [new], [old])
        self.assertFalse(report.failed(rows, require_reference=True))

    def test_executed_route_must_match_the_logged_steps(self):
        wrong = [dict(s, rc=0, veredicto="ok", reglas=[]) for s in self.steps]
        wrong[-1]["motor"] = "unexpected"
        for steps in ([], wrong, wrong[:1]):
            with self.subTest(steps=steps), self.assertRaises(ValueError):
                report.collect(self.plan, [self.save("wrong", saltos=steps)])

    def test_rejects_contradictory_match(self):
        with self.assertRaises(ValueError):
            report.collect(self.plan, [self.save("inconsistent", match=False)])

    def test_cannot_hide_a_failed_or_warned_step(self):
        for status, rc in (("fallo", 0), ("ok", 1), ("aviso", 0)):
            steps = [dict(s, rc=0, veredicto="ok", reglas=[]) for s in self.steps]
            steps[0].update(veredicto=status, rc=rc)
            with self.subTest(status=status, rc=rc), self.assertRaises(ValueError):
                report.collect(self.plan, [self.save("hidden", saltos=steps)])

    def test_losses_and_failed_jobs_are_never_passes(self):
        for path in (
            self.save("loss", "diferencia", False),
            self.save("failed", "pendiente", None, estado="fallo", saltos=[]),
        ):
            rows = report.collect(self.plan, [path])
            for strict in (False, True):
                self.assertTrue(report.failed(rows, require_reference=strict))

    def test_retains_a_single_page_warning_after_a_positive_comparison(self):
        steps = [dict(s, rc=0, veredicto="ok", reglas=[]) for s in self.steps]
        steps[-1].update(veredicto="aviso", reglas=["P1"])
        path = self.save("warn", "pagina_unica", veredicto="aviso", saltos=steps)
        rows = report.collect(self.plan, [path])
        self.assertFalse(report.failed(rows, require_reference=True))
        self.assertEqual(rows[0]["reglas"], "P1")
