"""Run the I1 CLI control, stage profile and checked-bytecode experiment in Linux."""

import csv
import hashlib
import json
import os
import py_compile
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from tiempos import alpha, peak


# Only this arm wraps FileX. Measuring imports requires a fresh interpreter.
PROFILE = """
import sys, time
start = time.perf_counter()
from filex import cli, contrato, motores
stages = {"import_ms": time.perf_counter() - start}
import json

def measure(module, method, field):
    original = getattr(module, method)
    def measured(*args, **kwargs):
        start = time.perf_counter()
        result = original(*args, **kwargs)
        stages[field] = time.perf_counter() - start
        return result
    setattr(module, method, measured)

measure(cli, "construir_parser", "parser_ms")
measure(motores, "sondear_todos", "discovery_ms")
measure(cli.FileX, "convertir", "conversion_ms")
measure(contrato, "verificar", "verification_ms")
rc = cli.main()
stages["conversion_ms"] -= stages["verification_ms"]
print(json.dumps(stages), file=sys.stderr)
raise SystemExit(rc)
"""

STAGES = ("import_ms", "parser_ms", "discovery_ms", "conversion_ms", "verification_ms")
EXPECTED = "e6678b82dd9cf4053eac7630b5ce7b421fbcab00c774af14e1c6e145ef5ffe6f"
CHECKS = {"1_firma", "2_flujos", "3_propiedades", "4_pedido", "4_alfa", "5_escritura"}


def measure(mode, i, source, expected_alpha, *, package=None, arm=""):
    home = Path("/tmp") / (arm + mode) / (f"init{i}" if i < 2 else "warm")
    home.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(home / "config"),
               FILEX_CACHE_DIR=str(home / "cache"))
    target = Path(f"/tmp/{arm}{mode}-{i}.webp")
    entry = ["-c", PROFILE] if mode == "profile" else ["-m", "filex"]
    args = [sys.executable, "-B", *entry, "--raiz", "/tmp", "convertir", source,
            target, "--json"]
    cwd = package or ("/tmp/compiled" if mode == "pyc" else "/tmp/source")
    stop = threading.Event()
    samples = [0]

    def monitor():
        while not stop.is_set():
            samples.append(peak())
            stop.wait(0.005)

    thread = threading.Thread(target=monitor, daemon=True)
    with (home / "out").open("w+b") as out, (home / "err").open("w+b") as err:
        thread.start()
        try:
            start = time.perf_counter()
            with subprocess.Popen(args, env=env, cwd=cwd, stdout=out, stderr=err) as p:
                timer = threading.Timer(60, p.kill)
                timer.start()
                try:
                    p.wait()
                    elapsed = time.perf_counter() - start
                finally:
                    timer.cancel()
                    timer.join()
        finally:
            stop.set()
            thread.join()
        err.seek(0)
        if p.returncode:
            raise RuntimeError(f"{mode} {i} exited {p.returncode}: {err.read()!r}")
        out.seek(0)
        report = json.load(out)
        timings = json.loads(err.read().splitlines()[-1]) if mode == "profile" else {}

    step, = report["saltos"]
    result = target.read_bytes()
    digest = hashlib.sha256(result).hexdigest()
    if not (report["ok"] and report["veredicto"] == "ok"
            and report["camino"] == ["png", "webp"] and step["motor"] == "imagemagick"
            and step["veredicto"] == "ok" and step["rc"] == 0
            and all(step["cobertura"].get(k) is True for k in CHECKS)
            and digest == EXPECTED and alpha(target) == expected_alpha):
        raise ValueError(f"I1 failed for {mode} {i}: {digest}, {report}")
    if timings:
        timings["other_ms"] = elapsed - sum(timings.values())
    return dict(mode=mode, iteration=i, ms=round(elapsed * 1000, 2),
                **{k: round(v * 1000, 2) for k, v in timings.items()},
                kib=max(samples), bytes=len(result), sha256=digest)


def run():
    source = Path("/tmp/alpha.png")
    source.write_bytes(Path("/alpha.png").read_bytes())
    if hashlib.sha256(source.read_bytes()).hexdigest() != (
            "1e0ea1fb03488afd1dd3e5335fdc27ebfafdceca4f74a242110967269235dc81"):
        raise ValueError("Expected corpus/imagen/alpha.png")
    expected_alpha = alpha(source)
    src = shutil.copytree("/app/filex", "/tmp/source/filex",
                          ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    compiled = Path("/tmp/compiled/filex")
    shutil.copytree(src, compiled)
    for path in compiled.glob("*.py"):
        py_compile.compile(str(path), doraise=True,
                           invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)

    fields = ["mode", "iteration", "ms", *STAGES, "other_ms", "kib", "bytes", "sha256"]
    writer = csv.DictWriter(sys.stdout, fields, lineterminator="\n")
    writer.writeheader()
    modes = ["cli", "profile", "pyc"]
    for i in range(23):
        for mode in modes:
            writer.writerow(measure(mode, i, source, expected_alpha))
        modes = modes[1:] + modes[:1]


if __name__ == "__main__":
    run()
