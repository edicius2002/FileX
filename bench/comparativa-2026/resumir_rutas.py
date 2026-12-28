"""Check the measured routes against an installation plan and write a compact CSV."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

MATCHES = {"coincide", "pagina_unica", "cuadro_unico"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def key(row):
    return row["origen"], row["destino"]


def failed(rows, *, require_reference):
    allowed = MATCHES if require_reference else MATCHES | {"sin_referencia"}
    return any(
        r["estado"] != "ejecutada"
        or r["veredicto"] not in {"ok", "aviso", "ok_parcial"}
        or r["contenido"] not in allowed
        for r in rows
    )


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
            if path in previous and (
                pair in rows
                or pair not in expected
                or r["pasos"] != expected[pair]["pasos"]
            ):
                continue
            if pair in rows:
                raise ValueError(f"par duplicado en {path}: {pair}")
            if (
                pair not in expected
                or r["pasos"] != expected[pair]["pasos"]
                or r["grupo"] != expected[pair]["grupo"]
            ):
                raise ValueError(f"ruta distinta del plan en {path}: {pair}")
            result = r["resultado"]
            if result["estado"] == "ejecutada":
                planned = [(s["motor"], s["destino"]) for s in expected[pair]["pasos"]]
                actual = [(s["motor"], s["destino"]) for s in result["saltos"]]
                if actual != planned or any(
                    s["rc"] != 0 or s["veredicto"] not in {"ok", "aviso", "ok_parcial"}
                    for s in result["saltos"]
                ):
                    raise ValueError(
                        f"saltos incompatibles con el plan en {path}: {pair}"
                    )
                if result["veredicto"] == "ok" and any(
                    s["veredicto"] == "aviso" for s in result["saltos"]
                ):
                    raise ValueError(f"aviso sin declarar en {path}: {pair}")
                if (
                    result["contenido"] in MATCHES
                    and result.get("auditoria", {}).get("coincide") is not True
                ):
                    raise ValueError(f"coincidencia sin evidencia en {path}: {pair}")
            rules = [rule for step in result["saltos"] for rule in step["reglas"]]
            steps = [f"{s['motor']}>{s['destino']}" for s in r["pasos"]]
            rows[pair] = {
                "grupo": r["grupo"],
                "origen": pair[0],
                "destino": pair[1],
                "pasos": "|".join(steps),
                "estado": result["estado"],
                "veredicto": result.get("veredicto", ""),
                "reglas": "|".join(rules),
                "contenido": result["contenido"],
            }
    if missing := expected.keys() - rows.keys():
        raise ValueError(f"pares pendientes: {sorted(missing)}")
    return [rows[k] for k in sorted(rows)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("informes", type=Path, nargs="+")
    parser.add_argument("--previos", type=Path, nargs="+", default=[])
    parser.add_argument(
        "--exigir-referencia",
        action="store_true",
        help="devolver 1 si falta una referencia de contenido",
    )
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
    return int(failed(rows, require_reference=args.exigir_referencia))


if __name__ == "__main__":
    raise SystemExit(main())
