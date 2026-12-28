"""Repeat two interleaved I1 rounds from isolated source directories on Windows."""

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

EXPECTED = "e6678b82dd9cf4053eac7630b5ce7b421fbcab00c774af14e1c6e145ef5ffe6f"
CHECKS = {"1_firma", "2_flujos", "3_propiedades", "4_pedido", "4_alfa", "5_escritura"}


def measure(root, src, out, cache):
    env = dict(os.environ, PYTHONPATH=str(root), FILEX_CACHE_DIR=str(cache))
    start = time.perf_counter()
    data = subprocess.check_output(
        [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            "-m",
            "filex",
            "--raiz",
            str(src.parent),
            "--raiz",
            str(out.parent),
            "convertir",
            str(src),
            str(out),
            "--json",
        ],
        cwd=root,
        env=env,
        timeout=45,
    )
    ms = round((time.perf_counter() - start) * 1000, 3)
    result = json.loads(data)
    (step,) = result["saltos"]
    coverage = {k for k, v in step["cobertura"].items() if v}
    if (
        result["veredicto"] != "ok"
        or step["motor"] != "imagemagick"
        or coverage != CHECKS
    ):
        raise ValueError((result["veredicto"], step["motor"], coverage))
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise ValueError(f"Unexpected I1 bytes in {out.name}")
    return ms, step["ms"], digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("trial", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    roots = {
        "base": args.base.resolve(strict=True),
        "trial": args.trial.resolve(strict=True),
    }
    if roots["base"].samefile(roots["trial"]):
        parser.error("Specify two different source directories")
    for root in roots.values():
        if not (root / "filex" / "__main__.py").is_file():
            parser.error(f"Missing source tree at {root}")
    src = Path("corpus/imagen/alpha.png").resolve(strict=True)
    with (
        TemporaryDirectory(dir=args.output.parent.resolve()) as tmp,
        args.output.open("x", encoding="utf8", newline="") as stream,
    ):
        folder = Path(tmp)
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["round", "iteration", "arm", "ms", "engine_ms", "sha256"])
        for rnd in (1, 2):
            for i in range(11):
                for name in ("base", "trial") if (i + rnd) % 2 else ("trial", "base"):
                    out = folder / f"{rnd}-{i}-{name}.webp"
                    values = measure(roots[name], src, out, folder / f"{name}-cache")
                    writer.writerow([rnd, i, name, *values])
                    stream.flush()


if __name__ == "__main__":
    main()
