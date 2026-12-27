"""Synthetic changes to the original D1 and G1 PDF outputs."""
import csv
import sys
import tempfile
from pathlib import Path

import pymupdf

from filex.visual import comparar


def change(doc, case):
    if case == "missing":
        doc.delete_page(1)
        return
    page = doc[1]
    image = pymupdf.Rect(page.get_image_info()[0]["bbox"])
    if case == "shift":
        pix = page.get_pixmap(clip=image, dpi=96)
        page.draw_rect(image, color=None, fill=(1, 1, 1))
        page.insert_image(image + (10, 0, 10, 0), pixmap=pix)
    if case == "crop":
        rect = pymupdf.Rect(page.get_text("words")[0][:4])
        rect.x0 += rect.width / 2
        page.draw_rect(rect, color=None, fill=(1, 1, 1))
    if case == "patch":
        page.draw_rect(pymupdf.Rect(image.x0+10, image.y0+10, image.x0+30, image.y0+30),
                       color=None, fill=(0, 1, 0))
    if case == "tint":
        page.draw_rect(pymupdf.Rect(1, 1, 16, 16), color=None, fill=(0.98, 0.98, 0.98))


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["fixture", "case", "expected", "observed", "changed_pixels"])
    for arg in sys.argv[1:]:
        for case in ("resaved", "tint", "missing", "shift", "crop", "patch"):
            with tempfile.TemporaryDirectory() as folder:
                output = Path(folder) / "check.pdf"
                with pymupdf.open(arg) as doc:
                    change(doc, case)
                    doc.save(output)
                report = comparar(Path(arg), output)
            expected = {"resaved": "igual", "tint": "parcial"}.get(case, "cambio")
            writer.writerow([Path(arg).stem, case, expected, report["estado"],
                             sum(p.get("pixeles", 0) for p in report["paginas"])])
            assert expected == report["estado"], report


if __name__ == "__main__":
    main()
