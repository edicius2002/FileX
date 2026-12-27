"""Controlled Linux I1 comparison. Run inside an isolated filex-c13 container."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path


def peak():
    # One benchmark at a time in a dedicated PID namespace. Exclude the coordinator.
    total = 0
    for p in Path("/proc").glob("[0-9]*/status"):
        if int(p.parent.name) == os.getpid():
            continue
        try:
            for row in p.read_text().splitlines():
                if row.startswith("VmRSS:"):
                    total += int(row.split()[1])
        except (FileNotFoundError, ProcessLookupError):
            pass
    return total


def alpha(path):
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", path, "-pix_fmt", "rgba", "-f", "rawvideo", "-"]
    )
    return hashlib.sha256(data[3::4]).hexdigest()


def run(n):
    # Copy both CLIs into the Linux filesystem before timing Windows bind mounts.
    shutil.copytree(
        "/app/filex", "/tmp/app/filex", ignore=shutil.ignore_patterns("__pycache__")
    )
    shutil.copy("/cv", "/tmp/cv")
    Path("/tmp/cv").chmod(0o700)
    os.chdir("/tmp/app")
    src = "/tmp/alpha.png"
    Path(src).write_bytes(Path("/alpha.png").read_bytes())
    expected = alpha(src)
    for i in range(n):
        for name in ["filex", "convertr"] if i % 2 == 0 else ["convertr", "filex"]:
            target = f"/tmp/{name}-{i}.webp"
            home = Path("/tmp") / name / ("init" + str(i) if i < 2 else "warm")
            home.mkdir(exist_ok=True, parents=True)
            env = dict(
                os.environ,
                HOME=str(home),
                XDG_CONFIG_HOME=str(home / "config"),
                FILEX_CACHE_DIR=str(home / "cache"),
            )
            args = (
                [
                    "python3",
                    "-B",
                    "-m",
                    "filex",
                    "--raiz",
                    "/tmp",
                    "convertir",
                    src,
                    target,
                    "--json",
                ]
                if name == "filex"
                else ["/tmp/cv", src, "-o", target]
            )
            stop = threading.Event()
            samples = [0]

            def monitor(stop=stop, samples=samples):
                while not stop.is_set():
                    samples.append(peak())
                    stop.wait(0.005)

            thread = threading.Thread(target=monitor, daemon=True)
            thread.start()
            try:
                start = time.perf_counter()
                with subprocess.Popen(args, env=env, stdout=subprocess.DEVNULL) as p:
                    timer = threading.Timer(60, p.kill)
                    timer.start()
                    try:
                        p.wait()
                        elapsed = round((time.perf_counter() - start) * 1000, 2)
                    finally:
                        timer.cancel()
                        timer.join()
            finally:
                stop.set()
                thread.join()
            kb = max(samples)
            assert (
                p.returncode == 0
                and Path(target).is_file()
                and alpha(target) == expected
            )
            print(
                json.dumps(
                    {
                        "project": name,
                        "iteration": i,
                        "ms": elapsed,
                        "kib": kb,
                        "bytes": Path(target).stat().st_size,
                        "sha256": hashlib.sha256(Path(target).read_bytes()).hexdigest(),
                    }
                ),
                flush=True,
            )


if __name__ == "__main__":
    run(int(sys.argv[1]))
