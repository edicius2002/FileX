"""Offline Guji layout replay on existing vertical OCR detections. No inference."""

import argparse
import hashlib
import json
import platform
import unicodedata
from bisect import bisect_right
from importlib.metadata import version
from itertools import groupby, pairwise
from math import ceil, floor
from pathlib import Path
from statistics import median

from bench.scripts.ocr_eval import lev
from bench.scripts.orden_chino_columnas import (
    _bounds,
    _layout,
    metricas_orden,
    orden_actual,
    orden_columnas,
)
from filex.ocr_chino_pp import vertical


def _candidates(boxes):
    valid = [b for b in boxes if b.width > 0 and b.height > 0]
    verticals = [b for b in valid if b.height > 1.5 * b.width]
    if len(verticals) < 2 or len(verticals) * 2 <= len(valid):
        return [], []
    width = median(b.width for b in verticals)
    body = [b for b in verticals if b.width >= width / 1.5]
    height = median(b.height for b in body)
    voters = [b for b in body if b.height <= 1.5 * height]
    return body, voters


def _bands(body, voters, ink_rows):
    """Split at broad whitespace without cutting a voting box in two."""
    if not len(ink_rows):
        return []
    gap = max(median(b.width for b in voters), median(b.height for b in voters) / 2)
    cuts = []
    for a, b in pairwise(ink_rows):
        cut = (int(a) + int(b)) / 2
        if b - a > gap and not any(v.top < cut < v.bottom for v in voters):
            cuts.append(cut)
    bands = [[] for _ in range(len(cuts) + 1)]
    for box in body:
        i = bisect_right(cuts, box.top)
        if i == len(cuts) or box.bottom <= cuts[i]:
            bands[i].append(box)
    return [band for band in bands if band]


def _masked(gray, boxes):
    import numpy as np

    # Use the same unrotated raster as the cached polygons. Remove surrounding
    # illustrations and rules without scaling or altering the cached evidence.
    height, width = gray.shape
    masked = np.full_like(gray, 255)
    for b in boxes:
        left = max(0, floor(b.x - b.width / 2))
        right = min(width, ceil(b.x + b.width / 2))
        top, bottom = max(0, floor(b.top)), min(height, ceil(b.bottom))
        if left < right and top < bottom:
            masked[top:bottom, left:right] = gray[top:bottom, left:right]
    return masked


def _project(band, runs, offset):
    """Keep every Guji slot, including empty ones. Only body runs receive IDs."""
    slots = [{"kind": r.kind, "ids": []} for r in runs]
    for b in sorted(band, key=lambda b: (b.top, b.index)):
        hits = [
            i
            for i, r in enumerate(runs)
            if r.kind == "body"
            and r.x0 <= b.x < r.x1
            and r.y0 + offset < b.bottom
            and r.y1 + offset >= b.top
        ]
        if len(hits) == 1:
            slots[hits[0]]["ids"].append(b.index)
    return slots


def detectar(gray, polygons):
    """Find bands from masked ink, then let Guji classify runs in each band."""
    boxes = [_bounds(i, p) for i, p in enumerate(polygons) if p]
    body, voters = _candidates(boxes)
    if not voters:
        return []

    import numpy as np
    from open_guji_cv.impl.modern.line_layout import detect_lines, long_rules

    ink = _masked(gray, voters) < 128
    rules_v, rules_h = long_rules(ink)
    for a, b in rules_v:
        ink[:, a:b] = False
    for a, b in rules_h:
        ink[a:b] = False
    groups = _bands(body, voters, np.flatnonzero(ink.any(axis=1)))
    result = []
    for group in groups:
        top = max(0, floor(min(b.top for b in group)))
        bottom = min(gray.shape[0], ceil(max(b.bottom for b in group)))
        # A tight crop can make a glyph stroke look like a full-height rule.
        pad = max(1, round(median(b.width for b in group)))
        crop = _masked(gray, group)[top:bottom]
        padded = np.pad(crop, ((pad, pad), (0, 0)), constant_values=255)
        layout = detect_lines(padded)
        result.append(_project(group, layout.runs, top - pad))
    return result


def _production_bands(boxes, order):
    """Recover the overlap components of vertical(), keeping its actual order."""
    components = []
    bottom = float("-inf")
    for b in sorted(boxes, key=lambda b: b.top):
        if b.top > bottom:
            components.append(set())
        bottom = max(bottom, b.bottom)
        components[-1].add(b.index)
    return [[[i] for i in order if i in component] for component in components]


def _sections(bands):
    """Propose all consecutive stacks. No expected counts or region labels."""
    candidates = []
    for band in bands:
        for stacked, columns in groupby(band, key=lambda ids: len(ids) >= 2):
            group = list(columns)
            if stacked and len(group) >= 2:
                candidates.append(group)
    return candidates


def _orders(slots, fallback):
    projected = [i for band in slots for slot in band for i in slot["ids"]]
    assigned = set(projected)
    if len(assigned) != len(projected) or not assigned.issubset(fallback):
        raise ValueError("Invalid or repeated projected index")
    # Reorder only the assigned subsequence. Keep other slots in the 1A order.
    it = iter(projected)
    complete = [next(it) if i in assigned else i for i in fallback]
    return projected, complete, sorted(set(fallback) - assigned)


def _score(order, reference):
    covered = len(set(order).intersection(reference))
    return {
        "covered": covered,
        "expected": len(reference),
        "order": metricas_orden(order, reference)
        if covered == len(reference)
        else None,
    }


