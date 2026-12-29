"""Contract checks for optional OCR modes. Only synthetic references."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from filex import ocr
from filex import ocr_experimental as exp
from filex.ocr_documental import _fingerprint
from filex.servicio import Servicio


class Experimental(unittest.TestCase):
    def test_opciones(self):
        for modo in exp.EXPERIMENTALES:
            with self.subTest(modo=modo):
                self.assertEqual(
                    ocr.validar("a.png", "a.txt", experimental=modo),
                    ("png", ".txt", None),
                )
                with self.assertRaises(ValueError):
                    ocr.validar("a.png", "a.txt", experimental=modo, dispositivo="cuda")
        for extra in (
            {"campo_agn": "edad"},
            {"experimental": "r8"},
            {"experimental": exp.AGN, "campo_agn": "nombre"},
            {"experimental": exp.HTR, "campo_agn": "edad"},
            {"experimental": exp.CONSENSO, "verificar_cobertura": False},
            {"experimental": exp.AGN, "recuperar_omisiones": True},
            {"experimental": exp.AGN, "perfil_documental": "chino_auto"},
            {"experimental": exp.CHINO, "motor": "tesseract"},
        ):
            with self.assertRaises(ValueError):
                ocr.validar("a.png", "a.txt", **extra)

    def test_default(self):
        self.assertEqual(
            exp.configurar(
                exp.CHINO, None, "a.txt", None, None, None, None, "auto", None, None
            ),
            ("chino_auto", "rapido", "270", "a.json", "cpu"),
        )
        self.assertNotIn("experimental", ocr.OPCIONES)

    def test_mcp_confina_json_antes_del_job(self):
        fake = SimpleNamespace(
            fx=SimpleNamespace(validar=lambda _, ruta: ruta == "ok.txt"),
            _denegado=lambda: {"error": "denegado"},
        )
        for modo in exp.EXPERIMENTALES:
            self.assertEqual(
                Servicio.ocr(fake, "a.png", "ok.txt", experimental=modo),
                {"error": "denegado"},
            )

    def test_plantilla_y_retrato(self):
        campos = [
            {
                "id": "x",
                "tipo": "celda",
                "columna": 4,
                "tinta": True,
                "bbox": [0, 0, 20, 50],
                "lecturas": [{"texto": "28"}, {"texto": "23"}],
            }
        ]
        page = {"regiones": campos}
        self.assertFalse(list(exp._regiones(page, exp.AGN, None)))
        campos.append({"tipo": "retrato", "columna": 13, "tinta": True})
        self.assertEqual(
            [x["campo"] for x in exp._regiones(page, exp.AGN, None)], ["edad"]
        )
        campos[-1]["columna"] = 3
        self.assertEqual(
            [x["campo"] for x in exp._regiones(page, exp.AGN, None)], ["ingresos"]
        )

    def test_consenso(self):
        a, b = {"texto": "Lima\nNorte"}, {"texto": "Lima Norte", "estado": "ok"}
        page = {
            "regiones": [
                {"id": "r", "tipo": "celda", "bbox": [0, 0, 20, 50], "lecturas": [a, b]}
            ]
        }
        self.assertEqual(next(exp._consenso(page))["propuesta"], "Lima Norte")
        b["texto"] = "Lima"
        self.assertIsNone(next(exp._consenso(page))["propuesta"])
        a["texto"] = "Lima"
        b["estado"] = "error"
        self.assertIsNone(next(exp._consenso(page))["propuesta"])

    def test_nativo_y_huella(self):
        data = {"pages": [{"pdf_page": 3, "nativo": "privado"}]}
        page = SimpleNamespace(numero=3, imagen=None)
        with TemporaryDirectory() as tmp, patch.object(exp, "_ejecutar") as motor:
            res, s = exp.anotar(
                json.dumps(data).encode(), [page], exp.HTR, None, Path(tmp), 2
            )
            motor.assert_not_called()
        doc = json.loads(res)
        self.assertEqual(data["pages"], doc["pages"])
        self.assertEqual(_fingerprint(doc), doc["evidence_sha256"])
        self.assertFalse(doc["segunda_lectura"]["aplicada"])
        self.assertEqual(s["propuestas"], 0)
        self.assertNotIn("privado", str(s))

    def test_cancelar(self):
        with (
            patch.object(Path, "is_file", return_value=True),
            patch.object(
                exp.invocacion, "ejecutar", return_value=SimpleNamespace(cancelado=True)
            ),
            self.assertRaises(InterruptedError),
        ):
            exp._ejecutar(Path("."), exp.HTR, 30)

    def test_errores_sin_texto(self):
        res = SimpleNamespace(cancelado=False, agotado=False, rc=1, err="privado")
        with (
            patch.object(Path, "is_file", return_value=True),
            patch.object(exp.invocacion, "ejecutar", return_value=res),
        ):
            with self.assertRaises(ValueError) as error:
                exp._ejecutar(Path("."), exp.AGN, 30)
            self.assertNotIn("privado", str(error.exception))
