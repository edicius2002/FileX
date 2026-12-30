"""Explain cgroup memory growth with fresh vs reused destination names on Linux."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from filex import cerrojo
from filex.nucleo import FileX
from .arbol import contador
from .latencia import ROOT, python_one, validar_archivo


def snapshot(folder):
    root = Path("/sys/fs/cgroup")
    stats = dict(line.split() for line in (root / "memory.stat").read_text().splitlines())
    blocks = [p.stat().st_blocks for p in folder.glob("*.lock")]
    return dict(locks=len(blocks), allocated_bytes=sum(blocks)*512,
                current=int((root / "memory.current").read_text()),
                peak=int((root / "memory.peak").read_text()),
                **{k: int(stats[k]) for k in ("anon", "shmem", "slab")})


def medir(reuse, n, rounds):
    if os.name != "posix" or contador()[0] != "cgroup_v2":
        raise RuntimeError("Use a disposable Linux worker")
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        locks = base / "locks"
        os.environ.update(FILEX_CERROJO_DIR=str(locks), FILEX_CACHE_DIR=str(base / "cache"))
        if Path(cerrojo.directorio()) != locks:
            raise RuntimeError("Unexpected lock directory")
        inputs = []
        for i in range(n):
            src = base / f"{i:05d}.png"
            shutil.copyfile(ROOT / "corpus/imagen/alpha.png", src)
            inputs.append(src)
        validar_archivo(inputs[0], "png")
        fx = FileX([str(base)], [str(base)], entrada_unica=str(inputs[0]))
        control = base / "reference.webp"
        python_one(fx, inputs[0], control)
        digest = sha256(control.read_bytes()).digest()
        print(json.dumps(snapshot(locks)), flush=True)
        for r in range(rounds):
            dest = base / f"batch-{0 if reuse else r}"
            dest.mkdir()
            for src in inputs:
                target = dest / f"{src.stem}.webp"
                python_one(fx, src, target)
                if sha256(target.read_bytes()).digest() != digest:
                    raise ValueError("Output differs from control")
                target.unlink()
            dest.rmdir()
            print(json.dumps(snapshot(locks)), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reutilizar", action="store_true")
    parser.add_argument("--lote", type=int, default=1000)
    parser.add_argument("--rondas", type=int, default=4)
    opts = parser.parse_args()
    if min(opts.lote, opts.rondas) < 1:
        parser.error("Positive counts required")
    medir(opts.reutilizar, opts.lote, opts.rondas)
