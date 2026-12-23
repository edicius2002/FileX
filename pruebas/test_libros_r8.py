"""R8 · Misma imagen en tres capítulos con alternativas distintas."""
from dataclasses import replace
import shutil
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from filex import motor_contenedor
from pruebas import test_libros_r7 as r7
from pruebas import test_presentaciones_r6 as r6
from pruebas import test_verificacion_cobertura as documentos
from pruebas.test_libros_r5 import _cambiar_epub, _registro
from pruebas.test_recursos_r4 import INTERIOR, PORTADA
from scripts.verificar_libros import desglosar_muestra


ALT = ("Costa 103", "Sierra 257", "Selva 864")


def _ilustrado(base):
    libro = r7._capitulos(base)
    datos = libro.read_bytes()
    for capitulo, alt in zip(("texto", "dos", "tres"), ALT):
        datos = _cambiar_epub(datos, "Ilustración".encode(), alt.encode(), capitulo + ".xhtml")
    libro.write_bytes(datos)
    return libro


class Alternativas(documentos.Cobertura):
    def test_ausente_vacio_y_repetido_con_cuerpo_identico(self):
        datos = _ilustrado(self.base).read_bytes()
        for atributo, valor in [(b"", None), (b'alt=""', ""), (b'alt="Selva 864"', ALT[2])]:
            with self.subTest(atributo=atributo):
                otro = _cambiar_epub(datos, b'alt="Sierra 257"', atributo, "dos.xhtml")
                self.assertEqual(desglosar_muestra(otro, "epub"),
                                 replace(r7.ORIGINAL, alternativas=(ALT[0], valor, ALT[2])))


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class Libros(documentos.Cobertura):
    convertir = r6.Presentaciones.convertir

    def test_perdida_de_alt_independiente_del_indice(self):
        libro = _ilustrado(self.base)
        esperado = replace(r7.ORIGINAL, alternativas=ALT, indice=r7.INDICE)
        for formato in ("azw3", "mobi"):
            with self.subTest(formato=formato):
                salida = self.convertir(motor_contenedor.CalibreEnContenedor(), libro, formato)
                datos = salida.read_bytes()
                muestra = desglosar_muestra(datos, formato)
                if formato == "mobi":
                    self.assertEqual(muestra, replace(esperado, alternativas=(None,) * 3))
                else:
                    self.assertEqual(muestra, esperado)
                    # Modificar en el primer registro de texto, sin tocar metadatos.
                    inicio, fin = _registro(datos, 1), _registro(datos, 2)
                    self.assertEqual(datos.count(b"257", inicio, fin), 1)
                    pos = datos.index(b"257", inicio, fin)
                    cambio = datos[:pos] + b"250" + datos[pos + 3:]
                    self.assertEqual(desglosar_muestra(cambio, formato),
                                     replace(esperado, alternativas=(ALT[0], "Sierra 250", ALT[2])))
                    vuelta = self.convertir(motor_contenedor.CalibreEnContenedor(), salida, "epub")
                    epub = vuelta.read_bytes()
                    self.assertEqual(desglosar_muestra(epub, "epub"), esperado)
                    # Sin declaración explícita, conservar también el último capítulo.
                    sin_guia = _cambiar_epub(epub, b'type="toc"', b'type="text"', ".opf")
                    completo = r7.CUERPO + " " + r7.INDICE
                    self.assertEqual(desglosar_muestra(sin_guia, "epub"),
                                     replace(esperado, texto=completo, indice=""))

    def test_descripciones_por_imagen_y_autores_sin_ordenar_alfabeticamente(self):
        libro = _ilustrado(self.base)
        datos = _cambiar_epub(libro.read_bytes(), b"Ana Castro", b"Zoe &amp; Paz", ".opf")
        datos = _cambiar_epub(datos, b"alt=", b'title="Mapa &amp; plano" alt=', "dos.xhtml")
        libro.write_bytes(datos)
        pptx = self.convertir(motor_contenedor.PandocEnContenedor(), libro, "pptx")
        odp = self.convertir(motor_contenedor.LibreOfficeEnContenedor(), pptx, "odp")
        autores = "Zoe & Paz; Diego López; Eva Prieto"
        esperadas = ["portada.png", "Costa 103 interior.png",
                     "Sierra 257 / Mapa & plano interior.png", "Selva 864 interior.png"]
        with ZipFile(pptx) as z:
            meta = ET.fromstring(z.read("docProps/core.xml"))
            self.assertEqual(meta.findtext("{*}creator"), autores)
            ruta = ".//{*}pic/{*}nvPicPr/{*}cNvPr"
            descripciones = [n.get("descr") for nombre in sorted(z.namelist())
                             if nombre.startswith("ppt/slides/slide")
                             for n in ET.fromstring(z.read(nombre)).findall(ruta)]
            self.assertEqual([" ".join(d.split()) for d in descripciones], esperadas)
        with ZipFile(odp) as z:
            meta = ET.fromstring(z.read("meta.xml"))
            self.assertEqual(meta.findtext(".//{*}initial-creator"), autores)
            contenido = ET.fromstring(z.read("content.xml"))
            marcos = contenido.findall(".//{*}page//{*}frame[{*}image]")
            self.assertEqual([" ".join(m.findtext("{*}desc").split()) for m in marcos], esperadas)
            href = "{http://www.w3.org/1999/xlink}href"
            self.assertEqual([z.read(m.find("{*}image").attrib[href]) for m in marcos],
                             [PORTADA, INTERIOR, INTERIOR, INTERIOR])
        for salida in (pptx, odp):
            self.comprobar(str(libro), str(salida), "aviso", "D9")
