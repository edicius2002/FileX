"""Ensayo aislado de orden por filas en los dos bloques del censo.

python -m scripts.ensayar_filas_ocr capitulo.pdf informe.json
Solo para tablas conocidas. No decide si un documento es una tabla.
"""
import argparse
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import statistics
import sys
import tempfile
from unittest.mock import patch

from filex import sidecar
from scripts import evaluar_tablas_ocr as banco


def ordenar(textos, cajas):
    """Corrige una inclinación leve antes de agrupar centros por altura."""
    if not textos or cajas is None or len(textos) != len(cajas):
        return "\n".join(textos)
    centros = []
    alturas = []
    for i, caja in enumerate(cajas):
        xs, ys = zip(*[(float(x), float(y)) for x, y in caja])
        centros.append((statistics.mean(xs), statistics.mean(ys), i))
        alturas.append(max(ys) - min(ys))
    alto = statistics.median(alturas)
    # Pares suficientemente separados para estimar la pendiente, pero con
    # centros próximos en vertical. La mediana limita el efecto de otras filas.
    pendientes = [(v - y) / (u - x) for x, y, _ in centros for u, v, _ in centros
                  if 0 < 10 * alto < u - x <= 30 * alto and abs(v - y) < 0.6 * alto]
    pendiente = statistics.median(pendientes) if len(pendientes) >= 5 else 0
    filas = []
    for y, x, i in sorted((y - pendiente * x, x, i) for x, y, i in centros):
        if not filas or y - filas[-1][0][0] > 0.6 * alto:
            filas.append([])
        filas[-1].append((y, x, i))
    return "\n".join(textos[i] for fila in filas for _, _, i in sorted(fila, key=lambda v: v[1]))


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
    parser.add_argument("pdf", type=Path)
    parser.add_argument("informe", type=Path)
    parser.add_argument("--gs", default="gs")
    args = parser.parse_args()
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
