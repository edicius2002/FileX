"""Aislar la publicación de lotes en CLI y en el despacho compartido HTTP/MCP."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from filex import cli
from filex.confinamiento import MENSAJE_OPACO
from filex.motores import ImageMagick
from filex.nucleo import FileX, MOTIVO_OCUPADO
from filex.servicio import Servicio, Trabajos


class IntegridadLotes(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.out = self.root / "out"
        self.out.mkdir()
        self.src = self.root / "a/foto.png"
        self.same = self.root / "b/foto.png"
        self.other = self.root / "b/otra.png"
        for path in (self.src, self.same, self.other):
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b"entrada")
        engine = ImageMagick()
        engine.ruta = "magick"
        engine.aristas = engine._aristas()
        self.enterContext(patch("filex.motores.sondear_todos", return_value=[engine]))
        self.enterContext(patch("filex.nucleo.barrer_huerfanos", return_value={}))
        self.enterContext(patch("filex.contrato.verificar", return_value={"veredicto": "ok"}))
        self.motor = self.enterContext(patch("filex.invocacion.ejecutar", side_effect=self.convertir))
        fx = FileX([str(self.root)], [str(self.out)])
        self.service = Servicio(fx, Trabajos(str(self.root / "jobs")))

    def convertir(self, argv, **kwargs):
        # Solo el motor y su informe son sintéticos. El núcleo publica en disco.
        Path(argv[-1]).write_bytes(b"convertida")
        return SimpleNamespace(ok=True, rc=0, ms=1, err="", agotado=False)

    def lote_cli(self, *paths):
        args = ["--raiz", str(self.root), "lote", "webp", str(self.out),
                *map(str, paths), "--json"]
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(io.StringIO()):
            status = cli.main(args)
        return status, json.loads(output.getvalue())

    def iniciar(self, *paths):
        args = dict(entradas=list(map(str, paths)), directorio_salida=str(self.out),
                    formato_destino="webp")
        reply = self.service.despachar("batch", args)
        self.assertEqual(reply.get("estado"), "working", reply)
        return reply["job_id"]

    def resultado(self, jid):
        job = self.service.trabajos.get(jid)
        job.hilo.join(5)
        self.assertFalse(job.hilo.is_alive())
        return self.service.despachar("job", dict(job_id=jid, accion="resultado"))

    def parcial(self, result, indice, motivo, nombre):
        self.assertEqual(result["estado"], "failed")
        self.assertEqual((result["n"], result["convertidos"], result["fallidos"]), (2, 1, 1))
        self.assertEqual(result["fallos"], [{"indice": indice, "motivo": motivo}])
        self.assertEqual(result["veredictos"]["ok"], 1)
        self.assertEqual(result["veredictos"]["fallo"], 1)
        self.assertEqual(result["primeras_rutas"], [str(self.out / nombre)])

    def test_colision_en_carpetas_distintas_conserva_el_primer_resultado(self):
        self.assertEqual(self.lote_cli(self.src, self.same)[0], 2)
        self.motor.assert_not_called()
        result = self.resultado(self.iniciar(self.src, self.same))
        self.parcial(result, 2, "destino_repetido", "foto.webp")
        self.assertEqual((self.out / "foto.webp").read_bytes(), b"convertida")
        self.motor.assert_called_once()

    def test_destino_preexistente_no_se_reemplaza(self):
        target = self.out / "foto.webp"
        target.write_bytes(b"original")
        self.assertEqual(self.lote_cli(self.src, self.other)[0], 1)
        self.motor.assert_not_called()
        result = self.resultado(self.iniciar(self.src, self.other))
        self.parcial(result, 1, "destino_existente", "otra.webp")
        self.assertEqual(target.read_bytes(), b"original")
        self.motor.assert_called_once()

    def interferencia(self, turno, intervenir, motivo, contenido):
        for interfaz in ("servicio", "cli"):
            with self.subTest(interfaz=interfaz):
                self.out = self.root / "out" / interfaz
                self.out.mkdir()
                target = self.out / "foto.webp"

                def motor(argv, **kwargs):
                    if self.motor.call_count == turno:
                        intervenir(target)
                    return self.convertir(argv, **kwargs)

                self.motor.reset_mock()
                self.motor.side_effect = motor
                if interfaz == "cli":
                    status, result = self.lote_cli(self.src, self.other)
                    self.assertEqual(status, 1)
                else:
                    result = self.resultado(self.iniciar(self.src, self.other))
                self.parcial(result, 1, motivo, "otra.webp")
                self.assertEqual((self.out / "otra.webp").read_bytes(), b"convertida")
                if contenido is None:
                    self.assertFalse(target.exists())
                else:
                    self.assertEqual(target.read_bytes(), contenido)

    def test_tercero_crea_el_destino_mientras_corre_el_motor(self):
        self.interferencia(1, lambda path: path.write_bytes(b"externo"), MOTIVO_OCUPADO, b"externo")

    def test_falta_salida_publicada_antes_del_cierre(self):
        def retirar(target):
            retirada = self.root / (target.parent.name + ".webp")
            target.rename(retirada)
            self.assertEqual(retirada.read_bytes(), b"convertida")

        self.interferencia(2, retirar, "salida_no_disponible", None)

    def test_salida_sustituida_por_otro_archivo_antes_del_cierre(self):
        def sustituir(target):
            # Una comprobación de existencia, tamaño y fecha no basta.
            prev = target.stat()
            otro = self.root / "externo.webp"
            otro.write_bytes(b"otra-ficha")
            os.utime(otro, ns=(prev.st_atime_ns, prev.st_mtime_ns))
            otro.replace(target)

        self.interferencia(2, sustituir, "salida_no_disponible", b"otra-ficha")

    def test_fallo_tardio_respeta_orden_y_recalcula_las_cinco_primeras_rutas(self):
        otras = [self.src.with_name(f"{i}.png") for i in range(5)]
        for path in otras:
            path.write_bytes(b"entrada")

        def retirar(argv, **kwargs):
            if self.motor.call_count == 6:
                (self.out / "foto.webp").rename(self.root / "retirada.webp")
            return self.convertir(argv, **kwargs)

        self.motor.side_effect = retirar
        result = self.resultado(self.iniciar(self.src, self.src.with_name("ausente.png"), *otras))
        self.assertEqual((result["convertidos"], result["fallidos"]), (5, 2))
        self.assertEqual(result["fallos"], [{"indice": 1, "motivo": "salida_no_disponible"},
                                            {"indice": 2, "motivo": MENSAJE_OPACO}])
        self.assertEqual(result["primeras_rutas"], [str(self.out / f"{i}.webp") for i in range(5)])

    def test_el_destino_existente_no_revela_si_la_entrada_esta_denegada(self):
        self.service.fx = FileX([str(self.src.parent)], [str(self.out)])
        (self.out / "otra.webp").write_bytes(b"original")
        ausente = self.src.parent / "otra.png"
        result = self.resultado(self.iniciar(ausente, self.other, ausente))
        self.assertEqual(result["fallos"], [{"indice": i, "motivo": MENSAJE_OPACO}
                                            for i in (1, 2, 3)])
        self.motor.assert_not_called()

    def test_cancelacion_no_cuenta_entradas_pendientes(self):
        inicio, seguir = threading.Event(), threading.Event()

        def esperar(argv, **kwargs):
            inicio.set()
            seguir.wait(10)
            return self.convertir(argv, **kwargs)

        self.motor.side_effect = esperar
        jid = self.iniciar(self.src, self.other)
        try:
            self.assertTrue(inicio.wait(5))
            self.service.despachar("job", dict(job_id=jid, accion="cancelar"))
        finally:
            seguir.set()
        result = self.resultado(jid)
        self.assertEqual(result["estado"], "cancelled")
        self.assertEqual(result["n"], 2)
        self.assertEqual(result["convertidos"] + result["fallidos"], 1)
        self.assertFalse((self.out / "otra.webp").exists())
        self.motor.assert_called_once()
