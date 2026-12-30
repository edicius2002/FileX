"""Recuento de veredictos y combinación de los grupos de un lote de imágenes."""
from collections import Counter
from pathlib import Path


def veredictos_vacios() -> dict[str, int]:
    """Cada resumen incluye los cuatro contadores aunque alguno quede a cero."""
    return {"ok": 0, "aviso": 0, "ok_parcial": 0, "fallo": 0}


def admite_paralelo(entradas, formato):
    from . import formatos

    imagenes = {"png", "jpg", "webp", "bmp"}
    origenes = imagenes - {formato}
    return formato in imagenes and all(
        formatos.normaliza(Path(e).suffix) in origenes for e in entradas)


def resumen_grupos(grupos, directorio, reintentos, *, cantidad=None):
    """Merge interleaved batches, retaining original one-based input order."""
    cantidad = cantidad or len(grupos)
    cuentas = Counter(veredictos_vacios())
    fallos = []
    muestras = []
    n = extras = 0
    for desplazamiento, grupo in enumerate(grupos):
        n += grupo["n"]
        cuentas.update(grupo["veredictos"])
        extras += grupo.get("reintentos_realizados", 0)
        malos = {f["indice"] for f in grupo["fallos"]}
        for f in grupo["fallos"]:
            indice = (f["indice"] - 1) * cantidad + desplazamiento + 1
            fallos.append({**f, "indice": indice})
        buenos = (i for i in range(1, grupo["n"] + 1) if i not in malos)
        for i, ruta in zip(buenos, grupo["primeras_rutas"]):
            muestras.append(((i - 1) * cantidad + desplazamiento, ruta))
    return {"n": n, "convertidos": sum(g["convertidos"] for g in grupos), "fallidos": len(fallos),
            "veredictos": dict(cuentas), "fallos": sorted(fallos, key=lambda f: f["indice"]),
            **({"reintentos_realizados": extras} if reintentos else {}),
            "directorio_salida": directorio,
            "primeras_rutas": [ruta for _, ruta in sorted(muestras)[:5]]}
