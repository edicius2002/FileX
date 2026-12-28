"""Hardware-independent tests of the opt-in Windows video diagnostics."""

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import medir_nvenc, nvenc_windows


def samples():
    return [
        {
            "entrada": fmt,
            "pedido": codec,
            "coincide": True,
            "codificador": codec + "_nvenc",
        }
        for fmt, codec in (
            ("yuv420p", "h264"),
            ("yuv420p", "hevc"),
            ("yuv420p", "av1"),
            ("yuv420p10le", "av1"),
        )
    ]


class PerfilNvenc(unittest.TestCase):
    def test_strict_requires_hardware_and_complete_matrix(self):
        rows = samples()
        self.assertTrue(medir_nvenc.correcto(rows, exigir_nvenc=True))
        for invalid in ([], rows[:-1], rows[:3] + [rows[0]], rows + [rows[0]]):
            self.assertFalse(medir_nvenc.correcto(invalid, exigir_nvenc=True))
        rows[-1]["codificador"] = "libsvtav1"
        self.assertTrue(medir_nvenc.correcto(rows))
        self.assertFalse(medir_nvenc.correcto(rows, exigir_nvenc=True))
        rows[-1]["coincide"] = False
        self.assertFalse(medir_nvenc.correcto(rows))

    def test_status_for_cpu_fallback_and_hardware(self):
        with tempfile.TemporaryDirectory() as temp:
            report = Path(temp) / "result.json"
            for cpu, strict, expected in (
                (False, True, 0),
                (True, True, 1),
                (True, False, 0),
            ):
                rows = samples()
                if cpu:
                    rows[0]["codificador"] = "libx264"
                for row in rows:
                    row["veredicto"] = "ok"
                args = ["test", str(report)]
                if strict:
                    args.append("--exigir-nvenc")
                data = {"resultados": rows, "nvenc_verificado": not cpu}
                with (
                    patch("sys.argv", args),
                    patch.object(medir_nvenc, "medir", return_value=data),
                    patch("builtins.print"),
                ):
                    self.assertEqual(medir_nvenc.main(), expected)
                    self.assertEqual(json.loads(report.read_bytes()), data)

    def test_rejects_a_mismatched_binary_before_changing_the_environment(self):
        with (
            tempfile.TemporaryDirectory() as temp,
            patch.dict(os.environ, {}, clear=True),
        ):
            folder = Path(temp)
            names = ("ffmpeg.exe", "ffprobe.exe")
            for name in names:
                (folder / name).write_bytes(b"fixture")
            pins = dict.fromkeys(names, hashlib.sha256(b"fixture").hexdigest())
            with patch.object(nvenc_windows, "CHECKSUMS", pins):
                (folder / names[1]).write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    nvenc_windows.configure(folder)
                self.assertNotIn("GPU_LIBRE_MIN_MIB", os.environ)
                self.assertNotIn("PATH", os.environ)
                (folder / names[1]).write_bytes(b"fixture")
                nvenc_windows.configure(folder)
                self.assertEqual(os.environ["GPU_LIBRE_MIN_MIB"], "4096")
                self.assertEqual(os.environ["GPU_GUARD"], "abortar")
                self.assertEqual(os.environ["FILEX_FFMPEG"], str(folder / names[0]))
                self.assertEqual(os.environ["PATH"].split(os.pathsep)[0], str(folder))

    def test_only_reports_known_encoder_metadata(self):
        for name in ("av1_nvenc", "libx265"):
            comment = f"filex.codec={name}; filex.degradado_de=hevc_nvenc rc=-40"
            raw = json.dumps({"format": {"tags": {"comment": comment}}})
            with patch("subprocess.check_output", return_value=raw):
                self.assertEqual(nvenc_windows.selected_encoder("out.mp4"), name)
        for comment in ("av1_nvenc", "filex.codec=untrusted"):
            raw = json.dumps({"format": {"tags": {"comment": comment}}})
            with (
                patch("subprocess.check_output", return_value=raw),
                self.assertRaises(ValueError),
            ):
                nvenc_windows.selected_encoder("out.mp4")
