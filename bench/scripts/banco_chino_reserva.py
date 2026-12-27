"""Build a private OCR review bank or score a visually reviewed page on CPU."""

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from urllib.parse import unquote


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(condition):
    if not condition:
        raise ValueError("Invalid evidence or review contract")


def local(root, name):
    path = (root / name).resolve(strict=True)
    require(path.is_relative_to(root))
    return path


def key(doc, page):
    require(re.fullmatch("[DR][0-9]+", doc) and type(page) is int and page > 0)
    return f"{doc}_{page:04d}"


def unique(rows, field):
    result = {}
    for row in rows:
        value = row[field]
        require(value and value not in result)
        result[value] = row
    return result


def catalog(paths):
    """Join the frozen cut to the closing CSV and the current local indexes."""

    def table(name):
        with paths[name].open(encoding="utf-8-sig", newline="") as stream:
            return list(csv.DictReader(stream))

    docs = unique(table("sources"), "id")
    cut = json.loads(paths["cut"].read_bytes())
    closed = unique(table("closing"), "stem")
    frozen = unique(cut["paginas"], "stem")
    require(frozen.keys() == closed.keys() and len(closed) == cut["total"])
    require(
        fingerprint(paths["sources"]) == cut["fuentes_sha256"][paths["sources"].name]
    )
    js = paths["index"].read_text(encoding="utf-8-sig").strip().rstrip(";")
    require(js.startswith("actualizar(") and js.endswith(")"))
    _, rows = json.loads("[" + js[len("actualizar(") : -1] + "]")
    pages = {}
    rotations = 0
    for row in rows:
        stem, doc, page, rotation, path = row[:5]
        source = docs[doc]
        require(path == source["original"] and page <= int(source["paginas_o_imagen"]))
        if rotation:
            rotations += 1
            continue
        require(stem == key(doc, page) and stem not in pages)
        if row[15] != "ok":
            continue
        agreement = row[8]
        item = {
            "stem": stem,
            "doc": doc,
            "page": page,
            "file": path,
            "source": source["sha256"],
            "size": int(source["bytes"]),
            "agreement": agreement,
            "language_hint": row[14],
            "min_reader_length": min(row[6:8]),
            "origin": "outside_cut",
            "text_hash": None,
        }
        if stem in closed:
            c, p = closed[stem], frozen[stem]
            require(
                c["documento"] == p["id"] == doc
                and int(c["pagina"]) == p["pagina"] == page
            )
            require(
                (p["ruta"], p["sha256"], p["bytes"])
                == (path, item["source"], item["size"])
            )
            require(p["acuerdo"] == agreement and 0 <= agreement < 5)
            txt = local(paths["readings"], stem + ".txt").read_bytes()
            require(digest(txt) == c["sha256_txt"])
            item.update(origin="low_agreement", text_hash=c["sha256_txt"])
        pages[stem] = item
    require(closed.keys() <= pages.keys())
    return pages, {
        "closed": len(closed),
        "rotations_skipped": rotations,
        "frozen_indexes": cut["fuentes_sha256"],
    }


def linked_pages(root, reports, pages):
    """Resolve local review links without executing scripts or reading OCR as labels."""
    by_file = {Path(p["file"]).as_posix(): p["doc"] for p in pages.values()}
    linked = set()
    for report in reports:
        for link in re.findall(
            r"\]\(([^)]+)\)", report.read_text(encoding="utf-8-sig")
        ):
            target, _, fragment = unquote(link).partition("#")
            if Path(target).suffix.lower() not in {".pdf", ".webp", ".png", ".jpg"}:
                continue
            path = local(root, report.parent / target)
            doc = by_file.get(path.relative_to(root).as_posix())
            if doc:
                page = int(fragment.removeprefix("page=")) if fragment else 1
                linked.add(key(doc, page))
            elif path.stem in pages:
                linked.add(path.stem)
    require(linked <= pages.keys())
    return linked


