"""Offline checks for the monitored NVENC benchmark scripts."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import nvenc_largo, nvenc_termico


class MonitoredEncoder(unittest.TestCase):
    def test_memory_and_temperature_limits(self):
        with patch("subprocess.check_output") as probe:
            probe.return_value = b"4096, 81, 100\n"
            self.assertEqual(nvenc_largo.sample(), (4096, 81, 100))
            for raw in (b"4095, 60, 0", b"6000, 82, 10", b"6000, N/A, 0"):
                probe.return_value = raw
                with (
                    self.subTest(raw=raw),
                    self.assertRaises((RuntimeError, ValueError)),
                ):
                    nvenc_largo.sample()

    def test_decoded_frame_count_is_required(self):
        stream = {
            "codec_name": "hevc",
            "width": 3840,
            "height": 2160,
            "pix_fmt": "yuv420p",
            "nb_read_frames": "120",
        }
        with patch.object(
            nvenc_largo, "run", return_value=json.dumps({"streams": [stream]})
        ):
            nvenc_largo.verify("sample.mp4", "hevc", 3840, 120)
            with self.assertRaises(ValueError):
                nvenc_largo.verify("sample.mp4", "hevc", 3840, 121)

    def test_stop_encoder_if_monitor_fails(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(
                nvenc_termico,
                "sample",
                side_effect=[(5000, 60, 0), RuntimeError("telemetry")],
            ),
            patch("subprocess.Popen") as popen,
        ):
            process = popen.return_value.__enter__.return_value
            process.poll.return_value = None
            with self.assertRaisesRegex(RuntimeError, "telemetry"):
                nvenc_termico.load(Mock(), Path(folder), 180)
            process.kill.assert_called_once()
            process.wait.assert_called_once_with(timeout=5)
            cmd = popen.call_args.args[0]
            self.assertEqual(cmd[cmd.index("-frames:v") + 1], "10800")
            self.assertIn("hevc_nvenc", cmd)
