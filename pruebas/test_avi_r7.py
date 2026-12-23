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


def opendml(segmentos, pistas=(CUADROS,)):
    n = 2 * segmentos
    ids = [f"{j:02d}db".encode() for j in range(len(pistas))]
    avih = struct.pack("<14I", 500000, 48 * len(pistas), 0, 0x10, 2, 0,
                       len(pistas), 24, 4, 2, 0, 0, 0, 0)
    strh = struct.pack("<4s4sIHH8I4H", b"vids", b"DIB ", 0, 0, 0, 0, 1, 2,
                       0, n, 24, 0, 0, 0, 0, 4, 2)
    strf = struct.pack("<IiiHHII16x", 40, 4, 2, 1, 24, 0, 24)

    def cabecera(entradas):
        listas = bytearray()
        for nombre, tabla in zip(ids, entradas, strict=True):
            indice = struct.pack("<HBBI4s12x", 4, 0, 0, segmentos, nombre) + tabla
            listas.extend(bloque(b"LIST", b"strl" + bloque(b"strh", strh)
                                 + bloque(b"strf", strf) + bloque(b"indx", indice)))
        odml = bloque(b"LIST", b"odml" + bloque(b"dmlh", struct.pack("<I244x", n)))
        return bloque(b"LIST", b"hdrl" + bloque(b"avih", avih) + listas + odml)

    # Reservar los superíndices hasta conocer la posición de los ixNN.
    cab = cabecera([bytes(16 * segmentos) for _ in pistas])
    datos = bytearray()
    entradas = [bytearray() for _ in pistas]
    for i in range(segmentos):
        prefijo = b"AVIX" if i else b"AVI " + cab
        contenido = bytearray(b"movi")
        idx1 = bytearray()
        posiciones = [bytearray() for _ in pistas]
        for k in range(2*i, 2*i+2):
            for j, pista in enumerate(pistas):
                cuadro = pista[k]
                # idx1 apunta a la cabecera desde movi, ixNN a la carga desde LIST.
                idx1.extend(struct.pack("<4sIII", ids[j], 16, len(contenido), len(cuadro)))
                posiciones[j].extend(struct.pack("<II", len(contenido) + 16, len(cuadro)))
                contenido.extend(bloque(ids[j], cuadro))
        movi = bloque(b"LIST", contenido)
        base = len(datos) + 8 + len(prefijo)
        indices = bytearray()
        for j, nombre in enumerate(ids):
            cab_ix = struct.pack("<HBBI4sQ4x", 2, 0, 1, 2, nombre, base)
            ix = bloque(f"ix{j:02d}".encode(), cab_ix + posiciones[j])
            entradas[j].extend(struct.pack("<QII", base + len(movi) + len(indices), len(ix), 2))
            indices.extend(ix)
        antiguo = bloque(b"idx1", idx1) if not i else b""
        datos.extend(bloque(b"RIFF", prefijo + movi + indices + antiguo))
    datos[12:12 + len(cab)] = cabecera(entradas)
    return bytes(datos)


class OpenDML(unittest.TestCase):
    def setUp(self):
        self.ruta = Path(self.enterContext(tempfile.TemporaryDirectory())) / "colores.avi"

    def test_solo_acredita_segmentos_completos(self):
        for n in (1, 2):
            self.ruta.write_bytes(opendml(n))
            s = v.sondear_en_proceso(str(self.ruta))
            self.assertEqual((s["n_video"], s["n_audio"], s["duracion_s"]), (1, 0, n))
            self.assertEqual(v.punto3_propiedades(s, None, {}), [])
        doble = opendml(2)
        for datos in (doble[:-50], doble[:doble.index(b"AVIX") - 8]):
            with self.subTest(tamano=len(datos)):
                self.ruta.write_bytes(datos)
                s = v.sondear_en_proceso(str(self.ruta))
                self.assertEqual(s["categoria"], "ilegible")
                self.assertEqual(v.punto3_propiedades(s, None, {})[0]["severidad"], "fallo")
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