def _compact(text):
    return "".join(unicodedata.normalize("NFC", text).split())


def evaluar(review, orders, lines, rendered, layouts, proposals):
    """Apply private labels only after the full page has been processed."""
    ref = review["order"]
    if not ref or len(set(ref)) != len(ref) or not set(ref) <= set(range(len(lines))):
        raise ValueError("Invalid reviewed IDs")
    scores = {name: _score(order, ref) for name, order in orders.items()}
    if "columns" in review:
        columns = review["columns"]
        if [i for col in columns for i in col] != ref:
            raise ValueError("Reviewed columns disagree with order")
        for name, candidates in proposals.items():
            scores[name]["candidates"] = len(candidates)
            scores[name]["exact_section"] = any(
                [set(c) for c in candidate] == [set(c) for c in columns]
                for candidate in candidates
            )
    if "transcript" in review:
        target = _compact(review["transcript"])
        for name, order in orders.items():
            scores[name]["characters"] = len(target)
            for key, src in (("literal", lines), ("production", rendered)):
                value = _compact("".join(src[i] for i in order))
                scores[name][key + "_edits"] = lev(target, value)
    if "anchors" in review:
        anchors, amount = review["anchors"], review["amount"]
        if not amount or [a for a in anchors if a] != [lines[i] for i in ref]:
            raise ValueError("Expected exact record anchors with gaps")
        for name, order in orders.items():
            amounts = [lines[i] for i in order if lines[i].endswith(amount)]
            scores[name]["amounts"] = sum(lines[i].count(amount) for i in order)
            scores[name]["amount_slots"] = len(amounts)
            scores[name]["exact_slots"] = sum(
                bool(a) and i < len(amounts) and a == amounts[i]
                for i, a in enumerate(anchors)
            )
        for name, bands in layouts.items():
            scores[name]["amounts_per_band"] = [
                sum(lines[i].count(amount) for col in band for i in col)
                for band in bands
            ]
    return scores


def comparar(page, gray, review=None):
    boxes, lines = page["boxes"], page["text"].splitlines()
    if not page["complete"] or len(lines) != len(boxes) or not all(boxes):
        raise ValueError("Production replay requires complete, nonempty polygons")
    if vertical(lines, boxes) != page["text_vertical"]:
        raise ValueError("Cached production rendering differs")
    rendered = [vertical([line], [box]) for line, box in zip(lines, boxes, strict=True)]
    old = orden_actual(lines, boxes)
    simple = orden_columnas(boxes)
    slots = detectar(gray, boxes)
    projected, full, unassigned = _orders(slots, simple)
    orders = {"vertical": old, "columns": simple, "guji": projected, "combined": full}
    bounds = [_bounds(i, p) for i, p in enumerate(boxes)]
    body, voters = _candidates(bounds)
    layouts = {
        "vertical": _production_bands(bounds, old),
        "columns": _layout(boxes),
        "guji": [[slot["ids"] for slot in band] for band in slots],
    }
    proposals = {name: _sections(bands) for name, bands in layouts.items()}
    assigned = set(projected)
    old_projected = [i for i in old if i in assigned]
    raw = list(range(len(boxes)))
    for order in (old, simple, full):
        if sorted(order) != raw:
            raise ValueError("Lost or duplicated index")
    return {
        "boxes": len(boxes),
        "orders": orders,
        "slots": slots,
        "proposals": proposals,
        "unassigned": unassigned,
        "excluded": [b.index for b in bounds if b not in body],
        "tall": [b.index for b in body if b not in voters],
        "band_sizes": {
            name: [sum(map(len, band)) for band in bands]
            for name, bands in layouts.items()
        },
        "changed_by_rendering": [i for i in raw if rendered[i] != lines[i]],
        "projected_agreement_with_vertical": (
            metricas_orden(projected, old_projected) if projected else None
        ),
        "agreement_with_vertical": {
            name: metricas_orden(orders[name], old) for name in ("columns", "combined")
        }
        if old
        else {},
        "review": (
            evaluar(review, orders, lines, rendered, layouts, proposals)
            if review
            else None
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=Path, required=True)
    parser.add_argument("--review", type=Path, help="Private labels by cache SHA-256")
    parser.add_argument("pages", nargs="+", type=Path)
    args = parser.parse_args()

    import numpy as np
    from open_guji_cv.impl.modern.line_layout import detect_lines
    from PIL import Image

    reviews = json.loads(args.review.read_bytes()) if args.review else {}
    for path in args.pages:
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        page = json.loads(data)
        image = args.samples / (path.stem + ".png")
        if hashlib.sha256(image.read_bytes()).hexdigest() != page["sha256"]:
            raise ValueError("Image and OCR cache do not match")
        with Image.open(image) as im:
            gray = np.asarray(im.convert("L"))
            result = comparar(page, gray, reviews.get(digest))
            result["unmasked_body_runs"] = len(detect_lines(gray).body)
            result.update(dpi=im.info.get("dpi"), size=im.size)
        result.update(
            sample=path.stem,
            cache_sha256=digest,
            image_sha256=page["sha256"],
            script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            variant=page["variant"],
            python=platform.python_version(),
            guji=version("open-guji-cv"),
            numpy=version("numpy"),
            pillow=version("pillow"),
        )
        print(json.dumps(result))


if __name__ == "__main__":
    main()
