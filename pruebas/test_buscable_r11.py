"""PDF buscable con motores locales. No se envía texto en la respuesta JSON."""
import io
import json
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import subprocess
import tempfile
from unittest import TestCase

from filex import cli, ocr_pdf


class Buscable(TestCase):
    def test_dos_paginas_y_publicacion_sin_sobrescribir(self):
        gs = ocr_pdf._ghostscript()
        if not gs:
            self.skipTest("falta Ghostscript")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            entrada = base / "dos.pdf"
            salida = base / "buscable.pdf"
            subprocess.run([gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite",
                            "-sOutputFile=dos.pdf", "-c", " ".join(
                                f"/Helvetica findfont 30 scalefont setfont 50 520 moveto "
                                f"(Inventario {n}) show showpage" for n in (71629, 12345))],
                           timeout=20, cwd=tmp, check=True)
            args = ["--raiz", tmp, "ocr", str(entrada), str(salida), "--json",
                    "--motor", "tesseract", "--forzar-ocr", "--ppp", "144"]
            def ejecutar():
                with redirect_stdout(io.StringIO()) as buf, redirect_stderr(io.StringIO()):
                    rc = cli.main(args)
                self.assertNotIn("71629", buf.getvalue())
                return rc, json.loads(buf.getvalue())
            rc, info = ejecutar()
            if "falta Tesseract" in info.get("motivo", ""):
                self.skipTest(info["motivo"])
            self.assertEqual(rc, 0, info)
            self.assertEqual(info["motivo_alternativa"], "")
            self.assertEqual([p["pagina"] for p in info["paginas"]], [1, 2])
            original = salida.read_bytes()
            self.assertTrue(original.startswith(b"%PDF-"))
            self.assertEqual(ejecutar()[0], 1)
            self.assertEqual(salida.read_bytes(), original)
            paginas = ocr_pdf.preparar(salida, base, timeout=30, ppp=144)
            self.assertIn("71629", paginas[0].nativo)
            self.assertIn("12345", paginas[1].nativo)
