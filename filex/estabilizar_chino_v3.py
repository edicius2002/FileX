"""Opt-in orientation, page-local contrast and protected views for the experimental reader."""

from filex import capturar_chino_v2 as cap
from filex.combinar_chino_v2 import view
from filex.orientacion_chino import _han


def quality(row):
    """Favor confident Han coverage on upright columns without reading any reference."""
    if not row["boxes"]:
        return 0.0
    lines = row["lines"].split("\n")
    total = 0.0
    for text, score in zip(lines, row["scores"], strict=True):
        han = sum(map(_han, text))
        total += (han + 0.25 * (len(text.strip()) - han)) * (score or 0) ** 2
    if row["profile"] == "vertical_rtl":
        total *= 1.08
    return round(total, 5)


def original_boxes(boxes, clockwise, height, width):
    """Inverse pixel transform, relative to the EXIF-corrected input."""
    if clockwise == 0:
        return boxes

    def point(x, y):
        if clockwise == 90:
            return [y, height - 1 - x]
        if clockwise == 180:
            return [width - 1 - x, height - 1 - y]
        if clockwise == 270:
            return [width - 1 - y, x]
        raise ValueError("Unsupported rotation")

    return [[point(x, y) for x, y in box] for box in boxes]


def _vertical_book(result):
    """Offer a geometric reading of ruled books only in the separate TXT."""
    from filex.orientacion_chino import _frame, _layout, _permutation, project
    from filex.proteger_chino_v3 import _HEADERS, _MONEY, proteger

    original = result["order"]
    boxes = result["boxes"]
    body = cap.natural_columns(boxes)
    if not body or len(body) * 2 < len(boxes):
        return original
    lines = result["lines"].split("\n")
    if len(lines) != len(boxes):
        return original
    # A stray folio or page-edge digit must not prevent a user from viewing
    # the body by columns. Never drop that literal from the permutation.
    for line in [*lines, *result.get("pre", {}).get("texts", [])]:
        t = "".join(line.split())
        if _MONEY.search(t) or any(word in t for word in _HEADERS):
            return original
    if proteger({"lines": [lines[i] for i in body]}):
        return original
    frame = _frame(boxes, 0)
    if not frame["deskewed"]:
        return original
    shapes = [project(frame["image_to_layout"], box) for box in boxes]
    return _permutation(len(shapes), _layout(shapes))


def book_view(result):
    """Separate reading hypothesis. Do not modify the primary text or source order."""
    from filex.historico_chino_v3 import orden_historico, orden_pautado
    from filex.proteger_chino_v3 import proteger

    original = result["order"]
    ruled = result["profile"] == "table"
    # For a separate book view only, test for record content independently
    # of the rules printed on the page. The primary table remains frozen.
    if ruled:
        order = orden_pautado(result)
        if order == original:
            order = _vertical_book(result)
    else:
        if result.get("protected") or proteger(result):
            return None
        order = orden_historico(result)
    if order == original:
        return None
    if sorted(order) != list(range(len(result["boxes"]))) or any(
        type(i) is not int for i in order
    ):
        raise ValueError("Invalid historical order")
    parts = result["lines"].split("\n")
    return {
        "reason": "ruled_columns" if ruled else "section_first",
        "order": order,
        "text": "\n".join(parts[i] for i in order),
    }


def propose(row, trial, *, columns=False, historical=False):
    from filex.proteger_chino_v3 import proteger

    protected = proteger(row)
    candidate = view(
        row, None if protected else trial, columns=columns and not protected
    )
    # Retain the original if the second reading reveals a protected record.
    if not protected and candidate["accepted"] and proteger({**row, **candidate}):
        candidate = view(row)
        protected = True
    turn = row.get("rotation_clockwise", 0)
    candidate.update(protected=protected, rotation_clockwise=turn)
    if historical:
        candidate["book_view"] = book_view({**row, **candidate})
    if turn:
        candidate["source_boxes"] = original_boxes(
            candidate["boxes"], turn, *row["input_hw"]
        )
    return candidate
