"""Reproduce A1 o verifica una captura completa junto con sus inventarios."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


REPO = Path(__file__).resolve().parents[1]


def comprobar_ruta(respuesta, inventario):
    motores = {m["motor"]: m for m in inventario["motores"] if m["disponible"]}
    r = respuesta["resultado"]
    usados = r.get("motores") or [paso["motor"] for paso in r.get("saltos", [])]
    camino = r.get("camino", [])
    if not motores or (usados and len(camino) != len(usados) + 1):
        raise ValueError("Inventario o camino incompleto")
    # El watcher solo comunica las rutas finales para el caso PNG de A1.
    if r.get("estado") == "convertido" and not usados:
        par = [Path(r[k]).suffix.lstrip(".") for k in ("entrada", "salida")]
        if not any([a["origen"], a["destino"]] == par
                   for motor in motores.values() for a in motor["aristas"]):
            raise ValueError("Destino del watcher ausente del inventario")
    for i, nombre in enumerate(usados):
        motor = motores.get(nombre)
        if not motor or not any(
            [a["origen"], a["destino"]] == camino[i:i + 2] for a in motor["aristas"]
        ):
            raise ValueError(f"Ruta sin motor disponible para {nombre}")
        if nombre.startswith("doc_") and motor.get("imagen") != "filex-c13:latest":
            raise ValueError("Imagen documental distinta de la referencia A1")


def verificar(referencia, carpeta):
    def leer(path):
        return json.loads(path.read_bytes())

    contrato = leer(referencia)
    base = leer(referencia.with_name("windows.json"))
    actual = leer(carpeta / "casos.json")
    claves = [c["id"] + "/" + s for c in contrato["casos"] for s in c["interfaces"]]
    if not claves or len(set(claves)) != len(claves) or set(claves) != base.keys():
        raise ValueError("Contrato incompleto o repetido")
    if actual.keys() != base.keys():
        raise ValueError(f"Cobertura distinta: {sorted(actual.keys() ^ base.keys())}")
    for clave in claves:
        # La igualdad de Python confunde True y 1. Comparar también los tipos JSON.
        if json.dumps(base[clave], sort_keys=True) != json.dumps(actual[clave], sort_keys=True):
            raise ValueError(f"Respuesta diferente en {clave}")
        comprobar_ruta(actual[clave], leer(carpeta / clave / "procedencia.json"))
    print(f"{len(claves)} respuestas e inventarios comprobados")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--referencia", required=True, type=Path)
    parser.add_argument("--captura", type=Path, help="Directorio existente de referencia.py")
    args = parser.parse_args()
    if args.captura:
        verificar(args.referencia, args.captura)
        return
    if args.referencia.resolve() != REPO / "contracts/v1/casos.json":
        parser.error("El capturador solo admite contracts/v1/casos.json")
    with TemporaryDirectory(prefix="filex-a1-") as tmp:
        root = Path(tmp)
        env = dict(os.environ, FILEX_IMAGEN_DOC="filex-c13:latest", PYTHONHASHSEED="0",
                   FILEX_CACHE_DIR=str(root / "cache"), MAGICK_OCL_DEVICE="OFF",
                   FILEX_CERROJO_DIR=str(root / "locks"), PYTHONUTF8="1")
        subprocess.run([sys.executable, "-m", "bench.migracion.referencia",
                        "--salida", root / "captura"], cwd=REPO, env=env, check=True)
        verificar(args.referencia, root / "captura")


if __name__ == "__main__":
    main()
