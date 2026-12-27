"""Offline regional direction and reversible heading hypotheses for fixed OCR."""

import argparse
import hashlib
import json
import math
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from statistics import median

from bench.scripts import evidencia_chino as evidence
from bench.scripts.orden_chino_columnas import orden_columnas


def _rotation(degrees):
    """Column vectors, x right, y down. Positive angles turn clockwise."""
    angle = math.radians(degrees)
    c, s = round(math.cos(angle), 15), round(math.sin(angle), 15)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def project(matrix, points):
    """Apply an origin-centered rotation to a copy of the input points."""
    a, b, _ = matrix[0]
    c, d, _ = matrix[1]
    return [[a * x + b * y, c * x + d * y] for x, y in points]


def _tilt(points):
    # Measure the displacement between the midpoints of the two short edges.
    x, y = zip(*points)
    w, h = max(x) - min(x), max(y) - min(y)
    if min(w, h) <= 0 or max(w, h) <= 1.5 * min(w, h):
        return None
    vertical = h > w
    a, b, c, d = sorted(points, key=lambda p: p[int(vertical)])
    dx, dy = (c[i] + d[i] - a[i] - b[i] for i in (0, 1))
    return math.degrees(math.atan2(-dx, dy) if vertical else math.atan2(dy, dx))


def _frame(polygons, turn):
    if turn not in (-90, 0, 90, 180):
        raise ValueError("Expected a quarter turn or half turn in degrees")
    angles = [angle for p in polygons if p and (angle := _tilt(p)) is not None]
    # A quarter turn preserves residual tilt modulo 90 degrees.
    skew = median(angles) if len(angles) >= 2 else None
    reliable = (
        skew is not None
        and abs(skew) <= 12
        and sum(abs(a - skew) <= 3 for a in angles) > len(angles) / 2
    )
    correction = turn - (skew if reliable else 0)
    return {
        "turn_deg": turn,
        "skew_deg": skew,
        "deskewed": reliable,
        "image_to_layout": _rotation(correction),
        "layout_to_image": _rotation(-correction),
    }


