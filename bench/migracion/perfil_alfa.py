"""Measure the bounded PNG and WebP readers on the synchronous I2 path."""
from contextlib import contextmanager
from time import perf_counter_ns
from unittest.mock import patch

from filex import verificador


class _Archivo:
    """Both bounded readers use a single read on the original binary stream."""

    def __init__(self, abrir, ruta, fila):
        self.fila = fila
        self.archivo = self._medir(abrir, ruta, "rb")

    def _medir(self, funcion, *args):
        inicio = perf_counter_ns()
        try:
            return funcion(*args)
        finally:
            self.fila["lectura_ms"] += (perf_counter_ns() - inicio) / 1e6

    def __enter__(self):
        self.flujo = self.archivo.__enter__()
        return self

    def read(self, tam):
        bloque = self._medir(self.flujo.read, tam)
        self.fila["bytes_leidos"] += len(bloque)
        return bloque

    def __exit__(self, *args):
        return self._medir(self.archivo.__exit__, *args)


@contextmanager
def perfil_alfa():
    """Accumulate actual I2 reader calls in a single-threaded trial.

    Skipped readers leave zeroes. lectura_ms covers open, read and close.
    decodificacion_ms is the remainder of reader wall time, including header
    and budget checks, in-memory copies, alpha analysis and profiling overhead.
    errores preserves the verifier's own reasons, including ambiguous ones.
    """
    datos = {fmt: dict(llamadas=0, total_ms=0.0, lectura_ms=0.0, bytes_leidos=0,
                       decodificacion_ms=0.0, errores=[]) for fmt in ("png", "webp")}
    original = verificador._medir_alfa_i2
    abrir = getattr(verificador, "open", open)
    activo = None

    def apertura(*args, **kwargs):
        if activo is not None and args == (activo[0], "rb") and not kwargs:
            return _Archivo(abrir, *activo)
        return abrir(*args, **kwargs)

    def medir(ruta, sonda, lector, **opciones):
        if lector is verificador._alfa_min_png:
            fila = datos["png"]
        elif lector is verificador._alfa_min_webp:
            fila = datos["webp"]
        else:
            return original(ruta, sonda, lector, **opciones)

        def cronometrar(*args, **kwargs):
            nonlocal activo
            fila["llamadas"] += 1
            activo = ruta, fila
            inicio = perf_counter_ns()
            try:
                return lector(*args, **kwargs)
            finally:
                fila["total_ms"] += (perf_counter_ns() - inicio) / 1e6
                fila["decodificacion_ms"] = fila["total_ms"] - fila["lectura_ms"]
                activo = None

        antes = fila["llamadas"]
        resultado = original(ruta, sonda, cronometrar, **opciones)
        if fila["llamadas"] != antes and resultado.get("alfa_no_evaluable") is not None:
            fila["errores"].append(resultado["alfa_no_evaluable"])
        return resultado

    with patch.object(verificador, "open", apertura, create=True), \
            patch.object(verificador, "_medir_alfa_i2", medir):
        yield datos
