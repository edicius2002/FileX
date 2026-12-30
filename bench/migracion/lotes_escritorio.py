"""Real ImageMagick acceptance for the desktop bridge. Requires the LFS alpha fixture."""
from pathlib import Path
import shutil
import tempfile
import time
import uuid

from filex.escritorio import abrir, procesar


def main():
    fixture = Path(__file__).resolve().parents[2] / "corpus/imagen/alpha.png"
    if not fixture.read_bytes().startswith(b"\x89PNG"):
        raise RuntimeError("Materialize the Git LFS fixture first")
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        source = home / "inputs"
        source.mkdir()
        output = home / "out"
        output.mkdir()
        service = abrir(source, output, home / "state", uuid.uuid4().hex)

        def call(method, **args):
            response = procesar(dict(version=1, id=uuid.uuid4().hex, metodo=method, args=args), service)
            return response["resultado"]

        def batch(items):
            start = call("batch", entradas=[str(f) for f in items],
                         directorio_salida=str(output), formato_destino="webp")
            deadline = time.monotonic() + 180
            failures, page = [], 1
            while time.monotonic() < deadline:
                job = call("job", job_id=start["job_id"], accion="resultado", pagina_fallos=page)
                if job["estado"] == "working":
                    time.sleep(job["sondeo_ms"] / 1000)
                    continue
                failures.extend(f["indice"] for f in job["fallos"])
                if "siguiente_pagina_fallos" not in job:
                    assert job["convertidos"] + len(failures) == len(items)
                    return failures, page
                page = job["siguiente_pagina_fallos"]
            raise TimeoutError("desktop batch")

        try:
            assert "webp" in call("list_targets", formato_origen="png")["destinos"]
            for pos in (1, 5, 10, 41):
                files = [source / f"case-{pos}-{i}.png" for i in range(1, 42 if pos == 41 else 11)]
                for i, f in enumerate(files, 1):
                    if i == pos or pos == 41:
                        f.write_bytes(b"broken")
                    else:
                        shutil.copyfile(fixture, f)
                indices, pages = batch(files)
                assert indices == (list(range(1, 42)) if pos == 41 else [pos]), indices
                assert pages == (3 if pos == 41 else 1)
                saved = {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in output.iterdir()}
                corrected = [files[i-1] for i in indices]
                for f in corrected:
                    shutil.copyfile(fixture, f)
                assert batch(corrected) == ([], 1)
                assert all((p.stat().st_mtime_ns, p.read_bytes()) == stamp for p, stamp in saved.items())
                assert all((output / f.with_suffix(".webp").name).stat().st_size for f in files)
                print(pos, len(indices), "failures,", pages, "page(s), retry OK", flush=True)
        finally:
            service.trabajos.cerrar()


if __name__ == "__main__":
    main()
