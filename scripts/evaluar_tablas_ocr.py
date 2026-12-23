"""Compara en CPU dos tablas escaneadas del censo estadounidense de 1909.

Uso y fuente en PLAN-OCR-GPU.md. No descarga datos ni publica el texto leído.
"""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

if __package__:
    from . import comparar_ocr as banco
    from .banco_ocr import CIFRAS
else:
    import comparar_ocr as banco
    from banco_ocr import CIFRAS


HUELLA = "d91e4f4445f9d56f4a5f707b2e6a67418988953b20bd23d7202a7d91931f198c"
# Transcripción visual previa al OCR. Tabla 11, cada década de 1790 a 1900.
# Tabla 12, densidades en 1790 y 1900. Ambas para los mismos dos grupos.
DATOS = (
    ("New England", "1009206 1233011 1471973 1660071 1954717 2234822 2728116 3135283 3487924 4010529 4700749 5592017", "16.3 90.2"),
    ("Maine", "96643 151719 228705 298335 399455 501793 583169 628279 626915 648936 661086 694466", "3.2 23.2"),
    ("New Hampshire", "141899 183858 214460 244161 269328 284574 317976 326073 318300 346991 376530 411588", "15.8 45.7"),
    ("Vermont", "85341 154465 217895 235981 280652 291948 314120 315098 330551 332286 332422 343641", "9.3 37.6"),
    ("Massachusetts", "378556 422845 472040 523287 610408 737699 994514 1231066 1457351 1783085 2238947 2805346", "47.1 348.9"),
    ("Rhode Island", "69112 69122 76931 83059 97199 108830 147545 174620 217353 276531 345506 428556", "63.4 407.0"),
    ("Connecticut", "237655 251002 261942 275248 297675 309978 370792 460147 537454 622700 746258 908420", "49.1 187.5"),
    ("Middle states", "1017087 1466838 2087376 2772594 3664412 4604345 5990267 7571201 8935821 10643486 12874713 15639413", "10.0 153.2"),
    ("New York", "340241 589051 959049 1372812 1918608 2428921 3097394 3880735 4382759 5082871 6003174 7268894", "7.1 152.6"),
    ("New Jersey", "184139 211149 245562 277575 320823 373306 489555 672035 906096 1131116 1444933 1883669", "24.7 250.3"),
    ("Pennsylvania", "433611 602365 810091 1049458 1348233 1724033 2311786 2906215 3521951 4282891 5258113 6302115", "9.6 140.1"),
    ("Delaware", "59096 64273 72674 72749 76748 78085 91532 112216 125015 146608 168493 184735", "30.2 94.3"),
)
REGIONES = (0, 7)


def referencia(tabla):
    filas = {}
    for nombre, poblacion, densidad in DATOS:
        if tabla == 11:
            filas[nombre] = [f"{int(n):,}" for n in poblacion.split()]
        elif tabla == 12:
            if nombre == "New England":
                nombre += " states"
            filas[nombre] = densidad.split()
        else:
            raise ValueError("Tabla desconocida")
    return filas


def en_orden(ref, lectura):
    """Longitud de la subsecuencia común más larga, contando repeticiones."""
    anterior = [0] * (len(lectura) + 1)
    for esperado in ref:
        fila = [0]
        for j, valor in enumerate(lectura):
            fila.append(anterior[j] + 1 if valor == esperado else max(fila[-1], anterior[j + 1]))
        anterior = fila
    return anterior[-1]


def evaluar(filas, texto):
    """Asocia cifras a etiquetas únicas hasta la siguiente etiqueta reconocida."""
    patron = r"\b(?:" + "|".join(map(re.escape, filas)) + r")\b"
    salida = " ".join(texto.lower().split())
    marcas = list(re.finditer(patron.lower(), salida))
    nombres = [m.group() for m in marcas]
    halladas = {}
    for i, marca in enumerate(marcas):
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(salida)
        if nombres.count(marca.group()) == 1:
            halladas[marca.group()] = CIFRAS.findall(salida[marca.end():fin])

    ref = [v for valores in filas.values() for v in valores]
    leidas = CIFRAS.findall(salida)
    detalle = []
    for nombre, valores in filas.items():
        serie = halladas.get(nombre.lower())
        detalle.append(dict(etiqueta_unica=serie is not None, exacta=serie == valores,
                            cifras_ref=len(valores), en_orden=en_orden(valores, serie or [])))
    # El comparador común requiere una referencia de caracteres. CER auxiliar
    # sobre etiquetas y cifras, sin los puntos guía de la tipografía.
    original = " ".join(k + " " + " ".join(v) for k, v in filas.items())
    norm = banco.ocr_eval.norm_acentos
    return dict(chars_ref=len(norm(original)),
                distancia=banco.ocr_eval.lev(norm(original), norm(salida)),
                cifras_ref=len(ref), cifras_leidas=len(leidas),
                presentes=sum((Counter(ref) & Counter(leidas)).values()),
                en_orden=en_orden(ref, leidas), secuencia_exacta=ref == leidas,
                etiquetas_en_orden=nombres == [k.lower() for k in filas],
                filas_exactas=sum(f["exacta"] for f in detalle), detalle=detalle)


