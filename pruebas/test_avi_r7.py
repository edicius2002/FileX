"""OpenDML con superíndice y uno o dos segmentos RIFF pequeños."""
import json
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest

from filex import verificador as v
from pruebas.test_avi import bloque


# Cuatro colores BGR, 4 por 2 píxeles sin relleno, dos fotogramas por segundo.
CUADROS = [bytes(color) * 8 for color in ((0, 0, 255), (0, 255, 0),
                                         (255, 0, 0), (255, 255, 255))]


def opendml(segmentos):
    n = 2 * segmentos
    avih = struct.pack("<14I", 500000, 48, 0, 0x10, 2, 0, 1, 24, 4, 2, 0, 0, 0, 0)
    strh = struct.pack("<4s4sIHH8I4H", b"vids", b"DIB ", 0, 0, 0, 0, 1, 2,
                       0, n, 24, 0, 0, 0, 0, 4, 2)
    strf = struct.pack("<IiiHHII16x", 40, 4, 2, 1, 24, 0, 24)

    def cabecera(entradas):
        indice = struct.pack("<HBBI4s12x", 4, 0, 0, segmentos, b"00db") + entradas
        pista = bloque(b"LIST", b"strl" + bloque(b"strh", strh) + bloque(b"strf", strf)
                       + bloque(b"indx", indice))
        odml = bloque(b"LIST", b"odml" + bloque(b"dmlh", struct.pack("<I244x", n)))
        return bloque(b"LIST", b"hdrl" + bloque(b"avih", avih) + pista + odml)

    # Reservar las entradas del superíndice hasta saber dónde empieza cada ix00.
    cab = cabecera(bytes(16 * segmentos))
    datos = bytearray()
    entradas = bytearray()
    for i in range(segmentos):
        prefijo = b"AVIX" if i else b"AVI " + cab
        movi = bloque(b"LIST", b"movi" + b"".join(
            bloque(b"00db", c) for c in CUADROS[2*i:2*i+2]))
        base = len(datos) + 8 + len(prefijo)
        ix = bloque(b"ix00", struct.pack("<HBBI4sQ4x4I", 2, 0, 1, 2, b"00db",
                                          base, 20, 24, 52, 24))
        entradas.extend(struct.pack("<QII", base + len(movi), len(ix), 2))
        antiguo = bloque(b"idx1", b"".join(struct.pack("<4sIII", b"00db", 16, p, 24)
                                           for p in (4, 36))) if not i else b""
        datos.extend(bloque(b"RIFF", prefijo + movi + ix + antiguo))
    datos[12:12 + len(cab)] = cabecera(entradas)
    return bytes(datos)


class OpenDML(unittest.TestCase):
    def setUp(self):
        self.ruta = Path(self.enterContext(tempfile.TemporaryDirectory())) / "colores.avi"

    def test_no_certifica_open_dml_ni_un_segundo_segmento_incompleto(self):
        doble = opendml(2)
        for datos in (opendml(1), doble, doble[:-50], doble[:doble.index(b"AVIX") - 8]):
            with self.subTest(tamano=len(datos)):
                self.ruta.write_bytes(datos)
                s = v.sondear_en_proceso(str(self.ruta))
                self.assertEqual(s["categoria"], "desconocida")
                self.assertNotIn("n_video", s)
                self.assertNotIn("duracion_s", s)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "falta FFmpeg")
    def test_contraste_de_recuentos_y_pixeles(self):
        doble = opendml(2)
        sin_avix = doble[:doble.index(b"AVIX") - 8]
        for datos, declarados, reales in ((opendml(1), 2, 2), (doble, 4, 4), (sin_avix, 4, 2)):
            with self.subTest(tamano=len(datos)):
                self.ruta.write_bytes(datos)
                info = subprocess.check_output([
                    "ffprobe", "-v", "error", "-count_frames", "-show_streams",
                    "-of", "json", str(self.ruta)], timeout=30)
                pista, = json.loads(info)["streams"]
                self.assertEqual((pista["width"], pista["height"]), (4, 2))
                self.assertEqual(int(pista["nb_frames"]), declarados)
                self.assertEqual(int(pista["nb_read_frames"]), reales)
                raw = subprocess.check_output([
                    "ffmpeg", "-nostdin", "-v", "error", "-i", str(self.ruta),
                    "-fps_mode", "passthrough", "-pix_fmt", "bgr24",
                    "-f", "rawvideo", "pipe:1"], timeout=30)
                self.assertEqual(raw, b"".join(CUADROS[:reales]))
