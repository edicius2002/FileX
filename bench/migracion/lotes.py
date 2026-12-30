"""Short, serial benchmark of FileX CLI batches. Run with --salida NEW.json.

One warm-up of four images per worker count, then three balanced rounds
each at 10 and 50. RAM and CPU headroom refer to the host. Sampled RSS
covers the CLI tree and can miss short-lived children or double-count
shared pages. The CLI exposes order for the first five outputs only.
"""
import argparse
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import platform
import shutil
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter

from .latencia import CONTROLES, ROOT, comprobar, revisar_lote, validar_archivo
from .rapido import cotejar

WORKERS = (1, 2, 4)
SIZES = (10, 50)
MIN_RAM = 3 * 2**30


def calendario():
    for workers in WORKERS:
        yield 4, 0, workers
    for n in SIZES:
        for i in range(len(WORKERS)):
            for workers in WORKERS[i:] + WORKERS[:i]:
                yield n, i + 1, workers


def validar(data, out, targets, digest):
    revisar_lote(data, len(targets))
    if (data["estado"] != "completed" or data["n"] != len(targets) or data["fallos"]
            or any(v for k, v in data["veredictos"].items() if k != "ok")
            or not math.isfinite(data["ms"]) or data["ms"] <= 0
            or Path(data["directorio_salida"]) != out
            or list(map(Path, data["primeras_rutas"])) != targets[:5]):
        raise ValueError("Unexpected batch response or order")
    cotejar(out, targets, digest)


def resumen(rows):
    if [(r["n"], r["ronda"], r["trabajadores"]) for r in rows] != list(calendario()):
        raise ValueError("Incomplete or unordered measurements")
    if any(r["ram_libre_bytes"] < MIN_RAM or not r["muestras"] for r in rows):
        raise ValueError("Insufficient RAM or missing samples")
    summary = []
    for n in SIZES:
        for w in WORKERS:
            sample = [r for r in rows if r["n"] == n and r["trabajadores"] == w]
            summary.append(dict(n=n, trabajadores=w,
                                pared_ms=median(r["pared_ms"] for r in sample),
                                trabajo_ms=median(r["trabajo_ms"] for r in sample),
                                rss_bytes=max(r["rss_bytes"] for r in sample),
                                ram_libre_bytes=min(r["ram_libre_bytes"] for r in sample),
                                cpu_libre_pct=min(r["cpu_libre_pct"] for r in sample)))
    return summary


def ejecutar(psutil, root, folder, args, deadline):
    folder.mkdir()
    tmp = folder / "tmp"
    tmp.mkdir()
    env = dict(os.environ, TEMP=str(tmp), TMP=str(tmp), TMPDIR=str(tmp),
               MAGICK_OCL_DEVICE="OFF", CUDA_VISIBLE_DEVICES="", PYTHONDONTWRITEBYTECODE="1",
               FILEX_CACHE_DIR=str(folder / "cache"), FILEX_CERROJO_DIR=str(folder / "locks"))
    command = [sys.executable, "-B", "-X", "utf8", "-m", "filex", "--raiz", str(root), *args, "--json"]
    free = psutil.virtual_memory().available
    if free < MIN_RAM or perf_counter() >= deadline:
        raise RuntimeError("Insufficient RAM or time budget")
    peak = samples = 0
    response = folder / "response.json"
    with response.open("xb") as out, (folder / "stderr.log").open("xb") as err:
        psutil.cpu_percent()
        start = perf_counter()
        limit = min(deadline, start + 600)
        proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=out, stderr=err)
        try:
            cli = psutil.Process(proc.pid)
            while proc.poll() is None:
                free = min(free, psutil.virtual_memory().available)
                if free < MIN_RAM:
                    raise RuntimeError("Less than 3 GiB of available RAM")
                if perf_counter() >= limit:
                    raise TimeoutError("Time budget exhausted")
                try:
                    rss = cli.memory_info().rss
                    for child in cli.children(recursive=True):
                        try:
                            rss += child.memory_info().rss
                        except psutil.NoSuchProcess:
                            pass
                    peak = max(peak, rss)
                    samples += 1
                except psutil.NoSuchProcess:
                    break
                try:
                    proc.wait(timeout=0.1)
                except subprocess.TimeoutExpired:
                    pass
            code = proc.wait(timeout=max(0, limit - perf_counter()))
        finally:
            if proc.poll() is None:
                try:
                    children = psutil.Process(proc.pid).children(recursive=True)
                except psutil.NoSuchProcess:
                    children = []
                proc.kill()
                for child in children:
                    try:
                        child.kill()
                    except psutil.NoSuchProcess:
                        pass
                proc.wait()
        end = perf_counter()
        idle = round(100 - psutil.cpu_percent(), 1)
    if code or end > limit or not peak:
        raise RuntimeError(f"CLI failed, exceeded deadline or lacked RSS samples (exit {code})")
    return json.loads(response.read_text("utf8")), dict(
        pared_ms=round((end - start) * 1000, 3), muestras=samples, rss_bytes=peak,
        ram_libre_bytes=min(free, psutil.virtual_memory().available), cpu_libre_pct=idle)


