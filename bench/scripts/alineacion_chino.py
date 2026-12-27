"""Compare two local PP-OCR cache rows and a GLM transcript without inference."""

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

from bench.scripts.evidencia_chino import _save, _unique_keys, adapt
from bench.scripts.orden_chino_columnas import _layout, orden_columnas
from filex.ocr_chino_pp import _SHA


@dataclass(frozen=True)
class Item:
    index: int
    literal: str | None
    confidence: float | None = None
    rect: tuple | None = None
    span: tuple | None = None  # GLM code points in the original transcript


def _bounds(points):
    if not points:
        return None
    axes = tuple((min(v), max(v)) for v in zip(*points))
    return axes if all(lo < hi for lo, hi in axes) else None


def _items(page):
    return [
        Item(b["index"], b["literal"], b["confidence"], _bounds(b["polygon"]))
        for b in page["boxes"]
    ]


def _positions(page):
    polygons = [b["polygon"] for b in page["boxes"]]
    layout = _layout(polygons)
    locations = {
        i: {"zone": z, "column": c}
        for z, band in enumerate(layout)
        for c, column in enumerate(band)
        for i in column
    }
    return {
        i: {
            "rank": rank,
            "line_confidence": page["boxes"][i]["confidence"],
            **locations.get(i, {"zone": None, "column": None}),
        }
        for rank, i in enumerate(orden_columnas(polygons))
    }


def _lines(text):
    offset = 0
    for number, line in enumerate(text.split("\n")):
        if line:
            yield Item(number, line, span=(offset, offset + len(line)))
        offset += len(line) + 1


def _length(axis):
    return axis[1] - axis[0]


def _intersection(a, b):
    return max(0, min(a[1], b[1]) - max(a[0], b[0]))


def _overlap(a, b):
    return _intersection(a, b) / min(_length(a), _length(b))


def _axis(rect):
    return int(_length(rect[1]) >= _length(rect[0]))


def _candidate(a, b):
    # The short axis must be comparable even if one detection spans several pieces.
    axis = _axis(max((a, b), key=lambda r: max(map(_length, r))))
    widths = [_length(r[1 - axis]) for r in (a, b)]
    return min(widths) >= 0.5 * max(widths) and all(_overlap(x, y) >= 0.6 for x, y in zip(a, b))


def _partition(whole, parts):
    """Accept only a single strip with enough coverage and little internal overlap."""
    axis = _axis(whole)
    target = whole[axis]
    intervals = sorted(p.rect[axis] for p in parts)
    covered = 0
    end = target[0]
    for lo, hi in intervals:
        covered += max(0, min(hi, target[1]) - max(lo, end))
        end = max(end, hi)
    return (
        covered >= 0.75 * _length(target)
        and all(_intersection(i, target) >= 0.75 * _length(i) for i in intervals)
        and all(_overlap(a, b) <= 0.2 for a, b in combinations(intervals, 2))
    )


def _geometry(left, right):
    """Bipartite components prevent greedy reuse, including duplicate detections."""
    edges = defaultdict(set)
    for a in left:
        for b in right:
            if a.rect and b.rect and _candidate(a.rect, b.rect):
                edges[0, a.index].add((1, b.index))
                edges[1, b.index].add((0, a.index))
    while edges:
        pending = {next(iter(edges))}
        groups = ([], [])
        while pending:
            side, i = pending.pop()
            if (side, i) in edges:
                pending.update(edges.pop((side, i)))
                groups[side].append((left, right)[side][i])
        a, b = groups
        valid = False
        if min(len(a), len(b)) == 1:
            single, parts = (a, b) if len(a) == 1 else (b, a)
            whole = single[0].rect
            parts.sort(key=lambda item: (item.rect[_axis(whole)][0], item.index))
            if len(parts) == 1:
                # A single tiny fragment cannot establish coverage of a long line.
                valid = all(
                    min(map(_length, pair)) >= 0.55 * max(map(_length, pair))
                    for pair in zip(whole, parts[0].rect)
                )
            else:
                valid = _partition(whole, parts)
        if not valid:
            for group in groups:
                group.sort(key=lambda item: item.index)
        yield a, b, "geometry" if valid else "ambiguous_geometry", []


