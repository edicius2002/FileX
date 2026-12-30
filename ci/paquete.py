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


def comprobar_certificacion(ejecutar, cli, env, base, motores):
    """Exercise the installed CLI with a fresh cache, an import and a cache hit."""
    informe = base / "certificacion.json"
    resumen = {}
    for fase, opciones in (
        ("local", ["--repetir", "--exportar", informe]),
        ("importar", ["--importar", informe]),
        ("reutilizar", []),
    ):
        if fase == "importar":
            env["FILEX_CACHE_DIR"] = str(base / "segunda-cache")
        resultado = json.loads(ejecutar(cli, "certificar", "--json", "--timeout", "210",
                                       *opciones, timeout=3600))
        if set(resultado["motores"]) != set(motores):
            raise RuntimeError(f"{fase}: se necesitan los seis motores")
        medidas = {}
        for nombre, motor in resultado["motores"].items():
            filas = motor["aristas"]
            if not filas or len(filas) != motores[nombre]["total"]:
                raise RuntimeError(f"{fase}: catálogo incompleto de {nombre}")
            if fase == "reutilizar" and (motor["evaluadas"] or motor["reutilizadas"] != len(filas)):
                raise RuntimeError(f"{nombre} no reutilizó todos los resultados")
            for par, fila in filas.items():
                if fila["importada"] != (fase != "local"):
                    raise RuntimeError(f"{fase}: origen inesperado de {nombre} {par}")
                medidas[nombre, par] = (fila["veredicto"], fila["cobertura"])
        if fase == "local":
            resumen = medidas
        elif medidas != resumen:
            raise RuntimeError(f"{fase}: cambiaron los veredictos o la cobertura")
        print(f"{fase} · {len(medidas)} aristas", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sin-red", action="store_true")
    parser.add_argument("--certificar", action="store_true",
                        help="medir los seis motores y verificar la importación y reutilización")
    parser.add_argument("--guardar-en", type=Path, metavar="DIRECTORIO",
                        help="conservar el wheel verificado sin reemplazar archivos")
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

        def ejecutar(*orden, timeout=180):
            return subprocess.check_output(orden, env=env, cwd=base, text=True,
                                           encoding="utf-8", timeout=timeout).strip()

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
        # El escritorio distribuido arranca con -I en el directorio del usuario.
        # El experimento de R4 debe permanecer optativo aun si está roto.
        (base / "filex.py").write_text("raise RuntimeError('shadowed package')\n", "utf-8")
        with (paquete.parent / "filex_r4.py").open("x", encoding="utf-8") as stub:
            stub.write("raise ImportError('incompatible extension')\n")
        ejecutar(python, "-I", "-X", "utf8", "-m", "filex.escritorio", "--help")
        ejecutar(python, "-I", "-c", "import filex.escritorio, filex.mcp, filex.cli")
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
        if args.certificar:
            if not all(inventario["motores"][m]["disponible"] for m in esperados):
                raise RuntimeError("se necesitan los seis motores disponibles")
            comprobar_certificacion(ejecutar, cli, env, base, inventario["motores"])
        if args.guardar_en:
            args.guardar_en.mkdir(parents=True, exist_ok=True)
            destino = args.guardar_en / wheel.name
            with wheel.open("rb") as fuente_wheel, destino.open("xb") as salida:
                shutil.copyfileobj(fuente_wheel, salida)
            print(destino)


if __name__ == "__main__":
    main()