def raster(path, page):
    from PIL import Image, ImageOps

    if path.suffix.lower() == ".pdf":
        import pypdfium2 as pdf

        with pdf.PdfDocument(path) as document:
            sheet = document[page - 1]
            scale = min(200 / 72, 3400 / max(sheet.get_size()))
            bitmap = sheet.render(scale=scale)
            image = bitmap.to_pil().convert("RGB")
            return image, scale * 72
    require(page == 1)
    with Image.open(path) as raw:
        rgba = ImageOps.exif_transpose(raw).convert("RGBA")
        image = Image.new("RGB", rgba.size, "white")
        image.paste(rgba, mask=rgba.getchannel("A"))
        return image, None


def inspect_image(image):
    """Hash RGB pixels with dimensions. Screen quarter turns and scaled copies."""
    pixels = digest(str(image.size).encode() + image.tobytes())
    thumb = image.convert("L").resize((16, 16))
    signatures = []
    for angle in (0, 90, 180, 270):
        values = thumb.rotate(angle).tobytes()
        mean = sum(values) / len(values)
        signatures.append(int("".join("1" if v > mean else "0" for v in values), 2))
    return {"pixels": pixels, "dimensions": image.size, "signatures": signatures}


def duplicate(item, seen):
    for earlier in seen:
        if (earlier["source"], earlier["page"]) == (item["source"], item["page"]):
            return "source_page"
        if earlier["pixels"] == item["pixels"]:
            return "pixels"
        if any(
            (earlier["signatures"][0] ^ s).bit_count() <= 4 for s in item["signatures"]
        ):
            return "similar"
    return None


def matches(item, pool, readings):
    if item["doc"] not in pool["documents"] or item["origin"] != pool["origin"]:
        return False
    if item["origin"] == "outside_cut":
        if item["agreement"] is None or item["agreement"] < pool.get(
            "min_agreement", 5
        ):
            return False
        if item["min_reader_length"] < pool.get("min_length", 0):
            return False
    if "marker" in pool:
        literal = local(readings, item["stem"] + ".txt").read_bytes()
        require(digest(literal) == item["text_hash"])
        hits = sum(c in pool["marker"] for c in literal.decode("utf-8"))
        return pool["min_hits"] <= hits <= pool["max_hits"]
    return True


def select(pages, plan, linked, readings, inspect):
    """Keep controls first, then sample each stratum by deterministic hash rank."""
    controls = plan["controls"]
    forbidden = set(controls) | linked | set(plan["exclude"])
    require(
        forbidden <= pages.keys()
        and set(plan["required_links"]) <= linked & controls.keys()
    )
    groups = plan["families"]
    families = {}
    for p in pages.values():
        group = groups.get(p["doc"], p["source"])
        require(group == families.setdefault(p["source"], group))
    known = {families[pages[k]["source"]] for k in forbidden}
    seen, bank, skipped = [], [], Counter()

    def add(item, split, stratum):
        candidate = {**item, **inspect(item), "family": families[item["source"]]}
        reason = duplicate(candidate, seen)
        if reason:
            require(split != "control")
            skipped[reason] += 1
            return False
        seen.append(candidate)
        if split != "excluded":
            bank.append(dict(candidate, split=split, stratum=stratum))
        return True

    for stem, stratum in sorted(controls.items()):
        add(pages[stem], "control", stratum)
    for stem in sorted(forbidden - controls.keys()):
        add(pages[stem], "excluded", None)
    for pool in plan["pools"]:
        require(pool["count"] > 0 and pool["per_family"] > 0)

        def rank(p):
            return digest(f"{plan['seed']}/{p['source']}/{p['page']}".encode()), p[
                "doc"
            ]

        candidates = [
            p
            for k, p in pages.items()
            if k not in forbidden and matches(p, pool, readings)
        ]
        counts = Counter()
        for p in sorted(candidates, key=rank):
            family = families[p["source"]]
            if counts[family] >= pool["per_family"]:
                continue
            split = "page_holdout" if family in known else "source_holdout"
            require(split == pool["split"])
            if add(p, split, pool["stratum"]):
                counts[family] += 1
            if counts.total() == pool["count"]:
                break
        require(counts.total() == pool["count"])
    return bank, {"skipped": skipped, "blocked": len(forbidden), "linked": len(linked)}


