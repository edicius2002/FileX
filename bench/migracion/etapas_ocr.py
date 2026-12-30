"""Sonda para el proceso RapidOCR de R6. Solo se ejecuta en el banco."""
from collections import Counter
import json
from pathlib import Path
import runpy
import sys
from time import perf_counter
from types import SimpleNamespace


def instrumentar(totales):
    from onnxruntime import InferenceSession
    from rapidocr import RapidOCR

    def medir(clase, nombre, clave):
        metodo = getattr(clase, nombre)

        def ejecutar(*args, **kwargs):
            inicio = perf_counter()
            resultado = metodo(*args, **kwargs)
            totales[clave] += (perf_counter() - inicio) * 1000
            if nombre == "run":
                # ONNX Runtime devuelve matrices de CPU. Los bytes describen
                # la interfaz. No se infiere el tiempo de DMA ni de los kernels.
                entradas = args[2] if len(args) > 2 else kwargs["input_feed"]
                totales["bytes_entrada"] += sum(x.nbytes for x in entradas.values())
                totales["bytes_salida"] += sum(x.nbytes for x in resultado)
                totales["llamadas_ort"] += 1
            return resultado

        setattr(clase, nombre, ejecutar)

    medir(RapidOCR, "__call__", "rapid_ms")
    medir(RapidOCR, "run_ocr_steps", "pasos_ms")
    medir(RapidOCR, "build_final_output", "reconstruccion_ms")
    medir(InferenceSession, "run", "ort_ms")


def main():
    if sys.argv[1:] not in (["--trabajador", "rapidocr", d] for d in ("cuda", "cpu")):
        raise ValueError("Esta sonda solo admite RapidOCR sin perfiles")
    guion = Path(__file__).resolve().parents[2] / "filex" / "sidecar.py"
    trabajador = runpy.run_path(str(guion))["_trabajador"]
    totales = Counter()

    def enviar(respuesta, **kwargs):
        if respuesta.get("evento") == "listo":
            # Instalar después de la carga para conservar import_s y construccion_s.
            instrumentar(totales)
        elif respuesta.get("ok") and "texto" in respuesta:
            respuesta["r6"] = dict(totales)
            totales.clear()
        return json.dumps(respuesta, **kwargs)

    trabajador.__globals__["json"] = SimpleNamespace(loads=json.loads, dumps=enviar)
    trabajador("rapidocr", sys.argv[3])


if __name__ == "__main__":
    main()
