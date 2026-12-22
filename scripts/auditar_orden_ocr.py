"""Mide ambos órdenes sobre las mismas detecciones del banco sintético.

python scripts/auditar_orden_ocr.py --motor rapidocr --grupo evaluacion --dispositivo cuda

La instrumentación solo vive en este proceso y su trabajador. El informe
contiene métricas y huellas, sin texto, cajas ni rutas locales.
"""
import argparse
from functools import partial
import json
from pathlib import Path
import sys
from unittest.mock import patch

if __package__:
    from . import banco_ocr as banco
else:
    import banco_ocr as banco

sidecar = banco.banco.sidecar
evaluar = banco.evaluar_caso


def trabajador(motor, dispositivo):
    ordenar = sidecar._leer_columnas

    def comparar(textos, cajas):
        return json.dumps(["\n".join(textos), ordenar(textos, cajas)])

    with patch.object(sidecar, "_leer_columnas", comparar):
        sidecar._trabajador(motor, dispositivo)


def comparar_lectura(caso, lectura):
    # Una inferencia por imagen. Ambos textos se miden contra la misma referencia.
    antes, despues = json.loads(lectura)
    return dict(evaluar(caso, despues), antes=evaluar(caso, antes),
                cambia=antes != despues, sin_texto=not despues.strip())


def auditar(args):
    casos = [c for c in banco.casos(args.grupo) if not args.doc or c.doc in args.doc]
    indice = {c.doc: c for c in casos}
    if args.doc and set(args.doc) != set(indice):
        raise ValueError("documento desconocido en el grupo solicitado")
    # El banco sigue gestionando reserva, admisión y proveedores. Cambia
    # únicamente el guion del trabajador que recibe las páginas sintéticas.
    fabrica = partial(sidecar.Trabajador, guion=str(Path(__file__).resolve()))
    with patch.object(sidecar, "Trabajador", fabrica), \
            patch.object(banco, "casos", return_value=casos), \
            patch.object(banco, "evaluar_caso", comparar_lectura):
        informe = banco.ejecutar(args)
    resultado = informe["resultados"][0]
    filas = resultado["filas"]
    for f in filas:
        m = f["mediciones"][0]
        m["vacia"] = m.pop("sin_texto")
    if not resultado["completo"]:
        return informe
    resultado["lecturas_vacias"] = sum(f["mediciones"][0]["vacia"] for f in filas)
    antes = [dict(doc=f["doc"], mediciones=[f["mediciones"][0]["antes"]]) for f in filas]
    resultado["grupos_antes"] = banco.agrupar(antes, indice)
    resultado["modificadas"] = [f["doc"] for f in filas if f["mediciones"][0]["cambia"]]
    return informe


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--motor", choices=tuple(banco.banco.PROVEEDORES["cuda"]), required=True)
    p.add_argument("--grupo", choices=("desarrollo", "evaluacion", "todos"), default="desarrollo")
    p.add_argument("--doc", action="append", help="Nombre de una muestra, repetible")
    p.add_argument("--dispositivo", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--esperar-gpu", type=int, default=0)
    p.set_defaults(tipo=None, repeticiones=1, fuentes=None)
    args = p.parse_args()
    if not 0 <= args.esperar_gpu <= 86400 or args.esperar_gpu and args.dispositivo != "cuda":
        p.error("espera incompatible con el dispositivo o fuera del intervalo")
    args.motor = [args.motor]
    try:
        informe = auditar(args)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(json.dumps(informe, indent=2))
    return 0 if informe["resultados"][0]["completo"] else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["--trabajador"]:
        trabajador(*sys.argv[2:])
    else:
        sys.exit(main())
