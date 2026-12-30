"""Lightweight CLI entry points in a fresh interpreter, without optional tools."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from filex import __version__


class ArranqueCLI(unittest.TestCase):
    def invoke(self, *args, help_only=False):
        # Simulate unavailable functionality in a clean process.
        blocked = ["filex.ocr", "filex.sidecar"]
        if help_only:
            blocked.extend(("filex.nucleo", "filex.verificador", "filex.perfiles"))
        script = f"""
import sys
sys.modules.update(dict.fromkeys({blocked!r}))
from filex.cli import main
raise SystemExit(main(sys.argv[1:]))
"""
        with tempfile.TemporaryDirectory() as folder:
            env = dict(os.environ, PATH="", PYTHONPATH="", TEMP=folder, TMP=folder,
                       TMPDIR=folder, FILEX_CACHE_DIR=folder, FILEX_CERROJO_DIR=folder)
            return subprocess.run(
                [sys.executable, "-B", "-S", "-X", "utf8", "-c", script, *args],
                capture_output=True, encoding="utf8", timeout=30,
                cwd=Path(__file__).resolve().parents[1], env=env,
            )

    def test_version_sin_nucleo(self):
        result = self.invoke("--version", help_only=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, f"filex {__version__}\n")

    def test_ayuda_global_sin_nucleo_conserva_ordenes(self):
        result = self.invoke("--help", help_only=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("convertir", "exportar-paginas", "lote", "ocr", "motores",
                        "certificar", "destinos", "plan"):
            self.assertIn(command, result.stdout)

    def test_inventario_sin_ocr(self):
        result = self.invoke("motores", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["filex"], __version__)

    def test_filex_es_la_clase_original_y_se_puede_sustituir(self):
        from filex import cli
        from filex.cli import FileX
        from filex.nucleo import FileX as Original

        self.assertIs(FileX, Original)
        for replace in (patch.object(cli, "FileX"), patch("filex.cli.FileX")):
            with replace as factory, redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["motores", "--json"]), 0)
                factory.assert_called_once_with(raices_lectura=None)
            self.assertIs(cli.FileX, Original)

    def test_parser_publico_conserva_opciones_ocr(self):
        from filex.cli import construir_parser

        args = construir_parser().parse_args([
            "ocr", "a.pdf", "b.txt", "--perfil-documental", "chino_auto",
            "--idioma", "zh-Hans+en", "--dispositivo", "cpu", "--paginas", "2-4",
        ])
        self.assertEqual((args.perfil_documental, args.idioma, args.dispositivo, args.paginas),
                         ("chino_auto", "zh-Hans+en", "cpu", "2-4"))