def recortes(pagina, tabla):
    """Mantiene los píxeles originales dentro del área indicada a 300 ppp."""
    from PIL import Image, ImageDraw

    if tabla == 11:
        zona = pagina.crop((255, 563, 2360, 1005))
        # Límites oblicuos para excluir el texto de las filas contiguas.
        cortes = [[(0, 13), (900, 13), (2104, 32)], [(0, 53), (2104, 82)],
                  [(0, 231), (2104, 259)], [(0, 276), (2104, 303)],
                  [(0, 408), (800, 408), (2104, 437)]]
    else:
        zona = pagina.crop((1392, 702, 2464, 1100))
        cortes = [[(0, y), (1071, y)] for y in (0, 48, 221, 271, 397)]
    filas = referencia(tabla)
    for sufijo, inicio, fin, indices in (
            ("bloque", 0, 4, range(len(filas))),
            ("norte", 0, 1, [REGIONES[0]]),
            ("centro", 2, 3, [REGIONES[1]])):
        mascara = Image.new("1", zona.size)
        ImageDraw.Draw(mascara).polygon(cortes[inicio] + cortes[fin][::-1], fill=1)
        imagen = Image.new("L", zona.size, 255)
        imagen.paste(zona, mask=mascara)
        ref = {k: v for i, (k, v) in enumerate(filas.items()) if i in indices}
        yield f"t{tabla}-{sufijo}", imagen.crop(mascara.getbbox()), ref


def preparar(pdf, gs, base):
    datos = pdf.read_bytes()
    if hashlib.sha256(datos).hexdigest() != HUELLA:
        raise ValueError("El PDF no coincide con el capítulo reservado")
    from PIL import Image

    muestras, referencias = [], {}
    subprocess.run([gs, "-q", "-dSAFER", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pnggray",
                    "-r300", "-dFirstPage=7", "-dLastPage=8",
                    f"-sOutputFile={base / 'p%d.png'}", "-"], input=datos,
                   stdout=subprocess.DEVNULL, timeout=60, check=True)
    for i, tabla in enumerate((11, 12), 1):
        with Image.open(base / f"p{i}.png") as pagina:
            if pagina.size != (2550, 3300):
                raise ValueError("Tamaño inesperado a 300 ppp")
            for doc, imagen, ref in recortes(pagina, tabla):
                ruta = base / (doc + ".png")
                imagen.save(ruta)
                referencias[doc] = ref
                muestras.append(dict(doc=doc, sha256=hashlib.sha256(ruta.read_bytes()).hexdigest(),
                                     referencia_sha256=hashlib.sha256(json.dumps(ref).encode()).hexdigest()))
    return muestras, referencias


def ejecutar(pdf, gs, motores):
    from PIL import __version__ as pillow

    version = subprocess.check_output([gs, "--version"], text=True, timeout=15).strip()
    with tempfile.TemporaryDirectory(prefix="filex-tablas-") as tmp:
        base = Path(tmp)
        muestras, refs = preparar(pdf, gs, base)
        resultados = [banco.medir(motor, banco.ocr.python_ocr(motor, "cpu"), base, muestras, 1,
                                  "cpu", evaluar=lambda m, t: evaluar(refs[m["doc"]], t))
                      for motor in motores]
    return dict(banco="censo-1909", pdf_sha256=HUELLA, ghostscript=version, pillow=pillow,
                muestras=muestras, resultados=resultados)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--motor", action="append", choices=("rapidocr", "tesseract"))
    p.add_argument("--gs", help="Ejecutable de Ghostscript")
    args = p.parse_args()
    motores = args.motor or ["tesseract", "rapidocr"]
    if len(set(motores)) != len(motores) or len(motores) > 1 and os.environ.get("FILEX_PY_OCR"):
        p.error("Usa motores distintos y desactiva FILEX_PY_OCR al comparar varios")
    local = banco.RAIZ / ".venv-motores" / "Library" / "bin" / "gswin64c.exe"
    gs = args.gs or (str(local) if local.is_file() else shutil.which("gswin64c") or shutil.which("gs"))
    if not gs:
        p.error("Indica el ejecutable de Ghostscript mediante --gs")
    try:
        informe = ejecutar(args.pdf, gs, motores)
    except ImportError:
        p.error("Usa el entorno de RapidOCR con Pillow")
    except (ValueError, OSError, subprocess.SubprocessError):
        p.error("Comprueba la huella del capítulo IV, Ghostscript y los entornos OCR")
    print(json.dumps(informe, indent=2))
    return 0 if all(r["completo"] for r in informe["resultados"]) else 1


if __name__ == "__main__":
    sys.exit(main())
