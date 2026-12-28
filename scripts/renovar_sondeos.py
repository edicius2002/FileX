"""Renueva los sondeos distribuidos a partir de una certificación local de confianza.

Ejecutar en el entorno de los seis motores con Python 3.11 tras certificar con
--repetir en una caché nueva. Solo --escribir sustituye los JSON del paquete.
"""
import argparse
from datetime import date
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from filex import certificacion, huella, perfiles
from filex.grafo import Camino, Decision, Paso
from filex.nucleo import FileX

SELECCION = {"doc_calibre": 8, "doc_libreoffice": 18, "doc_pandoc": 17,
             "ffmpeg": 70, "imagemagick": 62}


def medir_epub():
    # La certificación ordinaria omite los pares de igual formato. El sondeo
    # histórico de Calibre sí incluye este par y debe medirse por separado.
    fx = FileX()
    motor = fx.motores["doc_calibre"]
    arista, = (a for a in motor.aristas if a.origen == a.destino == "epub")
    with TemporaryDirectory() as tmp:
        fuente, motivo = certificacion._Muestras(fx, motor.nombre, Path(tmp), 90).obtener("epub")
        if not fuente:
            raise ValueError(motivo)
        destino = Path(tmp) / "salida.epub"
        fx.planificar = lambda *_: Decision(Camino([Paso(arista)], arista.coste))
        conversion = fx.convertir(str(fuente), str(destino), timeout=90)
        if not conversion.ok or not destino.is_file() or not destino.stat().st_size:
            raise ValueError("falló la reconversión de EPUB con Calibre")
        salto, = conversion.saltos
        if salto.arista != arista or salto.rc != 0:
            raise ValueError("Calibre no ejecutó el paso esperado")
        return dict(veredicto=salto.veredicto, ms=round(salto.ms, 2))


def renovar(informe, carpeta):
    if huella.interprete_actual() != "3.11" or informe.get("esquema") != perfiles.ESQUEMA:
        raise ValueError("se requiere Python 3.11 y un informe compatible")
    rutas = sorted(carpeta.glob("*.json"))
    if {ruta.stem for ruta in rutas} != SELECCION.keys():
        raise ValueError("revisar los motores del paquete")
    fx = FileX()
    nuevos = {}
    for ruta in rutas:
        nombre = ruta.stem
        anterior = json.loads(ruta.read_text(encoding="utf-8"))
        pares = set(anterior["aristas"])
        if nombre == "doc_libreoffice":
            # Include the new import route when refreshing an older package.
            pares.update({"odp>pdf", "odp>pptx"})
        if (anterior["motor"] != nombre or len(pares) != SELECCION[nombre]
                or (nombre == "doc_calibre" and "epub>epub" not in anterior["aristas"])):
            raise ValueError(f"revisar la selección de aristas de {nombre}")
        m = fx.motores[nombre]
        filas = perfiles._validar(m, perfiles.entorno(m), informe["motores"][nombre])
        aristas = {}
        for par in sorted(pares):
            fila = filas[par]
            if fila["importada"]:
                raise ValueError(f"se requiere una medición local de {nombre} {par}")
            if (nombre, par) == ("doc_calibre", "epub>epub"):
                fila = medir_epub()
            if fila["veredicto"] not in perfiles.POSITIVOS:
                raise ValueError(f"verificar manualmente {nombre} {par}")
            aristas[par] = dict(estado="real", ms=fila["ms"], veredicto=fila["veredicto"],
                                motivo="contrato " + fila["veredicto"])
        nuevos[ruta] = dict(motor=nombre, build=m.build, fecha=date.today().isoformat(),
                            informe="GUIA-DE-USO.md §3", huella=huella.de_motor(m),
                            interprete=huella.interprete_actual(), aristas=aristas)
    return nuevos


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("informe", type=Path)
    p.add_argument("--escribir", action="store_true")
    args = p.parse_args()
    salidas = renovar(perfiles.leer(args.informe), RAIZ / "filex" / "sondeo")
    for ruta, datos in salidas.items():
        print(datos["build"], len(datos["aristas"]), datos["huella"]["contrato"])
        if args.escribir:
            ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8", newline="\n")
