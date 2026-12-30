"""Mediciones secuenciales de OCR. Usa los entornos locales de FileX."""
import argparse
from collections import Counter
from contextlib import ExitStack, contextmanager, nullcontext
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

from filex import ocr, ocr_pdf, sidecar
from filex.nucleo import FileX
from .documentos_ocr import crear, calidad
from .recursos_ocr import recursos
from .residencia_ocr import residencia


@contextmanager
def etapas(perfil):
    datos = Counter()
    procesos = []

    def envolver(modulo, nombre, clave):
        original = getattr(modulo, nombre)

        def medir(*args, **kwargs):
            if nombre == "arrancar" and perfil:
                args[0].guion = str(Path(__file__).resolve().with_name("etapas_ocr.py"))
            inicio = perf_counter()
            try:
                resultado = original(*args, **kwargs)
            finally:
                tiempo = (perf_counter() - inicio) * 1000
                datos[clave] += tiempo
            if nombre == "arrancar":
                t = args[0]
                procesos.append(t.proc)
                datos["arranques"] += 1
                datos["import_ms"] += t.meta.get("import_s", 0) * 1000
                datos["modelo_ms"] += t.meta["construccion_s"] * 1000
            elif nombre == "pedir" and args[1]["orden"] == "ocr":
                datos["motor_ms"] += resultado["ms"]
                if perfil:
                    datos.update(resultado["r6"])
            elif nombre == "_ejecutar" and args[3] == "rasterizar":
                datos["raster_ms"] += tiempo
            return resultado
        pila.enter_context(patch.object(modulo, nombre, medir))

    with ExitStack() as pila:
        envolver(ocr, "_preparar", "preparar_ms")
        envolver(ocr_pdf, "_ejecutar", "gs_ms")
        envolver(ocr, "_publicar", "publicar_ms")
        envolver(ocr, "_buscable", "buscable_ms")
        envolver(ocr_pdf, "texto_buscable", "releer_ms")
        envolver(ocr, "_cotejar_capa", "cotejar_ms")
        envolver(sidecar.Trabajador, "arrancar", "arranque_ms")
        envolver(sidecar.Trabajador, "pedir", "peticion_ms")
        envolver(sidecar.Trabajador, "cerrar", "cierre_ms")
        envolver(sidecar.Registro, "admitir", "admision_ms")
        yield datos
    if any(p.poll() is None for p in procesos):
        raise RuntimeError("Quedó un trabajador vivo")
    if perfil:
        datos["preparar_imagen_ms"] = datos["rapid_ms"] - datos["pasos_ms"] - datos["reconstruccion_ms"]
        if datos["llamadas_ort"] == 0:
            raise RuntimeError("Sin mediciones de inferencia")


def verificar(doc, salida, info, pedido):
    if not info["ok"] or info["dispositivo_pedido"] != pedido:
        raise ValueError("No se confirmó el pedido")
    efectivo = info["dispositivo"]
    for fila in info["paginas"]:
        if fila["origen"] == "nativo":
            continue
        if fila["dispositivo"] != efectivo or pedido not in ("auto", efectivo):
            raise ValueError("Cambio de dispositivo inesperado")
        if fila["motor"] == "rapidocr":
            proveedor = efectivo.upper() + "ExecutionProvider"
            if fila["proveedor"] != proveedor or any(
                    fila["providers"][p][0] != proveedor for p in ("det", "cls", "rec")):
                raise ValueError("Proveedor inesperado")
            if pedido == "auto" and (efectivo == "cpu") != bool(info["motivo_alternativa"]):
                raise ValueError("Alternativa sin confirmar")
    if salida.suffix == ".pdf":
        capa = ocr_pdf.texto_buscable(salida, list(range(1, len(doc.referencia) + 1)), 60)
        salida = salida.with_suffix(".txt")
        salida.write_text("\n\f\n".join(capa.values()), encoding="utf8")
    return dict(dispositivo=efectivo, proveedor=info["proveedor"],
                alternativa=bool(info["motivo_alternativa"]),
                huella=sha256(salida.read_bytes()).hexdigest(), **calidad(doc, salida, info))


def medir(carpeta, documentos, motor, pedido, ppp, formato, modo):
    fx = FileX([str(carpeta.parent)], [str(carpeta)])
    trabajos = [(doc, carpeta / f"salida-{i}.{formato}") for i, doc in enumerate(documentos)]
    perfil = modo == "perfil"
    con_recursos = modo in ("perfil", "matriz", "memoria")
    info, tiempos = [], []
    with etapas(perfil) as datos, recursos(intervalo_s=0.25) if con_recursos else nullcontext({}) as uso:
        comienzo = perf_counter()
        with residencia() if modo in ("residente", "memoria") else nullcontext({}) as stats:
            for doc, salida in trabajos:
                inicio = perf_counter()
                info.append(ocr.reconocer(
                    fx, str(doc.ruta), str(salida), motor=motor, dispositivo=pedido, ppp=ppp,
                    idioma="zh-Hans+en" if doc.tipo == "chino" else "auto"))
                tiempos.append(round((perf_counter() - inicio) * 1000, 2))
        total = (perf_counter() - comienzo) * 1000
    controles = [verificar(doc, salida, r, pedido) for (doc, salida), r in zip(trabajos, info, strict=True)]
    if stats and stats != dict(arranques=1, cierres=1, reutilizaciones=len(trabajos) - 1):
        raise RuntimeError("La sesión no retuvo exactamente un trabajador")
    return dict(modo=modo, motor=motor, pedido=pedido, ppp=ppp, formato=formato,
                tipos=[d.tipo for d in documentos], paginas=sum(len(d.referencia) for d in documentos),
                total_ms=round(total, 2), documentos_ms=tiempos,
                etapas={k: round(v, 3) for k, v in datos.items()}, residencia=stats,
                recursos=uso, controles=controles)


