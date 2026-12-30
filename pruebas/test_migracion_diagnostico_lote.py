"""Publicación y muestreo de un lote sin motores ni sockets."""
import io
import json
import tempfile
import unittest
from pathlib import Path

from bench.migracion.diagnostico_lote import Seguimiento


class DiagnosticoLote(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.out = base / "out"
        self.out.mkdir()
        self.stream = io.StringIO()
        self.control = b"webp de control"
        self.trace = Seguimiento(self.out, self.control, self.stream)
        self.inputs = [base / f"{i:05d}.png" for i in range(932, 942)]

    def request(self, path, body=None):
        if path == "/lote":
            self.assertEqual(Path(body["directorio_salida"]), self.out)
            self.assertEqual(len(body["entradas"]), 5)
            self.jid = Path(body["entradas"][0]).stem
            for source in body["entradas"]:
                target = self.out / (Path(source).stem + ".webp")
                target.write_bytes(self.control)
                self.trace.publicada(target)
            return dict(job_id=self.jid, estado="working")
        self.assertEqual(path, f"/trabajos/{self.jid}?accion=resultado")
        return dict(job_id=self.jid, estado="completed", convertidos=5,
                    fallidos=0, veredictos={"ok": 5})

    def eventos(self, etapa):
        return [r for r in map(json.loads, self.stream.getvalue().splitlines()) if r["etapa"] == etapa]

    def test_perdida_despues_del_cierre_no_pasa_por_exito(self):
        self.trace.enviar(self.request, self.inputs)
        (self.out / "00940.webp").unlink()
        with self.assertRaises(ValueError):
            self.trace.validar()
        self.assertEqual(len(self.eventos("publicacion")), 10)
        self.assertEqual([r["job_id"] for r in self.eventos("cierre")], ["00932", "00937"])
        self.assertEqual([r["presentes"] for r in self.eventos("cierre")], [5, 10])
        self.assertEqual(self.eventos("validacion")[0]["ausentes"], ["00940.webp"])

    def test_corrupcion_al_cierre_sigue_invalidando_si_se_restaura(self):
        target = self.out / "00940.webp"

        def request(path, body=None):
            reply = self.request(path, body)
            if reply["estado"] == "completed" and target.exists():
                target.write_bytes(b"x" * len(self.control))
            return reply

        self.trace.enviar(request, self.inputs)
        target.write_bytes(self.control)
        with self.assertRaises(ValueError):
            self.trace.validar()
        self.assertEqual(self.eventos("cierre")[1]["distintas"], ["00940.webp"])
        self.assertEqual(self.eventos("validacion")[0]["distintas"], [])

    def test_doble_publicacion_igual_no_convalida_el_lote(self):
        self.trace.enviar(self.request, self.inputs)
        self.trace.publicada(self.out / "00940.webp")
        with self.assertRaises(ValueError):
            self.trace.validar()
        self.assertEqual(self.eventos("validacion")[0]["repetidas"], ["00940.webp"])

    def test_dos_subtrabajos_correctos(self):
        self.trace.enviar(self.request, self.inputs)
        self.trace.validar()
        self.assertEqual(self.eventos("validacion")[0]["presentes"], 10)

    def test_rechaza_segundo_grupo_largo_antes_del_primer_envio(self):
        entradas = [Path(f"C:/tmp/{i:05d}.png") for i in range(500)]
        entradas += [Path("C:/tmp") / ("á" * 40) / f"{i:05d}.png" for i in range(500, 1000)]
        with self.assertRaisesRegex(ValueError, "MAX_CUERPO"):
            self.trace.enviar(self.request, entradas)
        self.assertEqual(self.eventos("envio"), [])
