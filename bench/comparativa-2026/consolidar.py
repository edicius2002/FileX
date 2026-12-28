"""Validate assignments and merge the four front reports without extrapolating coverage."""

import csv
from collections import Counter
from pathlib import Path

here = Path(__file__).resolve().parent
plan = here.parents[1] / "docs/superpowers/plans/2026-12-27-comparativa-filex.csv"


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as fp:
        return list(csv.DictReader(fp))


def merge():
    matrix = read(plan)
    expected = {(p["proyecto"], k): p for p in matrix for k in p["casos"].split()}
    assert len(matrix) == 16 and len(expected) == 83
    rows = {}
    for letter in "rabc":
        for rec in read(here / f"{letter}.csv"):
            key = (rec["proyecto"], rec["caso"])
            assert key in expected and key not in rows, key
            assert expected[key]["frente"].lower() == letter
            assert rec["estado"] in {
                "valida",
                "invalida",
                "fallo",
                "sin_soporte",
                "bloqueada",
                "indeterminada",
            }, rec
            assert rec["evidencia"].strip() and None not in rec, rec
            rows[key] = rec
    assert rows.keys() == expected.keys(), expected.keys() - rows.keys()
    with (here / "resultados.csv").open("w", encoding="utf8", newline="") as fp:
        output = csv.writer(fp, lineterminator="\n")
        output.writerow(
            ["frente", "proyecto", "revision_objetivo", "caso", "estado", "evidencia"]
        )
        for key, p in expected.items():
            row = rows[key]
            output.writerow(
                [
                    p["frente"],
                    key[0],
                    p["revision"],
                    key[1],
                    row["estado"],
                    row["evidencia"],
                ]
            )
    for name in [p["proyecto"] for p in matrix] + ["total"]:
        print(
            name,
            dict(
                Counter(
                    r["estado"] for (p, k), r in rows.items() if name in (p, "total")
                )
            ),
        )


if __name__ == "__main__":
    merge()
