"""Muestreo del proceso de prueba, sus hijos y la tarjeta completa durante OCR.

Cronometrar la operación dentro del bloque. Los picos son máximos observados.
La suma RSS puede contar páginas compartidas varias veces. Un hijo que termina
entre muestras puede perder parte o todo su consumo. NVML usa su propia ventana
temporal para la actividad, que incluye otras aplicaciones. Para identificar el
proveedor efectivo hay que consultar la respuesta OCR. cpu_neta_s descuenta el
tiempo de CPU del hilo durante las lecturas, con la resolución del SO.
"""
from contextlib import ExitStack, contextmanager
import ctypes as c
import math
import os
import threading
import time


_MIB = 1 << 20


class _Memoria(c.Structure):
    # nvmlMemory_t (v1). El uso incluye memoria reservada por el controlador.
    _fields_ = [(campo, c.c_ulonglong) for campo in ("total", "free", "used")]


class _Actividad(c.Structure):
    _fields_ = [("gpu", c.c_uint), ("memory", c.c_uint)]


def _nvml(cierre):
    """Abre NVML sin crear un contexto CUDA ni lanzar procesos de sondeo."""
    try:
        lib = c.CDLL("nvml.dll" if os.name == "nt" else "libnvidia-ml.so.1")
        apagar = lib.nvmlShutdown
        if lib.nvmlInit_v2():
            return None, None
        cierre.callback(apagar)
        gpu = c.c_void_p()
        if lib.nvmlDeviceGetHandleByIndex_v2(0, c.byref(gpu)):
            return None, None
        nombre = c.create_string_buffer(128)
        lib.nvmlDeviceGetName(gpu, nombre, len(nombre))
        memoria = lib.nvmlDeviceGetMemoryInfo
        actividad = lib.nvmlDeviceGetUtilizationRates
    except (OSError, AttributeError):
        return None, None

    def leer():
        m, u = _Memoria(), _Actividad()
        if memoria(gpu, c.byref(m)):
            return None
        uso = None if actividad(gpu, c.byref(u)) else u.gpu
        return m.total, m.free, m.used, uso

    return nombre.value.decode("utf8", "replace") or None, leer


def _arbol(raiz, psutil, cpu):
    try:
        hijos = raiz.children(recursive=True)
    except psutil.Error:
        hijos = []
    rss = 0
    for p in (raiz, *hijos):
        try:
            with p.oneshot():
                tiempos = p.cpu_times()
                # Conservar el último contador de los hijos que ya terminaron.
                cpu[p.pid, p.create_time()] = tiempos.user + tiempos.system
                rss += p.memory_info().rss
        except psutil.Error:
            continue
    return rss


@contextmanager
def recursos(intervalo_s=0.1):
    """Devuelve métricas JSON al salir. Requiere psutil solo para medir."""
    if not math.isfinite(intervalo_s) or intervalo_s <= 0:
        raise ValueError("El intervalo debe ser positivo y finito")
    import psutil

    raiz = psutil.Process()
    detener = threading.Event()
    cpu = {}
    actividad = []
    with ExitStack() as cierre:
        nombre, leer_gpu = _nvml(cierre)
        datos = dict(
            alcance="RSS y CPU del árbol muestreado, incluidos el medidor y sus hijos. "
                    "Pueden perderse picos e hijos breves. GPU 0 global (NVML v1, "
                    "incluye reservas y otros procesos). 100 % CPU = un núcleo lógico.",
            intervalo_s=intervalo_s, muestras=0, rss_pico_mib=0,
            gpu_nombre=nombre, muestras_gpu=0, gpu_media_pct=None, gpu_pico_pct=None,
            vram_total_mib=None, vram_libre_inicio_mib=None, vram_inicio_mib=None,
            vram_pico_mib=None, vram_fin_mib=None,
        )

        def muestra():
            rss = round(_arbol(raiz, psutil, cpu) / _MIB, 2)
            inicial = datos["muestras"] == 0
            if inicial:
                datos["rss_inicio_mib"] = rss
            datos["muestras"] += 1
            datos["rss_fin_mib"] = rss
            datos["rss_pico_mib"] = max(datos["rss_pico_mib"], rss)
            lectura = leer_gpu() if leer_gpu else None
            if lectura is None:
                datos["vram_fin_mib"] = None
                return
            total, libre, usada, uso = lectura
            usada = round(usada / _MIB, 2)
            if inicial:
                datos["vram_libre_inicio_mib"] = round(libre / _MIB, 2)
                datos["vram_inicio_mib"] = usada
            elif uso is not None:
                actividad.append(uso)
            datos["muestras_gpu"] += 1
            datos["vram_total_mib"] = round(total / _MIB, 2)
            datos["vram_fin_mib"] = usada
            datos["vram_pico_mib"] = max(datos["vram_pico_mib"] or 0, usada)

        coste = 0

        def medir():
            nonlocal coste
            antes = time.thread_time()
            muestra()
            coste += time.thread_time() - antes

        def bucle():
            while not detener.wait(intervalo_s):
                medir()

        muestra()
        base = sum(cpu.values())
        inicio = time.perf_counter()
        hilo = threading.Thread(target=bucle, name="recursos-ocr")
        hilo.start()
        try:
            yield datos
        finally:
            detener.set()
            hilo.join()
            medir()
            duracion = time.perf_counter() - inicio
            segundos = sum(cpu.values()) - base
            datos["duracion_muestreo_s"] = round(duracion, 6)
            datos["cpu_s"] = round(segundos, 6)
            datos["cpu_muestreo_s"] = round(coste, 6)
            datos["cpu_neta_s"] = round(max(0, segundos - coste), 6)
            datos["cpu_media_pct"] = round(100 * segundos / duracion, 2) if duracion else None
            datos["muestras_actividad"] = len(actividad)
            if actividad:
                datos["gpu_media_pct"] = round(sum(actividad) / len(actividad), 2)
                datos["gpu_pico_pct"] = max(actividad)