def serie(raiz, modos, repeticiones, tipos, paginas, **config):
    documentos = [crear(raiz, tipo, paginas) for tipo in tipos]
    referencia = None
    for i in range(repeticiones):
        for modo in (modos[::-1] if i % 2 else modos):
            salida = raiz / f"{i}-{modo}"
            salida.mkdir()
            fila = medir(salida, documentos, modo=modo, **config)
            actual = fila["controles"]
            if referencia is None:
                referencia = actual
            if actual != referencia:
                raise ValueError("Cambió el resultado dentro de la serie")
            yield dict(repeticion=i + 1, **fila)


def comparar(filas):
    """Resume pares completos de la misma serie. p95 por rango más próximo."""
    grupos = {"frio": {}, "residente": {}}
    referencia = None
    for fila in filas:
        if fila["modo"] not in grupos:
            continue
        grupo = grupos[fila["modo"]]
        n = fila["repeticion"]
        if n in grupo:
            raise ValueError("Repetición duplicada")
        control = [fila[k] for k in ("tipos", "ppp", "motor", "pedido", "formato", "controles")]
        if referencia is None:
            referencia = control
        if control != referencia:
            raise ValueError("No se pueden comparar resultados distintos")
        if not all(c["paginas_validas"] and c["orden_valido"] and c["origen_valido"]
                   for c in fila["controles"]):
            raise ValueError("Control de páginas fallido")
        grupo[n] = fila
    if not grupos["frio"] or grupos["frio"].keys() != grupos["residente"].keys():
        raise ValueError("Pares incompletos")

    def resumen(grupo):
        lotes = sorted(f["total_ms"] for f in grupo.values())
        docs = sorted(t for f in grupo.values() for t in f["documentos_ms"])
        return dict(lotes=len(lotes), mediana_ms=median(lotes),
                    p95_ms=lotes[ceil(.95 * len(lotes)) - 1],
                    p95_documento_ms=docs[ceil(.95 * len(docs)) - 1],
                    mediana_arranque_ms=median(f["etapas"]["arranque_ms"] for f in grupo.values()))

    resultado = {k: resumen(g) for k, g in grupos.items()}
    resultado["ahorro_pct"] = [
        round(100 * (1 - grupos["residente"][n]["total_ms"] / base["total_ms"]), 2)
        for n, base in sorted(grupos["frio"].items())]
    return resultado


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("salida", type=Path)
    p.add_argument("--modo", choices=["matriz", "perfil", "pares", "memoria", "resumen"], default="matriz")
    p.add_argument("--motor", choices=["rapidocr", "tesseract"], default="rapidocr")
    p.add_argument("--pedido", choices=["cpu", "cuda", "auto"], default="cpu")
    p.add_argument("--ppp", type=int, default=200)
    p.add_argument("--paginas", type=int, default=1)
    p.add_argument("--tipo", default="escaneado")
    p.add_argument("--formato", choices=["txt", "pdf"], default="txt")
    p.add_argument("--repeticiones", type=int, default=1)
    args = vars(p.parse_args())
    destino, modo, tipo = (args.pop(k) for k in ("salida", "modo", "tipo"))
    if modo == "resumen":
        with destino.open(encoding="utf8") as f:
            print(json.dumps(comparar(map(json.loads, f)), indent=2))
        return
    if args["repeticiones"] < 1:
        p.error("Se necesita al menos una repetición")
    if modo != "matriz" and args["motor"] != "rapidocr":
        p.error("Las sondas requieren RapidOCR")
    if modo in ("pares", "memoria") and (args["paginas"] != 1 or args["pedido"] != "cpu"):
        p.error("Los pares requieren CPU y una página por documento")
    modos = ["frio", "residente"] if modo == "pares" else [modo]
    tipos = ["png", "jpeg", "escaneado", "mixto"] if modo in ("pares", "memoria") else [tipo]
    with TemporaryDirectory() as tmp, destino.open("x", encoding="utf8") as f:
        for fila in serie(Path(tmp), modos, tipos=tipos, **args):
            print(json.dumps(fila, ensure_ascii=False), file=f, flush=True)
            print(fila["repeticion"], fila["modo"], fila["total_ms"],
                  [(c["dispositivo"], c["errores"], c["orden_valido"]) for c in fila["controles"]],
                  flush=True)


if __name__ == "__main__":
    main()
