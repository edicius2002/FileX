"""Engine-independent negative controls for the migration timings."""
import json
import tempfile
import unittest
from pathlib import Path

from filex.api import MAX_CUERPO
from bench.migracion.latencia import CONTROLES, comprobar, grupos_http, orden, validar_archivo


class Latencia(unittest.TestCase):
    def test_excluye_salida_sin_verificar(self):
        complete = dict.fromkeys(CONTROLES, True)
        comprobar("ok", complete)
        for verdict, coverage in [("ok", {}), ("ok", dict(complete, **{"5_escritura": False})),
                                  ("fallo", complete), ("ok_parcial", complete)]:
            with self.assertRaises(ValueError):
                comprobar(verdict, coverage)

    def test_compara_mismo_motor_y_parametros(self):
        args = ["magick", "-limit", "thread", "4", "in.png", "-quality", "80", "out.webp"]
        orden("imagemagick", args)
        for name, command in [("ffmpeg", args), ("imagemagick", args[:-2] + ["85", args[-1]])]:
            with self.assertRaises(ValueError):
                orden(name, command)

    def test_extension_falsa_y_salida_corrupta(self):
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder) / "bad.png"
            f.write_bytes(b"not an image")
            with self.assertRaises(ValueError):
                validar_archivo(f, "png")
            f = f.with_suffix(".webp")
            f.write_bytes(b"RIFF" + bytes(4) + b"WEBP")
            with self.assertRaises(ValueError):
                validar_archivo(f, "webp")

    def test_http_preserva_orden_y_limite(self):
        inputs = ["a" * 130 + f"/{i}.png" for i in range(1000)]
        groups = list(grupos_http(inputs, "out"))
        self.assertGreater(len(groups), 1)
        self.assertEqual([x for g in groups for x in g["entradas"]], inputs)
        self.assertTrue(all(len(json.dumps(g).encode()) <= MAX_CUERPO for g in groups))
