"""Compara los trabajadores OCR de FileX con las referencias del clon.

Ejemplo desde la raíz del clon:
python scripts/comparar_ocr.py --motor paddleocr=.venv-ocr-paddle/Scripts/python.exe --motor rapidocr=.venv-ocr/Scripts/python.exe --repeticiones 3 --completo

Requiere los PDF de Git LFS, Ghostscript y modelos preparados previamente.
El JSON de stdout no incluye el texto reconocido, las rutas ni los originales.
El arranque se mide por separado. La mediana y el p95 (rango más próximo)
incluyen la primera inferencia, sin rasterizado ni evaluación del texto.
El CER mediano y la peor página usan la media de las repeticiones por PDF.
El recuento de lecturas vacías incluye texto compuesto solo por espacios.
"""

import argparse
from contextlib import contextmanager
import hashlib
import json
import math
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time


RAIZ = Path(__file__).resolve().parents[1]
BENCH = RAIZ / "bench"
sys.path[:0] = [str(RAIZ), str(BENCH / "scripts"), str(BENCH / "salidas-corpus-d4")]

from filex import gpu, ocr, sidecar  # noqa: E402
from d4_texto import BLOQUES  # noqa: E402
import ocr_eval  # noqa: E402


REFERENCIAS = {
    "legado": ocr_eval.norm_acentos(ocr_eval.REFERENCIA),
    "d4": ocr_eval.norm_acentos(" ".join(l for bloque in BLOQUES.values() for l in bloque)),
}
# Los tres controles históricos, la página acentuada y tres regresiones de B11.
SELECCION = {"patologico_escaneado", "escaneado_d1", "escaneado_d2", "escaneado_d4",
             "escaneado_d4a", "escaneado_d4f", "realista_d5e"}
COMPLETA = SELECCION | {
    "escaneado_d3", "escaneado_d4b", "escaneado_d4c", "escaneado_d4e",
    "escaneado_d5", "escaneado_d5a", "escaneado_d5b", "escaneado_d5c",
    "patologico_d5a", "patologico_d5b", "patologico_d5e", "realista_d5a", "realista_d5b",
}
PROVEEDORES = {
    "cpu": {"rapidocr": "CPUExecutionProvider", "paddleocr": "cpu",
            "easyocr": "cpu", "tesseract": "CPU"},
    "cuda": ocr.PROVEEDORES_CUDA,
}


def preparar(gs, base, completo, max_mpx=None):
    indice = BENCH / "salidas-ocr-produccion" / "img_b11" / "indice.json"
    esperadas = COMPLETA if completo else SELECCION
    filas = [f for f in json.loads(indice.read_text(encoding="utf-8"))
             if f["doc"] in esperadas and f["referencia"] in REFERENCIAS]
    if len(filas) != len(esperadas) or {f["doc"] for f in filas} != esperadas:
        raise ValueError("El índice B11 no contiene todas las páginas esperadas")
    muestras = []
    for fila in filas:
        doc, familia, ppp = fila["doc"], fila["referencia"], fila["ppp_nativos"]
        mpx = fila["px_w"] * fila["px_h"] / 1e6
        if max_mpx is not None and mpx > max_mpx:
            continue
        pdf = RAIZ / "corpus" / "pdf" / (doc + ".pdf")
        with pdf.open("rb") as f:
            if f.read(5) != b"%PDF-":
                raise ValueError(f"Falta el PDF de {doc}. Comprueba Git LFS.")
        imagen = base / (doc + ".png")
        subprocess.run([gs, "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=pnggray",
                        f"-r{ppp}", "-dFirstPage=1", "-dLastPage=1",
                        f"-sOutputFile={imagen}", str(pdf)], stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, check=True, timeout=60)
        datos = imagen.read_bytes()
        if (int.from_bytes(datos[16:20], "big"), int.from_bytes(datos[20:24], "big")) != (
                fila["px_w"], fila["px_h"]):
            raise ValueError(f"Dimensiones distintas del índice B11 para {doc}")
        muestras.append(dict(doc=doc, ppp=ppp, familia=familia, mpx=mpx,
                             sha256=hashlib.sha256(datos).hexdigest()))
    if not muestras:
        raise ValueError("Ninguna página cumple el filtro --max-mpx")
    return muestras


def distancia(familia, texto):
    # Equivale al CER global canónico de ocr_eval, sin la búsqueda costosa por frases.
    ref = REFERENCIAS[familia]
    reconocido = ocr_eval.norm_acentos(texto)
    cambios = ocr_eval.lev(ref, reconocido)
    return dict(chars_ref=len(ref), chars_salida=len(reconocido), distancia=cambios,
                cer_pct=round(100 * cambios / len(ref), 1))


