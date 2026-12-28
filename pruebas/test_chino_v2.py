"""Public V2 document and publication contract without models or hardware."""

import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from filex import nucleo, ocr, ocr_documental, ocr_pdf, ocr_publicacion
from filex.repasar_chino_v2 import MEDIUM_SHA256
from pruebas.test_evidencia_chino import png
from pruebas.test_ocr_documental import BOXES, LITERAL, response


def worker():
    result = response()
    scores = [0.7, 0.8, 0.9, 0.8]
    small = {
        "boxes": BOXES,
        "texts": LITERAL.splitlines(),
        "scores": scores,
        "threshold": 0.5,
        "status": ["kept"] * 4,
        "order": [3, 2, 1, 0],
    }
    result["evidencia"].update(
        scores=scores,
        v2={
            "modo": "libro",
            "giro": "0",
            "rotation_clockwise": 0,
            "input_hw": [8, 12],
            "small": small,
            "medium": None,
            "accepted": [],
            "recovered": [],
            "protected": False,
            "reordered": False,
            "source_indices": list(range(4)),
            "order": small["order"],
            "book_order": [2, 1, 0, 3],
        },
    )
    return result


class PublicDocument(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.src = self.root / "input.png"
        self.src.write_bytes(png())
        self.txt = self.root / "output.txt"
        self.book = self.root / "output.libro.txt"
        self.data = self.root / "output.json"
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = nucleo.FileX(raices_lectura=[str(self.root)])
        self.read = self.enterContext(
            patch.object(ocr._RegistroChino, "procesar", return_value=worker())
        )

    def run_reader(self, mode="libro", **options):
        return ocr.reconocer(
            self.fx,
            str(self.src),
            str(self.txt),
            dispositivo="cpu",
            chino_v2=mode,
            **options,
        )

    def test_mixed_interval_replays_each_view_and_keeps_native_page(self):
        pages = [ocr_pdf.Pagina(3, None, "Native"), ocr_pdf.Pagina(4, self.src)]
        self.src = self.root / "mixed.pdf"
        self.src.write_bytes(b"%PDF-1.4")
        with patch.object(ocr_pdf, "preparar", return_value=pages):
            summary = self.run_reader(paginas="3-4", revision_chino=True)
        self.assertEqual(self.read.call_count, 1)
        self.assertEqual(summary["ruta_libro"], str(self.book))
        self.assertNotIn("山水", str(summary))
        doc = json.loads(self.data.read_bytes())
        self.assertEqual([p["pdf_page"] for p in doc["pages"]], [3, 4])
        self.assertNotIn("v2", doc["pages"][0])
        self.assertEqual(
            ocr_documental.render(doc, original=True), "Native\n\f\n" + LITERAL
        )
        self.assertEqual(ocr_documental.render(doc).encode(), self.txt.read_bytes())
        book = ocr_documental.render(doc, book=True)
        self.assertEqual(book, "Native\n\f\n山水\n春風\n山水\n花開")
        self.assertEqual(book.encode(), self.book.read_bytes())
        self.assertNotEqual(self.txt.read_bytes(), self.book.read_bytes())
        self.assertIn(
            doc["evidence_sha256"], self.txt.with_suffix(".html").read_text("utf8")
        )
        doc["pages"][1]["v2"]["book_order"].reverse()
        with self.assertRaises(ValueError):
            ocr_documental.render(doc, book=True)

    def test_collision_before_recognition_without_json(self):
        self.book.write_bytes(b"private")
        with self.assertRaises(FileExistsError):
            self.run_reader()
        self.read.assert_not_called()
        self.assertEqual(self.book.read_bytes(), b"private")
        self.assertFalse(self.txt.exists())

    def test_book_write_failure_leaves_no_partial_document(self):
        verify = ocr_publicacion._verify

        def fail_book(stream, data):
            if data == LITERAL.encode():
                raise ValueError("book verification failed")
            verify(stream, data)

        with (
            patch.object(ocr_publicacion, "_verify", fail_book),
            self.assertRaisesRegex(ValueError, "book verification"),
        ):
            self.run_reader(revision_chino=True)
        self.assertEqual(list(self.root.iterdir()), [self.src])
        self.run_reader()
        self.assertEqual(set(self.root.iterdir()), {self.src, self.txt, self.book})

    def test_invalid_worker_metadata_never_published(self):
        for change in (
            {"source_indices": [3, 2, 1, 0]},
            {"input_hw": [12, 8]},
            {"book_order": [1, 1, 2, 3]},
            {"recovered": [0]},
            {"rotation_clockwise": 90},
            {"protected": True, "reordered": True},
        ):
            with self.subTest(change=change):
                self.read.return_value = worker()
                self.read.return_value["evidencia"]["v2"].update(change)
                with self.assertRaises(ocr.ErrorOCR):
                    self.run_reader()
                self.assertEqual(list(self.root.iterdir()), [self.src])

    def test_medium_recovery_and_protection(self):
        result = self.read.return_value
        v2 = result["evidencia"]["v2"]
        group = {"index": 0, "text": "青山綠水", "score": 0.98, "take": True}
        v2.update(
            modo="medio",
            book_order=None,
            recovered=[0],
            accepted=[0],
            medium={
                "weight_sha256": MEDIUM_SHA256,
                "provider": result["proveedor"],
                "groups": [group],
            },
        )
        small = v2["small"]
        small["texts"][0] = ""
        small["scores"][0] = 0.0
        small["status"][0] = "empty"
        small["order"] = [2, 1, 0]
        result["texto"] = result["texto"].replace("山水", group["text"], 1)
        result["chars"] = len(result["texto"])
        result["evidencia"]["scores"] = [0.98, 0.8, 0.9, 0.8]
        v2["protected"] = True
        with self.assertRaises(ocr.ErrorOCR):
            self.run_reader("medio")
        v2["protected"] = False
        self.run_reader("medio", salida_json=str(self.data))
        self.assertIn(group["text"].encode(), self.txt.read_bytes())
        self.assertFalse(self.book.exists())
