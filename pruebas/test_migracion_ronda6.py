"""Controles de R6 independientes del hardware y de los modelos instalados."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bench.migracion import ronda6
from bench.migracion.documentos_ocr import Documento
from filex import sidecar


class BancoOCR(TestCase):
    def test_evidencia_guardada_de_la_ronda(self):
        ruta = Path(ronda6.__file__).with_suffix(".jsonl")
        filas = [json.loads(linea) for linea in ruta.read_text(encoding="utf8").splitlines()]
        self.assertEqual(ronda6.comparar(filas)["frio"]["lotes"], 5)
        self.assertEqual(sum(f["paginas"] for f in filas), 232)
        for f in filas:
            self.assertEqual(len(f["controles"]), len(f["tipos"]))
            for c in f["controles"]:
                self.assertTrue(c["paginas_validas"] and c["orden_valido"] and c["origen_valido"])
                self.assertEqual(c["errores"], 0)
        perfiles = [f for f in filas if f["paginas"] == 10 and f["modo"] == "perfil"]
        self.assertEqual({f["pedido"]: f["controles"][0]["dispositivo"] for f in perfiles},
                         {"cpu": "cpu", "cuda": "cuda", "auto": "cuda"})
        self.assertEqual(len({f["controles"][0]["huella"] for f in perfiles}), 1)
        self.assertTrue(any(c["alternativa"] for f in filas for c in f["controles"]))

    def setUp(self):
        self.raiz = Path(self.enterContext(TemporaryDirectory()))
        self.doc = Documento(self.raiz / "a.png", ("Ficha 101",), (), "png")
        self.txt = self.raiz / "a.txt"
        self.txt.write_text("Ficha 101", encoding="utf8")
        self.fila = dict(origen="ocr", motor="rapidocr", dispositivo="cpu", pagina=1,
                         proveedor="CPUExecutionProvider",
                         providers={p: ["CPUExecutionProvider"] for p in ("det", "cls", "rec")})
        self.info = dict(ok=True, dispositivo_pedido="auto", dispositivo="cpu", proveedor="CPUExecutionProvider",
                         motivo_alternativa="sin memoria", paginas=[self.fila])

    def test_auto_valida_las_tres_sesiones_y_el_motivo(self):
        resultado = ronda6.verificar(self.doc, self.txt, self.info, "auto")
        self.assertTrue(resultado["alternativa"])
        self.assertEqual(resultado["cer"], 0)
        self.assertNotIn("Ficha", str(resultado))
        self.fila["providers"]["rec"] = ["CUDAExecutionProvider", "CPUExecutionProvider"]
        with self.assertRaises(ValueError):
            ronda6.verificar(self.doc, self.txt, self.info, "auto")
        self.fila["providers"]["rec"] = ["CPUExecutionProvider"]
        self.info["motivo_alternativa"] = ""
        with self.assertRaises(ValueError):
            ronda6.verificar(self.doc, self.txt, self.info, "auto")

    def test_no_admite_alternativa_para_cuda_explicita(self):
        self.info["dispositivo_pedido"] = "cuda"
        with self.assertRaises(ValueError):
            ronda6.verificar(self.doc, self.txt, self.info, "cuda")

    def test_lectura_independiente_de_la_capa_pdf(self):
        self.txt.unlink()
        self.fila["motor"] = "tesseract"
        with patch.object(ronda6.ocr_pdf, "texto_buscable", return_value={1: "Ficha 102"}):
            resultado = ronda6.verificar(self.doc, self.txt.with_suffix(".pdf"), self.info, "auto")
        self.assertFalse(resultado["orden_valido"])
        self.assertEqual(resultado["errores"], 1)

    def test_orden_alterno_y_rechazo_de_cambios(self):
        datos = [{"controles": [dict(huella=h)]} for h in "aaab"]
        with patch.object(ronda6, "medir", side_effect=datos) as medir:
            serie = ronda6.serie(self.raiz, ["frio", "residente"], 2, ["nativo"], 1)
            for _ in range(3):
                next(serie)
            with self.assertRaisesRegex(ValueError, "resultado"):
                next(serie)
            self.assertEqual([c.kwargs["modo"] for c in medir.call_args_list],
                             ["frio", "residente", "residente", "frio"])

    def test_restaurar_sondas_incluso_si_falla_el_motor(self):
        original = sidecar.Trabajador.pedir
        with self.assertRaisesRegex(RuntimeError, "fallo"), ronda6.etapas(True):
            self.assertIsNot(sidecar.Trabajador.pedir, original)
            raise RuntimeError("fallo")
        self.assertIs(sidecar.Trabajador.pedir, original)

    def test_resumen_exige_pares_completos_con_la_misma_salida(self):
        control = dict(huella="igual", paginas_validas=True, orden_valido=True, origen_valido=True)
        base = dict(modo="frio", tipos=["png"], ppp=200, motor="rapidocr", pedido="cpu",
                    formato="txt", controles=[control], documentos_ms=[10], total_ms=10,
                    etapas={"arranque_ms": 3}, repeticion=1)
        candidato = dict(base, modo="residente", total_ms=8, documentos_ms=[8])
        resumen = ronda6.comparar([base, candidato])
        self.assertEqual(resumen["ahorro_pct"], [20])
        self.assertEqual(resumen["residente"]["p95_documento_ms"], 8)
        for filas in ([base], [base, candidato, candidato],
                      [base, dict(candidato, controles=[dict(control, huella="otra")])]):
            with self.assertRaises(ValueError):
                ronda6.comparar(filas)

    def test_detecta_trabajador_vivo_al_salir(self):
        class Proceso:
            def poll(self):
                return None

        def arrancar(t):
            t.proc = Proceso()
            t.meta = {"construccion_s": 0.1}

        with patch.object(sidecar.Trabajador, "arrancar", arrancar):
            with self.assertRaisesRegex(RuntimeError, "vivo"), ronda6.etapas(False):
                sidecar.Trabajador("rapidocr", "cpu").arrancar()
