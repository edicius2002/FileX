"""Compare a Linux installation against the rc2 Windows verdicts and coverage."""

import argparse
import csv
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

FIELDS = {
    "signature": "1_firma",
    "streams": "2_flujos",
    "properties": "3_propiedades",
    "request": "4_pedido",
    "alpha": "4_alfa",
    "writes": "5_escritura",
}
NATIVE = {"ffmpeg", "ghostscript", "imagemagick"}


def reference(all_engines):
    expected = {}
    with (
        Path(__file__)
        .with_name("directas_rc2.csv")
        .open(encoding="utf8", newline="") as f
    ):
        for row in csv.DictReader(f):
            if not all_engines and row["engine"] not in NATIVE:
                continue
            key = row["engine"], f"{row['source']}>{row['target']}"
            coverage = {
                field: bool(int(row[k])) for k, field in FIELDS.items() if row[k]
            }
            expected[key] = row["verdict"], coverage
    if len(expected) != (235 if all_engines else 156):
        raise ValueError("Incomplete rc2 reference")
    return expected


def check(engines, phase, expected):
    observed = {}
    for engine, data in engines.items():
        rows = data["aristas"]
        if phase == "reuse" and (
            data["evaluadas"] or data["reutilizadas"] != len(rows)
        ):
            raise ValueError(f"Cache miss for {engine}")
        for pair, row in rows.items():
            if row["importada"] != (phase != "local"):
                raise ValueError(f"Unexpected provenance for {engine} {pair}")
            observed[engine, pair] = row["veredicto"], row["cobertura"]
    if observed != expected:
        changed = [
            k
            for k in observed.keys() | expected.keys()
            if observed.get(k) != expected.get(k)
        ]
        raise ValueError(f"{phase} differs from Windows rc2 at {sorted(changed)}")
    print(
        phase, len(observed), dict(Counter(v for v, _ in observed.values())), flush=True
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seis", action="store_true", help="Require all six engines")
    parser.add_argument(
        "--version",
        choices=("0.3.0rc2", "0.3.0rc3"),
        default="0.3.0rc2",
        help="Expected installed version to compare with the rc2 reference",
    )
    parser.add_argument(
        "--target", type=Path, help="Explicit pip --target installation"
    )
    args = parser.parse_args()
    expected = reference(args.seis)
    env = os.environ.copy()
    env.pop("PYTHONHOME", None)
    env.pop("PYTHONPATH", None)
    mode = ["-I"]
    if args.target:
        target = args.target.resolve(strict=True)
        if (
            not (target / f"filex-{args.version}.dist-info/METADATA").is_file()
            or not (target / "filex/__init__.py").is_file()
        ):
            parser.error(
                f"--target must contain an installed FileX {args.version} wheel"
            )
        env["PYTHONPATH"] = str(target)
        mode = ["-s", "-P"]
    command = [sys.executable, *mode, "-B", "-X", "utf8", "-m", "filex"]
    with TemporaryDirectory() as temp:
        version = subprocess.check_output(
            [*command, "--version"], env=env, cwd=temp, timeout=30
        )
        if version.strip() != f"filex {args.version}".encode():
            raise ValueError(f"Expected installed FileX {args.version}")
        report = Path(temp) / "report.json"
        for phase, cache, options in (
            ("local", "first", ["--repetir", "--exportar", report]),
            ("import", "second", ["--importar", report]),
            ("reuse", "second", []),
        ):
            result = subprocess.check_output(
                [
                    *command,
                    "certificar",
                    "--json",
                    "--timeout",
                    "210",
                    *options,
                ],
                env={
                    **env,
                    "FILEX_CACHE_DIR": str(Path(temp) / cache),
                    "PYTHONUTF8": "1",
                },
                cwd=temp,
                timeout=3600,
            )
            check(json.loads(result)["motores"], phase, expected)


if __name__ == "__main__":
    main()
