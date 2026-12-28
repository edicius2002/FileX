"""Check the selected encoder and controlled NVENC diagnostics without a GPU."""

import io
import json
import subprocess
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import Mock, patch

from filex import cli, gpu, servicio
from filex.grafo import Arista
from filex.nucleo import Conversion, Salto


class DiagnosticoVideo(unittest.TestCase):
    def probe(self, msg):
        result = subprocess.CompletedProcess([], 4294967256, msg)
        with patch.object(gpu.subprocess, "run", return_value=result):
            ok, rc, reason = gpu._sondear("hevc_nvenc")
        self.assertFalse(ok)
        self.assertEqual(rc, -40)
        return reason

    def test_required_and_installed_versions_are_not_confused(self):
        reason = self.probe(
            b"[hevc_nvenc] Driver does not support the required nvenc API version. "
            b"Required: 13.1 Found: 13.0\r\n"
            b"The minimum required Nvidia driver for nvenc is 610.00 or newer\n"
            b"private/path.mp4"
        )
        self.assertIn("requiere la API NVENC 13.1", reason)
        self.assertIn("ofrece 13.0", reason)
        self.assertIn("610.00", reason)
        self.assertNotIn("private", reason)

    def test_missing_driver_version_is_not_guessed(self):
        msg = b"Driver does not support the required nvenc API version. Required: 14.0 Found: 12.2"
        reason = self.probe(msg)
        self.assertIn("14.0", reason)
        self.assertIn("12.2", reason)
        self.assertNotIn("610", reason)

    def test_unrecognized_error_is_not_relayed(self):
        self.assertNotIn("private", self.probe(b"Cannot load private/dll"))
        reason = self.probe(b"Out of memory. Required: 13.1 Found: 13.0")
        self.assertIn("memoria", reason)
        self.assertNotIn("API", reason)

    def test_cli_and_service_report_same_encoder_without_raw_stderr(self):
        step = Salto(
            Arista("mkv", "mp4", "ffmpeg"), rc=0, veredicto="ok", err="private"
        )
        conv = Conversion("in.mkv", "out.mp4", saltos=[step], ok=True)
        self.assertNotIn("video", servicio._resumen_conversion(conv))
        step.video = {
            "codec_video_real": "libx265",
            "nvenc": False,
            "degradado_de": "hevc_nvenc",
            "degradado_rc": -40,
            "degradado_motivo": "motivo de prueba",
        }
        self.assertEqual(servicio._resumen_conversion(conv)["video"], step.video)
        fx = Mock()
        fx.convertir.return_value = conv
        args = SimpleNamespace(
            params=None,
            pagina=None,
            fotograma=None,
            entrada=conv.entrada,
            salida=conv.salida,
            timeout=30,
            json=True,
            verboso=False,
        )
        for mode in (True, False):
            args.json = mode
            with redirect_stdout(io.StringIO()) as capture:
                self.assertEqual(cli._convertir(fx, args), 0)
            text = capture.getvalue()
            self.assertNotIn("private", text)
            self.assertIn("libx265", text)
            self.assertIn("motivo de prueba", text)
            if mode:
                self.assertEqual(json.loads(text)["saltos"][0]["video"], step.video)
