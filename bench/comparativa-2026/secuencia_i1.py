"""Compare two installed wheels and their sources in an isolated CPU container."""
import csv
import shutil
import subprocess
import sys
from pathlib import Path

from perfil_i1 import STAGES, alpha, measure

BATCH = """
import hashlib, json, time
from pathlib import Path
from filex.nucleo import FileX
fx = FileX(raices_lectura=['/tmp'])
for i in range(10):
    out = Path('/tmp/' + sys.argv[1] + str(i) + '.webp')
    start = time.perf_counter()
    c = fx.convertir('/tmp/alpha.png', str(out))
    elapsed = 1000 * (time.perf_counter() - start)
    assert c.ok and c.veredicto == 'ok'
    print(i, elapsed, out)
"""


def main():
    src = Path("/tmp/alpha.png")
    shutil.copy("/alpha.png", src)
    expected = alpha(src)
    arms = ["base", "trial"]
    for arm in arms:
        whl, = Path("/" + arm).glob("*.whl")
        folder = Path("/tmp") / arm
        subprocess.run([sys.executable, "-m", "pip", "install", "--no-index", "--no-deps",
                        "--no-cache-dir", "--target", folder / "installed", whl],
                       check=True, stdout=sys.stderr, timeout=90)
        shutil.copytree(folder / "installed/filex", folder / "source/filex",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    fields = ["arm", "mode", "iteration", "ms", *STAGES, "other_ms", "kib", "bytes", "sha256"]
    writer = csv.DictWriter(sys.stdout, fields, lineterminator="\n")
    writer.writeheader()
    for i in range(23):
        for mode in ("cli", "pyc", "profile"):
            for arm in arms:
                path = Path("/tmp") / arm / ("installed" if mode == "pyc" else "source")
                writer.writerow(dict(arm=arm, **measure(mode, i, src, expected, package=path, arm=arm)))
            arms.reverse()
    for arm in arms:
        from perfil_i1 import EXPECTED
        import hashlib
        data = subprocess.check_output([sys.executable, "-B", "-c", "import sys\n" + BATCH, arm],
                                       cwd=Path("/tmp") / arm / "installed", timeout=90, text=True)
        for line in data.splitlines():
            index, ms, name = line.split()
            target = Path(name)
            buf = target.read_bytes()
            assert hashlib.sha256(buf).hexdigest() == EXPECTED and alpha(target) == expected
            writer.writerow(dict(arm=arm, mode="batch", iteration=index, ms=ms,
                                 bytes=len(buf), sha256=EXPECTED))


if __name__ == "__main__":
    main()
