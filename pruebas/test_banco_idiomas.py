"""Contrato del banco multilingüe sin motores ni tarjeta gráfica."""
from contextlib import redirect_stdout
from importlib.util import find_spec
from io import StringIO
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from scripts import validar_idiomas_ocr as banco


class BancoIdiomas(TestCase):
    def test_referencias_no_pierden_ideogramas_ni_tildes(self):
        self.assertEqual(set(banco.TEXTOS), {"es", "en", "zh-Hans", "zh-Hant"})
        for idioma, texto in banco.TEXTOS.items():
            with self.subTest(idioma=idioma):
                self.assertGreater(len(texto.splitlines()), 5)
                exacta = banco.evaluar(texto, texto)
                self.assertEqual(exacta["cer"], 0)
                self.assertEqual(exacta["cer_digitos"], 0)
                vacia = banco.evaluar(texto, " ")
                self.assertEqual(vacia["cer"], 1)
                self.assertEqual(vacia["cer_digitos"], 1)
        cruce = banco.evaluar(banco.TEXTOS["zh-Hans"], banco.TEXTOS["zh-Hant"])
        self.assertGreater(cruce["cer"], 0.2)
        self.assertEqual(cruce["cer_digitos"], 0)
        self.assertEqual(banco.evaluar("áüñ", "aun")["distancia"], 3)

    def test_cer_unicode_y_cer_de_digitos_son_independientes(self):
        datos = banco.evaluar("Á\n书12", " A\u0301   書19 ")
        self.assertEqual(datos["distancia"], 2)
        self.assertEqual(datos["cer"], 2 / 5)
        self.assertEqual(datos["cer_digitos"], 1 / 2)
        self.assertEqual(banco.evaluar("1", "123")["cer_digitos"], 2)
        self.assertIsNone(banco.evaluar("abc", "abc")["cer_digitos"])
        with self.assertRaises(ValueError):
            banco.evaluar(" ", "abc")

    def test_informe_sin_transcripciones_ni_errores_crudos(self):
        base = Path(self.enterContext(TemporaryDirectory()))
        for idioma in ("en", "zh-Hant"):
            (base / f"{idioma}.txt").write_text("privado 12", encoding="utf-8")
        salidas = []

        def reconocer(fx, entrada, salida, *, motor, dispositivo, idioma, perfil_local):
            self.assertIs(perfil_local, True)
            self.assertEqual((motor, dispositivo), ("rapidocr", "cpu"))
            self.assertEqual(Path(entrada), base.resolve() / f"{idioma}.png")
            salidas.append(Path(salida))
            if idioma == "en":
                raise RuntimeError("error privado")
            Path(salida).write_text("secreto 13", encoding="utf-8")
            return {"perfil_local": {"huella": "abc123", "control": "ok", "estado": "nuevo"}}

        args = ["programa", "--medir", str(base), "--idioma", "en", "--idioma", "zh-Hant"]
        with patch.object(banco.nucleo, "FileX"), patch.object(banco.ocr, "reconocer", reconocer), \
                patch.object(sys, "argv", args), redirect_stdout(StringIO()) as informe:
            self.assertEqual(banco.main(), 1)
        contenido = informe.getvalue()
        resultados = json.loads(contenido)["resultados"]
        self.assertEqual(resultados["en"], {"error": "RuntimeError"})
        self.assertEqual(resultados["zh-Hant"]["cer_digitos"], 0.5)
        self.assertEqual(resultados["zh-Hant"]["huella_perfil"], "abc123")
        for fragmento in ("privado", "secreto", base.name):
            self.assertNotIn(fragmento, contenido)
        self.assertTrue(all(not p.exists() for p in salidas))

    @skipUnless(find_spec("PIL"), "La generación requiere Pillow")
    def test_muestras_reproducibles_y_cobertura_de_fuentes(self):
        from PIL import Image

        carpeta = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        fuentes = {k: carpeta / v for k, v in banco.FUENTES.items()}
        if not all(f.is_file() for f in fuentes.values()):
            self.skipTest("Faltan fuentes de Windows para las cuatro páginas")
        destino = Path(self.enterContext(TemporaryDirectory())) / "muestras"
        with self.assertRaisesRegex(ValueError, "glifo"):
            banco.preparar(destino, dict.fromkeys(fuentes, fuentes["es"]))
        self.assertFalse(destino.exists())
        banco.preparar(destino, fuentes)
        for idioma, texto in banco.TEXTOS.items():
            self.assertEqual((destino / f"{idioma}.txt").read_text(encoding="utf-8"), texto)
            with Image.open(destino / f"{idioma}.png") as pagina:
                self.assertLess(pagina.width * pagina.height, 1_000_000)
                self.assertEqual(pagina.tobytes(), banco.dibujar(texto, fuentes[idioma]).tobytes())
        with self.assertRaises(FileExistsError):
            banco.preparar(destino, fuentes)
