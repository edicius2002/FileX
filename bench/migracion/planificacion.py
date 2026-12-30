"""Compare public planning results on a fixed, engine-free inventory."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from time import perf_counter

from filex.grafo import Grafo
from filex.motores import FFmpeg, Ghostscript, ImageMagick
from filex.motor_contenedor import CalibreEnContenedor, LibreOfficeEnContenedor, PandocEnContenedor


def huella(decision):
    data = json.dumps(asdict(decision), sort_keys=True, allow_nan=False)
    return sha256(data.encode()).hexdigest()


def inventario():
    adapters = (ImageMagick, Ghostscript, FFmpeg, LibreOfficeEnContenedor,
                PandocEnContenedor, CalibreEnContenedor)
    # Keep adapter priority. Some static declarations iterate over sets, so
    # freeze their order before measuring tie-breaking in separate processes.
    return [edge for cls in adapters
            for edge in sorted(cls()._aristas(), key=lambda a: a.clave)]


def medir():
    edges = inventario()
    inventory = json.dumps([asdict(edge) for edge in edges], sort_keys=True, allow_nan=False)
    graph = Grafo(edges)
    origins = sorted({edge.origen for edge in edges})
    targets = sorted({edge.destino for edge in edges})
    results = {}
    elapsed = 0
    for origin in origins:
        for target in targets:
            start = perf_counter()
            decision = graph.camino(origin, target)
            elapsed += perf_counter() - start
            results[f"{origin}>{target}"] = huella(decision)

    samples = []
    for _ in range(7):
        start = perf_counter()
        for _ in range(20):
            graph.camino("png", "webp")
        samples.append((perf_counter() - start) * 1000 / 20)
    return dict(edges=len(edges), inventory_sha256=sha256(inventory.encode()).hexdigest(),
                decisions=results, matrix_ms=elapsed*1000,
                png_webp_ms=median(samples))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--base", type=Path)
    opts = parser.parse_args()
    result = medir()
    if opts.base:
        base = json.loads(opts.base.read_text("utf8"))
        if base.get("inventory_sha256") != result["inventory_sha256"]:
            parser.error("Incompatible inventory")
        previous, current = base["decisions"], result["decisions"]
        changed = sorted(k for k in previous.keys() | current.keys() if previous.get(k) != current.get(k))
        if changed:
            parser.error(f"Planning changed for {len(changed)} pairs: {changed[:8]}")
    with opts.salida.open("x", encoding="utf8") as f:
        json.dump(result, f, sort_keys=True)
    print(len(result["decisions"]), "pairs", {k:v for k,v in result.items() if k != "decisions"})


if __name__ == "__main__":
    main()
