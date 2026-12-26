"""Control sintético para Tesseract PDF. No procesa documentos del usuario."""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree as ET


PALABRAS = "Inventario 2026 Lima 71629 Costo 12345".split()
# Plano previo al OCR, en orden de lectura. Cada origen (x, línea de base)
# está en puntos desde la esquina superior izquierda de la página de 600 × 300.
DOS_COLUMNAS = (
    ("Inventario", 52, 40), ("2026", 164, 40),
    ("Lima", 52, 71), ("71629", 111, 71),
    ("Costo", 52, 102), ("12345", 123, 102),
    ("Precio", 52, 133), ("45381", 126, 133),
    ("Suma", 52, 164), ("58123", 122, 164),
    ("Reserva", 362, 40), ("2025", 458, 40),
    ("Tacna", 362, 71), ("52814", 436, 71),
    ("Total", 362, 102), ("67890", 422, 102),
    ("Ventas", 362, 133), ("99524", 444, 133),
    ("Saldo", 362, 164), ("22139", 430, 164),
)


def _comprobar_plano(puntos):
    for indice, (palabra, x, y) in enumerate(DOS_COLUMNAS):
        # A 20 puntos del inicio hay tinta o espacio interior en todas las
        # palabras del plano. txtwrite sólo da la línea de base en vertical.
        seleccion = [i for i, (izq, arriba, der, abajo) in enumerate(puntos)
                     if izq <= x + 20 <= der and max(abs(arriba - y), abs(abajo - y)) <= 1.5]
        # Helvetica deja hasta tres puntos antes de la primera marca visible.
        if seleccion != [indice] or abs(puntos[indice][0] - x) > 3:
            raise ValueError(f"selección incorrecta en el plano para {palabra}")


def comprobar(xml, filas, *, dos_columnas=False):
    """Seleccionar palabras por su posición, sin usar el orden del TSV para ordenar el PDF."""
    spans = ET.fromstring(xml).findall("span")
    palabras = ["".join(c.attrib["c"] for c in s.findall("char")).strip() for s in spans]
    esperadas = [p[0] for p in DOS_COLUMNAS] if dos_columnas else PALABRAS
    for origen, leidas in (("PDF", palabras), ("TSV", [f["text"] for f in filas])):
        if leidas != esperadas:
            posicion = next((i for i, (a, b) in enumerate(zip(leidas, esperadas)) if a != b),
                            min(len(leidas), len(esperadas)))
            raise ValueError(f"texto distinto o fuera de orden en {origen}, palabra {posicion + 1}")
    puntos = [tuple(map(float, s.attrib["bbox"].split())) for s in spans]
    if any(len(p) != 4 or not all(map(math.isfinite, p)) or p[0] >= p[2] or p[1] > p[3]
           for p in puntos):
        raise ValueError("coordenadas inválidas en el PDF")
    if dos_columnas:
        _comprobar_plano(puntos)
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


def medir(gs, tesseract, magick, base, *, dos_columnas=False):
    def ejecutar(*args):
        subprocess.run(args, check=True, cwd=base, stdin=subprocess.DEVNULL, timeout=60)

    comun = [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dPDFSTOPONERROR"]
    png = [*comun, "-sDEVICE=pnggray", "-r144"]
    if dos_columnas:
        dibujo = " ".join(f"{x} {300 - y} moveto ({texto}) show"
                          for texto, x, y in DOS_COLUMNAS)
    else:
        dibujo = ("52 230 moveto (Inventario 2026) show "
                  "52 150 moveto (Lima 71629) show 52 70 moveto (Costo 12345) show")
    ejecutar(*png, "-g1200x600", "-sOutputFile=origen.png", "-c",
             f"/Helvetica findfont 24 scalefont setfont {dibujo} showpage")
    ejecutar(tesseract, "origen.png", "buscable", "--dpi", "144", "-l", "eng",
             "--psm", "3" if dos_columnas else "6", "pdf", "tsv")
    ejecutar(*comun, "-sDEVICE=txtwrite", "-dTextFormat=0", "-sOutputFile=texto.xml",
             "buscable.pdf")
    ejecutar(*png, "-sOutputFile=vuelta.png", "buscable.pdf")
    ejecutar(magick, "compare", "-metric", "AE", "origen.png", "vuelta.png", "null:")
    with (base / "buscable.tsv").open(encoding="utf-8") as f:
        filas = [r for r in csv.DictReader(f, delimiter="\t") if r["level"] == "5"]
    return comprobar((base / "texto.xml").read_bytes(), filas, dos_columnas=dos_columnas)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for nombre in ("gs", "magick", "tesseract"):
        p.add_argument("--" + nombre, type=Path, required=True)
    p.add_argument("--dos-columnas", action="store_true",
                   help="validar veinte palabras en dos columnas contra el plano original")
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(medir(a.gs.resolve(), a.tesseract.resolve(), a.magick.resolve(), Path(tmp),
                               dos_columnas=a.dos_columnas)))
