"""Handwriting review gates and character metrics for prevalidated records."""

import itertools
import unicodedata
from collections import defaultdict

ROLES = ("A", "B", "adjudicacion")
DIFICIL = {"dudoso", "incompleto"}


def dictamen(r, par, opciones):
    uid = r["id"]
    if r["bloqueado"] == "1":
        return "bloqueado", False
    if any((k, uid) in opciones and (k, uid) not in par for k in ROLES):
        return "versiones_en_conflicto", False
    a, b, z = (par.get((rol, uid)) for rol in ROLES)
    if any(v and v["borrador"] for v in (a, b, z)):
        return "borrador", False
    if not a or not b:
        return "falta_doble_lectura", False
    dif = (a["estado"], a["literal"]) != (b["estado"], b["literal"])
    if not z:
        return "falta_adjudicacion", dif
    if z["estado"] in DIFICIL:
        return "sin_resolver", dif
    justificar = (
        dif
        or r["conflicto_previo"]
        or a["estado"] in DIFICIL
        or b["estado"] in DIFICIL
        or a["literal"] != z["literal"]
    )
    if justificar and not z["duda"].strip():
        return "falta_justificacion", dif
    return z["estado"], dif


def nfc(s):
    return unicodedata.normalize("NFC", s)


def errores(a, b):
    anterior = [(j, 0, 0, j) for j in range(len(b) + 1)]
    for i, x in enumerate(a, 1):
        fila = [(i, 0, i, 0)]
        for j, y in enumerate(b, 1):
            z, s, d, u = anterior[j - 1]
            p, q, r, t = anterior[j]
            h, k, deleted, m = fila[-1]
            dif = int(x != y)
            fila.append(
                min(
                    [
                        (z + dif, s + dif, d, u),
                        (p + 1, q, r + 1, t),
                        (h + 1, k, deleted, m + 1),
                    ],
                    key=lambda v: v[0],
                )
            )
        anterior = fila
    return anterior[-1]


def resumen(filas):
    pos = caracteres = exactos = omisiones = blancos = fp = letras = 0
    totales = [0] * 4
    fichas = defaultdict(list)
    for r in filas:
        a, b = nfc(r["literal"]), nfc(r["prediccion"])
        if not a:
            blancos += 1
            fp += bool(b)
            letras += any(c.isalpha() for c in b)
            continue
        pos += 1
        caracteres += len(a)
        exactos += a == b
        fichas[r["id_origen"]].append(a == b)
        omisiones += not b
        totales = [x + y for x, y in zip(totales, errores(a, b))]
    e, s, d, i = totales
    return {
        "positivos": pos,
        "caracteres": caracteres,
        "exactos": exactos,
        "omisiones": omisiones,
        "ediciones": e,
        "sustituciones": s,
        "borrados": d,
        "inserciones": i,
        "cer": e / caracteres if caracteres else None,
        "tasa_exactos": exactos / pos if pos else None,
        "fichas_positivas": len(fichas),
        "fichas_exactas": sum(map(all, fichas.values())),
        "blancos": blancos,
        "fp": fp,
        "fp_letras": letras,
        "tasa_fp": fp / blancos if blancos else None,
    }


def objetivo(literal, tabla, pasos):
    chars = unicodedata.normalize("NFD", literal)
    if any(c not in tabla for c in chars):
        return {"apto": False, "motivo": "fuera_alfabeto"}
    ids = [tabla[c] for c in chars]
    minimo = len(ids) + sum(x == y for x, y in itertools.pairwise(ids))
    return {
        "apto": 0 < minimo <= pasos,
        "motivo": "compatible" if 0 < minimo <= pasos else "longitud_ctc",
        "etiquetas": ids,
        "minimo": minimo,
    }
