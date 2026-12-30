"""Serial, isolated A2 measurements. Each mode owns its process tree for one series."""
import argparse
from contextlib import ExitStack, contextmanager
from hashlib import sha256
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from unittest.mock import patch

from .arbol import contador
from filex import contrato, invocacion
from filex.nucleo import FileX
from .latencia import CONTROLES, MODOS, PROBE, ROOT, serie


def calendario(rounds):
    for i in range(-3, rounds):
        offset = i % len(MODOS)
        for mode in MODOS[offset:] + MODOS[:offset]:
            yield i, mode


def validar(rows, n, rounds):
    if rounds < 1 or n < 1 or [(r["iteration"], r["mode"]) for r in rows] != list(calendario(rounds)):
        raise ValueError("Incomplete or unordered series")
    for row in rows:
        for key in ("build", "python", "accounting", "input_sha256", "output_sha256", "properties", "bytes"):
            if not row[key] or row[key] != rows[0][key]:
                raise ValueError("Inconsistent " + key)
        if (row["n"] != n or row["warmup"] != (row["iteration"] < 0)
                or row["controls"] != list(CONTROLES)):
            raise ValueError("Unexpected controls or workload")
        metrics = ["ms", "cpu_ms", "peak_bytes"]
        if row["mode"] == "python":
            metrics.extend(["plan_ms", "run_ms", "verify_ms"])
        if (not all(math.isfinite(row[k]) and row[k] >= 0 for k in metrics)
                or not row["ms"] or not row["peak_bytes"]):
            raise ValueError("Invalid measurement")


def resumen(rows, n, rounds):
    validar(rows, n, rounds)
    result = {}
    for mode in MODOS:
        group = [r for r in rows if r["mode"] == mode]
        items = [r for r in group if not r["warmup"]]
        times = sorted(r["ms"] for r in items)
        metrics = dict(count=len(times), p50=round(statistics.median(times), 3),
                       p95=round(times[math.ceil(.95 * rounds)-1], 3),
                       cpu_ms=round(statistics.median(r["cpu_ms"] for r in items), 3),
                       peak_bytes=max(r["peak_bytes"] for r in group))
        if mode == "python":
            for phase in ("plan", "run", "verify"):
                metrics[phase+"_pct"] = round(100 * sum(r[phase+"_ms"] for r in items) / sum(times), 3)
        result[mode] = metrics
    return result


@contextmanager
def perfil(usage):
    """Time non-overlapping outer calls on the synchronous Python path."""
    active = False

    def instrument(obj, name, key):
        original = getattr(obj, name)
        usage[key] = 0

        def timed(*args, **kwargs):
            nonlocal active
            if active:
                return original(*args, **kwargs)
            active = True
            start = perf_counter_ns()
            try:
                return original(*args, **kwargs)
            finally:
                usage[key] += (perf_counter_ns()-start) / 1e6
                active = False
        return patch.object(obj, name, timed)

    with instrument(FileX, "planificar", "plan_ms"), instrument(invocacion, "ejecutar", "run_ms"), \
            instrument(contrato, "verificar", "verify_ms"):
        yield


def worker(mode, n, rounds, probe):
    accounting, read = contador()

    @contextmanager
    def measure():
        print("ready", flush=True)
        if sys.stdin.readline().strip() != "go":
            raise SystemExit(1)
        usage = dict(accounting=accounting)
        with ExitStack() as stack:
            if mode == "python":
                stack.enter_context(perfil(usage))
            before, _ = read()
            yield usage
            after, peak = read()
            usage.update(cpu_ms=after-before, peak_bytes=peak)

    with TemporaryDirectory() as cache:
        os.environ["FILEX_CACHE_DIR"] = cache
        src = ROOT / "corpus/imagen/alpha.png"
        for row in serie([mode], [str(src)] * n, rounds, probe.resolve(strict=True), medidor=measure):
            print(json.dumps(row), flush=True)


def command(system, image, mode, n, rounds):
    args = ["-B", "-X", "utf8", "-m", "bench.migracion.estudio", "--worker", mode,
            "--lotes", str(n), "--repeticiones", str(rounds)]
    if system == "windows":
        if os.name != "nt":
            raise RuntimeError("Windows worker requires Windows")
        return [sys.executable, *args]
    return ["docker", "run", "--rm", "-i", "--network", "none", "--pull", "never",
            "--mount", f"type=bind,source={ROOT},target=/repo,readonly",
            "--tmpfs", "/tmp:exec", "-w", "/repo", "-e", "MAGICK_OCL_DEVICE=OFF",
            "-e", "PYTHONDONTWRITEBYTECODE=1", "--entrypoint", "sh", image, "-ec",
            'mkdir -p /tmp/src/bench/migracion /tmp/src/corpus/imagen; '
            'cp -r filex /tmp/src/; cp bench/migracion/*.py /tmp/src/bench/migracion/; '
            'cp corpus/imagen/alpha.png /tmp/src/corpus/imagen/; '
            'cp .filex-cache/linux-probe/filex-probe /tmp/filex-probe; chmod +x /tmp/filex-probe; '
            'cd /tmp/src; exec python3 "$@"', "python3", *args, "--probe", "/tmp/filex-probe"]


