"""AVI RIFF. Controles sin motores y contraste opcional con los cuatro orígenes."""
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from filex import verificador as v
from filex.certificacion import _fuente_ffmpeg
from filex.motores import FFmpeg


def bloque(tipo, datos):
    return tipo + struct.pack("<I", len(datos)) + datos + b"\0" * (len(datos) & 1)


def muestra(*, audios=2, ancho=64, declarado=None, formato=b"vids", cuadros=1,
            datos_video=b"abc", extra=b"", aac_vacio=False):
    # Sólo se simulan cabeceras y tamaños. La decodificación se prueba con FFmpeg.
    def pista(tipo, handler, escala, tasa, formato):
        cab = struct.pack("<4s4sIHH8I4H", tipo, handler, 0, 0, 0, 0, escala,
                          tasa, 0, 1, 0, 0, 0, 0, 0, 0, 0)
        return bloque(b"LIST", b"strl" + bloque(b"strh", cab) + bloque(b"strf", formato))

    avih = struct.pack("<14I", 41666, 0, 0, 0, cuadros, 0, audios + 1, 0,
                       declarado if declarado is not None else ancho, 48, 0, 0, 0, 0)
    video = pista(formato, b"H264", 1, 24,
                  struct.pack("<IiiHH4s20x", 40, ancho, 48, 1, 24, b"H264"))
    audio = pista(b"auds", b"\x01", 8, 375,
                  struct.pack("<HHIIHHH", 255, 2, 48000, 16000, 1536, 16, 0))
    hdrl = bloque(b"LIST", b"hdrl" + bloque(b"avih", avih) + video + audio * audios + extra)
    movi = bloque(b"00dc", datos_video)
    for i in range(1, audios + 1):
        movi += bloque(f"{i:02d}wb".encode(), b"" if aac_vacio else b"abc")
    return bloque(b"RIFF", b"AVI " + hdrl + bloque(b"LIST", b"movi" + movi))


class CabecerasAVI(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def sondear(self, datos):
        ruta = self.base / "prueba.avi"
        ruta.write_bytes(datos)
        with patch("subprocess.Popen", side_effect=AssertionError("sonda externa")):
            return v.sondear_en_proceso(str(ruta))

    def test_pistas_geometria_y_tiempos(self):
        s = self.sondear(muestra())
        self.assertEqual(s["categoria"], "av")
        self.assertEqual((s["n_pistas"], s["n_video"], s["n_audio"]), (3, 1, 2))
        video, primero, segundo = s["pistas"]
        self.assertEqual((video["ancho"], video["alto"]), (64, 48))
        self.assertEqual((primero["canales"], primero["sample_rate"]), (2, 48000))
        self.assertEqual(primero, segundo)
        self.assertAlmostEqual(primero["duracion_s"], 1024 / 48000, places=4)
        self.assertAlmostEqual(s["duracion_s"], 1 / 24, places=4)

    def test_control_degradado_falta_audio_y_se_redimensiono(self):
        original = self.sondear(muestra())
        degradado = self.sondear(muestra(audios=1, ancho=32))
        h = v.punto2_flujos(degradado, original, {})
        h += v.punto4_pedido(degradado, original, {})
        self.assertEqual({f["regla"] for f in h if f["severidad"] == "fallo"},
                         {"V3", "I1/V7"})

    def test_rechaza_cabeceras_incoherentes_truncados_y_pistas_vacias(self):
        for datos in (muestra(declarado=80), muestra(cuadros=2), muestra()[:-1],
                      muestra(datos_video=b""), muestra(aac_vacio=True),
                      muestra().replace(b"00dc\x03\0\0\0", b"00dc\xff\xff\xff\xff")):
            with self.subTest(tamano=len(datos)):
                s = self.sondear(datos)
                self.assertIn("error", s)
                self.assertEqual(v.punto3_propiedades(s, None, {})[0]["severidad"], "fallo")

    def test_variantes_y_topes_sin_cobertura(self):
        for datos in (muestra(formato=b"txts"), muestra(audios=16),
                      muestra(extra=bloque(b"LIST", b"odml")),
                      muestra() + bloque(b"RIFF", b"AVIX"),
                      muestra(extra=bloque(b"JUNK", b"") * 65536)):
            with self.subTest(tamano=len(datos)):
                s = self.sondear(datos)
                self.assertEqual(s["categoria"], "desconocida")
                self.assertNotIn("n_pistas", s)
                self.assertNotIn("error", s)

    def test_ajuste_de_tiempos_solo_avi_y_sin_copia(self):
        motor = FFmpeg()
        for destino, copia in (("avi", False), ("avi", True), ("mp4", False)):
            orden = motor.orden("entrada.mkv", "salida." + destino, {"copia": copia})
            if destino == "avi" and not copia:
                self.assertEqual(orden[orden.index("-avoid_negative_ts") + 1], "disabled")
            else:
                self.assertNotIn("-avoid_negative_ts", orden)


@unittest.skipUnless(shutil.which("ffmpeg"), "falta FFmpeg")
class AVIReal(unittest.TestCase):
    def test_avi_conserva_fotogramas_y_tonos_por_pista(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        motor = FFmpeg()
        for ext in ("mp4", "mkv", "mov", "webm"):
            with self.subTest(origen=ext):
                entrada, salida = base / f"dos.{ext}", base / f"{ext}.avi"
                subprocess.run(_fuente_ffmpeg("ffmpeg", entrada), check=True, timeout=30)
                orden = motor.orden(str(entrada), str(salida), {})
                subprocess.run(orden, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               timeout=30, check=True)
                s = v.sondear_en_proceso(str(salida))
                self.assertEqual((s["n_video"], s["n_audio"]), (1, 2))
                self.assertAlmostEqual(s["duracion_s"], 2, delta=0.05)
                self.assertAlmostEqual(s["pistas"][0]["duracion_s"], 2, places=3)
                leer = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(salida), "-map"]
                video = subprocess.check_output(leer + [
                    "0:v:0", "-vf", "scale=1:1", "-pix_fmt", "gray", "-fps_mode", "passthrough",
                    "-f", "rawvideo", "pipe:1"], timeout=30)
                self.assertEqual(len(video), 48)
                self.assertTrue(any(video))
                for i, hz in enumerate((440, 880)):
                    datos = subprocess.check_output(leer + [
                        f"0:a:{i}", "-ac", "1", "-ar", "8000", "-f", "s16le", "pipe:1"],
                        timeout=30)
                    # Cruces ascendentes por cero en un segundo interior de cada tono.
                    pcm = struct.unpack("<8000h", datos[8000:24000])
                    cruces = sum(a < 0 <= b for a, b in zip(pcm, pcm[1:]))
                    self.assertAlmostEqual(cruces, hz, delta=3)
