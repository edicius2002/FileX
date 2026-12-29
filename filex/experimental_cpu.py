"""Selección sin claves, coordenadas globales, etiquetas ni votos por variante de motor."""

import re
import unicodedata
from collections import defaultdict


def dig(s):
    return "".join(c for c in (s or "") if c in "0123456789")


def literal(s):
    return unicodedata.normalize("NFC", (s or "").strip())


def unir(secuencia):
    return " ".join(literal(s) for s in secuencia if literal(s))


def elegir(campo, base, lecturas, franjas):
    """Return (candidate or None, reason). Method prefixes identify independent engines."""
    # R3 ya es una decisión agregada. No cuenta como un motor adicional.
    base = literal(base)
    votos = defaultdict(set)
    for metodo, texto in lecturas.items():
        t = literal(texto)
        if t:
            votos[t].add(metodo.split("_")[0])
    orden = sorted(votos, key=lambda t: -len(votos[t]))
    empates = [t for t in orden if len(votos[t]) >= 2]
    if not franjas:
        return None, "sin_franja"
    if campo == "edad":
        t = literal(lecturas.get("trocr_linea", ""))
        if re.fullmatch("[0-9]{1,3}", t):
            return t, ("edad_acuerdo" if t == base else "edad_segunda_opinion")
        return (base or None), "edad_respaldo_r3" if base else "edad_ambigua"
    if campo in ("numero", "asiento"):
        if base:
            return base, "numero_base"
        candidatos = [t for t in empates if re.fullmatch("[0-9]{2,6}", t)]
        if len(candidatos) == 1:
            return candidatos[0], "numero_acuerdo"
        return None, "numero_ambiguo"
    # Una sola cadena completa, sin pegar partes de motores distintos.
    # En salida se exige respaldo adicional incluso si R3 ofrece texto.
    if campo in ("salida", "salidas"):
        if base and base in empates:
            return base, "salida_acuerdo"
        return None, "salida_sin_acuerdo"
    if campo not in ("ingreso", "ingresos", "numero_fecha", "pasaporte"):
        raise ValueError(campo)
    candidatos = [t for t in empates if len(dig(t)) >= 2 and (not base or base in t)]
    if len(candidatos) == 1:
        return candidatos[0], "mixto_acuerdo"
    # R3 puede haber seleccionado sólo una parte de varias líneas.
    # Se amplía si dos motores independientes ven las mismas cifras completas.
    t = lecturas.get("rapid", "")
    if (
        base
        and base in t
        and len(dig(t)) > len(dig(base))
        and any(
            dig(t) == dig(s) for m, s in lecturas.items() if m.split("_")[0] != "rapid"
        )
    ):
        return t, "mixto_ampliado"
    return (base or None), "mixto_fragmento" if base else "mixto_ambiguo"


def prioridad(campo, base, propuesta, lecturas, localizacion, hay_lineas, alertas):
    motivos = []
    puntos = 0
    if not hay_lineas:
        puntos = {"candidata": 100, "debil": 83, "sin_zona": 70}[localizacion]
        motivos += ["sin_franja", localizacion]
    elif not propuesta:
        puntos = 90 if localizacion == "candidata" else 75
        motivos.append("abstencion_con_franja")
    elif propuesta != base:
        puntos = 95 if base else 89
        motivos.append("cambio" if base else "nueva_lectura")
    elif campo not in ("edad", "numero"):
        puntos = 50
        motivos.append("mixto_posible_fragmento")
    else:
        puntos = 15
        motivos.append("comprobar_literal")
    if campo == "edad" and lecturas.get("trocr_linea", "") != base:
        puntos += 10
        motivos.append("discrepancia_edad")
    if "contacto_borde" in alertas or "varias_zonas" in alertas:
        puntos += 4
        motivos.append("borde_o_varias_zonas")
    if localizacion != "candidata" and hay_lineas:
        puntos += 6
        motivos.append("localizacion_fragil")
    return puntos, motivos
