"""Public desktop protocol. Engine discovery is unnecessary for these cases."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest
from unittest.mock import patch

from bench.migracion.casos_alfa import png
from filex.escritorio import abrir, procesar


def mensaje(metodo, id="uno", **args):
    return {"version": 1, "id": id, "metodo": metodo, "args": args}


class Escritorio(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # El host nativo expande el alias 8.3 de TEMP antes de enviar rutas.
        self.base = Path(tmp.name).resolve(strict=True)
        self.root = self.base / "datos"
        self.root.mkdir()
        self.src = self.root / "café.txt"
        self.src.write_text("CONTENIDO_PRIVADO", encoding="utf8")
        self.batch = mensaje("batch", entradas=[str(self.src)],
                             directorio_salida=str(self.root), formato_destino="pdf")
        self.service = self.abrir()
        self.addCleanup(self.service.trabajos.cerrar)

    def abrir(self, token="a" * 32, root=None):
        with patch("filex.motores.sondear_todos", return_value=[]):
            return abrir(root or self.root, self.root, self.base / "estado", token)

    def test_rechaza_metodo_ajeno(self):
        for req in [mensaje("shell"), dict(self.batch, version=2),
                    dict(self.batch, version=True), dict(self.batch, extra=True),
                    mensaje("job", job_id="../x"), mensaje("inspect", ruta=7),
                    mensaje("list_targets", formato_origen="png", comando="otro")]:
            with self.subTest(req=req):
                res = procesar(req, self.service)
                self.assertIn("error", res)
                self.assertNotIn("resultado", res)

    def test_raiz_fuera_de_sesion(self):
        outside = self.base / "otro.txt"
        outside.write_text("CONTENIDO_PRIVADO")
        for req in [mensaje("inspect", ruta=str(outside)),
                    mensaje("convert", entrada=str(self.src), salida=str(self.base / "x.pdf")),
                    mensaje("batch", entradas=[str(outside)], directorio_salida=str(self.root),
                            formato_destino="pdf")]:
            self.assertIn("error", procesar(req, self.service))

    def test_no_devuelve_contenido(self):
        r = procesar(mensaje("inspect", ruta=str(self.src)), self.service)
        self.assertIn("firma", r["resultado"])
        self.assertNotIn("CONTENIDO_PRIVADO", json.dumps(r))
        self.assertEqual(set(r), {"version", "id", "resultado"})

    def test_inspeccion_agrupada_respeta_orden_permisos_y_avisos(self):
        imagen = self.root / "foto con ñ.jpg"
        imagen.write_bytes(png(200, 200, "parcial"))
        fuera = self.base / "privado.txt"
        fuera.write_text("CONTENIDO_PRIVADO")
        paths = [self.src, fuera, self.root / "ausente", imagen, self.src]
        req = mensaje("inspect_batch", entradas=list(map(str, paths)))
        res = procesar(req, self.service)
        self.assertNotIn("CONTENIDO_PRIVADO", json.dumps(res))
        self.assertNotIn(str(fuera), json.dumps(res))
        elementos = res["resultado"]["elementos"]
        self.assertEqual(len(elementos), len(paths))
        self.assertEqual(elementos[1:3], [None, None])
        self.assertEqual(elementos[0], elementos[4])
        self.assertEqual(elementos[3], {"firma": "png", "ancho": 200, "alto": 200,
                                       "tiene_alfa": True, "aviso": True})

    def test_inspeccion_agrupada_acotada(self):
        ruta = str(self.src)
        for paths in ([], [ruta] * 33, [ruta, 1], ["relativa"], ruta):
            req = mensaje("inspect_batch", entradas=paths)
            self.assertEqual(procesar(req, self.service)["error"], "peticion_invalida")
        valido = mensaje("inspect_batch", entradas=[ruta] * 32)
        self.assertEqual(len(procesar(valido, self.service)["resultado"]["elementos"]), 32)

    def test_sondeo_corto_solo_en_escritorio(self):
        raw = {"job_id": "a" * 12, "estado": "working", "sondeo_ms": 1000}
        with patch.object(self.service.trabajos, "ejecutar", return_value=raw):
            respuesta = procesar(self.batch, self.service)["resultado"]
        self.assertGreater(respuesta["sondeo_ms"], 0)
        self.assertLessEqual(respuesta["sondeo_ms"], 180)
        self.assertEqual(raw["sondeo_ms"], 1000)

    @unittest.skipUnless(sys.platform == "win32", "Windows MAX_PATH")
    def test_ruta_extendida_solo_para_imagemagick(self):
        from types import SimpleNamespace
        larga = "C:\\" + "directorio\\" * 26 + "foto.png"
        for ruta, motor, esperada in [
            (larga, "imagemagick", "\\\\?\\" + larga),
            (larga, "ffmpeg", larga),
            ("C:\\foto.png", "imagemagick", "C:\\foto.png"),
            ("\\\\?\\" + larga, "imagemagick", "\\\\?\\" + larga),
            ("\\\\equipo\\datos" + larga[2:], "imagemagick", "\\\\?\\UNC\\equipo\\datos" + larga[2:]),
        ]:
            with self.subTest(ruta=ruta, motor=motor), patch("filex.nucleo.FileX._un_salto") as paso:
                arista = SimpleNamespace(motor=motor)
                self.service.fx._un_salto(arista, ruta, "out", {}, ultimo=True)
                paso.assert_called_once_with(arista, esperada, "out", {}, ultimo=True)

    def test_caida_no_repite_escritura(self):
        first = procesar(self.batch, self.service)["resultado"]
        self.service.trabajos.cerrar()
        restarted = self.abrir()
        again = procesar(self.batch, restarted)["resultado"]
        self.assertEqual(first["job_id"], again["job_id"])
        self.assertNotEqual(again["estado"], "working")
        altered = dict(self.batch, args=dict(self.batch["args"], formato_destino="png"))
        self.assertIn("error", procesar(altered, restarted))

    def test_simultaneas_y_reconexion(self):
        second = self.abrir()
        self.addCleanup(second.trabajos.cerrar)
        with ThreadPoolExecutor(2) as pool:
            replies = list(pool.map(lambda svc: procesar(self.batch, svc), [self.service, second]))
        jid, other = [r["resultado"]["job_id"] for r in replies]
        self.assertEqual(jid, other)
        self.assertNotEqual(jid, procesar(dict(self.batch, id="dos"), second)["resultado"]["job_id"])
        (self.base / "otra").mkdir()
        for action in ("estado", "resultado", "cancelar"):
            query = mensaje("job", job_id=jid, accion=action)
            for foreign in (self.abrir("b" * 32), self.abrir(root=self.base / "otra")):
                self.assertEqual(procesar(query, foreign)["error"], "desconocido")
            self.assertEqual(procesar(query, second)["resultado"]["job_id"], jid)

    def test_reserva_sin_trabajador(self):
        # Inject a failure immediately after durable admission, before job creation.
        with patch("filex.servicio.Trabajos._registrar", side_effect=OSError):
            first = procesar(self.batch, self.service)["resultado"]
        self.assertTrue(first["incierto"])
        self.assertEqual(procesar(self.batch, self.abrir())["resultado"], first)

    def test_resultado_solo_metadatos(self):
        jid = procesar(self.batch, self.service)["resultado"]["job_id"]
        self.service.trabajos.cerrar()
        query = mensaje("job", job_id=jid, accion="resultado")
        with patch.object(self.service, "job", return_value={
                "job_id": jid, "estado": "completed", "texto": "PRIVADO",
                "contenido": b"PRIVADO", "bytes": b"PRIVADO", "paginas": [{"texto": "PRIVADO"}],
                "hallazgos": ["aviso/P1: PRIVADO"], "motivo": "PRIVADO", "caracteres": 7}):
            result = procesar(query, self.service)["resultado"]
        self.assertEqual(result["hallazgos"], ["aviso/P1"])
        self.assertEqual(result["caracteres"], 7)
        self.assertNotIn("PRIVADO", json.dumps(result))

    def test_lineas_utf8_y_cierre(self):
        data = b'not-json\n' + b'x' * 65537 + b'\n'
        for req in (mensaje("inspect", ruta=str(self.src)),
                    mensaje("list_targets", "dos", formato_origen="png")):
            data += json.dumps(req, ensure_ascii=False).encode() + b"\n"
        child = subprocess.run(
            [sys.executable, "-m", "filex.escritorio", "--lectura", self.root,
             "--escritura", self.root, "--estado", self.base / "estado", "--sesion", "a"*32],
            input=data, capture_output=True, timeout=90)
        self.assertEqual(child.returncode, 0, child.stderr[-300:])
        a, b, c, d = map(json.loads, child.stdout.splitlines())
        self.assertIn("error", a)
        self.assertIn("error", b)
        self.assertIn("firma", c["resultado"])
        self.assertEqual(d["id"], "dos")
        self.assertEqual(d["resultado"]["origen"], "png")

    def test_contrato_json(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("schema validation runs in the migration CI job")
        schema = Path(__file__).resolve().parents[1] / "contracts/v1/escritorio.schema.json"
        contract = json.loads(schema.read_text(encoding="utf8"))
        jsonschema.Draft202012Validator.check_schema(contract)
        validator = jsonschema.Draft202012Validator(contract)
        first = procesar(self.batch, self.service)
        self.service.trabajos.cerrar()
        for req in [self.batch, mensaje("inspect", ruta=str(self.src)),
                    mensaje("inspect_batch", entradas=[str(self.src), str(self.root / "ausente")]),
                    mensaje("job", job_id=first["resultado"]["job_id"], accion="resultado"),
                    mensaje("list_targets", formato_origen="png"),
                    mensaje("convert", entrada=str(self.src), salida=str(self.root / "doc.pdf")),
                    mensaje("ocr", entrada=str(self.src), salida=str(self.root / "ocr.txt"))]:
            validator.validate(req)
            validator.validate(procesar(req, self.service))
        for invalid in [mensaje("shell"), dict(first, error="ocupado"),
                        mensaje("inspect_batch", entradas=[str(self.src)] * 33),
                        dict(first, resultado={"elementos": [{"texto": "privado"}]}),
                        dict(first, resultado={"texto": "privado"})]:
            self.assertFalse(validator.is_valid(invalid))

    def test_perdida_de_respuesta_no_reinicia_ocr(self):
        source = self.root / "imagen.png"
        source.write_bytes(b"fixture")
        req = mensaje("ocr", entrada=str(source), salida=str(self.root / "ocr.txt"))
        with patch("filex.ocr.reconocer_trabajo",
                   return_value={"ok": True, "texto": "PRIVADO", "caracteres": 7}) as worker:
            procesar(req, self.service)  # Simulate a lost acknowledgement.
            self.service.trabajos.cerrar()
            source.unlink()
            other = self.abrir()
            self.addCleanup(other.trabajos.cerrar)
            recovered = procesar(req, other)["resultado"]
            self.assertEqual(recovered["estado"], "completed")
            result = procesar(mensaje("job", job_id=recovered["job_id"], accion="resultado"), other)
            self.assertEqual(result["resultado"]["caracteres"], 7)
            self.assertNotIn("PRIVADO", json.dumps(result))
            self.assertEqual(worker.call_count, 1)


def _lote_activo():
    """Run in a separate interpreter. Stop between the first and last outputs."""
    import os
    from threading import Event
    from types import SimpleNamespace

    from filex import invocacion

    base, modo = Path(sys.argv[1]), sys.argv[2]
    peticion = json.load(sys.stdin)
    segunda = Event()
    liberar = Event()
    with patch("filex.motores.sondear_todos", return_value=[]):
        servicio = abrir(base / "datos", base / "datos", base / "estado", "a" * 32)

    def convertir(entrada, salida, *_args, **_kwargs):
        if Path(entrada).stem == "segunda":
            segunda.set()
            # The subprocess timeout bounds both waits. Hold the explicit
            # cancellation until its acknowledgement has been read.
            if modo == "cerrar":
                while not invocacion.hilo_cancelado():
                    liberar.wait(0.01)
            else:
                liberar.wait()
            return SimpleNamespace(ok=False, veredicto="fallo", motivo="cancelado")
        Path(salida).write_bytes(b"primera")
        return SimpleNamespace(ok=True, veredicto="ok", saltos=[], salida=salida)

    with patch.object(servicio.fx, "convertir", side_effect=convertir):
        inicio = procesar(peticion, servicio)["resultado"]
        if not segunda.wait(10):
            raise RuntimeError("el lote no llegó a la segunda entrada")
        print(json.dumps(inicio), flush=True)
        if modo == "caida":
            os._exit(23)  # Skip all interpreter cleanup while the worker owns its lock.
        if modo == "cancelar":
            cancelar = mensaje("job", job_id=inicio["job_id"], accion="cancelar")
            print(json.dumps(procesar(cancelar, servicio)), flush=True)
            liberar.set()
            # Closing the service also cancels. Wait first so that a broken
            # cancellation cannot be hidden by the shutdown path.
            servicio.trabajos.get(inicio["job_id"]).hilo.join()
        servicio.trabajos.cerrar()


class Recuperacion(unittest.TestCase):
    def lote(self, modo):
        base = Path(self.enterContext(TemporaryDirectory())).resolve()
        datos = base / "datos"
        datos.mkdir()
        entradas = [datos / (nombre + ".png") for nombre in ("primera", "segunda", "ultima")]
        for entrada in entradas:
            entrada.write_bytes(b"fixture")
        pedido = mensaje("batch", entradas=list(map(str, entradas)),
                         directorio_salida=str(datos), formato_destino="webp")
        child = subprocess.run([
            sys.executable, "-X", "utf8", "-c",
            "from pruebas.test_escritorio import _lote_activo; _lote_activo()",
            base, modo,
        ], input=json.dumps(pedido).encode(), capture_output=True, timeout=30)
        self.assertEqual(child.returncode, 23 if modo == "caida" else 0, child.stderr[-500:])
        inicio, *respuestas = map(json.loads, child.stdout.splitlines())
        jid = inicio["job_id"]
        self.assertEqual(inicio["estado"], "working")
        if modo == "cancelar":
            self.assertEqual(respuestas[0]["resultado"]["job_id"], jid)
            self.assertEqual(respuestas[0]["resultado"]["estado"], "working")
        salida = datos / "primera.webp"
        marca = salida.stat().st_mtime_ns
        with patch("filex.motores.sondear_todos", return_value=[]):
            servicio = abrir(datos, datos, base / "estado", "a" * 32)
        self.addCleanup(servicio.trabajos.cerrar)
        with patch.object(servicio.fx, "convertir") as motor:
            repetido = procesar(pedido, servicio)["resultado"]
            self.assertEqual(repetido["job_id"], jid)
            if modo == "caida":
                self.assertTrue(repetido["incierto"])
            consulta = mensaje("job", job_id=jid, accion="resultado")
            resultado = procesar(consulta, servicio)["resultado"]
            self.assertEqual(resultado["estado"], repetido["estado"])
            self.assertEqual(procesar(consulta, servicio)["resultado"], resultado)
            motor.assert_not_called()
        self.assertEqual(list(datos.glob("*.webp")), [salida])
        self.assertEqual(salida.read_bytes(), b"primera")
        self.assertEqual(salida.stat().st_mtime_ns, marca)
        return resultado

    def test_caida_con_lote_activo(self):
        resultado = self.lote("caida")
        self.assertEqual(resultado["estado"], "failed")
        self.assertTrue(resultado["incierto"])

    def test_cancelacion_y_cierre_con_lote_activo(self):
        for modo in ("cancelar", "cerrar"):
            with self.subTest(modo=modo):
                resultado = self.lote(modo)
                self.assertEqual(resultado["estado"], "cancelled")
                self.assertEqual(resultado["convertidos"], 1)
                self.assertEqual(resultado["n"], 3)
