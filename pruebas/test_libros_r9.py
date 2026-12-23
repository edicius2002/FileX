"""R9 · Resolución de portada, figuras, alternativas y pies por capítulo."""
from dataclasses import replace
from io import BytesIO
import posixpath
import shutil
import subprocess
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from filex import motor_contenedor
from pruebas import test_libros_r5 as r5
from pruebas import test_libros_r7 as r7
from pruebas import test_libros_r8 as r8
from pruebas import test_verificacion_cobertura as documentos
from pruebas.test_recursos_r4 import INTERIOR, PORTADA, _png
from scripts.verificar_libros import desglosar_muestra


COLORES = (b"\xff\x11\x22", b"\x33\x44\xff", b"\x22\xff\x11", b"\xff\x33\xcc")
IMAGENES = (PORTADA, INTERIOR, _png(COLORES[2]), _png(COLORES[3]))
NOMBRES = ("portada.png", "interior.png", "segunda.png", "tercera.png")
ORIGINAL = replace(r7.ORIGINAL, alternativas=r8.ALT)


def _ilustraciones(base):
    libro = r8._ilustrado(base)
    datos = libro.read_bytes()
    for cap, nombre in zip(("dos", "tres"), NOMBRES[2:]):
        datos = r5._cambiar_epub(datos, b"interior.png", nombre.encode(), cap + ".xhtml")
        item = f'<item href="{nombre}" id="{cap}-img" media-type="image/png"/>'
        datos = r5._cambiar_epub(datos, b"</manifest>", item.encode() + b"</manifest>", ".opf")
    libro.write_bytes(datos)
    with ZipFile(libro, "a") as z:
        for nombre, imagen in zip(NOMBRES[2:], IMAGENES[2:]):
            z.writestr(nombre, imagen)
    return libro


class Referencias(documentos.Cobertura):
    def test_imagen_ausente_suplantada_y_portada_invalida(self):
        datos = _ilustraciones(self.base).read_bytes()
        self.assertEqual(desglosar_muestra(datos, "epub", con_imagenes=True), (ORIGINAL, IMAGENES))
        otro = r5._cambiar_epub(datos, b"segunda.png", b"tercera.png", "dos.xhtml")
        self.assertEqual(desglosar_muestra(otro, "epub", con_imagenes=True),
                         (ORIGINAL, (PORTADA, INTERIOR, IMAGENES[3], IMAGENES[3])))
        for antes, despues, archivo, error in (
                (b"segunda.png", b"perdida.png", "dos.xhtml", "imagen EPUB"),
                (b'content="cubierta"', b'content="otra"', ".opf", "portada EPUB"),
                (b"segunda.png", b"dos.xhtml", "dos.xhtml", "tipo de imagen")):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                roto = r5._cambiar_epub(datos, antes, despues, archivo)
                desglosar_muestra(roto, "epub", con_imagenes=True)


