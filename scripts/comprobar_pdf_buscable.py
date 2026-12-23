"""Control sintético para Tesseract PDF. No procesa documentos del usuario."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree as ET


PALABRAS = "Inventario 2026 Lima 71629 Costo 12345".split()


def comprobar(xml, filas):
    """Seleccionar palabras por su posición, sin usar el orden del TSV para ordenar el PDF."""
    spans = ET.fromstring(xml).findall("span")
    palabras = ["".join(c.attrib["c"] for c in s.findall("char")).strip() for s in spans]
    if palabras != PALABRAS or [f["text"] for f in filas] != PALABRAS:
        raise ValueError("texto distinto o fuera de orden")
    puntos = [tuple(map(float, s.attrib["bbox"].split())) for s in spans]
    errores = []
    for fila in filas:
        x, y, ancho, alto = (int(fila[k]) for k in ("left", "top", "width", "height"))
        # 144 ppp, dos píxeles por punto. Ghostscript informa la línea de base.
        seleccion = [(i, px, py) for i, (px, py, _, _) in enumerate(puntos)
                     if x - 3 <= 2 * px <= x + ancho and y <= 2 * py <= y + alto + 3]
        if len(seleccion) != 1 or palabras[seleccion[0][0]] != fila["text"]:
            raise ValueError("selección por coordenadas incorrecta")
        _, px, py = seleccion[0]
        errores.append(max(abs(2 * px - x), abs(2 * py - y - alto)))
    if max(errores) > 3:
        raise ValueError("capa desplazada")
    return dict(palabras=len(palabras), error_maximo_px=max(errores))


def medir(gs, tesseract, magick, base):
    def ejecutar(*args):
        subprocess.run(args, check=True, cwd=base, timeout=60)

    comun = [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dPDFSTOPONERROR"]
    png = [*comun, "-sDEVICE=pnggray", "-r144"]
    ejecutar(*png, "-g1200x600", "-sOutputFile=origen.png", "-c",
             "/Helvetica findfont 24 scalefont setfont 52 230 moveto (Inventario 2026) show "
             "52 150 moveto (Lima 71629) show 52 70 moveto (Costo 12345) show showpage")
    ejecutar(tesseract, "origen.png", "buscable", "--dpi", "144", "-l", "eng",
             "--psm", "6", "pdf", "tsv")
    ejecutar(*comun, "-sDEVICE=txtwrite", "-dTextFormat=0", "-sOutputFile=texto.xml",
             "buscable.pdf")
    ejecutar(*png, "-sOutputFile=vuelta.png", "buscable.pdf")
    ejecutar(magick, "compare", "-metric", "AE", "origen.png", "vuelta.png", "null:")
    with (base / "buscable.tsv").open(encoding="utf-8") as f:
        filas = [r for r in csv.DictReader(f, delimiter="\t") if r["level"] == "5"]
    return comprobar((base / "texto.xml").read_bytes(), filas)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for nombre in ("gs", "magick", "tesseract"):
        p.add_argument("--" + nombre, type=Path, required=True)
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(medir(a.gs.resolve(), a.tesseract.resolve(), a.magick.resolve(), Path(tmp))))
