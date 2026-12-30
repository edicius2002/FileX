"""CPU-only R4 trials in a dedicated process. See docs/migracion/ronda-4.md."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import platform
import shutil
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from timeit import repeat

from filex.nucleo import FileX
from .arbol import contador
from .casos_alfa import png
from .estudio import perfil
from .latencia import CONTROLES, ROOT, comprobar, orden
from .perfil_alfa import perfil_alfa


def casos(confirmar=False):
    # Warm-up and diagnostics are separate from uninstrumented wall times.
    if confirmar:
        for w in (1, 2, 4):
            yield "alpha", 10, w, "calentar", 3
            yield "alpha", 10, w, "medir", 30
        yield "alpha", 10, 1, "perfil", 1
        return
    yield "alpha", 1, 1, "calentar", 3
    yield "alpha", 1, 1, "medir", 20
    yield "alpha", 10, 1, "medir", 3
    yield "alpha", 100, 1, "medir", 1
    for w in (2, 4):
        yield "alpha", 10, w, "medir", 3
    yield "alpha", 10, 1, "perfil", 1
    for tipo in ("opaco", "parcial", "transparente"):
        yield tipo, 1, 1, "perfil", 3
    for nombre in GRANDES:
        yield nombre, 1, 1, "perfil", 1


GRANDES = {"1080p": (1920, 1080), "4K": (3840, 2160), "8K": (7680, 4320)}


def entrada(nombre):
    if nombre == "alpha":
        data = (ROOT / "corpus/imagen/alpha.png").read_bytes()
        if sha256(data).hexdigest() != "1e0ea1fb03488afd1dd3e5335fdc27ebfafdceca4f74a242110967269235dc81":
            raise ValueError("Materialize alpha.png with Git LFS")
        return data
    if nombre in GRANDES:
        return png(*GRANDES[nombre], "parcial")
    return png(256, 256, nombre)


def resultado(conv, grande):
    if not conv.ok or len(conv.saltos) != 1 or conv.saltos[0].arista.motor != "imagemagick":
        raise ValueError(f"Unexpected conversion: {conv.motivo}")
    step = conv.saltos[0]
    if grande:
        if (step.cobertura != {k: k != "4_alfa" for k in CONTROLES}
                or conv.veredicto not in ("ok_parcial", "aviso")):
            raise ValueError("Expected incomplete alpha coverage above the pixel budget")
    else:
        comprobar(conv.veredicto, step.cobertura)
    return dict(veredicto=conv.veredicto, aviso=conv.aviso, hallazgos=step.hallazgos,
                cobertura=step.cobertura, sha256=sha256(Path(conv.salida).read_bytes()).hexdigest())


def lote(motores, entradas, carpeta, nombre, modo, diagnostico):
    carpeta.mkdir()
    destinos = [carpeta / src.with_suffix(".webp").name for src in entradas]
    n = len(motores)

    def grupo(i):
        return [motores[i].convertir(str(src), str(dst))
                for src, dst in zip(entradas[i::n], destinos[i::n])]

    uso = {}
    if modo == "pyo3":
        from .r4_native import activar
        contexto = activar()
    else:
        contexto = nullcontext()
    with contexto as stats, perfil(uso) if diagnostico else nullcontext(), \
            perfil_alfa() if diagnostico else nullcontext() as alfa:
        inicio = perf_counter()
        if n == 1:
            conversiones = grupo(0)
        else:
            with ThreadPoolExecutor(n) as pool:
                conversiones = [c for lista in pool.map(grupo, range(n)) for c in lista]
        ms = (perf_counter() - inicio) * 1000
    if set(carpeta.iterdir()) != set(destinos) or len(conversiones) != len(entradas):
        raise ValueError("Missing or extra output")
    resultados = [resultado(c, nombre in GRANDES) for c in conversiones]
    if any(r != resultados[0] for r in resultados):
        raise ValueError("Mixed verdicts or output digests")
    if diagnostico:
        uso.update(alfa=alfa, cruce=stats)
    return ms, resultados[0], uso


def ejecutar(modo, root, confirmar=False):
    os.environ.update(MAGICK_OCL_DEVICE="OFF", CUDA_VISIBLE_DEVICES="",
                      FILEX_CACHE_DIR=str(root / "cache"), FILEX_CERROJO_DIR=str(root / "locks"))
    accounting, read = contador()
    fuentes = [root / f"{i:03}.png" for i in range(100)]
    original = entrada("alpha")
    for src in fuentes:
        src.write_bytes(original)
    motores = [FileX([str(root)], [str(root)], entrada_unica=str(fuentes[0])) for _ in range(4)]
    motor = motores[0].motores["imagemagick"]
    for fx in motores:
        m = fx.motores["imagemagick"]
        args = m.orden(str(fuentes[0]), "out.webp", {})
        orden(m.nombre, args)
        if not m.disponible or m.build != motor.build or not Path(m.ruta).samefile(shutil.which(args[0])):
            raise ValueError("Inconsistent ImageMagick build")
    series = []
    referencias = {}
    for i, (nombre, n, w, fase, rep) in enumerate(casos(confirmar)):
        if nombre != "alpha":
            fuentes[0].write_bytes(entrada(nombre))
        digest = sha256(fuentes[0].read_bytes()).hexdigest()
        tiempos, perfiles = [], []
        for j in range(rep):
            ms, res, uso = lote(motores[:w], fuentes[:n], root / f"out-{i}-{j}", nombre,
                                modo, fase == "perfil")
            if referencias.setdefault(nombre, (digest, res)) != (digest, res):
                raise ValueError("Changed reference")
            tiempos.append(ms)
            if uso:
                perfiles.append(uso)
        series.append(dict(nombre=nombre, n=n, trabajadores=w, fase=fase, ms=tiempos,
                           perfiles=perfiles, pico_bytes=read()[1]))
    vacio = None
    if modo == "pyo3":
        import filex_r4
        vacio = median(repeat(filex_r4.vacio, number=100_000, repeat=7)) * 1e4
    return dict(modo=modo, confirmar=confirmar, plataforma=platform.system(), python=platform.python_version(),
                motor=motor.build, memoria=accounting, referencias=referencias,
                series=series, vacio_ns=vacio)


def comparar(base, cand):
    if (base["modo"], cand["modo"]) != ("python", "pyo3") or any(
            base[k] != cand[k] for k in ("plataforma", "python", "motor", "memoria", "referencias")):
        raise ValueError("Incompatible conditions or different output")
    filas = []
    for spec, a, b in zip(casos(base.get("confirmar", False)), base["series"], cand["series"], strict=True):
        nombre, n, w, fase, rep = spec
        for x in (a, b):
            if ((x["nombre"], x["n"], x["trabajadores"], x["fase"], len(x["ms"])) != spec
                    or len(x["perfiles"]) != (rep if fase == "perfil" else 0)
                    or any(not math.isfinite(t) or t <= 0 for t in x["ms"]) or x["pico_bytes"] <= 0):
                raise ValueError("Invalid measurement")
        if fase == "perfil":
            for pa, pb in zip(a["perfiles"], b["perfiles"], strict=True):
                for fmt in ("png", "webp"):
                    if any(pa["alfa"][fmt][k] != pb["alfa"][fmt][k]
                           for k in ("llamadas", "bytes_leidos", "errores")):
                        raise ValueError("Changed reader behavior")
            if nombre == "alpha" and b["perfiles"][0]["cruce"]["llamadas_vp8l"] != n:
                raise ValueError("VP8L was not exercised")
        if fase != "medir":
            continue
        fila = dict(n=n, trabajadores=w, muestras=rep)
        for key, fn in (("p50_ms", median), ("p95_ms", lambda ts: sorted(ts)[math.ceil(rep*.95)-1])):
            valores = [fn(x["ms"]) for x in (a, b)]
            fila[key] = valores
            fila[key + "_ahorro_pct"] = 100 * (1 - valores[1] / valores[0])
        fila["pico_bytes_acumulado"] = [x["pico_bytes"] for x in (a, b)]
        filas.append(fila)
    return filas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--modo", choices=("python", "pyo3"))
    group.add_argument("--comparar", nargs=2, type=Path)
    parser.add_argument("--confirmar", action="store_true", help="30 batches of ten per worker count")
    args = parser.parse_args()
    if args.comparar:
        if args.confirmar:
            parser.error("Use --confirmar only with --modo")
        data = comparar(*(json.loads(p.read_text("utf-8-sig")) for p in args.comparar))
    else:
        with TemporaryDirectory(prefix="r4-") as tmp:
            data = ejecutar(args.modo, Path(tmp).resolve(), args.confirmar)
    print(json.dumps(data, allow_nan=False))


if __name__ == "__main__":
    main()
