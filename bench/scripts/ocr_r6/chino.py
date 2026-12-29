"""Proposals for vertical columns. Keep original text when decidir abstains."""


def alinear(filas, i):
    # Desfase del índice del literal con respecto al índice de la caja.
    puntos = {}
    for d in (-1, 0, 1):
        aciertos = []
        for j in range(i - 3, i + 4):
            if j == i or j not in filas or j + d not in filas:
                continue
            g = filas[j]
            if filas[j + d]["origen"] and filas[j + d]["origen"] in (
                g["Easy_car"],
                g["Tess_car"],
            ):
                aciertos.append(j - i)
        puntos[d] = aciertos
    ganador = max(puntos, key=lambda d: len(puntos[d]))
    a = puntos[ganador]
    margen = len(a) - max(len(v) for d, v in puntos.items() if d != ganador)
    firme = len(a) >= 4 and min(a) < 0 < max(a) and margen >= 3
    return ganador if firme else 0, "/".join(str(len(v)) for v in puntos.values())


def barras(im):
    import numpy as np

    # Tres proyecciones de tinta independientes del OCR. El interior debe quedar abierto.
    n = 0
    for umbral in (120, 145, 170):
        m = im < umbral
        yy, xx = np.where(m)
        if len(xx) < 30:
            continue
        z = m[yy.min() : yy.max() + 1, xx.min() : xx.max() + 1]
        h, w = z.shape
        p = z[:, round(0.08 * w) : round(0.42 * w)].mean(axis=1)
        a, b, c, d = [round(h * t) for t in (0.30, 0.61, 0.64, 0.95)]
        if a < 2 or c >= d:
            continue
        j = a + int(p[a:b].argmax())
        k = c + int(p[c:d].argmax())
        if (
            min(p[:a].max(), p[j], p[k]) >= 0.55
            and k - j >= 0.17 * h
            and np.count_nonzero(p[j + 1 : k] == 0) >= 0.10 * h
        ):
            n += 1
    return n


def funcion(izq, centro, der):
    if centro != "式":
        return "ancla" if centro in ("第", "銀") else "otro"
    if izq == "第":
        return "ordinal" if der in tuple("期次區章屆號條款") else "dudoso"
    return "numeral" if der in tuple("拾十百佰千仟萬元毫角仙") else "dudoso"


def decidir(
    antes,
    objetivo,
    uso,
    delta,
    estable,
    votos,
    trazo,
    easy,
    tess,
    hanzi,
    base,
    ndl,
    par,
):
    # Devuelve sólo propuestas positivas. La abstención conserva el literal por separado.
    if not antes:
        return "", "Hueco sin posición OCR"
    if not estable:
        return "", "Caja parcial, inestable o proporción dudosa"
    if delta and not par:
        return "", "Paso irregular o sin respaldo de la secuencia"
    if objetivo != "式":
        if delta and easy == tess == objetivo and (not hanzi or hanzi == objetivo):
            return objetivo, "Desfase y dos motores de recorte coincidentes"
        return "", "Centro sin consenso" if delta else "Fuera del objetivo"
    if uso not in ("ordinal", "numeral"):
        return "", "Contexto sin unidad ni ordinal inequívoco"
    if votos < 2 or (not delta and trazo != "separacion"):
        return "", "Barras inciertas o unidas"
    if delta:
        if (
            ndl in ("弐", "弍")
            and tess == "式"
            and easy in ("弋", "式", "弍")
            and hanzi in ("", "弍")
        ):
            return "弍", "Desfase, variante en columna y dos barras en el recorte"
        return "", "Desfase sin corroboración del numeral"
    if hanzi == "弍" and (base == "弍" or easy in ("弋", "式") or tess == "式"):
        return "弍", "Hanzi con margen y barras separadas"
    if (
        votos == 3
        and easy in ("弋", "式")
        and tess == "式"
        and ndl in ("式", "弐", "弍")
    ):
        return "弍", "Dos motores compatibles y tres umbrales sin puente"
    return "", "Motores insuficientes o contradictorios"
