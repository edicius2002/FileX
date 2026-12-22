"""python -m unittest -v pruebas.test_libros_r5

Calibre fabrica las salidas. El lector independiente trabaja en memoria sobre
los bytes finales y sobre controles degradados que no se pasan por el motor.
"""
from io import BytesIO
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from filex.grafo import Grafo
from filex.nucleo import FileX
from scripts.verificar_libros import _palmdoc, leer_muestra


FRASE = "Café de Piura con 12345 unidades. Té de Cusco con 23014 unidades."
PARES = (("epub", "azw3"), ("epub", "mobi"), ("azw3", "epub"),
         ("mobi", "epub"), ("mobi", "azw3"))


def _cambiar_epub(datos, antes, despues, extension):
    salida = BytesIO()
    cambios = 0
    with ZipFile(BytesIO(datos)) as z, ZipFile(salida, "w") as nuevo:
        for miembro in z.infolist():
            contenido = z.read(miembro)
            if miembro.filename.endswith(extension):
                cambios += contenido.count(antes)
                contenido = contenido.replace(antes, despues)
            nuevo.writestr(miembro, contenido)
    if cambios != 1:
        raise AssertionError(f"Se esperó un cambio en EPUB y hubo {cambios}")
    return salida.getvalue()


def _pos(datos, inicio):
    return int.from_bytes(datos[inicio:inicio + 4], "big")


def _registro(datos, indice):
    return _pos(datos, 78 + 8 * indice)


def _alterar(datos, pos):
    modificado = bytearray(datos)
    modificado[pos] ^= 1
    return bytes(modificado)


class PalmDoc(unittest.TestCase):
    def test_literal_espacio_y_copia_solapada(self):
        self.assertEqual(_palmdoc(b"\x02\xc3\xa9\xe1\x80\x08", 7), "é aaaa".encode())

    def test_rechaza_exceso_literal_y_referencia_invalidos(self):
        for datos in (b"abcd", b"\x03xy", b"\x80", b"\x80\x00", b"\x80\x08"):
            with self.subTest(datos=datos), self.assertRaises(ValueError):
                _palmdoc(datos, 3)

    def test_no_admite_otras_variantes(self):
        with self.assertRaisesRegex(ValueError, "perfil PalmDOC"):
            # PalmDB mínimo de cuatro registros con un método no admitido.
            libro = bytearray(150)
            libro[60:68] = b"BOOKMOBI"
            libro[77] = 4
            for i, pos in enumerate((112, 132, 140, 148)):
                libro[81 + i * 8] = pos
            leer_muestra(bytes(libro), "mobi")


@unittest.skipUnless(shutil.which("docker"), "falta Docker")
class LibrosSinteticos(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, FILEX_CACHE_DIR=str(self.base / "cache")))
        self.fx = FileX(raices_lectura=[str(self.base)])
        self.motor = self.fx.motores.get("doc_calibre")
        if not self.motor or not self.motor.disponible:
            self.skipTest("falta Calibre en Docker")

    def convertir(self, fuente, destino):
        par = (fuente.suffix[1:], destino)
        self.fx.grafo = Grafo([a for a in self.motor.aristas if (a.origen, a.destino) == par])
        salida = self.base / f"desde-{par[0]}.{destino}"
        resultado = self.fx.convertir(str(fuente), str(salida), timeout=90)
        self.assertTrue(resultado.ok, resultado.motivo)
        self.assertEqual(resultado.camino.formatos, list(par))
        return salida

    def comprobar_palmdb(self, datos, formato, esperado):
        cab = _registro(datos, 0)
        inicio = _registro(datos, 1)
        fin = _registro(datos, 2)
        # Modificar sólo un literal del texto, sin dañar su compresión.
        self.assertEqual(datos[inicio:fin].count(b"12345"), 1)
        pos = datos.index(b"12345", inicio, fin)
        cambio = datos[:pos] + b"12346" + datos[pos + 5:]
        self.assertEqual(leer_muestra(cambio, formato),
                         ("Inventario", esperado.replace("12345", "12346")))
        titulo = cab + _pos(datos, cab + 84)
        self.assertEqual(leer_muestra(_alterar(datos, titulo), formato), ("Hnventario", esperado))
        danos = {"directorio": 86, "cifrado": cab + 13, "versión": cab + 39,
                 "tamaño": cab + 7, "referencia FCIS": cab + 200, "fin": len(datos) - 1}
        if formato == "azw3":
            fdst = _registro(datos, _pos(datos, cab + 192))
            fragmentos = _registro(datos, _pos(datos, cab + 248) + 1)
            danos.update({"flujo": fdst + 16, "inserción": fragmentos + 193})
        for propiedad, pos in danos.items():
            with self.subTest(propiedad=propiedad), self.assertRaises(ValueError):
                leer_muestra(_alterar(datos, pos), formato)

    def comprobar_epub(self, datos, esperado):
        cambio = _cambiar_epub(datos, b"12345", b"12346", ".html")
        self.assertEqual(leer_muestra(cambio, "epub"),
                         ("Inventario", esperado.replace("12345", "12346")))
        roto = _cambiar_epub(datos, b'idref="titlepage"', b'idref="ausente"', ".opf")
        with self.assertRaisesRegex(ValueError, "referencia EPUB"):
            leer_muestra(roto, "epub")

    def test_cinco_pares_texto_y_estructura(self):
        fuente = self.base / "fuente.html"
        fuente.write_text('<!doctype html><html><head><meta charset="utf-8">'
                          f'<title>Inventario</title></head><body><p>{FRASE}</p></body></html>',
                          encoding="utf-8")
        libros = {"epub": self.convertir(fuente, "epub")}
        self.assertEqual(leer_muestra(libros["epub"].read_bytes(), "epub"), ("Inventario", FRASE))
        for origen, destino in PARES:
            with self.subTest(origen=origen, destino=destino):
                salida = self.convertir(libros[origen], destino)
                libros.setdefault(destino, salida)
                datos = salida.read_bytes()
                # Distinguir el añadido real de MOBI del texto del inventario.
                esperado = FRASE + (" Table of Contents Start" if "mobi" in (origen, destino) else "")
                self.assertEqual(leer_muestra(datos, destino), ("Inventario", esperado))
                if destino == "epub":
                    self.comprobar_epub(datos, esperado)
                else:
                    self.comprobar_palmdb(datos, destino, esperado)
