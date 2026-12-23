"""Calibre, Pandoc y LibreOffice sobre un mismo EPUB con tres capítulos."""
from dataclasses import replace
import shutil
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from filex import motor_contenedor, verificador
from pruebas import test_libros_r5 as r5
from pruebas import test_presentaciones_r6 as r6
from pruebas import test_verificacion_cobertura as documentos
from pruebas.test_recursos_r4 import _libro
from scripts.verificar_libros import Muestra, desglosar_muestra


AUTORES = ("Ana Castro", "Diego López", "Eva Prieto")
IMPORTES = ("3.475,78", "71629", "89467")
CUERPO = ("Trujillo Revisión AX-49 por 3.475,78 soles. "
          "Lima Revisión AX-49 por 71629 soles. Table of Contents Start "
          "Iquitos Revisión AX-49 por 89467 soles. Table of Contents Start")
ORIGINAL = Muestra("Balance", AUTORES, CUERPO, "", ("Ilustración",) * 3)
INDICE = "Table of Contents Trujillo Lima Iquitos"


def _capitulos(base, alt=True):
    fuente, libro = base / "base.epub", base / "origen.epub"
    _libro(fuente)
    with ZipFile(fuente) as entrada, ZipFile(libro, "w") as salida:
        for nombre in entrada.namelist():
            datos = entrada.read(nombre)
            if nombre == "content.opf":
                autores = "".join(f"<dc:creator>{a}</dc:creator>" for a in AUTORES)
                datos = datos.replace(b"</metadata>", autores.encode() + b"</metadata>")
                for cap in ("dos", "tres"):
                    item = f'<item id="{cap}" href="{cap}.xhtml" media-type="application/xhtml+xml"/>'
                    datos = datos.replace(b"</manifest>", item.encode() + b"</manifest>")
                    ref = f'<itemref idref="{cap}"/>'
                    datos = datos.replace(b"</spine>", ref.encode() + b"</spine>")
            elif nombre == "texto.xhtml":
                if not alt:
                    datos = datos.replace("Ilustración".encode(), b"")
                datos = datos.replace(b"<body>", b"<body><h1>Trujillo</h1>")
                for cap, ciudad, importe in (("dos", b"Lima", b"71629"),
                                             ("tres", b"Iquitos", b"89467")):
                    otro = datos.replace(b"Trujillo", ciudad).replace(b"3.475,78", importe)
                    # Estas dos apariciones pertenecen al libro, incluso al final.
                    otro = otro.replace(b"</body>", b"<p>Table of Contents Start</p></body>")
                    salida.writestr(cap + ".xhtml", otro)
            salida.writestr(nombre, datos)
    return libro


