"""Save portable evidence only, keeping paths and command logs local."""

import csv
import json
from pathlib import Path

from referencia import root

dest = Path(__file__).resolve().parent


def output(name, rows):
    with (dest / name).open("w", encoding="utf8", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


cert = []
for run in ("base", "retry"):
    doc = json.loads((root / run / "certificacion.json").read_bytes())
    for name, v in doc["motores"].items():
        for key, row in v["aristas"].items():
            cert.append(
                {
                    "run": run,
                    "motor": name,
                    "ruta": key,
                    "veredicto": row["veredicto"],
                    "rc": row.get("rc"),
                    "ms": row.get("ms"),
                    "bytes": row.get("bytes"),
                    "evaluadas_motor": v["evaluadas"],
                    "reutilizadas_motor": v["reutilizadas"],
                }
            )
    assert sum(x["run"] == run for x in cert) == 233
output("certificacion.csv", cert)
output(
    "tiempos.csv",
    [
        json.loads(line)
        for line in (root / "perf2.jsonl").read_text("utf-8-sig").splitlines()
    ],
)
evidence = {}
for run in ("base", "posterior", "repro1", "repro2", "interfaces"):
    evidence[run] = json.loads((root / (run + "-audit.json")).read_bytes())
    for item in evidence[run].values():
        if isinstance(item, dict) and "source" in item:
            assert len(item["source"]) == 64
assert all(
    evidence[run][k]["ocr"]["edits"] == 16
    for run in ("base", "repro1", "repro2")
    for k in ("O1", "O2")
)
assert all(
    evidence["base"][k]["verdict"] == v["verdict"]
    for k, v in evidence["posterior"].items()
)
for kind in ("http", "mcp"):
    group = evidence["interfaces"][kind + "-B1"]
    assert group["names"] == [f"{n:02}.webp" for n in range(1, 10)]
    assert group["identical"] and group["fallidos"] == 1
    assert evidence["interfaces"][kind + "-I1"]["identical"]
    assert (
        evidence["interfaces"][kind + "-D1"]["pages"] == evidence["base"]["D1"]["pages"]
    )
(dest / "filex.json").write_text(
    json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
)
