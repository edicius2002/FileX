"""Diagnóstico local de lecturas OCR. Los resultados no incluyen texto literal.

El acuerdo reproduce el indicador de la biblioteca. Ni ese indicador ni su
techo miden exactitud o superficie leída. Para evaluar aciertos se requieren
campos de referencia cotejados en la imagen.
"""

from collections import Counter
import re
import unicodedata


_ELEMENTO = re.compile(r"[\u3400-\u9fff]|\d+|[^\W\d_\u3400-\u9fff]+")
_NUMERO = re.compile(r"[+-]?\d+(?:[.,]\d+)*")
_MOTORES = ("rapidocr", "tesseract")


def _normalizar(texto):
    return unicodedata.normalize("NFKC", texto).casefold()


def _estado(texto, cantidad):
    if not texto.strip():
        return "vacio"
    return "texto" if cantidad else "solo_signos"


def comparar(rapidocr: str, tesseract: str) -> dict:
    """Compara dos ejecuciones correctas de la misma imagen, incluso vacías."""
    a, b = _normalizar(rapidocr), _normalizar(tesseract)
    x, y = _ELEMENTO.findall(a), _ELEMENTO.findall(b)
    r, t = len(x), len(y)
    comunes = (Counter(x) & Counter(y)).total()
    acuerdo = round(200 * comunes / (r + t), 1) if r + t else None
    techo = round(200 * min(r, t) / (r + t), 1) if r + t else None
    estados = _estado(rapidocr, r), _estado(tesseract, t)
    alertas = [f"{motor}_{estado}" for motor, estado in zip(_MOTORES, estados)
               if estado != "texto"]
    if not min(r, t):
        alertas.append("sin_elementos_comparables")
    elif techo < 5:
        alertas.append("techo_inferior_5")
    elif acuerdo < 5:
        alertas.append("acuerdo_inferior_5")
    # Umbral experimental del informe. Se aplica en ambos sentidos y a todo
    # el lote, incluso si el acuerdo publicado supera el 5 %.
    if max(len(rapidocr), len(tesseract)) >= 200 and min(len(rapidocr), len(tesseract)) < 20:
        alertas.append("cobertura_desigual")
    if x != y:
        alertas.append("orden_distinto" if comunes == r == t else "contenido_distinto")
    if _NUMERO.findall(a) != _NUMERO.findall(b):
        alertas.append("cifras_distintas")
    if re.findall(r"[\u3400-\u9fff]", a) != re.findall(r"[\u3400-\u9fff]", b):
        alertas.append("han_distintos")
    return dict(tokens_rapid=r, tokens_tess=t, comunes=comunes,
                estado_rapid=estados[0], estado_tess=estados[1],
                chars_rapid=len(rapidocr), chars_tess=len(tesseract),
                acuerdo=acuerdo, techo=techo, alertas=alertas)


def evaluar_region(region: dict, lecturas: list[dict], *, contraste=True) -> dict:
    """Diagnostica la última variante común o la última disponible.

    Las lecturas se reciben en orden de ejecución. Nunca se compara un
    recorte con el contexto de otra variante ni se sustituye un fallo por
    una cadena vacía. El llamador limita los reintentos por región.
    """
    variantes = {}
    for lectura in lecturas:
        motor, variante = lectura["motor"], lectura["variante"]
        if motor not in _MOTORES or lectura["estado"] not in ("ok", "error", "sin_datos"):
            raise ValueError("motor o estado de lectura desconocido")
        if variante not in ("original", "recorte", "contexto"):
            raise ValueError("variante desconocida")
        # Un motor puede terminar el recorte tras recibir el contexto del
        # otro. Ordenar por última ejecución, no por primera aparición.
        par = variantes.pop(variante, {})
        par[motor] = lectura
        variantes[variante] = par
    variante = next((v for v in reversed(variantes)
                     if all(variantes[v].get(m, {}).get("estado") == "ok" for m in _MOTORES)),
                    lecturas[-1]["variante"] if lecturas else None)
    par = variantes.get(variante, {})
    estados = {}
    textos = {}
    for motor in _MOTORES:
        lectura = par.get(motor, {})
        estado = lectura.get("estado", "sin_datos")
        if estado == "ok":
            texto = textos[motor] = lectura["texto"]
            estado = _estado(texto, len(_ELEMENTO.findall(_normalizar(texto))))
        estados[motor] = estado

    comparacion = comparar(**textos) if len(textos) == 2 else None
    alertas = list(region.get("alertas", []))
    if comparacion is not None:
        alertas.extend(comparacion["alertas"])
    else:
        alertas.extend(f"{motor}_{estado}" for motor, estado in estados.items()
                       if estado != "texto" and (contraste or motor != "tesseract"))
    tipo = region["tipo"]
    tinta = region["tinta"]
    if tipo == "firma":
        # La numeración impresa puede coincidir aunque ambos omitan la firma.
        alertas.append("verificar_firma")
    if tipo == "margen" and tinta:
        alertas.append("verificar_nota_marginal")
    if tinta and "texto" not in estados.values() and tipo != "retrato":
        alertas.append("tinta_sin_lectura")
    if not tinta and "texto" in estados.values() and tipo != "retrato":
        alertas.append("posible_ruido")
    discrepancia = bool(comparacion and comparacion["alertas"])
    reintentar = (tipo != "retrato" and tinta and
                  (discrepancia or "texto" not in estados.values() or
                   tipo in ("firma", "margen") or bool(region.get("alertas"))))
    return dict(alertas=list(dict.fromkeys(alertas)), estados=estados, variante=variante,
                comparacion=comparacion, reintentar=reintentar,
                requiere_revision=bool(alertas) and tipo != "retrato")


def evaluar_campos(referencias: dict[str, str], predicciones: dict[str, str]) -> dict:
    """Coteja identificadores de campo estables (folio, fila, columna).

    Las claves ausentes son omisiones. Una referencia vacía es un control
    de ruido y una clave fuera de la muestra queda sin evaluar. Las cifras
    se cotejan por campo y en orden, conservando ceros iniciales y signos.
    """
    presentes = leidos = exactos = vacios = ruido = con_cifras = cifras_exactas = 0
    for clave, literal in referencias.items():
        esperado = _normalizar(literal).strip()
        obtenido = _normalizar(predicciones.get(clave, "")).strip()
        if not esperado:
            vacios += 1
            ruido += bool(obtenido)
            continue
        presentes += 1
        leidos += bool(_ELEMENTO.search(obtenido)) or esperado == obtenido
        exactos += esperado == obtenido
        numeros = _NUMERO.findall(esperado)
        if numeros:
            con_cifras += 1
            cifras_exactas += numeros == _NUMERO.findall(obtenido)
    return dict(presentes=presentes, leidos=leidos, omitidos=presentes - leidos,
                exactos=exactos, con_cifras=con_cifras, cifras_exactas=cifras_exactas,
                vacios=vacios, falsos_positivos=ruido,
                cobertura=round(100 * leidos / presentes, 1) if presentes else None)
