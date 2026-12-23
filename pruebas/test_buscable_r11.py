"""PDF buscable con motores locales. No se envía texto en la respuesta JSON."""
import io
import json
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import subprocess
import tempfile
from unittest import TestCase

from filex import cli, ocr, ocr_pdf


class Buscable(TestCase):
    def test_cotejo_por_pagina_incluso_con_blancos_y_rango(self):
        with tempfile.TemporaryDirectory() as tmp:
            tsv = Path(tmp) / "capa.tsv"
            tsv.write_text("level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\t"
                           "left\ttop\twidth\theight\tconf\ttext\n"
                           "1\t1\t0\t0\t0\t0\t0\t0\t120\t90\t-1\t\n"
                           "1\t2\t0\t0\t0\t0\t0\t0\t120\t90\t-1\t\n"
                           "5\t2\t1\t1\t1\t1\t0\t0\t120\t90\t94\tA-123\n", encoding="utf8")
            self.assertEqual(ocr._cotejar_capa(tsv, {7: "", 8: "A- 123"}), {7: 0, 8: 1})
            for capa in ({7: ""}, {7: "", 8: ""}, {7: "A-123", 8: ""}, {7: "", 8: "A-125"}):
                with self.subTest(capa=capa), self.assertRaises(ocr.ErrorOCR):
                    ocr._cotejar_capa(tsv, capa)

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