def _p95(valores):
    return sorted(valores)[math.ceil(0.95 * len(valores)) - 1]


def resumen(filas):
    todas = [m for f in filas for m in f["mediciones"]]
    tiempos = [m["ms"] for m in todas]
    siguientes = tiempos[1:]
    cer = {f["doc"]: statistics.mean(100 * m["distancia"] / m["chars_ref"]
                                      for m in f["mediciones"]) for f in filas}
    peor = max(cer, key=cer.get)
    return dict(mediana_ms=statistics.median(tiempos), p95_ms=_p95(tiempos),
                primera_inferencia_ms=tiempos[0],
                mediana_siguientes_ms=statistics.median(siguientes) if siguientes else None,
                p95_siguientes_ms=_p95(siguientes) if siguientes else None,
                cer_medio_pct=round(statistics.mean(cer.values()), 2),
                cer_mediano_pct=round(statistics.median(cer.values()), 2),
                peor_doc=peor, peor_cer_pct=round(cer[peor], 2),
                lecturas_vacias=sum(m["vacia"] for m in todas))


@contextmanager
def reservar(dispositivo, espera=0):
    if dispositivo == "cpu":
        yield
        return
    limite = time.monotonic() + espera
    while True:
        candado = gpu.Lock("comparar-ocr")
        try:
            if not candado.tomar(espera=0):
                raise gpu.GpuOcupada("ocupada")
            try:
                gpu.guardia()
                libre = gpu.vram_libre_mib()
                if libre is None or libre < gpu.LIBRE_MIN_MIB:
                    raise gpu.GpuOcupada("memoria insuficiente o desconocida")
            except BaseException:
                candado.soltar()
                raise
            break
        except gpu.GpuOcupada:
            restante = limite - time.monotonic()
            if restante <= 0:
                raise
            # Nunca retener el candado mientras otro proceso usa la tarjeta.
            time.sleep(min(restante, 5))
    try:
        yield
    finally:
        candado.soltar()


def _fallo_lectura(r, dispositivo, proveedor):
    """Separa admisión, inferencia y contrato sin volcar texto ni errores crudos."""
    if r.get("rechazada"):
        causa = "admision"
    elif not r.get("ok"):
        causa = "inferencia"
    elif r.get("dispositivo") != dispositivo or str(r.get("proveedor")).lower() != proveedor.lower():
        causa = "proveedor"
    elif not isinstance(r.get("texto"), str) or r.get("chars") != len(r["texto"]):
        causa = "respuesta"
    else:
        return None
    datos = dict(causa=causa)
    decision = r.get("decision")
    if isinstance(decision, dict):
        for clave in ("libre_MiB", "coste_previsto_MiB", "margen_MiB"):
            valor = decision.get(clave)
            if type(valor) in (int, float) and math.isfinite(valor):
                datos[clave] = valor
    return datos


