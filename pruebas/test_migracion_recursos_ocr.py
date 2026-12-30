"""Pruebas del medidor sin OCR, psutil, controladores ni GPU reales."""
from contextlib import nullcontext
import json
import sys
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from bench.migracion import recursos_ocr as medidor


MIB = 1 << 20


def proceso(pid, inicio, rss, cpu):
    return SimpleNamespace(
        pid=pid, create_time=lambda: inicio, oneshot=nullcontext,
        cpu_times=lambda: SimpleNamespace(user=cpu, system=0),
        memory_info=lambda: SimpleNamespace(rss=rss * MIB),
        children=Mock(return_value=[]),
    )


class RecursosOCR(unittest.TestCase):
    def setUp(self):
        self.raiz = proceso(1, 0, 32, 40)
        self.psutil = SimpleNamespace(Process=lambda: self.raiz, Error=ProcessLookupError)
        self.enterContext(patch.dict(sys.modules, psutil=self.psutil))

    def test_arbol_con_hijos_efimeros_y_pid_reutilizado(self):
        cpu = {}
        perdido = proceso(2, 2, 25, 1)
        perdido.cpu_times = Mock(side_effect=ProcessLookupError)
        self.raiz.children.side_effect = [
            [perdido, proceso(3, 5, 50, 2)],
            [proceso(3, 8, 16, 1)],
            [],
        ]
        rss = [medidor._arbol(self.raiz, self.psutil, cpu) / MIB for _ in range(3)]
        self.assertEqual(rss, [82, 48, 32])
        self.assertEqual(cpu, {(1, 0): 40, (3, 5): 2, (3, 8): 1})
        self.raiz.children.assert_called_with(recursive=True)

    def test_sin_nvml_cpu_incremental_y_json(self):
        self.raiz.children.side_effect = [[], [proceso(2, 2, 48, 3)]]
        with (patch.object(medidor.c, "CDLL", side_effect=OSError),
              patch.object(medidor.time, "thread_time", side_effect=[1, 1.25]),
              patch.object(medidor.time, "perf_counter", side_effect=[0, 2]),
              medidor.recursos(60) as datos):
            pass
        json.dumps(datos, allow_nan=False)
        self.assertEqual(datos["cpu_s"], 3)
        self.assertEqual(datos["cpu_media_pct"], 150)
        self.assertEqual(datos["cpu_muestreo_s"], 0.25)
        self.assertEqual(datos["cpu_neta_s"], 2.75)
        self.assertEqual(datos["rss_inicio_mib"], 32)
        self.assertEqual(datos["rss_fin_mib"], 80)
        self.assertEqual(datos["muestras_gpu"], 0)
        for clave in ("gpu_nombre", "vram_pico_mib", "gpu_media_pct", "gpu_pico_pct"):
            self.assertIsNone(datos[clave])

    def test_picos_y_cierre_aun_si_falla_el_trabajo(self):
        leido = threading.Event()
        principal = threading.current_thread()
        hijo = proceso(2, 2, 128, 1)
        self.raiz.children.side_effect = lambda **kw: (
            [] if threading.current_thread() is principal else [hijo])

        def gpu():
            if threading.current_thread() is not principal:
                leido.set()
                return 8000 * MIB, 3000 * MIB, 5000 * MIB, 60
            if not leido.is_set():
                return 8000 * MIB, 6000 * MIB, 2000 * MIB, 99
            return 8000 * MIB, 5900 * MIB, 2100 * MIB, None

        with (patch.object(medidor, "_nvml", return_value=("GPU de prueba", gpu)),
              self.assertRaisesRegex(RuntimeError, "interrumpido"),
              medidor.recursos(0.01) as datos):
            self.assertTrue(leido.wait(2))
            raise RuntimeError("interrumpido")
        self.assertFalse(any(h.name == "recursos-ocr" for h in threading.enumerate()))
        self.assertEqual(datos["rss_pico_mib"], 160)
        self.assertEqual(datos["rss_fin_mib"], 32)
        self.assertEqual(datos["cpu_s"], 1)
        self.assertEqual(datos["vram_libre_inicio_mib"], 6000)
        self.assertEqual(datos["vram_inicio_mib"], 2000)
        self.assertEqual(datos["vram_pico_mib"], 5000)
        self.assertEqual(datos["vram_fin_mib"], 2100)
        self.assertEqual(datos["gpu_pico_pct"], 60)
        self.assertEqual(datos["gpu_media_pct"], 60)
        self.assertEqual(datos["muestras_gpu"], datos["muestras"])

    def test_nvml_se_cierra_si_no_hay_tarjeta(self):
        lib = Mock()
        lib.nvmlInit_v2.return_value = 0
        lib.nvmlDeviceGetHandleByIndex_v2.return_value = 6
        with patch.object(medidor.c, "CDLL", return_value=lib), medidor.recursos(60) as datos:
            pass
        lib.nvmlShutdown.assert_called_once_with()
        self.assertEqual(datos["muestras_gpu"], 0)

    def test_intervalo_invalido(self):
        for valor in (0, -1, float("nan"), float("inf")):
            with self.subTest(valor=valor), self.assertRaises(ValueError), medidor.recursos(valor):
                self.fail("no debió iniciarse el muestreo")
