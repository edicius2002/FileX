"""Tiempo, memoria y descarte de lotes de OCR sin motores ni tarjeta."""
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from scripts import medir_rendimiento_ocr as rendimiento
from scripts.comparar_ocr import gpu, sidecar


class MedicionOCR(unittest.TestCase):
    def test_mediana_y_p95_por_rango(self):
        ms = list(range(20, 0, -1))
        r = rendimiento.resumen(ms)
        self.assertEqual((r["n"], r["mediana_ms"], r["p95_ms"], r["primera_ms"]),
                         (20, 10.5, 19, 20))

    def test_memoria_suma_hijos_y_conserva_minimo_cero(self):
        padre, hijo = Mock(), Mock()
        padre.memory_info.return_value.rss = 4 << 20
        hijo.memory_info.return_value.rss = 3 << 20
        padre.children.return_value = [hijo]
        simulado = SimpleNamespace(Process=lambda pid: padre)
        with patch.dict("sys.modules", psutil=simulado), patch.object(
                gpu, "vram_libre_mib", return_value=0) as consultar:
            with rendimiento.memoria(1, False) as datos:
                pass
            self.assertEqual(datos["ram_max_mib"], 7)
            self.assertIsNone(datos["vram_libre_min_mib"])
            consultar.assert_not_called()
            with rendimiento.memoria(1, True) as datos:
                consultar.return_value = 200
            self.assertEqual(datos["vram_libre_min_mib"], 0)

    def medir(self, **cambios):
        self.reg = Mock()
        self.reg.obtener.return_value = SimpleNamespace(meta=dict(pid=1, proveedor="CPU"),
                                                       reciclados=0)
        r = dict(ok=True, dispositivo="cpu", proveedor="CPU", texto="privado", chars=7)
        self.reg.procesar.return_value = {**r, **cambios}
        with (patch.object(sidecar, "Registro", return_value=nullcontext(self.reg)) as self.registros,
              patch.object(rendimiento, "memoria", return_value=nullcontext(dict(muestras_ram=1)))):
            return rendimiento.medir("tesseract", "python", Path("prueba.png"), "cpu",
                                     rendimiento.LOTES, 20, float("inf"))

    def test_tres_arranques_y_veinte_lecturas_separadas(self):
        r = self.medir()
        self.assertTrue(r["completo"])
        self.assertEqual(self.registros.call_count, 3)
        self.assertEqual(self.reg.procesar.call_count, 81)
        self.assertEqual([lote["n"] for lote in r["lotes"]], [1, 10, 50])
        self.assertEqual(r["caliente"]["n"], 20)
        self.assertNotIn("privado", str(r))

    def test_descarta_lecturas_invalidas(self):
        for cambios in (dict(chars=0), dict(dispositivo="cuda"), dict(rechazada=True),
                        dict(proveedor="otro"), dict(ok=False)):
            with self.subTest(cambios=cambios):
                r = self.medir(**cambios)
                self.assertFalse(r["completo"])
                self.assertFalse(r["lotes"])
                self.assertNotIn("privado", str(r))

    def test_plazo_agotado_no_inicia_trabajador(self):
        with patch.object(sidecar, "Registro") as registro:
            r = rendimiento.medir("tesseract", "python", Path("prueba.png"), "cpu", (1,), 1, 0)
        self.assertFalse(r["completo"])
        self.assertEqual(r["error"], "TimeoutError")
        registro.assert_not_called()

    def test_no_arranca_cuda_si_no_hay_admision(self):
        reg = Mock()
        reg.admitir.return_value = SimpleNamespace(ok=False, libre_mib=None)
        with (patch.object(rendimiento.banco, "reservar", return_value=nullcontext()),
              patch.object(sidecar, "Registro", return_value=nullcontext(reg)),
              patch.object(sidecar, "megapixeles", return_value=0.55)):
            r = rendimiento.medir("rapidocr", "python", Path("prueba.png"), "cuda",
                                  (1,), 1, float("inf"))
        self.assertEqual(r["error"], "GpuOcupada")
        self.assertFalse(r["completo"])
        reg.obtener.assert_not_called()
