"""Local review hints for replayed Chinese OCR pages. Never change the readings."""

from bisect import bisect_right
from collections import defaultdict
import re

from .consenso_chino import comparar


# Keep offset maps small even for native PDF text. The consensus helper also
# limits the alignment itself on long or repetitive inputs.
_MAX_CHARS = 65_536
_IMPORTE = re.compile(r"[捐¥￥]|[\d零〇一壹二貳贰兩两三叁參四肆五伍六陸陆七柒八捌九玖十拾廿卅卌百佰千仟万萬億亿][元圓圆]")


def _large(page):
    return sum(len(b["literal"]) + 1 for b in page["boxes"]) > _MAX_CHARS


def _compact(box):
    return "".join(box["literal"].split())


def _polygons(page):
    """Use exact, unique locations only. Two PP readers can share a detector."""
    result = {}
    for box in page["boxes"]:
        if not box["polygon"]:
            return None
        key = tuple(map(tuple, box["polygon"]))
        if key in result:
            return None
        result[key] = box["index"]
    return result


def _compare_locations(page, other, left, right):
    a, b = page["boxes"], other["boxes"]
    shared = left.keys() & right.keys()
    pairs = {left[k]: right[k] for k in shared}
    changed, missing = [], []
    for i, j in pairs.items():
        text, alt = _compact(a[i]), _compact(b[j])
        if text == alt:
            continue
        changed.append(i)
        # Extra characters without substitutions are worth checking, even when
        # both readers picked the exact same rectangle. Scan each string once.
        chars = iter(alt)
        if len(text) < len(alt) and all(c in chars for c in text):
            missing.append(i)
    if changed:
        yield sorted(changed), "Los lectores discrepan en el texto de estas zonas."
    if missing:
        yield sorted(missing), "Posible omisión. El segundo lector reconoció más caracteres."
    if len(left) > len(shared):
        yield sorted(left[k] for k in left.keys() - shared), (
            "Solo el lector principal detectó estas zonas. Comprueba la segmentación.")
    if len(right) > len(shared):
        yield [], "Posible omisión. El segundo lector detectó zonas adicionales."
    matched = set(pairs.values())
    if ([pairs[i] for i in page["order"] if i in pairs]
            != [j for j in other["order"] if j in matched]):
        yield [], "Los lectores proponen distinto orden para las mismas zonas."


def _compare_text(page, other):
    """Map half-open text differences back to original, not display, indices."""
    lines = [page["boxes"][i]["literal"] for i in page["order"]]
    alt = "\n".join(other["boxes"][j]["literal"] for j in other["order"])
    text = "\n".join(lines)
    starts, offset = [], 0
    for line in lines:
        starts.append(offset)
        offset += len(line) + 1
    changed, omission = set(), False
    for span in comparar(text, {"pp": alt}):
        start, end = span["inicio"], span["fin"]
        if start == end:
            omission = True
        else:
            lo, hi = bisect_right(starts, start) - 1, bisect_right(starts, end - 1)
            changed.update(page["order"][lo:hi])
    if changed:
        yield sorted(changed), "Los lectores difieren en texto, segmentación u orden."
    if omission:
        yield [], "Posible omisión. El segundo lector encontró texto adicional."


def _compare(page, other):
    if (page["page_id"] != other["page_id"]
            or page["source_sha256"] != other["source_sha256"]
            or page["image"]["sha256"] != other["image"]["sha256"]
            or not (page["source_sha256"] or page["image"]["sha256"])):
        raise ValueError("Las lecturas deben corresponder a la misma página e imagen.")
    if _large(page) or _large(other):
        yield [], "Cotejo omitido por la longitud de la página. Revisa ambas lecturas."
        return
    left, right = _polygons(page), _polygons(other)
    if left is not None and right is not None and (
            left.keys() <= right.keys() or right.keys() <= left.keys()):
        yield from _compare_locations(page, other, left, right)
    else:
        yield from _compare_text(page, other)


def alertas(page, alternativa=None, *, perfil=None):
    """Return (original box indices, warning) groups. [] denotes a page warning.

    Call after verifying each document with ocr_documental.render. Scores are
    uncalibrated line scores. Neither matches nor repeated text decide accuracy.
    """
    result = list(_compare(page, alternativa)) if alternativa is not None else []
    boxes = page["boxes"]
    layout = page["layout"]
    if not boxes:
        result.append(([], "Página sin detecciones. Comprueba si contiene texto."))
    elif page["image"]["sha256"] is None:
        result.append(([], "Texto nativo del PDF. Comprueba el orden y la cobertura."))
    elif layout["profile"] == "mixed":
        result.append(([], "Diseño mixto. Comprueba el orden de lectura entre zonas."))
    elif layout["profile"] == "abstain":
        result.append(([], "Orientación incierta. Comprueba el orden de lectura."))
    if layout["reverse"]:
        result.append((layout["reverse"].copy(), "Comprueba el sentido de lectura del título."))
    if perfil == "chino_manuscrito":
        result.append(([], "Lector de impresos. Revisa manualmente el texto manuscrito."))
    if perfil == "chino_registros" or layout["profile"] == "table":
        result.append(([], "Comprueba que cada nombre e importe pertenezcan a la misma entrada."))
    if _large(page):
        result.append(([], "Página extensa. Revisa manualmente las líneas y posibles duplicados."))
        return result

    groups = defaultdict(list)
    seen, repeats = {}, set()
    for box in boxes:
        i, score = box["index"], box["confidence"]
        text = _compact(box)
        if not text:
            groups["Zona sin texto reconocido. Comprueba si hay una omisión."].append(i)
            continue
        if text in seen:
            repeats.update((seen[text], i))
        else:
            seen[text] = i
        if score is not None and score < 0.70:
            groups["Puntuación de línea inferior a 0,70. Revisa los caracteres."].append(i)
        if "式拾" in text:
            groups["Posible decena ambigua. Verifica el importe en la imagen."].append(i)
        elif _IMPORTE.search(text) or (perfil == "chino_registros" and any(map(str.isdecimal, text))):
            groups["Comprueba las cifras y su asociación con el registro."].append(i)
    if repeats:
        result.append((sorted(repeats), "Texto repetido. Comprueba si las repeticiones son intencionales."))
    result.extend((ids, message) for message, ids in groups.items())
    return result
