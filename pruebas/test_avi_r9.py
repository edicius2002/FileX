"""OpenDML con dos pistas DIB24 intercaladas y de idéntica longitud."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from filex import verificador as v
from pruebas.test_avi_r7 import CUADROS, opendml
from pruebas.test_avi_r8 import cambiar
from scripts.verificar_opendml import cargas, cargas_por_pista


# Ocho cuadros distinguibles aunque cualquier cruce preserve los tamaños.
OTROS = [bytes((i, 91, 173)) * 8 for i in range(4)]
PISTAS = [CUADROS, OTROS]


class OpenDMLVariasPistas(unittest.TestCase):
    def test_separa_cuadros_y_limita_pistas(self):
        for n in (1, 2):
            datos = opendml(n, PISTAS)
            self.assertEqual(cargas_por_pista(datos), [p[:2*n] for p in PISTAS])
            with self.assertRaises(ValueError):
                cargas(datos)
        self.assertEqual(cargas_por_pista(opendml(2, PISTAS * 8)), PISTAS * 8)
        with self.assertRaises(ValueError):
            cargas_por_pista(opendml(2, PISTAS * 8 + [CUADROS]))

    def test_truncados_en_cada_byte_y_segmento_extra(self):
        datos = opendml(2, PISTAS)
        for fin in range(len(datos)):
            with self.subTest(fin=fin), self.assertRaises(ValueError):
                cargas_por_pista(datos[:fin])
        with self.assertRaises(ValueError):
            cargas_por_pista(datos + datos[datos.index(b"AVIX") - 8:])

    def test_rechaza_cruces_entre_pistas_y_segmentos(self):
        d = opendml(2, PISTAS)
        raiz = d.rindex(b"indx") + 8
        ix = d.index(b"ix01") + 8
        ultimo = d.rindex(b"ix01") + 8
        idx1 = d.index(b"idx1") + 8
        primera = int.from_bytes(b"00db", "little")
        for pos, valor in (
            (d.rindex(b"strh") + 40, 3), (d.rindex(b"strf") + 12, 2),
            (raiz + 8, primera), (raiz + 24, d.index(b"ix00")),
            (raiz + 40, d.rindex(b"ix00")), (raiz + 40, ix - 8),
            (ultimo - 8, int.from_bytes(b"ix00", "little")),
            (ultimo + 8, primera), (ultimo + 24, 20), (ultimo + 32, 52),
            (idx1 + 16, primera), (idx1 + 24, 4), (d.index(OTROS[2]) - 8, primera),
        ):
            with self.subTest(pos=pos, valor=valor), self.assertRaises(ValueError):
                cargas_por_pista(cambiar(d, pos, valor))
        # Ambos índices remiten al primer cuadro de 00db en vez del de 01db.
        cruzado = cambiar(cambiar(d, ix + 24, 20), idx1 + 24, 4)
        with self.assertRaisesRegex(ValueError, "entrada ix"):
            cargas_por_pista(cruzado)

    def test_filex_coteja_todos_los_indices_y_segmentos(self):
        ruta = Path(self.enterContext(tempfile.TemporaryDirectory())) / "pistas.avi"
        datos = opendml(2, PISTAS)
        ruta.write_bytes(datos)
        s = v.sondear_en_proceso(str(ruta))
        self.assertEqual((s["n_pistas"], s["n_video"], s["n_audio"]), (2, 2, 0))
        self.assertEqual(s["duracion_s"], 2)
        self.assertEqual(s["pistas"], [dict(tipo="video", codec="rawvideo", ancho=4,
                                             alto=2, duracion_s=2.0)] * 2)
        self.assertEqual(v.punto3_propiedades(s, None, {}), [])
        corte = datos.index(b"AVIX") - 8
        for muestra in (datos[:corte], datos + datos[corte:],
                        cambiar(datos, datos.rindex(b"indx") + 48, datos.rindex(b"ix00")),
                        cambiar(datos, datos.index(b"idx1") + 32, 4),
                        cambiar(datos, datos.rindex(b"ix01") + 32, 20)):
            ruta.write_bytes(muestra)
            s = v.sondear_en_proceso(str(ruta))
            self.assertEqual(s["categoria"], "ilegible")
            self.assertNotIn("n_video", s)
            self.assertEqual(v.punto3_propiedades(s, None, {})[0]["severidad"], "fallo")

    def test_variantes_de_opendml_siguen_sin_cobertura(self):
        ruta = Path(self.enterContext(tempfile.TemporaryDirectory())) / "pistas.avi"
        datos = opendml(2, PISTAS)
        for muestra in (opendml(2, PISTAS * 9), datos.replace(b"DIB ", b"MJPG"),
                        cambiar(datos, datos.index(b"avih") + 8, 250000),
                        cambiar(datos, datos.rindex(b"strh") + 32, 25),
                        cambiar(datos, datos.rindex(b"strh") + 16, 1),
                        cambiar(datos, datos.rindex(b"strf") + 24, 1),
                        datos + bytes(8 << 20)):
            ruta.write_bytes(muestra)
            s = v.sondear_en_proceso(str(ruta))
            self.assertEqual(s["categoria"], "desconocida")
            self.assertNotIn("n_video", s)
            self.assertNotIn("duracion_s", s)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "falta FFmpeg")
    def test_contraste_por_pista_y_cuadro(self):
        ruta = Path(self.enterContext(tempfile.TemporaryDirectory())) / "pistas.avi"
        d = opendml(2, PISTAS)
        sin_avix = d[:d.index(b"AVIX") - 8]
        # La sustitución conserva los índices y solo cambia el tercer cuadro de 01db.
        alterado = d.replace(OTROS[2], CUADROS[2])
        segunda = OTROS.copy()
        segunda[2] = CUADROS[2]
        cortas = [p[:2] for p in PISTAS]
        for caso, datos, esperados, declarados in (
            ("simple", opendml(1, PISTAS), cortas, 2),
            ("doble", d, PISTAS, 4),
            ("sin AVIX", sin_avix, cortas, 4),
            ("sustitución", alterado, [CUADROS, segunda], 4),
        ):
            with self.subTest(caso=caso):
                ruta.write_bytes(datos)
                if datos == sin_avix:
                    with self.assertRaises(ValueError):
                        cargas_por_pista(datos)
                else:
                    self.assertEqual(cargas_por_pista(datos), esperados)
                info = subprocess.check_output([
                    "ffprobe", "-v", "error", "-count_frames", "-show_streams",
                    "-of", "json", str(ruta)], timeout=30)
                pistas = json.loads(info)["streams"]
                self.assertEqual(len(pistas), 2)
                for j, pista in enumerate(pistas):
                    with self.subTest(pista=j):
                        self.assertEqual(int(pista["nb_frames"]), declarados)
                        self.assertEqual(int(pista["nb_read_frames"]), len(esperados[j]))
                        raw = subprocess.check_output([
                            "ffmpeg", "-nostdin", "-v", "error", "-hwaccel", "none",
                            "-i", str(ruta), "-map", f"0:v:{j}", "-fps_mode", "passthrough",
                            "-pix_fmt", "bgr24", "-f", "rawvideo", "pipe:1"], timeout=30)
                        self.assertEqual(len(raw), 24 * len(esperados[j]))
                        for k, cuadro in enumerate(esperados[j]):
                            with self.subTest(cuadro=k):
                                self.assertEqual(raw[24*k:24*(k+1)], cuadro)
