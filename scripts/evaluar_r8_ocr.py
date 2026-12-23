"""R8. Inventario escaneado y orden de prosa, con una lectura CPU por recorte."""
import argparse
from bisect import bisect_right
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from importlib.metadata import version
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from filex import sidecar
from scripts.ensayar_filas_ocr import ordenar
from scripts.evaluar_r7_ocr import Plano, huella, indices
from scripts.evaluar_tablas_ocr import HUELLA as CENSO, en_orden


GANADERIA = "4942c29f43bfb6a0cb894bd78cbb49e1e3325d9710cdbcd679d7bf0fedbadb6d"
# Transcripción visual de las primeras 13 filas. Fecha repetida en dos columnas,
# código institucional, cantidad, precio unitario, importe y existencia.
DATOS = (
    ("2/7/18", "239301000000", "10", "466.10", "4,661.00", "10"),
    ("2/7/18", "232301000000", "30", "153.40", "4,602.00", "30"),
    ("2/7/18", "232301000000", "19", "153.40", "2,914.60", "19"),
    ("4/7/18", "233101000000", "50", "1,100.00", "55,000.00", "0"),
    ("4/7/18", "233101000000", "6", "2,995.00", "17,970.00", "0"),
    ("4/7/18", "233101000000", "12", "195.00", "2,340.00", "0"),
    ("4/7/18", "233101000000", "150", "815.00", "122,250.00", "0"),
    ("9/7/18", "236301000000", "1", "17,700.00", "17,700.00", "0"),
    ("9/7/18", "231101000000", "250", "29.00", "7,250.00", "250"),
    ("9/7/18", "231101000000", "160", "225.04", "36,006.40", "120"),
    ("9/7/18", "222201000000", "50", "217.71", "10,885.50", "50"),
    ("9/7/18", "222201000000", "52", "217.71", "11,320.92", "52"),
    ("10/7/18", "235501000000", "4", "8.00", "32.00", "0"),
)
# None reserva una posición sin puntuar sus caracteres. "" es un hueco.
FILAS = [(f, f, "", c, None, n, None, u, t, e) for f, c, n, u, t, e in DATOS]
TABLA = Plano(("fechas", "fechas", "bienes", "codigos", "productos", "cantidades",
               "unidades", "importes", "importes", "existencias"),
              (182, 345, 635, 898, 1896, 2019, 2253, 2435, 2616), 24, 521)
# Origen, página PDF, resolución, recorte, posiciones y plano del recorte.
MUESTRAS = {
    "ganaderia": (GANADERIA, 1, 400, (245, 2046, 3020, 2587), FILAS, TABLA),
    "dos": (CENSO, 1, 300, (55, 954, 2280, 1356), [(None, None)] * 8,
            Plano(("lineas", "lineas"), (1111,), 26, 375)),
    "una": (CENSO, 9, 300, (1213, 1258, 2300, 1905), [(None,)] * 13,
            Plano(("lineas",), (), 25, 620)),
}


def evaluar(filas, plano, textos, cajas, orden, prosa=False, *, fragmentos=False):
    """Asigna centros a la rejilla solo al puntuar, sin modificar el orden."""
    paso = (plano.centro_final - plano.centro_inicial) / (len(filas) - 1)
    celdas = defaultdict(list)
    recorrido = []
    for k in orden:
        xs, ys = zip(*cajas[k])
        i = round((sum(ys) / len(ys) - plano.centro_inicial) / paso)
        j = bisect_right(plano.cortes_x, sum(xs) / len(xs))
        celdas[i, j].append(textos[k])
        recorrido.append((i, j))
    ref = {(i, j): t for i, fila in enumerate(filas) for j, t in enumerate(fila)}
    ocupadas = [p for p, t in ref.items() if t != ""]
    if prosa:
        ocupadas.sort(key=lambda p: p[::-1])
    vacias = [p for p, t in ref.items() if t == ""]
    medidas = {}
    for campo in dict.fromkeys(plano.campos):
        esperadas = [p for p in ocupadas if plano.campos[p[1]] == campo and ref[p] is not None]
        if not esperadas:
            continue
        exactas = [p for p in recorrido if p in esperadas and celdas[p] == [ref[p]]]
        medidas[campo] = dict(ref=len(esperadas), exactas=len(exactas),
                              en_orden=en_orden(esperadas, exactas))
        if fragmentos:
            partidas = [p for p in esperadas if len(celdas[p]) > 1]
            medidas[campo].update(partidas=len(partidas), recuperables=sum(
                "".join(celdas[p]) == ref[p] for p in partidas))
    return dict(posiciones=len(ocupadas), en_orden=en_orden(ocupadas, recorrido),
                orden_exacto=ocupadas == recorrido, campos=medidas,
                partidas=sum(len(celdas[p]) > 1 for p in ocupadas),
                ausentes=sum(not celdas[p] for p in ocupadas),
                vacias=len(vacias), vacias_con_caja=sum(bool(celdas[p]) for p in vacias),
                cajas_fuera=sum(p not in ref for p in recorrido))