def template(item):
    return {
        "pixels": item["pixels"],
        "status": "pending",
        "provenance": None,
        "reviewer": None,
        "printed_page": None,
        "profile": None,
        "regions": [],
        "exclusions": [],
    }


def build(plan):
    import PIL
    import pypdfium2 as pdf

    root = Path(plan["root"]).resolve(strict=True)
    paths = {k: local(root, v) for k, v in plan["inputs"].items()}
    snapshots = {k: fingerprint(v) for k, v in paths.items() if v.is_file()}
    pages, audit = catalog(paths)
    linked = linked_pages(root, [paths[k] for k in plan["reports"]], pages)
    verified = set()

    def inspect(item):
        source = local(root, item["file"])
        if source not in verified:
            require(
                source.stat().st_size == item["size"]
                and fingerprint(source) == item["source"]
            )
            verified.add(source)
        image, dpi = raster(source, item["page"])
        return dict(inspect_image(image), dpi=dpi)

    bank, checks = select(pages, plan, linked, paths["readings"], inspect)
    require(30 <= len(bank) <= 50)
    return {
        "version": 1,
        "inputs": snapshots,
        "audit": {**audit, **checks},
        "renderer": [str(pdf.PYPDFIUM_INFO), str(pdf.PDFIUM_INFO), PIL.__version__],
        "pages": bank,
    }


def render(plan_path, manifest, pixels, out):
    """Export only verified pixels under an opaque name for the visual reviewer."""
    raw = plan_path.read_bytes()
    require(digest(raw) == manifest["plan_sha256"])
    item = unique(manifest["pages"], "pixels")[pixels]
    root = Path(json.loads(raw)["root"]).resolve(strict=True)
    source = local(root, item["file"])
    require(fingerprint(source) == item["source"])
    image, _ = raster(source, item["page"])
    require(inspect_image(image)["pixels"] == pixels)
    image.info.clear()
    with (out / (pixels + ".png")).open("xb") as stream:
        image.save(stream, format="PNG")


def edits(a, b):
    """Literal code-point Levenshtein distance, with no OCR normalization."""
    previous = list(range(len(b) + 1))
    for i, char in enumerate(a, 1):
        row = [i]
        for j, other in enumerate(b, 1):
            row.append(
                min(row[-1] + 1, previous[j] + 1, previous[j - 1] + (char != other))
            )
        previous = row
    return previous[-1]


