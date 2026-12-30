import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ci.paridad_migracion import comprobar_ruta, verificar


class Distribucion(unittest.TestCase):
    def setUp(self):
        self.motor = dict(motor="imagemagick", disponible=True,
                          aristas=[dict(origen="png", destino="webp")])
        self.inventario = dict(motores=[self.motor])
        self.respuesta = dict(resultado=dict(camino=["png", "webp"], motores=["imagemagick"]))

    def test_no_acepta_motores_ausentes_o_sin_ruta(self):
        comprobar_ruta(self.respuesta, self.inventario)
        for cambio in (dict(disponible=False), dict(aristas=[]), dict(motor="ffmpeg")):
            with self.subTest(cambio=cambio), self.assertRaises(ValueError):
                comprobar_ruta(self.respuesta, dict(motores=[self.motor | cambio]))

    def test_watcher_y_etiqueta_de_documentos(self):
        watcher = dict(resultado=dict(estado="convertido", entrada="a.png", salida="a.webp"))
        comprobar_ruta(watcher, self.inventario)
        self.motor["aristas"][0]["destino"] = "jpg"
        with self.assertRaises(ValueError):
            comprobar_ruta(watcher, self.inventario)
        self.motor.update(motor="doc_libreoffice", imagen="filex-c13")
        self.respuesta["resultado"].update(camino=["png", "jpg"], motores=["doc_libreoffice"])
        with self.assertRaises(ValueError):
            comprobar_ruta(self.respuesta, self.inventario)

    def test_falta_de_cobertura_y_tipos_json(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            ref = base / "casos.json"
            ref.write_text(json.dumps(dict(casos=[dict(id="a", interfaces=["cli"])])))
            captura = base / "nueva"
            registro = captura / "a" / "cli"
            registro.mkdir(parents=True)
            (registro / "procedencia.json").write_text(json.dumps(self.inventario))
            original = {"a/cli": self.respuesta | {"publicado": True}}
            (base / "windows.json").write_text(json.dumps(original))
            datos = captura / "casos.json"
            datos.write_text(json.dumps(original))
            verificar(ref, captura)
            for cambio in ({}, {"a/cli": self.respuesta | {"publicado": 1}}):
                datos.write_text(json.dumps(cambio))
                with self.assertRaises(ValueError):
                    verificar(ref, captura)
