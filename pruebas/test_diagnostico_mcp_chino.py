"""Historical OCR contract tests with synthetic data and no inference."""
from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from bench.scripts import diagnostico_mcp_chino as probe
from filex import cli, ocr


READERS = ["v6", "v6-server", "v5-mobile", "glm", "tonggu", "consenso"]


class Contract(TestCase):
    def test_cli_and_core(self):
        parser = cli.construir_parser()
        args = ["ocr", "input.pdf", "output.txt"]
        self.assertIsNone(parser.parse_args(args).chino_historico)
        args.append("--chino-historico")
        self.assertEqual(parser.parse_args(args).chino_historico, "v6")
        self.assertEqual(list(ocr.CHINO_HISTORICO), READERS)
        for reader in READERS:
            with self.subTest(reader=reader):
                self.assertEqual(parser.parse_args(args + [reader]).chino_historico, reader)
                ocr.validar("input.pdf", "output.txt", chino_historico=reader,
                            dispositivo="cpu", idioma="zh-Hant", paginas="1", forzar_ocr=True)
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as error:
            parser.parse_args(args + ["unknown"])
        self.assertEqual(error.exception.code, 2)
        with self.assertRaises(ValueError):
            ocr.validar("input.pdf", "output.pdf", chino_historico="v6", motor="tesseract")

    def test_onnx_missing_corrupt_and_unlocated_are_distinct(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            self.assertEqual(set(probe._onnx(None, base).values()), {"missing", "unlocated"})
            (base / "PP-OCRv6_det_small.onnx").write_bytes(b"synthetic")
            states = probe._onnx(base, base)
            self.assertEqual(states["PP-OCRv6_det_small.onnx"], "mismatch")
            self.assertNotIn(tmp, json.dumps(states))

    def test_job_summary_excludes_recognition_data(self):
        fake = dict(aviso="", motivo_alternativa="", chino_historico="consenso",
                    motor="v6", dispositivo="cpu", veredicto="ok", caracteres=1,
                    texto="synthetic-text", stderr="synthetic-error",
                    paginas=[dict(pagina=1, discrepancias=["synthetic-alternative"])])
        with patch.object(ocr, "reconocer", return_value=fake):
            summary = ocr.reconocer_trabajo(None, "input.pdf", "output.txt", {}, 1)
        self.assertNotIn("synthetic", json.dumps(summary))
        self.assertEqual(summary["paginas_con_discrepancias"], [1])
        self.assertEqual(summary["ruta_salida"], "output.txt")

    @skipUnless(int((probe.sdk_version() or "0").split(".")[0]) >= 2, "requires mcp>=2")
    def test_stdio_catalog_and_admission(self):
        report = probe.contract()
        self.assertEqual(report["filex"], report["server"])
        self.assertEqual(report["catalog_sha256"], report["wire_sha256"])
        self.assertEqual(report["fields"], sorted(["entrada", "salida", *ocr.OPCIONES,
                                                    "revision_chino", "contrastar_chino",
                                                    "experimental", "campo_agn"]))
        for source in ("core", "cli", "catalog", "wire"):
            self.assertEqual(report[source], READERS, source)
        expected = {}
        for name in ["omitted", *READERS, *ocr.PERFILES, "profile", "pair"]:
            expected[name] = dict(schema=True, service="admitted")
        for name in ("language", "engine", "rows", "local", "complete", "incompatible", "sidecar"):
            expected[name] = dict(schema=True, service="rejected")
        for name in ("unknown", "boolean", "low_dpi", "null", "null_profile", "null_json",
                     "invalid_profile", "invalid_extension"):
            expected[name] = dict(schema=False, service="rejected")
        self.assertEqual(report["cases"], expected)
        for private in ("fixture.pdf", "existing.txt", "sentinel", "job_id", "synthetic"):
            self.assertNotIn(private, json.dumps(report))
