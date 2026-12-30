"""R6. Préstamo de un trabajador entre llamadas secuenciales a ocr.reconocer.

Solo para un proceso de medida aislado. La sustitución de Registro es global,
aunque únicamente el hilo que abre la sesión participa en el préstamo.
"""

from contextlib import contextmanager
from threading import Lock, current_thread
from unittest.mock import patch

from filex import ocr, sidecar

_SESION = Lock()
_CPU = ("rapidocr", "cpu")


@contextmanager
def residencia():
    """Cuenta arranques efectivos, préstamos entre documentos y cierres de CPU.

    El plazo de inactividad se comprueba al pedir otra página, como en Registro.
    Al salir se cierra el último proceso incluso si el llamador falló.
    """
    hilo = current_thread()
    stats = dict(arranques=0, reutilizaciones=0, cierres=0)
    libre = None

    def cerrar():
        nonlocal libre
        if libre is not None:
            anterior, libre = libre, None
            anterior.cerrar()
            stats["cierres"] += 1

    class Registro(sidecar.Registro):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            # _leer usa una fábrica para idiomas explícitos y perfiles.
            self.simple = current_thread() is hilo and kwargs.keys() == {"python"}

        def obtener(self, motor, dispositivo="cuda"):
            nonlocal libre
            if not self.simple or (motor, dispositivo) != _CPU:
                return super().obtener(motor, dispositivo)
            prestado = None
            if _CPU not in self.residentes and libre is not None:
                if libre.python != self.python or libre.sobrantes():
                    cerrar()
                else:
                    prestado, libre = libre, None
                    self.residentes[_CPU] = prestado
            anterior = self.residentes.get(_CPU)
            try:
                # Conserva TTL, detección de muerte y limpieza si falla el arranque.
                actual = super().obtener(motor, dispositivo)
            finally:
                if anterior is not None and self.residentes.get(_CPU) is not anterior:
                    stats["cierres"] += 1
            if actual is not anterior:
                stats["arranques"] += 1
            elif actual is prestado:
                stats["reutilizaciones"] += 1
            return actual

        def __exit__(self, tipo, error, traza):
            nonlocal libre
            t = self.residentes.get(_CPU)
            if self.simple and t is not None:
                # _leer ya validó cada página y comprobó sobrantes antes de salir.
                if (tipo is None and libre is None
                        and t.meta.get("proveedor") == ocr.PROVEEDORES_CPU["rapidocr"]):
                    libre = self.residentes.pop(_CPU)
                else:
                    stats["cierres"] += 1
            super().__exit__(tipo, error, traza)

    if not _SESION.acquire(blocking=False):
        raise RuntimeError("ya hay una sesión de medida OCR")
    try:
        with patch.object(sidecar, "Registro", Registro):
            yield stats
    finally:
        try:
            cerrar()
        finally:
            _SESION.release()
