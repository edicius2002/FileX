"""Build a self-contained review from a verified document and the exact OCR rasters."""

import base64
import hashlib
import json
from pathlib import Path

from . import evidencia_chino, ocr_documental
from .alertas_chino import alertas


MAX_IMAGES = 48 * 1024 * 1024
MAX_HTML = 96 * 1024 * 1024


def comprobar_tamano(paginas):
    if sum(p.imagen.stat().st_size for p in paginas if p.imagen) > MAX_IMAGES:
        raise ValueError("Las imágenes del visor superan 48 MiB. Reduce --paginas o --ppp.")


def _imagen(ruta, page):
    if ruta is None:
        if page["image"]["sha256"] is not None:
            raise ValueError("Falta la imagen de revisión.")
        return None
    data = ruta.read_bytes()
    if hashlib.sha256(data).hexdigest() != page["image"]["sha256"]:
        raise ValueError("La imagen de revisión difiere de la usada en el OCR.")
    mime = "png" if ruta.suffix.lower() == ".png" else "jpeg"
    return f"data:image/{mime};base64," + base64.b64encode(data).decode("ascii")


def _leer(data):
    doc = json.loads(data, object_pairs_hook=evidencia_chino._unique_keys)
    ocr_documental.render(doc)
    return doc


def crear(evidencia, paginas, contraste=None):
    """Embed only display fields. Keep editable state separate from the evidence."""
    comprobar_tamano(paginas)
    doc = _leer(evidencia)
    otras = _leer(contraste)["pages"] if contraste else [None] * len(paginas)
    vistas = []
    total = 0
    for page, original, otra in zip(doc["pages"], paginas, otras, strict=True):
        if original.numero != page["pdf_page"]:
            raise ValueError("El intervalo de revisión no corresponde a la lectura.")
        if original.imagen is None:
            otra = None
        avisos = alertas(page, otra, perfil=doc["profile"])
        total += len(avisos)
        vistas.append(dict(
            number=original.numero, image=_imagen(original.imagen, page),
            size=page["image"]["size_px"], engine=page["engine"]["variant"],
            layout=page["layout"]["profile"], view=page["view"], alerts=avisos,
            other=evidencia_chino.render(otra) if otra else None,
            otherEngine=otra["engine"]["variant"] if otra else None,
            order=page["order"], headings=page["layout"]["reverse"],
            lines=[b["literal"] for b in page["boxes"]],
            polygons=[b["polygon"] for b in page["boxes"]]))
    data = dict(id=doc["evidence_sha256"], profile=doc["profile"], pages=vistas)
    # Script data is parsed as raw text by HTML, including inside JSON strings.
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    template = Path(__file__).with_suffix(".html").read_text("utf-8")
    html = template.replace("<!--FILEX_DATA-->", payload.replace("<", r"\u003c")).encode()
    if len(html) > MAX_HTML:
        raise ValueError("El visor supera 96 MiB. Reduce --paginas o --ppp.")
    return html, total
