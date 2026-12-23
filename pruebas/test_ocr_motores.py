"""Límites de PDF y ciclo de vida de los motores, sin pesos, binarios ni GPU."""
import io
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from filex import ocr_pdf, sidecar


class Rasterizado(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory(prefix="ocr % ")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.pdf = self.base / "entrada.pdf"
        self.pdf.write_bytes(b"%PDF-1.4\n")
        self.gs = self.enterContext(patch.object(ocr_pdf, "_ghostscript", return_value="gs"))
        self.ejecutar = self.enterContext(patch.object(ocr_pdf.invocacion, "ejecutar"))

    def convertir(self, ppp=200):
        return ocr_pdf.rasterizar(self.pdf, self.base, timeout=30, ppp=ppp)

    def simular(self, numeros, ancho=5000):
        def generar(orden, cwd, timeout):
            self.assertEqual(timeout, 30)
            self.assertIn("-dSAFER", orden)
            self.assertIn("-dLastPage=100", orden)
            if "-dNODISPLAY" in orden:
                return Mock(ok=True, salida_txt=f"{len(numeros)}\n" + "5000\n10000\n" * min(100, len(numeros)))
            self.assertIn("-sOutputFile=pagina-%04d.png", orden)
            for n in numeros:
                Path(cwd, f"pagina-{n:04d}.png").write_bytes(
                    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
                    + ancho.to_bytes(4, "big") + (10000).to_bytes(4, "big"))
            return Mock(ok=True, salida_txt="")
        self.ejecutar.side_effect = generar

    def test_limite_y_orden(self):
        self.simular([2, 1])
        self.assertEqual([p.name for p in self.convertir()],
                         ["pagina-0001.png", "pagina-0002.png"])

    def test_hueco(self):
        self.simular([1, 3])
        with self.assertRaisesRegex(ValueError, "página 2"):
            self.convertir()

    def test_no_truncar(self):
        self.simular(range(1, 102))
        with self.assertRaisesRegex(ValueError, "100"):
            self.convertir()

    def test_dimensiones(self):
        self.simular([1], ancho=5001)
        with self.assertRaisesRegex(ValueError, "50 Mpx"):
            self.convertir()

    def test_vacio(self):
        self.simular([])
        with self.assertRaisesRegex(ValueError, "no produjo"):
            self.convertir()

    def test_no_lanzar_sin_validacion(self):
        for ppp in (71, 401):
            with self.assertRaisesRegex(ValueError, "ppp"):
                self.convertir(ppp)
        self.gs.return_value = None
        with self.assertRaisesRegex(ValueError, "Ghostscript"):
            self.convertir()
        self.pdf.write_bytes(b"otro")
        with self.assertRaisesRegex(ValueError, "cabecera"):
            self.convertir()
        self.ejecutar.assert_not_called()

    def test_agotado(self):
        self.ejecutar.return_value = Mock(ok=False, agotado=True)
        with self.assertRaisesRegex(ValueError, "tiempo"):
            self.convertir()

    def test_rechazo_antes_de_extraer_texto_o_generar_imagenes(self):
        for medidas in ("101\n", "1\n5001\n10000\n", "1\n32769\n1\n",
                        "11\n" + "5000\n10000\n" * 11, "1\n0\n200\n",
                        "1\n1e99\n1\n", "2\n1\n2\n", "privada\n"):
            with self.subTest(medidas=medidas):
                self.ejecutar.reset_mock()
                self.ejecutar.return_value = Mock(ok=True, salida_txt=medidas)
                with self.assertRaises(ValueError) as error:
                    ocr_pdf.preparar(self.pdf, self.base, timeout=30, ppp=200)
                self.assertNotIn("privada", str(error.exception))
                self.ejecutar.assert_called_once()
                orden = self.ejecutar.call_args.args[0]
                self.assertIn("-dNODISPLAY", orden)
                self.assertIn("-dSAFER", orden)
                self.assertNotIn(str(self.pdf), orden[-1])
                self.assertEqual(list(self.base.iterdir()), [self.pdf])


class OrdenLectura(unittest.TestCase):
    @staticmethod
    def caja(x, y, ancho=90):
        return [(x, y), (x + ancho, y), (x + ancho, y + 12), (x, y + 12)]

    def setUp(self):
        self.textos = [f"{lado} línea {i}" for i in range(4)
                       for lado in ("Primera", "Segunda")]
        self.cajas = [self.caja(x, 30 + i * 22 + x / 15)
                      for i in range(4) for x in (10, 140)]

    def leer(self, textos, cajas):
        return sidecar._leer_columnas(textos, cajas).splitlines()

    def test_columnas_inclinadas_con_cabecera_y_pie_de_ancho_completo(self):
        esperado = self.textos[::2] + self.textos[1::2]
        for x, ancho in ((10, 220), (75, 100)):
            with self.subTest(x=x):
                textos = ["Título"] + self.textos + ["Pie"]
                cajas = [self.caja(x, 0, ancho)] + self.cajas + [self.caja(10, 150, 220)]
                self.assertEqual(self.leer(textos, cajas), ["Título"] + esperado + ["Pie"])

    def test_una_columna_y_márgenes_con_sangrías(self):
        for sangria in (0, 25):
            cajas = [self.caja(10 + sangria * (i % 2), i * 22) for i in range(8)]
            self.assertEqual(self.leer(self.textos, cajas), self.textos)

    def test_tabla_de_importes_y_tabla_de_tres_columnas(self):
        tabla = [str(i) if i % 2 else s for i, s in enumerate(self.textos)]
        self.assertEqual(self.leer(tabla, self.cajas), tabla)
        cajas = [self.caja(x, i * 22) for i in range(4) for x in (10, 140, 270)]
        textos = [f"texto largo {i}" for i in range(len(cajas))]
        self.assertEqual(self.leer(textos, cajas), textos)

    def test_geometría_ambigua_o_ausente_no_pierde_texto(self):
        for caja in (None, [], self.caja(10, 55, 210), self.caja(float("nan"), 55)):
            self.assertEqual(self.leer(self.textos, self.cajas[:4] + [caja] + self.cajas[5:]),
                             self.textos)
        for cajas in (None, [], self.cajas[1:]):
            self.assertEqual(self.leer(self.textos, cajas), self.textos)


class Motores(unittest.TestCase):
    def test_easyocr_exige_modelos_cuda_y_registra_pico(self):
        torch, easy = Mock(), Mock()
        torch.cuda.is_available.return_value = True
        torch.cuda.max_memory_allocated.return_value = 32 * 2**20
        easy.__version__ = "test"
        lector = easy.Reader.return_value
        lector.device = "cuda"
        lector.detector.parameters.side_effect = lambda: iter([Mock(is_cuda=True)])
        lector.recognizer.parameters.side_effect = lambda: iter([Mock(is_cuda=False)])
        lector.readtext.return_value = [(OrdenLectura.caja(0, 0), "línea", 0.99)]
        with patch.dict(sys.modules, torch=torch, easyocr=easy):
            with self.assertRaisesRegex(RuntimeError, "ambos modelos"):
                sidecar._trabajador("easyocr", "cuda")
            lector.recognizer.parameters.side_effect = lambda: iter([Mock(is_cuda=True)])
            orden = json.dumps(dict(orden="ocr", ruta="imagen.png"))
            with patch.object(sys, "stdin", io.StringIO(orden)), \
                    patch.object(sys, "stdout", io.StringIO()) as salida:
                sidecar._trabajador("easyocr", "cuda")
            inicio, lectura = map(json.loads, salida.getvalue().splitlines())
            self.assertEqual(inicio["proveedor"], "cuda")
            self.assertEqual(lectura["pico_asignado_mib"], 32)
            self.assertEqual(lectura["texto"], "línea")
            lector.readtext.assert_called_once_with("imagen.png", detail=1, paragraph=False)

    def test_paddle_rechaza_cuda_sin_dispositivo(self):
        paddle, ocr = Mock(), Mock()
        paddle.device.is_compiled_with_cuda.return_value = True
        paddle.device.cuda.device_count.return_value = 0
        with TemporaryDirectory() as base, patch.object(sys, "prefix", base), \
                patch.dict(sys.modules, paddle=paddle, paddleocr=ocr), patch.dict(os.environ):
            for etapa in ("det", "rec"):
                Path(base, "modelos", f"PP-OCRv6_small_{etapa}").mkdir(parents=True)
            with self.assertRaisesRegex(RuntimeError, "CUDA"):
                sidecar._trabajador("paddleocr", "cuda")
            ocr.PaddleOCR.assert_not_called()

    def test_tesseract_sin_consultar_gpu(self):
        with sidecar.Registro(vram_libre=Mock(side_effect=AssertionError)) as reg:
            self.assertTrue(reg.admitir("tesseract", 1, "cpu").ok)
            with self.assertRaisesRegex(ValueError, "CPU"):
                reg.admitir("tesseract", 1, "cuda")

    def test_limpia_residente_muerto_y_arranque_fallido(self):
        muerto, nuevo = Mock(ultimo_uso=1), Mock()
        muerto.vivo.return_value = False
        nuevo.arrancar.side_effect = sidecar.ErrorTrabajador("fallo")
        with sidecar.Registro(fabrica=lambda *_: nuevo, reloj=lambda: 2) as reg:
            reg.residentes["rapidocr", "cpu"] = muerto
            with self.assertRaises(sidecar.ErrorTrabajador):
                reg.obtener("rapidocr", "cpu")
            self.assertFalse(reg.residentes)
        muerto.cerrar.assert_called_once()
        nuevo.cerrar.assert_called_once()

    def test_ignora_mensajes_ajenos_incluso_json(self):
        t = sidecar.Trabajador("rapidocr", "cpu")
        t.proc = Mock(stdout=io.BytesIO(b'info\n["log"]\n{"ruido":1}\n{"ok":true}\n'))
        self.assertEqual(t._leer_linea(5), {"ok": True})
        self.assertEqual(t.intrusas, 3)


if __name__ == "__main__":
    unittest.main()