class Indice(documentos.Cobertura):
    def test_no_recorta_un_parrafo_igual_al_indice(self):
        datos = _capitulos(self.base).read_bytes()
        self.assertEqual(desglosar_muestra(datos, "epub"), ORIGINAL)
        sin_fin = r5._cambiar_epub(datos, b"<p>Table of Contents Start</p>", b"", "tres.xhtml")
        esperado = replace(ORIGINAL, texto=CUERPO.removesuffix(" Table of Contents Start"))
        self.assertEqual(desglosar_muestra(sin_fin, "epub"), esperado)


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class Libros(documentos.Cobertura):
    def convertir(self, motor, fuente, destino):
        caso = r6.Presentaciones()
        caso.base = self.base / fuente.suffix[1:]
        caso.base.mkdir(exist_ok=True)
        return caso.convertir(motor, fuente, destino)

    def danar_guia(self, datos, formato):
        if formato == "epub":
            return r5._cambiar_epub(datos, b'type="toc" href="', b'type="toc" href="x', ".opf")
        if formato == "azw3":
            guia = r5._pos(datos, r5._registro(datos, 0) + 260)
            # INDX de la guía. Cambia el fragmento de destino, no el texto.
            return r5._alterar(datos, r5._registro(datos, guia + 1) + 198)
        # PalmDOC comprime parte de los ceros. Sólo tocar la última cifra literal.
        fin = datos.index(b" />", datos.index(b"ilepos=", r5._registro(datos, 1)))
        self.assertTrue(datos[fin - 1:fin].isdigit())
        return r5._alterar(datos, fin - 1)

    def test_cinco_pares_importes_autores_alternativas_y_guia(self):
        libros = {"epub": _capitulos(self.base)}
        for origen, destino in r5.PARES:
            # Las salidas son entradas de pares posteriores. Si falta Calibre,
            # la omisión debe detener toda la prueba, no solo un subcaso.
            salida = self.convertir(motor_contenedor.CalibreEnContenedor(),
                                    libros[origen], destino)
            libros.setdefault(destino, salida)
            with self.subTest(origen=origen, destino=destino):
                datos = salida.read_bytes()
                esperado = replace(ORIGINAL, indice=INDICE)
                if "mobi" in (origen, destino):
                    # El perfil MOBI6 medido pierde los tres atributos alt.
                    esperado = replace(esperado, alternativas=(None,) * 3)
                self.assertEqual(desglosar_muestra(datos, destino), esperado)
                for valor in (*IMPORTES, AUTORES[0]):
                    with self.subTest(valor=valor):
                        nuevo = valor[:-1] + "0"
                        autor = valor in AUTORES
                        if destino == "epub":
                            cambio = r5._cambiar_epub(datos, valor.encode(), nuevo.encode(),
                                                      ".opf" if autor else ".html")
                        else:
                            self.assertEqual(datos.count(valor.encode()), 1)
                            cambio = datos.replace(valor.encode(), nuevo.encode())
                        alterado = (replace(esperado, autores=(nuevo, *AUTORES[1:])) if autor
                                    else replace(esperado, texto=CUERPO.replace(valor, nuevo)))
                        self.assertEqual(desglosar_muestra(cambio, destino), alterado)
                # Pérdida en el último párrafo genuino, con el índice intacto.
                if destino == "epub":
                    ultimo = "0002.html" if origen == "azw3" else "_002.html"
                    perdida = r5._cambiar_epub(datos, b"Start", b"S", ultimo)
                    recortado = CUERPO.removesuffix("tart")
                else:
                    # PalmDOC reutiliza el mismo literal para ambas apariciones.
                    self.assertEqual(datos.count(b"tart"), 1)
                    perdida = datos.replace(b"tart", b"    ")
                    recortado = CUERPO.replace("Start", "S")
                self.assertEqual(desglosar_muestra(perdida, destino),
                                 replace(esperado, texto=recortado))
                with self.assertRaisesRegex(ValueError, "guía|filepos"):
                    desglosar_muestra(self.danar_guia(datos, destino), destino)
                if destino != "epub":
                    # La longitud del campo 100 precede al primer nombre.
                    pos = datos.index(AUTORES[0].encode())
                    roto = datos[:pos - 4] + bytes(4) + datos[pos:]
                    with self.assertRaisesRegex(ValueError, "campo EXTH"):
                        desglosar_muestra(roto, destino)

    def comprobar_presentaciones(self, alt):
        libro = _capitulos(self.base, alt)
        pptx = self.convertir(motor_contenedor.PandocEnContenedor(), libro, "pptx")
        odp = self.convertir(motor_contenedor.LibreOfficeEnContenedor(), pptx, "odp")
        for salida, meta, campo in ((pptx, "docProps/core.xml", "creator"),
                                    (odp, "meta.xml", "initial-creator")):
            with self.subTest(formato=salida.suffix):
                with ZipFile(salida) as archivo:
                    autor = ET.fromstring(archivo.read(meta)).findtext(".//{*}" + campo)
                    self.assertEqual(autor, "; ".join(AUTORES))
                texto = verificador._texto_paquete(salida, salida.suffix[1:])
                self.assertEqual(texto.count("Ilustración"), 3 if alt else 0)
                self.assertEqual(texto.count("Table of Contents Start"), 2)
                if alt:
                    self.comprobar(str(libro), str(salida), "aviso", "D9")
                else:
                    self.comprobar(str(libro), str(salida))
                    cambio = r5._cambiar_epub(salida.read_bytes(), b"71629", b"71620", ".xml")
                    ruta = self.guardar("alterado" + salida.suffix, cambio)
                    self.comprobar(str(libro), ruta, "aviso", "D9")

    def test_tres_autores_y_alternativas_visibles(self):
        self.comprobar_presentaciones(True)

    def test_tres_autores_sin_alternativas_y_cambio_de_importe(self):
        self.comprobar_presentaciones(False)
