"""Check the packaged fingerprint against a fresh AST walk and modified inputs."""

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from filex import _contrato_medido as measured
from filex import huella


class ContratoMedido(unittest.TestCase):
    def setUp(self):
        self.root = Path(huella.__file__).parent
        self.runtime = (sys.implementation.name, sys.version_info[:3])

    def test_matches_fresh_ast(self):
        verifier = (self.root / "verificador.py").read_text(encoding="utf8")
        expected = huella._sha(
            huella.de_alcance(verifier, huella.ENTRADAS_CONTRATO)
            + "|"
            + huella.de_fichero(self.root / "libros.py")
        )
        with patch.object(huella, "de_alcance", wraps=huella.de_alcance) as walk:
            self.assertEqual(huella.de_contrato(), expected)
        sources = (
            verifier,
            (self.root / "libros.py").read_text(encoding="utf8"),
            (self.root / "huella.py").read_text(encoding="utf8"),
        )
        hashes = tuple(hashlib.sha256(s.encode()).hexdigest() for s in sources)
        if self.runtime == measured.INTERPRETE and hashes == measured.FUENTES:
            self.assertEqual(measured.CONTRATO, expected)
            walk.assert_not_called()
        else:
            walk.assert_called_once()

    def test_any_changed_source_invalidates_the_shortcut(self):
        inputs = ("verificador.py", "libros.py", "huella.py")
        sources = ("def verificar(): return 1", "book = 1", "algorithm = 1")
        hashes = tuple(hashlib.sha256(s.encode()).hexdigest() for s in sources)
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(huella, "_PAQUETE", folder),
            patch.object(huella, "__file__", str(Path(folder) / "huella.py")),
            patch.object(measured, "INTERPRETE", self.runtime),
            patch.object(measured, "FUENTES", hashes),
            patch.object(measured, "CONTRATO", "cached"),
        ):
            for name, source in zip(inputs, sources, strict=True):
                (Path(folder) / name).write_text(source, encoding="utf8")
            self.assertEqual(huella.de_contrato(), "cached")
            for name, source in zip(inputs, sources, strict=True):
                path = Path(folder) / name
                with self.subTest(name=name):
                    # Same size and name. Modification dates cannot identify these edits.
                    path.write_text(source.replace("1", "2"), encoding="utf8")
                    self.assertNotEqual(huella.de_contrato(), "cached")
                    path.unlink()
                    self.assertNotEqual(huella.de_contrato(), "cached")
                    path.write_text(source, encoding="utf8")
            major, minor, micro = self.runtime[1]
            other = (self.runtime[0], (major, minor, micro + 1))
            with patch.object(measured, "INTERPRETE", other):
                self.assertNotEqual(huella.de_contrato(), "cached")
