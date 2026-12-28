"""Hardware-free checks for explicit compression profiles."""

import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from filex import motores
from scripts import nvenc_windows


class VideoProfiles(unittest.TestCase):
    def setUp(self):
        self.ffmpeg = motores.FFmpeg()
        self.probe = self.enterContext(patch("filex.motores.gpu.capacidad"))

    def test_profiles_select_quality_for_actual_encoder(self):
        defaults = {"hevc": 28, "h264": 30, "av1": 30}
        for hardware in (True, False):
            self.probe.return_value = hardware, 0, "no hardware"
            for codec, base in defaults.items():
                for target in ("mp4", "mkv"):
                    for profile, difference in (
                        ("calidad", -4),
                        ("equilibrio", 0),
                        ("reduccion", 4),
                    ):
                        with self.subTest(
                            codec=codec,
                            profile=profile,
                            hardware=hardware,
                            target=target,
                        ):
                            args, info = self.ffmpeg.orden(
                                "src.mov",
                                f"dst.{target}",
                                {"codec_video": codec, "perfil_video": profile},
                            )
                            self.assertEqual(info["perfil_video"], profile)
                            self.assertEqual(
                                info["calidad_constante"], base + difference
                            )
                            self.assertEqual(info["nvenc"], hardware)
                            flag = "-cq" if hardware else "-crf"
                            self.assertEqual(
                                args[args.index(flag) + 1], str(base + difference)
                            )
                            self.assertNotIn("-crf" if hardware else "-cq", args)
                            self.assertEqual(args[args.index("-map") + 1], "0")

    def test_equilibrio_keeps_original_command(self):
        self.probe.return_value = False, 0, "no hardware"
        for codec in ("h264", "hevc", "av1"):
            pedido = {"codec_video": codec}
            original, info = self.ffmpeg.orden("src.mov", "dst.mp4", pedido)
            self.assertNotIn("perfil_video", info)
            args, _ = self.ffmpeg.orden(
                "src.mov", "dst.mp4", {**pedido, "perfil_video": "equilibrio"}
            )
            self.assertEqual(args, original)

    def test_rejects_invalid_requests_before_probing(self):
        defaults = {"codec_video": "hevc", "perfil_video": "calidad"}
        for invalid in (
            {"codec_video": ""},
            {"codec_video": "vp9"},
            {"codec_video": 5},
            {"perfil_video": []},
            {"perfil_video": None},
            {"perfil_video": "fast"},
            {"crf": 0},
            {"bitrate_video": 0},
            {"copia": True},
            {"fotograma": 1},
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.ffmpeg.orden("src.mov", "dst.mp4", {**defaults, **invalid})
        for target in ("gif", "mp3", "avi", "webm"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                self.ffmpeg.orden("src.mov", f"dst.{target}", defaults)
        self.probe.assert_not_called()

    def test_find_pinned_build_when_portable_install_is_absent(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(os.environ, {}, clear=True),
        ):
            folder = Path(tmp)
            with (
                patch.object(nvenc_windows, "BIN", folder / "missing"),
                patch.dict(os.environ, {"PATH": str(folder)}),
            ):
                for name in nvenc_windows.CHECKSUMS:
                    (folder / name).write_bytes(b"fixture")
                with self.assertRaises(ValueError):
                    nvenc_windows.locate()
                self.assertNotIn("FILEX_FFMPEG", os.environ)
                pins = dict.fromkeys(
                    nvenc_windows.CHECKSUMS, hashlib.sha256(b"fixture").hexdigest()
                )
                with patch.object(nvenc_windows, "CHECKSUMS", pins):
                    self.assertEqual(nvenc_windows.locate(), folder)
                    self.assertNotIn("FILEX_FFMPEG", os.environ)

    def test_windows_profile_passes_named_request_and_reuses_pinned_probe(self):
        args = [
            "nvenc_windows",
            "in.mkv",
            "out.mp4",
            "--codec",
            "hevc",
            "--perfil",
            "reduccion",
            "--json",
        ]
        folder = Path("pinned")
        with (
            patch("filex.cli.main", return_value=0) as run,
            patch.object(nvenc_windows, "configure", return_value=folder),
            patch.object(
                nvenc_windows, "selected_encoder", return_value="hevc_nvenc"
            ) as probe,
            patch("sys.platform", "win32"),
            patch("sys.argv", args),
            patch("builtins.print"),
        ):
            self.assertEqual(nvenc_windows.main(), 0)
        command = run.call_args.args[0]
        self.assertIn("--json", command)
        self.assertEqual(
            json.loads(command[command.index("--params") + 1]),
            {"codec_video": "hevc", "perfil_video": "reduccion"},
        )
        probe.assert_called_once_with("out.mp4", folder)

    def test_corrupt_private_install_is_not_ignored(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.dict(os.environ, {}, clear=True),
        ):
            folder = Path(tmp)
            private = folder / "portable"
            private.mkdir()
            for name in nvenc_windows.CHECKSUMS:
                (folder / name).write_bytes(b"fixture")
                (private / name).write_bytes(b"incorrect")
            pins = dict.fromkeys(
                nvenc_windows.CHECKSUMS, hashlib.sha256(b"fixture").hexdigest()
            )
            with (
                patch.object(nvenc_windows, "BIN", private),
                patch.object(nvenc_windows, "CHECKSUMS", pins),
                patch.dict(os.environ, {"PATH": str(folder)}),
                self.assertRaises(ValueError),
            ):
                nvenc_windows.configure()
            self.assertNotIn("FILEX_FFMPEG", os.environ)
