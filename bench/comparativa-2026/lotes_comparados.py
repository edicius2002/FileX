"""Compare both batch CLIs on the I1 fixture in the same isolated Linux container."""

import csv
import hashlib
import json
import os
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

EXPECTED = {
    "filex": "e6678b82dd9cf4053eac7630b5ce7b421fbcab00c774af14e1c6e145ef5ffe6f",
    "convertr": "90ee6be60a81393aae8eb1f1659d078fe7eda4c28d08380aded596cc2977e52c",
}


def batch(name, n, workers, round_id):
    dest = Path(f"/tmp/{name}-{workers}-{round_id}")
    dest.mkdir()
    env = dict(
        os.environ,
        HOME=str(dest.parent / (dest.name + "-home")),
        FILEX_CACHE_DIR=str(dest.parent / (dest.name + "-cache")),
    )
    Path(env["HOME"]).mkdir()
    args = (
        [
            sys.executable,
            "-B",
            "-m",
            "filex",
            "--raiz",
            "/tmp",
            "lote",
            "webp",
            str(dest),
            "-",
            "--json",
            "--trabajadores",
            str(workers),
        ]
        if name == "filex"
        else ["/tmp/cv", "/tmp/in", "--to", "webp", "-o", str(dest), "-j", str(workers)]
    )
    payload = (
        "".join(f"/tmp/in/{i:03d}.png\n" for i in range(n)).encode()
        if name == "filex"
        else b""
    )
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    start = time.perf_counter()
    p = subprocess.Popen(
        args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    try:
        data, err = p.communicate(payload, timeout=60)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()
        raise
    ms = 1000 * (time.perf_counter() - start)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = 1000 * (after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime)
    if p.returncode or (name == "filex" and json.loads(data)["veredictos"]["ok"] != n):
        raise RuntimeError((name, err[:300], data[:300]))
    if len(list(dest.iterdir())) != n:
        raise ValueError("Wrong output count")
    for i in range(n):
        path = dest / f"{i:03d}.webp"
        if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED[name]:
            raise ValueError(path.name)
    return name, round_id, workers, n, round(ms, 2), round(cpu, 2), n, EXPECTED[name]


def main():
    os.chdir("/tmp")
    shutil.copytree("/app/filex", "filex", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy("/cv", "cv")
    Path("cv").chmod(0o700)
    Path("in").mkdir()
    for i in range(100):
        shutil.copyfile("/alpha.png", f"in/{i:03d}.png")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "project",
            "round",
            "workers",
            "count",
            "wall_ms",
            "cpu_ms",
            "matched",
            "sha256",
        ]
    )
    for r in range(1, 4):
        for w in ((1, 2, 4), (4, 2, 1), (2, 4, 1))[r - 1]:
            for name in ["filex", "convertr"] if (r + w) % 2 else ["convertr", "filex"]:
                writer.writerow(batch(name, 100, w, r))
                sys.stdout.flush()


if __name__ == "__main__":
    main()
