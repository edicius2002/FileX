"""R6 · Eliminar la diapositiva automática sin borrar el texto del libro."""

import io
import json
import shutil
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from filex import cli, invocacion, motor_contenedor, verificador
from filex.certificacion import _TEXTO
from filex.grafo import Arista
from filex.nucleo import FileX
from pruebas import test_verificacion_cobertura as documentos
from pruebas.test_pdf_comprimido import CATALOGO, PAGINA, PAGINAS, documento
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


class _Raster:
    disponible = True
    nombre = "ghostscript"
    aristas = [Arista("pdf", "png", nombre, rasteriza=True)]

    def __init__(self):
        self.paginas = []
        self.corrupta = None

    def orden(self, entrada, salida, pedido, **kwargs):
        pagina = pedido["pagina"]
        self.paginas.append(pagina)
        datos = b"invalid" if self.corrupta == pagina else PORTADA
        return [sys.executable, "-c", "import sys; open(sys.argv[1],'wb').write("
                + repr(datos) + ")", salida]


class ExportarPaginas(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.entrada = self.base / "dos.pdf"
        dos = b"<</Type/Pages/Count 2/Kids[3 0 R 4 0 R]>>"
        self.entrada.write_bytes(documento(CATALOGO, dos, PAGINA, PAGINA))
        self.destino = self.base / "serie"
        self.motor = _Raster()
        self.enterContext(patch("filex.nucleo._motores.sondear_todos", return_value=[self.motor]))
        self.fx = FileX([str(self.base)])

    def exportar(self):
        return self.fx.exportar_paginas(str(self.entrada), str(self.destino))

    def test_cli_verifica_y_numera_en_orden(self):
        salida = io.StringIO()
        with redirect_stdout(salida):
            rc = cli.main(["--raiz", str(self.base), "exportar-paginas", str(self.entrada),
                           str(self.destino), "--json"])
        self.assertEqual(rc, 0, salida.getvalue())
        paginas = json.loads(salida.getvalue())["paginas"]
        self.assertEqual([p["pagina"] for p in paginas], [1, 2])
        self.assertEqual(self.motor.paginas, [1, 2])
        for i, p in enumerate(paginas, 1):
            self.assertTrue(p["cobertura"]["5_escritura"])
            ruta = self.destino / f"pagina-{i:03d}.png"
            self.assertEqual(Path(p["salida"]), ruta)
            self.assertEqual(ruta.read_bytes(), PORTADA)
        self.assertEqual(len(list(self.destino.iterdir())), 2)

    def test_fallo_de_verificacion_no_publica_nada_y_se_puede_reintentar(self):
        self.motor.corrupta = 2
        fallo = self.exportar()
        self.assertFalse(fallo.ok)
        self.assertIn("2", fallo.motivo)
        self.assertEqual(list(self.base.iterdir()), [self.entrada])
        self.motor.corrupta = None
        self.assertTrue(self.exportar().ok)

    def test_no_reemplaza_carpeta_ni_sale_de_la_raiz(self):
        self.destino.mkdir()
        self.assertFalse(self.exportar().ok)
        fuera = str(self.base.parent / (self.base.name + "-fuera"))
        self.assertFalse(self.fx.exportar_paginas(str(self.entrada), fuera).ok)
        self.assertEqual(self.motor.paginas, [])

    def test_no_acepta_un_recuento_estimado_o_una_ruta_sin_ghostscript(self):
        self.entrada.write_bytes(b"%PDF-1.4\n/Type /Page\n%%EOF")
        self.assertFalse(self.exportar().ok)
        with patch("filex.nucleo._motores.sondear_todos", return_value=[]):
            fallo = FileX().exportar_paginas(str(self.entrada), str(self.destino))
        self.assertIn("Ghostscript", fallo.motivo)
        self.assertEqual(self.motor.paginas, [])
        self.assertFalse(self.destino.exists())

    def test_odp_exige_todas_las_diapositivas_y_solo_crea_un_pdf(self):
        self.assertIn(("odp", "pdf"), motor_contenedor.LibreOfficeEnContenedor._DECLARADAS)
        original = self.entrada.read_bytes()
        self.entrada = self.base / "dos.odp"
        partes = documentos.odf("", "presentation")
        pagina = '<d:page xmlns:d="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"/>'
        partes["content.xml"] = partes["content.xml"].replace("<t:p></t:p>", pagina * 2)
        with ZipFile(self.entrada, "w") as paquete:
            for nombre, contenido in partes.items():
                paquete.writestr(nombre, contenido)

        class Presentacion:
            nombre = "presentacion"
            disponible = True
            aristas = [Arista("odp", "pdf", nombre)]
            llamadas = 0
            pdf = documento(CATALOGO, PAGINAS, PAGINA)

            def orden(self, entrada, salida, pedido, **kwargs):
                self.llamadas += 1
                return [sys.executable, "-c", "import sys; open(sys.argv[1],'wb').write("
                        + repr(self.pdf) + ")", salida]

        office = Presentacion()
        with patch("filex.nucleo._motores.sondear_todos", return_value=[office, self.motor]):
            self.fx = FileX([str(self.base)])
        fallo = self.exportar()
        self.assertFalse(fallo.ok)
        self.assertIn("2 diapositivas", fallo.motivo)
        self.assertFalse(self.destino.exists())
        self.assertEqual(self.motor.paginas, [])
        office.pdf = original
        office.llamadas = 0
        resultado = self.exportar()
        self.assertTrue(resultado.ok, resultado.motivo)
        self.assertEqual(office.llamadas, 1)
        self.assertEqual(self.motor.paginas, [1, 2])
        self.assertEqual(len(resultado.saltos), 3)