def score(review, prediction):
    """Return numerator/denominator pairs. Empty denominators mean unavailable."""
    require(review["pixels"] and review["pixels"] == prediction["pixels"])
    require(
        review["status"] == "verified" and review["provenance"] == "independent_visual"
    )
    require(isinstance(review["reviewer"], str) and review["reviewer"].strip())
    require(
        review["profile"] in {"horizontal", "non_chinese", "vertical", "mixed", None}
    )
    require(prediction["profile"] in {"horizontal", "vertical", "mixed", "abstain"})
    regions = unique(review["regions"], "id")
    expected = unique([u for r in regions.values() for u in r["units"]], "id")
    actual = prediction["units"]
    observed = {}
    for u in actual:
        require(
            isinstance(u["id"], str)
            and u["id"]
            and isinstance(u["text"], str)
            and u["text"]
        )
        observed.setdefault(u["id"], u)
    hits = expected.keys() & observed.keys()
    negative = review["profile"] in {"horizontal", "non_chinese"}
    totals = {
        "coverage": [len(hits), len(expected)],
        "omitted": [len(expected) - len(hits), len(expected)],
        "duplicates": [len(actual) - len(observed), len(actual)],
        "spurious": [len(observed.keys() - expected.keys()), len(actual)],
        "abstention": [int(prediction["profile"] == "abstain"), 1],
        "false_vertical": [
            int(negative and prediction["profile"] in {"vertical", "mixed"}),
            int(negative),
        ],
        "name": [0, 0],
        "amount": [0, 0],
        "association": [0, 0],
        "positions": [0, 0],
        "inversions": [0, 0],
        "comparable_pairs": [0, 0],
    }
    cer = {}
    for region in regions.values():
        errors = characters = 0
        ids = []
        for unit in region["units"]:
            uid = unit["id"]
            require(isinstance(uid, str))
            ids.append(uid)
            candidate = observed.get(uid, {})
            for field in ("text", "name", "amount"):
                if field not in unit and field != "text":
                    continue
                value = unit[field]
                if value is None:
                    require(
                        unit["excluded"][field] in {"illegible", "uncertain", "cut"}
                    )
                    continue
                require(isinstance(value, str) and value)
                if field == "text":
                    errors += edits(value, candidate.get(field, ""))
                    characters += len(value)
                else:
                    totals[field][1] += 1
                    totals[field][0] += int(candidate.get(field) == value)
            if unit.get("name") and unit.get("amount"):
                totals["association"][1] += 1
                totals["association"][0] += int(
                    candidate.get("name") == unit["name"]
                    and candidate.get("amount") == unit["amount"]
                    and candidate.get("owner") == uid
                )
        cer[region["id"]] = [errors, characters]
        require(type(region["ordered"]) is bool)
        if region["ordered"]:
            ranks = {uid: i for i, uid in enumerate(ids)}
            sequence = [ranks[uid] for uid in observed if uid in ranks]
            totals["positions"][0] += sum(i == v for i, v in enumerate(sequence))
            totals["positions"][1] += len(ids)
            pairs = len(sequence) * (len(sequence) - 1) // 2
            totals["inversions"][0] += sum(a > b for a, b in combinations(sequence, 2))
            totals["inversions"][1] += pairs
            totals["comparable_pairs"][0] += pairs
            totals["comparable_pairs"][1] += len(ids) * (len(ids) - 1) // 2
    return {"cer": cer, "metrics": totals}


def save(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")


def private(name):
    cache = (Path.cwd() / ".filex-cache").resolve()
    path = Path(name).resolve()
    require(cache.is_relative_to(Path.cwd()) and cache in path.parents)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("build")
    make.add_argument("plan")
    make.add_argument("out")
    export = commands.add_parser("render")
    export.add_argument("plan")
    export.add_argument("out")
    export.add_argument("pixels")
    evaluate = commands.add_parser("score")
    evaluate.add_argument("review")
    evaluate.add_argument("prediction")
    evaluate.add_argument("out")
    args = parser.parse_args()
    out = private(args.out)
    if args.command == "render":
        render(
            private(args.plan),
            json.loads((out / "manifest.json").read_bytes()),
            args.pixels,
            out,
        )
        return
    if args.command == "score":
        result = score(
            json.loads(private(args.review).read_bytes()),
            json.loads(private(args.prediction).read_bytes()),
        )
        save(out, result)
        return
    raw = private(args.plan).read_bytes()
    manifest = build(json.loads(raw))
    manifest.update(plan_sha256=digest(raw), script_sha256=fingerprint(Path(__file__)))
    out.mkdir()
    save(out / "manifest.json", manifest)
    for item in manifest["pages"]:
        save(out / (item["pixels"] + ".json"), template(item))
    print(json.dumps(dict(Counter(p["split"] for p in manifest["pages"]))))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - do not leak paths or private data through the CLI
        sys.exit(
            "Bank operation failed. Check private inputs, provenance, quotas and output location."
        )
