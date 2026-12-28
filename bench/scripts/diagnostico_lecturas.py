"""Resume lecturas privadas existentes sin cargar motores, imágenes ni PDF.

Desde el clon, ejecutar con Python 3.11 o superior:
    python bench/scripts/diagnostico_lecturas.py RUTA_A_lecturas [--paginas Paginas.csv]

Lee los JSON directamente en esa carpeta. Escribe solo recuentos agregados
en stdout. Para reproducir el tramo del informe usar --paginas con el CSV
congelado. Sin él, el tramo incluye todas las puntuaciones de 0 a <5, también
las reclasificadas manualmente. La base siempre excluye giros auxiliares,
errores y registros sin comparación original.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from filex.diagnostico_ocr import comparar


def _corte(paginas):
    huellas = {}
    with paginas.open(encoding="utf-8-sig", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            clave = fila["stem"]
            if not clave or clave in huellas:
                raise ValueError("Clave vacía o duplicada en el corte")
            huellas[clave] = fila["sha256_lectura"]
    if not huellas:
        raise ValueError("Corte vacío")
    return huellas


def resumen(carpeta: Path, paginas: Path | None = None) -> dict:
    huellas = _corte(paginas) if paginas is not None else None
    totales = dict(archivos=0, giros_auxiliares=0, invalidos=0, sin_comparacion=0,
                   errores_lectura=0, sin_puntuacion=0, comparadas=0, inconsistentes=0,
                   tramo_0_5=0, ceros=0, sin_elementos_en_un_motor=0,
                   techo_bajo_con_texto=0, lectura_corta_contenida=0,
                   cobertura_desigual_dentro=0, cobertura_desigual_fuera=0,
                   excluidas_del_tramo=0)
    for ruta in carpeta.glob("*.json"):
        totales["archivos"] += 1
        try:
            contenido = ruta.read_bytes()
            fila = json.loads(contenido)
        except (OSError, ValueError, RecursionError):
            totales["invalidos"] += 1
            continue
        if not isinstance(fila, dict) or fila.get("giro") not in (0, 90, 180, 270):
            totales["invalidos"] += 1
            continue
        if fila["giro"]:
            totales["giros_auxiliares"] += 1
            continue
        par = [fila.get(m) for m in ("rapidocr", "tesseract")]
        if not all(isinstance(m, dict) and m.get("ok") is True
                   and isinstance(m.get("texto"), str) and m.get("chars") == len(m["texto"])
                   for m in par):
            totales["errores_lectura"] += 1
            continue
        original = fila.get("comparacion")
        if not isinstance(original, dict) or "acuerdo" not in original:
            totales["sin_comparacion"] += 1
            continue
        datos = comparar(par[0]["texto"], par[1]["texto"])
        acuerdo = datos["acuerdo"]
        totales["comparadas"] += 1
        totales["inconsistentes"] += acuerdo != original["acuerdo"]
        en_tramo = acuerdo is not None and acuerdo < 5
        if en_tramo and huellas is not None:
            if ruta.stem in huellas:
                if hashlib.sha256(contenido).hexdigest() != huellas.pop(ruta.stem):
                    raise ValueError("Lectura distinta de la registrada en el corte")
            else:
                en_tramo = False
                totales["excluidas_del_tramo"] += 1
        if "cobertura_desigual" in datos["alertas"]:
            clave = "cobertura_desigual_dentro" if en_tramo else "cobertura_desigual_fuera"
            totales[clave] += 1
        if acuerdo is None:
            totales["sin_puntuacion"] += 1
        if not en_tramo:
            continue
        totales["tramo_0_5"] += 1
        totales["ceros"] += acuerdo == 0
        corta = min(datos["tokens_rapid"], datos["tokens_tess"])
        if not corta:
            totales["sin_elementos_en_un_motor"] += 1
        elif datos["techo"] < 5:
            totales["techo_bajo_con_texto"] += 1
            totales["lectura_corta_contenida"] += datos["comunes"] == corta
    if huellas:
        raise ValueError("Faltan lecturas válidas del corte en el intervalo 0 a <5")
    total = totales["sin_elementos_en_un_motor"] + totales["techo_bajo_con_texto"]
    tramo = totales["tramo_0_5"]
    return dict(totales, techo_inferior_5=total,
                porcentaje_techo_bajo=round(100 * total / tramo, 1) if tramo else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("--paginas", type=Path, help="Paginas.csv con stem y sha256_lectura del tramo")
    args = parser.parse_args()
    if not args.carpeta.is_dir():
        parser.error("Se requiere una carpeta de lecturas.")
    try:
        resultado = resumen(args.carpeta, args.paginas)
    except (OSError, ValueError, KeyError, csv.Error):
        parser.error("No se pudo verificar la carpeta y el corte de lecturas.")
    print(json.dumps(resultado, indent=2))
    return 1 if not resultado["comparadas"] or resultado["invalidos"] or resultado["inconsistentes"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