def _diapositivas(datos, formato):
    """Lee solo texto de las formas e imágenes enlazadas, sin notas ni patrones."""
    textos, figuras = [], []
    with ZipFile(BytesIO(datos)) as z:
        if formato == "pptx":
            rel = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

            def relaciones(carpeta, nombre):
                raiz = ET.fromstring(z.read(f"{carpeta}/_rels/{nombre}.rels"))
                return {r.get("Id"): posixpath.normpath(posixpath.join(carpeta, r.get("Target")))
                        for r in raiz if not r.get("TargetMode")}

            orden = ET.fromstring(z.read("ppt/presentation.xml"))
            destinos = relaciones("ppt", "presentation.xml")
            for ref in orden.findall("{*}sldIdLst/{*}sldId"):
                ruta = destinos[ref.attrib[rel + "id"]]
                pagina = ET.fromstring(z.read(ruta))
                textos.extend(t.text for t in pagina.findall(".//{*}sp/{*}txBody//{*}t") if t.text)
                enlaces = relaciones(*posixpath.split(ruta))
                for pic in pagina.findall(".//{*}pic"):
                    clave = pic.find(".//{*}blip").attrib[rel + "embed"]
                    descripcion = pic.find("{*}nvPicPr/{*}cNvPr").attrib["descr"]
                    figuras.append((" ".join(descripcion.split()), z.read(enlaces[clave])))
        else:
            href = "{http://www.w3.org/1999/xlink}href"
            raiz = ET.fromstring(z.read("content.xml"))
            for pagina in raiz.findall(".//{*}presentation/{*}page"):
                for caja in pagina.findall("{*}frame/{*}text-box"):
                    textos.extend(caja.itertext())
                for marco in pagina.findall("{*}frame[{*}image]"):
                    ruta = marco.find("{*}image").attrib[href]
                    figuras.append((" ".join(marco.findtext("{*}desc").split()), z.read(ruta)))
    return " ".join(" ".join(textos).split()), figuras


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class Libros(documentos.Cobertura):
    convertir = r7.Libros.convertir

    def comprobar_jpeg(self, imagenes):
        # MOBI6 recodifica los cuatro PNG. Verificar cada canal de cada píxel.
        for imagen, color in zip(imagenes, COLORES, strict=True):
            resultado = subprocess.run(["magick", "jpeg:-", "-depth", "8", "rgb:-"],
                                       input=imagen, check=True, capture_output=True, timeout=15)
            esperado = color * (48 * 64)
            self.assertLessEqual(max(abs(a - b) for a, b in zip(
                resultado.stdout, esperado, strict=True)), 2)

    def comprobar_danos(self, datos, destino, muestra, imagenes):
        if destino == "epub":
            cambio = r5._cambiar_epub(datos, imagenes[2], imagenes[3],
                                      ".jpg" if imagenes[2].startswith(b"\xff") else ".png")
            falso = r5._cambiar_epub(datos, b'type="cover" href="titlepage.xhtml"',
                                     b'type="cover" href="otra.xhtml"', ".opf")
            with self.assertRaisesRegex(ValueError, "guía de portada EPUB"):
                desglosar_muestra(falso, destino, con_imagenes=True)
            roto = r5._cambiar_epub(datos, b'xlink:href="images/', b'xlink:href="otra/',
                                    "titlepage.xhtml")
            motivo = "portada SVG"
        else:
            # Cambiar un registro completo sin mover el directorio PalmDB.
            self.assertEqual(len(imagenes[2]), len(imagenes[3]))
            self.assertEqual(datos.count(imagenes[2]), 1)
            cambio = datos.replace(imagenes[2], imagenes[3])
            pos = r5._registro(datos, 0) + 108
            roto = datos[:pos] + b"\xff" * 4 + datos[pos + 4:]
            motivo = "portada MOBI"
        self.assertEqual(desglosar_muestra(cambio, destino, con_imagenes=True),
                         (muestra, (*imagenes[:2], imagenes[3], imagenes[3])))
        with self.assertRaisesRegex(ValueError, motivo):
            desglosar_muestra(roto, destino, con_imagenes=True)
        with self.assertRaisesRegex(ValueError, "guía|filepos"):
            desglosar_muestra(r7.Libros.danar_guia(self, datos, destino), destino,
                              con_imagenes=True)

    @unittest.skipUnless(shutil.which("magick"), "falta ImageMagick para decodificar JPEG")
    def test_cinco_parciales_texto_guia_y_cuatro_recursos(self):
        libros = {"epub": _ilustraciones(self.base)}
        for origen, destino in r5.PARES:
            entrada = libros[origen]
            salida = self.convertir(motor_contenedor.CalibreEnContenedor(), entrada, destino)
            libros.setdefault(destino, salida)
            with self.subTest(origen=origen, destino=destino):
                informe = self.comprobar(str(entrada), str(salida), "ok_parcial")
                self.assertFalse(informe["cobertura"]["4_pedido"])
                self.assertEqual(informe["cobertura"]["3_propiedades"], destino == "epub")
                datos = salida.read_bytes()
                muestra, imagenes = desglosar_muestra(datos, destino, con_imagenes=True)
                esperado = replace(ORIGINAL, indice=r7.INDICE)
                if "mobi" in (origen, destino):
                    esperado = replace(esperado, alternativas=(None,) * 3)
                    self.comprobar_jpeg(imagenes)
                else:
                    self.assertEqual(imagenes, IMAGENES)
                self.assertEqual(muestra, esperado)
                self.comprobar_danos(datos, destino, muestra, imagenes)

    def test_pies_visibles_descripciones_y_cambios_de_importe(self):
        libro = _ilustraciones(self.base)
        pptx = self.convertir(motor_contenedor.PandocEnContenedor(), libro, "pptx")
        odp = self.convertir(motor_contenedor.LibreOfficeEnContenedor(), pptx, "odp")
        descripciones = [NOMBRES[0], *(f"{a} {n}" for a, n in zip(r8.ALT, NOMBRES[1:]))]
        figuras = list(zip(descripciones, IMAGENES))
        visible = r7.CUERPO
        for cifra, pie in zip(r7.IMPORTES, r8.ALT):
            visible = visible.replace(cifra + " soles.", cifra + " soles. " + pie)
        for salida in (pptx, odp):
            formato = salida.suffix[1:]
            with self.subTest(formato=formato):
                datos = salida.read_bytes()
                self.assertEqual(_diapositivas(datos, formato), (visible, figuras))
                self.comprobar(str(libro), str(salida), "aviso", "D9")
                # Quitar solo el texto de cada pie en una copia de control.
                for pie in r8.ALT:
                    datos = r5._cambiar_epub(datos, f">{pie}<".encode(), b"><", ".xml")
                self.assertEqual(_diapositivas(datos, formato), (r7.CUERPO, figuras))
                sin_pies = self.guardar("sin-pies" + salida.suffix, datos)
                self.comprobar(str(libro), sin_pies)
                cambio = r5._cambiar_epub(datos, b"71629", b"71620", ".xml")
                ruta = self.guardar("alterado" + salida.suffix, cambio)
                self.comprobar(str(libro), ruta, "aviso", "D9")
