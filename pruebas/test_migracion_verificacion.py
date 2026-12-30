"""Guard the isolated verifier experiment against stale or incomplete evidence."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from filex import verificador


class Verificacion(unittest.TestCase):
    def test_descarta_truncamiento_y_no_guarda_entre_lecturas(self):
        from bench.migracion.verificacion import lectura_compartida
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "a.png"
            src.write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(128))
            with self.assertRaises(ValueError):
                with lectura_compartida(str(src)):
                    self.assertEqual(verificador.firma_real(str(src)), "png")
                    src.write_bytes(b"")
            with lectura_compartida(str(src)):
                self.assertEqual(verificador.firma_real(str(src)), "vacio")

    def test_sin_censo_no_publica_mediciones(self):
        from bench.migracion.verificacion import comparar
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "a.png"
            output = Path(tmp) / "b.webp"
            source.write_bytes(b"png")
            output.write_bytes(b"RIFF" + bytes(4) + b"WEBP")
            with self.assertRaises(ValueError):
                comparar(str(source), str(output), None, 1)

    def test_descarta_cambio_del_mismo_tamano(self):
        from bench.migracion.verificacion import lectura_compartida
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "a.png"
            src.write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(128))
            with self.assertRaises(ValueError):
                with lectura_compartida(str(src)):
                    self.assertEqual(verificador.firma_real(str(src)), "png")
                    src.write_bytes(bytes(136))
                    os.utime(src, (1000000000, 1000000000))
