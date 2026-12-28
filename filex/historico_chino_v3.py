"""Optional section-first view of upright historical spreads.

This is a reading-order hypothesis for editions whose transcripts put a new
section before preceding commentary. Never replace the physical transcription.
"""

import math
from itertools import pairwise
from statistics import median

from filex.orden_chino_columnas import _bounds
from filex.orientacion_chino import _han


def _heading(lines, boxes, cut, scale, height):
    """An explicit short preface title or a new heading after two shortened columns."""
    title = boxes[cut]
    line = lines[cut]
    if (
        2 <= len(line) <= 6
        and line.endswith(("序", "跋"))
        and lines[cut - 1].endswith(("謹序", "谨序", "謹跋", "谨跋"))
        and title.height < height * 0.35
    ):
        return True
    first, second, a, b = boxes[cut - 4 : cut]
    if not (a.x > b.x > title.x and 0.4 * scale < a.x - b.x <= 1.4 * scale):
        return False
    if min(first.height, second.height) < height * 0.55:
        return False
    if min(a.height, b.height) < height * 0.3:
        return False
    if abs(a.top - b.top) > scale / 2 or abs(a.bottom - b.bottom) > scale:
        return False
    if min(first.bottom, second.bottom) - max(a.bottom, b.bottom) < 2 * scale:
        return False
    # A new chapter may start with a raised first line or a brief title
    # followed by an indented explanation.
    raised = (
        title.height >= height * 0.65
        and len(line) >= 6
        and min(a.top, b.top) - title.top >= scale * 0.75
    )
    separate = (
        2 <= len(line) <= 6
        and title.height <= height * 0.25
        and abs(title.top - a.top) <= scale / 2
        and boxes[cut + 1].top - title.top >= scale * 0.75
    )
    return raised or separate


def orden_historico(row) -> list[int]:
    """Suggest an index permutation, or retain the input on ambiguity."""
    original = list(row["order"])
    raw = row["boxes"]
    if sorted(original) != list(range(len(raw))) or any(
        type(i) is not int for i in original
    ):
        raise ValueError("Invalid source permutation")
    if row["profile"] != "vertical_rtl" or len(original) < 10:
        return original
    source = row["lines"].split("\n")
    if len(source) != len(raw):
        raise ValueError("Missing line")
    lines = ["".join(source[i].split()) for i in original]
    text = "".join(lines)
    if (
        not all(lines)
        or len(text) < 100
        or sum(map(_han, text)) < 0.9 * len(text)
        or any(
            c in "元圓圆錢钱銀银" and j and text[j - 1].isnumeric()
            for j, c in enumerate(text)
        )
    ):
        return original
    if any(
        len(pts) != 4 or any(len(p) != 2 or not all(map(math.isfinite, p)) for p in pts)
        for pts in raw
    ):
        return original
    boxes = [_bounds(i, raw[i]) for i in original]
    if any(b.width <= 0 or b.height < 0.75 * b.width for b in boxes):
        return original
    scale = median(b.width for b in boxes)
    body = [b for b in boxes if b.height >= 7 * scale]
    if len(body) < 8 or len(body) < len(boxes) / 2:
        return original
    # A distinct group of superscript marginalia need not interrupt the
    # section. Append it only if it is separate from the entire body.
    top = median(b.top for b in body)
    margin = [b for b in boxes if b.bottom < top - scale and b.height >= 1.5 * b.width]
    if len(margin) < 2 or len(margin) > len(boxes) / 5:
        margin = []
    if margin:
        indices = {b.index for b in margin}
        other = [b for b in boxes if b.index not in indices]
        if max(b.bottom for b in margin) >= min(b.top for b in other):
            return original
        boxes = other
        lines = ["".join(source[b.index].split()) for b in boxes]
    height = max(b.bottom for b in boxes) - min(b.top for b in boxes)
    span = boxes[0].x - boxes[-1].x
    if span < 10 * scale or any(b.x - a.x > scale / 2 for a, b in pairwise(boxes)):
        return original
    # Require one distinct central gutter with body text on both sides.
    gaps = [
        i
        for i in range(4, len(boxes) - 3)
        if boxes[i - 1].x - boxes[i].x >= 2 * scale
        and 0.35 <= ((boxes[i - 1].x + boxes[i].x) / 2 - boxes[-1].x) / span <= 0.65
    ]
    if len(gaps) != 1:
        return original
    gutter = gaps[0]
    starts = [
        i
        for i in range(max(4, gutter - 3), gutter + 1)
        if _heading(lines, boxes, i, scale, height)
    ]
    if len(starts) != 1:
        return original
    start = starts[0]
    return [b.index for b in boxes[start:] + boxes[:start] + margin]


