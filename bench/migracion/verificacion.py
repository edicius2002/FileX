"""Isolated PNG → WebP experiment. Only run with the trusted, private A2 fixtures.

Run python -m bench.migracion.verificacion with ImageMagick on PATH. Each pair
alternates the reference and descriptor reuse. Only verification is timed.
The third pass estimates redundant open/close costs separately. The alpha
stage includes some of these opens, so these percentages overlap. File
identity checks plus before/after hashes detect changes to this fixture,
but cannot establish safe production behavior under concurrent writes.
"""
import argparse
from contextlib import contextmanager, ExitStack, nullcontext
from hashlib import sha256
import json
import os
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from unittest.mock import patch

from filex import contrato, invocacion, verificador
from filex.nucleo import FileX
from filex.trabajo import DirectorioDeTrabajo
from .latencia import ROOT, comprobar, orden, validar_archivo


def _identidad(stat):
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns


@contextmanager
def lectura_compartida(*paths):
    """Reuse only sequential rb reads in this single-threaded, disposable trial."""
    with ExitStack() as stack:
        files = {path: stack.enter_context(open(path, "rb")) for path in paths}
        before = {p: os.fstat(f.fileno()) for p, f in files.items()}

        def reopen(path, mode):
            if mode != "rb" or path not in files:
                raise ValueError("Unexpected verifier operation")
            files[path].seek(0)
            return nullcontext(files[path])

        with patch.object(verificador, "open", reopen, create=True):
            yield
        for path, info in before.items():
            # Windows stat and fstat can expose different ctime semantics.
            if (_identidad(os.stat(path)) != _identidad(info)
                    or os.fstat(files[path].fileno()).st_ctime_ns != info.st_ctime_ns):
                raise ValueError("File changed during verification")


def comparar(src, dest, census, rounds):
    """Compare identical verdicts and controls with alternating order and warm-up."""
    if census is None or rounds < 1:
        raise ValueError("A live write census and positive round count are required")
    paths = (src, dest)

    def hashes():
        return [sha256(Path(p).read_bytes()).hexdigest() for p in paths]

    def verify():
        return contrato.verificar(dest, src, {"destino": "webp"}, census)

    opened = []

    @contextmanager
    def observe(path, mode):
        nonlocal duplicate_ns
        start = perf_counter_ns()
        fh = open(path, mode)
        elapsed = perf_counter_ns() - start
        try:
            yield fh
        finally:
            start = perf_counter_ns()
            fh.close()
            elapsed += perf_counter_ns() - start
            if path in opened:
                duplicate_ns += elapsed
            opened.append(path)

    duplicate_ns = 0
    expected = hashes()
    with patch.object(verificador, "open", observe, create=True):
        reference = verify()
    comprobar(reference["veredicto"], reference["cobertura"])
    del reference["ms"]
    if src == dest or set(opened) != set(paths):
        raise ValueError("Unexpected files in reference verification")

    counts = [opened.count(p) for p in paths]
    times = {"actual": [], "compartida": []}
    duplicates = []
    alpha = []
    for i in range(-2, rounds):
        for mode in (list(times) if i % 2 else reversed(times)):
            start = perf_counter_ns()
            with lectura_compartida(*paths) if mode == "compartida" else nullcontext():
                result = verify()
            duration = (perf_counter_ns() - start) / 1e6
            detail = result.pop("ms")
            if result != reference or hashes() != expected:
                raise ValueError("Verification or file changed")
            if i >= 0:
                times[mode].append(duration)
                if mode == "actual":
                    alpha.append(detail["alfa"])
        # A third pass measures only redundant open + close calls. The proxy,
        # file reads and other checks stay outside this diagnostic timer.
        if i >= 0:
            opened.clear()
            duplicate_ns = 0
            with patch.object(verificador, "open", observe, create=True):
                result = verify()
            del result["ms"]
            if result != reference or hashes() != expected or [opened.count(p) for p in paths] != counts:
                raise ValueError("Unstable control")
            duplicates.append(duplicate_ns / 1e6)

    medians = {mode: median(samples) for mode, samples in times.items()}
    return dict(repeticiones=rounds, mediana_ms=medians,
                cambio_pct=100 * (medians["compartida"] / medians["actual"] - 1),
                alfa_pct=100 * sum(alpha) / sum(times["actual"]),
                reaperturas_ms=median(duplicates),
                reaperturas_pct=100 * median(duplicates) / medians["actual"],
                aperturas_actual=counts, aperturas_compartida=[1, 1],
                controles=reference["cobertura"], sha256=expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeticiones", type=int, default=30)
    args = parser.parse_args()
    if not 1 <= args.repeticiones <= 100:
        parser.error("Use 1–100 repetitions")
    os.environ.update(MAGICK_OCL_DEVICE="OFF", CUDA_VISIBLE_DEVICES="")
    src = ROOT / "corpus/imagen/alpha.png"
    if sha256(src.read_bytes()).hexdigest() != "1e0ea1fb03488afd1dd3e5335fdc27ebfafdceca4f74a242110967269235dc81":
        raise ValueError("Materialize the original alpha.png fixture with Git LFS")
    validar_archivo(src, "png")
    with DirectorioDeTrabajo() as work:
        dest = work.destino("salida.webp")
        fx = FileX([str(src.parent)], [work.ruta], entrada_unica=str(src))
        motor = fx.motores["imagemagick"]
        argv = motor.orden(str(src), dest, {})
        orden(motor.nombre, argv)
        if not invocacion.ejecutar(argv, cwd=work.ruta, timeout=60).ok:
            raise ValueError("ImageMagick conversion failed")
        census = work.censo()
        if work.sobrantes(["salida.webp"]):
            raise ValueError("Unexpected files")
        validar_archivo(dest, "webp")
        report = comparar(str(src), dest, census, args.repeticiones)
        print(json.dumps(dict(motor=motor.build, **report), indent=2))


if __name__ == "__main__":
    main()
