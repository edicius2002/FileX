"""Construye e instala el wheel en un entorno temporal independiente.

Con setuptools>=77 y wheel ya instalados, --sin-red evita consultar el índice.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sin-red", action="store_true")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    with TemporaryDirectory(prefix="filex paquete ") as temporal:
        base = Path(temporal)
        fuente = base / "fuente"
        shutil.copytree(repo / "filex", fuente / "filex",
                        ignore=shutil.ignore_patterns("__pycache__"))
        for nombre in ("README.md", "LICENSE", "pyproject.toml"):
            shutil.copy2(repo / nombre, fuente)
        version = tomllib.loads((fuente / "pyproject.toml").read_text("utf-8"))["project"]["version"]
        env = dict(os.environ, FILEX_CACHE_DIR=str(base / "cache"), PYTHONUTF8="1")
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)

        def ejecutar(*orden):
            return subprocess.check_output(orden, env=env, cwd=base, text=True,
                                           encoding="utf-8", timeout=180).strip()

        opciones = ["--no-index", "--no-build-isolation"] if args.sin_red else []
        ejecutar(sys.executable, "-m", "pip", "wheel", "--no-deps", *opciones, str(fuente))
        wheel, = base.glob("filex-*.whl")
        ejecutar(sys.executable, "-m", "venv", "aislado")
        win = sys.platform == "win32"
        binarios = base / "aislado" / ("Scripts" if win else "bin")
        python = binarios / ("python.exe" if win else "python")
        cli = binarios / ("filex.exe" if win else "filex")
        ejecutar(python, "-m", "pip", "install", "--no-index", "--no-deps", str(wheel))
        if ejecutar(cli, "--version") != f"filex {version}":
            raise RuntimeError("el paquete y la CLI declaran versiones distintas")
        paquete = Path(ejecutar(python, "-I", "-c",
                                "import filex; print(filex.__file__)")).parent
        if not paquete.is_relative_to(base / "aislado"):
            raise RuntimeError("se ha importado FileX desde fuera del entorno nuevo")
        originales = sorted((fuente / "filex" / "sondeo").glob("*.json"))
        if not originales:
            raise RuntimeError("faltan los sondeos de referencia")
        for original in originales:
            if (paquete / "sondeo" / original.name).read_bytes() != original.read_bytes():
                raise RuntimeError(f"sondeo alterado en el paquete: {original.name}")
        inventario = json.loads(ejecutar(cli, "motores", "--json"))
        esperados = {"ffmpeg", "imagemagick", "ghostscript", "doc_pandoc",
                     "doc_libreoffice", "doc_calibre"}
        if not esperados <= inventario["motores"].keys():
            raise RuntimeError("faltan adaptadores en la instalación")
        print(f"{wheel.name} instalado, CLI operativa y {len(originales)} sondeos íntegros")


if __name__ == "__main__":
    main()
