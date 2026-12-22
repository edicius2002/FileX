"""Compara los trabajadores OCR de FileX con las referencias del clon.

Ejemplo desde la raíz del clon:
python scripts/comparar_ocr.py --motor paddleocr=.venv-ocr-paddle/Scripts/python.exe --motor rapidocr=.venv-ocr/Scripts/python.exe --repeticiones 3 --completo

Requiere los PDF de Git LFS, Ghostscript y modelos preparados previamente.
El JSON de stdout no incluye el texto reconocido, las rutas ni los originales.
El arranque se mide por separado. La mediana incluye la primera inferencia,
sin rasterizado ni evaluación del texto. El CER medio da igual peso a cada PDF.
"""

import argparse
from contextlib import contextmanager
import hashlib
import json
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

from filex import gpu, sidecar  # noqa: E402
from d4_texto import BLOQUES  # noqa: E402
import ocr_eval  # noqa: E402


REFERENCIAS = {
    "legado": ocr_eval.norm_acentos(ocr_eval.REFERENCIA),
    "d4": ocr_eval.norm_acentos(" ".join(l for bloque in BLOQUES.values() for l in bloque)),
}
# Los tres controles históricos, la página acentuada y tres regresiones de B11.
SELECCION = {"patologico_escaneado", "escaneado_d1", "escaneado_d2", "escaneado_d4",
             "escaneado_d4a", "escaneado_d4f", "realista_d5e"}


def preparar(gs, base, completo):
    indice = BENCH / "salidas-ocr-produccion" / "img_b11" / "indice.json"
    muestras = []
    for fila in json.loads(indice.read_text(encoding="utf-8")):
        doc, familia, ppp = fila["doc"], fila["referencia"], fila["ppp_nativos"]
        if familia not in REFERENCIAS or not (completo or doc in SELECCION):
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
        muestras.append(dict(doc=doc, ppp=ppp, familia=familia,
                             sha256=hashlib.sha256(datos).hexdigest()))
    if len(muestras) != (20 if completo else len(SELECCION)) or len(
            {m["doc"] for m in muestras}) != len(muestras):
        raise ValueError("El índice B11 no contiene todas las páginas esperadas")
    return muestras


def distancia(familia, texto):
    # Equivale al CER global canónico de ocr_eval, sin la búsqueda costosa por frases.
    ref = REFERENCIAS[familia]
    reconocido = ocr_eval.norm_acentos(texto)
    cambios = ocr_eval.lev(ref, reconocido)
    return dict(chars_ref=len(ref), chars_salida=len(reconocido), distancia=cambios,
                cer_pct=round(100 * cambios / len(ref), 1))


@contextmanager
def reservar(dispositivo):
    if dispositivo == "cpu":
        yield
        return
    candado = gpu.Lock("comparar-ocr")
    if not candado.tomar(espera=5):
        raise gpu.GpuOcupada("ocupada")
    try:
        gpu.guardia()
        libre = gpu.vram_libre_mib()
        if libre is None or libre < gpu.LIBRE_MIN_MIB:
            raise gpu.GpuOcupada("memoria insuficiente o desconocida")
        yield
    finally:
        candado.soltar()


