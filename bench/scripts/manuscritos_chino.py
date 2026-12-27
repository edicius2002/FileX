"""Verify two handwriting view families and replay private OCR evidence offline."""

import argparse
import hashlib
import io
import itertools
import json
import math
import re
import tempfile
from pathlib import Path

from bench.scripts.evidencia_chino import adapt

CACHE = Path(__file__).resolve().parents[2] / ".filex-cache"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def locate(page, crop):
    """Find one exact RGB subimage. A matching scanline alone is insufficient."""
    if page.mode != "RGB" or crop.mode != "RGB":
        raise ValueError("expected RGB pixels")
    width, height = crop.size
    row = crop.crop((0, height // 2, width, height // 2 + 1)).tobytes()
    pixels = crop.tobytes()
    match = None
    for angle in (0, 90, 180, 270):
        rotated = page.rotate(angle, expand=True)
        if rotated.width < width or rotated.height < height:
            continue
        raw = rotated.tobytes()
        offset = raw.find(row)
        while offset >= 0:
            y, x = divmod(offset // 3, rotated.width)
            y -= height // 2
            rect = (x, y, x + width, y + height)
            if (offset % 3 == 0 and y >= 0 and rect[2] <= rotated.width
                    and rect[3] <= rotated.height and rotated.crop(rect).tobytes() == pixels):
                if match is not None:
                    raise ValueError("ambiguous crop")
                match = angle, rect
            offset = raw.find(row, offset + 1)
    if match is None:
        raise ValueError("no exact crop")
    return match


def rectangle(rect, size):
    if (len(rect) != 4 or any(type(n) is not int for n in rect)
            or not 0 <= rect[0] < rect[2] <= size[0]
            or not 0 <= rect[1] < rect[3] <= size[1]):
        raise ValueError("invalid region")
    return tuple(rect)


def clipped(window, region):
    """Report lost margins of a review window, without inferring lost ink."""
    l, t, r, b = window
    x, y, u, v = region
    if x >= r or y >= b or u <= l or v <= t:
        raise ValueError("target outside view")
    cuts = {"left": x < l, "top": y < t, "right": u > r, "bottom": v > b}
    return [side for side, cut in cuts.items() if cut]


def family(spec, samples, mixed):
    """Use a common upright frame for the two orientations of each region."""
    from PIL import Image

    key = spec["sample"]
    if not re.fullmatch(r"[A-Za-z0-9-]+", key):
        raise ValueError("invalid sample ID")
    source = Path(spec["original"]).read_bytes()
    full = (samples / f"{key}.png").read_bytes()
    zh = (samples / f"{key}_ZH.png").read_bytes()
    original, page, crop = [Image.open(io.BytesIO(b)) for b in (source, full, zh)]
    if page.format != "PNG" or crop.format != "PNG":
        raise ValueError("expected PNG samples")
    if (any(im.getexif().get(274, 1) != 1 for im in (original, page, crop)) or original.mode != "RGB"
            or original.size != page.size or original.tobytes() != page.tobytes()):
        raise ValueError("original and sample differ")
    rotation, bounds = locate(page, crop)
    if rotation != (90 if mixed else 0):
        raise ValueError("unexpected crop orientation")
    upright = page.rotate(rotation, expand=True)
    frame = (0, 0, *upright.size)
    slots = {}
    previous = math.inf
    for index, (box, edges) in enumerate(zip(spec["columns"], spec["edges"], strict=True)):
        rect = rectangle(box, upright.size)
        if rect[0] + rect[2] >= previous or not set(edges) <= {"top", "bottom", "left", "right"}:
            raise ValueError("invalid column order or edge")
        previous = rect[0] + rect[2]
        slots[f"C{index + 1}"] = rect
    if not slots:
        raise ValueError("missing columns")
    extra = "latin" if mixed else "tab"
    slots[extra] = rectangle(spec[extra], upright.size)
    views = {}

    def add(name, rect, angle, targets, data=None):
        if data is None:
            image = upright.crop(rect).rotate(angle - rotation, expand=True)
            encoded = io.BytesIO()
            image.save(encoded, format="PNG")
            data = encoded.getvalue()
        cuts = {label: clipped(rect, slots[label]) for label in targets}
        views[name] = dict(sha256=digest(data), rect=rect, ccw=angle, data=data, clipped=cuts,
                           to_upright=rotation - angle, sample=key, targets=targets)

    columns = list(slots)[:-1]
    add(key, frame, 0, list(slots), full)
    add(key + "_ZH", bounds, rotation, columns, zh)
    if mixed:
        add(key + "_90", frame, 90, list(slots))
        add(key + "_ZH0", bounds, 0, columns)
        for angle in (0, 90):
            add(f"{key}_latin{angle}", slots[extra], angle, [extra])
    else:
        for label, rect in slots.items():
            add(key + "_" + label, rect, 0, [label])
    return dict(source_sha256=digest(source), upright_ccw=rotation, slots=slots,
                cut_risk=spec["edges"], dpi=page.info.get("dpi")), views


def project(point, view):
    """Map pixel-boundary coordinates to the upright page without rounding."""
    x, y = point
    left, top, _, bottom = view["rect"]
    if view["to_upright"] == 90:
        return left + y, bottom - x
    return left + x, top + y


def assign(boxes, view, slots):
    """Report ambiguous and unassigned indices separately. Keep every literal."""
    groups = {key: [] for key in slots}
    groups.update(ambiguous=[], outside=[])
    candidates = {}
    for box in boxes:
        points = [project(p, view) for p in box["polygon"]]
        x, y = (sum(axis) / len(axis) for axis in zip(*points))
        hits = [k for k, (left, top, right, bottom) in slots.items()
                if left <= x < right and top <= y < bottom]
        if len(hits) > 1:
            candidates[box["index"]] = hits
        label = "outside" if not hits else hits[0] if len(hits) == 1 else "ambiguous"
        groups[label].append((y, box["index"]))
    groups = {k: [i for _, i in sorted(values)] for k, values in groups.items()}
    possible = {key for hits in candidates.values() for key in hits}
    covered = [key for key in view["targets"] if groups[key]]
    missed = [key for key in view["targets"] if not groups[key] and key not in possible]
    return dict(groups=groups, candidates=candidates, covered=covered, missed=missed)


def stats(text):
    """Count surplus exact lines and the longest consecutive run of one line."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    longest = max((len(list(run)) for _, run in itertools.groupby(lines)), default=0)
    return dict(lines=len(lines), duplicates=len(lines) - len(set(lines)), longest=longest,
                nonspace=sum(not c.isspace() for c in text))


def audit(row, view, slots, fingerprint):
    if row["sha256"] != view["sha256"] or row.get("complete", True) is not True:
        raise ValueError("stale or incomplete result")
    if not isinstance(row.get("text"), str) or type(row.get("truncated")) not in (bool, type(None)):
        raise ValueError("invalid reading")
    ms = row.get("ms")
    if ms is not None and (type(ms) not in (float, int) or not math.isfinite(ms) or ms < 0):
        raise ValueError("invalid elapsed time")
    result = dict(cache_sha256=fingerprint, sample=row["sample"], sha256=row["sha256"],
                  ms=row.get("ms"), truncated=row.get("truncated"), **stats(row["text"]),
                  literal=row["text"], groups=None, boxes=None, order=None, covered=None, missed=None)
    result["metadata"] = {k: row.get(k) for k in (
        "includes_load", "load", "peak_mib", "tokens", "limit", "decoder_runs", "eos",
        "threads", "rapidocr", "onnxruntime", "transformers", "torch", "version",
        "weights", "weights_sha256", "script_sha256", "size")}
    if "variant" in row:
        if row["variant"] != "v6-small" or not isinstance(row.get("boxes"), list):
            raise ValueError("expected v6-small detections")
        page = adapt(row, document_id=view["sample"], page=1, run_id=fingerprint)
        if any(box["polygon"] is None for box in page["boxes"]):
            raise ValueError("missing polygon")
        result.update(model=row["variant"], device=row["provider"], boxes=page["boxes"],
                      order=page["order"], legacy=page["legacy_vertical"],
                      **assign(page["boxes"], view, slots))
    elif row.get("boxes") is not None or row.get("scores") is not None:
        raise ValueError("unsupported spatial result")
    else:
        result.update(model=row["model"], device=row["device"])
    return result


def compare(first, second):
    """Compare only shared column literals in top-to-bottom order."""
    def literal(run, key):
        return "".join(run["boxes"][i]["literal"] for i in run["groups"][key])

    shared = [k for k in first["covered"] if k.startswith("C") and k in second["covered"]]
    equal, reversed_only, changed = [], [], []
    for key in shared:
        a, b = literal(first, key), literal(second, key)
        if a == b:
            equal.append(key)
        elif a == b[::-1]:
            reversed_only.append(key)
        else:
            changed.append(key)
    return dict(equal=equal, reversed_only=reversed_only, changed=changed)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--layout", required=True, type=Path)
    parser.add_argument("--samples", required=True, type=Path)
    parser.add_argument("--export", action="store_true", help="save derived PNGs for local inference")
    parser.add_argument("rows", nargs="*", type=Path)
    args = parser.parse_args(argv)
    layout = json.loads(args.layout.read_bytes())
    views, families, runs = {}, {}, []
    for kind in ("mixed", "fragment"):
        spec = layout[kind]
        if spec["sample"].casefold() in {key.casefold() for key in families}:
            raise ValueError("duplicate sample")
        families[spec["sample"]], images = family(spec, args.samples, kind == "mixed")
        views.update(images)
    seen = set()
    for path in args.rows:
        data = path.read_bytes()
        row = json.loads(data)
        view = views[row["sample"]]
        run = audit(row, view, families[view["sample"]]["slots"], digest(data))
        if run["cache_sha256"] in seen:
            raise ValueError("duplicate result")
        seen.add(run["cache_sha256"])
        runs.append(run)
    CACHE.mkdir(mode=0o700, exist_ok=True)
    if CACHE.resolve(strict=True) != CACHE:
        raise ValueError("redirected cache")
    out = Path(tempfile.mkdtemp(prefix="handwriting-", dir=CACHE))
    for name, view in views.items():
        data = view.pop("data")
        if args.export:
            (out / f"{name}.png").write_bytes(data)
    pairs = []
    for i, j in itertools.combinations(range(len(runs)), 2):
        a, b = runs[i], runs[j]
        if a["covered"] is None or b["covered"] is None:
            continue
        left, right = views[a["sample"]], views[b["sample"]]
        if left["sample"] == right["sample"] and left["rect"] == right["rect"]:
            pairs.append(dict(runs=[i, j], **compare(a, b)))
    report = dict(families=families, views=views, runs=runs, column_pairs=pairs)
    (out / "report.json").write_text(json.dumps(report, allow_nan=False, indent=2), encoding="utf-8")
    print(out.name)


if __name__ == "__main__":
    main()
