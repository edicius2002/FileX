"""Group vertical OCR boxes without modifying their original indices."""

from bisect import bisect_right
from dataclasses import dataclass
from statistics import median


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
