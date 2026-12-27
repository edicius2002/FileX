"""Offline whole-yuan hypotheses for manually delimited, one-box records."""

import argparse
import hashlib
import json
import math
import re
import sys
import tempfile
from itertools import product
from pathlib import Path

from bench.scripts.evidencia_chino import adapt
from bench.scripts.orden_chino_columnas import orden_columnas


ROOT = Path(__file__).resolve().parents[2]
DIGITS = {
    glyph: str(value)
    for value, variants in enumerate(
        ("零〇", "一壹壱弌", "二兩两貳贰貮弐弍", "三參参叁叄弎", "四肆",
         "五伍", "六陸陆", "七柒", "八捌", "九玖")
    )
    for glyph in variants
}
UNITS = {"千": 1000, "仟": 1000, "百": 100, "佰": 100, "拾": 10, "十": 10}
TENS = {"廿": 20, "卅": 30, "卌": 40}
GLYPHS = "".join([*DIGITS, *UNITS, *TENS, "式"])
MONEY = re.compile(rf"([{GLYPHS}]+)[元圓圆][整正]?")


def _integer(token):
    """Require descending places and one explicit zero for a skipped place."""
    digits = "".join(DIGITS.get(c, c) for c in token)
    if digits == "0":
        return 0
    if digits[0] in TENS:
        if re.fullmatch(r".([1-9])?", digits):
            return TENS[digits[0]] + int(digits[1:] or 0)
        return None
    if digits[0] in "十拾":
        digits = "1" + digits
    previous = None
    value = 0
    while digits:
        term = re.match(r"(0?)([1-9])([千仟百佰拾十]?)", digits)
        if not term:
            return None
        zero, digit, unit = term.groups()
        place = UNITS.get(unit, 1)
        if previous is not None and place >= previous:
            return None
        if bool(zero) != (previous is not None and previous > 10 * place):
            return None
        value += int(digit) * place
        previous = place
        digits = digits[term.end():]
    return value


def interpret(literal):
    """Parse an isolated token. Never search for a valid fragment inside it."""
    result = dict(literal=literal, value=None, confidence=None, state="abstained",
                  reason="Unsupported or incomplete amount")
    match = MONEY.fullmatch(literal or "")
    if literal == "式拾" or (match and match[1] == "式拾"):
        result.update(state="ambiguous", reason="Uncertain tens glyph requires local review")
    elif match:
        value = _integer(match[1])
        if value is not None:
            result.update(state="proposal", value=value, reason="Whole-yuan numeral grammar")
    return result


def _split(text, form):
    """Return the exclusive end of the label and the start of the money token."""
    if not text or re.search(r"[共合總总計计銀银]", text):
        return None
    if form == "marked":
        label, _, amount = text.partition("捐")
        if (label.strip() and not MONEY.search(label)
                and (amount == "式拾" or re.fullmatch(r"[^捐元圓圆]+[元圓圆][整正]?", amount))):
            return len(label), len(label) + 1
    elif "捐" not in text:
        # A currency glyph alone can be part of the label. Reject two amounts.
        match = MONEY.search(text)
        if (match and match.end() == len(text) and match.start()
                and not re.search(r"[萬万億亿角分毫仙\d\s?？.．]$", text[:match.start()])):
            return match.start(), match.start()
    return None


def _entry(box, form, enabled):
    text = box["literal"]
    polygon = box["polygon"]
    span = _split(text, form)
    if not polygon or any(len(set(axis)) < 2 for axis in zip(*polygon)):
        span = None
    item = dict(index=box["index"], label_span=None, amount_span=None,
                box_confidence=box["confidence"], status="unreviewed", candidates=[])
    if span is None:
        return dict(item, literal=None, value=None, confidence=None, state="abstained",
                    reason="No single supported label and amount in a placed box")
    end, start = span
    literal = text[start:]
    item.update(label_span=[0, end], amount_span=[start, len(text)])
    if not enabled:
        return dict(item, literal=literal, value=None, confidence=None, state="literal",
                    reason="Interpretation disabled")
    item.update(interpret(literal))
    if item["value"] is not None:
        item["candidates"] = [item["value"]]
    return item


def _span(order, scope):
    first, last = scope["first"], scope["last"]
    if type(first) is not int or type(last) is not int:
        raise ValueError("Expected detector indices")
    indices = order[order.index(first):order.index(last) + 1]
    if not indices:
        raise ValueError("Reversed section")
    return indices


def _source(spec):
    source = spec["source"]
    if not isinstance(source, str) or not source.strip():
        raise ValueError("Missing manual provenance")
    return source


def _manual_candidates(entries, proposals):
    for key, proposal in proposals.items():
        if int(key) not in entries:
            raise ValueError("Proposal outside section")
        item = entries[int(key)]
        values = proposal["values"]
        if (key != str(item["index"]) or item["state"] != "ambiguous"
                or not isinstance(values, list) or not values
                or any(type(v) is not int or v < 0 for v in values)):
            raise ValueError("Expected local integer proposals for an ambiguous entry")
        item.update(candidates=list(dict.fromkeys(values)), candidate_source=_source(proposal))


