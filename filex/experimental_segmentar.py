"""Sólo localiza. Todas las cajas son locales y semiabiertas."""

import cv2 as cv
import numpy as np


def lineas(g):
    h, w = g.shape
    suave = cv.GaussianBlur(g, (3, 3), 0.7)
    tinta = cv.morphologyEx(suave, cv.MORPH_BLACKHAT, np.ones((23, 23), np.uint8))
    borde = max(2, round(w * 0.025))
    umbral = max(12, min(26, int(np.percentile(tinta, 70)) * 3))
    mascara = (tinta >= umbral).astype("uint8")
    mascara[:3] = mascara[-3:] = 0
    mascara[:, :borde] = mascara[:, -borde:] = 0
    reglas = np.zeros_like(g)
    for largo, vertical in [(max(34, round(0.57 * w)), False), (max(55, h // 4), True)]:
        for dy in (-2, 0, 2):
            k = np.zeros((5, largo), np.uint8)
            cv.line(k, (0, 2 - dy // 2), (largo - 1, 2 + dy // 2), 1)
            trazo = cv.morphologyEx(
                mascara,
                cv.MORPH_OPEN,
                k.T if vertical else k,
                borderType=cv.BORDER_CONSTANT,
                borderValue=0,
            )
            reglas |= trazo
    mascara &= 1 - cv.dilate(reglas, np.ones((3, 3), np.uint8))
    _, cc, stats, _ = cv.connectedComponentsWithStats(mascara)
    trazos = []
    rectas = 0
    for i, (x, y, a, b, n) in enumerate(stats[1:].tolist(), 1):
        if n < 14 or not 6 <= b <= 125 or a < 2 or a > 5 * b:
            continue
        if x + a <= borde + 4 or x >= w - borde - 4:
            continue
        obj = cc[y : y + b, x : x + a] == i
        yy, xx = np.nonzero(obj)
        vx, vy = xx.var(), yy.var()
        cov = ((xx - xx.mean()) * (yy - yy.mean())).mean()
        menor = (vx + vy - np.hypot(vx - vy, 2 * cov)) / 2
        recto = menor < 0.009 * (vx + vy) or a * 7 < b
        if recto:
            rectas += 1
        trazos.append(
            (
                y,
                y + b,
                x,
                x + a,
                n,
                int(tinta[y : y + b, x : x + a][obj].max()),
                bool(recto),
            )
        )
    grupos = []
    for y, v, x, r, n, p, recto in sorted(trazos):
        if grupos and y <= grupos[-1][1] + 2:
            t, u, left, j, m, q, k, curvos = grupos.pop()
            grupos.append(
                (
                    t,
                    max(u, v),
                    min(left, x),
                    max(r, j),
                    m + n,
                    max(q, p),
                    k + 1,
                    curvos + int(not recto),
                )
            )
        else:
            grupos.append((y, v, x, r, n, p, 1, int(not recto)))
    cajas = []
    for y, v, x, r, n, p, k, curvos in grupos:
        if v - y < 10 or r - x < 6 or n < 42 or not curvos or v - y > 145:
            continue
        if (x <= borde + 1 and r < 0.13 * w) or (r >= w - borde - 1 and x > 0.87 * w):
            continue
        rec = mascara[y:v, x:r] > 0
        yy, xx = np.nonzero(rec)
        var = np.linalg.eigvalsh(np.cov([xx, yy]))
        razon = float(var[0] / max(1, var[1]))
        mediana = int(np.median(tinta[y:v, x:r][rec]))
        consistente = (
            n >= 165
            and v - y >= 15
            and r - x >= 10
            and p >= 26
            and mediana >= 22
            and razon >= 0.021
            and (k >= 2 or n >= 280)
        )
        cajas.append(
            {
                "caja": [0, max(0, y - 5), w, min(h, v + 5)],
                "tinta": [x, y, r, v],
                "area": n,
                "pico": p,
                "mediana": mediana,
                "razon": round(razon, 4),
                "componentes": k,
                "nivel": "candidata" if consistente else "debil",
            }
        )
    return {
        "umbral": umbral,
        "regla_px": int(reglas.sum()),
        "trazos": len(trazos),
        "rectas": rectas,
        "zonas": cajas,
    }


def sinteticos():
    rng = np.random.default_rng(5149)
    for ancho in (70, 120, 185):
        for i in range(12):
            g = np.clip(rng.normal(221, 3, (440, ancho)), 0, 255).astype(np.uint8)
            if i % 3:
                for y in range(38, 440, 65):
                    cv.line(g, (0, y), (ancho - 1, y + i % 5 - 2), 115, 1 + i % 2)
                cv.line(g, (2, 0), (4, 439), 80, 2)
            if i % 3 == 2:
                cv.line(g, (10, 80), (ancho - 10, 183), 115, 2)
            yield "negativo", ancho, i, g.copy()
            cv.putText(
                g, "02", (10, 65), cv.FONT_HERSHEY_SIMPLEX, 0.85, 189, 2, cv.LINE_AA
            )
            yield "tenue", ancho, i, g
