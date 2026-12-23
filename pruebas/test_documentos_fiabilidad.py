"""N40 y C51 sin Docker, con directorios e identificadores de imagen de prueba."""

import copy
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from filex import cerrojo, motor_contenedor as doc, nucleo, sondeo


class EntradaDocumental(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(tempfile, "tempdir", str(self.base)))
        self.enterContext(patch.object(cerrojo, "_dir_cache", None))
        self.enterContext(patch.dict(os.environ, FILEX_CERROJO_DIR=str(self.base / "locks"),
                                     FILEX_CERROJO_DESTINO="proceso"))
        motor = doc.PandocEnContenedor()
        motor.ruta, motor.imagen = "docker", "prueba"
        motor.aristas = motor._aristas()
        with patch.object(nucleo._motores, "sondear_todos", return_value=[motor]), \
                patch.object(nucleo, "barrer_huerfanos"):
            self.fx = nucleo.FileX(raices_lectura=[str(self.base)])
        self.entrada = self.base / "documento.md"
        self.entrada.write_bytes(b"Contenido original")
        self.salida = self.base / "resultado.html"

    def convertir(self):
        return self.fx.convertir(str(self.entrada), str(self.salida))

    def test_no_monta_un_documento_que_cambia_durante_la_copia(self):
        # La primera escritura en el archivo privado sincroniza al editor.
        # No dependemos de una pausa ni del tiempo de arranque de Docker.
        tam = 3 * 1024 * 1024
        self.salida.write_bytes(b"anterior")
        with ThreadPoolExecutor(max_workers=1) as editor:
            for cambio in ("reescribir", "truncar", "ampliar"):
                with self.subTest(cambio=cambio):
                    self.entrada.write_bytes(b"A" * tam)
                    marcas = []

                    def modificar():
                        with self.entrada.open("r+b") as f:
                            if cambio == "reescribir":
                                f.write(b"B" * tam)
                            elif cambio == "truncar":
                                f.truncate(1)
                            else:
                                f.seek(0, os.SEEK_END)
                                f.write(b"B")

                    def abrir(ruta, modo, *args, **kwargs):
                        archivo = open(ruta, modo, *args, **kwargs)
                        if Path(ruta).name != "entrada.md" or "x" not in modo:
                            return archivo
                        escribir = archivo.write

                        def sincronizar(datos):
                            n = escribir(datos)
                            if not marcas:
                                marcas.append(archivo.tell())
                                editor.submit(modificar).result(timeout=10)
                            return n

                        archivo.write = sincronizar
                        return archivo

                    with patch.object(nucleo, "open", abrir, create=True), \
                            patch.object(nucleo.invocacion, "ejecutar") as invocar:
                        resultado = self.convertir()
                    self.assertEqual(len(marcas), 1)
                    self.assertTrue(0 < marcas[0] < tam)
                    invocar.assert_not_called()
                    self.assertFalse(resultado.ok)
                    self.assertIn("copia", resultado.motivo)
                    self.assertEqual(self.salida.read_bytes(), b"anterior")
                    self.assertEqual(list(self.base.glob("filex-*")), [])

    def test_monta_la_copia_privada_separada_y_la_recoge_al_fallar_el_motor(self):
        observado = {}

        def ejecutar(argv, *, cwd, timeout):
            montaje = argv[argv.index("--mount") + 1]
            archivo = Path(montaje.split("source=", 1)[1].split(",", 1)[0])
            observado.update(archivo=archivo, contenido=archivo.read_bytes(),
                             montaje=montaje, trabajo=Path(cwd), inicial=os.listdir(cwd))
            return SimpleNamespace(ok=False, rc=1, ms=1, err="", agotado=False, motivo="prueba")

        with patch.object(nucleo.invocacion, "ejecutar", side_effect=ejecutar) as llamada:
            resultado = self.convertir()
        llamada.assert_called_once()
        self.assertFalse(resultado.ok)
        archivo = observado["archivo"]
        self.assertEqual(archivo.name, "entrada.md")
        self.assertNotEqual(archivo.parent, self.base)
        self.assertNotEqual(archivo.parent, observado["trabajo"])
        self.assertEqual(observado["contenido"], self.entrada.read_bytes())
        self.assertTrue(observado["montaje"].endswith(",readonly"))
        self.assertEqual(observado["inicial"], [])
        self.assertFalse(observado["trabajo"].exists())
        self.assertFalse(archivo.parent.exists())
        self.assertFalse(self.salida.exists())

    def test_copia_incompleta_no_invoca_docker_y_libera_la_reserva(self):
        def interrumpir(fuente, copia):
            copia.write(fuente.read(2))
            raise OSError("escritura interrumpida")

        self.salida.write_bytes(b"anterior")
        with patch.object(nucleo, "_copiar_documento", side_effect=interrumpir), \
                patch.object(nucleo.invocacion, "ejecutar") as llamada:
            for _ in range(2):
                resultado = self.convertir()
                self.assertFalse(resultado.ok)
                self.assertIn("copia de entrada", resultado.motivo)
                self.assertEqual(self.salida.read_bytes(), b"anterior")
                self.assertEqual(list(self.base.glob("filex-*")), [])
        llamada.assert_not_called()


class ImagenDocumental(unittest.TestCase):
    def test_cambiar_solo_el_id_invalida_el_sondeo_y_restaurarlo_lo_recupera(self):
        entorno = dict(ok=True, binarios=doc.BINARIOS, servidor="1", imagen="prueba")
        with patch.object(doc, "entorno", return_value=entorno), \
                patch.object(doc.invocacion, "disponible", return_value="docker"), \
                patch.object(sondeo, "_DIAG", copy.deepcopy(sondeo._DIAG)):
            for clase in (doc.PandocEnContenedor, doc.LibreOfficeEnContenedor,
                          doc.CalibreEnContenedor):
                motor = clase()
                with self.subTest(motor=motor.nombre):
                    arista = next(a for a in motor._aristas() if a.estado == doc.SIN_SONDEAR)
                    par = (arista.origen, arista.destino)
                    entorno["imagen_id"] = "sha256:" + "a" * 64
                    with patch.object(sondeo, "cargar", return_value={}):
                        motor.sondear()
                    prueba = dict(build=motor.build, aristas={">".join(par): {"estado": doc.REAL}})
                    with patch.object(sondeo, "cargar", return_value=prueba):
                        for letra in ("a", "b", "a"):
                            entorno["imagen_id"] = "sha256:" + letra * 64
                            motor.sondear()
                            estados = {(a.origen, a.destino): a.estado for a in motor.aristas}
                            self.assertEqual(estados[par], doc.REAL if letra == "a" else doc.SIN_SONDEAR)
                            distintos = sondeo.diagnostico()["build_distinto"]
                            self.assertEqual(motor.nombre in distintos, letra == "b")
