"""Evalúa sin red la partición test CC0 de FoNDUE con los trabajadores CPU.

Uso: python scripts/evaluar_ocr_real.py RUTA_A_GROUNDTRUTH --motor rapidocr
La revisión, la preparación del directorio y las métricas están en PLAN-OCR-GPU.md.
"""

import argparse
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import re
import statistics
import sys
import tempfile
import unicodedata
from xml.etree import ElementTree

if __package__:
    from . import comparar_ocr as banco
    from .banco_ocr import CIFRAS
else:
    import comparar_ocr as banco
    from banco_ocr import CIFRAS


REVISION = "7a8f90bc654bf4ca6d7cd7ee5a03623a42bbc70d"
HUELLA = "af722761e8e66a66fb3c54ba5b2fa93ab718cdfe42a504af2368378557a332d6"
# Split/test.txt en orden, sin conservar las rutas absolutas de sus autores.
PLIEGOS = (("Moreno_026", 8), ("Moreno_078", 4), ("Moreno_292", 2), ("Varios_105", 4))
FECHAS = {"Moreno_026_1": "siete de octubre de 1571"}
TILDES = re.compile(r"[áéíóúàèòïüñ]")


def corpus(carpeta):
    """Valida el conjunto completo antes de decodificar imágenes o interpretar XML."""
    firma = hashlib.sha256()
    pares = []
    for pliego, paginas in PLIEGOS:
        extension = ".jpeg" if pliego == "Moreno_292" else ".jpg"
        for pagina in range(1, paginas + 1):
            doc = f"{pliego}_{pagina}"
            nombre = doc + extension
            imagen = (carpeta / nombre).read_bytes()
            xml = (carpeta / (doc + ".xml")).read_bytes()
            for datos in (imagen, xml):
                firma.update(hashlib.sha256(datos).digest())
            pares.append((nombre, imagen, xml))
    if firma.hexdigest() != HUELLA:
        raise ValueError("Corpus distinto de la revisión reservada")
    return pares


def transcripcion(xml, nombre, dimensiones):
    raiz = ElementTree.fromstring(xml)
    pagina, = raiz.findall(".//{*}Page")
    tam = tuple(int(pagina.attrib[k]) for k in ("WIDTH", "HEIGHT"))
    if tam != dimensiones or raiz.findtext(".//{*}fileName") != nombre:
        raise ValueError("El XML no corresponde a la imagen")
    # Este conjunto ALTO contiene exactamente un String por línea.
    lineas = []
    for linea in pagina.findall(".//{*}TextLine"):
        cadena, = linea.findall("{*}String")
        lineas.append(cadena.attrib["CONTENT"].strip())
    if not lineas or not all(lineas):
        raise ValueError("Referencia incompleta")
    return "\n".join(lineas)


def preparar(carpeta, base, giro, portada=None):
    from PIL import Image

    muestras, referencias = [], {}
    for nombre, imagen, xml in corpus(carpeta):
        doc = Path(nombre).stem
        if portada is not None and doc != portada:
            continue
        if giro and not doc.endswith("_1"):
            continue
        ruta = base / (doc + ".png")
        with Image.open(BytesIO(imagen)) as original:
            ref = transcripcion(xml, nombre, original.size)
            pagina = original.convert("RGB")
            if giro:
                pagina = pagina.rotate(giro, expand=True)
            pagina.save(ruta)
        referencias[doc] = ref
        muestras.append(dict(doc=doc, sha256=hashlib.sha256(ruta.read_bytes()).hexdigest(),
                             jpeg_sha256=hashlib.sha256(imagen).hexdigest(),
                             xml_sha256=hashlib.sha256(xml).hexdigest(),
                             referencia_sha256=hashlib.sha256(ref.encode()).hexdigest()))
    return muestras, referencias


def normalizar(texto):
    # El alfabeto castellano del banco B11 descartaría letras del pliego catalán.
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFC", texto).lower()).strip()


