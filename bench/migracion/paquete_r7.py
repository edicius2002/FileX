"""Comprueba el wheel de R7 sin red. Usa pip>=22.3, setuptools>=77 y wheel locales."""
from importlib import metadata
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def comprobar_instalacion():
    """Se ejecuta con -I en un entorno sin pip ni paquetes auxiliares."""
    from filex import servicio
    from filex.nucleo import FileX
    from filex.servicio import (COMPLETADO, FALLIDO, FALLOS_POR_PAGINA,
                                MAX_REINTENTOS, ErrorLote, Servicio, Trabajos)

    paquete = Path(servicio.__file__).resolve().parent
    if not paquete.is_relative_to(Path(sys.prefix).resolve()):
        raise RuntimeError(f"Servicio ajeno al entorno: {paquete}")
    instalados = [dist.name for dist in metadata.distributions()]
    if instalados != ["filex"] or metadata.requires("filex"):
        raise RuntimeError(f"Dependencias inesperadas: {instalados}, {metadata.requires('filex')}")
    trabajos = Trabajos(str(Path.cwd() / "trabajos"))
    servicio_instalado = Servicio(FileX([os.getcwd()], [os.getcwd()]), trabajos)
    if servicio_instalado.trabajos is not trabajos:
        raise RuntimeError("Servicio no conserva el registro de trabajos")
    # R7.5. La CLI y el catálogo deben cargar incluso con los modelos ausentes.
    from filex import cli, mcp, ocr
    import json

    herramientas = json.loads(mcp.catalogo_serializado(servicio_instalado.fx))
    campos = next(h for h in herramientas if h["name"] == "ocr")["inputSchema"]["properties"]
    if (campos["experimental"]["enum"] != list(ocr.EXPERIMENTALES)
            or campos["campo_agn"]["enum"] != list(ocr.CAMPOS_AGN)):
        raise RuntimeError("Catálogo experimental incompleto en el wheel")
    parser = cli.construir_parser()
    for modo in ocr.EXPERIMENTALES:
        args = parser.parse_args(["ocr", "entrada.png", "texto.txt", "--experimental", modo])
        ocr.validar(args.entrada, args.salida, experimental=args.experimental)
    visor = Path(__file__).resolve().parents[2] / "filex" / "visor_chino.html"
    if (paquete / visor.name).read_bytes() != visor.read_bytes():
        raise RuntimeError("Visor alterado en el paquete")
    print("filex.servicio instalado, Servicio y Trabajos operativos, visor íntegro, 0 dependencias")


def main():
    repo = Path(__file__).resolve().parents[2]
    with TemporaryDirectory(prefix="filex r7 ") as temporal:
        base = Path(temporal)
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "PIP_"))}
        env.update(PIP_CONFIG_FILE=os.devnull, PIP_NO_INDEX="1", PIP_DISABLE_PIP_VERSION_CHECK="1",
                   FILEX_CACHE_DIR=str(base / "cache"), PYTHONUTF8="1")

        def ejecutar(*orden):
            subprocess.run(orden, cwd=base, env=env, check=True, timeout=300)

        # CI copia las fuentes a una carpeta temporal, construye e instala el wheel
        # y comprueba la versión, la CLI, los adaptadores y los sondeos JSON.
        ejecutar(sys.executable, "-I", "-X", "utf8", repo / "ci" / "paquete.py",
                 "--sin-red", "--guardar-en", base)
        wheel, = base.glob("filex-*.whl")
        ejecutar(sys.executable, "-I", "-m", "venv", "--without-pip", "limpio")
        python = base / "limpio" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        ejecutar(sys.executable, "-I", "-m", "pip", "--python", python, "install",
                 "--no-index", "--no-deps", wheel)
        ejecutar(python, "-I", "-X", "utf8", Path(__file__).resolve(), "--instalado")


if __name__ == "__main__":
    if sys.argv[1:] == ["--instalado"]:
        comprobar_instalacion()
    else:
        main()
