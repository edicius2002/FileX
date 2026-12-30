"""Desktop output admission and exclusive publication."""
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
from filex.motores import ImageMagick
import unittest
from unittest.mock import patch

from filex.escritorio import abrir, procesar
from pruebas.test_escritorio import mensaje


class Destinos(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.src = self.root / "a/foto.png"
        self.other = self.root / "b/foto.jpg"
        self.out = self.root / "out"
        self.out.mkdir()
        for path in (self.src, self.other):
            path.parent.mkdir()
            path.write_bytes(b"input")
        with patch("filex.motores.sondear_todos", return_value=[]):
            self.service = abrir(self.root, self.out, Path(self.enterContext(tempfile.TemporaryDirectory())), "f"*32)
        self.addCleanup(self.service.trabajos.cerrar)

    def batch(self, *paths):
        return procesar(mensaje("batch", entradas=list(map(str, paths)),
                                directorio_salida=str(self.out), formato_destino="webp"), self.service)

    def test_colisiones_antes_del_motor(self):
        with patch.object(self.service.fx, "convertir") as engine:
            self.assertEqual(self.batch(self.src, self.other)["error"], "destino_repetido")
            if os.name == "nt":
                self.assertEqual(self.batch(self.src, self.other.with_name("FOTO.jpg"))["error"],
                                 "destino_repetido")
            existing = self.out / "foto.webp"
            existing.write_bytes(b"other")
            self.assertEqual(self.batch(self.src)["error"], "destino_existente")
            one = mensaje("convert", entrada=str(self.src), salida=str(existing))
            self.assertEqual(procesar(one, self.service)["error"], "destino_existente")
            engine.assert_not_called()
            self.assertEqual(existing.read_bytes(), b"other")

    def test_publicacion_concurrente(self):
        engine = ImageMagick()
        engine.ruta = "magick"
        engine.aristas = engine._aristas()
        with patch("filex.motores.sondear_todos", return_value=[engine]):
            service = abrir(self.root, self.out, Path(self.enterContext(tempfile.TemporaryDirectory())),
                            "d" * 32)
        target = self.out / "foto.webp"

        def writer(argv, **_):
            Path(argv[-1]).write_bytes(b"converted")
            target.write_bytes(b"another writer")
            return SimpleNamespace(ok=True, rc=0, ms=1, err="", agotado=False)

        with patch("filex.invocacion.ejecutar", side_effect=writer), \
                patch("filex.contrato.verificar", return_value={"veredicto": "ok"}):
            req = mensaje("convert", entrada=str(self.src), salida=str(target))
            job = procesar(req, service)["resultado"]["job_id"]
            service.trabajos.get(job).hilo.join(5)
        result = procesar(mensaje("job", job_id=job, accion="resultado"), service)["resultado"]
        self.assertEqual(target.read_bytes(), b"another writer")
        self.assertEqual(result["estado"], "failed")
        self.assertEqual(result["veredicto"], "fallo")

    def test_sin_salida_no_se_puede_escribir(self):
        with patch("filex.motores.sondear_todos", return_value=[]):
            service = abrir([self.src.parent, self.other.parent], None,
                            Path(self.enterContext(tempfile.TemporaryDirectory())), "e"*32)
        self.addCleanup(service.trabajos.cerrar)
        for src in (self.src, self.other):
            self.assertIn("resultado", procesar(mensaje("inspect", ruta=str(src)), service))
        req = mensaje("batch", entradas=[str(self.src)],
                      directorio_salida=str(self.src.parent), formato_destino="webp")
        self.assertIn("error", procesar(req, service))
