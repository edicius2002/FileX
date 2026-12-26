"""Comparador de OCR con imágenes, reloj, GPU y motores simulados."""

from contextlib import redirect_stdout, redirect_stderr
import io
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from scripts import comparar_ocr as comparador
from scripts import contrastar_cifras_ocr as cifras


class ContrasteTXT(TestCase):
    def setUp(self):
        carpeta = Path(self.enterContext(TemporaryDirectory()))
        self.a, self.b = carpeta / "privado.txt", carpeta / "control.txt"

    def ejecutar(self, codigo):
        with redirect_stdout(io.StringIO()) as buf:
            self.assertEqual(cifras.main([str(self.a), str(self.b), "--inicio", "7"]), codigo)
        for secreto in ("privado", "control.txt", "71629", "71692", "Nombre"):
            self.assertNotIn(secreto, buf.getvalue())
        return json.loads(buf.getvalue())

    def test_localiza_primera_diferencia_y_respeta_paginacion(self):
        self.a.write_text("Nombre ３\n\f\nA 5 71629 5\n\f\nFirma", encoding="utf-8-sig")
        self.b.write_text("Nombre 3\fB 5 71692 5\fOtros", encoding="utf8")
        self.assertEqual(self.ejecutar(1), dict(paginas=[3, 3], sin_cifras=[9],
                         revisar=[dict(pagina=8, motivo="cifras_distintas", primera_diferencia=2)]))

    def test_no_confunde_signos_decimales_duplicados_ni_paginas_vacias(self):
        self.a.write_text("-7,19%\f6.2\f1 1\f\f2", encoding="utf8")
        self.b.write_text("7,19%\f6,2\f1\f", encoding="utf8")
        avisos = self.ejecutar(1)["revisar"]
        self.assertEqual([a["motivo"] for a in avisos],
                         ["cifras_distintas"] * 3 + ["pagina_vacia", "falta_pagina"])
        self.b.write_text("71629", encoding="utf8")
        self.a.write_text("Nombre 71629", encoding="utf8")
        self.assertEqual(self.ejecutar(0)["revisar"], [])

    def test_rechaza_mismo_fichero_y_entrada_invalida_sin_imprimir_rutas(self):
        self.a.write_text("71629", encoding="utf8")
        self.ejecutar(2)
        self.b.write_bytes(b"\xff")
        self.ejecutar(2)
        self.b = self.a
        self.ejecutar(2)


def lectura(texto="café", proveedor="cpu", dispositivo="cpu"):
    return dict(ok=True, texto=texto, chars=len(texto), proveedor=proveedor,
                dispositivo=dispositivo, modelo="prueba", version="1", idioma="es")


