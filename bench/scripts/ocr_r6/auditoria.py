"""Score sparse proposals against a fixed development inventory, retaining every abstention."""

BASES = {
    "origen": "origen",
    "selectiva": "propuesta_selectiva",
    "general": "propuesta_general",
}


def comparar(f, p, base="origen"):
    if not p.keys() <= f.keys():
        raise ValueError("Propuesta ajena")
    if any(
        not isinstance(v, str)
        or (
            v not in ("", "BLANCO")
            and (len(v) != 1 or not v.isprintable() or v.isspace())
        )
        for v in p.values()
    ):
        raise ValueError("Se espera un carácter, BLANCO o vacío")
    leg = {k: x["letra"] for k, x in f.items() if x["estado"] == "Legible"}
    blancos = {k for k, x in f.items() if x["estado"] == "Blanco"}
    sin = f.keys() - leg.keys() - blancos
    b = {k: x[BASES[base]] for k, x in f.items()}
    cub = {k for k, v in p.items() if v}
    efectivo = {k: p[k] if k in cub else v for k, v in b.items()}
    cambios = {k for k in cub if p[k] != b[k]}
    aciertos = {k for k, v in leg.items() if b[k] == v}
    netos = {k for k, v in leg.items() if efectivo[k] == v}
    ganados = netos - aciertos
    perdidos = aciertos - netos
    sobre_blanco = {k for k in blancos & cub if p[k] != "BLANCO"}
    sobre_duda = cambios & sin
    riesgo = {
        k
        for k in cambios
        if any(f[k][m] == "1" for m in ("mixta", "desplazada", "varios_importes"))
    }
    bordes = {k for k in cambios if f[k]["corte_r3"] == "1" or f[k]["corte"] == "1"}
    confirmados = {
        k
        for k in cambios
        if f[k]["adjudicada"] == "1"
        and efectivo[k] != (f[k]["letra"] or ("BLANCO" if k in blancos else ""))
    }
    mal = (cambios & leg.keys()) - ganados
    bloqueos = {
        "perdidos": sorted(perdidos),
        "cambio_legible_sin_acierto": sorted(mal),
        "cambio_sin_referencia": sorted(sobre_duda),
        "nuevo_texto_en_blanco": sorted(sobre_blanco & cambios),
        "conflicto_confirmado": sorted(confirmados),
    }
    return {
        "base": base,
        "universo": len(f),
        "filas": len(p),
        "cobertura": len(cub),
        "abstenciones": len(f) - len(cub),
        "omitidas": len(f) - len(p),
        "legibles": len(leg),
        "cobertura_legible": len(leg.keys() & cub),
        "abstenciones_legibles": len(leg.keys() - cub),
        "aciertos_directos": len(netos & cub),
        "base_legible": len(aciertos),
        "aciertos_con_respaldo": len(netos),
        "ganados": len(ganados),
        "perdidos": len(perdidos),
        "saldo": len(ganados) - len(perdidos),
        "cambios": len(cambios),
        "blancos": len(blancos),
        "blancos_explicitos": len(blancos & cub) - len(sobre_blanco),
        "texto_sobre_blanco": len(sobre_blanco),
        "sin_referencia": len(sin),
        "propuestas_sin_referencia": len(cub & sin),
        "bloqueos": bloqueos,
        "sin_regresion_observada": not any(bloqueos.values()),
        "riesgo_geometrico": sorted(riesgo),
        "riesgo_corte": sorted(bordes),
        "revisar_paginas": sorted(
            {
                f[k]["clave"]
                for k in riesgo
                | bordes
                | perdidos
                | mal
                | sobre_duda
                | confirmados
                | (sobre_blanco & cambios)
            }
        ),
        "fichas_ganadas": sorted(ganados),
        "solo_simulacion": True,
    }
