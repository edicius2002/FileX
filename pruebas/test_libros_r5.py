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
from pruebas.test_verificacion_cobertura import Cobertura
from filex.nucleo import FileX
from scripts.verificar_libros import _palmdoc, _texto_palmdoc, leer_muestra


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
    def test_solapes_utf8_y_registro_final_completo(self):
        for letra in ("é", "€", "🌎"):
            with self.subTest(letra=letra):
                codigo = letra.encode()
                resto = codigo[1:]
                inicio = b"a" * 4095 + b"\x01" + codigo[:1]
                cantidad = bytes([len(resto)])
                primero = inicio + resto + cantidad + b"\x81"
                final = b"z" * (4096 - len(resto))
                segundo = cantidad + resto + final + b"\x00\x81"
                self.assertEqual(_texto_palmdoc([primero, segundo], 8192),
                                 b"a" * 4095 + codigo + final)
                with self.assertRaisesRegex(ValueError, "solape PalmDOC discordante"):
                    _texto_palmdoc([primero, _alterar(segundo, 1)], 8192)
                with self.assertRaisesRegex(ValueError, "solape PalmDOC final"):
                    _texto_palmdoc([primero], 4096)

    def test_registros_truncados_o_independientes(self):
        primero = b"a" * 4096 + b"\x00\x81"
        for registro, motivo in ((b"", "vacío"), (b"a\x00\x01", "tráiler"),
                                 (b"a\x04\x81", "tamaño"), (b"a\x00\x81", "longitud"),
                                 (b"\x80\x08\x00\x81", "referencia PalmDOC")):
            with self.subTest(motivo=motivo), self.assertRaisesRegex(ValueError, motivo):
                _texto_palmdoc([primero, registro], 4099)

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
        self.comprobar_referencia_epub(datos)

    def comprobar_referencia_epub(self, datos):
        roto = _cambiar_epub(datos, b'idref="titlepage"', b'idref="ausente"', ".opf")
        with self.assertRaisesRegex(ValueError, "referencia EPUB"):
            leer_muestra(roto, "epub")

    def comprobar_registros(self, datos, origen, destino):
        cab = _registro(datos, 0)
        self.assertEqual(int.from_bytes(datos[cab + 8:cab + 10], "big"), 5)
        # La tercera entrada de texto empieza con una referencia imposible
        # cuando se reemplazan sus dos primeros bytes por 80 08.
        tercero = _registro(datos, 3)
        roto = datos[:tercero] + b"\x80\x08" + datos[tercero + 2:]
        with self.assertRaisesRegex(ValueError, "referencia PalmDOC"):
            leer_muestra(roto, destino)
        fin = _registro(datos, 4)
        sin_marca = datos[:fin - 1] + bytes([datos[fin - 1] & 127]) + datos[fin:]
        with self.assertRaisesRegex(ValueError, "tráiler PalmDOC"):
            leer_muestra(sin_marca, destino)
        danos = {
            "cantidad": (cab + 9, "cantidad de registros"),
            "banderas": (cab + 243, "banderas PalmDOC"),
            "cifrado": (cab + 13, "cifrado"),
            "directorio intermedio": (78 + 8 * 3, "directorio PalmDB"),
            "índice": (cab + 244, "referencia MOBI"),
            "FLIS": (cab + 208, "referencia MOBI"),
            "longitud": (cab + 7, "longitud FCIS"),
        }
        if destino == "mobi":
            # Calibre comprime « f» y deja las diez cifras como literales.
            pos = datos.index(b"ilepos=", _registro(datos, 1), _registro(datos, 2))
            danos["índice HTML"] = (pos + len(b"ilepos=") + 9, "filepos MOBI")
        else:
            tabla = _registro(datos, _pos(datos, cab + 248) + 1)
            idxt = tabla + _pos(datos, tabla + 20)
            segundo = tabla + int.from_bytes(datos[idxt + 6:idxt + 8], "big")
            # Clave de diez cifras, máscara, referencia, página, ordinal y desplazamiento.
            danos.update({
                "ancla": (segundo + 12, "referencia CNCX"),
                "página": (segundo + 13, "fragmento KF8"),
                "orden": (segundo + 14, "fragmento KF8"),
                "desplazamiento": (segundo + 15, "fragmento KF8"),
                "esqueletos": (cab + 252, "referencia MOBI"),
                "flujo": (_registro(datos, _pos(datos, cab + 192)) + 16, "FDST"),
            })
            if origen == "epub":
                fin = _registro(datos, 5)
                campo = fin - 1 - (datos[fin - 1] & 127)
                self.assertEqual(datos[campo - 1:campo + 1], b"\xa9\x01")
                danos["solape"] = (campo - 1, "solape PalmDOC discordante")
        for propiedad, (posicion, motivo) in danos.items():
            with self.subTest(propiedad=propiedad), self.assertRaisesRegex(ValueError, motivo):
                leer_muestra(_alterar(datos, posicion), destino)

    def test_cinco_pares_varios_registros(self):
        importes = {0: "58796", 80: "97461", 159: "65892"}
        frases = [f"Lote {i:03d}. " + FRASE.replace("12345", importes.get(i, "12345"))
                  for i in range(160)]
        # Desplaza la «é» de Café al límite de los registros 4 y 5 en EPUB → AZW3.
        frases[0] = "Inventario " + frases[0]
        fuente = self.base / "fuente.html"
        fuente.write_text('<!doctype html><html><head><meta charset="utf-8">'
                          '<title>Inventario</title></head><body>'
                          + "".join(f"<p>{frase}</p>" for frase in frases) + "</body></html>",
                          encoding="utf-8")
        libros = {"epub": self.convertir(fuente, "epub")}
        original = " ".join(frases)
        self.assertEqual(leer_muestra(libros["epub"].read_bytes(), "epub"), ("Inventario", original))
        for origen, destino in PARES:
            with self.subTest(origen=origen, destino=destino):
                salida = self.convertir(libros[origen], destino)
                libros.setdefault(destino, salida)
                datos = salida.read_bytes()
                esperado = original + (" Table of Contents Start" if "mobi" in (origen, destino) else "")
                self.assertEqual(leer_muestra(datos, destino), ("Inventario", esperado))
                for registro, importe in zip((1, 3, 5), importes.values()):
                    with self.subTest(importe=importe):
                        antes = importe.encode()
                        despues = antes[:-1] + b"0"
                        if destino == "epub":
                            cambio = _cambiar_epub(datos, antes, despues, ".html")
                        else:
                            a, b = _registro(datos, registro), _registro(datos, registro + 1)
                            self.assertEqual(datos[a:b].count(antes), 1)
                            cambio = datos[:a] + datos[a:b].replace(antes, despues) + datos[b:]
                        self.assertEqual(leer_muestra(cambio, destino),
                                         ("Inventario", esperado.replace(importe, despues.decode())))
                if destino == "epub":
                    self.comprobar_referencia_epub(datos)
                else:
                    self.comprobar_registros(datos, origen, destino)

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
                entrada = str(libros[origen])
                Cobertura.comprobar(self, entrada, str(salida))
                alterado = self.base / ("alterado." + destino)
                if destino == "epub":
                    cambio = _cambiar_epub(datos, b"12345", b"12346", ".html")
                else:
                    pos = datos.index(b"12345", _registro(datos, 1))
                    cambio = datos[:pos] + b"12346" + datos[pos + 5:]
                    alterado.write_bytes(datos[:-1])
                    Cobertura.comprobar(self, entrada, str(alterado), "fallo", "G2")
                    alterado.write_bytes(_alterar(datos, _registro(datos, 0) + 13))
                    Cobertura.comprobar(self, entrada, str(alterado), "ok_parcial")
                alterado.write_bytes(cambio)
                Cobertura.comprobar(self, entrada, str(alterado), "aviso", "D9")
                if destino == "epub":
                    self.comprobar_epub(datos, esperado)
                else:
                    self.comprobar_palmdb(datos, destino, esperado)
