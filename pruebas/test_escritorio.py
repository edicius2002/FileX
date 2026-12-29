"""Public desktop protocol. Engine discovery is unnecessary for these cases."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import unittest
from unittest.mock import patch

from filex.escritorio import abrir, procesar


def mensaje(metodo, id="uno", **args):
    return {"version": 1, "id": id, "metodo": metodo, "args": args}


class Escritorio(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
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
                    mensaje("job", job_id=first["resultado"]["job_id"], accion="resultado"),
                    mensaje("list_targets", formato_origen="png"),
                    mensaje("convert", entrada=str(self.src), salida=str(self.root / "doc.pdf")),
                    mensaje("ocr", entrada=str(self.src), salida=str(self.root / "ocr.txt"))]:
            validator.validate(req)
            validator.validate(procesar(req, self.service))
        for invalid in [mensaje("shell"), dict(first, error="ocupado"),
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
