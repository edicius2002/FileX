"""Provenance belongs to the graph used for each reference observation."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bench.migracion import procedencia
from filex import motores, nucleo, sondeo
from filex.grafo import Arista


class Procedencia(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.motor = motor = motores.FFmpeg()
        motor.ruta = str(self.folder / "private-path")
        Path(motor.ruta).write_bytes(b"binary")
        motor.version = "1"
        motor.aristas = [Arista("wav", d, motor.nombre, build=motor.build)
                         for d in ("mp3", "flac")]
        motor.certificados = {"wav>flac": dict(importada=True, veredicto="ok",
                                               motivo="private-note")}

    def test_observa_el_inventario_real_una_vez_sin_ordenarlo(self):
        path = self.folder / "procedencia.json"
        with patch.object(motores, "sondear_todos", return_value=[self.motor]) as scan, \
                patch.object(nucleo, "barrer_huerfanos"), procedencia.registrar(path):
            fx = nucleo.FileX(entrada_unica="in.wav")
        scan.assert_called_once_with(origen="wav")
        self.assertIs(fx.disponibles[0], self.motor)
        raw = path.read_text("utf8")
        self.assertNotIn("private-", raw)
        info = json.loads(raw)
        self.assertEqual(info["sondeo"], sondeo.diagnostico())
        m = info["motores"][0]
        self.assertEqual([a["destino"] for a in m["aristas"]], ["mp3", "flac"])
        self.assertEqual(m["aristas"][1]["perfil"], "importada")
        self.assertIsNone(m["aristas"][0]["perfil"])
        self.assertEqual(len(m["entorno"]["identidad"]), 64)
        self.assertEqual(m["entorno"]["build"], self.motor.build)
        self.motor.aristas.reverse()
        self.assertNotEqual(info["motores"], procedencia.inventario([self.motor])["motores"])

    def test_etiquetas_distintas_con_el_mismo_id_y_motor_ausente(self):
        from filex.motor_contenedor import LibreOfficeEnContenedor
        doc = LibreOfficeEnContenedor()
        doc.ruta = "docker"
        with patch("filex.motor_contenedor.entorno", return_value={"imagen_id": "sha256:123"}):
            for name in ("filex-c13", "filex-c13:latest"):
                doc.imagen = name
                doc.version = f"29 · {name}@123"
                data = procedencia.inventario([doc, motores.FFmpeg()])["motores"]
                self.assertEqual(data[0]["imagen"], name)
                self.assertEqual(data[0]["entorno"]["identidad"], "sha256:123")
                self.assertIn(name, data[0]["entorno"]["build"])
                self.assertEqual(data[1], {"motor": "ffmpeg", "disponible": False})
