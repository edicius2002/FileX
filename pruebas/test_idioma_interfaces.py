"""Contrato del idioma de OCR en la CLI, MCP y el vigilante, sin cargar modelos."""

import io
import json
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from filex import cli, mcp, ocr, servicio, watcher
from filex.idiomas_ocr import IDIOMAS
from filex.nucleo import FileX


class IdiomaInterfaces(TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(TemporaryDirectory()))
        self.entrada = self.raiz / "pagina.png"
        self.entrada.touch()
        self.salida = self.raiz / "pagina.txt"
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = FileX(raices_lectura=[str(self.raiz)])
        self.trabajos = servicio.Trabajos(str(self.raiz / "trabajos"))
        self.reconocer = self.enterContext(patch.object(ocr, "reconocer", side_effect=self.lectura))

    @staticmethod
    def lectura(*args, idioma="auto", **kwargs):
        return dict(ok=True, veredicto="ok", motor="rapidocr", dispositivo="cpu",
                    proveedor="CPU", version="1", modelo="prueba", idioma="multilingüe",
                    idioma_pedido=idioma, paginas=[{}], caracteres=12, aviso="", motivo_alternativa="")

    def test_cli_pasa_cada_idioma_y_conserva_auto_por_defecto(self):
        for idioma in (None, *IDIOMAS):
            with self.subTest(idioma=idioma), redirect_stdout(io.StringIO()) as salida:
                opciones = ["--idioma", idioma] if idioma else []
                codigo = cli.main(["--raiz", str(self.raiz), "ocr", str(self.entrada),
                                   str(self.salida), "--json", *opciones])
                self.assertEqual(codigo, 0)
                self.assertEqual(self.reconocer.call_args.kwargs["idioma"], idioma or "auto")
                self.assertEqual(json.loads(salida.getvalue())["idioma_pedido"], idioma or "auto")

    def test_cli_distingue_idioma_pedido_y_modelo_multilingue(self):
        with redirect_stdout(io.StringIO()) as salida:
            codigo = cli.main(["--raiz", str(self.raiz), "ocr", str(self.entrada),
                               str(self.salida), "--idioma", "zh-Hans"])
        self.assertEqual(codigo, 0)
        self.assertIn("zh-Hans", salida.getvalue())
        self.assertIn("multilingüe", salida.getvalue())

    def test_cli_informa_idioma_en_fallo(self):
        self.reconocer.side_effect = ocr.ErrorOCR("fallo simulado")
        with redirect_stdout(io.StringIO()) as salida:
            codigo = cli.main(["--raiz", str(self.raiz), "ocr", str(self.entrada),
                               str(self.salida), "--json", "--idioma", "zh-Hant"])
        self.assertEqual(codigo, 1)
        self.assertEqual(json.loads(salida.getvalue())["idioma_pedido"], "zh-Hant")

    def test_mcp_anuncia_los_idiomas_y_conserva_el_pedido_en_el_trabajo(self):
        catalogo = json.loads(mcp.catalogo_serializado(self.fx))
        herramienta, = [h for h in catalogo if h["name"] == "ocr"]
        idioma = herramienta["inputSchema"]["properties"]["idioma"]
        self.assertEqual(idioma["enum"], list(IDIOMAS))
        self.assertEqual(idioma["default"], "auto")
        sv = servicio.Servicio(self.fx, self.trabajos)
        args = dict(entrada=str(self.entrada), salida=str(self.salida))
        with patch.object(sv, "_arrancar", side_effect=lambda t, correr: correr()) as arrancar:
            for valor in ("otro", None, ["en"]):
                self.assertIn("error", sv.despachar("ocr", dict(args, idioma=valor)))
            arrancar.assert_not_called()
            inicio = sv.despachar("ocr", dict(args, idioma="zh-Hans+en"))
        resultado = sv.despachar("job", dict(job_id=inicio["job_id"], accion="resultado"))
        self.assertEqual(resultado["idioma_pedido"], "zh-Hans+en")

    def vigilar(self, *opciones):
        with patch.object(watcher, "Trabajos", return_value=self.trabajos), \
                redirect_stdout(io.StringIO()) as salida, redirect_stderr(io.StringIO()):
            codigo = watcher.main(["--vigilar", str(self.raiz), "--raiz", str(self.raiz),
                                   "--salida", str(self.raiz / "salidas"), "--destino", "txt",
                                   "--ciclos", "1", "--estables", "1", "--sin-cerrojo",
                                   "--sin-coherencia", "--json", *opciones])
        return codigo, salida.getvalue()

    def test_vigilante_admite_opcion_y_parametros_json(self):
        for opciones, esperado in (([], "auto"), (["--idioma", "zh-Hant+en"], "zh-Hant+en"),
                                   (["--params", '{"idioma":"es+en"}'], "es+en")):
            with self.subTest(opciones=opciones):
                codigo, salida = self.vigilar("--ocr", "rapidocr", *opciones)
                self.assertEqual(codigo, 0)
                self.assertEqual(json.loads(salida)["ocr"]["idioma_pedido"], esperado)

    def test_vigilante_rechaza_idioma_sin_ocr_y_opciones_contradictorias(self):
        self.assertEqual(self.vigilar("--idioma", "es")[0], 2)
        self.assertEqual(self.vigilar("--ocr", "rapidocr", "--idioma", "es",
                                     "--params", '{"idioma":"en"}')[0], 2)
        self.reconocer.assert_not_called()
