"""Check the measured routes against an installation plan and write a compact CSV."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def key(row):
    return row["origen"], row["destino"]


def collect(plan, reports, previous=()):
    expected = {key(r): r for r in plan["pares"] if r["tipo"] == "encadenada"}
    if not expected or not plan.get("instalacion"):
        raise ValueError("se necesita un plan local con rutas encadenadas")
    rows = {}
    for path in [*reports, *previous]:
        data = read(path)
        if data["instalacion"] != plan["instalacion"] or not data.get("sin_ocr"):
            raise ValueError(f"entorno o modo de auditoría incompatible en {path}")
        for r in data["pares"]:
            pair = key(r)
            if path in previous and (pair in rows or pair not in expected
                                     or r["pasos"] != expected[pair]["pasos"]):
                continue
            if pair in rows:
                raise ValueError(f"par duplicado en {path}: {pair}")
            if pair not in expected or r["pasos"] != expected[pair]["pasos"]:
                raise ValueError(f"ruta distinta del plan en {path}: {pair}")
            result = r["resultado"]
            rules = [rule for step in result["saltos"] for rule in step["reglas"]]
            steps = [f"{s['motor']}>{s['destino']}" for s in r["pasos"]]
            rows[pair] = dict(grupo=r["grupo"], origen=pair[0], destino=pair[1],
                              pasos="|".join(steps), estado=result["estado"],
                              veredicto=result.get("veredicto", ""), reglas="|".join(rules),
                              contenido=result["contenido"])
    if missing := expected.keys() - rows.keys():
        raise ValueError(f"pares pendientes: {sorted(missing)}")
    return [rows[k] for k in sorted(rows)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("informes", type=Path, nargs="+")
    parser.add_argument("--previos", type=Path, nargs="+", default=[])
    parser.add_argument("--salida", required=True, type=Path)
    args = parser.parse_args()
    rows = collect(read(args.plan), args.informes, args.previos)
    for group in ("A3", "B3"):
        selected = [r for r in rows if r["grupo"] == group]
        for field in ("estado", "veredicto", "contenido", "reglas"):
            print(group, field, dict(Counter(r[field] for r in selected)))
    with args.salida.open("x", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return int(any(r["estado"] != "ejecutada" or r["contenido"] in ("error", "diferencia")
                   for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
