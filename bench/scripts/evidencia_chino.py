"""Replay one local PP-OCR cache row. No inference or model dependencies."""

import argparse
import hashlib
import json
import math
import re
import struct
import sys
import tempfile
import zlib
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "filex.ocr-evidence/1"


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _digest(value):
    if value is not None:
        _require(isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value), "invalid SHA-256")
    return value


def _finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def _matrix(value, rows, columns):
    return (isinstance(value, list) and len(value) == rows
            and all(isinstance(row, list) and len(row) == columns
                    and all(_finite(v) for v in row) for row in value))


def _indices(values, n, *, full=True):
    _require(isinstance(values, list)
             and all(type(i) is int and 0 <= i < n for i in values)
             and len(set(values)) == len(values) and (not full or len(values) == n),
             "invalid indices")
    return values.copy()


def _png_info(data):
    """Read PNG dimensions and optional metric density, without decoding pixels."""
    _require(data.startswith(b"\x89PNG\r\n\x1a\n"), "expected PNG")
    pos, size, dpi = 8, None, None
    while pos + 12 <= len(data):
        length, kind = struct.unpack_from(">I4s", data, pos)
        end = pos + 8 + length
        _require(end + 4 <= len(data) and
                 zlib.crc32(data[pos + 4:end]) == struct.unpack_from(">I", data, end)[0],
                 "invalid PNG chunk")
        if pos == 8:
            _require(kind == b"IHDR" and length == 13, "invalid PNG header")
            size = list(struct.unpack_from(">II", data, pos + 8))
            _require(all(size), "empty PNG")
        elif kind == b"pHYs" and length == 9:
            x, y, unit = struct.unpack_from(">IIB", data, pos + 8)
            if unit == 1 and x and y:
                dpi = [x * 0.0254, y * 0.0254]
        elif kind == b"IEND":
            _require(end + 4 == len(data) and length == 0, "invalid PNG end")
            return size, dpi
        pos = end + 4
    raise ValueError("incomplete PNG")


def _legacy(boxes):
    """Replay the pilot's stable band sorts, carrying indices through both."""
    rows, reverse = [], []
    for b in boxes:
        text, i = b["literal"], b["index"]
        _require(text is not None and b["polygon"] is not None, "vertical evidence missing")
        xs, ys = zip(*b["polygon"])
        wide = max(xs) - min(xs) > 1.5 * (max(ys) - min(ys))
        if wide and re.fullmatch(r"[\u3400-\u9fff]+", text):
            reverse.append(i)
            text = text[::-1]
        rows.append((min(ys), max(ys), -(min(xs) + max(xs)), text, i))
    bands, bottom = [], -1
    for top, low, x, text, i in sorted(rows):
        if not bands or top > bottom:
            bands.append([])
        bands[-1].append((x, top, text, i))
        bottom = max(bottom, low)
    order = [r[3] for band in bands for r in sorted(band, key=lambda r: r[:3])]
    return {"order": order, "reverse": reverse}


def render(page, *, original=False, legacy=False):
    """Emit exact LF-joined literals, with an explicit opt-in for legacy edits."""
    _require(page["schema"] == SCHEMA and not (original and legacy), "invalid replay")
    _require(page["has_text"], "literal unavailable")
    boxes = page["boxes"]
    n = len(boxes)
    _require(all(type(b["index"]) is int and b["index"] == i
                 for i, b in enumerate(boxes)), "invalid source index")
    order = _indices(page["order"], n)
    reverse = set()
    if original:
        order = range(n)
    if legacy:
        view = page["legacy_vertical"]
        _require(view is not None, "no verified legacy view")
        order = _indices(view["order"], n)
        reverse = set(_indices(view["reverse"], n, full=False))
    lines = []
    for i in order:
        literal = boxes[i]["literal"]
        _require(isinstance(literal, str) and "\n" not in literal, "literal unavailable")
        lines.append(literal[::-1] if i in reverse else literal)
    return "\n".join(lines)


