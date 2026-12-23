"""Comparación de la duración reproducible de una extracción AAC."""
from io import BytesIO
from pathlib import Path
import struct
import tempfile
import unittest

from filex import verificador as v


def caja(tipo, datos):
    return struct.pack(">I4s", 8 + len(datos), tipo) + datos


class DuracionAAC(unittest.TestCase):
    def controles(self, *, muestras=97856, edicion=2020, inicio=880, velocidad=65536,
                  origen=None, version=0):
        # Equivale a los relojes de la muestra de Ubuntu. El medio codificado
        # incluye 880 muestras de preparación que la edición deja fuera.
        mvhd = caja(b"mvhd", struct.pack(">12xII", 1000, edicion + 1))
        elst = caja(b"elst", struct.pack(">B3xI" + ("Qq" if version else "Ii") + "i",
                                         version, 1, edicion, inicio, velocidad))
        hdlr = caja(b"hdlr", b"\0" * 8 + b"soun")
        mdhd = caja(b"mdhd", struct.pack(">12xII", 48000, muestras))
        stsd = caja(b"stsd", b"\0" * 12 + b"mp4a" + b"\0" * 24 + struct.pack(">I", 48000 << 16))
        trak = caja(b"trak", caja(b"edts", elst) + caja(b"mdia", hdlr + mdhd + stsd))
        datos = caja(b"moov", mvhd + trak)
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "salida.m4a"
            ruta.write_bytes(datos)
            salida = v._isobmff(BytesIO(datos), ruta)
        pista = dict(tipo="audio", codec="A_VORBIS", sample_rate=48000)
        if origen is not None:
            pista["duracion_s"] = origen
        entrada = dict(categoria="av", duracion_s=2.003, pistas=[pista])
        pedido = dict(destino="m4a", params=dict(solo_audio=True))
        return [r["regla"] for r in v.punto4_pedido(salida, entrada, pedido)]

    def test_descuenta_solo_el_retardo_documentado(self):
        for version in (0, 1):
            self.assertNotIn("A1/V1", self.controles(version=version))

    def test_rechaza_duracion_alterada_y_ediciones_incoherentes(self):
        for cambio in (dict(inicio=0), dict(inicio=3000), dict(velocidad=32768),
                       dict(edicion=2060, muestras=99776), dict(origen=1.8)):
            with self.subTest(cambio=cambio):
                self.assertIn("A1/V1", self.controles(**cambio))
