"""Controles del ensayo de márgenes de FoNDUE, sin cargar modelos OCR."""
import unittest
from unittest.mock import patch

from scripts import evaluar_blancos_ocr as blancos


class Margenes(unittest.TestCase):
    def test_informe_con_el_lector_de_paginas(self):
        with patch.object(blancos, "preparar", return_value=[{"doc": "margen"}]), \
                patch.object(blancos.ocr.sidecar, "Registro") as registro:
            trabajador = registro.return_value.__enter__.return_value
            trabajador.procesar.return_value = dict(ok=True, proveedor="cpu", dispositivo="cpu",
                                                    texto="", chars=0)
            resultado = blancos.ejecutar(None, "easyocr")
        self.assertTrue(resultado["lecturas"][0]["aviso_correcto"])
        self.assertEqual(trabajador.procesar.call_count, 1)

    def test_zona_posterior_a_todas_las_lineas(self):
        xml = """<alto xmlns="urn:ejemplo"><TextLine VPOS="700" HEIGHT="50"/>
        <TextLine VPOS="140" HEIGHT="20"/></alto>"""
        self.assertEqual(blancos.margen(xml, 600, 900), (60, 774, 540, 852))
        with self.assertRaises(ValueError):
            blancos.margen(xml, 600, 800)

    def test_distingue_lecturas_espurias_y_ausencia_de_aviso(self):
        muestras = [{"doc": "margen"}]
        fila = dict(pagina=1, dispositivo="cpu", caracteres=0,
                    aviso="página sin texto reconocido", veredicto="aviso")
        limpia, = blancos.contrastar(muestras, [fila])
        self.assertTrue(limpia["aviso_correcto"])
        self.assertFalse(limpia["detectado"])
        for n in (0, 4):
            errada, = blancos.contrastar(muestras, [dict(fila, caracteres=n, aviso="", veredicto="ok")])
            self.assertFalse(errada["aviso_correcto"])
            self.assertEqual(errada["detectado"], n > 0)
        for filas in ([], [fila, fila], [dict(fila, pagina=2)], [dict(fila, dispositivo="cuda")]):
            with self.assertRaises(ValueError):
                blancos.contrastar(muestras, filas)
