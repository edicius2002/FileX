"""R6 · Eliminar la diapositiva automática sin borrar el texto del libro."""

import shutil
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from filex import invocacion, motor_contenedor, verificador
from filex.certificacion import _TEXTO
from pruebas import test_verificacion_cobertura as documentos
from pruebas.test_recursos_r4 import INTERIOR, PORTADA, _libro


def _repeticiones(base):
    """Título, autor y fecha coinciden dos veces con párrafos del cuerpo."""
    original, libro = base / "base.epub", base / "libro.epub"
    _libro(original)
    with ZipFile(original) as entrada, ZipFile(libro, "w") as salida:
        for nombre in entrada.namelist():
            datos = entrada.read(nombre)
            if nombre == "content.opf":
                datos = datos.replace(b"</metadata>", (
                    "<dc:creator>Ana &amp; José</dc:creator><dc:date>2010-10-01</dc:date>"
                    "<dc:description>Edición 5</dc:description></metadata>").encode())
            elif nombre == "texto.xhtml":
                parrafo = "<p>Balance Ana &amp; José 2010-10-01</p>".encode()
                datos = datos.replace(b"<body>", b"<body>" + parrafo * 2)
                datos = datos.replace('alt="Ilustración"'.encode(), b'alt=""')
            salida.writestr(nombre, datos)
    return libro


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class Presentaciones(documentos.Cobertura):
    def convertir(self, motor, entrada, extension):
        with patch.object(motor_contenedor, "_fichero_cache",
                          return_value=str(self.base / "sonda.json")):
            motor.sondear()
        if not motor.disponible:
            self.skipTest("falta " + motor.nombre)
        salida = self.base / extension / ("salida." + extension)
        salida.parent.mkdir()
        orden = motor.orden(str(entrada), str(salida), {}, timeout=90)
        resultado = invocacion.ejecutar(orden, timeout=90)
        self.assertTrue(resultado.ok, resultado.err)
        return salida

    def propiedades(self, xml, autor):
        raiz = ET.fromstring(xml)
        self.assertEqual(raiz.findtext(".//{*}title"), "Balance")
        self.assertEqual(raiz.findtext(".//{*}" + autor), "Ana & José")
        self.assertEqual(raiz.findtext(".//{*}description"),
                         "Edición 5 / Fecha del EPUB: 2010-10-01")

    def test_fecha_del_epub_de_certificacion_no_crea_otra_diapositiva(self):
        fuente = self.base / "fuente.md"
        fuente.write_text(_TEXTO["md"], encoding="utf-8")
        motor = motor_contenedor.PandocEnContenedor()
        libro = self.convertir(motor, fuente, "epub")
        pptx = self.convertir(motor, libro, "pptx")
        self.comprobar(str(libro), str(pptx))
        with ZipFile(libro) as archivo:
            opf, = (n for n in archivo.namelist() if n.endswith(".opf"))
            fecha = ET.fromstring(archivo.read(opf)).findtext(".//{*}date")
            self.assertTrue(fecha)
        with ZipFile(pptx) as archivo:
            presentacion = ET.fromstring(archivo.read("ppt/presentation.xml"))
            self.assertEqual(len(presentacion.findall(".//{*}sldId")), 1)
            meta = ET.fromstring(archivo.read("docProps/core.xml"))
            self.assertEqual(meta.findtext(".//{*}description"), "Fecha del EPUB: " + fecha)

    def test_pptx_conserva_repeticiones_y_d9_detecta_alteraciones(self):
        libro = _repeticiones(self.base)
        pptx = self.convertir(motor_contenedor.PandocEnContenedor(), libro, "pptx")
        self.comprobar(str(libro), str(pptx))
        texto = verificador._texto_paquete(pptx, "pptx")
        self.assertEqual(texto.count("Balance Ana & José 2010-10-01"), 2)
        self.assertEqual(texto.count("3.475,78"), 1)
        with ZipFile(pptx) as archivo:
            self.propiedades(archivo.read("docProps/core.xml"), "creator")
            self.assertCountEqual([archivo.read(n) for n in archivo.namelist()
                                   if n.startswith("ppt/media/")], [PORTADA, INTERIOR])
            for antes, despues in [(b"3.475,78", b"3.475,79"), (b"Balance", b""),
                                   (b"Balance", b"Balance Balance")]:
                with self.subTest(cambio=despues):
                    alterado = self.base / "alterado.pptx"
                    with ZipFile(alterado, "w") as destino:
                        for nombre in archivo.namelist():
                            datos = archivo.read(nombre)
                            if nombre.startswith("ppt/slides/slide"):
                                datos = datos.replace(antes, despues, 1)
                            destino.writestr(nombre, datos)
                    self.comprobar(str(libro), str(alterado), "aviso", "D9")

    def test_odp_conserva_propiedades_texto_e_imagenes_vinculadas(self):
        libro = _repeticiones(self.base)
        pptx = self.convertir(motor_contenedor.PandocEnContenedor(), libro, "pptx")
        odp = self.convertir(motor_contenedor.LibreOfficeEnContenedor(), pptx, "odp")
        self.comprobar(str(libro), str(odp))
        with ZipFile(odp) as archivo:
            self.propiedades(archivo.read("meta.xml"), "initial-creator")
            contenido = ET.fromstring(archivo.read("content.xml"))
            href = "{http://www.w3.org/1999/xlink}href"
            imagenes = [archivo.read(n.attrib[href]) for n in contenido.findall(
                ".//{*}page//{*}image")]
            self.assertEqual(imagenes, [PORTADA, INTERIOR])

    def test_d9_advierte_si_pandoc_muestra_el_texto_alternativo(self):
        libro = self.base / "con-alt.epub"
        _libro(libro)
        pptx = self.convertir(motor_contenedor.PandocEnContenedor(), libro, "pptx")
        self.assertIn("Ilustración", verificador._texto_paquete(pptx, "pptx"))
        self.comprobar(str(libro), str(pptx), "aviso", "D9")
