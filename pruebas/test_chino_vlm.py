"""Test the offline GLM and TongGu adapters without inference libraries."""

from contextlib import nullcontext
import os
from pathlib import Path
import runpy
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch


class VlmLocal(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, FILEX_MODELOS_CHINOS=str(self.raiz)))
        archivo = Path(__file__).resolve().parents[1] / "filex" / "ocr_chino_vlm.py"
        with patch.dict(sys.modules, {"torch": None, "transformers": None, "PIL": None}):
            self.cargar = runpy.run_path(str(archivo))["cargar"]
        self.torch = Mock(inference_mode=nullcontext)
        self.modelo = Mock(device=SimpleNamespace(type="cpu"))
        self.modelo.to.return_value.eval.return_value = self.modelo
        self.salida = MagicMock()
        self.modelo.generate.return_value = self.salida
        self.tokens = self.salida.__getitem__.return_value.tolist
        self.tokens.return_value = [12, 98]
        self.lector = Mock()
        self.lector.apply_chat_template.return_value.to.return_value = {
            "input_ids": SimpleNamespace(shape=(1, 7)), "pixel_values": Mock()}
        self.lector.decode.return_value = "書本"
        self.transformers = Mock(__version__="5.3.0")
        self.transformers.AutoProcessor.from_pretrained.return_value = self.lector
        self.clase = self.transformers.GlmOcrForConditionalGeneration
        self.clase.from_pretrained.return_value = self.modelo
        self.imagen = MagicMock()
        self.enterContext(patch.dict(sys.modules, {
            "torch": self.torch, "transformers": self.transformers,
            "PIL": SimpleNamespace(Image=self.imagen)}))

    def test_lectura_local(self):
        for motor, nombre in (("glm", "GLM-OCR"), ("tonggu", "TongGuOCR")):
            with self.subTest(motor=motor):
                ruta = self.raiz / "vlm" / motor
                ruta.mkdir(parents=True)
                with patch.object(sys, "path", list(sys.path)) as rutas:
                    antes = rutas.copy()
                    leer, meta = self.cargar(motor, "cpu")
                    self.assertEqual(antes, rutas)
                self.assertEqual(meta, dict(modelo=nombre, proveedor="cpu", idioma="multilingüe",
                                            version="5.3.0"))
                self.assertEqual(os.environ["HF_HUB_OFFLINE"], "1")
                self.transformers.AutoProcessor.from_pretrained.assert_called_with(
                    ruta, local_files_only=True, trust_remote_code=False)
                self.clase.from_pretrained.assert_called_with(
                    ruta, local_files_only=True, trust_remote_code=False, use_safetensors=True,
                    dtype=self.torch.float32)
                self.assertEqual(leer("muestra.png"), "書本")
                self.salida.__getitem__.assert_called_with((0, slice(7, None)))
                self.lector.decode.assert_called_with([12, 98], skip_special_tokens=True)

    def test_rechaza_truncamiento_y_salida_vacia(self):
        (self.raiz / "vlm/glm").mkdir(parents=True)
        leer, _ = self.cargar("glm", "cpu")
        self.tokens.return_value = [1] * 4096
        with self.assertRaisesRegex(ValueError, "límite"):
            leer("muestra.png")
        self.lector.decode.assert_not_called()
        self.tokens.return_value = [1]
        self.lector.decode.return_value = "  \n"
        with self.assertRaisesRegex(ValueError, "texto"):
            leer("muestra.png")
        self.clase.from_pretrained.assert_called_once()

    def test_rechaza_motor_dispositivo_y_pesos_ausentes(self):
        for par in [("../glm", "cpu"), ("glm", "auto")]:
            with self.assertRaises(ValueError):
                self.cargar(*par)
        with self.assertRaises(FileNotFoundError):
            self.cargar("glm", "cpu")
        self.clase.from_pretrained.assert_not_called()
        (self.raiz / "vlm/glm").mkdir(parents=True)
        self.modelo.device.type = "meta"
        with self.assertRaisesRegex(RuntimeError, "dispositivo"):
            self.cargar("glm", "cpu")
