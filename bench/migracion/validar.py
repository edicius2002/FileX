"""Validate saved cases offline, or compare a new normalized capture with them."""
import argparse
import json
from pathlib import Path

from .referencia import V1, casos, comparar


def main():
    import jsonschema

    parser = argparse.ArgumentParser()
    parser.add_argument("--captura", type=Path)
    args = parser.parse_args()
    schema = json.loads((V1 / "referencia.schema.json").read_text("utf-8"))
    base = json.loads((V1 / "windows.json").read_text("utf-8"))
    expected = {f"{c['id']}/{s}" for c in casos() for s in c["interfaces"]}
    if not expected or expected != base.keys():
        raise SystemExit("Incomplete baseline")
    jsonschema.validate(base, schema)
    if args.captura:
        candidate = json.loads(args.captura.read_text("utf-8"))
        jsonschema.validate(candidate, schema)
        differences = comparar(base, candidate)
        if differences:
            raise SystemExit("Different cases: " + ", ".join(differences))
        print(f"Matched {len(base)} observations")
    else:
        print(f"Validated {len(base)} saved observations. No engines executed.")


if __name__ == "__main__":
    main()