def medir(root, psutil):
    deadline = perf_counter() + 1200
    raw = (ROOT / "corpus/imagen/alpha.png").read_bytes()
    source_hash = sha256(raw).hexdigest()
    if source_hash != "1e0ea1fb03488afd1dd3e5335fdc27ebfafdceca4f74a242110967269235dc81":
        raise ValueError("Materialize the original alpha.png fixture with Git LFS")
    # Input order deliberately differs from lexicographic directory order.
    inputs = [root / f"{i:03d}.png" for i in reversed(range(max(SIZES)))]
    for path in inputs:
        path.write_bytes(raw)
    golden = root / "control.webp"
    data, _ = ejecutar(psutil, root, root / "control", ["convertir", inputs[0], golden], deadline)
    step, = data["saltos"]
    if not data["ok"] or step["motor"] != "imagemagick" or step["rc"] or step["sobrantes"]:
        raise ValueError("Unexpected control conversion")
    comprobar(data["veredicto"], step["cobertura"])
    props = validar_archivo(golden, "webp")
    if props != dict(ancho=200, alto=200, tiene_alfa=True, n_imagenes=1):
        raise ValueError("Unexpected control properties")
    expected = sha256(golden.read_bytes()).hexdigest()
    rows = []
    for n, i, workers in calendario():
        tag = f"{n}-{i}-{workers}"
        print(tag, file=sys.stderr, flush=True)
        out = root / f"outputs-{tag}"
        out.mkdir()
        args = ["lote", "webp", out, *inputs[:n], "--trabajadores", str(workers)]
        data, stats = ejecutar(psutil, root, root / tag, args, deadline)
        targets = [out / path.with_suffix(".webp").name for path in inputs[:n]]
        validar(data, out, targets, expected)
        row = dict(n=n, ronda=i, trabajadores=workers, trabajo_ms=data["ms"], **stats)
        rows.append(row)
        with (root / "validated.jsonl").open("a", encoding="utf8") as stream:
            print(json.dumps(row), file=stream)
    return dict(plataforma=platform.system(), python=platform.python_version(),
                psutil=psutil.__version__, motor="imagemagick", controles=list(CONTROLES),
                entrada_sha256=source_hash, salida_sha256=expected, propiedades=props,
                resumen=resumen(rows), mediciones=rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    output = parser.parse_args(argv).salida
    if output.exists():
        raise FileExistsError(output)
    import psutil  # Required only for a live run, including its memory guard.

    output.parent.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix="fx-r3-", dir=output.parent)).resolve()
    try:
        report = medir(root, psutil)
        with output.open("x", encoding="utf8") as stream:
            json.dump(report, stream, indent=2, allow_nan=False)
    except BaseException:
        print(f"Evidence retained in {root}", file=sys.stderr)
        raise
    shutil.rmtree(root)


if __name__ == "__main__":
    main()
