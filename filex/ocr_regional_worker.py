"""Adaptadores locales de evidencia. Los carga sidecar desde su propio directorio."""

import math
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory


def leer_tsv(tsv):
    """Mantener los grupos por línea del TSV, incluso con columnas vacías."""
    cabecera, *filas = tsv.splitlines()
    if not cabecera.startswith("level\tpage_num\t") or not cabecera.endswith("\tconf\ttext"):
        raise ValueError("Tesseract no produjo TSV")
    cajas, lineas = [], {}
    for fila in filas:
        campos = fila.split("\t", 11)
        if campos[0] != "5":
            continue
        if len(campos) != 12 or len(cajas) >= 12000:
            raise ValueError("TSV incompleto o demasiado grande")
        # Tesseract puede emitir los bordes de una tabla como palabras en blanco.
        if not campos[11].strip():
            continue
        x, y, w, h = map(int, campos[6:10])
        confianza = float(campos[10])
        if min(x, y) < 0 or min(w, h) <= 0 or not math.isfinite(confianza):
            raise ValueError("TSV inválido")
        linea = tuple(campos[1:5])
        lineas.setdefault(linea, []).append(campos[11])
        cajas.append(dict(bbox=[x, y, x+w, y+h], texto=campos[11],
                          confianza=confianza if confianza >= 0 else None, linea=len(lineas)))
    return dict(text="\n".join(" ".join(p) for p in lineas.values()), cajas=cajas)


def _leer(lector, ruta):
    r = lector(str(ruta))
    textos = list(r.txts) if r and r.txts is not None else []
    cajas = []
    if len(textos) > 3000 or (textos and len(textos) != len(r.boxes)):
        raise ValueError("Detecciones inconsistentes")
    for i, texto in enumerate(textos):
        poligono = [[float(x), float(y)] for x, y in r.boxes[i]]
        xs, ys = zip(*poligono)
        confianza = None if getattr(r, "scores", None) is None else float(r.scores[i])
        if len(poligono) != 4 or (confianza is not None and not math.isfinite(confianza)):
            raise ValueError("Geometría o confianza inválida")
        cajas.append(dict(bbox=[math.floor(min(xs)), math.floor(min(ys)),
                                math.ceil(max(xs)), math.ceil(max(ys))],
                          poligono=poligono, texto=texto, confianza=confianza))
    return dict(text="\n".join(textos), cajas=cajas)


def leer_pagina(lector, ruta, perfil=None, recortes=None):
    if perfil is None and recortes is None:
        return _leer(lector, ruta)

    import cv2
    import numpy as np

    imagen = cv2.imdecode(np.fromfile(ruta, dtype=np.uint8),
                          cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    if imagen is None:
        raise ValueError("Imagen no disponible")
    carpeta = Path(__file__).resolve().parent
    if recortes is None:
        resultado = _leer(lector, ruta)
        detectar = run_path(str(carpeta / "regiones.py"))["detectar"]
        resultado["regiones"] = detectar(imagen, perfil, cajas=resultado["cajas"])
        resultado["dimensiones"] = list(imagen.shape[1::-1])
        return resultado

    if not 1 <= len(recortes) <= 8:
        raise ValueError("Lote de recortes fuera de rango")
    recortar = run_path(str(carpeta / "manuscritos.py"))["recortar"]
    alternativas = []
    # RapidOCR recibe rutas en ambas pasadas. No usar matrices como entrada del lector.
    with TemporaryDirectory(dir=".") as temporal:
        destino = Path(temporal).resolve() / "region.png"
        for region in recortes:
            try:
                recorte, meta = recortar(imagen, region, contexto=True)
            except ValueError:
                alternativas.append(dict(id=region["id"], estado="error", texto=""))
                continue
            ok, png = cv2.imencode(".png", recorte)
            if not ok:
                raise ValueError("No se pudo codificar el recorte")
            png.tofile(str(destino))
            datos = _leer(lector, destino)
            alternativas.append(dict(id=region["id"], estado="ok", texto=datos["text"],
                                     cajas=datos["cajas"], recorte=meta))
    return dict(text="", alternativas=alternativas)