def _text_links(left, right):
    """Only reciprocal best matches. Ties remain unresolved even for exact repeats."""
    forward, backward = defaultdict(list), defaultdict(list)
    for a in left:
        for b in right:
            if (a.rect and b.rect) or not a.literal or not b.literal:
                continue
            score = SequenceMatcher(None, a.literal, b.literal, autojunk=False).ratio()
            if score >= 0.60:
                forward[a].append((score, b))
                backward[b].append((score, a))

    def best(candidates):
        ranked = sorted(candidates, key=lambda p: -p[0])
        score, item = ranked[0]
        if score >= 0.72 and (len(ranked) == 1 or score - ranked[1][0] >= 0.10):
            return item

    used = set()
    for a, choices in forward.items():
        b = best(choices)
        if b and best(backward[b]) == a:
            used.update(((0, a.index), (1, b.index)))
            yield [a], [b], "text", []
    for side, items, choices in ((0, left, forward), (1, right, backward)):
        for item in items:
            if (side, item.index) in used:
                continue
            candidates = [
                other
                for score, other in choices[item]
                if score >= 0.72 and (1 - side, other.index) not in used
            ]
            kind = "ambiguous_text" if candidates else "unassigned"
            yield ([] if side else [item]), ([item] if side else []), kind, candidates


def _ref(item):
    return {"span": item.span} if item.span else {"index": item.index}


def _alternative(literal, source, confidence=None):
    return {"literal": literal, "source": source, "confidence": confidence}


def _alert(indices, kind, reason, alternatives, **details):
    return {
        "indices": indices,
        "kind": kind,
        "reason": reason,
        "alternatives": alternatives,
        "status": "unreviewed",
        "details": details,
    }


def _duplicates(items, source, primary):
    groups = defaultdict(list)
    for item in items:
        if item.literal:
            groups[item.literal].append(item)
    for literal, group in groups.items():
        if len(group) > 1:
            overlap = any(
                a.rect and b.rect and _candidate(a.rect, b.rect) for a, b in combinations(group, 2)
            )
            yield _alert(
                [i.index for i in group] if primary else [],
                "duplicate",
                "Repeated literal, possibly intentional.",
                [_alternative(literal, source, i.confidence) for i in group],
                source=source,
                occurrences=list(map(_ref, group)),
                overlapping=overlap if all(i.rect for i in group) else None,
            )


def _differences(a, b, primary, source, link):
    if any(i.literal is None for i in a + b):
        yield _alert(
            link["indices"], "missing_literal", "Literal unavailable.", [], **link["details"]
        )
        return
    x, y = ("".join(i.literal for i in group) for group in (a, b))
    for op, start, stop, lo, hi in SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        # Line scores apply only to whole lines. Empty intervals are insertions/deletions.
        alternatives = [
            _alternative(
                text[l:r],
                run,
                group[0].confidence if len(group) == 1 and (l, r) == (0, len(text)) else None,
            )
            for text, l, r, run, group in ((x, start, stop, primary, a), (y, lo, hi, source, b))
        ]
        yield _alert(
            link["indices"],
            "literal",
            "Different literal interval.",
            alternatives,
            **link["details"],
            operation=op,
            primary_interval=[start, stop],
            other_interval=[lo, hi],
        )


def _order(links, left, right):
    """Count pair inversions only between disjoint linked runs."""
    counts = {}
    for view in ("original", "columns"):
        if right is None and view == "original":
            continue

        def ranks(group, positions, view=view):
            return [
                i.index if positions is None or view == "original" else positions[i.index]["rank"]
                for i in group
            ]

        def before(a, b):
            return int(max(a) < min(b)) - int(max(b) < min(a))

        pairs = inversions = 0
        affected = set()
        for (a, b), (c, d) in combinations(links, 2):
            product = before(ranks(a, left), ranks(c, left)) * before(
                ranks(b, right), ranks(d, right)
            )
            pairs += product != 0
            if product < 0:
                inversions += 1
                affected.update(i.index for i in a + c)
        counts[view] = {"pairs": pairs, "inversions": inversions, "indices": sorted(affected)}
    return counts