class ComparadorOCR(TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.dict(comparador.REFERENCIAS, d4="café"))
        self.muestras = [dict(doc=d, familia="d4") for d in ("a", "b", "c")]
        self.clase = self.enterContext(patch.object(comparador.sidecar, "Registro"))
        self.reg = self.clase.return_value.__enter__.return_value
        self.reg.procesar.return_value = lectura()
        self.reg.admitir.return_value = SimpleNamespace(ok=True, libre_mib=4096)
        self.lock = self.enterContext(patch.object(comparador.gpu, "Lock")).return_value
        self.lock.tomar.return_value = True
        self.guardia = self.enterContext(patch.object(comparador.gpu, "guardia"))
        self.enterContext(patch.object(comparador.gpu, "vram_libre_mib", return_value=8192))

    def medir(self, motor="paddleocr", dispositivo="cpu", repeticiones=1):
        return comparador.medir(motor, sys.executable, self.base, self.muestras,
                                repeticiones, dispositivo)

    def ejecutar(self, *args):
        comando = ["comparar_ocr.py", "--gs", "gs-simulado", *args]
        with patch.object(sys, "argv", comando), redirect_stdout(io.StringIO()) as salida, \
                redirect_stderr(io.StringIO()), \
                patch.object(comparador.subprocess, "check_output", return_value="10.0"):
            codigo = comparador.main()
        self.assertNotIn("privada", salida.getvalue())
        self.assertNotIn("texto", salida.getvalue())
        return codigo, json.loads(salida.getvalue())

    def test_cer_por_pagina_y_latencias_por_inferencia(self):
        self.reg.procesar.side_effect = [lectura(t) for t in
                                         ("cafe\u0301", "  \n", "xaxz", "xaxz", "café", "café")]
        reloj = [0, 1.2, 2, 2.2, 3, 3.01, 4, 4.02, 5, 5.03, 6, 6.04, 7, 7.05]
        with patch.object(comparador.time, "perf_counter", side_effect=reloj):
            r = self.medir(repeticiones=2)
        self.lock.tomar.assert_not_called()
        self.assertTrue(r["completo"])
        self.assertEqual(self.reg.procesar.call_count, 6)
        self.assertEqual([len(f["mediciones"]) for f in r["filas"]], [2, 2, 2])
        self.assertEqual(r["lecturas_vacias"], 1)
        self.assertEqual(r["cer_medio_pct"], 41.67)
        self.assertEqual(r["cer_mediano_pct"], 50)
        self.assertEqual((r["peor_doc"], r["peor_cer_pct"]), ("b", 75))
        self.assertEqual(r["arranque_ms"], 1200)
        self.assertEqual(r["primera_inferencia_ms"], 200)
        self.assertEqual((r["mediana_ms"], r["p95_ms"]), (35, 200))
        self.assertEqual((r["mediana_siguientes_ms"], r["p95_siguientes_ms"]), (30, 50))
        self.assertEqual(comparador.distancia("d4", "cafe")["cer_pct"], 25)

    def test_p95_no_extrapola_y_una_sola_lectura_no_inventa_tiempos(self):
        self.assertEqual(comparador._p95(list(range(20, 0, -1))), 19)
        self.muestras = self.muestras[:1]
        self.reg.procesar.return_value = lectura("!")
        r = self.medir()
        self.assertEqual(r["p95_ms"], r["primera_inferencia_ms"])
        self.assertIsNone(r["mediana_siguientes_ms"])
        self.assertIsNone(r["p95_siguientes_ms"])
        self.assertEqual(r["lecturas_vacias"], 0)

    def test_no_publica_resultados_parciales_como_completos(self):
        for fallo in (dict(ok=False), dict(chars=0), dict(dispositivo="cuda"),
                      dict(proveedor="gpu:0"), dict(proveedor=None)):
            with self.subTest(fallo=fallo):
                self.reg.procesar.side_effect = [lectura(), lectura("privada") | fallo]
                r = self.medir()
                self.assertFalse(r["completo"])
                self.assertNotIn("p95_ms", r)
                self.assertNotIn("privada", json.dumps(r))

    def test_fallo_identifica_la_etapa_y_solo_expone_mediciones(self):
        valores = dict(libre_MiB=391, margen_MiB=500, coste_previsto_MiB=619)
        self.reg.obtener.return_value.meta = dict(proveedor="gpu:0")
        self.enterContext(patch.object(comparador.sidecar, "megapixeles", return_value=0.58))
        for causa, datos in (("admision", dict(ok=False, rechazada=True)),
                             ("inferencia", dict(ok=False, error="privada")),
                             ("proveedor", dict(proveedor="privada")),
                             ("respuesta", dict(chars=0))):
            with self.subTest(causa=causa):
                self.reg.procesar.return_value = dict(
                    lectura("privada", "gpu:0", "cuda") | datos,
                    decision=dict(valores, motivo="privada"))
                r = self.medir("paddleocr", "cuda")
                self.assertFalse(r["completo"])
                self.assertEqual(r["diagnostico"], dict(valores, causa=causa))
                self.assertNotIn("privada", json.dumps(r))

    def test_proveedores_cpu(self):
        for motor, proveedor in (("rapidocr", "CPUExecutionProvider"), ("easyocr", "cpu"),
                                 ("paddleocr", "cpu"), ("tesseract", "CPU")):
            with self.subTest(motor=motor):
                self.reg.procesar.return_value = lectura(proveedor=proveedor)
                self.assertTrue(self.medir(motor)["completo"])
        self.guardia.assert_not_called()

    def test_cuda_no_acepta_cpu_al_arrancar_ni_durante_la_lectura(self):
        self.enterContext(patch.object(comparador.sidecar, "megapixeles", return_value=1))
        for motor, proveedor in (("rapidocr", "CUDAExecutionProvider"), ("easyocr", "cuda"),
                                 ("paddleocr", "gpu:0")):
            with self.subTest(motor=motor):
                self.reg.procesar.reset_mock()
                self.reg.obtener.return_value.meta = dict(proveedor="cpu")
                self.assertFalse(self.medir(motor, "cuda")["completo"])
                self.reg.procesar.assert_not_called()
                self.reg.obtener.return_value.meta = dict(proveedor=proveedor)
                self.reg.procesar.return_value = lectura(dispositivo="cuda")
                self.assertFalse(self.medir(motor, "cuda")["completo"])
                self.reg.procesar.return_value = lectura("privada", proveedor, "cuda")
                self.assertTrue(self.medir(motor, "cuda")["completo"])

    def test_cuda_rechaza_la_muestra_mayor_antes_del_arranque(self):
        self.reg.admitir.return_value = SimpleNamespace(ok=False, libre_mib=4096)
        with patch.object(comparador.sidecar, "megapixeles", side_effect=[1, 3.5, 2]):
            self.assertFalse(self.medir("easyocr", "cuda")["completo"])
        self.lock.tomar.assert_called_once()
        self.guardia.assert_called_once()
        self.reg.admitir.assert_called_once_with("easyocr", 3.5, "cuda")
        self.reg.obtener.assert_not_called()
        self.reg.procesar.assert_not_called()
        self.lock.soltar.assert_called_once()

    def test_espera_sin_retener_el_candado_ni_repetir_inferencia(self):
        ocupada = comparador.gpu.GpuOcupada("ocupada")
        self.guardia.side_effect = [ocupada, ""]
        with patch.object(comparador.time, "sleep") as dormir:
            dormir.side_effect = lambda _: self.lock.soltar.assert_called_once()
            with self.assertRaises(comparador.gpu.GpuOcupada):
                with comparador.reservar("cuda", espera=20):
                    raise ocupada
        dormir.assert_called_once()
        self.assertEqual(self.lock.soltar.call_count, 2)
        self.assertEqual(self.lock.tomar.call_count, 2)

    def test_gpu_ocupada_sin_espera_ni_arranque(self):
        self.lock.tomar.return_value = False
        with patch.object(comparador.time, "sleep") as dormir:
            r = self.medir("easyocr", "cuda")
        self.assertEqual(r["error"], "GpuOcupada")
        self.assertFalse(r["completo"])
        self.reg.obtener.assert_not_called()
        self.lock.soltar.assert_not_called()
        dormir.assert_not_called()

    def test_memoria_cuda_conserva_maximo_valido_y_libre_inicial(self):
        self.reg.obtener.return_value.meta = dict(proveedor="cuda")
        self.reg.procesar.side_effect = [lectura("privada", "cuda", "cuda") |
                                         dict(pico_asignado_mib=pico)
                                         for pico in (300, 900.4, 290, None, True, float("inf"))]
        with patch.object(comparador.sidecar, "megapixeles", return_value=1):
            r = self.medir("easyocr", "cuda", 2)
        self.assertEqual(r["libre_inicio_mib"], 4096)
        self.assertEqual(r["pico_asignado_mib"], 900.4)

    def test_cli_rechaza_argumentos_antes_de_iniciar_los_motores(self):
        for opcion, valor in (("--repeticiones", "0"), ("--repeticiones", "-1"),
                              ("--max-mpx", "nan"), ("--max-mpx", "inf"),
                              ("--max-mpx", "0"), ("--dispositivo", "cuda")):
            with self.subTest(valor=valor), self.assertRaises(SystemExit) as fallo:
                self.ejecutar("--motor", f"tesseract={sys.executable}", opcion, valor)
            self.assertEqual(fallo.exception.code, 2)
        self.clase.assert_not_called()

    def indice_simulado(self):
        self.enterContext(patch.object(comparador, "RAIZ", self.base))
        self.enterContext(patch.object(comparador, "BENCH", self.base))
        ruta = self.base / "salidas-ocr-produccion" / "img_b11" / "indice.json"
        ruta.parent.mkdir(parents=True)
        pdf = self.base / "corpus" / "pdf"
        pdf.mkdir(parents=True)
        filas = []
        for i, doc in enumerate(sorted(comparador.COMPLETA)):
            filas.append(dict(doc=doc, referencia="d4", ppp_nativos=100,
                              px_w=1000, px_h=2000 + 500 * i))
            (pdf / (doc + ".pdf")).write_bytes(b"%PDF-simulado")
        ruta.write_text(json.dumps(filas), encoding="utf-8")

        def rasterizar(cmd, **kwargs):
            imagen = Path(next(a.split("=", 1)[1] for a in cmd if a.startswith("-sOutputFile=")))
            fila = next(f for f in filas if f["doc"] == imagen.stem)
            imagen.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" +
                               fila["px_w"].to_bytes(4, "big") + fila["px_h"].to_bytes(4, "big"))

        self.enterContext(patch.object(comparador.subprocess, "run", side_effect=rasterizar))
        return ruta, filas

    def test_muestras_rapidas_y_completas_sin_pdf_reales(self):
        ruta, filas = self.indice_simulado()
        self.assertEqual(len(comparador.preparar("gs", self.base, False)), 7)
        self.assertEqual(len(comparador.preparar("gs", self.base, True)), 20)
        for invalidas in (filas[:-1], filas[:-1] + [filas[0]], filas + [filas[0]]):
            ruta.write_text(json.dumps(invalidas), encoding="utf-8")
            with self.assertRaises(ValueError):
                comparador.preparar("gs", self.base, True, 2.5)

    def test_cli_filtro_inclusivo_orden_cuda_y_json_sin_texto(self):
        _, filas = self.indice_simulado()
        self.reg.obtener.return_value.meta = dict(proveedor="gpu:0")
        self.reg.procesar.return_value = lectura("privada", "gpu:0", "cuda")
        codigo, informe = self.ejecutar("--motor", f"paddleocr={sys.executable}", "--completo",
                                       "--dispositivo", "cuda", "--repeticiones", "2",
                                       "--max-mpx", "2.5")
        self.assertEqual(codigo, 0)
        self.assertEqual(informe["max_mpx"], 2.5)
        self.assertEqual(informe["repeticiones"], 2)
        self.assertEqual(informe["excluidos_mpx"], [fila["doc"] for fila in filas[2:]])
        self.assertEqual([m["mpx"] for m in informe["muestras"]], [2.5, 2])
        self.assertEqual(self.reg.procesar.call_count, 4)
        self.reg.admitir.assert_called_once_with("paddleocr", 2.5, "cuda")
        with self.assertRaises(ValueError):
            comparador.preparar("gs", self.base, True, 0.1)
