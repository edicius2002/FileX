"""Imágenes reproducibles para R4, sin motores externos durante las pruebas."""
import struct
import zlib


# ImageMagick 7.1.2-38, magick png:- webp:- con png(16, 16, "parcial").
# ALPH comprimido y VP8. La muestra también sirve sin ImageMagick instalado.
WEBP = bytes.fromhex(
    "524946466800000057454250565038580a000000100000000f00000f0000"
    "414c504815000000010ff0c0ff888820164cf297ee9c4244ff27205f0000"
    "565038202c000000d001009d012a1000100002003425a00274ba01f80003b000"
    "feefbd57fe4a6bfc6dcb57ff0abe372161400000"
)

# Misma entrada con -define webp:lossless=true.
WEBP_VP8L = bytes.fromhex(
    "5249464628000000574542505650384c1c0000002f0fc00310"
    "0f30613332a8ff038c07880593fca53ba710d1ff09d813"
)

# magick -size 16x16 xc:#2361a8 -alpha set -channel A -fx "i*j%19/18" webp:-
# El plano ALPH usa VP8L sin transformaciones, seguido de filtro de gradiente.
WEBP_GRADIENTE = bytes.fromhex(
    "52494646e600000057454250565038580a000000100000000f00000f0000"
    "414c5048940000000d8010d976dd4604b417811808811184408dc04012020981"
    "8480111881190881111841ff2d85889880f27fe27b7c4f912aa426a496d4a0f1"
    "ac090549ae352d76bd88bcd1ac3aef0561baeb46a3d0aea6a7798bd11551dbdd"
    "32a635ceb9a40af3b8ecd3d629f26c6bdfa6fd32e663398bd490751acbfb8342"
    "f421dbfcfe72dcbeeddad08f87f3a508f4d3e2785152f57766a71b07"
    "565038202c000000d001009d012a1000100002003425a00274ba01f80003b000"
    "feefbd57fe4a6bfc6dcb57ff0ab70c4327400000"
)


def _bloque(tipo, datos):
    return (struct.pack(">I", len(datos)) + tipo + datos
            + struct.pack(">I", zlib.crc32(tipo + datos)))


def png(ancho: int, alto: int, tipo: str) -> bytes:
    """RGBA8 uniforme salvo el alfa del cuadrante inferior derecho."""
    if ancho < 1 or alto < 1 or tipo not in ("opaco", "parcial", "transparente"):
        raise ValueError("Dimensiones o tipo de transparencia inválidos")
    alfa = {"opaco": 255, "parcial": 128, "transparente": 0}[tipo]
    x, y = ancho // 2, alto // 2
    salto = (alfa - 255) % 256

    # Sub en la primera fila, Up en el resto. Se comprimen filas completas
    # sin materializar el lienzo de las imágenes que exceden el presupuesto I2.
    primera = bytearray(1 + ancho * 4)
    primera[:5] = bytes((1, 35, 97, 168, 255))
    if y == 0:
        primera[4 + x * 4] = salto if x else alfa
    igual = b"\x02" + bytes(4 * ancho)
    cambio = b"\x02" + bytes(4 * x) + bytes((0, 0, 0, salto)) * (ancho - x)
    comp = zlib.compressobj()
    datos = bytearray(comp.compress(primera))
    for fila in range(1, alto):
        datos.extend(comp.compress(cambio if fila == y else igual))
    datos.extend(comp.flush())
    cab = struct.pack(">IIBBBBB", ancho, alto, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _bloque(b"IHDR", cab)
            + _bloque(b"IDAT", datos) + _bloque(b"IEND", b""))
