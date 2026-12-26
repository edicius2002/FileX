"""Vertical layout and ONNX adapter tests with simulated sessions."""

import hashlib
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from filex import ocr_chino_pp as pp


def caja(x, y, ancho=5, alto=20):
    return [(x, y), (x + ancho, y), (x + ancho, y + alto), (x, y + alto)]


class OrdenVertical(TestCase):
    def test_franjas_y_encabezado(self):
        palabras = ["乙", "像遺理總", "34", "甲", "1A"]
        cajas = [caja(0, 18), caja(3, 1, 30, 4), caja(4, 50, 20, 5),
                 caja(11, 20), caja(35, 50, 15, 5)]
        self.assertEqual(pp.vertical(palabras, cajas), "總理遺像\n甲\n乙\n1A\n34")

    def test_no_se_pierden_repeticiones_ni_se_truncan_cajas(self):
        self.assertEqual(pp.vertical([], []), "")
        self.assertEqual(pp.vertical(["重", "重"], [caja(3, 0), caja(3, 0)]), "重\n重")
        with self.assertRaises(ValueError):
            pp.vertical(["字"], [])


class Adaptador(TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.extra = self.base / "ppv5" / "models"
        self.extra.mkdir(parents=True)
        self.local = self.base / "models"
        self.local.mkdir()
        self.enterContext(patch.dict(os.environ, FILEX_MODELOS_CHINOS=str(self.base)))
        hashes = {}
        for nombre in pp._SHA:
            ruta = self.extra if "OCRv5" in nombre else self.local
            (ruta / nombre).write_bytes(nombre.encode())
            hashes[nombre] = hashlib.sha256(nombre.encode()).hexdigest()
        self.enterContext(patch.dict(pp._SHA, hashes))
        self.fabrica = Mock()
        self.lector = self.fabrica.return_value
        self.sesiones = [getattr(self.lector, "text_" + nombre).session.session
                         for nombre in ("det", "cls", "rec")]
        for sesion in self.sesiones:
            sesion.get_providers.return_value = ["CPUExecutionProvider"]
        self.ort = SimpleNamespace(__version__="test", preload_dlls=Mock())
        rapid = SimpleNamespace(__file__=str(self.base / "rapidocr.py"),
                                ModelType=str, OCRVersion=str, RapidOCR=self.fabrica)
        self.enterContext(patch.dict(sys.modules, rapidocr=rapid, onnxruntime=self.ort))

    def test_modelos_locales_y_r6_solo_para_el_detector_v6(self):
        for motor, det, rec in [("v6", "small", "small"), ("v6-server", "small", "server"),
                                ("v5-mobile", "mobile", "mobile")]:
            with self.subTest(motor=motor):
                leer, meta = pp.cargar(motor, "cpu")
                params = self.fabrica.call_args.kwargs["params"]
                self.assertEqual(params["Det.model_type"], det)
                self.assertEqual(params["Rec.model_type"], rec)
                self.assertEqual("Det.mean" in params, det == "small")
                self.assertFalse(params["EngineConfig.onnxruntime.use_cuda"])
                self.assertEqual(meta["idioma"], "multilingüe")
                self.assertEqual(meta["proveedor"], "CPUExecutionProvider")
                self.assertEqual(set(meta["providers"]), {"det", "cls", "rec"})
                self.lector.return_value = SimpleNamespace(txts=["乙", "甲"],
                    boxes=SimpleNamespace(tolist=lambda: [caja(0, 0), caja(8, 1)]))
                self.assertEqual(leer("ruta"), "甲\n乙")
                self.lector.return_value = SimpleNamespace(txts=None)
                self.assertEqual(leer("ruta"), "")
        self.ort.preload_dlls.assert_not_called()
        for sesion in self.sesiones:
            self.assertEqual(sesion.disable_fallback.call_count, 3)

    def test_no_arranca_con_pesos_erroneos_o_ausentes(self):
        peso = self.extra / "ch_PP-OCRv5_rec_server.onnx"
        peso.write_bytes(b"alterado")
        with self.assertRaises(ValueError):
            pp.cargar("v6-server", "cpu")
        peso.unlink()
        with self.assertRaises(FileNotFoundError):
            pp.cargar("v6-server", "cpu")
        self.fabrica.assert_not_called()

    def test_proveedor_incorrecto_e_invalido(self):
        self.sesiones[-1].get_providers.return_value = []
        with self.assertRaises(RuntimeError):
            pp.cargar("v6", "cpu")
        for motor, dispositivo in [("v5", "cpu"), ("v6", "auto")]:
            with self.assertRaises(ValueError):
                pp.cargar(motor, dispositivo)