def medir(motor, python, base, muestras, repeticiones, dispositivo):
    resultado = dict(motor=motor, dispositivo=dispositivo, completo=False, filas=[])
    proveedor = ("CUDAExecutionProvider" if dispositivo == "cuda" else
                 "CPUExecutionProvider" if motor == "rapidocr" else "cpu")
    try:
        with reservar(dispositivo), sidecar.Registro(python=str(python)) as reg:
            if dispositivo == "cuda":
                mayor = max(sidecar.megapixeles(str(base / (m["doc"] + ".png")))
                            for m in muestras)
                d = reg.admitir(motor, mayor, dispositivo)
                if not d.ok or d.libre_mib is None:
                    raise gpu.GpuOcupada("la mayor muestra no cabe en la GPU")
            t = time.perf_counter()
            reg.obtener(motor, dispositivo)
            resultado["arranque_ms"] = round(1000 * (time.perf_counter() - t), 1)
            for muestra in muestras:
                doc = muestra["doc"]
                mediciones = []
                for _ in range(repeticiones):
                    t = time.perf_counter()
                    r = reg.procesar(motor, str(base / (doc + ".png")), dispositivo=dispositivo)
                    ms = 1000 * (time.perf_counter() - t)
                    if (not r.get("ok") or r.get("dispositivo") != dispositivo or
                            str(r.get("proveedor")).lower() != proveedor.lower() or
                            not isinstance(r.get("texto"), str) or r.get("chars") != len(r["texto"])):
                        resultado["error"] = f"Fallo de inferencia {dispositivo} en {doc}"
                        return resultado
                    for campo in ("proveedor", "modelo", "version", "idioma"):
                        resultado[campo] = r.get(campo)
                    mediciones.append(dict(ms=round(ms, 1),
                                           **distancia(muestra["familia"], r["texto"])))
                resultado["filas"].append(dict(doc=doc, mediciones=mediciones))
    except (OSError, sidecar.ErrorTrabajador, ValueError, KeyError, gpu.GpuOcupada,
            subprocess.SubprocessError) as exc:
        resultado["error"] = type(exc).__name__
        return resultado
    todas = [m for f in resultado["filas"] for m in f["mediciones"]]
    resultado.update(completo=True, mediana_ms=statistics.median(m["ms"] for m in todas),
                     cer_medio_pct=round(statistics.mean(
                         100 * m["distancia"] / m["chars_ref"] for m in todas), 2))
    return resultado


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--motor", action="append", required=True, metavar="NOMBRE=PYTHON")
    p.add_argument("--completo", action="store_true", help="Los 20 PDF con referencia fiable")
    p.add_argument("--repeticiones", type=int, default=1)
    p.add_argument("--dispositivo", choices=("cpu", "cuda"), default="cpu",
                   help="CUDA solo para RapidOCR, sin sustitución por CPU")
    p.add_argument("--gs", help="Ejecutable de Ghostscript")
    args = p.parse_args()
    if args.repeticiones < 1:
        p.error("--repeticiones debe ser un entero positivo")
    motores = {}
    for par in args.motor:
        nombre, _, ruta = par.partition("=")
        if nombre not in ("rapidocr", "paddleocr", "tesseract", "easyocr") or nombre in motores:
            p.error(f"Motor desconocido o duplicado: {nombre}")
        if not Path(ruta).is_file():
            p.error(f"Falta el intérprete de {nombre}")
        # En POSIX, resolver el enlace de bin/python saca al proceso de su entorno.
        motores[nombre] = Path(ruta).absolute()
    if args.dispositivo == "cuda" and set(motores) != {"rapidocr"}:
        p.error("--dispositivo cuda admite únicamente rapidocr")
    local = RAIZ / ".venv-motores" / "Library" / "bin" / "gswin64c.exe"
    gs = args.gs or (str(local) if local.is_file() else shutil.which("gswin64c") or shutil.which("gs"))
    if not gs:
        p.error("Indica el ejecutable de Ghostscript mediante --gs")
    try:
        version = subprocess.check_output([gs, "--version"], text=True, timeout=20).strip()
        with tempfile.TemporaryDirectory(prefix="filex-cer-") as carpeta:
            base = Path(carpeta)
            muestras = preparar(gs, base, args.completo)
            resultados = [medir(m, py, base, muestras, args.repeticiones, args.dispositivo)
                          for m, py in motores.items()]
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        p.error(str(exc))
    print(json.dumps(dict(metrica="acentos", ghostscript=version, repeticiones=args.repeticiones,
                          muestras=muestras, resultados=resultados), indent=2))
    return 0 if all(r["completo"] for r in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
