import importlib.util
import tempfile
import unittest
from pathlib import Path

from filex.visual import comparar, diferencias


class Raster(unittest.TestCase):
    def test_exact_minor_and_missing_region(self):
        a = bytes([235]) * 300
        self.assertEqual(diferencias(a, a, 10, 10)["estado"], "igual")
        self.assertEqual(diferencias(a, bytes([234]) * 300, 10, 10)["estado"], "parcial")
        r = diferencias(a, bytes(30) + a[30:], 10, 10)
        self.assertEqual((r["estado"], r["pixeles"], r["region"]), ("cambio", 10, [0, 0, 10, 1]))
        self.assertEqual(diferencias(a, bytes(3) + a[3:], 10, 10)["estado"], "parcial")

    def test_refuse_bad_buffers(self):
        for buf in [b"", bytes(12)]:
            with self.assertRaises(ValueError):
                diferencias(buf, buf, 3, 2)


@unittest.skipUnless(importlib.util.find_spec("pymupdf"), "Optional PDF reader")
class Pages(unittest.TestCase):
    def test_count_and_size(self):
        import pymupdf
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.pdf", Path(tmp) / "b.pdf"
            with pymupdf.open() as doc:
                doc.new_page(width=190, height=200)
                doc.save(a)
                doc.new_page()
                doc.save(b)
            self.assertEqual(comparar(a, b)["estado"], "cambio")
            self.assertEqual(comparar(a, a)["estado"], "igual")
            with pymupdf.open() as doc:
                doc.new_page(width=200, height=200)
                doc.save(b)
            self.assertEqual(comparar(a, b)["paginas"][0]["motivo"], "dimensiones")