def medir(motor, python, base, muestras, repeticiones, dispositivo, espera=0, evaluar=None):
    resultado = dict(motor=motor, dispositivo=dispositivo, completo=False, filas=[])
    proveedor = PROVEEDORES[dispositivo].get(motor)
    if not proveedor or not muestras or repeticiones < 1:
        raise ValueError("Combinación, muestras o repeticiones no válidas")
    try:
        with reservar(dispositivo, espera), sidecar.Registro(python=str(python)) as reg:
            if dispositivo == "cuda":
                mayor = max(sidecar.megapixeles(str(base / (m["doc"] + ".png")))
                            for m in muestras)
                d = reg.admitir(motor, mayor, dispositivo)
                resultado["libre_inicio_mib"] = d.libre_mib
                if not d.ok or d.libre_mib is None:
                    raise gpu.GpuOcupada("la mayor muestra no cabe en la GPU")
            t = time.perf_counter()
            trabajador = reg.obtener(motor, dispositivo)
            resultado["arranque_ms"] = round(1000 * (time.perf_counter() - t), 1)
            if dispositivo == "cuda" and trabajador.meta.get("proveedor") != proveedor:
                resultado["error"] = f"El trabajador no confirmó {proveedor}"
                return resultado
            for muestra in muestras:
                doc = muestra["doc"]
                mediciones = []
                for _ in range(repeticiones):
                    t = time.perf_counter()
                    r = reg.procesar(motor, str(base / (doc + ".png")), dispositivo=dispositivo)
                    ms = 1000 * (time.perf_counter() - t)
                    fallo = _fallo_lectura(r, dispositivo, proveedor)
                    if fallo:
                        resultado["error"] = f"Fallo de lectura {dispositivo} en {doc}"
                        resultado["diagnostico"] = fallo
                        return resultado
                    for campo in ("proveedor", "modelo", "version", "idioma"):
                        resultado[campo] = r.get(campo)
                    pico = r.get("pico_asignado_mib")
                    if type(pico) in (int, float) and math.isfinite(pico) and pico >= 0:
                        resultado["pico_asignado_mib"] = max(pico, resultado.get("pico_asignado_mib", 0))
                    metricas = (evaluar(muestra, r["texto"]) if evaluar else
                                distancia(muestra["familia"], r["texto"]))
                    mediciones.append(dict(ms=round(ms, 1), vacia=not r["texto"].strip(),
                                           **metricas))
                resultado["filas"].append(dict(doc=doc, mediciones=mediciones))
    except gpu.GpuOcupada:
        resultado.update(error="GpuOcupada", libre_mib=gpu.vram_libre_mib(),
                         minimo_mib=gpu.LIBRE_MIN_MIB)
        return resultado
    except (OSError, sidecar.ErrorTrabajador, ValueError, KeyError,
            subprocess.SubprocessError) as exc:
        resultado["error"] = type(exc).__name__
        return resultado
    resultado.update(completo=True, **resumen(resultado["filas"]))
    return resultado


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--motor", action="append", required=True, metavar="NOMBRE=PYTHON")
    p.add_argument("--completo", action="store_true", help="Los 20 PDF con referencia fiable")
    p.add_argument("--repeticiones", type=int, default=1)
    p.add_argument("--esperar-gpu", type=int, default=0, metavar="SEGUNDOS",
                   help="Espera máxima por motor antes de iniciar CUDA")
    p.add_argument("--max-mpx", type=float, help="Incluir solo páginas de hasta estos megapíxeles")
    p.add_argument("--dispositivo", choices=("cpu", "cuda"), default="cpu",
                   help="CUDA para RapidOCR, PaddleOCR y EasyOCR, sin sustitución por CPU")
    p.add_argument("--gs", help="Ejecutable de Ghostscript")
    args = p.parse_args()
    if args.repeticiones < 1:
        p.error("--repeticiones debe ser un entero positivo")
    if not 0 <= args.esperar_gpu <= 86400 or (args.esperar_gpu and args.dispositivo != "cuda"):
        p.error("--esperar-gpu requiere CUDA y un plazo de 0 a 86400 segundos")
    if args.max_mpx is not None and (not math.isfinite(args.max_mpx) or args.max_mpx <= 0):
        p.error("--max-mpx debe ser un número positivo finito")
    motores = {}
    for par in args.motor:
        nombre, _, ruta = par.partition("=")
        if nombre not in PROVEEDORES[args.dispositivo] or nombre in motores:
            p.error(f"Motor no admitido en {args.dispositivo} o duplicado: {nombre}")
        if not Path(ruta).is_file():
            p.error(f"Falta el intérprete de {nombre}")
        # En POSIX, resolver el enlace de bin/python saca al proceso de su entorno.
        motores[nombre] = Path(ruta).absolute()
    local = RAIZ / ".venv-motores" / "Library" / "bin" / "gswin64c.exe"
    gs = args.gs or (str(local) if local.is_file() else shutil.which("gswin64c") or shutil.which("gs"))
    if not gs:
        p.error("Indica el ejecutable de Ghostscript mediante --gs")
    try:
        version = subprocess.check_output([gs, "--version"], text=True, timeout=20).strip()
        with tempfile.TemporaryDirectory(prefix="filex-cer-") as carpeta:
            base = Path(carpeta)
            muestras = preparar(gs, base, args.completo, args.max_mpx)
            if args.dispositivo == "cuda":
                # La página mayor primero evita reservas crecientes en EasyOCR.
                muestras.sort(key=lambda m: -m["mpx"])
            resultados = [medir(m, py, base, muestras, args.repeticiones, args.dispositivo,
                                args.esperar_gpu)
                          for m, py in motores.items()]
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        p.error(str(exc))
    esperadas = COMPLETA if args.completo else SELECCION
    print(json.dumps(dict(metrica="acentos", ghostscript=version, repeticiones=args.repeticiones,
                          max_mpx=args.max_mpx, seleccion="completa" if args.completo else "rapida",
                          excluidos_mpx=sorted(esperadas - {m["doc"] for m in muestras}),
                          muestras=muestras, resultados=resultados), indent=2))
    return 0 if all(r["completo"] for r in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
