"""Compare numeric tokens in two FileX TXT outputs without printing their contents."""

import argparse
from itertools import zip_longest
import json
from pathlib import Path
import re
import unicodedata


_CIFRA = re.compile(r"[+\-−]?\d+(?:[.,:/-]\d+)*%?")
_LIMITE = 16 * 1024 * 1024


def _paginas(ruta):
    if not ruta.is_file() or ruta.suffix.lower() != ".txt":
        raise ValueError
    with ruta.open("rb") as archivo:
        datos = archivo.read(_LIMITE + 1)
    if len(datos) > _LIMITE or b"\x00" in datos or datos.count(b"\f") >= 100:
        raise ValueError
    return datos.decode("utf-8-sig").split("\f")


def _cifras(texto):
    for m in _CIFRA.finditer(unicodedata.normalize("NFKC", texto)):
        yield m.group()


def contrastar(primera, segunda, inicio=1):
    if inicio < 1 or primera.samefile(segunda):
        raise ValueError
    a, b = _paginas(primera), _paginas(segunda)
    revisar, sin_cifras = [], []
    for numero, (izq, der) in enumerate(zip_longest(a, b), inicio):
        if izq is None or der is None:
            revisar.append(dict(pagina=numero, motivo="falta_pagina"))
        elif not izq.strip() or not der.strip():
            revisar.append(dict(pagina=numero, motivo="pagina_vacia"))
        else:
            posicion = 0
            for posicion, (x, y) in enumerate(zip_longest(_cifras(izq), _cifras(der)), 1):
                if x != y:
                    revisar.append(dict(pagina=numero, motivo="cifras_distintas",
                                        primera_diferencia=posicion))
                    break
            if not posicion:
                sin_cifras.append(numero)
    return dict(paginas=[len(a), len(b)], revisar=revisar, sin_cifras=sin_cifras)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("primera", type=Path)
    parser.add_argument("segunda", type=Path)
    parser.add_argument("--inicio", type=int, default=1, help="primera página del intervalo original")
    args = parser.parse_args(argv)
    try:
        resumen = contrastar(args.primera, args.segunda, args.inicio)
    except (OSError, ValueError):
        print(json.dumps({"error": "Se requieren dos TXT distintos en UTF-8 de hasta 16 MiB "
                                  "y 100 páginas cada uno, con inicio positivo."}))
        return 2
    print(json.dumps(resumen))
    return int(bool(resumen["revisar"]))


if __name__ == "__main__":
    raise SystemExit(main())
