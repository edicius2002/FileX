"""Cálculos del medidor de Chromium sin dependencias de navegador."""
import unittest

from bench.migracion.ronda5_ui import resumen, tiempos


class MedidasInterfaz(unittest.TestCase):
    def test_cierre_en_segundos_y_notificacion_en_milisegundos(self):
        job = dict(estado="completed", creado=1_800_000_000, fin=1_800_000_000.125)
        medida = tiempos(job, 1_800_000_000_200, 1_800_000_000_225)
        self.assertEqual(medida, dict(trabajo_ms=125, espera_respuesta_ms=75, notificacion_ms=100))

    def test_descarta_cierre_invalido(self):
        job = dict(estado="completed", creado=1.0, fin=1.125)
        for cambios, respuesta, visible in [
            (dict(estado="working"), 1200, 1220),
            (dict(fin=0.5), 1200, 1220),
            (dict(fin=1125), 1200, 1220),
            ({}, 1124, 1220),
            ({}, 1200, 1198),
        ]:
            with self.subTest(cambios=cambios, respuesta=respuesta, visible=visible):
                with self.assertRaises(ValueError):
                    tiempos(job | cambios, respuesta, visible)

    def test_p95_por_fase_y_tamano_sin_calentamiento(self):
        def fila(ms, fase="frio", n=10, calentar=False):
            return dict(dom_ms=ms, fase=fase, n=n, calentar=calentar)

        filas = [fila(i) for i in reversed(range(1, 21))]
        filas.extend([fila(500, calentar=True), fila(1, fase="caliente"), fila(99, n=100)])
        frio, caliente, grande = resumen(filas)
        self.assertEqual(frio["muestras"], 20)
        self.assertEqual(frio["dom_ms"], dict(mediana=10.5, p95=19))
        self.assertEqual(caliente["dom_ms"]["p95"], 1)
        self.assertEqual(grande["dom_ms"]["p95"], 99)
