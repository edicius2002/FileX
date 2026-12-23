"""Inventarios R7. Referencias del PDF nativo, una inferencia CPU por recorte.

Uso y procedencia en PLAN-OCR-GPU.md. El informe excluye texto y cajas.
"""
import argparse
from bisect import bisect_right
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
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
from scripts.evaluar_tablas_ocr import en_orden


@dataclass(frozen=True)
class Plano:
    campos: tuple
    cortes_x: tuple
    centro_inicial: int
    centro_final: int


CAMPOS = ("fechas", "fechas", "codigos", "productos", "unidades",
          "cantidades", "importes", "importes")
# Página, huellas PDF y texto nativo, recorte a 300 ppp y coordenadas
# relativas al recorte. Se fijaron por inspección visual antes del OCR.
INVENTARIOS = {
    "bn2019": (4, "d964b1bc35844e4f67579c3af1a9401cda36c288941179a10559dfb1b19a571b",
               "012fa18c152684831bda0b3916f24f202d0bee32154de48dee79f69a0cc02088",
               (150, 694, 2358, 3100),
               Plano(CAMPOS, (168, 340, 464, 1390, 1550, 1760, 2000), 14, 2382)),
    "bn2024": (2, "3e37ac37ddb3df4de59fd8e9e5021fff5df32f74a744c8f1b2c089e2db5c4914",
               "a5e0c0f830c14146037b64cc88148bb2276d44e6c51ceffbdd05315ca398f836",
               (204, 746, 2410, 3024),
               Plano(CAMPOS, (168, 340, 460, 1410, 1540, 1750, 2000), 14, 2250)),
}


def huella(filas):
    return sha256(json.dumps(filas).encode()).hexdigest()


def inventario(pdf, doc, gs, base):
    pagina, origen, reserva, zona, plano = INVENTARIOS[doc]
    datos = pdf.read_bytes()
    if sha256(datos).hexdigest() != origen:
        raise ValueError(f"PDF distinto de la reserva {doc}")
    from PIL import Image

    def extraer(dispositivo):
        ruta = base / (doc + "." + dispositivo)
        subprocess.run([gs, "-q", "-dSAFER", "-dNOPAUSE", "-dBATCH", "-r300",
                        f"-dFirstPage={pagina}", f"-dLastPage={pagina}",
                        f"-sDEVICE={dispositivo}", f"-sOutputFile={ruta}", "-"],
                       input=datos, stdout=subprocess.DEVNULL, timeout=60, check=True)
        return ruta

    filas = []
    for linea in extraer("txtwrite").read_text("utf-8").splitlines():
        p = linea.split()
        if len(p) >= 8 and p[-4] == "Und":
            filas.append([*p[:3], " ".join(p[3:-4]), *p[-4:]])
    if huella(filas) != reserva:
        raise ValueError(f"Texto nativo distinto de la reserva {doc}")
    with Image.open(extraer("pnggray")) as pagina_png:
        imagen = pagina_png.crop(zona)
    return imagen, filas, plano


def controles():
    from PIL import Image, ImageDraw, ImageFont

    fuente = ImageFont.load_default(size=30)
    vacios = [
        ["AB-001", "01/02/2024", "8", "123,40"],
        ["CD-002", "", "0", "0,00"],
        ["EF-003", "03/02/2024", "", "123,40"],
        ["GH-004", "04/02/2024", "12", ""],
        ["IJ-005", "05/02/2024", "", "-7,50"],
        ["KL-006", "", "42", "1.200,00"],
    ]
    prosa = [
        ["La mañana empieza con sol.", "Al mediodía cambia el viento."],
        ["El portón queda abierto.", "Las hojas cubren el patio."],
        ["El tren llega a la estación.", "Pasa una nube por el cerro."],
        ["La gente cruza el puente.", "Los vecinos vuelven a casa."],
    ]
    for doc, filas, campos, ancho in [
            ("vacios", vacios, ("codigos", "fechas", "cantidades", "importes"), 280),
            ("prosa", prosa, ("lineas", "lineas"), 540)]:
        imagen = Image.new("L", (ancho * len(campos), 60 * len(filas)), 255)
        lapiz = ImageDraw.Draw(imagen)
        for i, fila in enumerate(filas):
            for j, texto in enumerate(fila):
                lapiz.text((20 + j * ancho, 30 + 60 * i), texto, font=fuente, anchor="lm", fill=0)
        cortes = tuple(ancho * j for j in range(1, len(campos)))
        yield doc, (imagen, filas, Plano(campos, cortes, 30, imagen.height - 30))


