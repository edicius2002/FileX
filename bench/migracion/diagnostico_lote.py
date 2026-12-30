"""Trace two serial HTTP jobs in an isolated output directory."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import stat
from tempfile import TemporaryDirectory
import threading

from filex import api
from filex.nucleo import FileX
from .latencia import orden, python_one, revisar_lote, validar_archivo
from .referencia import ROOT, http, servidor


class Seguimiento:
    """Record the publication and two later observations of the same names."""

    def __init__(self, out, control, stream):
        self.out = out
        self.control = control
        self.stream = stream
        self.esperadas = set()
        self.publicaciones = Counter()
        self.grupo = 0
        self.ok = True
        self.lock = threading.Lock()

    def evento(self, etapa, **data):
        fila = dict(utc=datetime.now(timezone.utc).isoformat(), etapa=etapa, grupo=self.grupo, **data)
        print(json.dumps(fila), file=self.stream, flush=True)

    def observar(self, path):
        try:
            if not stat.S_ISREG(path.lstat().st_mode):
                return "no_regulares"
            with path.open("rb") as f:
                return "iguales" if f.read(len(self.control) + 1) == self.control else "distintas"
        except FileNotFoundError:
            return "ausentes"
        except OSError:
            return "inaccesibles"

    def publicada(self, path):
        resultado = self.observar(path)
        with self.lock:
            self.publicaciones[path.name] += 1
            self.ok &= resultado == "iguales"
            self.evento("publicacion", nombre=path.name, resultado=resultado)

    def comprobar(self, etapa, **datos):
        nombres = {p.name for p in self.out.iterdir()}
        errores = dict(ausentes=[], distintas=[], no_regulares=[], inaccesibles=[])
        for name in sorted(self.esperadas):
            estado = self.observar(self.out / name)
            if estado != "iguales":
                errores[estado].append(name)
        extras = sorted(nombres - self.esperadas)
        errores["sin_publicar"] = sorted(self.esperadas - self.publicaciones.keys())
        errores["repetidas"] = sorted(k for k, n in self.publicaciones.items() if n > 1)
        self.ok &= not any(errores.values()) and nombres == self.esperadas == self.publicaciones.keys()
        self.evento(etapa, presentes=len(nombres), extras=extras, **errores, **datos)

    def enviar(self, request, entradas):
        mid = len(entradas) // 2
        # Measure the actual UTF-8 JSON payloads used by referencia.servidor.
        # Never start a partial run or silently split the second half again.
        grupos = []
        for paths in (entradas[:mid], entradas[mid:]):
            body = dict(entradas=[str(p) for p in paths], directorio_salida=str(self.out),
                        formato_destino="webp")
            size = len(json.dumps(body).encode("utf8"))
            if size > api.MAX_CUERPO:
                raise ValueError("HTTP MAX_CUERPO exceeded. Use a shorter temporary directory.")
            grupos.append((paths, body, size))
        for grupo, (paths, body, size) in enumerate(grupos, 1):
            self.grupo = grupo
            nombres = [p.stem + ".webp" for p in paths]
            self.esperadas.update(nombres)
            self.evento("envio", esperadas=nombres, bytes_http=size)
            reply = http(request, body, lote=True)
            data = reply["resultado"]
            jid = reply["inicio"]["job_id"]
            self.comprobar("cierre", job_id=jid, estado=data["estado"], convertidos=data.get("convertidos"),
                           fallidos=data.get("fallidos"), veredictos=data.get("veredictos"),
                           trabajo_ms=data.get("ms"))
            if data["estado"] != "completed" or data["job_id"] != jid:
                raise ValueError("Unexpected HTTP job result")
            revisar_lote(data, len(paths))

    def validar(self):
        self.comprobar("validacion")
        if not self.ok:
            raise ValueError("Inconsistent HTTP batch")


class FileXObservado(FileX):
    seguimiento = None

    def _publicar_archivo(self, origen, destino, *, exclusivo=False):
        marca = super()._publicar_archivo(origen, destino, exclusivo=exclusivo)
        if self.seguimiento is not None:
            self.seguimiento.publicada(Path(destino))
        return marca


def reproducir(base, lote, stream, trabajadores=1):
    os.environ.update(FILEX_CACHE_DIR=str(base / "cache"), MAGICK_OCL_DEVICE="OFF")
    source = ROOT / "corpus/imagen/alpha.png"
    validar_archivo(source, "png")
    first = max(0, 942 - lote)
    inputs = [base / f"{i:05d}.png" for i in range(first, first + lote)]
    for path in inputs:
        shutil.copyfile(source, path)
    out = base / "salidas"
    out.mkdir()
    fx = FileXObservado([str(base)], [str(base)], entrada_unica=str(inputs[0]))
    engine = fx.motores["imagemagick"]
    if not engine.disponible:
        raise RuntimeError("ImageMagick unavailable")
    orden(engine.nombre, engine.orden(str(inputs[0]), "out.webp", {}))
    golden = base / "control.webp"
    python_one(fx, inputs[0], golden)
    validar_archivo(golden, "webp")
    trace = Seguimiento(out, golden.read_bytes(), stream)
    trace.evento("control", lote=lote, trabajadores=trabajadores, motor=engine.build,
                 sha256=sha256(trace.control).hexdigest())
    fx.seguimiento = trace
    with servidor(fx, base / "jobs", trabajadores_lote=trabajadores) as request:
        trace.enviar(request, inputs)
        trace.validar()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lote", type=int, default=20)
    parser.add_argument("--trabajadores", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    if not 10 <= args.lote <= 50 and args.lote != 1000:
        parser.error("Use 10–50 images or the original batch size of 1000")
    args.salida.mkdir(mode=0o700, parents=True)
    with TemporaryDirectory(prefix="fx-timing-") as tmp:
        base = Path(tmp).resolve()
        with (args.salida / "traza.jsonl").open("x", encoding="utf8") as stream:
            try:
                reproducir(base, args.lote, stream, args.trabajadores)
            except Exception:
                shutil.copytree(base, args.salida / "fallo", symlinks=True)
                raise
    print(f"OK · {args.lote} WebP · 2 HTTP jobs")


if __name__ == "__main__":
    main()
