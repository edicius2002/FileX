"""Check direct measurements against the selected plan. Export metadata only."""
import argparse
from collections import Counter
import csv
from importlib import import_module
import json
from pathlib import Path

from filex.verificador import PUNTOS


def rows(plan, report):
    motors = report["motores"]
    if plan["instalacion"] != {k: m["entorno"]["build"] for k, m in motors.items()}:
        raise ValueError("Engine builds differ from the plan")
    selected = {}
    for pair in plan["pares"]:
        if pair["tipo"] != "directa":
            continue
        step, = pair["pasos"]
        key = step["motor"], pair["origen"] + ">" + pair["destino"]
        if key in selected:
            raise ValueError("Duplicate direct route")
        selected[key] = step["parametros"]
    result = []
    for name, motor in sorted(motors.items()):
        for pair, entry in sorted(motor["aristas"].items()):
            source, dest = pair.split(">")
            chosen = selected.pop((name, pair), None)
            verdict = entry["veredicto"]
            if chosen is not None and verdict not in {"ok", "ok_parcial", "aviso"}:
                raise ValueError(f"Selected route without evidence: {name} {pair}")
            controls = entry["cobertura"]
            result.append(dict(motor=name, origen=source, destino=dest, seleccion=chosen or "",
                               veredicto=verdict, rc=entry["rc"],
                               **{k: int(controls[k]) if k in controls else ""
                                  for k in (*PUNTOS, "4_alfa")}))
    if selected:
        raise ValueError(f"Missing measurements: {sorted(selected)}")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    parser.add_argument("directas", type=Path)
    parser.add_argument("--salida", required=True, type=Path)
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text("utf8"))
    report = json.loads(args.directas.read_text("utf8"))
    data = rows(plan, report)
    rc2 = import_module("bench.comparativa-2026.linux_rc2")
    rc2.check(report["motores"], "local", rc2.reference(True))
    print("Selected", Counter(r["veredicto"] for r in data if r["seleccion"]))
    with args.salida.open("x", newline="", encoding="utf8") as out:
        writer = csv.DictWriter(out, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


if __name__ == "__main__":
    main()
