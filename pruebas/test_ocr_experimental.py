"""Contract checks for optional OCR modes. Only synthetic references."""

import json
import os
import unittest
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from filex import gpu, ocr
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
                self.assertEqual(
                    ocr.validar("a.png", "a.txt", experimental=modo, dispositivo="cuda"),
                    ("png", ".txt", None),
                )
                for pedido, equipo in (("auto", "cpu"), ("cpu", "cpu"), ("cuda", "cuda")):
                    self.assertEqual(
                        exp.configurar(modo, None, "a.txt", None, None, None, None,
                                       pedido, None, None)[-1],
                        equipo,
                    )
        for extra in (
            {"campo_agn": "edad"},
            {"experimental": "r8"},
            {"experimental": exp.REVISION, "dispositivo": "gpu"},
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

    def test_mcp_cuda_llega_al_trabajo(self):
        servicio = Mock()
        servicio.detalle_ocr = False
        servicio._arrancar.side_effect = lambda trabajo, corre: corre()
        with patch.object(ocr, "reconocer_trabajo", return_value={"ok": True}) as reconocer:
            for modo in exp.EXPERIMENTALES:
                Servicio.ocr(servicio, "a.png", "out.txt", experimental=modo, dispositivo="cuda")
                self.assertEqual(reconocer.call_args.args[3], dict(
                    experimental=modo, dispositivo="cuda", salida_json="out.json"
                ))
                self.assertEqual(reconocer.call_args.args[4], 600.0)
                self.assertEqual(reconocer.call_args.kwargs, {"detalle": False})

    def test_escritorio_conserva_detalle_y_plazo_del_ocr_habitual(self):
        from filex import escritorio
        from filex.servicio import TIMEOUT_MCP

        servicio = Mock(detalle_ocr=True)
        servicio._arrancar.side_effect = lambda trabajo, corre: corre()
        with patch.object(ocr, "reconocer_trabajo", return_value={"ok": True}) as reconocer:
            Servicio.ocr(servicio, "a.png", "out.txt")
            reconocer.assert_called_once_with(
                servicio.fx, "a.png", "out.txt", {}, TIMEOUT_MCP, detalle=True
            )
        # La interfaz de escritorio no reserva el JSON de segunda lectura.
        for opcion in ({"experimental": exp.AGN}, {"campo_agn": "edad"}):
            self.assertFalse(escritorio._valido(
                "ocr", dict(entrada="a.png", salida="out.txt", **opcion)
            ))

    def test_reserva_cubre_ambas_lecturas_y_se_libera_ante_error(self):
        page = SimpleNamespace(imagen="ejemplo.png")
        with (
            patch.object(gpu, "Lock") as lock,
            patch.object(gpu, "guardia", return_value=""),
            patch.object(gpu, "vram_libre_mib", return_value=gpu.LIBRE_MIN_MIB),
            patch.object(ocr, "_leer", return_value=("", [], None)) as leer,
        ):
            with self.assertRaises(InterruptedError), ExitStack() as reservas:
                ocr._procesar([page], "rapidocr", "cuda", 1, None, reservas_cuda=reservas)
                self.assertEqual(leer.call_args.args[2], "cuda")
                lock.return_value.tomar.assert_called_once_with(espera=0)
                lock.return_value.soltar.assert_not_called()
                raise InterruptedError()
            lock.return_value.soltar.assert_called_once()

    def test_cuda_sin_memoria_no_reintenta_cpu(self):
        page = SimpleNamespace(imagen="ejemplo.png")
        with (
            patch.object(gpu, "Lock"),
            patch.object(gpu, "guardia", return_value=""),
            patch.object(gpu, "vram_libre_mib", return_value=0),
            patch.object(ocr, "_leer") as leer,
            ExitStack() as reservas,
            self.assertRaises(gpu.GpuOcupada),
        ):
            ocr._procesar([page], "rapidocr", "cuda", 1, None, reservas_cuda=reservas)
        leer.assert_not_called()

    def test_cuda_respeta_visibilidad_y_requiere_confirmacion(self):
        result = SimpleNamespace(cancelado=False, agotado=False, rc=0)
        with (
            TemporaryDirectory() as tmp,
            patch.object(exp.invocacion, "ejecutar", return_value=result) as run,
            patch.dict(os.environ, CUDA_VISIBLE_DEVICES="0"),
            patch.object(exp, "BASE", Path(tmp)),
        ):
            py = Path(tmp, ".venv-ocr-easy-gpu", "Scripts/python.exe" if os.name == "nt" else "bin/python")
            py.parent.mkdir(parents=True)
            py.touch()
            with self.assertRaisesRegex(ValueError, "confirmó CUDA"):
                exp._ejecutar(Path(tmp), exp.HTR, 1, "cuda")
            self.assertEqual(run.call_args.args[0][-2:], [exp.HTR, "cuda"])
            self.assertEqual(run.call_args.kwargs["entorno"]["CUDA_VISIBLE_DEVICES"], "0")
            informe = Path(tmp, f"inferencias-{exp.HTR}.json")
            informe.write_text("-1")
            with self.assertRaises(ValueError):
                exp._ejecutar(Path(tmp), exp.HTR, 1, "cuda")
            informe.write_text("3")
            self.assertEqual(exp._ejecutar(Path(tmp), exp.HTR, 1, "cuda"), 3)
            self.assertEqual(exp._ejecutar(Path(tmp), exp.HTR, 1), 0)
            self.assertEqual(run.call_args.kwargs["entorno"]["CUDA_VISIBLE_DEVICES"], "-1")

    def test_cuda_etapas_y_evidencia(self):
        page = SimpleNamespace(numero=1, imagen="ejemplo.png")
        base = dict(boxes=[dict(literal="式百", polygon=[])], v2=dict(rotation_clockwise=270),
                    dimensiones=[20, 40], rapidocr=dict(texto="a"), tesseract=dict(estado="ok"),
                    regiones=[dict(id=1, tipo="texto", tinta=True, bbox=[0, 0, 20, 40],
                                   lecturas=[dict(texto="a"), dict(texto="a", estado="ok")])])
        casos = [
            (exp.CHINO, {"columnas": 3, "easy": 1, exp.CHINO: 0}),
            (exp.REVISION, {"columnas": 3, "easy": 1, exp.CHINO: 0, exp.REVISION: 1}),
            (exp.AGN, {exp.AGN: 1}),
            (exp.HTR, {exp.HTR: 0}),
            (exp.CONSENSO, {}),
        ]
        for modo, cuentas in casos:
            with self.subTest(modo=modo), TemporaryDirectory() as tmp, patch.object(exp, "_ejecutar") as run:
                run.side_effect = list(cuentas.values())
                Path(tmp, "propuestas.json").write_text('[{"pagina":1,"lecturas":[]}]')
                data, _ = exp.anotar(json.dumps(dict(pages=[base])), [page], modo,
                                     "edad" if modo == exp.AGN else None, Path(tmp), 1, "cuda")
                doc = json.loads(data)
                self.assertEqual(_fingerprint(doc), doc["evidence_sha256"])
                self.assertEqual([c.args[1:] for c in run.call_args_list],
                                 [(etapa, 1, "cuda") for etapa in cuentas])
                informe = doc["segunda_lectura"]
                self.assertEqual(informe["inferencias_cuda"], cuentas)
                self.assertEqual(informe["dispositivo_pedido"], "cuda")
                self.assertEqual(informe["dispositivo"], "cuda" if any(cuentas.values()) else "cpu")
                self.assertFalse(informe["aplicada"])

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
