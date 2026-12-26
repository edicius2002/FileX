"""Lanzadores de Windows en un clon temporal, sin Conda, Docker ni descargas."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RAIZ = Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform == "win32", "PowerShell de Windows")
class InstalacionWindows(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory(prefix="filex prueba ")
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.clon = self.raiz / "clon"
        self.clon.mkdir()
        for nombre in ("filex.ps1", "preparar-filex.ps1"):
            shutil.copyfile(RAIZ / nombre, self.clon / nombre)

    def ejecutar(self, script, *args):
        entorno = os.environ.copy()
        # Un segundo intérprete en PATH no se debe concatenar con el primero.
        otro = self.raiz / "otro"
        otro.mkdir()
        (otro / "python.exe").touch()
        entorno["PATH"] = os.pathsep.join([str(Path(sys.executable).parent),
                                           str(otro), entorno["PATH"]])
        entorno.pop("PYTHONPATH", None)
        return subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy",
             "RemoteSigned", "-File", str(self.clon / script), *args],
            cwd=self.raiz, env=entorno, capture_output=True, timeout=30)

    def test_lanzador_usa_el_clon_y_conserva_directorio_y_argumentos(self):
        # Un archivo homónimo junto a los documentos no debe sustituir el paquete.
        (self.raiz / "filex.py").write_text("raise SystemExit(87)\n")
        paquete = self.clon / "filex"
        paquete.mkdir()
        (paquete / "__init__.py").touch()
        (paquete / "__main__.py").write_text(
            "import json, os, sys\nprint(json.dumps([os.getcwd(), *sys.argv[1:]]))\n")
        args = ["plan", "un archivo.mp4", "salida.wav"]
        resultado = self.ejecutar("filex.ps1", *args)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertTrue(resultado.stdout, resultado.stderr)
        directorio, *recibidos = json.loads(resultado.stdout)
        self.assertTrue(self.raiz.samefile(directorio))
        self.assertEqual(recibidos, args)

    def test_plantilla_mcp_usa_lanzador_y_raiz_separada(self):
        plantilla = (RAIZ / ".mcp.json.ejemplo").read_text(encoding="utf-8")
        config = json.loads(plantilla.replace("<RAIZ>", self.clon.as_posix())
                            .replace("<ARCHIVOS>", self.raiz.as_posix()))["mcpServers"]["filex"]
        paquete = self.clon / "filex"
        paquete.mkdir()
        (paquete / "__init__.py").touch()
        (paquete / "mcp.py").write_text(
            "import json, sys\nprint(json.dumps(sys.argv[1:]))\n")
        entorno = os.environ.copy()
        entorno["PATH"] = str(Path(sys.executable).parent) + os.pathsep + entorno["PATH"]
        resultado = subprocess.run([config["command"], *config["args"]], cwd=self.raiz,
                                   env=entorno, capture_output=True, timeout=30)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout), ["--raiz", self.raiz.as_posix()])

    def preparar_simulado(self, *args, ausente=None, descarga=False):
        entorno = self.clon / ".venv-motores"
        (entorno / "ImageMagick").mkdir(parents=True)
        (entorno / "python.exe").touch()
        if not descarga:
            (entorno / "ImageMagick" / "magick.exe").touch()
        (self.clon / "simular.ps1").write_text(
            "param([switch]$Documentos, [string]$Importar, [string]$Exportar)\n"
            "function docker.exe { $global:LASTEXITCODE = 0; 'existe' }\n"
            "function curl.exe {\n"
            "    $destino = $args[$args.IndexOf('--output') + 1]\n"
            "    Set-Content -LiteralPath $destino -Value parcial\n"
            "    $global:LASTEXITCODE = 28\n"
            "}\n"
            "& (Join-Path $PSScriptRoot 'preparar-filex.ps1') @PSBoundParameters\n"
            "exit $LASTEXITCODE\n")
        datos = {nombre: {"disponible": nombre != ausente}
                 for nombre in ("ffmpeg", "ghostscript", "imagemagick", "doc_calibre",
                                "doc_libreoffice", "doc_pandoc")}
        inventario = json.dumps({"motores": datos})
        (self.clon / "filex.ps1").write_text(
            "if ($args[0] -eq 'motores') {\n"
            f"    '{inventario}'\n"
            "} else {\n"
            "    $args | Set-Content -Encoding ASCII -LiteralPath argumentos.txt\n"
            "}\nexit 0\n")
        return self.ejecutar("simular.ps1", *args)

    def test_descarga_interrumpida_no_se_considera_un_archivo_completo(self):
        resultado = self.preparar_simulado(descarga=True)
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn(b"Fallo al descargar", resultado.stderr)
        self.assertFalse(list((self.clon / ".venv-motores").glob("*.7z")))

    def test_documentos_requiere_los_tres_motores_de_la_imagen(self):
        resultado = self.preparar_simulado("-Documentos", ausente="doc_pandoc")
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn(b"doc_pandoc", resultado.stderr)
        self.assertFalse((self.raiz / "argumentos.txt").exists())

    def test_preparacion_incompleta_no_certifica(self):
        resultado = self.preparar_simulado(ausente="ffmpeg")
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn(b"ffmpeg", resultado.stderr)
        self.assertFalse((self.raiz / "argumentos.txt").exists())

    def test_preparacion_reutiliza_informe_y_exporta(self):
        resultado = self.preparar_simulado("-Importar", "base uno.json", "-Exportar", "nuevo.json")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual((self.raiz / "argumentos.txt").read_text().splitlines(),
                         ["certificar", "--importar", "base uno.json", "--completar",
                          "--exportar", "nuevo.json"])
