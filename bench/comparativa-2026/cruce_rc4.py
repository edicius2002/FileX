"""Apply FileX checks retrospectively to the selected external rc4 outputs."""

import csv
import hashlib
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from comparar_rc4 import HERE, TOOLS, main_case
from referencia import jobs

from filex import contrato


def main():
    with (HERE / "resultados_rc4.csv").open(encoding="utf8") as source:
        rows = list(csv.DictReader(source))
    with (
        TemporaryDirectory() as tmp,
        Path(sys.argv[1]).open("x", encoding="utf8", newline="") as out,
    ):
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["project", "case", "verdict", "findings", "sha256"])
        for row in rows:
            name = row["project"].split("/")[-1]
            case = row["case"]
            if (
                case not in ("I2", "A1", "V1", "D1", "G2")
                or row["status"] not in ("valid", "invalid")
                or name == "FileX"
            ):
                continue
            src, ext = jobs[case]
            target = Path(tmp) / (name + "." + ext)
            data = main_case(name, case, TOOLS[name])
            if hashlib.sha256(data).hexdigest() != row["sha256"]:
                raise ValueError(row["project"])
            target.write_bytes(data)
            result = contrato.verificar(str(target), str(src), {"destino": ext}, None)
            issues = [h for h in result["hallazgos"] if h["severidad"] != "informativo"]
            for issue in issues:
                print(name, case, issue["regla"], issue["mensaje"])
            writer.writerow(
                [
                    row["project"],
                    case,
                    result["veredicto"],
                    " ".join(h["regla"] for h in issues),
                    row["sha256"],
                ]
            )


if __name__ == "__main__":
    main()