def inspect_grid(gray):
    """Count intersections of long rules in one grayscale uint8 region."""
    import cv2
    import numpy as np

    if gray.ndim != 2 or gray.dtype != np.uint8 or not gray.size:
        raise ValueError("Expected an 8-bit grayscale image")
    h, w = gray.shape
    if min(h, w) < 64:
        return {"crossings": 0, "rows": 0, "columns": 0}
    ink = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 21, 10
    )

    def rules(mask):
        kernel = np.ones((1, mask.shape[1] // 10), np.uint8)
        return cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    cross = rules(ink) & rules(ink.T).T
    _, _, _, centers = cv2.connectedComponentsWithStats(cross)
    centers = centers[1:]  # Exclude background.

    def axes(values, extent):
        if not len(values):
            return 0
        return 1 + int(np.count_nonzero(np.diff(np.sort(values)) > 0.006 * extent))

    return {
        "crossings": len(centers),
        "rows": axes(centers[:, 1], h),
        "columns": axes(centers[:, 0], w),
    }


def _han(c):
    return unicodedata.name(c, "").startswith("CJK UNIFIED IDEOGRAPH-")


@dataclass(frozen=True)
class _Line:
    index: int
    text: str
    left: float
    top: float
    right: float
    bottom: float

    @property
    def w(self):
        return self.right - self.left

    @property
    def h(self):
        return self.bottom - self.top

    @property
    def center(self):
        return (self.left + self.right) / 2


def _heading(line, body):
    """A single prominent, centered Han line above parallel columns."""
    if len(line.text) < 2 or any(not _han(c) or c.isnumeric() for c in line.text):
        return False
    left, right = min(b.left for b in body), max(b.right for b in body)
    width = median(b.w for b in body)
    centers = sorted(b.center for b in body if line.left < b.center < line.right)
    # Repeated fragments of one column must not count as several axes.
    axes = []
    for x in centers:
        if not axes or x - axes[-1] >= width:
            axes.append(x)
    return (
        line.bottom < min(b.top for b in body)
        and line.h >= 1.2 * width
        and abs(line.center - (left + right) / 2) <= 0.15 * (right - left)
        and len(axes) >= 3
    )


def _classify(lines, grid):
    if grid and grid["crossings"] >= 9 and min(grid["rows"], grid["columns"]) >= 3:
        return "table", "crossing_rules", []
    if len(lines) < 2:
        return "abstain", "sparse", []

    tall = [b for b in lines if b.h > 1.5 * b.w]
    wide = [b for b in lines if b.w > 1.5 * b.h]
    votes = [
        b
        for b in tall
        if sum(map(_han, b.text)) >= max(2, 0.6 * len(b.text))
        and any(_han(c) and not c.isnumeric() for c in b.text)
    ]
    han = sum(_han(c) for b in lines for c in b.text)
    other = sum(c.isalpha() and not _han(c) for b in lines for c in b.text)
    if han >= 2 and other >= 2:
        return "mixed", "multiple_scripts", []
    if len(votes) >= 2 and len(wide) >= 2:
        return "mixed", "multiple_axes", []
    if len(wide) >= 2 and len(wide) > len(lines) / 2:
        return "horizontal", "wide_majority", []
    if len(votes) < 2 or len(votes) <= len(lines) / 2:
        return "abstain", "weak_vertical_evidence", []

    reverse = []
    if not other and wide and len(votes) == len(lines) - 1 and _heading(wide[0], votes):
        reverse.append(wide[0].index)
    return "vertical_rtl", "tall_han_majority", reverse


def select_region(page, indices=None, *, turn=0, grid=None):
    """Select a view for original detector indices. Leave other slots fixed.

    Pass grid evidence for this same region only. The default region is the
    entire evidence page. Direction and heading reversal are separate decisions.
    """
    boxes = page["boxes"]
    order = list(range(len(boxes)))
    ids = order.copy() if indices is None else list(indices)
    if any(type(i) is not int or not 0 <= i < len(boxes) for i in ids):
        raise ValueError("Invalid region indices")
    if len(set(ids)) != len(ids):
        raise ValueError("Repeated region index")
    ids.sort()
    polygons = [boxes[i]["polygon"] for i in ids]
    frame = _frame(polygons, turn)
    lines, shapes = [], []
    for i, polygon in zip(ids, polygons, strict=True):
        if not polygon:
            continue
        x, y = zip(*polygon)
        if min(x) == max(x) or min(y) == max(y):
            continue
        shape = project(frame["image_to_layout"], polygon)
        x, y = zip(*shape)
        line = _Line(i, boxes[i]["literal"] or "", min(x), min(y), max(x), max(y))
        if line.w > 0 and line.h > 0:
            lines.append(line)
            shapes.append(shape)

    profile, reason, reverse = _classify(lines, grid)
    if profile == "vertical_rtl" and not frame["deskewed"]:
        profile, reason, reverse = "abstain", "uncertain_tilt", []
    if profile == "vertical_rtl":
        for line, position in zip(lines, orden_columnas(shapes), strict=True):
            order[line.index] = lines[position].index
    return {
        "indices": ids,
        "profile": profile,
        "reason": reason,
        "grid": grid,
        "frame": frame,
        "order": order,
        "reverse": reverse,
    }


def render(page, plan, *, headings=False):
    """Render a proposed permutation, optionally applying its heading hypothesis."""
    view = dict(page, order=plan["order"])
    if headings and plan["reverse"]:
        view["boxes"] = page["boxes"].copy()
        for i in plan["reverse"]:
            box = page["boxes"][i]
            view["boxes"][i] = dict(box, literal=box["literal"][::-1])
    return evidence.render(view)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, nargs="?", help="One local pilot JSON")
    parser.add_argument("--image", type=Path, help="PNG for the grid check (OpenCV)")
    parser.add_argument("--turn", type=int, choices=(-90, 0, 90, 180), default=0)
    args = parser.parse_args()
    if not args.cache and not args.image:
        parser.error("Supply a cache or image")
    if args.cache:
        raw = args.cache.read_bytes()
        page = evidence.adapt(
            json.loads(raw),
            document_id="local",
            page=1,
            run_id="replay",
            image=args.image,
            cache_sha256=hashlib.sha256(raw).hexdigest(),
        )
    else:
        page = evidence.adapt({"boxes": []}, document_id="local", page=1, run_id="grid")
    grid = None
    if args.image:
        import cv2
        import numpy as np

        gray = cv2.imdecode(
            np.frombuffer(args.image.read_bytes(), np.uint8), cv2.IMREAD_GRAYSCALE
        )
        if gray is None:
            parser.error("Could not decode the image")
        grid = inspect_grid(gray)
    print(json.dumps(select_region(page, grid=grid, turn=args.turn)))


if __name__ == "__main__":
    main()
