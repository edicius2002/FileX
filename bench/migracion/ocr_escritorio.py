"""Compare a mixed-PDF desktop OCR job with CLI using preinstalled engines."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

from filex import ocr_pdf
from filex.escritorio import abrir, procesar


def comparar(pdf, motor, dispositivo, formato, paginas, idioma):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        docs = root / "docs"
        docs.mkdir()
        source = docs / "mixed.pdf"
        shutil.copyfile(pdf, source)
        dest, ref = (docs / f"{name}.{formato}" for name in ("desktop", "reference"))
        service = abrir(docs, docs, root / "state", uuid.uuid4().hex)

        def call(method, **args):
            reply = procesar(dict(version=1, id=uuid.uuid4().hex, metodo=method, args=args), service)
            if "error" in reply:
                raise RuntimeError(reply["error"])
            return reply["resultado"]

        options = dict(motor=motor, dispositivo=dispositivo, paginas=paginas, idioma=idioma)
        if formato == "pdf":
            options["forzar_ocr"] = True
        try:
            job = call("ocr", entrada=str(source), salida=str(dest), **options)
            deadline = time.monotonic() + 360
            while job["estado"] == "working":
                if time.monotonic() > deadline:
                    raise TimeoutError("desktop OCR")
                time.sleep(job["sondeo_ms"] / 1000)
                job = call("job", job_id=job["job_id"], accion="resultado")
            if job["estado"] != "completed":
                assert not dest.exists()
                raise RuntimeError(job.get("motivo", "failed"))
        finally:
            service.trabajos.cerrar()

        cmd = [sys.executable, "-X", "utf8", "-m", "filex", "--raiz", str(docs),
               "ocr", str(source), str(ref), "--json", "--motor", motor, "--idioma", idioma,
               "--paginas", paginas, "--dispositivo", dispositivo]
        if formato == "pdf":
            cmd.append("--forzar-ocr")
        proc = subprocess.run(cmd, capture_output=True, timeout=360)
        if proc.returncode:
            raise RuntimeError("CLI failed")
        info = json.loads(proc.stdout)
        for key in ("veredicto", "motor", "dispositivo", "caracteres", "idioma_pedido"):
            assert job[key] == info[key], key
        assert job.get("aviso", False) == bool(info["aviso"])
        assert job["alternativa_cpu"] == bool(info["motivo_alternativa"])
        assert job["paginas"] == len(info["paginas"])
        assert job["paginas_nativas"] == sum(p["origen"] == "nativo" for p in info["paginas"])
        if dispositivo == "cuda":
            assert job["dispositivo"] == "cuda" and not job["alternativa_cpu"]
        if formato == "pdf":
            # Re-read each output separately. PDF creation dates can differ.
            layers = []
            for i, path in enumerate((dest, ref)):
                folder = root / f"check-{i}"
                folder.mkdir()
                copy = folder / "read.pdf"
                shutil.copyfile(path, copy)
                layers.append(ocr_pdf.texto_buscable(copy, list(range(1, job["paginas"] + 1)), 60))
            assert layers[0] == layers[1] and any(v.strip() for v in layers[0].values())
        else:
            assert dest.read_bytes() == ref.read_bytes()
            blocks = dest.read_text(encoding="utf8").split("\n\f\n")
            assert len(blocks) == job["paginas"] and all(b.strip() for b in blocks)
            log = json.dumps(job, ensure_ascii=False)
            for path in Path(service.trabajos.dir).glob("*.json"):
                log += path.read_text(encoding="utf8")
            assert not any(b.strip() in log for b in blocks)
        print("Matched CLI", formato, {k: job[k] for k in (
            "motor", "dispositivo", "paginas", "paginas_nativas", "caracteres", "veredicto")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--motor", default="tesseract")
    parser.add_argument("--dispositivo", default="cpu")
    parser.add_argument("--formato", choices=["txt", "pdf"], default="txt")
    parser.add_argument("--paginas", default="1-2")
    parser.add_argument("--idioma", default="auto")
    comparar(**vars(parser.parse_args()))
