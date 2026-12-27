"""Replay one local PP-OCR cache row. No inference or model dependencies."""

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from filex.evidencia_chino import (
    SCHEMA, _digest, _indices, _matrix, _png_info, _require, _unique_keys, adapt, render,
)


def _replay(page, row):
    """Check the serialized record against the cache before creating any file."""
    encoded = json.dumps(page, ensure_ascii=False, allow_nan=False, indent=2).encode()
    outputs = {"page.json": encoded}
    restored = json.loads(encoded)
    boxes = restored["boxes"]
    for field, source in (("polygon", "boxes"), ("confidence", "scores")):
        expected = row.get(source)
        if expected is None:
            expected = [None] * len(boxes)
        _require([b[field] for b in boxes] == expected, "evidence mismatch")
    repeats = None
    if restored["has_text"]:
        original = render(restored, original=True)
        _require(original == row["text"], "original replay mismatch")
        outputs["original.txt"] = original.encode()
        repeats = len(boxes) - len({b["literal"] for b in boxes})
    if restored["legacy_vertical"] is not None:
        vertical = render(restored, legacy=True)
        _require(vertical == row["text_vertical"], "legacy replay mismatch")
        outputs["vertical.txt"] = vertical.encode()
    summary = dict(boxes=len(boxes), polygons=sum(b["polygon"] is not None for b in boxes),
                   scores=sum(b["confidence"] is not None for b in boxes), repeats=repeats,
                   original="original.txt" in outputs, vertical="vertical.txt" in outputs)
    return outputs, summary


def _save(outputs):
    cache = ROOT / ".filex-cache"
    cache.mkdir(mode=0o700, exist_ok=True)
    _require(cache.resolve(strict=True) == cache, "redirected cache")
    folder = Path(tempfile.mkdtemp(prefix="evidence-", dir=cache))
    for name, data in outputs.items():
        path = folder / name
        with path.open("xb") as f:
            f.write(data)
        _require(path.read_bytes() == data, "output mismatch")
    return folder.name


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--image", type=Path)
    parser.add_argument("--document-id", required=True)
    parser.add_argument("--page", type=int, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--save", action="store_true", help="write private JSON and TXT in .filex-cache")
    args = parser.parse_args(argv)
    try:
        data = args.cache.read_bytes()
        row = json.loads(data, object_pairs_hook=_unique_keys)
        _require(isinstance(row, dict) and row.get("sample", args.cache.stem) == args.cache.stem,
                 "sample mismatch")
        if args.image:
            _require(args.image.stem == args.cache.stem, "image name mismatch")
        page = adapt(row, document_id=args.document_id, page=args.page, run_id=args.run_id,
                     image=args.image, cache_sha256=hashlib.sha256(data).hexdigest())
        outputs, summary = _replay(page, row)
        if args.save:
            summary["folder"] = _save(outputs)
        print(json.dumps(summary))
        return 0
    except (OSError, ValueError, TypeError, OverflowError, RecursionError):
        print("Cannot verify or save local OCR evidence.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
