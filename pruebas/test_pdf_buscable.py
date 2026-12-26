from unittest import TestCase
from xml.etree import ElementTree as ET

from scripts.comprobar_pdf_buscable import DOS_COLUMNAS, PALABRAS, comprobar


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


class DosColumnas(TestCase):
    def setUp(self):
        self.xml = ET.Element("page")
        self.filas = []
        for palabra, x, y in DOS_COLUMNAS:
            s = ET.SubElement(self.xml, "span", bbox=f"{x} {y} {x+40} {y}")
            for c in palabra:
                ET.SubElement(s, "char", c=c)
            self.filas.append(dict(left=2*x, top=2*y-36, width=80, height=36, text=palabra))

    def comprobar(self):
        return comprobar(ET.tostring(self.xml), self.filas, dos_columnas=True)

    def test_orden_de_lectura_y_redondeo(self):
        self.assertEqual([f["text"] for f in self.filas], (
            "Inventario 2026 Lima 71629 Costo 12345 Precio 45381 Suma 58123 "
            "Reserva 2025 Tacna 52814 Total 67890 Ventas 99524 Saldo 22139").split())
        self.xml[0].set("bbox", "53 41.5 93 41.5")
        self.assertEqual(self.comprobar(), dict(palabras=20, error_maximo_px=3))

    def test_pdf_y_tsv_coinciden_pero_intercalan_columnas(self):
        indices = sorted(range(20), key=lambda i: (self.filas[i]["top"], self.filas[i]["left"]))
        self.xml[:] = [self.xml[i] for i in indices]
        self.filas = [self.filas[i] for i in indices]
        with self.assertRaisesRegex(ValueError, "orden en PDF, palabra 3"):
            self.comprobar()

    def test_columnas_invertidas_solo_en_pdf(self):
        self.xml[:] = self.xml[10:] + self.xml[:10]
        with self.assertRaisesRegex(ValueError, "orden en PDF, palabra 1"):
            self.comprobar()

    def test_tsv_incompleto(self):
        self.filas.pop()
        with self.assertRaisesRegex(ValueError, "orden en TSV, palabra 20"):
            self.comprobar()

    def test_desplazamiento_comun_a_pdf_y_tsv(self):
        self.xml[0].set("bbox", "62 40 102 40")
        self.filas[0]["left"] += 20
        with self.assertRaisesRegex(ValueError, "plano para Inventario"):
            self.comprobar()

    def test_inicio_correcto_pero_seleccion_truncada_o_ambigua(self):
        for extremo, palabra in [(60, "Inventario"), (200, "2026")]:
            with self.subTest(extremo=extremo):
                self.xml[0].set("bbox", f"52 40 {extremo} 40")
                with self.assertRaisesRegex(ValueError, f"plano para {palabra}"):
                    self.comprobar()

    def test_coordenadas_invalidas(self):
        for bbox in ["52 40 inf 40", "nan 40 100 40", "52 40 45 40", "52 40"]:
            with self.subTest(bbox=bbox):
                self.xml[0].set("bbox", bbox)
                with self.assertRaisesRegex(ValueError, "coordenadas inválidas"):
                    self.comprobar()