def respuesta(line, mode, n, iteration):
    context = f"mode={mode}, batch={n}, iteration={iteration}"
    if not line:
        raise RuntimeError(f"Worker stopped before returning a result ({context}). Check worker stderr.")
    try:
        row = json.loads(line)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Malformed worker response ({context})") from error
    if not isinstance(row, dict) or (row.get("iteration"), row.get("mode"), row.get("n")) != (iteration, mode, n):
        raise RuntimeError(f"Worker out of sync ({context})")
    return row


def run(system, image, n, rounds, stream):
    processes = {}

    def ready(proc):
        if proc.stdout.readline().strip() != "ready":
            raise RuntimeError("Worker unavailable")

    try:
        for mode in MODOS:
            proc = subprocess.Popen(command(system, image, mode, n, rounds), cwd=ROOT,
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    text=True, encoding="utf8")
            processes[mode] = proc
            ready(proc)
        for i, mode in calendario(rounds):
            proc = processes[mode]
            proc.stdin.write("go\n")
            proc.stdin.flush()
            row = respuesta(proc.stdout.readline(), mode, n, i)
            row["finished_utc"] = datetime.now(timezone.utc).isoformat()
            print(json.dumps(row), file=stream, flush=True)
            if i+1 < rounds:
                ready(proc)
            elif proc.wait() != 0:
                raise RuntimeError("Worker failed")
    finally:
        for proc in processes.values():
            proc.stdin.close()
        for proc in processes.values():
            proc.wait()
            proc.stdout.close()


@contextmanager
def exclusivo(path):
    # OS releases the lock even if the coordinator is interrupted.
    with (path / "coordinator.lock").open("a+b") as f:
        f.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def identidad(row):
    return {key: row[key] for key in ("build", "python", "accounting", "input_sha256",
                                      "output_sha256", "properties", "controls")}


def evaluar(rows, n, system, config, references):
    metrics = resumen(rows, n, config["rounds"])
    ref = identidad(rows[0])
    if (ref != references.setdefault(system, ref)
            or ref["input_sha256"] != config["hashes"]["corpus/imagen/alpha.png"]
            or ref["accounting"] != {"windows": "job", "linux": "cgroup_v2"}[system]):
        raise ValueError("Inconsistent study reference")
    return dict(metrics=metrics, bytes=rows[0]["bytes"], **ref)


def estudio(opts):
    folder = opts.salida
    manifest = folder / "config.json"
    files = [ROOT / "corpus/imagen/alpha.png", *sorted((ROOT / "filex").rglob("*.py")),
             *sorted((ROOT / "filex/sondeo").glob("*.json")),
             *sorted((ROOT / "bench/migracion").glob("*.py"))]
    if "linux" in opts.sistemas:
        files.append(ROOT / ".filex-cache/linux-probe/filex-probe")
    if "windows" in opts.sistemas:
        files.append(PROBE)
    config = dict(systems=opts.sistemas, image=opts.imagen, sizes=opts.lotes, rounds=opts.repeticiones,
                  sessions=opts.sesiones, hashes={p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
                                                  for p in files})
    if manifest.exists():
        if json.loads(manifest.read_text("utf8")) != config:
            raise ValueError("Use a new directory for a different study")
    else:
        with manifest.open("x", encoding="utf8") as stream:
            json.dump(config, stream, indent=2)
    references = {}
    report = {}
    for session in range(1, opts.sesiones+1):
        for n in opts.lotes:
            for system in opts.sistemas:
                path = folder / f"{system}-{session}-{n}.jsonl"
                partial = path.with_suffix(".part")
                if not path.exists():
                    if partial.exists():
                        partial.rename(path.with_suffix(f".{perf_counter_ns()}.interrupted"))
                    print("Starting", path.name, flush=True)
                    with partial.open("x", encoding="utf8") as stream:
                        run(system, opts.imagen, n, opts.repeticiones, stream)
                source = path if path.exists() else partial
                rows = [json.loads(line) for line in source.read_text("utf8").splitlines()]
                result = evaluar(rows, n, system, config, references)
                if source == partial:
                    partial.rename(path)
                print(path.name, json.dumps(result["metrics"]), flush=True)
                report[path.stem] = result
                tmp = folder / "summary.tmp"
                tmp.write_text(json.dumps(report, indent=2), encoding="utf8")
                tmp.replace(folder / "summary.json")
    print("Finished", len(report), "series", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", choices=MODOS)
    parser.add_argument("--probe", type=Path, default=PROBE)
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--imagen", default="filex-native:r5-imagen")
    parser.add_argument("--lotes", type=int, nargs="+", default=[1, 100, 1000])
    parser.add_argument("--sistemas", choices=["windows", "linux"], nargs="+", default=["windows","linux"])
    parser.add_argument("--repeticiones", type=int, default=30)
    parser.add_argument("--sesiones", type=int, default=2)
    opts = parser.parse_args()
    if min(*opts.lotes, opts.sesiones, opts.repeticiones) < 1:
        parser.error("Positive counts required")
    os.environ["MAGICK_OCL_DEVICE"] = "OFF"
    if opts.worker:
        return worker(opts.worker, opts.lotes[0], opts.repeticiones, opts.probe)
    if not opts.salida:
        parser.error("--salida required")
    opts.salida.mkdir(parents=True, exist_ok=True)
    with exclusivo(opts.salida):
        estudio(opts)


if __name__ == "__main__":
    main()
