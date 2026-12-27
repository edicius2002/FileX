"""Build one private offline OCR review from page evidence and a verified PNG."""

import argparse
import base64
import hashlib
import io
import json
import math
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from bench.scripts import evidencia_chino as ev
from bench.scripts.orden_chino_columnas import orden_columnas

ROOT = Path(__file__).resolve().parents[2]
ALERTS = "filex.chino.alerts.v1"
REVIEW = "filex.chino.review.v1"


def _check(ok):
    if not ok:
        raise ValueError("Invalid review input")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()


def _load(path):
    value = json.loads(path.read_bytes(), object_pairs_hook=ev._unique_keys)
    _check(isinstance(value, dict))
    return value


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _score(value):
    return value is None or (type(value) in (int, float) and 0 <= value <= 1)


def _rect(polygon, width, height):
    if polygon is None:
        return None
    _check(ev._matrix(polygon, 4, 2))
    xs, ys = zip(*polygon)
    left, top = max(0, math.floor(min(xs))), max(0, math.floor(min(ys)))
    right, bottom = min(width, math.ceil(max(xs))), min(height, math.ceil(max(ys)))
    if left >= right or top >= bottom or min(xs) == max(xs) or min(ys) == max(ys):
        return None
    return [left, top, right, bottom]


def _alternative(item):
    _check(isinstance(item, dict) and isinstance(item.get("literal"), str)
           and _text(item.get("source")) and "confidence" in item and _score(item["confidence"]))


def _alerts(files, identity, count):
    alerts = []
    for file in files:
        _check(isinstance(file, dict) and file.get("schema") == ALERTS
               and all(file.get(k) == v for k, v in identity.items())
               and isinstance(file.get("alerts"), list))
        for a in file["alerts"]:
            _check(isinstance(a, dict) and a.get("status") == "unreviewed"
                   and _text(a.get("kind")) and _text(a.get("reason"))
                   and isinstance(a.get("details", {}), dict)
                   and isinstance(a.get("alternatives"), list))
            ev._indices(a.get("indices"), count, full=False)
            for item in a["alternatives"]:
                _alternative(item)
            alerts.append(a)
    return alerts


def _decisions(review, binding, count):
    if review is None:
        return []
    _check(isinstance(review, dict) and review.get("schema") == REVIEW
           and all(review.get(k) == v for k, v in binding.items())
           and isinstance(review.get("decisions"), list) and "parent_id" in review)
    for key in ("revision_id", "parent_id"):
        token = review.get(key)
        if key == "parent_id" and token is None:
            continue
        _check(isinstance(token, str) and re.fullmatch("[a-f0-9]{32}", token))
    _check(review["revision_id"] != review["parent_id"])
    indices = []
    for d in review["decisions"]:
        _check(isinstance(d, dict) and _text(d.get("reviewer")) and _text(d.get("reason"))
               and d.get("status") in ("accepted", "corrected", "doubtful")
               and _text(d.get("at")) and "T" in d["at"] and d["at"].endswith("Z")
               and "correction" in d and "index" in d)
        datetime.fromisoformat(d["at"])
        _check(_text(d["correction"]) if d["status"] == "corrected" else d["correction"] is None)
        indices.append(d["index"])
    ev._indices(indices, count, full=False)
    return review["decisions"]


