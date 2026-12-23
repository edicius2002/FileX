"""Perfil EPUB de Pandoc y controles de contenido independientes de Docker."""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from filex import contrato
from filex.libros import desglosar_muestra
from filex.nucleo import FileX
from pruebas.test_libros_r5 import _cambiar_epub


def epub(ancla="saldo", monto="102", titulo="Cuenta"):
    datos = BytesIO()
    with ZipFile(datos, "w") as z:
        z.writestr("mimetype", "application/epub+zip")
        z.writestr("META-INF/container.xml", '<container><rootfile full-path="EPUB/content.opf"/></container>')
        z.writestr("EPUB/content.opf", f"""<package version="3.0">
          <metadata><title>{titulo}</title></metadata>
          <manifest><item id="nav" href="nav.xhtml" properties="nav" media-type="application/xhtml+xml"/>
          <item id="t" href="text/title_page.xhtml" media-type="application/xhtml+xml"/>
          <item id="c" href="text/ch001.xhtml" media-type="application/xhtml+xml"/></manifest>
          <spine><itemref idref="t"/><itemref idref="c"/></spine>
          <guide><reference type="toc" href="nav.xhtml"/></guide></package>""")
        for nombre, cuerpo in [
            ("text/title_page", f"<h1>{titulo}</h1>"),
            ("text/ch001", f'<section id="saldo"><h1>Saldo</h1><p>{monto}</p></section>'),
            ("nav", f'<nav id="toc"><h1>{titulo}</h1><a href="text/ch001.xhtml#{ancla}">Saldo</a></nav>'
                    '<nav id="landmarks"><a href="text/title_page.xhtml">Title Page</a></nav>')]:
            z.writestr(f"EPUB/{nombre}.xhtml",
                       f'<html xmlns="http://www.w3.org/1999/xhtml"><body>{cuerpo}</body></html>')
    return datos.getvalue()


class Libros(unittest.TestCase):
    def test_indice_externo_no_suplanta_el_cuerpo(self):
        libro = desglosar_muestra(epub(), "epub")
        self.assertEqual(libro.texto, "Cuenta Saldo 102")
        self.assertEqual(libro.indice, "Cuenta Saldo Title Page")
        self.assertNotEqual(libro.texto, desglosar_muestra(epub(monto="103"), "epub").texto)
        with self.assertRaises(ValueError):
            desglosar_muestra(epub(ancla="ausente"), "epub")


class Cadenas(unittest.TestCase):
    def test_cifra_del_cuerpo_con_y_sin_titulo_de_capitulo(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            fx = FileX(raices_lectura=[str(base)])
            if not all(fx.motores.get(m) and fx.motores[m].disponible
                       for m in ("doc_pandoc", "doc_calibre")):
                self.skipTest("faltan Pandoc o Calibre en Docker")
            for nombre, encabezado in (("simple", ""), ("capitulo", "# Inventario\n\n")):
                entrada = base / (nombre + ".md")
                entrada.write_text(encabezado + "Total de productos 94911.", encoding="utf-8")
                fuente = entrada.with_suffix(".epub")
                c = fx.convertir(str(entrada), str(fuente), timeout=90)
                self.assertTrue(c.ok, c.motivo)
                cambio = base / (nombre + "-alterado.epub")
                cambio.write_bytes(_cambiar_epub(fuente.read_bytes(), b"94911", b"94912",
                                                 "text/ch001.xhtml"))
                for destino in ("azw3", "mobi"):
                    with self.subTest(nombre=nombre, destino=destino):
                        salida = entrada.with_suffix("." + destino)
                        c = fx.convertir(str(fuente), str(salida), timeout=90)
                        self.assertEqual(c.veredicto, "ok", c.motivo)
                        r = contrato.verificar(str(salida), str(cambio), {"destino": destino}, {})
                        self.assertIn(("D9", "aviso"), [(h["regla"], h["severidad"])
                                                       for h in r["hallazgos"]])