def _regions(positions, group):
    # Local labels may shift when another detector misses an entire column.
    return sorted(
        {
            (positions[i.index]["zone"], positions[i.index]["column"])
            for i in group
            if positions[i.index]["zone"] is not None
        }
    )


def _compare(primary, other, source, positions, other_positions, alerts):
    left = _items(primary)
    run = primary["run_id"]
    records, links = [], []
    used_a, used_b = set(), set()
    spatial = list(_geometry(left, other)) if other_positions is not None else []
    for a, b, _, _ in spatial:
        used_a.update(a)
        used_b.update(b)
    fallback = _text_links(
        [i for i in left if i not in used_a], [i for i in other if i not in used_b]
    )
    for a, b, method, candidates in [*spatial, *fallback]:
        indices = [i.index for i in a]
        details = {"source": source, "method": method, "other": list(map(_ref, b))}
        details["primary_regions"] = _regions(positions, a)
        if other_positions is not None:
            details["other_regions"] = _regions(other_positions, b)
        record = {"indices": indices, "details": details}
        records.append(record)
        if method.startswith("ambiguous") or method == "unassigned":
            if candidates:
                details["candidates"] = list(map(_ref, candidates))
            alternatives = [
                _alternative(i.literal, engine, i.confidence)
                for group, engine in ((a, run), (b, source))
                for i in group
                if i.literal is not None
            ]
            if method == "unassigned":
                details["possibly_missing_from"] = source if a else run
                reason = "Unassigned evidence. Possible omission in the other reading."
            else:
                reason = "Conflicting candidates or insufficient geometric coverage."
            alerts.append(_alert(indices, method, reason, alternatives, **details))
            continue
        links.append((a, b))
        if all(i.literal is not None for i in a + b):
            record["equal"] = "".join(i.literal for i in a) == "".join(i.literal for i in b)
        else:
            record["equal"] = None
        if len(a) != len(b):
            alerts.append(
                _alert(indices, "segmentation", "Different box boundaries.", [], **details)
            )
        alerts.extend(_differences(a, b, run, source, record))

    order = _order(links, positions, other_positions)
    affected = sorted({i for view in order.values() for i in view["indices"]})
    if affected:
        alerts.append(
            _alert(
                affected,
                "order",
                "Relative order differs across linked groups.",
                [],
                source=source,
                comparisons=order,
            )
        )

    def coverage(side, items):
        counts = Counter()
        for record in records:
            method = record["details"]["method"]
            refs = record["indices"] if side == 0 else record["details"]["other"]
            counts[method] += len(refs)
        return {
            "total": len(items),
            "geometry": counts["geometry"],
            "text": counts["text"],
            "ambiguous": counts["ambiguous_geometry"] + counts["ambiguous_text"],
            "unassigned": counts["unassigned"],
        }

    return {
        "primary": coverage(0, left),
        "other": coverage(1, other),
        "order": order,
        "equal_groups": sum(r.get("equal") is True for r in records),
        "unknown_groups": sum("equal" in r and r["equal"] is None for r in records),
        "different_groups": sum(r.get("equal") is False for r in records),
        "records": records,
    }


def _provenance(page):
    engine = page["engine"]
    names = {
        "det": "PP-OCRv6_det_small.onnx",
        "rec": "ch_PP-OCRv5_rec_server.onnx"
        if engine["variant"] == "v6-server"
        else "PP-OCRv6_rec_small.onnx",
    }
    stages = {}
    for stage, name in names.items():
        stages[stage] = {
            "model": name,
            "family": "PP-OCRv5" if "v5" in name else "PP-OCRv6",
            "configured_sha256": _SHA[name],
            "observed_sha256": engine["weights_sha256"][stage],
        }
    return dict(family="PP-OCR", engine=engine, cache_sha256=page["cache_sha256"], **stages)


