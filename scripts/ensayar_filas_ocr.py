"""Ensayo aislado de orden por filas en los dos bloques del censo.

python -m scripts.ensayar_filas_ocr capitulo.pdf informe.json
python -m scripts.ensayar_filas_ocr --sinteticas
Solo para tablas conocidas. No decide si un documento es una tabla.
"""
import argparse
from contextlib import redirect_stdout
import io
from itertools import product
import json
from pathlib import Path
import random
import sys
import tempfile
from unittest.mock import patch

from filex import sidecar
from scripts import evaluar_tablas_ocr as banco


def ordenar(textos, cajas):
    """Ensaya el mismo orden que aplica --por-filas en el trabajador."""
    return sidecar._leer_filas(textos, cajas)


def sinteticas():
    """Measure row order on fixed detections, independently of OCR accuracy."""
    casos = product((3, 7), (4, 6, 9), (50, 65, 85, 115),
                    (-0.055, -0.035, 0, 0.035, 0.055), (0, 1))
    for indice, (filas, columnas, paso, pendiente, ruido) in enumerate(casos):
        azar = random.Random(750 + indice)
        celdas = []
        for i in range(filas):
            for j in range(columnas):
                if j and azar.random() < 0.22:
                    continue
                x = j * paso
                y = 22 * i + x * pendiente + ruido * azar.uniform(-1, 1)
                caja = [(x, y), (x + 24, y), (x + 24, y + 10), (x, y + 10)]
                celdas.append(("51.20" if j == 1 else f"{i}-{j}", caja))
        referencia = [texto for texto, _ in celdas]
        azar.shuffle(celdas)
        textos, cajas = zip(*celdas)
        salida = ordenar(textos, cajas).splitlines()
        if sorted(salida) != sorted(referencia):
            raise ValueError(f"Se alteraron las celdas del caso {indice}")
        yield dict(caso=indice, filas=filas, columnas=columnas, paso=paso,
                   pendiente=pendiente, ruido=ruido, celdas=len(celdas),
                   orden_exacto=salida == referencia)


def comparar(base, referencias):
    """Mide ambos órdenes sobre las mismas cajas de una única inferencia."""
    original = sidecar._leer_columnas
    candidatos = []

    def capturar(textos, cajas):
        candidatos.append(ordenar(textos, cajas))
        return original(textos, cajas)

    docs = [d for d in referencias if d.endswith("-bloque")]
    ordenes = [dict(orden="ocr", ruta=str(base / (d + ".png"))) for d in docs]
    entrada = io.StringIO("\n".join(map(json.dumps, ordenes)))
    salida = io.StringIO()
    with patch.object(sidecar, "_leer_columnas", capturar), patch.object(sys, "stdin", entrada), \
            redirect_stdout(salida):
        sidecar._trabajador("rapidocr", "cpu")
    meta, *respuestas = map(json.loads, salida.getvalue().splitlines())
    if len(docs) != len(candidatos) or not all(r["ok"] for r in respuestas):
        raise RuntimeError("RapidOCR no devolvió todos los bloques")
    bloques = []
    for doc, r, candidato in zip(docs, respuestas, candidatos, strict=True):
        if sorted(r["texto"].splitlines()) != sorted(candidato.splitlines()):
            raise ValueError("Se alteró el contenido reconocido")
        ref = referencias[doc]
        bloques.append(dict(doc=doc, habitual=banco.evaluar(ref, r["texto"]),
                            por_filas=banco.evaluar(ref, candidato)))
    return dict(modelo=meta["modelo"], proveedor=meta["proveedor"], bloques=bloques)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, nargs="?")
    parser.add_argument("informe", type=Path, nargs="?")
    parser.add_argument("--sinteticas", action="store_true",
                        help="evaluate fixed synthetic boxes without loading an OCR engine")
    parser.add_argument("--gs", default="gs")
    args = parser.parse_args()
    if args.sinteticas:
        if args.pdf or args.informe:
            parser.error("--sinteticas no admite PDF ni informe")
        casos = list(sinteticas())
        print(json.dumps(dict(total=len(casos), exactas=sum(c["orden_exacto"] for c in casos),
                              celdas=sum(c["celdas"] for c in casos), casos=casos)))
        return
    if not args.pdf or not args.informe:
        parser.error("se requiere PDF e informe o --sinteticas")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        muestras, refs = banco.preparar(args.pdf, args.gs, base)
        datos = comparar(base, refs)
    datos["muestras"] = [m for m in muestras if m["doc"].endswith("-bloque")]
    args.informe.write_text(json.dumps(datos, indent=2) + "\n", encoding="utf-8")
    for b in datos["bloques"]:
        print(b["doc"], [(b[k]["en_orden"], b[k]["filas_exactas"])
                         for k in ("habitual", "por_filas")])


if __name__ == "__main__":
    main()