def contrast(entries, target, subtotals=()):
    """Check all supplied hypotheses jointly. Enumerate only unresolved entries."""
    indices = list(entries)
    checks = []
    for spec in subtotals:
        checks.append((_span(indices, spec), spec))
    checks.append((indices, target))
    for _, spec in checks:
        if type(spec["expected"]) is not int or spec["expected"] < 0:
            raise ValueError("Expected an exact non-negative integer")
        _source(spec)

    fixed = {i: e["value"] for i, e in entries.items() if e["value"] is not None}
    uncertain = [i for i in indices if i not in fixed]
    choices = [entries[i]["candidates"] for i in uncertain]
    result = dict(
        expected=target["expected"], source=target["source"], fixed_sum=sum(fixed.values()),
        required=target["expected"] - sum(fixed.values()), uncertain=uncertain,
        missing=[i for i in uncertain if not entries[i]["candidates"]],
        solutions=[], checks=[], status="unreviewed",
    )
    for group, spec in checks:
        known = sum(fixed.get(i, 0) for i in group)
        result["checks"].append(dict(indices=group, source=spec["source"],
                                     expected=spec["expected"], fixed_sum=known,
                                     required=spec["expected"] - known,
                                     uncertain=[i for i in group if i not in fixed]))
    if result["missing"] or math.prod(map(len, choices)) > 4096:
        result.update(state="incomplete", reason="Missing hypotheses or enumeration limit")
        return result

    baseline = dict(zip(uncertain, (values[0] for values in choices), strict=True))
    result["baseline"] = [dict(index=i, value=v) for i, v in baseline.items()]
    residuals = [set() for _ in checks]
    for values in product(*choices):
        assignment = dict(zip(uncertain, values, strict=True))
        amounts = fixed | assignment
        gaps = [spec["expected"] - sum(amounts[i] for i in group) for group, spec in checks]
        for check, seen, gap in zip(result["checks"], residuals, gaps, strict=True):
            check.setdefault("baseline_residual", gap)
            seen.add(gap)
        if not any(gaps):
            result["solutions"].append([
                dict(index=i, value=v, delta=v - baseline[i]) for i, v in assignment.items()
            ])
    for check, gaps in zip(result["checks"], residuals, strict=True):
        check["residuals"] = sorted(gaps)
    count = len(result["solutions"])
    state = "incompatible" if not count else "multiple" if count > 1 else "compatible"
    reason = ("One assignment fits all supplied constraints" if count == 1
              else f"{count} assignments fit all supplied constraints")
    result.update(state=state, reason=reason)
    return result


def analyze(page, sections, *, enabled=False):
    """Keep manual spans disjoint. Never borrow an amount from another box."""
    alerts = []
    report = []
    used = set()
    for number, section in enumerate(sections, 1):
        indices = _span(page["order"], section)
        form = section["form"]
        if form not in ("marked", "suffix") or used.intersection(indices):
            raise ValueError("Unknown form or overlapping sections")
        used.update(indices)
        scope = dict(section=number, boundary_source=_source(section), form=form,
                     first=indices[0], last=indices[-1])
        entries = {i: _entry(page["boxes"][i], form, enabled) for i in indices}
        if enabled:
            _manual_candidates(entries, section.get("proposals", {}))
        for i, item in entries.items():
            if item["state"] in ("ambiguous", "abstained"):
                alternatives = []
                if item["literal"] is not None:
                    alternatives.append(dict(literal=item["literal"], source=page["run_id"],
                                             confidence=None))
                alerts.append(dict(indices=[i], kind="amount." + item["state"],
                                   reason=item["reason"], alternatives=alternatives,
                                   status="unreviewed", details=scope | item))
        checks = []
        if enabled:
            subs = section.get("subtotals", [])
            for sub in subs:
                group = _span(indices, sub)
                checks.append(("subtotal", group, contrast({i: entries[i] for i in group}, sub)))
            if "total" in section:
                checks.append(("total", indices, contrast(entries, section["total"], subs)))
        for kind, group, check in checks:
            alerts.append(dict(indices=group, kind="amount." + kind, reason=check["reason"],
                               alternatives=[], status="unreviewed",
                               details=scope | check | {"entries": [entries[i] for i in group]}))
        report.append(dict(scope, entries=list(entries.values())))
    sidecar = dict(schema="filex.chino.alerts.v1", page_id=page["page_id"], run_id=page["run_id"],
                   image_sha256=page["image"]["sha256"], alerts=alerts)
    return report, sidecar


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("cache", type=Path)
    parser.add_argument("image", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--document-id", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--page", type=int, required=True)
    parser.add_argument("--interpret", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = args.cache.read_bytes()
        row = json.loads(data)
        review = json.loads(args.review.read_bytes())
        digest = hashlib.sha256(data).hexdigest()
        if review["cache_sha256"] != digest or row.get("sample", args.cache.stem) != args.cache.stem:
            raise ValueError("Review or sample mismatch")
        page = adapt(row, document_id=args.document_id, run_id=args.run_id, page=args.page,
                     image=args.image, cache_sha256=digest, order=orden_columnas(row["boxes"]))
        if (page["page_id"], page["run_id"]) != (review["page_id"], review["run_id"]):
            raise ValueError("Review mismatch")
        report, sidecar = analyze(page, review["sections"], enabled=args.interpret)
        root = ROOT / ".filex-cache"
        root.mkdir(mode=0o700, exist_ok=True)
        if root.resolve() != root:
            raise ValueError("Redirected cache")
        folder = Path(tempfile.mkdtemp(prefix="amounts-", dir=root))
        for name, obj in (("page", page), ("sections", report), ("alerts", sidecar)):
            path = folder / (name + ".json")
            with path.open("x", encoding="utf-8") as stream:
                json.dump(obj, stream, allow_nan=False, ensure_ascii=False, indent=2)
            if json.loads(path.read_bytes()) != obj:
                raise ValueError("Output mismatch")
        print(json.dumps(dict(folder=folder.name, sections=len(report), alerts=len(sidecar["alerts"]))))
        return 0
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError,
            ArithmeticError, RecursionError):
        print("Cannot verify the private inputs or write the amount replay.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