def _correlation(first, second):
    result = {"independent_votes": False}
    for stage in ("det", "rec"):
        a, b = first[stage], second[stage]
        x, y = a["observed_sha256"], b["observed_sha256"]
        result[stage] = {
            "same_family": a["family"] == b["family"],
            "same_configured_weights": a["configured_sha256"] == b["configured_sha256"],
            "same_observed_weights": x == y if x and y else None,
        }
    return result


def compare(primary, server, glm, *, glm_cache_sha256=None):
    """Return the alert sidecar and a private alignment ledger for a single page."""
    digest = primary["image"]["sha256"]
    if (
        not digest
        or digest != server["image"]["sha256"]
        or digest != glm.get("sha256")
        or primary["page_id"] != server["page_id"]
        or primary["run_id"] == server["run_id"]
        or "glm" in (primary["run_id"], server["run_id"])
        or primary["engine"]["variant"] not in ("v6", "v6-small")
        or server["engine"]["variant"] != "v6-server"
        or glm.get("model") != "glm"
        or not isinstance(glm.get("text"), str)
        or glm.get("complete", True) is not True
    ):
        raise ValueError("Incompatible evidence")
    for page in (primary, server):
        if any(b["index"] != i for i, b in enumerate(page["boxes"])):
            raise ValueError("Expected original box indices")
    run, peer = primary["run_id"], server["run_id"]
    identity = {"page_id": primary["page_id"], "run_id": run, "image_sha256": digest}
    positions, peer_positions = _positions(primary), _positions(server)
    first, second = _provenance(primary), _provenance(server)
    transcript = list(_lines(glm["text"]))
    alerts = list(_duplicates(_items(primary), run, True))
    comparisons = {}
    for name, items, layout in ((peer, _items(server), peer_positions), ("glm", transcript, None)):
        alerts.extend(_duplicates(items, name, False))
        comparisons[name] = _compare(primary, items, name, positions, layout, alerts)
    if glm.get("truncated"):
        alerts.append(_alert([], "truncated", "Transcript truncated.", [], source="glm"))
    report = dict(
        **identity,
        image=primary["image"],
        positions={run: positions, peer: peer_positions},
        sources={
            run: first,
            peer: second,
            "glm": {
                "family": "GLM",
                "model": glm["model"],
                "device": glm.get("device"),
                "ms": glm.get("ms"),
                "cache_sha256": glm_cache_sha256,
                "truncated": glm.get("truncated"),
                "weights_sha256": glm.get("weights_sha256"),
                "det": None,
                "rec": None,
            },
        },
        correlation=_correlation(first, second),
        comparisons=comparisons,
    )
    return dict(schema="filex.chino.alerts.v1", **identity, alerts=alerts), report


def _load(path, image):
    data = path.read_bytes()
    row = json.loads(data, object_pairs_hook=_unique_keys)
    if (
        not isinstance(row, dict)
        or path.stem != image.stem
        or row.get("sample", path.stem) != path.stem
    ):
        raise ValueError("Sample mismatch")
    return row, hashlib.sha256(data).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("small", "server", "glm", "image"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--document-id", required=True)
    parser.add_argument("--page", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        pages = []
        for path, run in ((args.small, "v6-small"), (args.server, "v6-server")):
            row, digest = _load(path, args.image)
            pages.append(
                adapt(
                    row,
                    document_id=args.document_id,
                    page=args.page,
                    run_id=run,
                    image=args.image,
                    cache_sha256=digest,
                )
            )
        glm, digest = _load(args.glm, args.image)
        sidecar, report = compare(*pages, glm, glm_cache_sha256=digest)
        folder = _save(
            {
                name: json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2).encode()
                for name, obj in (("alerts.json", sidecar), ("alignment.json", report))
            }
        )
        summary = {
            run: {k: v for k, v in comparison.items() if k != "records"}
            for run, comparison in report["comparisons"].items()
        }
        print(
            json.dumps(
                {
                    "folder": folder,
                    "comparisons": summary,
                    "alerts": Counter(a["kind"] for a in sidecar["alerts"]),
                }
            )
        )
        return 0
    except (OSError, ValueError, TypeError, OverflowError, RecursionError):
        print("Cannot verify or save local OCR alignment.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
