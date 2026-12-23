"""Enumera el catálogo sin convertir. --ejecutar usa muestras temporales.

python -X utf8 scripts/matriz_rutas.py --salida matriz.json
python -X utf8 scripts/matriz_rutas.py --grupo A3 --salida documentos.json
python -X utf8 scripts/matriz_rutas.py --grupo B3 --ejecutar --salida nativas.json
python -X utf8 scripts/matriz_rutas.py --grupo A3 --ejecutar --auditar --salida contenido.json
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from filex import certificacion, motores
from filex.grafo import Grafo
from filex.nucleo import FileX


def catalogo():
    clases = [*motores.MOTORES, *motores._descubrir()]
    # ImageMagick recorre un conjunto. Estabilizar los empates entre procesos
    # solo en la referencia, sin alterar el orden de la instalación.
    return Grafo([a for clase in clases for a in sorted(clase()._aristas(), key=lambda a: a.clave)])


def plan(grafo, origen, destino):
    decision = grafo.camino(origen, destino)
    fila = dict(origen=origen, destino=destino, aviso=decision.aviso,
                motivo=decision.motivo, pasos=[], grupo=None)
    if not decision.hay:
        fila["tipo"] = "identico" if origen == destino else "sin_ruta"
        return fila
    pasos = [p.arista for p in decision.camino.pasos]
    fila["pasos"] = [dict(motor=a.motor, destino=a.destino,
                          parametros=a.parametrizacion) for a in pasos]
    fila["tipo"] = "directa" if len(pasos) == 1 else "encadenada"
    if len(pasos) > 1:
        fila["grupo"] = "A3" if any(a.motor.startswith("doc_") for a in pasos) else "B3"
    return fila


def enumerar(grafo, local=None):
    """Comparar los mismos pares aunque falte algún motor en el equipo."""
    extensiones = sorted({e for a in grafo.aristas for e in (a.origen, a.destino)})
    for o in extensiones:
        for d in extensiones:
            fila = plan(grafo, o, d)
            if local is not None:
                actual = plan(local, o, d)
                if actual["pasos"] != fila["pasos"]:
                    actual["referencia"] = fila
                fila = actual
            yield fila


def revision():
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=RAIZ,
                                       text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def ejecutar(fx, fila, base, muestras):
    """El veredicto de los pasos no acredita el contenido final de la cadena."""
    o, d = fila["origen"], fila["destino"]
    resultado = dict(saltos=[], contenido="pendiente")
    motor = fila["pasos"][0]["motor"]
    if motor not in muestras:
        carpeta = base / motor
        carpeta.mkdir()
        muestras[motor] = certificacion._Muestras(fx, motor, carpeta, 90)
    entrada, motivo = muestras[motor].obtener(o)
    if not entrada:
        return dict(resultado, estado="bloqueada", motivo=motivo)
    salida = base / f"{o}-{d}.{d}"
    c = fx.convertir(str(entrada), str(salida), timeout=90)
    resultado["saltos"] = [
        dict(motor=s.arista.motor, destino=s.arista.destino, rc=s.rc, veredicto=s.veredicto,
             reglas=[h["regla"] for h in s.hallazgos if h["severidad"] in ("fallo", "aviso")])
        for s in c.saltos]
    previstos = [(p["motor"], p["destino"], p["parametros"]) for p in fila["pasos"]]
    usados = [(s.arista.motor, s.arista.destino, s.arista.parametrizacion) for s in c.saltos]
    if usados != previstos[:len(usados)] or (c.ok and usados != previstos):
        return dict(resultado, estado="error", motivo="el recorrido difiere del plan registrado")
    if not c.ok or not salida.is_file() or not salida.stat().st_size:
        return dict(resultado, estado="fallo", motivo=c.motivo.replace(str(base), "<temporal>"))
    return dict(resultado, estado="ejecutada", veredicto=c.veredicto, bytes=salida.stat().st_size)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grupo", choices=["A3", "B3"], help="cadenas documentales o nativas")
    parser.add_argument("--instalacion", action="store_true", help="usar motores y costes locales")
    parser.add_argument("--ejecutar", action="store_true", help="ejecutar un grupo de la instalación")
    parser.add_argument("--auditar", action="store_true", help="contrastar propiedades de la salida final")
    parser.add_argument("--origen", help="limitar a un origen del catálogo")
    parser.add_argument("--salida", type=Path, help="archivo JSON nuevo, UTF-8")
    args = parser.parse_args()
    if args.ejecutar and not args.grupo:
        parser.error("--ejecutar requiere --grupo")
    if args.auditar and not args.ejecutar:
        parser.error("--auditar requiere --ejecutar")
    if args.salida and args.salida.exists():
        parser.error("la salida ya existe")
    g = catalogo()
    if args.auditar:
        from scripts.auditar_cadenas import Auditar
        os.environ["MAGICK_OCL_DEVICE"] = "OFF"
        fx = Auditar()
    else:
        fx = FileX() if args.instalacion or args.ejecutar else None
    filas = [f for f in enumerar(g, fx.grafo if fx else None)
             if (not args.origen or f["origen"] == args.origen)
             and (not args.grupo or f["grupo"] == args.grupo)]
    if not filas:
        parser.error("selección sin pares")
    resumen = dict(tipos=Counter(f["tipo"] for f in filas),
                   grupos=Counter(f["grupo"] for f in filas if f["grupo"]),
                   saltos=Counter(len(f["pasos"]) for f in filas if f["pasos"]))
    informe = dict(revision=revision(), motores=sorted({a.motor for a in g.aristas}),
                   resumen=resumen, pares=filas)
    if fx:
        informe["instalacion"] = {m.nombre: m.build for m in fx.disponibles}
        resumen["cambios"] = sum("referencia" in f for f in filas)
    errores = 0
    if args.ejecutar:
        with tempfile.TemporaryDirectory() as tmp:
            muestras = {}
            for fila in filas:
                try:
                    base = Path(tmp).resolve()
                    if args.auditar:
                        r = fx.medir(ejecutar, fila, base, muestras)
                    else:
                        r = ejecutar(fx, fila, base, muestras)
                except (OSError, ValueError) as exc:
                    r = dict(estado="error", motivo=type(exc).__name__, contenido="pendiente")
                fila["resultado"] = r
                errores += r["estado"] != "ejecutada" or r["contenido"] in ("error", "diferencia")
                print(fila["origen"], fila["destino"], r["estado"], file=sys.stderr, flush=True)
        resumen["estados"] = Counter(f["resultado"]["estado"] for f in filas)
        if args.auditar:
            resumen["contenido"] = Counter(f["resultado"]["contenido"] for f in filas)
        resumen["veredictos"] = Counter(f["resultado"].get("veredicto", f["resultado"]["estado"])
                                         for f in filas)
    datos = json.dumps(informe, ensure_ascii=False, indent=2)
    if args.salida:
        with args.salida.open("x", encoding="utf-8") as archivo:
            archivo.write(datos + "\n")
        print(json.dumps(resumen, ensure_ascii=False))
    else:
        print(datos)
    return int(bool(errores))


if __name__ == "__main__":
    raise SystemExit(main())
