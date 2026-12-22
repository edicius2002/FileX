"""Compara capturas PNG con una decodificación secuencial sin filtro de selección.

Ejecutar desde la raíz con python -m scripts.medir_fotogramas informe.json.
"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from filex.certificacion import _fuente_ffmpeg
from filex.motores import FFmpeg
from filex.nucleo import FileX


def medir(base: Path) -> list[dict]:
    fx = FileX(raices_lectura=[str(base)], raices_escritura=[str(base)])
    ff = fx.motores["ffmpeg"].binario
    im = fx.motores["imagemagick"].binario
    filas = []
    for ext in (*FFmpeg._VIDEO, "gif"):
        origen = base / f"original.{ext}"
        if ext == "gif":
            orden = [ff, "-v", "error", "-f", "lavfi", "-i",
                     "testsrc2=size=320x180:rate=24:duration=2", str(origen)]
        else:
            orden = _fuente_ffmpeg(ff, origen)
        subprocess.run(orden, timeout=60, check=True)
        secuencia = subprocess.check_output(
            [ff, "-v", "error", "-i", str(origen), "-map", "0:V:0", "-fps_mode",
             "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], timeout=60)
        tam = 320 * 180 * 3
        if len(secuencia) != 48 * tam:
            raise ValueError(f"Muestra incompleta de {ext}")
        destino = base / "captura.png"
        for n in (1, 24, 48, 49):
            destino.write_bytes(b"anterior")
            c = fx.convertir(str(origen), str(destino), {"fotograma": n})
            if n == 49:
                coincide = not c.ok and destino.read_bytes() == b"anterior"
            else:
                referencia = secuencia[(n - 1) * tam:n * tam]
                coincide = c.ok and subprocess.check_output(
                    [im, str(destino), "-depth", "8", "rgb:-"], timeout=15) == referencia
            filas.append(dict(origen=ext, fotograma=n, comprobacion=(
                "destino intacto ante rechazo" if n == 49 else "RGB exacto"), coincide=coincide))
    return filas


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("informe", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        filas = medir(Path(tmp).resolve())
    args.informe.write_text(json.dumps(filas, indent=2) + "\n", encoding="utf-8")
    print(sum(f["coincide"] for f in filas), "de", len(filas), "controles correctos")
    return int(not all(f["coincide"] for f in filas))


if __name__ == "__main__":
    raise SystemExit(main())
