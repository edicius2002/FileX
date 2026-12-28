"""One optional, page-local second pass with pinned PP-OCRv6 Medium weights."""

import hashlib
import os
import time
from copy import deepcopy
from pathlib import Path

from .selectivo_chino_v2 import aceptar, seleccionar

MEDIUM_SHA256 = "eef444829dbbe18d7fea59a3f6eb75647518d2b3a9568d27c92e42940204894b"


def medium_engine(reader, device):
    from rapidocr import ModelType
    from rapidocr.ch_ppocr_rec import TextRecognizer

    cache = Path(__file__).resolve().parents[1] / ".filex-cache" / "ocr-chino"
    base = Path(os.environ.get("FILEX_MODELOS_CHINOS") or cache)
    path = base / "opciones-v2" / "PP-OCRv6_rec_medium.onnx"
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != MEDIUM_SHA256:
            raise ValueError("Unexpected PP-OCRv6 Medium model")
    cfg = deepcopy(reader.cfg.Rec)
    cfg.model_path = str(path)
    cfg.model_type = ModelType("medium")
    cfg.rec_batch_num = 6
    rec = TextRecognizer(cfg)
    session = rec.session.session
    expected = "CUDAExecutionProvider" if device == "cuda" else "CPUExecutionProvider"
    if session.get_providers()[:1] != [expected]:
        raise RuntimeError("Wrong execution provider for PP-OCRv6 Medium")
    session.disable_fallback()
    return rec


def infer(engine, images):
    if not images:
        return []
    from rapidocr.ch_ppocr_rec import TextRecInput

    r = engine(TextRecInput(img=images, return_word_box=False))
    if len(r.txts) != len(images):
        raise ValueError("Incomplete second pass")
    return list(zip(r.txts, map(float, r.scores), strict=True))


def run_group(group, engine, mode):
    """Keep page boundaries fixed so padding cannot depend on adjacent pages."""
    if mode != "selective" or len(group) != 1:
        raise ValueError("One page per recognition group")
    start = time.perf_counter()
    row, crops = group[0]
    p = row["pre"]
    indices = seleccionar(p["boxes"], p["texts"], p["scores"])
    results = infer(engine, [crops[i] for i in indices])
    groups = []
    for i, (text, score) in zip(indices, results, strict=True):
        score = round(score, 6)
        take = aceptar(p["texts"][i], p["scores"][i], text, score)
        groups.append({"index": i, "text": text, "score": score, "take": take})
    trial = {"id": row["id"], "sha256": row["sha256"], "groups": groups}
    return [trial], {
        "ms": round((time.perf_counter() - start) * 1000, 3),
        "n": len(indices),
    }
