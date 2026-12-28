"""Conservative column replay for archived OCR results. No text is rewritten."""

from statistics import median

from filex.orden_chino_columnas import _bounds, _layout, _permutation
from filex.orientacion_chino import _frame, _han, project


def _isolated_noise(lines):
    """Allow short capital fragments or repetitive OCR of intercolumn marks."""
    fragments = [s for s in lines if any(c.isalpha() and not _han(c) for c in s)]
    return 1 <= len(fragments) <= 2 and all(
        all("A" <= c <= "Z" for c in s)
        and (len(s) <= 2 or (len(set(s)) <= 2 and any(c * 3 in s for c in s)))
        for s in fragments
    )


def _ruled_spread(lines, bounds, columns):
    """Require a broad gap between blocks of unbroken vertical Han prose."""
    if any(len(col) != 1 for col in columns) or not all(map(_han, "".join(lines))):
        return False
    if sum(len(s) >= 6 for s in lines) < 0.8 * len(lines):
        return False
    xs = sorted(b.x for b, s in zip(bounds, lines) if len(s) >= 6)
    pitch = median(b.width for b in bounds)
    return any(xs[i] - xs[i - 1] > 3 * pitch for i in range(2, len(xs) - 1))


def orden(row):
    """Return a permutation of detector indices, retaining v1 on ambiguity."""
    original = list(row["order"])
    boxes = row["boxes"]
    if sorted(original) != list(range(len(boxes))):
        raise ValueError("Invalid source order")
    mixed = (row["profile"], row["reason"]) == ("mixed", "multiple_scripts")
    ruled = (row["profile"], row["reason"]) == ("table", "crossing_rules")
    if not (mixed or ruled) or original != list(range(len(boxes))) or len(boxes) < 6:
        return original
    lines = ["".join(s.split()) for s in row["lines"].split("\n")]
    if len(lines) != len(boxes) or not all(lines):
        return original
    text = "".join(lines)
    if sum(map(_han, text)) < 0.90 * len(text) or (
        mixed and not _isolated_noise(lines)
    ):
        return original
    if any(len(b) != 4 for b in boxes):
        return original
    frame = _frame(boxes, 0)
    if not frame["deskewed"]:
        return original
    shapes = [project(frame["image_to_layout"], b) for b in boxes]
    bounds = [_bounds(i, shape) for i, shape in enumerate(shapes)]
    if any(min(b.width, b.height) <= 0 or b.width > 1.5 * b.height for b in bounds):
        return original
    layout = _layout(shapes)
    if len(layout) != 1:
        return original
    columns = layout[0]
    span = max(b.bottom for b in bounds) - min(b.top for b in bounds)
    long = {
        b.index
        for b, s in zip(bounds, lines)
        if b.height >= max(4 * b.width, span / 2) and sum(map(_han, s)) >= 6
    }
    if sum(bool(long.intersection(col)) for col in columns) < 5:
        return original
    if ruled and not _ruled_spread(lines, bounds, columns):
        return original
    return _permutation(len(boxes), layout)
