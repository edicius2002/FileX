"""Opt-in vertical diagnostics, executed in the isolated OCR interpreter."""

import json
import sys
from pathlib import Path


def admitir(fila, datos):
    """Conservative review subset. Never promote a shift or a weak crop."""
    if fila["delta"] or fila["original"] != "式":
        return None, "Desfase o centro distinto"
    if fila["alertas"] or not datos["estable"]:
        return None, "Geometría incierta"
    if fila["uso"] not in ("numeral", "ordinal"):
        return None, "Contexto insuficiente"
    if not (
        fila["trazo"] == "separacion" and fila["votos"] >= 2
        or datos["trazo_nucleo"] == "separacion" and datos["votos_nucleo"] >= 2
    ):
        return None, "Sin separación de barras corroborada"
    apoyo = fila["easy"] in ("弋", "式") or fila["tesseract"] == "式"
    if apoyo and (
        datos["ndl_centro"] in ("弐", "弍")
        or (fila["hanzi"] == "弍" and datos["hanzi_base"] == "弍")
    ):
        return "弍", "Revisar numeral con barras separadas y apoyo de motores"
    return None, "Sin corroboración suficiente"


def nucleo(im):
    import cv2
    import numpy as np

    stats = cv2.connectedComponentsWithStats((im < 145).astype(np.uint8))[2][1:]
    if not len(stats):
        return 0, 0, im.shape[1], im.shape[0]
    x, y, w, h, _ = map(int, max(stats, key=lambda z: z[-1]))
    return max(0, min(x, x + w - round(1.08 * h))), y, x + w, y + h


def revisar(fila, col, imagen, leer):
    from experimental_vertical import barras, pad, rasgos

    i = fila["posicion"]
    a, b, c, d = fila["bbox"]
    im = imagen[b:d, a:c]
    x, y, u, v = nucleo(im)
    core = im[y:v, x:u]
    ndl = col["ndl"]
    datos = {
        "estable": col["filas"][i]["estable"],
        "ndl_centro": ndl[i] if len(ndl) == len(col["filas"]) else None,
        "bbox_nucleo": [a + x, b + y, a + u, b + v],
        "trazo_nucleo": rasgos(core)[0],
        "votos_nucleo": barras(core),
        "hanzi_base": None,
        "propuesta_r6": fila["propuesta"],
    }
    if (
        datos["estable"] and not fila["alertas"] and not fila["delta"]
        and fila["original"] == "式" and fila["uso"] in ("numeral", "ordinal")
    ):
        fila["hanzi"] = fila["hanzi"] or leer(pad(im))
        datos["hanzi_base"] = leer(im)
    fila["diagnostico"] = datos
    fila["propuesta"], fila["motivo"] = admitir(fila, datos)


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from experimental_vertical import gris, onnx
    from experimental_worker import Inferencia

    equipo = Inferencia(sys.argv[2])
    modelo = None

    def leer(im):
        nonlocal modelo
        if modelo is None:
            modelo = onnx(equipo)
        return modelo(im)

    ruta = Path("propuestas.json")
    paginas = json.loads(ruta.read_bytes())
    tareas = json.loads(Path("tareas.json").read_bytes())
    for t, p in zip(tareas, paginas, strict=True):
        if t["pagina"] != p["pagina"]:
            raise ValueError("Página de diagnóstico incongruente")
        if not p["lecturas"]:
            continue
        datos = json.loads(Path(f"easy-{p['pagina']}.json").read_bytes())
        columnas = {c["indice"]: c for c in datos["columnas"]}
        imagen = gris(t["imagen"])
        for fila in p["lecturas"]:
            revisar(fila, columnas[fila["indice"]], imagen, leer)
    ruta.write_text(json.dumps(paginas, ensure_ascii=False, allow_nan=False), encoding="utf8")
    equipo.guardar(sys.argv[1])


if __name__ == "__main__":
    main()
