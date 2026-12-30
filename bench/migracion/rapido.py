"""CPU-only, short feedback loop for the verified PNG to WebP path."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
import multiprocessing
import os
from pathlib import Path
import platform
import shutil
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

from filex import __version__, verificador
from filex.nucleo import FileX
from .estudio import perfil
from .latencia import CONTROLES, ROOT, enviar, orden, python_one, validar_archivo


def cotejar(folder, targets, expected):
    if set(folder.iterdir()) != set(targets):
        raise ValueError("Missing or unexpected output")
    for dest in targets:
        if sha256(dest.read_bytes()).hexdigest() != expected:
            raise ValueError("Output differs from verified control")


def comparar(base, current):
    keys = ("nivel", "lote", "repeticiones", "controles", "entrada_sha256", "salida_sha256",
            "motor", "python", "plataforma")
    if (current["controles"] != list(CONTROLES) or any(base[k] != current[k] for k in keys)
            or base["mediana_ms"].keys() != current["mediana_ms"].keys()):
        raise ValueError("Incompatible benchmark conditions")
    changes = {}
    for field, before in base["mediana_ms"].items():
        after = current["mediana_ms"][field]
        if any(not math.isfinite(ms) or ms <= 0 for ms in (before, after)):
            raise ValueError("Invalid measurement")
        changes[field] = round(100 * (after - before) / before, 2)
    return changes


def control(fx, source, dest):
    # Count verifier opens separately. Do not add this instrumentation to timed runs.
    opens = Counter()

    def counting_open(path, *args, **kwargs):
        fh = open(path, *args, **kwargs)
        if isinstance(path, (str, os.PathLike)) and fh.readable():
            opens[Path(path).suffix.lower()] += 1
        return fh

    with patch.object(verificador, "open", counting_open, create=True):
        python_one(fx, source, dest)
    props = validar_archivo(dest, "webp")
    if props != dict(ancho=200, alto=200, tiene_alfa=True, n_imagenes=1):
        raise ValueError("Unexpected control properties")
    return sha256(dest.read_bytes()).hexdigest(), {fmt: opens["."+fmt] for fmt in ("png", "webp")}


def round_trip(fx, inputs, digest, root):
    start = perf_counter()
    version = subprocess.run([sys.executable, "-X", "utf8", "-m", "filex", "--version"],
                             capture_output=True, check=True, timeout=30)
    startup = (perf_counter() - start) * 1000
    if version.stdout.decode("utf8").strip() != f"filex {__version__}":
        raise ValueError("Mismatched CLI version")
    with TemporaryDirectory(dir=root) as folder:
        out = Path(folder)
        start = perf_counter()
        enviar("cli", fx, None, None, None, inputs[:1], out)
        cli_ms = (perf_counter() - start) * 1000
        cotejar(out, [out / inputs[0].with_suffix(".webp").name], digest)

    usage = {}
    with TemporaryDirectory(dir=root) as folder:
        out = Path(folder)
        targets = [out / src.with_suffix(".webp").name for src in inputs]
        with perfil(usage):
            start = perf_counter()
            for src, target in zip(inputs, targets):
                python_one(fx, src, target)
            batch = (perf_counter() - start) * 1000
        cotejar(out, targets, digest)
    return dict(arranque_cli=startup, cli_una=cli_ms, lote=batch, plan=usage["plan_ms"],
                ejecucion=usage["run_ms"], verificacion=usage["verify_ms"])


def worker(root, level, n):
    os.environ.update(MAGICK_OCL_DEVICE="OFF", CUDA_VISIBLE_DEVICES="",
                      FILEX_CACHE_DIR=str(root / "cache"), FILEX_CERROJO_DIR=str(root / "locks"))
    source = ROOT / "corpus/imagen/alpha.png"
    digest = sha256(source.read_bytes()).hexdigest()
    if digest != "1e0ea1fb03488afd1dd3e5335fdc27ebfafdceca4f74a242110967269235dc81":
        raise ValueError("Materialize the original alpha.png fixture with Git LFS")
    inputs = [root / f"{i:05d}.png" for i in range(n)]
    for src in inputs:
        shutil.copyfile(source, src)
    validar_archivo(inputs[0], "png")
    start = perf_counter()
    fx = FileX([str(root)], [str(root)], entrada_unica=str(inputs[0]))
    discovery = (perf_counter() - start) * 1000
    motor = fx.motores["imagemagick"]
    if not motor.disponible:
        raise ValueError("ImageMagick unavailable")
    args = motor.orden(str(inputs[0]), "out.webp", {})
    orden(motor.nombre, args)
    if not Path(motor.ruta).samefile(shutil.which(args[0])):
        raise ValueError("Engine executable mismatch")

    expected, opens = control(fx, inputs[0], root / "control.webp")
    count = 1 if level == "L0" else 3
    rows = [round_trip(fx, inputs, expected, root) for _ in range(count)]
    metrics = {field: median(row[field] for row in rows) for field in rows[0]}
    if any(not math.isfinite(v) or v <= 0 for row in rows for v in row.values()):
        raise ValueError("Missing or invalid timing")
    data = dict(nivel=level, lote=n, repeticiones=count, python=platform.python_version(),
                plataforma=platform.system(), motor=motor.build, controles=list(CONTROLES),
                entrada_sha256=digest, salida_sha256=expected, aperturas_verificador=opens,
                inicio_filex_ms=discovery, mediana_ms=metrics, muestras_ms=rows)
    (root / "report.json").write_text(json.dumps(data), encoding="utf8")


def run(opts):
    baseline = json.loads(opts.base.read_text("utf8")) if opts.base else None
    with TemporaryDirectory(prefix="fx-quick-") as tmp:
        root = Path(tmp).resolve()
        proc = multiprocessing.get_context("spawn").Process(
            target=worker, args=(root, opts.nivel, opts.lote))
        proc.start()
        try:
            proc.join(opts.segundos)
            if proc.is_alive():
                raise TimeoutError("Time budget exhausted")
            if proc.exitcode:
                raise ValueError("No verified report from worker")
        finally:
            if proc.is_alive():
                proc.kill()
                proc.join()
            proc.close()
        data = json.loads((root / "report.json").read_text("utf8"))
    if opts.base:
        data["cambio_pct"] = comparar(baseline, data)
    report = json.dumps(data, indent=2, allow_nan=False)
    if opts.salida:
        opts.salida.parent.mkdir(exist_ok=True, parents=True)
        with opts.salida.open("x", encoding="utf8") as stream:
            print(report, file=stream)
    else:
        print(report)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nivel", choices=["L0", "L1"])
    parser.add_argument("--lote", type=int, default=10)
    parser.add_argument("--segundos", type=int)
    parser.add_argument("--salida", type=Path, help="New JSON file. Defaults to stdout.")
    parser.add_argument("--base", type=Path, help="Compare to a compatible report")
    opts = parser.parse_args(argv)
    if opts.segundos is None:
        opts.segundos = 120 if opts.nivel == "L0" else 600
    if not 1 <= opts.lote <= 50 or not 1 <= opts.segundos <= 600:
        parser.error("Use 1–50 inputs and a time budget of 1–600 seconds")
    if opts.salida and opts.salida.exists():
        parser.error("Output already exists")
    try:
        run(opts)
    except (OSError, ValueError, TimeoutError, KeyError, TypeError) as error:
        parser.exit(1, f"Benchmark failed: {error}\n")


if __name__ == "__main__":
    main()