def orden_pautado(row) -> list[int]:
    """Offer an additional reading of ruled prose. The protected view remains authoritative."""
    from unicodedata import category

    from filex.proteger_chino_v3 import _HEADERS, _MONEY

    original = list(row["order"])
    raw = row["boxes"]
    if sorted(original) != list(range(len(raw))) or any(
        type(i) is not int for i in original
    ):
        raise ValueError("Invalid source permutation")
    if (row.get("profile"), row.get("reason")) != ("table", "crossing_rules") or len(
        raw
    ) < 8:
        return original
    grid = row.get("grid") or {}
    if (
        grid.get("rows", 0) >= 4
        and grid.get("columns", 0) >= 3
        and grid.get("crossings", 0) >= 0.75 * grid["rows"] * grid["columns"]
    ):
        return original
    lines = ["".join(t.split()) for t in row["lines"].split("\n")]
    if len(lines) != len(raw) or not all(lines) or any(len(b) != 4 for b in raw):
        return original
    boxes = [_bounds(i, b) for i, b in enumerate(raw)]
    if any(
        not all(map(math.isfinite, (b.width, b.height, b.x, b.top)))
        or b.width <= 0
        or b.height < 1.5 * b.width
        for b in boxes
    ):
        return original
    scale = median(b.width for b in boxes)
    low = min(b.x for b in boxes)
    high = max(b.x for b in boxes)
    span = high - low
    if span < 10 * scale:
        return original

    # Keep an isolated garbled folio mark aside, never actual numeric cells.
    def mark(b):
        t = lines[b.index]
        return (
            min(b.x - low, high - b.x) < scale / 2
            and len(t) <= 5
            and t.startswith("/")
            and t.isascii()
            and any(c.isalpha() for c in t)
            and b.height < 4 * scale
            and sum(c.isdecimal() for c in t) <= 2
        )

    marks = {b.index for b in boxes if mark(b)}
    if len(marks) > 1:
        return original
    for t in [
        *(s for i, s in enumerate(lines) if i not in marks),
        *((row.get("pre") or {}).get("texts") or []),
    ]:
        if not t or not t.strip():
            continue
        t = "".join(t.split())
        if any(t == lines[i] for i in marks):
            continue
        if (
            any(c.isdecimal() or category(c) == "Sc" for c in t)
            or _MONEY.search(t)
            or any(token in t for token in _HEADERS)
        ):
            return original
    text = "".join(lines)
    if len(text) < 100 or sum(map(_han, text)) < 0.96 * len(text):
        return original
    if sum(len(t) <= 4 for t in lines) >= 0.40 * len(lines):
        return original
    body = [b for b in boxes if b.height >= 7 * scale and len(lines[b.index]) >= 7]
    if len(body) < 7 or 3 * len(body) < 2 * len(boxes):
        return original
    body.sort(key=lambda b: -b.x)
    if any(a.x - b.x < 0.65 * scale for a, b in pairwise(body)):
        return original
    if max(b.top for b in body) - min(b.top for b in body) > 2 * scale:
        return original
    top = median(b.top for b in body)
    main = {b.index for b in body}
    notes = []
    sequence = []
    for b in boxes:
        close = [a for a in body if abs(a.x - b.x) < 0.55 * scale]
        at_edge = min(b.x - low, high - b.x) <= 0.5 * scale
        if b.index not in main and (b.bottom < top - scale or at_edge):
            notes.append(b)
        elif b.index not in main and close:
            return original
        else:
            sequence.append(b)
    sequence.sort(key=lambda b: (-b.x, b.top))
    notes.sort(key=lambda b: (-b.x, b.top))
    # Optional editorial order for two facing pages with separate marginal
    # headings, a volume stripe and an elevated section lead on the left.
    middle = (low + high) / 2
    left = [b for b in sequence if b.x < middle]
    right = [b for b in sequence if b.x >= middle]
    headers = [b for b in notes if b.bottom < top - scale]
    if (
        min(len(left), len(right)) >= 5
        and right[-1].x - left[0].x > 2 * scale
        and any(lines[b.index] == "卷" for b in notes)
        and any(b.x < middle for b in headers)
        and any(b.x > middle for b in headers)
        and any(b.top < top - 0.7 * scale for b in left)
    ):
        sequence = left + right
    return [b.index for b in sequence + notes]
