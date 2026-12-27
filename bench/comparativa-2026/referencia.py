"""FileX reference. Run from the checkout with the six engines on PATH."""

import json
import subprocess
import sys
import time
from pathlib import Path

base = Path(".venv-compara")
root = base / "R"
inputs = base / "inputs"
jobs = {
    "I1": ("corpus/imagen/alpha.png", "webp"),
    "I2": ("corpus/imagen/tipico.png", "avif"),
    "I3": ("corpus/imagen/tipico.jpg", "png"),
    "V1": ("corpus/video/patologico_2pistas.mkv", "mp4"),
    "A1": ("corpus/audio/trivial.wav", "flac"),
    "D1": (inputs / "D1.docx", "pdf"),
    "G1": (inputs / "G1.pptx", "jpg"),
    "G2": (inputs / "G2.epub", "rtf"),
    "O1": ("corpus/pdf/escaneado_d5.pdf", "txt"),
    "O2": ("corpus/pdf/escaneado_d5.pdf", "pdf"),
    "O3txt": (inputs / "O3.pdf", "txt"),
    "O3pdf": (inputs / "O3.pdf", "pdf"),
    "O3forced": (inputs / "O3.pdf", "pdf"),
}


def run(folder, key, args):
    start = time.perf_counter()
    cmd = [sys.executable, "-B", "-X", "utf8", "-m", "filex", *map(str, args), "--json"]
    proc = subprocess.run(cmd, check=False, capture_output=True, timeout=2400)
    (folder / (key + ".json")).write_bytes(proc.stdout)
    (folder / (key + ".log")).write_bytes(proc.stderr)
    elapsed = round(time.perf_counter() - start, 3)
    print(
        key,
        proc.returncode,
        elapsed,
        proc.stderr.decode(errors="replace")[-180:],
        flush=True,
    )
    with (folder / "calls.jsonl").open("a", encoding="utf8") as stream:
        print(json.dumps([cmd, elapsed, proc.returncode]), file=stream)


def main():
    folder = root / sys.argv[1]
    folder.mkdir(parents=True, exist_ok=False)
    run(folder, "motores", ["motores"])
    for name, (src, ext) in jobs.items():
        if len(sys.argv) > 2 and name not in sys.argv[2:]:
            continue
        dest = folder / (name + "." + ext)
        if name.startswith("O"):
            args = [
                "ocr",
                src,
                dest,
                "--motor",
                "tesseract",
                "--idioma",
                "es",
                "--ppp",
                "300",
            ]
            if name == "O3forced":
                args.append("--forzar-ocr")
        else:
            args = ["convertir", src, dest]
        run(folder, name, ["--raiz", ".", *args])
    if sys.argv[1] == "base":
        run(folder, "certificacion", ["certificar", "--repetir"])


if __name__ == "__main__":
    main()