def indices(funcion, textos, cajas):
    """Distingue repeticiones sin añadir palabras ni letras a las etiquetas."""
    marcado = funcion([f"{i}|{t}" for i, t in enumerate(textos)], cajas)
    orden = [int(t.partition("|")[0]) for t in marcado.splitlines()]
    if sorted(orden) != list(range(len(textos))) or (
            "\n".join(textos[i] for i in orden) != funcion(textos, cajas)):
        raise ValueError("La instrumentación no reproduce la lectura")
    return orden


def evaluar(filas, plano, textos, cajas, orden, prosa=False):
    """El plano solo puntúa. Nunca interviene en el orden de lectura."""
    paso = (plano.centro_final - plano.centro_inicial) / (len(filas) - 1)
    celdas = defaultdict(list)
    recorrido = []
    for k in orden:
        xs, ys = zip(*cajas[k])
        i = round((sum(ys) / len(ys) - plano.centro_inicial) / paso)
        j = bisect_right(plano.cortes_x, sum(xs) / len(xs))
        celdas[i, j].append(textos[k])
        recorrido.append((i, j))

    ref = [(i, j) for i, fila in enumerate(filas) for j, t in enumerate(fila) if t]
    if prosa:
        ref.sort(key=lambda pos: pos[::-1])
    exactas = {p for p in ref if celdas[p] == [filas[p[0]][p[1]]]}
    vacias = [(i, j) for i, fila in enumerate(filas) for j, t in enumerate(fila) if not t]
    medidas = {}
    for campo in dict.fromkeys(plano.campos):
        esperadas = [p for p in ref if plano.campos[p[1]] == campo]
        leidas = [p for p in recorrido if p in exactas and plano.campos[p[1]] == campo]
        medidas[campo] = dict(ref=len(esperadas), exactas=len(leidas),
                              en_orden=en_orden(esperadas, leidas))
    resultado = dict(campos=medidas, orden_exacto=recorrido == ref,
                     en_orden=en_orden(ref, [p for p in recorrido if p in exactas]),
                     celdas_ref=len(ref), celdas_exactas=len(exactas),
                     vacias_ref=len(vacias), vacias_con_caja=sum(bool(celdas[p]) for p in vacias))
    if not prosa:
        completas = 0
        for i in range(len(filas)):
            esperadas = [p for p in ref if p[0] == i]
            posiciones = [k for k, p in enumerate(recorrido) if p[0] == i]
            if posiciones and recorrido[posiciones[0]:posiciones[-1]+1] == esperadas and (
                    all(p in exactas for p in esperadas)):
                completas += 1
        resultado.update(filas_ref=len(filas), filas_exactas=completas)
    return resultado


def comparar(base, muestras):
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
        _, filas, plano = muestras[doc]
        resultado = dict(cajas=len(textos))
        for nombre, funcion in [("habitual", habitual), ("por_filas", ordenar)]:
            orden = indices(funcion, textos, cajas)
            resultado[nombre] = evaluar(filas, plano, textos, cajas, orden, doc == "prosa")
        resultados[doc] = resultado
    return dict(modelo=meta["modelo"], proveedor=meta["proveedor"], ort=meta["version"],
                rapidocr=version("rapidocr"), resultados=resultados)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bn2019", type=Path)
    p.add_argument("bn2024", type=Path)
    p.add_argument("informe", type=Path)
    p.add_argument("--gs", default="gs")
    args = p.parse_args()
    with tempfile.TemporaryDirectory(prefix="filex-r7-") as tmp:
        base = Path(tmp)
        muestras = {doc: inventario(getattr(args, doc), doc, args.gs, base) for doc in INVENTARIOS}
        muestras.update(controles())
        reserva = {}
        for doc, (imagen, filas, _) in muestras.items():
            ruta = base / (doc + ".png")
            imagen.save(ruta)
            reserva[doc] = dict(png_sha256=sha256(ruta.read_bytes()).hexdigest(),
                                referencia_sha256=huella(filas))
            if doc in INVENTARIOS:
                reserva[doc].update(pdf_sha256=INVENTARIOS[doc][1], pagina=INVENTARIOS[doc][0])
        datos = comparar(base, muestras)
        datos.update(reserva=reserva, pillow=version("pillow"), ghostscript=subprocess.check_output(
            [args.gs, "--version"], timeout=15, text=True).strip())
    args.informe.write_text(json.dumps(datos, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
