"""Contraste de índices OpenDML, cargas físicas y decodificación secuencial."""
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest

from pruebas.test_avi_r7 import CUADROS, opendml
from scripts.verificar_opendml import cargas


def cambiar(datos, pos, valor):
    copia = bytearray(datos)
    struct.pack_into("<I", copia, pos, valor)
    return bytes(copia)


class IndicesOpenDML(unittest.TestCase):
    def test_cargas_segun_segmentos(self):
        for n in (1, 2):
            self.assertEqual(cargas(opendml(n)), CUADROS[:2*n])

    def test_rechaza_incoherencias_incluso_con_cargas_completas(self):
        d = opendml(2)
        raiz = d.index(b"indx") + 8
        ix = d.rindex(b"ix00") + 8
        antiguo = d.index(b"idx1") + 8
        for pos, valor in (
            (d.index(b"avih") + 24, 4), (d.index(b"dmlh") + 8, 2),
            (d.index(b"strh") + 40, 5), (raiz + 4, 1),
            (raiz + 40, d.index(b"ix00")), (raiz + 48, 40), (raiz + 52, 3),
            (ix + 4, 3), (ix + 8, 0), (ix + 12, 0), (ix + 24, 52), (ix + 28, 23),
            (antiguo + 8, 36), (antiguo + 12, 25), (d.rindex(b"00db", 0, ix-8) + 4, 23),
        ):
            with self.subTest(pos=pos), self.assertRaises(ValueError):
                cargas(cambiar(d, pos, valor))

    def test_truncados_en_cada_byte_y_segmento_extra(self):
        d = opendml(2)
        for fin in range(len(d)):
            with self.subTest(fin=fin), self.assertRaises(ValueError):
                cargas(d[:fin])
        with self.assertRaises(ValueError):
            cargas(d + d[d.index(b"AVIX") - 8:])

    @unittest.skipUnless(shutil.which("ffmpeg"), "falta FFmpeg")
    def test_pixeles_incluso_al_perder_un_segmento_o_alterar_la_carga(self):
        ruta = Path(self.enterContext(tempfile.TemporaryDirectory())) / "prueba.avi"
        d = opendml(2)
        corte = d.index(b"AVIX") - 8
        # Un cambio de píxeles que conserva el tamaño elude el control de índices.
        pos = d.index(CUADROS[2], corte)
        alterado = d[:pos] + CUADROS[0] + d[pos + 24:]
        self.assertNotEqual(cargas(alterado), CUADROS)
        for datos, esperados in ((opendml(1), CUADROS[:2]), (d, CUADROS),
                                 (d[:corte], CUADROS[:2]), (alterado, cargas(alterado))):
            with self.subTest(tamano=len(datos)):
                ruta.write_bytes(datos)
                raw = subprocess.check_output([
                    "ffmpeg", "-nostdin", "-v", "error", "-i", str(ruta), "-map", "0:v:0",
                    "-fps_mode", "passthrough", "-pix_fmt", "bgr24", "-f", "rawvideo", "pipe:1"
                ], timeout=30)
                self.assertEqual(raw, b"".join(esperados))
                if datos == d[:corte]:
                    with self.assertRaises(ValueError):
                        cargas(datos)
                else:
                    self.assertEqual(raw, b"".join(cargas(datos)))