def preparar(pdf, doc, gs, base, muestras=MUESTRAS):
    origen, pagina, ppp, zona, filas, plano = muestras[doc]
    datos = pdf.read_bytes()
    if sha256(datos).hexdigest() != origen:
        raise ValueError(f"PDF distinto de la reserva para {doc}")
    from PIL import Image
    pagina_png = base / "pagina.png"
    subprocess.run([gs, "-q", "-dSAFER", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pnggray",
                    f"-r{ppp}", f"-dFirstPage={pagina}", f"-dLastPage={pagina}",
                    f"-sOutputFile={pagina_png}", "-"], input=datos, timeout=60, check=True,
                   stdout=subprocess.DEVNULL)
    ruta = base / (doc + ".png")
    with Image.open(pagina_png) as imagen:
        imagen.crop(zona).save(ruta)
    return dict(pdf_sha256=origen, pagina=pagina, ppp=ppp, zona=zona,
                png_sha256=sha256(ruta.read_bytes()).hexdigest(),
                referencia_sha256=huella([filas, vars(plano)]))


def comparar(base, muestras=MUESTRAS, prosa=("dos", "una"), *, fragmentos=False):
    habitual = sidecar._leer_columnas
    lecturas = []

    def capturar(textos, cajas):
        lecturas.append((textos, cajas))
        return habitual(textos, cajas)

    ordenes = [dict(orden="ocr", ruta=str(base / (doc + ".png"))) for doc in muestras]
    entrada = io.StringIO("\n".join(map(json.dumps, ordenes)))
    salida = io.StringIO()
    with patch.object(sidecar, "_leer_columnas", capturar), patch.object(sys, "stdin", entrada), \
            redirect_stdout(salida):
        sidecar._trabajador("rapidocr", "cpu")
    meta, *respuestas = map(json.loads, salida.getvalue().splitlines())
    if (meta["proveedor"] != "CPUExecutionProvider" or len(lecturas) != len(muestras)
            or len(respuestas) != len(muestras) or not all(r["ok"] for r in respuestas)):
        raise RuntimeError("Faltan lecturas válidas de RapidOCR en CPU")
    resultados = {}
    for doc, (textos, cajas) in zip(muestras, lecturas, strict=True):
        *_, filas, plano = muestras[doc]
        resultado = dict(cajas=len(textos))
        for nombre, funcion in [("habitual", habitual), ("por_filas", ordenar)]:
            orden = indices(funcion, textos, cajas)
            resultado[nombre] = evaluar(filas, plano, textos, cajas, orden, doc in prosa,
                                         fragmentos=fragmentos)
        resultados[doc] = resultado
    return dict(modelo=meta["modelo"], proveedor=meta["proveedor"], ort=meta["version"],
                rapidocr=version("rapidocr"), resultados=resultados)


def ejecutar(descripcion, muestras, *, fragmentos=False):
    p = argparse.ArgumentParser(description=descripcion)
    p.add_argument("ganaderia", type=Path)
    p.add_argument("censo", type=Path)
    p.add_argument("informe", type=Path)
    p.add_argument("--gs", default="gs")
    args = p.parse_args()
    with tempfile.TemporaryDirectory(prefix="filex-ocr-") as tmp:
        base = Path(tmp)
        reserva = {doc: preparar(args.ganaderia if muestra[0] == GANADERIA else args.censo,
                                 doc, args.gs, base, muestras) for doc, muestra in muestras.items()}
        datos = comparar(base, muestras, fragmentos=fragmentos)
        datos.update(reserva=reserva, pillow=version("pillow"), ghostscript=subprocess.check_output(
            [args.gs, "--version"], timeout=15, text=True).strip())
    args.informe.write_text(json.dumps(datos, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ejecutar(__doc__, MUESTRAS)
