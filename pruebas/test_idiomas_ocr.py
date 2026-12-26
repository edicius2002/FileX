"""Parámetros, perfiles y capa de texto sin modelos externos."""

import hashlib
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch, Mock

from filex import gpu, ocr, ocr_pdf, ocr_perfil, sidecar
from filex.idiomas_ocr import IDIOMAS, resolver
from scripts.preparar_idiomas_ocr import instalar


class Idiomas(TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def test_validacion_antes_de_abrir_el_documento(self):
        for valor in ([], None, "chi_sim", "zh-Hans+spa", "../eng", "en --psm 7"):
            with self.subTest(valor=valor), self.assertRaisesRegex(ValueError, "idioma"):
                ocr.reconocer(None, "a.png", "b.txt", idioma=valor)
        for idioma in IDIOMAS:
            for motor in ocr.ENTORNOS:
                ocr.validar("a.png", "b.txt", idioma=idioma, motor=motor)
            self.assertEqual(resolver("rapidocr", idioma), "multilingüe")
            self.assertEqual(resolver("paddleocr", idioma), "multilingüe")

    def test_reintento_cpu_conserva_idioma(self):
        paginas = [ocr_pdf.Pagina(1, self.base / "p.png")]
        with patch.object(ocr, "_tarjeta", side_effect=gpu.GpuOcupada("ocupada")), \
                patch.object(ocr, "_leer", return_value=("書", [], None)) as leer:
            ocr._procesar(paginas, "rapidocr", "auto", 20, None, idioma="zh-Hant")
        leer.assert_called_once_with(paginas, "rapidocr", "cpu", 20, None, False, "zh-Hant", 200)

    def test_no_se_acepta_otro_idioma(self):
        paginas = [ocr_pdf.Pagina(1, self.base / "p.png")]
        with patch.object(sidecar, "Registro") as registro:
            registro.return_value.__enter__.return_value.procesar.return_value = dict(
                ok=True, dispositivo="cpu", proveedor="CPU", idioma="spa", texto="hola")
            with self.assertRaisesRegex(sidecar.ErrorTrabajador, "idioma"):
                ocr._leer(paginas, "tesseract", "cpu", 15, None, idioma="zh-Hant")
            self.assertEqual(registro.return_value.__enter__.return_value.procesar.call_args.kwargs["ppp"], 200)

    def test_control_de_lectura_chino_exige_ideograma(self):
        reg = Mock()
        reg.residentes = {("tesseract", "cpu"): Mock(meta={"instalacion": {"pesos": {"a": "b"}}})}
        reg.residentes["tesseract", "cpu"].sobrantes.return_value = []
        self.enterContext(patch.object(ocr_perfil, "_control", return_value=(self.base / "a", {})))
        guardar = self.enterContext(patch.object(ocr_perfil, "_guardar"))
        for texto in ("2026", "TEXTO 2026", "2026 年"):
            reg.procesar.return_value = dict(ok=True, motor="tesseract", dispositivo="cpu", version="5",
                proveedor="CPU", modelo="tesseract", idioma="chi_sim", texto=texto, chars=len(texto))
            args = (reg, "tesseract", "cpu", "CPU", 15, 200, "zh-Hans")
            if texto.endswith("年"):
                ocr_perfil.validar(*args)
                self.assertEqual(guardar.call_args.args[0]["idioma_pedido"], "zh-Hans")
            else:
                with self.assertRaises(sidecar.ErrorTrabajador):
                    ocr_perfil.validar(*args)
                guardar.assert_not_called()

    def test_pdf_copia_solo_los_pesos_pedidos_y_avisa_del_orden(self):
        exe = self.base / "tesseract.exe"
        datos = self.base / "tessdata"
        datos.mkdir()
        requeridos = {"chi_tra.traineddata", "eng.traineddata", "pdf.ttf"}
        for nombre in requeridos | {"spa.traineddata"}:
            (datos / nombre).write_bytes(b"test")
        trabajo = self.base / "trabajo"
        trabajo.mkdir()
        paginas = [ocr_pdf.Pagina(7, trabajo / "a.png")]
        self.enterContext(patch.object(ocr, "python_ocr", return_value=self.base / "Scripts/python.exe"))
        self.enterContext(patch.object(sidecar, "buscar_tesseract", return_value=exe))
        self.enterContext(patch.object(ocr_pdf, "texto_buscable", return_value={7: "12 圖書"}))
        ejecutar = self.enterContext(patch.object(ocr.invocacion, "ejecutar",
            return_value=SimpleNamespace(ok=True, salida_txt="5", agotado=False)))
        (trabajo / "buscable.pdf").write_bytes(b"pdf")
        (trabajo / "buscable.tsv").write_text(
            "level\tpage_num\tetc\n1\t1\t0\t0\t0\t0\t0\t0\t0\t0\t-1\t\n"
            "5\t1\t1\t1\t1\t1\t0\t0\t0\t0\t90\t圖書12\n", encoding="utf8")
        _, filas = ocr._buscable(paginas, trabajo, 200, 20, "zh-Hant+en")
        argv = ejecutar.call_args.args[0]
        self.assertEqual(argv[argv.index("-l") + 1], "chi_tra+eng")
        self.assertEqual({f.name for f in (trabajo / "tessdata").iterdir()}, requeridos)
        self.assertEqual(filas[0]["idioma"], "chi_tra+eng")
        self.assertIn("orden del texto", filas[0]["aviso"])
        self.assertNotIn("12", filas[0]["aviso"])

    def test_instalacion_local_rechaza_pesos_distintos(self):
        destino = self.base / "pesos"
        destino.mkdir()
        modelos = {"modelo": ("https://example.invalid", hashlib.sha256(b"ok").hexdigest())}
        with patch("scripts.preparar_idiomas_ocr.urlopen") as red:
            (self.base / "modelo").write_bytes(b"error")
            with self.assertRaises(ValueError):
                instalar([destino], modelos, self.base)
            self.assertFalse((destino / "modelo").exists())
            (self.base / "modelo").write_bytes(b"ok")
            instalar([destino], modelos, self.base)
            (destino / "modelo").write_bytes(b"local")
            with self.assertRaises(ValueError):
                instalar([destino], modelos, self.base)
            self.assertEqual((destino / "modelo").read_bytes(), b"local")
            red.assert_not_called()
