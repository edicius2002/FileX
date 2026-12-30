"""Respuestas de conversión, exportación y lotes sin registros crudos del motor."""

from __future__ import annotations

import os

from . import confinamiento as _conf
from .lotes import veredictos_vacios
from .nucleo import MOTIVO_NO_ES_FICHERO, MOTIVO_OCUPADO, Conversion


def _hallazgos_cortos(saltos, tope: int = 3) -> list[str]:
    """Los hallazgos del contrato, recortados. Nunca `stderr`.

    `RESULTADOS-MCP.md` §6: los tres servidores de referencia reenvían el
    `stderr` crudo de ffmpeg —**884-1.228 tokens, casi todo banner de
    compilación**— y el error nombra el comando que lo instala, que dirige la
    siguiente acción del agente. `invocacion.Resultado` ya separa `err` (log) de
    `motivo` (opaco); aquí solo cruza el segundo.
    """
    out = []
    for s in saltos:
        for h in (s.hallazgos or []):
            # Los `informativo` no cruzan: «el fichero declarado lleva el 100 %
            # de los bytes escritos» son 25 tokens para decir que todo fue bien.
            # El criterio operativo es tokens de respuesta, y esto no los paga.
            if h.get("severidad") == "informativo":
                continue
            if len(out) >= tope:
                return out
            out.append(f"{h.get('severidad', '?')}/{h.get('regla', '?')}: "
                       f"{str(h.get('mensaje', ''))[:110]}")
    return out


def resumen_conversion(conv) -> dict:
    """`{ruta_salida, formato, bytes, ms, motor_usado, camino}` — el asa.

    MEDIDO: el asa cuesta **32-72 tokens con independencia del tamaño del
    fichero** (un MP4 de 15,5 MB devuelve 32, igual que un PNG de 316 B). Y no
    hay umbral por debajo del cual devolver el binario compense: el punto de
    rentabilidad está en **1-2 KB**, por debajo del tamaño de un icono.
    """
    d = {
        "ok": conv.ok,
        "veredicto": conv.veredicto,
        "camino": conv.camino.formatos if conv.camino else [],
        "motores": [s.arista.motor for s in conv.saltos],
        # `ms_motor`, no `ms`: el trabajo ya devuelve su tiempo de pared y dos
        # claves con el mismo nombre se pisan. Aquí van los motores; allí, el
        # reloj del trabajo. Que no coincidan es información, no ruido.
        "ms_motor": round(sum(s.ms for s in conv.saltos), 1),
    }
    if conv.ok:
        d["ruta_salida"] = os.path.abspath(conv.salida)
        try:
            d["bytes"] = os.path.getsize(conv.salida)
        except OSError:
            d["bytes"] = None
    else:
        d["motivo"] = conv.motivo
    if conv.aviso:
        d["aviso"] = conv.aviso
    pendientes = []
    for indice, salto in enumerate(conv.saltos, start=1):
        if salto.video:
            d["video"] = salto.video
        controles = sorted(k for k, cubierto in salto.cobertura.items() if not cubierto)
        if controles:
            pendientes.append({"paso": indice, "controles": controles})
    if pendientes:
        d["sin_verificar"] = pendientes
    hall = _hallazgos_cortos(conv.saltos)
    if hall:
        d["hallazgos"] = hall
    sobra = {n: b for s in conv.saltos for n, b in (s.sobrantes or {}).items()}
    if sobra:
        # El quinto punto en lenguaje de modelo: el motor escribió cosas que
        # nadie pidió. `ffmpeg -i x out.mpd` deja 528 KB de segmentos DASH.
        d["ficheros_no_declarados"] = sorted(sobra)[:5]
    return d


def motivo_lote(conv: Conversion) -> str:
    # Free-form reasons may include paths, command arguments or engine output.
    if conv.motivo in (_conf.MENSAJE_OPACO, MOTIVO_OCUPADO, MOTIVO_NO_ES_FICHERO,
                       "origen y destino son el mismo formato",
                       "otra conversión está escribiendo ya esa ruta de salida",
                       "cancelado", "tiempo_agotado", "motor_no_disponible", "no_se_pudo_publicar"):
        return conv.motivo
    if conv.saltos:
        ultimo = conv.saltos[-1]
        if ultimo.rc is None:
            return "no_se_pudo_iniciar_el_motor"
        if ultimo.rc != 0:
            return "el_motor_rechazo_la_conversion"
        return "verificacion_fallida"
    if conv.camino is None:
        return "sin_ruta_de_conversion"
    return "conversion_fallida"


def resumen_paginas(conv: Conversion, formato: str) -> dict:
    # Only the final directory is public. Individual staging paths are disposable.
    veredictos = veredictos_vacios()
    d = {"ok": conv.ok, "veredicto": conv.veredicto, "veredictos": veredictos}
    n = 0
    for salto in conv.saltos:
        estado = salto.veredicto if salto.rc == 0 and salto.veredicto in veredictos else "fallo"
        if salto.arista.destino == "pdf":
            d["pdf_intermedio"] = estado
            continue
        n += 1
        veredictos[estado] += 1
        if estado == "fallo":
            d["pagina_fallida"] = n
    d["paginas"] = n if conv.ok else 0
    if conv.ok:
        d["directorio_salida"] = os.path.abspath(conv.salida)
        d["patron"] = f"pagina-%0{max(3, len(str(n)))}d.{formato}"
    elif conv.motivo in ("la carpeta de salida ya existe", "exportación cancelada",
                         "no se pudo verificar el número de diapositivas",
                         "no se pudo verificar el número de páginas del PDF",
                         "no se pudo leer la entrada o publicar las páginas"):
        d["motivo"] = conv.motivo
    else:
        d["motivo"] = motivo_lote(conv)
    return d
