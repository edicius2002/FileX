"""Recortes reversibles y cotejo de campos manuscritos con referencia humana."""

from collections import defaultdict
import math
import unicodedata

# Coincide con ocr_pdf.MAX_LADO. El trabajador carga este archivo sin el paquete.
MAX_LADO = 32768
MAX_PIXELES = 16_000_000


def _caja(valor, ancho, alto):
    if (not isinstance(valor, (list, tuple)) or len(valor) != 4
            or any(type(v) is not int for v in valor)):
        raise ValueError("Coordenadas de recorte inválidas")
    x, y, fin_x, fin_y = valor
    if not (0 <= x < fin_x <= ancho and 0 <= y < fin_y <= alto):
        raise ValueError("Recorte fuera de la página")
    return x, y, fin_x, fin_y


def _dimensiones(ancho, alto):
    if max(ancho, alto) > MAX_LADO or ancho * alto > MAX_PIXELES:
        raise ValueError("Recorte de manuscrito demasiado grande")


def recortar(imagen, region, *, contexto=False):
    """Extrae de una página BGR sin modificarla. Giro positivo antihorario.

    Las cajas son xyxy con extremo final exclusivo. Las matrices afines 2×3
    operan sobre centros de píxel de base cero. Si se conocen los separadores
    vecinos, limite_contexto delimita el área segura alrededor de la región.
    """
    import cv2
    import numpy as np

    if (not isinstance(imagen, np.ndarray) or imagen.ndim != 3
            or imagen.shape[2] != 3 or imagen.dtype != np.uint8):
        raise ValueError("Se requiere una página BGR de 8 bits")
    alto, ancho = imagen.shape[:2]
    x, y, derecha, pie = _caja(region.get("bbox"), ancho, alto)
    giro = region.get("giro", 0)
    if type(giro) not in (int, float) or not -360 <= giro <= 360:
        raise ValueError("Giro de recorte inválido")
    alertas = []
    izq, sup, der, inf = x, y, derecha, pie
    if contexto:
        limite = region.get("limite_contexto")
        if limite is not None:
            izq, sup, der, inf = _caja(limite, ancho, alto)
            if not (izq <= x and sup <= y and der >= derecha and inf >= pie):
                raise ValueError("El límite de contexto corta la región")
        elif region.get("tipo") in ("renglon", "texto"):
            izq, sup, der, inf = 0, 0, ancho, alto
        # No atravesar el borde de una celda o firma sin límites explícitos.
        margen = min(16, max(1, round(.10 * min(derecha - x, pie - y))))
        izq, sup = max(izq, x - margen), max(sup, y - margen)
        der, inf = min(der, derecha + margen), min(inf, pie + margen)
        if limite is None and (izq, sup, der, inf) != (x, y, derecha, pie):
            alertas.append("contexto_sin_limites_de_fila")

    w, h = der - izq, inf - sup
    _dimensiones(w, h)
    cx, cy = (w - 1) / 2, (h - 1) / 2
    matriz = cv2.getRotationMatrix2D((cx, cy), float(giro), 1.0)
    c, s = abs(matriz[0, 0]), abs(matriz[0, 1])
    # No añadir un píxel por el error de punto flotante en giros de 90°.
    salida_w = math.ceil(w * c + h * s - 1e-9)
    salida_h = math.ceil(w * s + h * c - 1e-9)
    _dimensiones(salida_w, salida_h)
    matriz[0, 2] += (salida_w - w) / 2
    matriz[1, 2] += (salida_h - h) / 2
    zona = imagen[sup:inf, izq:der]
    if giro:
        recorte = cv2.warpAffine(zona, matriz, (salida_w, salida_h),
                                 flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    else:
        recorte = zona.copy()
    # Pasar del origen de la zona al de la página antes de invertir.
    matriz[:, 2] -= matriz[:, :2] @ (izq, sup)
    return recorte, {
        "bbox_fuente": [x, y, derecha, pie],
        "bbox_recorte": [izq, sup, der, inf],
        "margenes": [x - izq, y - sup, der - derecha, inf - pie],
        "giro": giro, "ancho": salida_w, "alto": salida_h,
        "original_a_recorte": matriz.tolist(),
        "recorte_a_original": cv2.invertAffineTransform(matriz).tolist(),
        "alertas": alertas,
    }


def _distancia(a, b):
    """Distancia de Levenshtein para el error de caracteres por campo."""
    if len(a) < len(b):
        a, b = b, a
    anterior = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        actual = [i]
        for j, y in enumerate(b, 1):
            actual.append(min(actual[-1] + 1, anterior[j] + 1,
                              anterior[j - 1] + (x != y)))
        anterior = actual
    return anterior[-1]


def _normalizar(valor, campo):
    if not isinstance(valor, str):
        raise ValueError("Los campos manuscritos requieren cadenas literales")
    if campo == "numero":
        return valor.strip()
    return unicodedata.normalize("NFC", " ".join(valor.split())).casefold()


def comparar_campos(referencias, lecturas):
    """Coteja un folio por llamada. Ambos argumentos usan {fila: {campo: texto}}.

    Omitir de referencias los campos sin cotejo humano. Conservar las cifras
    como cadenas, incluidos ceros iniciales. Un posible cruce indica que el
    valor incorrecto coincide con otra fila del mismo folio. Nunca reasigna.
    """
    resultado = {}
    for campo in ("numero", "nombre"):
        por_valor = defaultdict(list)
        esperados = {}
        for fila, datos in referencias.items():
            if campo not in datos:
                continue
            valor = _normalizar(datos[campo], campo)
            if not valor or (campo == "numero" and not valor.isdecimal()):
                raise ValueError("Referencia vacía o secuencia numérica inválida")
            esperados[fila] = valor
            por_valor[valor].append(fila)
        exactos = omitidos = errores = caracteres = 0
        cruces = []
        for fila, esperado in esperados.items():
            leido = _normalizar(lecturas.get(fila, {}).get(campo, ""), campo)
            exactos += leido == esperado
            omitidos += not leido
            errores += _distancia(esperado, leido)
            caracteres += len(esperado)
            if leido != esperado and leido in por_valor:
                cruces.append({"fila": fila, "coincide_con": por_valor[leido]})
        resultado[campo] = {
            "evaluados": len(esperados), "exactos": exactos, "omitidos": omitidos,
            "errores_caracter": errores, "caracteres_referencia": caracteres,
            "cer": errores / caracteres if caracteres else None,
            "posibles_cruces": cruces,
        }
    return resultado
