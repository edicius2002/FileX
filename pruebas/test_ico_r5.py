"""Controles del cotejo externo de ICO, incluidos falsos positivos plausibles."""
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest

from filex.motores import ImageMagick
from scripts.validar_ico import cotejar, decodificar, referencia


def dos_iconos():
    """Dos DIB de 1×2. El píxel superior del primero es transparente."""
    cab = struct.pack("<IiiHHIIiiII", 40, 1, 4, 1, 32, 0, 8, 0, 0, 0, 0)
    primero = cab + bytes.fromhex("0000ff80 00000000 00000000 80000000")
    segundo = cab + bytes.fromhex("00ff00ff ff0000ff 00000000 00000000")
    directorio = struct.pack("<HHH", 0, 1, 2)
    for inicio in (38, 38 + len(primero)):
        directorio += struct.pack("<4BHHII", 1, 2, 0, 0, 1, 32, len(primero), inicio)
    return directorio + primero + segundo


class CotejoICO(unittest.TestCase):
    medidas = [(1, 2), (1, 2)]
    rgba = bytes.fromhex("00000000 ff000080 0000ffff 00ff00ff")

    def test_decodifica_bgra_de_abajo_arriba_y_respeta_orden_y_alfa(self):
        r = cotejar(dos_iconos(), self.medidas, self.rgba)
        self.assertEqual((r["imagenes"], r["pixeles"]), (2, 4))
        self.assertEqual((r["transparentes"], r["semitransparentes"]), (1, 1))

    def test_cabeceras_datos_y_mascara_incoherentes(self):
        for pos, valor in [(2, 2), (4, 0), (6, 0), (12, 24), (18, 37), (34, 38),
                           (38, 41), (46, 2), (54, 1), (90, 0)]:
            with self.subTest(pos=pos):
                datos = bytearray(dos_iconos())
                datos[pos] = valor
                with self.assertRaises(ValueError):
                    list(decodificar(datos))
        for fin in (0, 5, 37, -1):
            with self.subTest(fin=fin), self.assertRaises(ValueError):
                list(decodificar(dos_iconos()[:fin]))

    def test_detecta_cambio_de_color_alfa_orden_o_recuento(self):
        for pos in (78, 81):
            with self.subTest(pos=pos), self.assertRaisesRegex(ValueError, "RGBA"):
                datos = bytearray(dos_iconos())
                datos[pos] ^= 1
                cotejar(datos, self.medidas, self.rgba)
        with self.assertRaisesRegex(ValueError, "RGBA"):
            cotejar(dos_iconos(), self.medidas, self.rgba[8:] + self.rgba[:8])
        with self.assertRaisesRegex(ValueError, "número"):
            cotejar(dos_iconos(), self.medidas[:1], self.rgba[:8])
        with self.assertRaisesRegex(ValueError, "tamaño"):
            cotejar(dos_iconos(), [(2, 1), (1, 2)], self.rgba)

    @unittest.skipUnless(shutil.which("magick"), "falta ImageMagick")
    def test_png_con_alfa_parcial_antes_y_despues_de_reducir(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        fuente, destino = base / "bandas.png", base / "bandas.ico"
        for tam, esperado in (("96x48", "96x48"), ("320x170", "256x136")):
            with self.subTest(tam=tam):
                subprocess.run(["magick", "-size", tam, "xc:none", "-fill", "#00ff0080",
                                "-draw", "rectangle 24,0 60,169", "-fill", "red", "-draw",
                                "rectangle 61,0 319,169", str(fuente)], check=True, timeout=30)
                argv, _ = ImageMagick().orden(str(fuente), str(destino), {})
                subprocess.run(argv, check=True, timeout=30)
                datos = destino.read_bytes()
                r = cotejar(datos, *referencia("magick", fuente))
                self.assertEqual(r["iconos"], {esperado: 1})
                (_, rgba), = decodificar(datos)
                self.assertEqual(rgba[3], 0)
                self.assertEqual(rgba[4*35:4*36], bytes.fromhex("00ff0080"))
                self.assertEqual(rgba[-4:], bytes.fromhex("ff0000ff"))
