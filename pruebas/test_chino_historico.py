"""Historical mode integration without OCR packages or device queries."""

import io
import json
from contextlib import nullcontext, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from filex import cli, gpu, mcp, ocr, ocr_pdf, sidecar, watcher
from filex.nucleo import FileX
from pruebas.test_ocr import png
from scripts.revisar_consenso_chino import informe, marcar


class Historico(TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory()))
        self.src = self.base / "pagina.png"
        self.dst = self.base / "pagina.txt"
        self.src.write_bytes(png())
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = FileX(raices_lectura=[str(self.base)])
        self.reserva = self.enterContext(patch.object(ocr, "_tarjeta", side_effect=gpu.GpuOcupada("ocupada")))
        self.enterContext(patch.object(gpu, "vram_libre_mib", side_effect=AssertionError("VRAM")))
        self.textos = {"v6": "孫\n文", "v6-server": "孫又", "glm": "孫 文",
                       "v5-mobile": "孫文", "tonggu": "孫文"}
        self.peticion = self.enterContext(patch.object(
            ocr._RegistroChino, "procesar", side_effect=self.simular))

    def simular(self, motor, ruta, *, dispositivo, timeout):
        self.assertEqual(dispositivo, "cpu")
        proveedor = "cpu" if motor in sidecar.CHINOS_VLM else "CPUExecutionProvider"
        return dict(ok=True, texto=self.textos[motor], modelo=motor, idioma="multilingüe",
                    dispositivo=dispositivo, proveedor=proveedor, version="1", ms=4)

    def ejecutar(self, **kw):
        return ocr.reconocer(self.fx, str(self.src), str(self.dst), **kw)

    def test_cli_auto_reintenta_cpu_y_consenso_conserva_el_principal(self):
        salida = io.StringIO()
        with redirect_stdout(salida):
            codigo = cli.main(["--raiz", str(self.base), "ocr", str(self.src), str(self.dst),
                               "--chino-historico", "consenso", "--idioma", "zh-Hant", "--json"])
        self.assertEqual(codigo, 0)
        datos = json.loads(salida.getvalue())
        self.assertEqual(self.dst.read_text(encoding="utf8"), self.textos["v6"])
        self.assertNotIn("孫", salida.getvalue())
        self.assertEqual(datos["dispositivo"], "cpu")
        self.reserva.assert_called_once()
        self.assertIn("ocupada", datos["motivo_alternativa"])
        fila, = datos["paginas"]
        self.assertEqual(fila["discrepancias"], [dict(inicio=2, fin=3, motores=["v6-server"])])
        self.assertEqual([x["motor"] for x in fila["comparado_con"]], ["v6-server", "glm"])
        self.assertIn('<mark title="v6-server">文</mark>', informe(self.textos["v6"], datos))

    def test_vista_escapa_html_y_preserva_omisiones(self):
        html = marcar("字<", [dict(inicio=0, fin=2, motores=["glm"]),
                             dict(inicio=1, fin=1, motores=["glm"]),
                             dict(inicio=1, fin=2, motores=["v6-server"])])
        self.assertIn("▴", html)
        self.assertIn('title="glm, v6-server">&lt;', html)
        with self.assertRaises(ValueError):
            marcar("", [dict(inicio=0, fin=1, motores=["glm"])])

    def test_cli_sin_variante_usa_v6(self):
        with redirect_stdout(io.StringIO()):
            codigo = cli.main(["--raiz", str(self.base), "ocr", str(self.src), str(self.dst),
                               "--chino-historico"])
        self.assertEqual(codigo, 0)
        self.assertEqual(self.peticion.call_args.args[0], "v6")
        self.assertEqual(self.peticion.call_args.kwargs["timeout"], 600)

    def test_una_pasada_por_variante_individual(self):
        for variante in self.textos:
            with self.subTest(variante=variante):
                self.dst = self.base / (variante + ".txt")
                info = self.ejecutar(chino_historico=variante, idioma="zh-Hans", dispositivo="cpu")
                self.assertEqual(info["motor"], variante)
                self.assertEqual(info["chino_historico"], variante)
        self.assertEqual(self.peticion.call_count, 5)
        self.reserva.assert_not_called()

    def test_auto_consenso_cuda_o_reinicio_completo(self):
        self.reserva.side_effect = lambda *, chino_pp: nullcontext("")
        llamadas = []
        def procesar(motor, ruta, *, dispositivo, timeout):
            llamadas.append((motor, dispositivo))
            if dispositivo == "cpu":
                return self.simular(motor, ruta, dispositivo=dispositivo, timeout=timeout)
            if motor == "glm" and falla:
                raise sidecar.ErrorTrabajador("GLM no disponible en CUDA")
            proveedor = "cuda" if motor == "glm" else "CUDAExecutionProvider"
            return dict(ok=True, texto="GPU", dispositivo="cuda", proveedor=proveedor, idioma="multilingüe")
        self.peticion.side_effect = procesar
        for falla in (False, True):
            llamadas.clear()
            self.dst = self.base / f"auto-{falla}.txt"
            info = self.ejecutar(chino_historico="consenso")
            self.reserva.assert_called_with(chino_pp=False)
            equipos = ["cuda", "cpu"] if falla else ["cuda"]
            self.assertEqual(llamadas, [(m, d) for d in equipos for m in ("v6", "v6-server", "glm")])
            self.assertEqual(info["dispositivo"], equipos[-1])
            self.assertEqual(bool(info["motivo_alternativa"]), falla)
            self.assertEqual(self.dst.read_text(encoding="utf8"), self.textos["v6"] if falla else "GPU")
        self.assertEqual(self.reserva.call_count, 2)

    def test_auto_agotado_no_repite_el_documento(self):
        self.reserva.side_effect = lambda *, chino_pp: nullcontext("")
        self.peticion.side_effect = sidecar.TiempoAgotado("límite")
        with self.assertRaises(sidecar.TiempoAgotado):
            self.ejecutar(chino_historico="glm")
        self.reserva.assert_called_once_with(chino_pp=False)
        self.assertEqual(self.peticion.call_count, 1)
        self.assertFalse(self.dst.exists())

    def test_no_publica_consenso_incompleto(self):
        primera = self.simular("v6", "", dispositivo="cpu", timeout=30)
        self.peticion.side_effect = [primera, primera, sidecar.TiempoAgotado("límite")]
        with self.assertRaises(sidecar.TiempoAgotado):
            self.ejecutar(chino_historico="consenso")
        self.assertFalse(self.dst.exists())

    def test_exige_el_proveedor_configurado(self):
        self.peticion.side_effect = None
        self.peticion.return_value = self.simular("glm", "", dispositivo="cpu", timeout=30)
        with self.assertRaises(sidecar.ErrorTrabajador):
            self.ejecutar(chino_historico="v6")
        self.assertFalse(self.dst.exists())

    def test_rechazo_antes_de_abrir(self):
        for kw in [dict(motor="paddleocr"), dict(perfil_local=True), dict(por_filas=True),
                   dict(completar_texto=True), dict(idioma="es"), dict(chino_historico=".."),
                   dict(chino_historico=False), dict(chino_historico=[])]:
            with self.subTest(kw=kw), self.assertRaises(ValueError):
                ocr.validar("x.pdf", "y.txt", **({"chino_historico": "v6"} | kw))
        self.peticion.assert_not_called()

    def test_pdf_mixto_indica_discrepancias_por_pagina(self):
        paginas = [ocr_pdf.Pagina(3, None, "nativo"), ocr_pdf.Pagina(4, self.src)]
        with patch.object(ocr, "_preparar", return_value=paginas):
            info = ocr.reconocer_trabajo(self.fx, str(self.src), str(self.dst),
                                         {"chino_historico": "consenso"}, 60)
        self.assertEqual(info["paginas_con_discrepancias"], [4])
        self.assertEqual(self.peticion.call_count, 3)
        self.assertNotIn("孫", str(info))
        self.assertEqual(self.dst.read_text(encoding="utf8"), "nativo\n\f\n孫\n文")

    def test_mcp_expone_lista_cerrada(self):
        h, = [h for h in json.loads(mcp.catalogo_serializado(self.fx)) if h["name"] == "ocr"]
        opciones = h["inputSchema"]["properties"]["chino_historico"]
        self.assertEqual(opciones["enum"], list(ocr.CHINO_HISTORICO))

    def test_vigilante_transmite_la_variante(self):
        destino = self.base / "salidas"
        with patch.object(watcher, "Vigilante") as vigilar:
            vigilar.return_value.salida = str(destino)
            codigo = watcher.main(["--raiz", str(self.base), "--vigilar", str(self.base),
                                   "--salida", str(destino), "--destino", "txt",
                                   "--ocr", "rapidocr", "--chino-historico", "consenso"])
        self.assertEqual(codigo, 0)
        self.assertEqual(vigilar.call_args.kwargs["parametros"], {"chino_historico": "consenso"})

    def test_cuda_explicita_no_reintenta_en_cpu(self):
        with patch.object(ocr, "_tarjeta", side_effect=gpu.GpuOcupada("ocupada")) as reserva:
            with self.assertRaises(gpu.GpuOcupada):
                self.ejecutar(chino_historico="consenso", dispositivo="cuda")
        reserva.assert_called_once()
        self.peticion.assert_not_called()
        self.assertFalse(self.dst.exists())

    def test_admision_sin_consultar_hardware(self):
        with ocr._RegistroChino(vram_libre=lambda: 1) as reg:
            for motor in self.textos:
                self.assertTrue(reg.admitir(motor, 1, "cpu").ok)
                self.assertFalse(reg.admitir(motor, 1, "cuda").ok)
