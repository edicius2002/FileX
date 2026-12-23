"""Márgenes de cuatro portadas de FoNDUE y un control blanco uniforme.

python -m scripts.evaluar_blancos_ocr Groundtruth --motor easyocr
Sin descargas. El control de falsos positivos usa píxeles escaneados de los
márgenes inferiores, sin simular que se dispone de páginas completas vacías.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import tempfile
from xml.etree import ElementTree

from filex import ocr, ocr_pdf
from scripts.evaluar_ocr_real import HUELLA, PLIEGOS, corpus, transcripcion


def margen(xml, ancho, alto):
    """Dejar 24 píxeles de separación con la última línea y excluir el pie del escáner."""
    fin = max(int(l.attrib["VPOS"]) + int(l.attrib["HEIGHT"])
              for l in ElementTree.fromstring(xml).findall(".//{*}TextLine"))
    zona = (ancho // 10, fin + 24, 9 * ancho // 10, alto - 48)
    if zona[1] >= zona[3] or fin <= 0:
        raise ValueError("margen vacío o fuera de página")
    return zona


def preparar(carpeta, base):
    from PIL import Image

    muestras = []

    def guardar(doc, imagen, zona):
        ruta = base / f"{doc}.png"
        imagen.save(ruta)
        muestras.append(dict(doc=doc, zona=zona, dimensiones=imagen.size,
                             sha256=sha256(ruta.read_bytes()).hexdigest()))

    for nombre, datos, xml in corpus(carpeta):
        doc = Path(nombre).stem
        if doc.endswith("_1"):
            with Image.open(BytesIO(datos)) as original:
                transcripcion(xml, nombre, original.size)
                zona = margen(xml, *original.size)
                guardar(doc, original.crop(zona).convert("RGB"), zona)
    if [m["doc"] for m in muestras] != [p + "_1" for p, _ in PLIEGOS]:
        raise ValueError("portadas incompletas")
    guardar("uniforme", Image.new("RGB", (640, 900), "white"), None)
    return muestras


def contrastar(muestras, filas):
    lecturas = []
    for i, (m, f) in enumerate(zip(muestras, filas, strict=True), 1):
        if f["pagina"] != i or f["dispositivo"] != "cpu":
            raise ValueError("lectura fuera de orden o dispositivo inesperado")
        lecturas.append(dict(doc=m["doc"], **f,
                             detectado=f["caracteres"] > 0,
                             aviso_correcto=f["veredicto"] == "aviso" and
                             f["aviso"] == "página sin texto reconocido"))
    return lecturas


def ejecutar(carpeta, motor):
    with tempfile.TemporaryDirectory(prefix="filex-margenes-") as tmp:
        base = Path(tmp)
        muestras = preparar(carpeta, base)
        paginas = [ocr_pdf.Pagina(i, base / f"{m['doc']}.png") for i, m in enumerate(muestras, 1)]
        _, filas, _ = ocr._leer(paginas, motor, "cpu", timeout=120, perfil_ppp=None)
        return dict(corpus_sha256=HUELLA, muestras=muestras, motor=motor,
                    lecturas=contrastar(muestras, filas))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("--motor", required=True, choices=tuple(ocr.ENTORNOS))
    args = parser.parse_args()
    resultado = ejecutar(args.carpeta, args.motor)
    print(json.dumps(resultado, indent=2))
    return int(any(r["detectado"] or not r["aviso_correcto"] for r in resultado["lecturas"]))


if __name__ == "__main__":
    raise SystemExit(main())
