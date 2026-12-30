"""Record the actual engine discovery of one reference case, outside its public JSON."""
import json
from contextlib import contextmanager
from pathlib import Path
import platform
import runpy
import sys
from unittest.mock import patch

from filex import __version__, motores, perfiles, sondeo


def _motor(motor):
    result = {"motor": motor.nombre, "disponible": motor.disponible}
    if not motor.disponible:
        return result
    result["entorno"] = perfiles.entorno(motor)
    if motor.nombre.startswith("doc_"):
        result["imagen"] = motor.imagen
    certificados = getattr(motor, "certificados", {})
    edges = result["aristas"] = []
    for edge in motor.aristas:
        row = certificados.get(f"{edge.origen}>{edge.destino}")
        source = None
        if row and row["veredicto"] not in ("error", "omitida"):
            source = "importada" if row["importada"] else "local"
        edges.append(dict(origen=edge.origen, destino=edge.destino,
                          parametrizacion=edge.parametrizacion, estado=edge.estado,
                          coste=edge.coste, rasteriza=edge.rasteriza, perfil=source,
                          veredicto=row["veredicto"] if row else None))
    return result


def inventario(engines):
    return dict(version=1, filex=__version__, python=platform.python_version(),
                interprete=platform.python_implementation(), sondeo=sondeo.diagnostico(),
                motores=[_motor(m) for m in engines])


@contextmanager
def registrar(path):
    """Observe the single scan in the process constructing the graph. Never rescan."""
    original = motores.sondear_todos

    def scan(**kwargs):
        engines = original(**kwargs)
        data = inventario(engines)
        with path.open("x", encoding="utf8") as stream:
            json.dump(data, stream, ensure_ascii=False, allow_nan=False, indent=2)
            stream.write("\n")
        return engines

    with patch.object(motores, "sondear_todos", scan):
        yield


if __name__ == "__main__":
    path = Path(sys.argv.pop(1))
    module = sys.argv.pop(1)
    if module not in {"filex", "filex.watcher", "filex.mcp"}:
        raise SystemExit("Unknown reference interface")
    with registrar(path):
        runpy.run_module(module, run_name="__main__", alter_sys=True)
