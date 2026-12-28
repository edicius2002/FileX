"""Regression tests for the editable presentation route."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from filex import contrato
from filex.motor_contenedor import LibreOfficeEnContenedor
from filex.nucleo import FileX
from pruebas.test_verificacion_cobertura import odf, ooxml


class PresentacionEditable(unittest.TestCase):
    def test_edge_and_missing_engine(self):
        motor = LibreOfficeEnContenedor()
        self.assertIn(("odp", "pptx"), [(a.origen, a.destino) for a in motor._aristas()])
        with patch("filex.nucleo._motores.sondear_todos", return_value=[]):
            self.assertFalse(FileX().planificar("a.odp", "b.pptx").hay)

    def test_unchanged_text_does_not_mask_missing_empty_slide(self):
        with TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "a.odp", Path(tmp) / "b.pptx"
            with ZipFile(dst, "w") as archive:
                for name, data in ooxml("UNO", "pptx").items():
                    archive.writestr(name, data)
            for pages in (1, 2):
                parts = odf("UNO", "presentation")
                tag = '<d:page xmlns:d="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0">'
                parts["content.xml"] = parts["content.xml"].replace(
                    "<t:p>UNO</t:p>", tag + "<t:p>UNO</t:p></d:page>" + (tag + "</d:page>") * (pages-1))
                with ZipFile(src, "w") as archive:
                    for name, data in parts.items():
                        archive.writestr(name, data)
                result = contrato.verificar(str(dst), str(src), {"destino": "pptx"}, None)
                self.assertEqual(result["veredicto"], "fallo" if pages == 2 else "ok_parcial")
                if pages == 2:
                    self.assertIn("P1", {h["regla"] for h in result["hallazgos"]})
