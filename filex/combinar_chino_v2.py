"""Compose experimental page views, keeping original detector indices and decisions."""

from filex import evidencia_chino, ocr_documental
from filex.orden_chino_v2 import orden


def view(row, trial=None, *, columns=False):
    result = {
        k: row[k]
        for k in (
            "id",
            "sha256",
            "boxes",
            "lines",
            "text",
            "scores",
            "order",
            "profile",
            "reason",
            "ms",
        )
    }
    accepted = {}
    if trial is not None:
        if trial["id"] != row["id"] or trial["sha256"] != row["sha256"]:
            raise ValueError("Candidate is from another page")
        seen = set()
        for item in trial["groups"]:
            i = item["index"]
            if type(i) is not int or i in seen or not 0 <= i < len(row["pre"]["boxes"]):
                raise ValueError("Invalid crop index")
            seen.add(i)
            if item["take"]:
                if (
                    not item["text"].strip()
                    or "\n" in item["text"]
                    or not 0.5 <= item["score"] <= 1
                ):
                    raise ValueError("Invalid replacement")
                accepted[i] = item
    p = row["pre"]
    ids = [i for i, s in enumerate(p["status"]) if s == "kept" or i in accepted]
    if accepted:
        lines = [accepted[i]["text"] if i in accepted else p["texts"][i] for i in ids]
        raw = {
            "text": "\n".join(lines),
            "lines": len(ids),
            "boxes": [p["boxes"][i] for i in ids],
            "scores": [
                accepted[i]["score"] if i in accepted else p["scores"][i] for i in ids
            ],
        }
        record = evidencia_chino.adapt(
            raw, document_id="comparison", page=1, run_id="round2"
        )
        page = ocr_documental.layout(record, "chino_auto", grid=row.get("grid"))
        result.update(
            boxes=raw["boxes"],
            lines=raw["text"],
            scores=raw["scores"],
            order=page["order"],
            profile=page["layout"]["profile"],
            reason=page["layout"]["reason"],
            text=evidencia_chino.render(page),
        )
    proposed = orden(result) if columns else result["order"]
    if sorted(proposed) != list(range(len(ids))):
        raise ValueError("Invalid permutation")
    changed = proposed != result["order"]
    result.update(
        order=proposed,
        source_indices=ids,
        accepted=sorted(accepted),
        recovered=[i for i in accepted if p["status"][i] != "kept"],
        reordered=changed,
    )
    if changed:
        literals = result["lines"].split("\n")
        result["text"] = "\n".join(literals[i] for i in proposed)
    return result
