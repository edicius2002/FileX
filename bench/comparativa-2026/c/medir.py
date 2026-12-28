"""Check a D5 transcript or an O2/O3 PDF with its original and Poppler text."""

import argparse
import json
from pathlib import Path
from unicodedata import normalize

import pymupdf


def clean(text):
    return " ".join(normalize("NFC", text).split())


def distance(a, b):
    costs = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        old, costs = costs, [i]
        for j, y in enumerate(b):
            costs.append(min(costs[-1] + 1, old[j + 1] + 1, old[j] + (x != y)))
    return costs[-1]


def measure(text, original=None, output=None):
    root = Path(__file__).resolve().parents[3]
    source = root / "corpus/pdf/REFERENCIA-d5.txt"
    reference = clean(source.read_text(encoding="utf-8").splitlines()[-1])
    assert distance(reference, reference) == 0
    assert distance(reference, reference.replace("1893", "1894")) == 1
    report = {}
    if original:
        with pymupdf.open(original) as src, pymupdf.open(output) as dst:
            if len(src) != len(dst):
                raise ValueError("Different page counts")
            rgb = []
            for before, after in zip(src, dst):
                a = before.get_pixmap(dpi=144, colorspace=pymupdf.csRGB, alpha=False)
                b = after.get_pixmap(dpi=144, colorspace=pymupdf.csRGB, alpha=False)
                rgb.append(a.irect == b.irect and a.samples == b.samples)
            report["rgb_equal"] = rgb
            if len(src) == 2:
                report["native_equal"] = clean(src[0].get_text()) == clean(dst[0].get_text())
            report["selection"] = {
                code: [dst[-1].get_textbox(rect) for rect in dst[-1].search_for(code)]
                for code in ("4.827/2026", "14", "15-402", "1893", "7-B", "9-Ñ", "12-K")
            }
            scan = clean(text.split("\f")[len(dst) - 1])
    else:
        scan = clean(text)
        native = " ".join(
            f"Columna {c} fila {r} 9-Ñ" for c in (1, 2) for r in (1, 2, 3)
        )
        if scan.startswith("Columna"):
            report["native_equal"] = scan.startswith(native + " ")
            scan = scan.removeprefix(native).strip()
    errors = distance(reference, scan)
    report.update(errors=errors, length=len(reference), cer=errors / len(reference))
    report["missing"] = [
        key for key in ("4.827/2026", "14", "15-402", "1893", "7-B", "9-Ñ", "12-K")
        if key not in scan
    ]
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", type=Path)
    parser.add_argument("--pdf", nargs=2, metavar=("INPUT", "OUTPUT"), type=Path)
    args = parser.parse_args()
    result = measure(args.text.read_text(encoding="utf-8"), *(args.pdf or []))
    print(json.dumps(result, ensure_ascii=False, indent=2))