def prepare(page, png, alerts=(), review=None):
    """Validate all links before rendering or handing any pixels to a reader."""
    ev.render(page)  # Check schema, index alignment, literals and permutation.
    for field in ("source_sha256", "cache_sha256"):
        ev._digest(page.get(field))
    _check(type(page["pdf_page"]) is int and page["pdf_page"] > 0
           and page["page_id"] == f'{page["document_id"]}:{page["pdf_page"]}')
    for token in (page["document_id"], page["run_id"]):
        _check(isinstance(token, str) and re.fullmatch("[A-Za-z0-9_-]{1,128}", token))
    digest = _sha(png)
    size, _ = ev._png_info(png)
    _check(page["image"]["sha256"] == digest and page["image"]["size_px"] in (None, size)
           and max(size) <= 16384 and math.prod(size) <= 40_000_000)
    boxes = page["boxes"]
    rects = []
    for b in boxes:
        _check(_score(b["confidence"]))
        rects.append(_rect(b["polygon"], *size))
    identity = dict(page_id=page["page_id"], run_id=page["run_id"], image_sha256=digest)
    binding = dict(**identity, evidence_sha256=_sha(_encode(page)))
    issues = _alerts(alerts, identity, len(boxes))
    decisions = _decisions(review, binding, len(boxes))
    pending = {i for a in issues for i in a["indices"]}
    for d in decisions:
        if d["status"] == "doubtful":
            pending.add(d["index"])
        else:
            pending.discard(d["index"])
    columns = orden_columnas([b["polygon"] if r else None for b, r in zip(boxes, rects)])
    return dict(binding=binding, boxes=boxes, rects=rects, order=page["order"], columns=columns,
                alerts=issues, decisions=decisions, parent_id=review and review["revision_id"],
                pending=[i for i in columns if i in pending and rects[i] is not None])


def _directory():
    folder = ROOT / ".filex-cache"
    folder.mkdir(mode=0o700, exist_ok=True)
    _check(folder.resolve(strict=True) == folder)
    return folder


def _new(path, data):
    with path.open("xb") as stream:
        stream.write(data)
    _check(path.read_bytes() == data)


def reread(page, png, alerts=(), review=None, *, reader, model_sha256, config):
    """Call a trusted local reader on each uncached crop. Return an alert sidecar."""
    view = prepare(page, png, alerts, review)
    _check(ev._digest(model_sha256) is not None and isinstance(config, dict))
    settings = _encode(config)
    config_digest = _sha(settings)
    identity = {k: view["binding"][k] for k in ("page_id", "run_id", "image_sha256")}
    result = dict(schema=ALERTS, **identity, alerts=[])
    image = None
    for i in view["pending"]:
        rect = view["rects"][i]
        request = dict(version=1, image_sha256=identity["image_sha256"], rect=rect,
                       polygon=page["boxes"][i]["polygon"], model_sha256=model_sha256,
                       config_sha256=config_digest)
        key = _sha(_encode(request))
        path = _directory() / f"reread-{key}.json"
        _check(path.resolve() == path)
        hit = path.exists()
        if hit:
            entry = _load(path)
            alternative = entry.get("alternative")
            _check(entry.get("key") == key and _sha(_encode(alternative)) == entry.get("sha256"))
            _alternative(alternative)
        else:
            if image is None:
                from PIL import Image

                with Image.open(io.BytesIO(png), formats=["PNG"]) as source:
                    image = source.convert("RGB")
            alternative = reader(image.crop(rect), json.loads(settings))
            _alternative(alternative)
            entry = dict(key=key, alternative=alternative, sha256=_sha(_encode(alternative)))
            _new(path, _encode(entry))
        result["alerts"].append(dict(
            indices=[i], kind="reread", reason="Local crop reading for comparison",
            alternatives=[alternative], status="unreviewed",
            details=dict(**request, cache_key=key, cache_hit=hit)))
    return result


def save(page, png, alerts=(), review=None):
    """Start a new review folder. Never select a path from incoming JSON."""
    view = prepare(page, png, alerts, review)
    view["schema"] = REVIEW
    view["png"] = base64.b64encode(png).decode("ascii")
    template = Path(__file__).with_suffix(".html").read_bytes()
    # A script end tag terminates even a non-executable JSON data block.
    html = template.replace(b"__PAGE_DATA__", _encode(view).replace(b"<", b"\\u003c"))
    folder = Path(tempfile.mkdtemp(prefix="review-", dir=_directory()))
    if review is not None:
        _new(folder / "imported.json", _encode(review))
    _new(folder / "index.html", html)
    return folder


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("page", type=Path)
    parser.add_argument("image", type=Path)
    parser.add_argument("--alerts", type=Path, action="append", default=[])
    parser.add_argument("--review", type=Path)
    args = parser.parse_args(argv)
    try:
        folder = save(_load(args.page), args.image.read_bytes(),
                      [_load(file) for file in args.alerts],
                      _load(args.review) if args.review else None)
        print(folder.relative_to(ROOT) / "index.html")
        return 0
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError):
        print("Cannot verify or save the local review.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
