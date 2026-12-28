"""Offline round 2 policy for a second recognizer on the same rotated crops.

Use original detector indices, before any text filtering. A positive decision
permits the *whole* second literal as an alternative. Retain original evidence.
"""

import math
import unicodedata
from difflib import SequenceMatcher

# Freeze the complete record, including names adjacent to financial amounts.
_PROTECTED = frozenset("元圆圓角钱錢厘銀银整貮弐弍叄弎廿卅卌兆點点")
_PUNCT = frozenset("。，、；：！？“”‘’（）《》〈〉「」『』【】…")


def _protected(text):
    return any(
        c.isnumeric() or c in _PROTECTED or unicodedata.category(c) == "Sc"
        for c in text
    )


def _valid_score(score):
    return score is not None and math.isfinite(score) and 0 <= score <= 1


def seleccionar(boxes, texts, scores) -> list[int]:
    """Prioritize weak, long or implausibly short vertical readings."""
    chosen = []
    for i, (box, text, score) in enumerate(zip(boxes, texts, scores, strict=True)):
        if not _valid_score(score) or _protected(text):
            continue
        if len(box) != 4 or not all(math.isfinite(v) for point in box for v in point):
            continue
        x, y = zip(*box, strict=True)
        width, height = max(x) - min(x), max(y) - min(y)
        if width <= 0 or height <= 0:
            continue
        length = len(text.strip())
        tall = height >= 9 * width
        if (
            score < 0.90
            or not length
            or (tall and (length >= 20 or height > 1.5 * width * length))
        ):
            chosen.append(i)
    return chosen


def aceptar(text, score, new_text, new_score) -> bool:
    """Decide on two complete literals. No reference or synthetic edits."""
    if not _valid_score(score) or not _valid_score(new_score) or new_score < 0.85:
        return False
    if text == new_text or _protected(text) or _protected(new_text):
        return False
    if any(
        unicodedata.category(c) in {"Cc", "Cf", "Zl", "Zp"} or c in "□�"
        for c in new_text
    ):
        return False
    new = "".join(new_text.split())
    old = "".join(text.split())
    if len(new) < max(3, len(old)) or len(set(new)) < 2:
        return False
    if (
        sum(unicodedata.name(c, "").startswith("CJK UNIFIED IDEOGRAPH-") for c in new)
        < len(new) * 0.65
    ):
        return False
    if score < 0.5:
        # Below the v1 output threshold. Require a particularly confident
        # reading when Small left no usable text to compare against.
        if len(old) < 3:
            return new_score >= 0.93
        return SequenceMatcher(None, old, new, autojunk=False).ratio() >= 0.5

    # Small may skip punctuation despite high confidence in the Han text.
    if (
        len(old) >= 12
        and new_score >= 0.90
        and len(old) < len(new) <= len(old) * 1.35
        and "".join(c for c in old if c not in _PUNCT)
        == "".join(c for c in new if c not in _PUNCT)
    ):
        remaining = iter(new)
        return all(c in remaining for c in old)
    return (
        score < 0.90
        and new_score >= score + 0.06
        and len(old) >= 4
        and SequenceMatcher(None, old, new, autojunk=False).ratio() >= 0.75
    )
