from unittest import TestCase
from xml.etree import ElementTree as ET

from scripts.comprobar_pdf_buscable import PALABRAS, comprobar


class Capa(TestCase):
    def setUp(self):
        self.xml = ET.Element("page")
        self.filas = []
        for i, palabra in enumerate(PALABRAS):
            s = ET.SubElement(self.xml, "span", bbox=f"10 {i*20+10} 50 {i*20+10}")
            for c in palabra:
                ET.SubElement(s, "char", c=c)
            self.filas.append(dict(left=20, top=i*40, width=80, height=20, text=palabra))

    def test_alineacion_y_seleccion(self):
        self.assertEqual(comprobar(ET.tostring(self.xml), self.filas)["error_maximo_px"], 0)
        self.xml[1].set("bbox", self.xml[0].get("bbox"))
        with self.assertRaisesRegex(ValueError, "selección"):
            comprobar(ET.tostring(self.xml), self.filas)

    def test_cifra_alterada(self):
        self.xml[-1][-1].set("c", "0")
        with self.assertRaisesRegex(ValueError, "texto"):
            comprobar(ET.tostring(self.xml), self.filas)
