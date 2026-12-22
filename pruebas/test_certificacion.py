"""Certificación de aristas en un equipo sin banco de pruebas ni corpus LFS."""

from dataclasses import replace
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from filex import invocacion
from filex.certificacion import _Muestras, certificar
from filex.grafo import Grafo, NOMINAL
from filex.motores import MOTORES, FFmpeg
from filex.motor_contenedor import (CalibreEnContenedor, LibreOfficeEnContenedor,
                                    PandocEnContenedor)
from filex.nucleo import Conversion, FileX, Salto


def _registro():
    # No tocar Docker ni la configuración de la máquina del desarrollador.
    fx = FileX.__new__(FileX)
    fx.confinamiento = None
    fx.motores = {}
    fx.grafo = Grafo()
    for cls in (*MOTORES, LibreOfficeEnContenedor, PandocEnContenedor, CalibreEnContenedor):
        m = cls()
        m.ruta = m.binario
        m.aristas = m._aristas()
        if m.binario == "docker":
            m.imagen = "filex-pruebas"
        fx.motores[m.nombre] = m
        for a in m.aristas:
            fx.grafo.añadir(a)
    return fx


class Certificacion(unittest.TestCase):
    def setUp(self):
        self.fx = _registro()

    def test_omite_sin_lanzar_los_casos_bloqueados_y_los_bucles(self):
        with patch.object(FileX, "convertir") as convertir, patch.object(invocacion, "ejecutar") as ejecutar:
            for nombre, pares in (("doc_libreoffice", {"docx>txt", "epub>pdf"}),
                                  ("doc_calibre", {"epub>html", "epub>epub"}),
                                  ("ghostscript", {"pdf>pdf"})):
                filas = certificar(self.fx, nombre, pares=pares)
                self.assertEqual(set(filas), pares)
                self.assertEqual({r["veredicto"] for r in filas.values()}, {"omitida"})
            ejecutar.assert_not_called()
            convertir.assert_not_called()

    def test_seleccion_y_tope_se_validan_antes_de_arrancar(self):
        with patch.object(invocacion, "ejecutar") as ejecutar:
            self.assertEqual(certificar(self.fx, "ffmpeg", pares=set()), {})
            for tope in (0, -1, float("nan"), float("inf")):
                with self.assertRaises(ValueError):
                    certificar(self.fx, "ffmpeg", timeout=tope)
            with self.assertRaises(ValueError):
                certificar(self.fx, "ffmpeg", pares={"png>pdf"})
            self.fx.motores["ffmpeg"].ruta = None
            with self.assertRaises(ValueError):
                certificar(self.fx, "ffmpeg")
            ejecutar.assert_not_called()

    def test_directa_mide_de_nuevo_y_conserva_cobertura_y_avisos(self):
        grafo = self.fx.grafo
        m = self.fx.motores["doc_pandoc"]
        m.aristas = [replace(a, estado=NOMINAL) for a in m.aristas]
        entradas = []

        def convertir(local, entrada, salida, *, timeout):
            self.assertEqual(timeout, 9)
            entradas.append(Path(entrada))
            self.assertTrue(entradas[-1].is_file())
            a, = local.grafo.aristas
            self.assertNotEqual(a.estado, NOMINAL)
            self.assertEqual(a.motor, m.nombre)
            self.assertEqual(local.planificar(entrada, salida).camino.saltos, 1)
            Path(salida).write_bytes(b"datos")
            estado = "aviso" if a.destino == "html" else "ok_parcial"
            s = Salto(a, rc=0, veredicto=estado, cobertura={"4_pedido": False})
            if estado == "aviso":
                s.hallazgos.append(dict(severidad="aviso", regla="A6", mensaje="ejemplo"))
            return Conversion(entrada, salida, ok=True, saltos=[s])

        with patch.object(FileX, "convertir", convertir):
            filas = certificar(self.fx, m.nombre, pares={"md>html", "md>tex"}, timeout=9)
        self.assertIs(self.fx.grafo, grafo)
        self.assertTrue(all(a.estado == NOMINAL for a in m.aristas))
        self.assertEqual(entradas[0], entradas[1])
        self.assertFalse(entradas[0].exists())
        self.assertEqual(filas["md>html"]["veredicto"], "aviso")
        self.assertIn("A6", filas["md>html"]["motivo"])
        self.assertEqual(filas["md>tex"]["veredicto"], "ok_parcial")
        self.assertFalse(filas["md>tex"]["cobertura"]["4_pedido"])
        self.assertEqual(filas["md>tex"]["bytes"], 5)

    def test_no_certifica_sin_archivo_sin_verificador_o_si_falla_el_adaptador(self):
        def convertir(local, entrada, salida, *, timeout):
            a, = local.grafo.aristas
            if a.destino == "html":
                raise OSError(f"fallo privado {entrada}")
            veredicto = "no_verificado" if a.destino == "txt" else "ok"
            if a.destino == "txt":
                Path(salida).write_bytes(b"datos")
            return Conversion(entrada, salida, ok=True, saltos=[Salto(a, rc=0, veredicto=veredicto)])

        with patch.object(FileX, "convertir", convertir):
            filas = certificar(self.fx, "doc_pandoc", pares={"md>html", "md>tex", "md>txt"})
        self.assertEqual(filas["md>html"]["veredicto"], "error")
        self.assertNotIn("privado", str(filas))
        self.assertEqual(filas["md>txt"]["veredicto"], "error")
        self.assertEqual(filas["md>tex"]["veredicto"], "fallo")

    def test_una_muestra_fallida_se_prepara_una_sola_vez_y_detiene_el_contenedor(self):
        m = self.fx.motores["doc_calibre"]
        fallo = invocacion.Resultado([], 1, 1000, agotado=True, err="secreto")
        with patch.object(invocacion, "ejecutar", return_value=fallo) as ejecutar, \
                patch.object(m, "parar") as parar, patch.object(FileX, "convertir") as convertir:
            filas = certificar(self.fx, m.nombre, pares={"epub>pdf", "epub>txt"}, timeout=30)
            ejecutar.assert_called_once()
            self.assertEqual(ejecutar.call_args.kwargs["timeout"], 30)
            parar.assert_called_once()
            convertir.assert_not_called()
        self.assertEqual({f["veredicto"] for f in filas.values()}, {"error"})
        self.assertIn("tiempo_agotado", str(filas))
        self.assertNotIn("secreto", str(filas))

    def test_recetas_para_todos_los_origenes_sin_lanzar_binarios(self):
        # Construir las órdenes reales de los adaptadores, simular sólo la escritura.
        def escribir(argv, *, timeout, cwd):
            if argv[0] == "docker":
                self.assertIn("--network", argv)
                self.assertIn("filex-pruebas", argv)
                if "soffice" in argv:
                    ext = argv[argv.index("--convert-to") + 1]
                elif "ebook-convert" in argv:
                    # Calibre admite opciones después de la salida posicional.
                    i = argv.index("ebook-convert")
                    entrada, destino = argv[i + 1:i + 3]
                    self.assertTrue(destino.startswith("/trabajo/"))
                    ext = Path(destino).suffix[1:]
                    if entrada.endswith(".html") and ext == "epub":
                        self.assertIn("--no-default-epub-cover", argv[i + 3:])
                else:
                    ext = Path(argv[-1]).suffix[1:]
                salida = Path(cwd) / f"muestra.{ext}"
            elif "-sDEVICE=pdfwrite" in argv:
                salida = Path(next(v.split("=", 1)[1] for v in argv if v.startswith("-sOutputFile=")))
            else:
                salida = Path(argv[-1])
            self.assertEqual(salida.parent, Path(cwd))
            salida.write_bytes(b"datos")
            return invocacion.Resultado(argv, 0, 10)

        with patch.object(invocacion, "ejecutar", side_effect=escribir):
            for motor in self.fx.motores.values():
                with tempfile.TemporaryDirectory() as tmp:
                    muestras = _Muestras(self.fx, motor.nombre, Path(tmp), 60)
                    for ext in sorted({a.origen for a in motor.aristas if a.estado != NOMINAL}):
                        with self.subTest(motor=motor.nombre, origen=ext):
                            ruta, motivo = muestras.obtener(ext)
                            self.assertIsNotNone(ruta, motivo)
                            self.assertEqual(ruta.suffix, "." + ext)
                            self.assertGreater(ruta.stat().st_size, 0)

    @unittest.skipUnless(shutil.which("ffmpeg"), "sin FFmpeg local")
    def test_conversion_real_sin_corpus(self):
        filas = certificar(self.fx, FFmpeg().nombre, pares={"wav>flac"}, timeout=30)
        self.assertEqual(filas["wav>flac"]["veredicto"], "ok", filas)
        self.assertTrue(filas["wav>flac"]["cobertura"]["5_escritura"])
        self.assertGreater(filas["wav>flac"]["bytes"], 0)