def _aligned(row):
    text, polygons, scores = (row.get(k) for k in ("text", "boxes", "scores"))
    _require(text is None or isinstance(text, str), "invalid text")
    _require(polygons is None or isinstance(polygons, list), "invalid boxes")
    _require(scores is None or isinstance(scores, list), "invalid scores")
    count = row.get("lines")
    if count is None and polygons is not None:
        count = len(polygons)
    if count is None:
        _require(bool(text), "unknown line count")
        count = text.count("\n") + 1
    _require(type(count) is int and count >= 0, "invalid line count")
    if row.get("chars") is not None:
        _require(text is not None and type(row["chars"]) is int and
                 row["chars"] == len(text), "character count mismatch")
    # Only LF is a separator in the writer. An empty prediction can occupy a slot.
    lines = text.split("\n") if text is not None else None
    if text == "" and count == 0:
        lines = []
    _require(lines is not None or polygons is not None, "no source evidence")
    for values in (lines, polygons, scores):
        _require(values is None or len(values) == count, "cache arrays differ in length")
    if polygons is not None:
        _require(all(p is None or _matrix(p, 4, 2) for p in polygons), "invalid quadrilateral")
    if scores is not None:
        _require(all(s is None or (_finite(s) and 0 <= s <= 1) for s in scores), "invalid score")
    return tuple(v if v is not None else [None] * count for v in (lines, polygons, scores))


def adapt(row, *, document_id, page, run_id, image=None, order=None, cache_sha256=None):
    """Build a JSON-compatible page. Caller provides opaque, persistent IDs."""
    _require(isinstance(row, dict) and row.get("complete", True) is True, "incomplete cache")
    for token in (document_id, run_id):
        _require(isinstance(token, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", token),
                 "invalid identifier")
    _require(type(page) is int and page > 0, "invalid page")
    lines, polygons, scores = _aligned(row)
    n = len(lines)
    order = list(range(n)) if order is None else _indices(order, n)
    image_hash = _digest(row.get("sha256"))
    size = dpi = None
    if image is not None:
        data = image.read_bytes()
        _require(image_hash == hashlib.sha256(data).hexdigest(), "unverified image")
        size, dpi = _png_info(data)
    transform = row.get("image_to_source")
    _require(transform is None or _matrix(transform, 3, 3), "invalid transform")
    weights = row.get("weights_sha256")
    _require(weights is None or isinstance(weights, dict), "invalid weights")
    engine = {k: row.get(k) for k in ("variant", "rapidocr", "onnxruntime", "opencv", "provider")}
    _require(all(v is None or isinstance(v, str) for v in engine.values()), "invalid provenance")
    engine["script_sha256"] = _digest(row.get("script_sha256"))
    engine["weights_sha256"] = {k: _digest((weights or {}).get(k)) for k in ("det", "rec", "cls")}
    for key in ("ms", "threads"):
        value = row.get(key)
        _require(value is None or (_finite(value) and value >= 0), "invalid run metadata")
        engine[key] = value
    boxes = [
        dict(index=i, polygon=deepcopy(polygons[i]), literal=lines[i], confidence=scores[i],
             character_confidence=None, review=dict(status="unreviewed", correction=None, reason=None))
        for i in range(n)
    ]
    result = dict(
        schema=SCHEMA, document_id=document_id, source_sha256=_digest(row.get("pdf_sha256")),
        page_id=f"{document_id}:{page}", pdf_page=page, printed_page=None, run_id=run_id,
        image=dict(sha256=image_hash, verified=image is not None, size_px=size, dpi=dpi,
                   rotation_deg=None, image_to_source=deepcopy(transform)),
        cache_sha256=_digest(cache_sha256), engine=engine, has_text=row.get("text") is not None,
        boxes=boxes, order=order, legacy_vertical=None,
    )
    if (row.get("text_vertical") is not None and result["has_text"]
            and all(p is not None for p in polygons)):
        result["legacy_vertical"] = _legacy(boxes)
        _require(render(result, legacy=True) == row["text_vertical"], "vertical replay mismatch")
    return result


def _unique_keys(pairs):
    obj = dict(pairs)
    _require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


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
