"""R4 · El PPTX solo usa las imágenes contenidas en el EPUB."""

import posixpath
from pathlib import Path
import shutil
import struct
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zipfile
import zlib

from filex import invocacion, motor_contenedor
from filex.motor_contenedor import PandocEnContenedor


def _png(color):
    def bloque(nombre, datos):
        return (struct.pack(">I", len(datos)) + nombre + datos
                + struct.pack(">I", zlib.crc32(nombre + datos)))

    return (bytes.fromhex("89504e470d0a1a0a")
            + bloque(b"IHDR", struct.pack(">IIBBBBB", 48, 64, 8, 2, 0, 0, 0))
            + bloque(b"IDAT", zlib.compress((b"\0" + color * 48) * 64))
            + bloque(b"IEND", b""))


PORTADA = _png(b"\xff\x11\x22")
INTERIOR = _png(b"\x33\x44\xff")


def _libro(ruta, src="interior.png"):
    # Como en el EPUB de Calibre, la portada está declarada en los metadatos
    # y el cuerpo remite a otra ilustración.
    with zipfile.ZipFile(ruta, "w") as libro:
        libro.writestr("mimetype", "application/epub+zip")
        libro.writestr("META-INF/container.xml", """
            <container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
              <rootfiles><rootfile full-path="content.opf"
                media-type="application/oebps-package+xml"/></rootfiles>
            </container>""")
        libro.writestr("content.opf", """
            <package xmlns="http://www.idpf.org/2007/opf" version="2.0" unique-identifier="id">
              <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
                <dc:identifier id="id">R4</dc:identifier>
                <dc:title>Balance</dc:title><dc:language>es</dc:language>
                <meta name="cover" content="cubierta"/>
              </metadata>
              <manifest>
                <item id="cubierta" href="portada.png" media-type="image/png"/>
                <item id="figura" href="interior.png" media-type="image/png"/>
                <item id="texto" href="texto.xhtml" media-type="application/xhtml+xml"/>
              </manifest>
              <spine><itemref idref="texto"/></spine>
            </package>""")
        libro.writestr("texto.xhtml", f"""
            <html xmlns="http://www.w3.org/1999/xhtml"><head><title>R4</title></head>
              <body><p>Revisión AX-49 por 3.475,78 soles.</p>
                <p><img src="{src}" alt="Ilustración"/></p></body>
            </html>""")
        libro.writestr("portada.png", PORTADA)
        libro.writestr("interior.png", INTERIOR)


class Orden(unittest.TestCase):
    def test_epub_pptx_aisla_las_rutas_del_codigo_y_no_anade_montajes(self):
        motor = PandocEnContenedor()
        motor.imagen = "filex-c13"
        orden = motor.orden("libro.epub", "trabajo/una ' cita.pptx", {}, timeout=90)
        self.assertEqual(orden.count("--mount"), 2)
        self.assertTrue(orden[orden.index("--mount") + 1].endswith(",readonly"))
        self.assertEqual(orden[orden.index("--network") + 1], "none")
        self.assertEqual(orden[-2:], ["/ent/una ' cita.epub", "/trabajo/una ' cita.pptx"])
        self.assertNotIn("cita", orden[orden.index("-e", orden.index("lua")) + 1])
        self.assertNotIn("lua", motor.orden("texto.md", "trabajo/libro.pptx", {}))


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class RecursosEnDocker(unittest.TestCase):
    def setUp(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(motor_contenedor, "_fichero_cache",
                                      return_value=str(base / "sonda.json")))
        self.motor = PandocEnContenedor()
        self.motor.sondear()
        if not self.motor.disponible:
            self.skipTest("falta Pandoc en contenedor")
        self.libro = base / "libro.epub"
        self.salida = base / "trabajo" / "salida.pptx"
        self.salida.parent.mkdir()

    def convertir(self):
        orden = self.motor.orden(str(self.libro), str(self.salida), {}, timeout=90)
        return invocacion.ejecutar(orden, timeout=90)

    def test_portada_e_ilustracion_vinculadas_a_diapositivas_y_texto_editable(self):
        _libro(self.libro)
        resultado = self.convertir()
        self.assertTrue(resultado.ok, resultado.motivo)
        texto, imagenes = [], []
        with zipfile.ZipFile(self.salida) as archivo:
            for nombre in archivo.namelist():
                if not nombre.startswith("ppt/slides/slide") or not nombre.endswith(".xml"):
                    continue
                diapositiva = ET.fromstring(archivo.read(nombre))
                texto.extend(t.text for t in diapositiva.findall(".//{*}t"))
                carpeta, fichero = posixpath.split(nombre)
                rel = ET.fromstring(archivo.read(f"{carpeta}/_rels/{fichero}.rels"))
                destinos = {r.get("Id"): r.get("Target") for r in rel}
                for imagen in diapositiva.findall(".//{*}blip"):
                    clave = imagen.get("{http://schemas.openxmlformats.org/officeDocument/"
                                       "2006/relationships}embed")
                    ruta = posixpath.normpath(posixpath.join(carpeta, destinos[clave]))
                    imagenes.append(archivo.read(ruta))
        self.assertIn("Revisión AX-49 por 3.475,78 soles.", " ".join(texto))
        self.assertEqual(imagenes, [PORTADA, INTERIOR])

    def test_rechaza_imagenes_ausentes_externas_y_de_la_carpeta_de_trabajo(self):
        (self.salida.parent / "test.png").write_bytes(INTERIOR)
        for src in ("ausente.png", "https://ejemplo.invalid/test.png", "test.png",
                    "/trabajo/test.png", "file:///trabajo/test.png"):
            with self.subTest(src=src):
                _libro(self.libro, src)
                resultado = self.convertir()
                self.assertFalse(resultado.ok)
                self.assertIn("Imagen ausente o externa al EPUB", resultado.err)
                self.assertFalse(self.salida.exists())
