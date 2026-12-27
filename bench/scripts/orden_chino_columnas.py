"""Offline vertical reading-order experiment. Run with python -m bench.scripts.orden_chino_columnas."""

import argparse
import json
from bisect import bisect_right
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from statistics import median

from filex.ocr_chino_pp import vertical


@dataclass(frozen=True)
class _Box:
    index: int
    x: float
    width: float
    top: float
    bottom: float

    @property
    def height(self):
        return self.bottom - self.top


def _bounds(index, points, slope=0):
    xs = [x - slope * y for x, y in points]
    ys = [y for x, y in points]
    return _Box(index, (max(xs) + min(xs)) / 2, max(xs) - min(xs), min(ys), max(ys))


def _slope(points):
    # Compare the midpoints of the short edges, independent of vertex order.
    a, b, c, d = sorted(points, key=lambda p: p[1])
    dy = c[1] + d[1] - a[1] - b[1]
    return (c[0] + d[0] - a[0] - b[0]) / dy


def _bands(body):
    """Only typical lines vote on whitespace. Assign tall spans once by their top."""
    height = median(b.height for b in body)
    voters = sorted((b for b in body if b.height <= 1.5 * height), key=lambda b: b.top)
    cuts = []
    bottom = voters[0].bottom
    for box in voters[1:]:
        if box.top - bottom > height / 2:
            cuts.append((bottom + box.top) / 2)
        bottom = max(bottom, box.bottom)
    bands = [[] for _ in range(len(cuts) + 1)]
    for box in body:
        bands[bisect_right(cuts, box.top)].append(box)
    return bands


def _columns(band):
    """Group on a median axis, resisting transitive drift and width outliers."""
    scale = median(b.width for b in band)
    columns = []
    for box in sorted(band, key=lambda b: (-b.x, b.top, b.index)):
        if columns:
            current = columns[-1]
            width = median(b.width for b in current)
            distance = abs(box.x - median(b.x for b in current))
            overlap = (box.width + width) / 2 - distance
            if distance <= scale / 2 and overlap >= min(width, box.width) / 2:
                current.append(box)
                continue
        columns.append([box])
    return [
        [b.index for b in sorted(column, key=lambda b: (b.top, b.index))]
        for column in columns
    ]


def _layout(boxes):
    bounds = [_bounds(i, points) for i, points in enumerate(boxes) if points]
    valid = [b for b in bounds if b.width > 0 and b.height > 0]
    tall = [b for b in valid if b.height > 1.5 * b.width]
    if len(tall) < 2 or 2 * len(tall) <= len(valid):
        return []

    slopes = [_slope(boxes[b.index]) for b in tall if len(boxes[b.index]) == 4]
    slope = median(slopes) if slopes else 0
    # Keep wide lines out of both the body scale and the band connectivity.
    body = [
        _bounds(b.index, boxes[b.index], slope)
        for b in valid
        if b.width <= 1.5 * b.height
    ]
    blocks = [(min(b.top for b in band), _columns(band)) for band in _bands(body)]
    blocks.extend((b.top, [[b.index]]) for b in valid if b.width > 1.5 * b.height)
    return [columns for _, columns in sorted(blocks, key=lambda item: item[0])]


def _permutation(size, layout):
    order = list(range(size))
    placed = [i for band in layout for column in band for i in column]
    for slot, index in zip(sorted(placed), placed, strict=True):
        order[slot] = index
    return order


def orden_columnas(cajas):
    """Return original indices for a list of polygons. Keep unplaced slots fixed.

    Prefer input order on horizontal or ambiguous pages. Never transform text,
    including wide headings. A caller may apply the same permutation to scores.
    """
    return _permutation(len(cajas), _layout(cajas))


def orden_actual(textos, cajas):
    """Replay vertical() on nonempty polygons using distinct sortable labels.

    Production breaks geometry ties by rendered text. Encode that order in
    fixed-width decimal ranks so the heading rule cannot reverse a label.
    """
    lines = [vertical([text], [box]) for text, box in zip(textos, cajas, strict=True)]
    # For equal lines at the same top and axis, the first sort used the bottom edge.
    indices = sorted(
        range(len(lines)), key=lambda i: (lines[i], max(y for _, y in cajas[i]), i)
    )
    labels = [""] * len(lines)
    for rank, index in enumerate(indices):
        labels[index] = str(rank).zfill(len(str(len(lines))))
    order = [indices[int(label)] for label in vertical(labels, cajas).splitlines()]
    if "\n".join(lines[i] for i in order) != vertical(textos, cajas):
        raise ValueError("Production order could not be reproduced")
    return order


def metricas_orden(orden, referencia):
    """Score the reference subsequence by identity. Require complete, unique matches."""
    ranks = {index: rank for rank, index in enumerate(referencia)}
    sequence = [ranks[i] for i in orden if i in ranks]
    n = len(referencia)
    if not n or len(ranks) != n or sorted(sequence) != list(range(n)):
        raise ValueError("Expected every reference ID exactly once")
    return {
        "correct": sum(i == rank for i, rank in enumerate(sequence)),
        "total": n,
        "inversions": sum(a > b for a, b in combinations(sequence, 2)),
        "pairs": n * (n - 1) // 2,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "pages", type=Path, nargs="+", help="Cached JSON files containing boxes"
    )
    args = parser.parse_args()
    for path in args.pages:
        page = json.loads(path.read_bytes())
        boxes = page["boxes"]
        layout = _layout(boxes)
        order = _permutation(len(boxes), layout)
        result = {"page": path.stem, "order": order, "bands": layout}
        if "text" in page and all(boxes):
            baseline = orden_actual(page["text"].splitlines(), boxes)
            result["baseline"] = baseline
            if baseline:
                result["agreement_with_baseline"] = metricas_orden(order, baseline)
        print(json.dumps(result))


if __name__ == "__main__":
    main()
