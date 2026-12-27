"""Opt-in document layout. Keep private OCR evidence apart from job metadata."""

import hashlib
import json
from uuid import uuid4

from . import evidencia_chino as evidence
from . import ocr_chino_pp, ocr_pdf, orientacion_chino, sidecar

PERFILES = ("chino_moderno", "chino_historico", "chino_registros",
            "chino_manuscrito", "chino_mixto", "chino_auto")
SCHEMA = "filex.ocr-document/1"
MAX_JSON = 32 * 1024 * 1024
MAX_BOXES = 3000


def _hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def _check(condition):
    if not condition:
        raise ValueError("inconsistent OCR evidence")


def _row(result, motor, text):
    data = result["evidencia"]
    count = data["lines"]
    _check(type(count) is int and 0 <= count <= MAX_BOXES)
    _check(text.count("\n") + 1 == count or (not text and not count))
    _check(isinstance(data["boxes"], list) and len(data["boxes"]) == count)
    weights = {k: ocr_chino_pp._SHA[v] for k, v in ocr_chino_pp.pesos(motor).items()}
    _check(data["weights_sha256"] == weights)
    grid = data.get("grid")
    if grid is not None:
        _check(isinstance(grid, dict) and set(grid) == {"rows", "columns", "crossings"})
        _check(all(type(n) is int and n >= 0 for n in grid.values()))
    return dict(text=text, lines=count, boxes=data["boxes"], scores=data.get("scores"),
                variant=motor, weights_sha256=weights, provider=result["proveedor"],
                rapidocr=data["rapidocr"], opencv=data["opencv"], onnxruntime=result["version"],
                ms=result.get("ms"), threads=2), grid


def layout(record, profile, *, grid=None):
    """Select the TXT view of one live or cached page without changing its evidence."""
    _check(profile in PERFILES)
    plan = orientacion_chino.select_region(record, grid=grid)
    apply = (profile not in ("chino_moderno", "chino_manuscrito")
             and plan["profile"] == "vertical_rtl")
    order = plan["order"] if apply else list(range(len(record["boxes"])))
    return dict(record, layout=plan, order=order, view="columns" if apply else "original")


class Documento:
    """One immutable source and a fresh page set for each device attempt."""

    def __init__(self, source, profile, language, dpi):
        self.digest = _hash(source)
        self.profile = profile
        self.language = language
        self.dpi = dpi if source.suffix == ".pdf" else None
        self.restart()

    def restart(self):
        self.run = uuid4().hex
        self.pages = []
        self.size = 0

    def add(self, page, text, motor="txtwrite", result=None):
        _check("\x00" not in text and "\f" not in text and len(text.encode()) <= ocr_pdf.MAX_TEXTO)
        image = page.imagen
        if image is None:
            count = text.count("\n") + 1 if text else 0
            _check(count <= MAX_BOXES)
            row = dict(text=text, lines=count, variant=motor, provider="Ghostscript")
            grid = None
        else:
            row, grid = _row(result, motor, text)
            row["sha256"] = _hash(image)
        record = evidence.adapt(dict(row, pdf_sha256=self.digest), document_id=self.digest,
                                page=page.numero, run_id=self.run)
        _check(evidence.render(record, original=True) == text)
        record["engine"].update(device=result["dispositivo"] if result else "cpu",
                                language=result["idioma"] if result else None)
        if image is not None:
            size = list(sidecar.dimensiones(str(image)))
            _check(0 < min(size) and max(size) <= ocr_pdf.MAX_LADO)
            record["image"].update(verified=True, size_px=size,
                                   dpi=[self.dpi, self.dpi] if self.dpi else None)
            for box in record["boxes"]:
                _check(box["polygon"] is not None and
                       all(0 <= x <= size[0] and 0 <= y <= size[1] for x, y in box["polygon"]))
        record = layout(record, self.profile, grid=grid)
        self.size += len(_encode(record))
        _check(self.size <= MAX_JSON)
        self.pages.append(record)
        return evidence.render(record)

    def encode(self, pages, text):
        numbers = [page.numero for page in pages]
        _check(0 < len(numbers) <= ocr_pdf.MAX_PAGINAS)
        _check(numbers == list(range(numbers[0], numbers[0] + len(numbers))))
        _check(numbers == [record["pdf_page"] for record in self.pages])
        document = dict(schema=SCHEMA, source_sha256=self.digest, run_id=self.run,
                        profile=self.profile, requested_language=self.language,
                        txt_sha256=hashlib.sha256(text.encode()).hexdigest(), pages=self.pages)
        document["evidence_sha256"] = _fingerprint(document)
        encoded = _encode(document)
        _check(len(encoded) <= MAX_JSON)
        restored = json.loads(encoded, object_pairs_hook=evidence._unique_keys)
        _check(restored == document and render(restored) == text)
        return encoded


def _fingerprint(document):
    payload = {k: v for k, v in document.items() if k != "evidence_sha256"}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False,
                                     allow_nan=False, separators=(",", ":")).encode()).hexdigest()


def render(document, *, original=False):
    """Replay a document without loading models. Verify the selected TXT digest."""
    _check(document["schema"] == SCHEMA and document["profile"] in PERFILES)
    _check(_fingerprint(document) == document["evidence_sha256"])
    pages = document["pages"]
    _check(0 < len(pages) <= ocr_pdf.MAX_PAGINAS)
    source = document["source_sha256"]
    _check(evidence._digest(source) is not None)
    texts = []
    for number, page in enumerate(pages, pages[0]["pdf_page"]):
        _check(page["source_sha256"] == page["document_id"] == source)
        _check(page["run_id"] == document["run_id"] and page["pdf_page"] == number)
        _check(page["page_id"] == f"{source}:{number}")
        texts.append(evidence.render(page, original=original))
    text = "\n\f\n".join(texts)
    if not original:
        _check(hashlib.sha256(text.encode()).hexdigest() == document["txt_sha256"])
    return text
