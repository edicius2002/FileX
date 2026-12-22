"""Extracción por índice de presentación, sin pasar por la paleta de GIF."""
from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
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
