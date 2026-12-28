"""Compare a fresh CLI with a reused FileX instance on the verified I1 input."""

import csv
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from filex.nucleo import FileX

EXPECTED = "e6678b82dd9cf4053eac7630b5ce7b421fbcab00c774af14e1c6e145ef5ffe6f"
CHECKS = {"1_firma", "2_flujos", "3_propiedades", "4_pedido", "4_alfa", "5_escritura"}


def measure(mode, fx, src, dest):
    start = time.perf_counter()
    if mode == "cli":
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
                str(dest.parent),
                "convertir",
                str(src),
                str(dest),
                "--json",
            ],
            timeout=60,
        )
        took = time.perf_counter() - start
        result = json.loads(data)
        (step,) = result["saltos"]
        verdict, coverage = result["veredicto"], step["cobertura"]
    else:
        conv = fx.convertir(str(src), str(dest), timeout=60)
        took = time.perf_counter() - start
        (step,) = conv.saltos
        verdict, coverage = conv.veredicto, step.cobertura
    if verdict != "ok" or {k for k, v in coverage.items() if v} != CHECKS:
        raise ValueError((verdict, coverage))
    if hashlib.sha256(dest.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Unexpected I1 output")
    return round(took * 1000, 3)


def main():
    src = Path("corpus/imagen/alpha.png").resolve(strict=True)
    with (
        TemporaryDirectory() as tmp,
        Path(sys.argv[1]).open("x", newline="", encoding="utf8") as out,
    ):
        folder = Path(tmp).resolve()
        start = time.perf_counter()
        fx = FileX(
            raices_lectura=[str(src.parent), str(folder)], entrada_unica=str(src)
        )
        print("Setup ms", round((time.perf_counter() - start) * 1000, 3), flush=True)
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["mode", "iteration", "ms"])
        for i in range(11):
            for mode in ("cli", "reuse") if i % 2 == 0 else ("reuse", "cli"):
                ms = measure(mode, fx, src, folder / f"{mode}-{i}.webp")
                writer.writerow([mode, i, ms])
                print(mode, i, ms, flush=True)


if __name__ == "__main__":
    main()
