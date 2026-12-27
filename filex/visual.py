"""Compare visual references with PDF output locally, without recognizing text."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

DPI = 96
MAX_PAGES = 100
MAX_PIXELS = 8_000_000


def diferencias(a: bytes, b: bytes, width: int, height: int) -> dict:
    """Report the half-open box of substantial RGB changes at the same scale."""
    stride = width * 3
    if width <= 0 or height <= 0 or len(a) != len(b) or len(a) != stride * height:
        raise ValueError("Tamaño de imagen RGB incorrecto")
    if a == b:
        return {"estado": "igual", "pixeles": 0}
    count = right = bottom = 0
    left, top = width, height
    for y in range(height):
        start = stride * y
        if a[start:start + stride] == b[start:start + stride]:
            continue
        for x in range(width):
            i = start + 3 * x
            if (abs(a[i] - b[i]) <= 12 and abs(a[i+1] - b[i+1]) <= 12
                    and abs(a[i+2] - b[i+2]) <= 12):
                continue
            count += 1
            left, right = min(left, x), max(right, x + 1)
            top, bottom = min(top, y), max(bottom, y + 1)
    return {"estado": "cambio" if count >= 8 else "parcial", "pixeles": count,
            "region": [left, top, right, bottom] if count else None}


def comparar(referencia: Path, resultado: Path) -> dict:
    """Read two local PDFs. A partial comparison never certifies equivalence."""
    import pymupdf

    pages = []
    with pymupdf.open(referencia) as a, pymupdf.open(resultado) as b:
        if any(not doc.is_pdf or doc.needs_pass or not len(doc) for doc in (a, b)):
            raise ValueError("Se requieren dos PDF legibles, sin contraseña y con páginas")
        result = {"ppp": DPI, "recuento": [len(a), len(b)], "paginas": pages}
        if len(a) != len(b):
            return dict(result, estado="cambio", motivo="recuento")
        if len(a) > MAX_PAGES:
            return dict(result, estado="parcial", motivo="límite de páginas")
        scale = pymupdf.Matrix(DPI / 72, DPI / 72)
        for index in range(len(a)):
            pa, pb = a[index], b[index]
            rect = (pa.rect * scale).irect
            if rect != (pb.rect * scale).irect:
                row = dict(estado="cambio", motivo="dimensiones")
            elif not 0 < rect.width * rect.height <= MAX_PIXELS:
                row = dict(estado="parcial", motivo="límite de píxeles")
            else:
                x, y = (page.get_pixmap(dpi=DPI, colorspace=pymupdf.csRGB, alpha=False)
                        for page in (pa, pb))
                row = diferencias(x.samples, y.samples, x.width, x.height)
            pages.append(dict(pagina=index + 1, **row))
    states = {p["estado"] for p in pages}
    result["estado"] = next(s for s in ("cambio", "parcial", "igual") if s in states)
    return result


def main():
    parser = argparse.ArgumentParser(description="Comparar dos PDF locales a 96 ppp")
    parser.add_argument("referencia", type=Path)
    parser.add_argument("resultado", type=Path)
    args = parser.parse_args()
    try:
        report = comparar(args.referencia, args.resultado)
    except ImportError:
        parser.error("Se requiere PyMuPDF para la comparación visual")
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False))
    return {"igual": 0, "cambio": 1, "parcial": 3}[report["estado"]]


if __name__ == "__main__":
    raise SystemExit(main())
