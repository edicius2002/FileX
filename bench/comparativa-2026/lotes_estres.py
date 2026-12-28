"""Run a local, sequential CLI I1 stress test. RSS sampling requires Linux."""

import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

EXPECTED = "e6678b82dd9cf4053eac7630b5ce7b421fbcab00c774af14e1c6e145ef5ffe6f"


def run(size, src, root, workers=1):
    inputs = root / "inputs"
    outputs = root / "outputs"
    inputs.mkdir()
    outputs.mkdir()
    paths = [inputs / f"alpha-{i:04d}.png" for i in range(size)]
    for path in paths:
        shutil.copyfile(src, path)
    args = [
        sys.executable,
        "-B",
        "-X",
        "utf8",
        "-m",
        "filex",
        "--raiz",
        str(root),
        "lote",
        "webp",
        str(outputs),
        "-",
        "--json",
    ]
    if workers != 1:
        args.extend(["--trabajadores", str(workers)])
    stop = threading.Event()
    rss = []

    def sample(pid):
        while not stop.is_set():
            try:
                for line in Path(f"/proc/{pid}/status").read_text().splitlines():
                    if line.startswith("VmRSS:"):
                        rss.append(int(line.split()[1]))
                        break
            except OSError:
                return
            stop.wait(0.05)

    start = time.perf_counter()
    with subprocess.Popen(
        args,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, "FILEX_CACHE_DIR": str(root / "cache")},
    ) as proc:
        monitor = None
        if sys.platform == "linux":
            monitor = threading.Thread(target=sample, args=(proc.pid,))
            monitor.start()
        try:
            payload = "".join(str(p) + "\n" for p in paths).encode()
            stdout, stderr = proc.communicate(payload, timeout=300)
            elapsed = 1000 * (time.perf_counter() - start)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=10)
            raise
        finally:
            stop.set()
            if monitor is not None:
                monitor.join(timeout=2)
    if proc.returncode:
        raise RuntimeError((proc.returncode, stdout[:500], stderr[-500:]))
    data = json.loads(stdout)
    if not (
        data["estado"] == "completed"
        and data["convertidos"] == size
        and data["veredictos"]["ok"] == size
        and data["n"] == size
        and not data["fallos"]
    ):
        raise ValueError(data)
    files = sorted(outputs.iterdir())
    if files != [outputs / p.with_suffix(".webp").name for p in paths]:
        raise ValueError("Missing or unexpected outputs")
    for path in files:
        if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED:
            raise ValueError(path.name)
    if monitor is not None and not rss:
        raise RuntimeError("No Linux memory samples")
    return [
        size,
        len(files),
        data["fallidos"],
        round(elapsed, 2),
        data["ms"],
        round(elapsed / size, 3),
        max(rss) if rss else "",
        rss[len(rss) // 2] if rss else "",
        rss[-1] if rss else "",
    ]


def main():
    src = Path("corpus/imagen/alpha.png")
    if (
        hashlib.sha256(src.read_bytes()).hexdigest()
        != "1e0ea1fb03488afd1dd3e5335fdc27ebfafdceca4f74a242110967269235dc81"
    ):
        raise ValueError("Unexpected input")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "count",
            "matched",
            "failures",
            "elapsed_ms",
            "worker_ms",
            "ms_per_file",
            "peak_kib",
            "mid_kib",
            "last_kib",
        ]
    )
    for size in map(int, sys.argv[1:] or ("100", "1000")):
        with tempfile.TemporaryDirectory() as folder:
            writer.writerow(run(size, src, Path(folder)))
            sys.stdout.flush()


if __name__ == "__main__":
    main()
