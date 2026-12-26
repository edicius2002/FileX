"""Selección cerrada de idiomas. Nunca se pasan códigos libres al motor."""

_IDIOMAS = {
    # FileX           Tesseract       EasyOCR
    "auto":          ("spa+eng",      "es+en"),
    "es":            ("spa",          "es"),
    "en":            ("eng",          "en"),
    "es+en":         ("spa+eng",      "es+en"),
    "zh-Hans":       ("chi_sim",      "ch_sim"),
    "zh-Hant":       ("chi_tra",      "ch_tra"),
    "zh-Hans+en":    ("chi_sim+eng",  "ch_sim+en"),
    "zh-Hant+en":    ("chi_tra+eng",  "ch_tra+en"),
}
IDIOMAS = tuple(_IDIOMAS)


def resolver(motor: str, idioma: str) -> str:
    """Devuelve la configuración efectiva, sin afirmar qué idioma se detectó."""
    if not isinstance(idioma, str) or idioma not in _IDIOMAS:
        raise ValueError("idioma OCR no admitido. Usa " + ", ".join(IDIOMAS))
    if motor in ("rapidocr", "paddleocr"):
        return "multilingüe"
    if motor == "tesseract":
        return _IDIOMAS[idioma][0]
    if motor == "easyocr":
        return _IDIOMAS[idioma][1]
    raise ValueError("motor OCR desconocido")