def evaluar(doc, referencia, texto):
    lev = banco.ocr_eval.lev
    ref, obtenido = normalizar(referencia), normalizar(texto)
    palabras, leidas = ref.split(), obtenido.split()
    cifras, vistas = CIFRAS.findall(referencia), CIFRAS.findall(texto)
    tildes = [p for p in palabras if TILDES.search(p)]
    marcadas = [p for p in leidas if TILDES.search(p)]
    fecha = FECHAS.get(doc)
    if not ref or (fecha and fecha not in ref):
        raise ValueError("Referencia no válida")
    return dict(chars_ref=len(ref), distancia=lev(ref, obtenido),
                palabras_ref=len(palabras), cambios_palabras=lev(palabras, leidas),
                cifras_ref=len(cifras), cambios_cifras=lev(cifras, vistas),
                tildes_ref=len(tildes), cambios_tildes=lev(tildes, marcadas),
                fechas_ref=int(bool(fecha)),
                fechas_exactas=int(bool(fecha) and f" {fecha} " in f" {obtenido} "))


def resumir(filas):
    lecturas = [f["mediciones"][0] for f in filas]

    def media(numerador, denominador):
        return round(100 * statistics.mean(m[numerador] / m[denominador] for m in lecturas), 2)

    totales = {k: sum(m[k] for m in lecturas) for k in
               ("chars_ref", "palabras_ref", "cifras_ref", "cambios_cifras",
                "tildes_ref", "cambios_tildes", "fechas_ref", "fechas_exactas", "vacia")}
    return dict(paginas=len(lecturas), cer_pct=media("distancia", "chars_ref"),
                wer_pct=media("cambios_palabras", "palabras_ref"), **totales)


def ejecutar(carpeta, motores, giro, portada=None):
    from PIL import __version__ as pillow

    resultados = []
    with tempfile.TemporaryDirectory(prefix="filex-fondue-") as tmp:
        base = Path(tmp)
        muestras, refs = preparar(carpeta, base, giro, portada)
        for motor in motores:
            python = banco.ocr.python_ocr(motor, "cpu")
            resultado = banco.medir(
                motor, python, base, muestras, 1, "cpu",
                evaluar=lambda m, texto: evaluar(m["doc"], refs[m["doc"]], texto))
            if resultado["completo"]:
                filas = resultado["filas"]
                resultado["grupos"] = {
                    k: resumir([f for f in filas if f["doc"].startswith(prefijo)])
                    for k, prefijo in (("total", ""), ("castellano", "Moreno_"), ("catalan", "Varios_"))
                    if any(f["doc"].startswith(prefijo) for f in filas)
                }
            resultados.append(resultado)
    return dict(banco="FoNDUE-test", revision=REVISION, corpus_sha256=HUELLA,
                **({"portada": portada} if portada else {}),
                metrica="alfanumerica-nfc", giro=giro, pillow=pillow,
                muestras=muestras, resultados=resultados)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("carpeta", type=Path)
    p.add_argument("--motor", action="append", choices=tuple(banco.ocr.ENTORNOS))
    p.add_argument("--portada", choices=[nombre + "_1" for nombre, _ in PLIEGOS],
                   help="Limitar la medición a una portada, incluso con giro cero")
    p.add_argument("--giro", choices=(0, 90, 180, 270), default=0, type=int,
                   help="Si es distinto de cero, gira solo las cuatro portadas en sentido antihorario")
    args = p.parse_args()
    motores = args.motor or ["rapidocr"]
    if len(set(motores)) != len(motores) or len(motores) > 1 and os.environ.get("FILEX_PY_OCR"):
        p.error("Usa motores distintos y desactiva FILEX_PY_OCR al comparar varios")
    try:
        informe = ejecutar(args.carpeta, motores, args.giro, args.portada)
    except ImportError:
        p.error("Usa el entorno de RapidOCR con Pillow")
    except (OSError, ValueError, KeyError, ElementTree.ParseError):
        p.error("No se pudo preparar el lote. Comprueba los 18 pares originales de FoNDUE")
    print(json.dumps(informe, indent=2))
    return 0 if all(r["completo"] for r in informe["resultados"]) else 1


if __name__ == "__main__":
    sys.exit(main())
