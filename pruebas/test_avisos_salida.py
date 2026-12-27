"""Actionable alternatives must preserve the original findings."""
import unittest
from filex import nucleo


class AvisosSalida(unittest.TestCase):
    def test_alternatives_only_for_expected_losses(self):
        for rule, target, hint in [("P1", "jpg", "exportar-paginas"),
                                   ("I-SEQ", "jpg", "--fotograma"),
                                   ("I1", "ico", "PNG")]:
            original = {"regla": rule, "severidad": "aviso", "mensaje": "Aviso original."}
            other = dict(original, severidad="fallo")
            items = [original.copy(), other.copy()]
            nucleo._alternativas_salida(items, target)
            self.assertIn(hint, items[0]["mensaje"])
            self.assertTrue(items[0]["mensaje"].startswith(original["mensaje"]))
            self.assertEqual(items[1], other)
            self.assertEqual(items[0]["severidad"], "aviso")

    def test_unsupported_targets(self):
        items = [{"regla": "I-SEQ", "severidad": "aviso", "mensaje": "x"}]
        nucleo._alternativas_salida(items, "avif")
        self.assertEqual(items[0]["mensaje"], "x")
