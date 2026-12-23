"""Contrato del salto GIF → imágenes o páginas, sin motores externos."""
import struct
import tempfile
import unittest
from pathlib import Path

from filex import verificador as v
from pruebas.test_verificacion_cobertura import gif


class Secuencias(unittest.TestCase):
    def sondear(self, datos, ext):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / ("muestra." + ext)
            ruta.write_bytes(datos)
            return v.sondear(str(ruta))

    def test_opacidad_por_composicion(self):
        # El segundo cuadro puede dejar intactos píxeles del lienzo anterior.
        datos = gif()[:-1] + gif(True)[19:]
        self.assertFalse(self.sondear(datos, "gif")["tiene_alfa"])
        for cambio in (datos[:-1], datos[:22] + b"\x08" + datos[23:],
                       gif(True)[:-1] + gif()[19:]):
            self.assertTrue(self.sondear(cambio, "gif")["tiene_alfa"])

    def test_jpg_automatico_avisa_y_seleccion_explicita_no(self):
        ent = self.sondear(gif()[:-1] + gif(True)[19:], "gif")
        sal = dict(firma="jpeg", categoria="imagen", n_imagenes=1)
        for params, esperado in (({}, ["aviso"]), ({"fotograma": 2}, [])):
            hs = v.punto4_pedido(sal, ent, dict(destino="jpg", params=params))
            self.assertEqual([h["severidad"] for h in hs if h["regla"] == "I-SEQ"], esperado)

    def test_recuento_por_destino(self):
        ent = dict(firma="gif", categoria="imagen", n_imagenes=3)
        for destino in ("webp", "avif", "tif", "pdf"):
            campo = "n_paginas" if destino == "pdf" else "n_imagenes"
            for n in (1, 3, 4, None):
                with self.subTest(destino=destino, n=n):
                    sal = {campo: n, "categoria": "pdf" if destino == "pdf" else "imagen"}
                    hs = v.punto4_pedido(sal, ent, dict(destino=destino))
                    self.assertEqual([h["severidad"] for h in hs if h["regla"] == "I-SEQ"],
                                     ["informativo" if n == 3 else "aviso"])

    def test_webp_cuenta_anmf_sin_sumar_el_lienzo(self):
        def bloque(tipo, datos):
            return tipo + struct.pack("<I", len(datos)) + datos
        cuerpo = (b"WEBP" + bloque(b"VP8X", b"\x02" + bytes(9)) +
                  bloque(b"ANIM", bytes(6)) + 2 * bloque(b"ANMF", bytes(16)))
        self.assertEqual(self.sondear(bloque(b"RIFF", cuerpo), "webp")["n_imagenes"], 2)

    def test_avif_exige_coincidencia_de_muestras_y_tiempos(self):
        def caja(tipo, datos):
            return struct.pack(">I", 8 + len(datos)) + tipo + datos
        for n in (2, 3):
            tabla = (caja(b"stsz", struct.pack(">5I", 0, 0, 2, 10, 12)) +
                     caja(b"stts", struct.pack(">4I", 0, 1, n, 80)))
            media = (caja(b"hdlr", bytes(8) + b"pict") +
                     caja(b"minf", caja(b"stbl", tabla)))
            datos = (caja(b"ftyp", b"avif" + bytes(4) + b"avis") +
                     caja(b"ispe", struct.pack(">3I", 0, 2, 2)) +
                     caja(b"moov", caja(b"trak", caja(b"mdia", media))))
            self.assertEqual(self.sondear(datos, "avif")["n_imagenes"], 2 if n == 2 else None)
