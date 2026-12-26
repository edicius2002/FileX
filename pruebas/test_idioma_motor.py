"""Idioma efectivo, pesos y protocolo sin depender de instalaciones de OCR."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from filex import sidecar


class IdiomaMotor(unittest.TestCase):
    def test_trabajador_carga_idiomas_con_ruta_segura_sin_paquete(self):
        with TemporaryDirectory() as tmp:
            entorno = dict(os.environ, PYTHONSAFEPATH="1", PYTHONPATH=tmp)
            resultado = subprocess.run(
                [sys.executable, "-X", "utf8", str(Path(sidecar.__file__).resolve()),
                 "--trabajador", "tesseract", "cpu", "--help"],
                cwd=tmp, env=entorno, stdin=subprocess.DEVNULL,
                capture_output=True, timeout=30)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn(b"zh-Hant+en", resultado.stdout)

    def setUp(self):
        # El gancho real de auditoría no se puede retirar al acabar una prueba.
        self.enterContext(patch.object(sys, "addaudithook"))
        self.instalacion = self.enterContext(patch.object(sidecar, "_instalacion", return_value={}))

    def leer(self, motor, idioma):
        orden = json.dumps({"orden": "ocr", "ruta": "muestra.png"})
        with patch.object(sys, "stdin", io.StringIO(orden)), \
                patch.object(sys, "stdout", io.StringIO()) as salida:
            sidecar._trabajador(motor, "cpu", idioma, perfil=True)
        inicio, resultado = map(json.loads, salida.getvalue().splitlines())
        self.assertEqual(resultado["texto"], "中文")
        return inicio["idioma"]

    def test_tesseract_exige_y_firma_solo_los_idiomas_que_usa(self):
        self.enterContext(patch.object(sidecar, "buscar_tesseract", return_value="tesseract"))
        ejecutar = self.enterContext(patch.object(subprocess, "check_output"))
        self.enterContext(patch.dict(os.environ, TESSDATA_PREFIX=""))
        for idioma, codigos in (("auto", "spa+eng"), ("es", "spa"), ("en", "eng"),
                                ("zh-Hans", "chi_sim"), ("zh-Hant+en", "chi_tra+eng")):
            with self.subTest(idioma=idioma):
                ejecutar.side_effect = ["tesseract 5", codigos.replace("+", "\n"), "中文"]
                self.assertEqual(self.leer("tesseract", idioma), codigos)
                argv = ejecutar.call_args.args[0]
                self.assertEqual(argv[argv.index("-l") + 1], codigos)
                pesos = {c: Path(sys.prefix, "tessdata", c + ".traineddata")
                         for c in codigos.split("+")}
                self.instalacion.assert_called_with({"tesseract": "tesseract", **pesos}, [])

    def test_tesseract_rechaza_mezcla_incompleta_antes_de_leer(self):
        with patch.object(sidecar, "buscar_tesseract", return_value="tesseract"), \
                patch.object(subprocess, "check_output", side_effect=["tesseract 5", "spa\neng"]):
            with self.assertRaisesRegex(FileNotFoundError, "chi_sim"):
                self.leer("tesseract", "zh-Hans+en")
        self.instalacion.assert_not_called()

    def test_easyocr_elige_el_reconocedor_local_y_prohibe_descargas(self):
        torch, easyocr = Mock(), Mock()
        torch.cuda.is_available.return_value = False
        easyocr.__version__ = "prueba"
        easyocr.Reader.return_value.device = "cpu"
        easyocr.Reader.return_value.readtext.return_value = [([], "中文", 1)]
        self.enterContext(patch.dict(sys.modules, torch=torch, easyocr=easyocr))
        self.enterContext(patch.dict(os.environ, EASYOCR_MODULE_PATH="local"))
        for idioma, codigos, modelo in (
                ("auto", "es+en", "latin_g2.pth"), ("es", "es", "latin_g2.pth"),
                ("en", "en", "english_g2.pth"), ("zh-Hans+en", "ch_sim+en", "zh_sim_g2.pth"),
                ("zh-Hant", "ch_tra", "chinese.pth")):
            with self.subTest(idioma=idioma):
                self.assertEqual(self.leer("easyocr", idioma), codigos)
                args, kwargs = easyocr.Reader.call_args
                self.assertEqual(args[0], codigos.split("+"))
                self.assertIs(kwargs["download_enabled"], False)
                self.assertEqual(kwargs["model_storage_directory"], os.path.join("local", "model"))
                self.assertEqual(self.instalacion.call_args.args[0], {
                    p: os.path.join("local", "model", p) for p in ("craft_mlt_25k.pth", modelo)})

    def test_solo_se_pasan_opciones_cerradas_a_motores_configurables(self):
        with patch.object(subprocess, "Popen") as lanzar:
            for valor in ("../chi_sim", "--perfil-local", "spa+eng", None, ["es"]):
                with self.assertRaises(ValueError):
                    sidecar.Trabajador("tesseract", "cpu", idioma=valor)
            lanzar.assert_not_called()
            for motor in ("tesseract", "easyocr", "rapidocr", "paddleocr"):
                t = sidecar.Trabajador(motor, "cpu", cwd=".", idioma="zh-Hans+en", perfil_local=True)
                with patch.object(t, "_drenar_stderr"), \
                        patch.object(t, "_leer_linea", return_value={"evento": "listo"}):
                    t.arrancar()
                argv = lanzar.call_args.args[0]
                opciones = ["--idioma", "zh-Hans+en"] if motor in ("tesseract", "easyocr") else []
                self.assertEqual(argv[argv.index("--trabajador") + 1:],
                                 [motor, "cpu", *opciones, "--perfil-local"])


if __name__ == "__main__":
    unittest.main()
