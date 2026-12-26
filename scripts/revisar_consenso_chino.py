"""Render a local, static review copy from FileX consensus TXT and CLI JSON."""

import argparse
from html import escape
import json
from pathlib import Path


def marcar(texto, diferencias):
    """Split at every boundary so overlapping flags and empty spans stay visible."""
    cortes = {0, len(texto)}
    vacios = set()
    for dato in diferencias:
        a, b = dato["inicio"], dato["fin"]
        if type(a) is not int or type(b) is not int or not 0 <= a <= b <= len(texto):
            raise ValueError("intervalo fuera de la página")
        cortes.update((a, b))
        if a == b:
            vacios.add(a)
    salida = []
    anterior = 0
    for i in sorted(cortes):
        if anterior < i:
            segmento = escape(texto[anterior:i])
            motores = {m for d in diferencias if d["inicio"] <= anterior and d["fin"] >= i
                       for m in d["motores"]}
            if motores:
                nombres = escape(", ".join(sorted(motores)))
                segmento = f'<mark title="{nombres}">{segmento}</mark>'
            salida.append(segmento)
        if i in vacios:
            salida.append('<b title="Posible omisión">▴</b>')
        anterior = i
    return "".join(salida)


def informe(texto, datos):
    if not datos.get("ok") or datos.get("chino_historico") != "consenso":
        raise ValueError("se requiere el JSON de un consenso completado")
    partes = ["""<!doctype html><html lang="es"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>FileX · Revisión del consenso</title>
<style>
body{max-width:54rem;margin:3rem auto;padding:0 1rem;color:#173448;font:1rem system-ui}
h1{font-size:1.6rem}section{border-top:1px solid #adc5ce;margin-top:2rem}
h2{font-size:1rem}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:1.55rem/1.8 serif}
mark{background:#ffdf89}b{color:#a02e10}
</style><h1>FileX · Revisión del consenso</h1>
<p>El <mark>amarillo</mark> indica una discrepancia. Pasa el cursor para ver qué motor
discrepa. Un <b>▴</b> señala una posible omisión. Comprueba el original.</p>"""]
    paginas = texto.split("\n\f\n")
    for pagina, fila in zip(paginas, datos["paginas"], strict=True):
        if len(pagina) != fila["caracteres"]:
            raise ValueError("la longitud de página no coincide con el informe")
        cambios = fila.get("discrepancias", [])
        estado = "Texto nativo" if fila["origen"] == "nativo" else f"{len(cambios)} discrepancias"
        partes.append(f'<section><h2>Página {int(fila["pagina"])} · {estado}</h2>'
                      f'<pre lang="zh">{marcar(pagina, cambios)}</pre></section>')
    return "".join(partes) + "</html>"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for nombre in ("texto", "metadatos", "salida"):
        parser.add_argument(nombre, type=Path)
    args = parser.parse_args()
    try:
        datos = json.loads(args.metadatos.read_bytes())
        texto = args.texto.read_bytes().decode("utf8")
        pagina = informe(texto, datos)
        with args.salida.open("x", encoding="utf8") as destino:
            destino.write(pagina)
    except (KeyError, TypeError, ValueError, OSError) as exc:
        parser.error(f"comprueba el TXT, el JSON del mismo trabajo y la salida nueva ({type(exc).__name__})")


if __name__ == "__main__":
    main()
