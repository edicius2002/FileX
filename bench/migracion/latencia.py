"""Measure the single-worker PNG to WebP path. Use trusted benchmark fixtures only."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading
from time import perf_counter

from filex import api, contrato, invocacion, verificador
from filex.nucleo import FileX
from filex.trabajo import DirectorioDeTrabajo
from .referencia import ROOT, http, servidor

CONTROLES = (*verificador.PUNTOS, "4_alfa")
MODOS = ("cli", "python", "http", "rust")
PROBE = ROOT / "target/release" / ("filex-probe.exe" if os.name == "nt" else "filex-probe")


def comprobar(veredicto, cobertura):
    if veredicto != "ok" or not all(cobertura.get(k) is True for k in CONTROLES):
        raise ValueError("Output does not have full verification coverage")


def orden(motor, argv):
    if (motor != "imagemagick" or len(argv) != 8 or Path(argv[0]).stem.lower() != "magick"
            or argv[1:4] != ["-limit", "thread", "4"]
            or argv[5:7] != ["-quality", "80"]):
        raise ValueError("Unexpected engine or parameters")


def validar_archivo(path, formato):
    info = verificador.sondear_en_proceso(str(path))
    if (info.get("firma") != formato or info.get("error")
            or not info.get("ancho") or not info.get("alto") or info.get("n_imagenes") != 1):
        raise ValueError(f"Invalid {formato} benchmark input or output")
    return {k: info.get(k) for k in ("ancho", "alto", "tiene_alfa", "n_imagenes")}


@contextmanager
def recursos():
    """Sample one process tree. Short-lived child CPU and RSS may be missed."""
    import psutil

    root = psutil.Process()
    stop = threading.Event()
    cpu = {}
    samples = {"rss_bytes": 0, "samples": 0}

    def sample():
        rss = 0
        for p in [root, *root.children(recursive=True)]:
            try:
                with p.oneshot():
                    rss += p.memory_info().rss
                    times = p.cpu_times()
                    cpu[p.pid, p.create_time()] = times.user + times.system
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        samples["samples"] += 1
        samples["rss_bytes"] = max(samples["rss_bytes"], rss)

    def loop():
        while not stop.wait(0.02):
            sample()

    sample()
    initial = sum(cpu.values())
    thread = threading.Thread(target=loop)
    thread.start()
    try:
        yield samples
    finally:
        stop.set()
        thread.join()
        sample()
        samples["cpu_ms"] = round((sum(cpu.values()) - initial) * 1000, 3)


def python_one(fx, source, dest):
    conv = fx.convertir(str(source), str(dest))
    if not conv.ok or len(conv.saltos) != 1 or conv.saltos[0].arista.motor != "imagemagick":
        raise ValueError("Unexpected Python conversion")
    step = conv.saltos[0]
    comprobar(conv.veredicto, step.cobertura)
    return step.ms


def rust_one(probe, magick, source, dest):
    # Only the engine launch and header read live in Rust. The same FileX
    # verifier sees the private directory before the harness publishes.
    with DirectorioDeTrabajo() as work:
        result = invocacion.ejecutar([str(probe), magick, str(source)], cwd=work.ruta, timeout=90)
        if not result.ok:
            raise RuntimeError(f"Probe failed with code {result.rc}")
        header, engine = map(int, result.salida_txt.split())
        staged = work.destino("out.webp")
        start = perf_counter()
        report = contrato.verificar(staged, str(source), {"destino": "webp"}, work.censo())
        comprobar(report["veredicto"], report["cobertura"])
        verify = perf_counter() - start
        if work.sobrantes(["out.webp"]):
            raise ValueError("Undeclared probe output")
        work.recoger("out.webp", str(dest))
    return header / 1e6, engine / 1e6, verify * 1000


def grupos_http(sources, out):
    """Respect the public body limit even when Windows paths are long."""
    body = {"entradas": sources, "directorio_salida": str(out), "formato_destino": "webp"}
    if len(json.dumps(body).encode()) <= api.MAX_CUERPO:
        yield body
    else:
        if len(sources) < 2:
            raise ValueError("Input path exceeds the HTTP body limit")
        mid = len(sources) // 2
        yield from grupos_http(sources[:mid], out)
        yield from grupos_http(sources[mid:], out)


def revisar_lote(data, count):
    if (data["fallidos"] or data["convertidos"] != count
            or data["veredictos"]["ok"] != count):
        raise ValueError("Batch contains incomplete conversions")


def enviar(mode, fx, request, probe, magick, inputs, out):
    sources = [str(p) for p in inputs]
    dest = out / (inputs[0].stem + ".webp")
    one = len(inputs) == 1
    if mode == "cli":
        op = (["convertir", sources[0], str(dest)] if one
              else ["lote", "webp", str(out), "-"])
        proc = subprocess.run([sys.executable, "-X", "utf8", "-m", "filex", "--raiz",
                               str(out.parent), *op, "--json"], capture_output=True,
                              input=None if one else ("\n".join(sources) + "\n").encode(),
                              timeout=90 * len(inputs), check=True)
        data = json.loads(proc.stdout)
        if one:
            step, = data["saltos"]
            if not data["ok"] or step["motor"] != "imagemagick":
                raise ValueError("Unexpected CLI route")
            comprobar(data["veredicto"], step["cobertura"])
            return {"engine_ms": step["ms"]}
    elif mode == "http":
        if not one:
            jobs = 0
            for body in grupos_http(sources, out):
                data = http(request, body, lote=True)["resultado"]
                if data["estado"] != "completed":
                    raise ValueError("HTTP batch failed")
                revisar_lote(data, len(body["entradas"]))
                jobs += 1
            return {"http_jobs": jobs}
        data = http(request, {"entrada": sources[0], "salida": str(dest)})["resultado"]
        if (data["estado"] != "completed" or not data["ok"] or data.get("sin_verificar")
                or data.get("veredicto") != "ok" or data.get("motores") != ["imagemagick"]):
            raise ValueError("HTTP job lacks full coverage")
        return {"engine_ms": data["ms_motor"]}
    elif mode == "python":
        return {"engine_ms": sum(python_one(fx, src, out / (src.stem + ".webp"))
                                 for src in inputs)}
    elif mode == "rust":
        stages = [rust_one(probe, magick, src, out / (src.stem + ".webp")) for src in inputs]
        return dict(zip(("header_ms", "engine_ms", "verify_ms"), map(sum, zip(*stages))))
    else:
        raise ValueError(mode)
    revisar_lote(data, len(inputs))
    return {}


def serie(modos, entradas, repeticiones, probe=PROBE, *, medidor=recursos):
    if not entradas or repeticiones < 1:
        raise ValueError("Supply inputs and a positive repetition count")
    with TemporaryDirectory(prefix="fx-timing-") as temp:
        base = Path(temp).resolve()
        inputs = []
        for i, path in enumerate(entradas):
            src = base / f"{i:05d}.png"
            shutil.copyfile(path, src)
            validar_archivo(src, "png")
            inputs.append(src)
        start = perf_counter()
        fx = FileX([str(base)], [str(base)], entrada_unica=str(inputs[0]))
        discovery = (perf_counter() - start) * 1000
        motor = fx.motores["imagemagick"]
        if not motor.disponible:
            raise ValueError("ImageMagick unavailable")
        magick = str(Path(motor.ruta).resolve(strict=True))
        args = motor.orden(str(inputs[0]), "out.webp", {})
        orden(motor.nombre, args)
        if not Path(shutil.which(args[0])).samefile(magick):
            raise ValueError("Engine binary mismatch")
        expected = {}
        hashes = []
        for src in inputs:
            key = sha256(src.read_bytes()).hexdigest()
            if key not in expected:
                golden = base / f"{key}.webp"
                python_one(fx, src, golden)
                props = validar_archivo(golden, "webp")
                expected[key] = (sha256(golden.read_bytes()).hexdigest(), props)
            hashes.append(expected[key][0])

        with servidor(fx, base / "jobs") as request:
            for round_id in range(-3, repeticiones):
                offset = round_id % len(modos)
                for mode in modos[offset:] + modos[:offset]:
                    with TemporaryDirectory(dir=base) as folder:
                        out = Path(folder)
                        with medidor() as usage:
                            start = perf_counter()
                            stages = enviar(mode, fx, request, probe, magick, inputs, out)
                            elapsed = (perf_counter() - start) * 1000
                        # Equality is an independent post-timing guard on every arm.
                        total = 0
                        for src, digest in zip(inputs, hashes):
                            raw = (out / (src.stem + ".webp")).read_bytes()
                            if sha256(raw).hexdigest() != digest:
                                raise ValueError("Output differs from verified Python control")
                            total += len(raw)
                        if len(list(out.iterdir())) != len(inputs):
                            raise ValueError("Unexpected output count")
                        yield dict(mode=mode, n=len(inputs), iteration=round_id, ms=elapsed,
                                   python=platform.python_version(),
                                   input_sha256=key if len(expected) == 1 else None,
                                   output_sha256=hashes[0] if len(expected) == 1 else None,
                                   warmup=round_id < 0, bytes=total, build=motor.build,
                                   reference_discovery_ms=discovery, controls=list(CONTROLES),
                                   properties=[v[1] for v in expected.values()], **usage, **stages)


def medir(modo: str, entradas: list[str], repeticiones: int) -> list[dict]:
    return list(serie([modo], entradas, repeticiones))


def resumen(rows):
    result = {}
    for mode in MODOS:
        items = [r for r in rows if r["mode"] == mode and not r["warmup"]]
        times = sorted(r["ms"] for r in items)
        result[mode] = dict(count=len(times), p50=round(statistics.median(times), 3),
                            p95=round(times[math.ceil(0.95 * len(times)) - 1], 3),
                            cpu_ms=round(statistics.median(r["cpu_ms"] for r in items), 2),
                            rss_bytes=max(r["rss_bytes"] for r in items))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeticiones", type=int, default=30)
    parser.add_argument("--lotes", type=int, nargs="+", default=[1])
    parser.add_argument("--probe", type=Path, default=PROBE)
    parser.add_argument("--salida", type=Path, required=True)
    opts = parser.parse_args()
    src = ROOT / "corpus/imagen/alpha.png"
    opts.salida.mkdir(parents=True)
    for n in opts.lotes:
        rows = []
        with (opts.salida / f"{n}.jsonl").open("x", encoding="utf8") as stream:
            for row in serie(list(MODOS), [str(src)] * n, opts.repeticiones,
                             opts.probe.resolve(strict=True)):
                print(json.dumps(row), file=stream, flush=True)
                rows.append(row)
        print(platform.system(), n, json.dumps(resumen(rows)), flush=True)


if __name__ == "__main__":
    main()
