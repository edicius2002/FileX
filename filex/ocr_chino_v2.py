"""Resident Chinese V2 reader for the local, offline RapidOCR worker."""

import hashlib
from pathlib import Path
from types import SimpleNamespace

from . import capturar_chino_v2 as capture
from . import estabilizar_chino_v3 as stable
from . import evidencia_chino as evidence
from . import ocr_chino_pp as pp
from . import ocr_documental
from . import repasar_chino_v2 as retry
from .proteger_chino_v3 import proteger

MODOS = ("rapido", "medio", "libro", "libro-medio")
GIROS = ("0", "90", "180", "270", "auto")


def _input(path, engine):
    """Decode a staged raster locally in the exact frame of its file header."""
    from PIL import Image

    with Path(path).open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        with Image.open(stream, formats=("PNG", "JPEG")) as img:
            pixels = engine.load_img(img)
    return pixels, digest


def _small(raw, pre, digest, angle):
    """Compute reading order in corrected coordinates before reversing the rotation."""
    page = evidence.adapt(raw, document_id=digest, page=1, run_id="small")
    page = ocr_documental.layout(page, "chino_auto", grid=raw["grid"])
    kept = [i for i, state in enumerate(pre["status"]) if state == "kept"]
    if raw["boxes"] != [pre["boxes"][i] for i in kept] or raw["text"] != "\n".join(
        pre["texts"][i] for i in kept
    ):
        raise ValueError("Inconsistent Small crop indices")
    return {
        "id": digest,
        "sha256": digest,
        "pre": pre,
        "ms": 0,
        "rotation_clockwise": angle,
        "lines": raw["text"],
        "text": evidence.render(page),
        "order": page["order"],
        "scores": raw["scores"] or [],
        "boxes": raw["boxes"],
        "grid": raw["grid"],
        "profile": page["layout"]["profile"],
        "reason": page["layout"]["reason"],
    }


def _choose(engine, cache, source, digest, giro):
    import numpy as np

    best = None
    scores = {}
    for angle in (0, 90, 180, 270) if giro == "auto" else (int(giro),):
        cache.clear()
        rotated = np.ascontiguousarray(np.rot90(source, -(angle // 90)))
        try:
            raw = pp._evidencia(engine(rotated), "v6")
        except capture.NoDetection:
            scores[str(angle)] = None
            continue
        row = _small(raw, cache["pre"], digest, angle)
        score = stable.quality(row)
        scores[str(angle)] = score
        if best is None or score > best[0]:
            best = score, raw, row, cache["crops"]
    if best is None:
        # A blank raster still occupies its position in a multipage document.
        raw = pp._evidencia(
            SimpleNamespace(txts=(), scores=(), boxes=None, img=None), "v6"
        )
        pre = {
            "boxes": [],
            "scores": [],
            "texts": [],
            "status": [],
            "shapes": [],
            "threshold": engine.text_score,
            "natural": [],
            "classified_180": [],
        }
        best = 0, raw, _small(raw, pre, digest, int(next(iter(scores)))), []
    _, raw, row, crops = best
    row["input_hw"] = list(source.shape[:2])
    return raw, row, crops, scores


def _finish(raw, row, crops, scores, medium, provider, modo, giro):
    historical = modo in ("libro", "libro-medio")
    trial = None
    contrast = None
    if medium is not None:
        if not proteger(row):
            jobs, _ = retry.run_group([(row, crops)], medium, "selective")
            (trial,) = jobs
        contrast = {
            "weight_sha256": retry.MEDIUM_SHA256,
            "provider": provider,
            "groups": trial["groups"] if trial else [],
        }
    result = stable.propose(row, trial, columns=historical, historical=historical)
    book = result.get("book_view")
    small = dict(
        row["pre"], order=row["order"], profile=row["profile"], reason=row["reason"]
    )
    detail = {
        "modo": modo,
        "giro": giro,
        "rotation_clockwise": row["rotation_clockwise"],
        "rotation_scores": scores,
        "input_hw": row["input_hw"],
        "order": result["order"],
        "book_order": book["order"] if book else None,
        "book_reason": book["reason"] if book else None,
        "protected": result["protected"],
        "source_indices": result["source_indices"],
        "accepted": result["accepted"],
        "recovered": result["recovered"],
        "reordered": result["reordered"],
        "small": small,
        "medium": contrast,
    }
    # Top-level polygons are in the unrotated input frame for PDF and HTML.
    # Small's pre-filter polygons and the grid are in the corrected frame.
    boxes = result.get("source_boxes", result["boxes"])
    return dict(
        raw,
        text=result["lines"],
        lines=len(boxes),
        boxes=boxes,
        scores=result["scores"],
        v2=detail,
    ), result["text"]


def cargar(modo, giro, dispositivo):
    """Load one Small pipeline and, only for contrast modes, one Medium recognizer."""
    if giro is None:
        giro = "0"
    if modo not in MODOS or giro not in GIROS or dispositivo not in ("cpu", "cuda"):
        raise ValueError("Unsupported Chinese V2 configuration")
    engine, meta = pp._crear_lector("v6", dispositivo)
    cache = {}
    capture.attach(engine, cache, orient=True)
    medium = (
        retry.medium_engine(engine, dispositivo)
        if modo in ("medio", "libro-medio")
        else None
    )

    def leer(ruta, *, evidencia=False):
        try:
            source, digest = _input(ruta, engine)
            raw, row, crops, scores = _choose(engine, cache, source, digest, giro)
            data, text = _finish(
                raw, row, crops, scores, medium, meta["proveedor"], modo, giro
            )
            return data if evidencia else text
        finally:
            cache.clear()

    return leer, meta
