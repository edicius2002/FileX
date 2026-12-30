"""Ejecuta reconocer completo. Solo se simulan el subproceso y la tarjeta."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bench.migracion.residencia_ocr import residencia
from filex import ocr, sidecar
from filex.nucleo import FileX


class ResidenciaOCR(TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory()))
        self.entrada = self.base / "pagina.png"
        self.entrada.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
                                 b"\0\0\0\x20\0\0\0\x10\x08\x00\x00\x00\x00")
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos"))
        self.fx = FileX(raices_lectura=[str(self.base)])
        self.creados = creados = []

        class Doble(sidecar.Trabajador):
            fallo = None
            restos = False
            dejar_archivo = False

            def arrancar(self):
                creados.append(self)
                self.activo = True
                self.pedidos = []
                proveedores = ocr.PROVEEDORES_CPU if self.dispositivo == "cpu" else ocr.PROVEEDORES_CUDA
                self.meta = dict(proveedor=proveedores[self.motor], idioma="multilingüe")

            def vivo(self):
                return self.activo

            def pedir(self, orden, timeout):
                self.pedidos.append((orden, timeout))
                if self.fallo:
                    raise self.fallo
                self.restos = self.dejar_archivo
                return dict(ok=True, texto="fila" if orden.get("por_filas") else "columna")

            def sobrantes(self):
                return ["extra"] if self.restos else []

            def cerrar(self):
                self.activo = False

        self.enterContext(patch.object(sidecar, "Trabajador", Doble))
        self.enterContext(patch.object(sidecar.Registro, "vram_libre", return_value=9999))

    def reconocer(self, nombre, dispositivo="cpu", **opciones):
        salida = self.base / (nombre + ".txt")
        info = ocr.reconocer(self.fx, str(self.entrada), str(salida),
                             dispositivo=dispositivo, **opciones)
        return info, salida.read_bytes()

    def test_mismos_resultados_y_limites_con_un_solo_arranque(self):
        base = self.reconocer("base")
        filas = self.reconocer("filas", por_filas=True)
        with residencia() as stats:
            self.assertEqual(base, self.reconocer("uno", timeout=7))
            self.assertEqual(filas, self.reconocer("dos", por_filas=True, timeout=8))
            self.assertEqual(len(self.creados), 3)
            t = self.creados[-1]
            self.assertEqual([limite for _, limite in t.pedidos], [7, 8])
            self.assertTrue(t.vivo())
            self.assertFalse(any(Path(p["ruta"]).exists() for p, _ in t.pedidos))
        self.assertFalse(t.vivo())
        self.assertEqual(stats, dict(arranques=1, reutilizaciones=1, cierres=1))

    def test_cambio_de_configuracion_y_caducidad(self):
        with residencia() as stats:
            self.reconocer("uno")
            t = self.creados[-1]
            self.reconocer("idioma", idioma="es")
            self.reconocer("otro", motor="tesseract")
            self.assertFalse(any(p.vivo() for p in self.creados[1:]))
            t.ultimo_uso = float("-inf")
            self.reconocer("dos")
            self.assertFalse(t.vivo())
            with patch.object(ocr, "python_ocr", return_value="otro-python"):
                self.reconocer("tres")
            self.assertFalse(self.creados[-2].vivo())
        self.assertEqual(stats, dict(arranques=3, reutilizaciones=0, cierres=3))

    def test_fallos_descartan_el_trabajador_sin_publicar(self):
        with residencia():
            for i, error in enumerate((sidecar.TiempoAgotado, InterruptedError, ocr.ErrorOCR)):
                self.reconocer(f"bien{i}")
                t = self.creados[-1]
                if error is ocr.ErrorOCR:
                    t.dejar_archivo = True
                else:
                    t.fallo = error()
                with self.assertRaises(error):
                    self.reconocer("fallo")
                self.assertFalse(t.vivo())
                self.assertFalse((self.base / "fallo.txt").exists())

    def test_reemplaza_procesos_muertos_o_con_archivos_entre_trabajos(self):
        with residencia() as stats:
            self.reconocer("uno")
            self.creados[-1].activo = False
            self.reconocer("dos")
            self.creados[-1].restos = True
            self.reconocer("tres")
        self.assertEqual(stats, dict(arranques=3, reutilizaciones=0, cierres=3))
        self.assertFalse(any(t.vivo() for t in self.creados))

    def test_cuda_cierra_dentro_del_cerrojo_y_auto_reintenta_en_cpu(self):
        @contextmanager
        def tarjeta(**kwargs):
            try:
                yield ""
            finally:
                self.assertFalse(any(t.vivo() for t in self.creados if t.dispositivo == "cuda"))

        with residencia() as stats, patch.object(ocr, "_tarjeta", tarjeta):
            self.reconocer("gpu", "cuda")
            self.reconocer("cpu")
            pedir = sidecar.Trabajador.pedir

            def falla_cuda(t, *args, **kwargs):
                if t.dispositivo == "cuda":
                    raise sidecar.ErrorTrabajador("falló CUDA")
                return pedir(t, *args, **kwargs)

            with patch.object(sidecar.Trabajador, "pedir", falla_cuda):
                info, _ = self.reconocer("auto", "auto")
                self.assertTrue(info["motivo_alternativa"])
                self.assertEqual(info["dispositivo"], "cpu")
                with self.assertRaises(sidecar.ErrorTrabajador):
                    self.reconocer("forzada", "cuda")
        self.assertEqual(stats, dict(arranques=1, reutilizaciones=1, cierres=1))

    def test_excepcion_externa_cierra_y_restaura(self):
        registro = sidecar.Registro
        with self.assertRaises(ZeroDivisionError), residencia():
            self.reconocer("uno")
            raise ZeroDivisionError
        self.assertIs(sidecar.Registro, registro)
        self.assertFalse(self.creados[-1].vivo())

    def test_no_comparte_entre_hilos_ni_sesiones(self):
        with residencia() as stats, ThreadPoolExecutor(max_workers=1) as otro:
            self.reconocer("uno")
            otro.submit(self.reconocer, "otro").result()
            self.assertFalse(self.creados[-1].vivo())
            with self.assertRaises(RuntimeError), residencia():
                self.fail("sesión superpuesta")
            self.reconocer("dos")
        self.assertEqual(stats, dict(arranques=1, reutilizaciones=1, cierres=1))
        with residencia() as nueva:
            self.reconocer("tres")
        self.assertEqual(nueva, dict(arranques=1, reutilizaciones=0, cierres=1))
