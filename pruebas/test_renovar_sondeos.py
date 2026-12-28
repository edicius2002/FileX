"""Controles del proceso de mantenimiento, sin invocar motores."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import renovar_sondeos as renovar


class Renovacion(unittest.TestCase):
    def setUp(self):
        self.carpeta = Path(self.enterContext(TemporaryDirectory()))
        motores, informes = {}, {}
        for archivo in (renovar.RAIZ / "filex" / "sondeo").glob("*.json"):
            datos = archivo.read_bytes()
            (self.carpeta / archivo.name).write_bytes(datos)
            motores[archivo.stem] = SimpleNamespace(build="prueba")
            informes[archivo.stem] = {
                par: dict(importada=False, ms=10, veredicto="ok")
                for par in json.loads(datos)["aristas"]
            }
        self.informe = dict(esquema=renovar.perfiles.ESQUEMA, motores=informes)
        self.epub = informes["doc_calibre"]["epub>epub"]
        self.epub.update(veredicto="omitida", ms=0)
        self.enterContext(patch.object(renovar, "FileX", return_value=SimpleNamespace(motores=motores)))
        self.enterContext(patch.object(renovar.huella, "interprete_actual", return_value="3.11"))
        self.enterContext(patch.object(renovar.huella, "de_motor", return_value={}))
        self.enterContext(patch.object(renovar.perfiles, "entorno", return_value={}))
        self.enterContext(patch.object(renovar.perfiles, "_validar", side_effect=lambda m, e, i: i))
        self.medir = self.enterContext(patch.object(
            renovar, "medir_epub", return_value=dict(ms=17, veredicto="ok_parcial")))

    def test_mide_epub_y_preserva_veredicto_sin_escribir(self):
        previos = {p: p.read_bytes() for p in self.carpeta.iterdir()}
        nuevos = renovar.renovar(self.informe, self.carpeta)
        self.medir.assert_called_once_with()
        self.assertEqual(sum(len(d["aristas"]) for d in nuevos.values()), 175)
        self.assertIn("odp>pptx", nuevos[self.carpeta / "doc_libreoffice.json"]["aristas"])
        self.assertIn("odp>pdf", nuevos[self.carpeta / "doc_libreoffice.json"]["aristas"])
        self.assertIn("epub>pptx", nuevos[self.carpeta / "doc_pandoc.json"]["aristas"])
        fila = nuevos[self.carpeta / "doc_calibre.json"]["aristas"]["epub>epub"]
        self.assertEqual((fila["ms"], fila["veredicto"]), (17, "ok_parcial"))
        self.assertEqual(previos, {p: p.read_bytes() for p in self.carpeta.iterdir()})

    def test_rechaza_fallos_e_importaciones(self):
        fila = next(iter(self.informe["motores"]["ffmpeg"].values()))
        for estado, importada in [("fallo", False), ("ok", True), ("omitida", False)]:
            fila.update(veredicto=estado, importada=importada)
            with self.subTest(estado=estado), self.assertRaises(ValueError):
                renovar.renovar(self.informe, self.carpeta)

    def test_no_renueva_un_conjunto_incompleto(self):
        (self.carpeta / "doc_calibre.json").unlink()
        with self.assertRaises(ValueError):
            renovar.renovar(self.informe, self.carpeta)
        self.medir.assert_not_called()
