"""Extracción por índice de presentación, sin pasar por la paleta de GIF."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from filex import cli, motores
from filex.nucleo import FileX
from filex.servicio import COMPLETADO, Servicio, Trabajos


class Fotograma(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.base / "cache")))
        ff, im = motores.FFmpeg(), motores.ImageMagick()
        for m in (ff, im):
            m.sondear()
            if not m.disponible:
                self.skipTest("falta " + m.nombre)
            m.aristas = m._aristas()
        with patch("filex.nucleo._motores.sondear_todos", return_value=[ff, im]):
            self.fx = FileX(raices_lectura=[str(self.base)], raices_escritura=[str(self.base)])
        self.ff, self.im = ff.binario, im.binario

    def video(self):
        entrada = self.base / "colores.mkv"
        datos = b"".join(bytes(rgb) * (128 * 72)
                         for rgb in ((255, 0, 0), (0, 255, 0), (0, 0, 255)))
        subprocess.run([self.ff, "-v", "error", "-f", "rawvideo", "-s", "128x72",
                        "-pix_fmt", "rgb24", "-r", "30", "-i", "-", "-c:v", "ffv1",
                        "-pix_fmt", "bgr0", str(entrada)], input=datos, timeout=30, check=True)
        return entrada

    def portada(self):
        cubierta = self.base / "cubierta.jpg"
        subprocess.run([self.ff, "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64",
                        "-frames:v", "1", "-update", "1", str(cubierta)], timeout=30, check=True)
        return str(cubierta)

    @unittest.skipUnless(shutil.which("ffprobe"), "falta ffprobe")
    def test_intervalos_variables_con_segunda_pista_preferida_y_caratula(self):
        entrada = str(self.base / "variable.mp4")
        # La segunda pista es más grande, predeterminada y contiene más cuadros.
        # La primera usa cuadros B y marcas de presentación no equidistantes.
        subprocess.run([
            self.ff, "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=160x96:r=10:d=0.6",
            "-f", "lavfi", "-i", "color=blue:s=320x240:r=10:d=1", "-i", self.portada(),
            "-map", "0:v", "-map", "1:v", "-map", "2:v", "-filter:v:0", "setpts=N*N+N",
            "-fps_mode:v:0", "vfr", "-c:v", "mpeg4", "-bf:v:0", "2", "-c:v:2", "copy",
            "-disposition:v:0", "0", "-disposition:v:1", "default",
            "-disposition:v:2", "attached_pic", entrada,
        ], timeout=30, check=True)
        info = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-of", "json", "-show_entries",
            "stream=index:stream_disposition=default,attached_pic:frame=pts_time,stream_index",
            entrada], timeout=30))
        pistas = info["streams"]
        self.assertEqual([p["disposition"]["default"] for p in pistas[:2]], [0, 1])
        self.assertEqual(pistas[2]["disposition"]["attached_pic"], 1)
        tiempos = [float(f["pts_time"]) for f in info["frames"] if f["stream_index"] == 0]
        self.assertEqual(tiempos, [0, 0.2, 0.6, 1.2, 2, 3])
        # Referencia secuencial por índice absoluto sin filtro select.
        ref = subprocess.check_output([
            self.ff, "-v", "error", "-i", entrada, "-map", "0:0", "-fps_mode", "passthrough",
            "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], timeout=30)
        tam = 160 * 96 * 3
        self.assertEqual(len(ref), tam * len(tiempos))
        self.assertEqual(len(set(ref[i:i + tam] for i in range(0, len(ref), tam))), 6)
        salida = self.base / "variable.png"
        for n in range(1, 7):
            with self.subTest(n=n):
                c = self.fx.convertir(entrada, str(salida), {"fotograma": n})
                self.assertTrue(c.ok, c.motivo)
                rgb = subprocess.check_output([self.im, str(salida), "-depth", "8", "rgb:-"],
                                              timeout=15)
                self.assertTrue(rgb == ref[(n - 1) * tam:n * tam])
        anterior = salida.read_bytes()
        self.assertFalse(self.fx.convertir(entrada, str(salida), {"fotograma": 7}).ok)
        self.assertEqual(salida.read_bytes(), anterior)

    def test_audio_con_caratula_no_es_pista_de_video(self):
        entrada = str(self.base / "audio.mp4")
        subprocess.run([self.ff, "-v", "error", "-f", "lavfi", "-i", "sine=duration=0.2",
                        "-i", self.portada(), "-map", "0:a", "-map", "1:v", "-c:v", "copy",
                        "-disposition:v", "attached_pic", entrada], timeout=30, check=True)
        salida = self.base / "anterior.png"
        salida.write_bytes(b"anterior")
        c = self.fx.convertir(entrada, str(salida), {"fotograma": 1})
        self.assertFalse(c.ok)
        self.assertIn("fotograma", c.motivo)
        self.assertEqual(salida.read_bytes(), b"anterior")

    def test_selecciona_en_el_original_sin_cambiar_la_ruta_predeterminada(self):
        entrada = str(self.video())
        self.assertFalse(self.fx.planificar(entrada, "x.png").hay)
        self.assertIn("gif", self.fx.planificar(entrada, "x.jpg").camino.formatos)
        for n, ext in ((1, "png"), (2, "bmp"), (3, "jpg")):
            with self.subTest(n=n):
                salida = self.base / ("captura." + ext)
                c = self.fx.convertir(entrada, str(salida), {"fotograma": n})
                self.assertTrue(c.ok, c.motivo)
                self.assertNotIn("gif", c.camino.formatos)
                self.assertEqual(c.saltos[0].arista.motor, "ffmpeg")
                self.assertTrue(all(not s.sobrantes for s in c.saltos))
                pixeles = subprocess.check_output([self.im, str(salida), "-depth", "8", "rgb:-"],
                                                   timeout=15)
                self.assertEqual(len(pixeles), 128 * 72 * 3)
                for canal in range(3):
                    valor = 255 if canal == n - 1 else 0
                    self.assertLessEqual(max(abs(x - valor) for x in pixeles[canal::3]),
                                         3 if ext == "jpg" else 0)

    def test_cli_y_servicio_planifican_la_misma_captura(self):
        entrada = str(self.video())
        salida = str(self.base / "cli.png")
        args = [entrada, salida, "--fotograma", "2"]
        with patch("filex.cli.FileX", return_value=self.fx), redirect_stdout(io.StringIO()) as out, \
                redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(["plan", *args]), 0)
            self.assertIn("fotograma 2", out.getvalue())
            self.assertEqual(cli.main(["convertir", *args, "--params", '{"fotograma": 3}']), 2)
            self.assertIn("una sola vez", err.getvalue())
            self.assertFalse(Path(salida).exists())
            self.assertEqual(cli.main(["convertir", *args]), 0)
        servicio = Servicio(self.fx, Trabajos(str(self.base / "trabajos")))
        otra = str(self.base / "servicio.png")
        self.assertNotIn("job_id", servicio.convert(entrada, otra, parametros={"fotograma": 0}))
        r = servicio.convert(entrada, otra, parametros={"fotograma": 2})
        self.assertEqual(r["camino"], ["mkv", "png"])
        trabajo = servicio.trabajos.get(r["job_id"])
        trabajo.hilo.join(30)
        self.assertEqual(trabajo.estado, COMPLETADO)
        self.assertEqual(Path(salida).read_bytes(), Path(otra).read_bytes())

    def test_fallo_de_numero_o_formato_conserva_el_destino(self):
        entrada = str(self.video())
        for n, ext in ((0, "jpg"), (-1, "jpg"), (True, "jpg"), ("1", "jpg"),
                       (None, "jpg"), (1.5, "jpg"), (2**32, "png"), (1, "gif"),
                       (4, "png"), (4, "jpg")):
            with self.subTest(n=n, ext=ext):
                salida = self.base / ("anterior." + ext)
                salida.write_bytes(b"anterior")
                c = self.fx.convertir(entrada, str(salida), {"fotograma": n})
                self.assertFalse(c.ok)
                self.assertIn("fotograma", c.motivo)
                self.assertEqual(salida.read_bytes(), b"anterior")
        self.assertFalse(self.fx.planificar("x.png", "x.jpg", {"fotograma": 1}).hay)
        self.assertFalse(self.fx.planificar(entrada, "x.png", {"fotograma": 1, "fps": 12}).hay)
