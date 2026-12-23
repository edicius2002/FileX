"""Control de laboratorio de los AVI OpenDML sintéticos de las rondas 7 y 8.

Una pista DIB de 24 bits, un índice ix00 por segmento y un idx1 inicial.
Devuelve las cargas en orden de presentación para cotejarlas con FFmpeg.
No intenta decodificar códecs ni admitir otras disposiciones de los índices.
"""
import struct


def cargas(datos: bytes) -> list[bytes]:
    def exigir(condicion, motivo):
        if not condicion:
            raise ValueError(motivo)

    def bloques(pos, fin):
        # Los desplazamientos son absolutos y señalan el primer byte de carga.
        while pos < fin:
            exigir(pos + 8 <= fin, "cabecera truncada")
            clave, largo = struct.unpack_from("<4sI", datos, pos)
            pos += 8
            exigir(pos + largo + (largo & 1) <= fin, "bloque truncado")
            yield clave, pos, largo
            pos += largo + (largo & 1)

    def lista(bloque, tipo):
        clave, pos, largo = bloque
        exigir(clave == b"LIST" and largo >= 4 and datos[pos:pos+4] == tipo, "lista incorrecta")
        return bloques(pos + 4, pos + largo)

    def leer(bloque, tipo, formato):
        clave, pos, largo = bloque
        exigir(clave == tipo and largo == struct.calcsize(formato), "estructura inesperada")
        return struct.unpack_from(formato, datos, pos)

    exigir(0 < len(datos) <= 8 << 20, "tamaño fuera del perfil")
    cuadros = []
    segmentos = 0
    for i, (clave, pos, largo) in enumerate(bloques(0, len(datos))):
        tipo = b"AVIX" if i else b"AVI "
        exigir(clave == b"RIFF" and largo >= 4 and datos[pos:pos+4] == tipo, "segmento inválido")
        hijos = bloques(pos + 4, pos + largo)
        if not i:
            hdrl, movi, ix, idx1 = hijos
            avih, strl, odml = lista(hdrl, b"hdrl")
            cab = leer(avih, b"avih", "<14I")
            iniciales, ancho, alto = cab[4], cab[8], cab[9]
            exigir(cab[6] == 1 and ancho and alto, "pistas o dimensiones")
            strh, strf, indx = lista(strl, b"strl")
            pista = leer(strh, b"strh", "<4s4sIHH8I4H")
            exigir(pista[:2] == (b"vids", b"DIB ") and pista[6:8] == (1, 2), "pista")
            dmlh, = lista(odml, b"odml")
            total, = leer(dmlh, b"dmlh", "<I244x")
            exigir(0 < total == pista[9] <= 65536, "total de cuadros")
            tam = ((ancho * 3 + 3) & ~3) * alto
            exigir(leer(strf, b"strf", "<IiiHHII16x") == (40, ancho, alto, 1, 24, 0, tam),
                   "formato DIB")
            nombre, raiz, n = indx
            exigir(nombre == b"indx" and n >= 24, "falta superíndice")
            a, b, c, segmentos, id_video = struct.unpack_from("<HBBI4s", datos, raiz)
            exigir((a, b, c, id_video) == (4, 0, 0, b"00db") and
                   1 <= segmentos <= 256 and n == 24 + 16 * segmentos, "superíndice")
        else:
            movi, ix = hijos
        exigir(i < segmentos, "segmento extra")
        offset, longitud, duracion = struct.unpack_from("<QII", datos, raiz + 24 + 16 * i)
        exigir(ix == (b"ix00", offset + 8, longitud - 8) and
               0 < duracion <= total - len(cuadros) and longitud == 32 + 8 * duracion,
               "referencia al índice de segmento")
        a, b, c, n, id_video, base = struct.unpack_from("<HBBI4sQ", datos, ix[1])
        exigir((a, b, c, n, id_video) == (2, 0, 1, duracion, b"00db"), "cabecera ix00")
        if not i:
            exigir(n == iniciales and idx1[0] == b"idx1" and idx1[2] == n * 16, "índice idx1")
        # Comparar con los límites físicos de cada bloque, incluso si ambas
        # tablas coinciden entre sí pero apuntan a otra carga del mismo tamaño.
        for j, (nombre, inicio, largo) in zip(range(n), lista(movi, b"movi"), strict=True):
            exigir(nombre == b"00db" and largo == tam, "carga DIB")
            rel, medida = struct.unpack_from("<II", datos, ix[1] + 24 + 8 * j)
            exigir((base + rel, medida) == (inicio, largo), "entrada ix00")
            if not i:
                entrada = struct.unpack_from("<4sIII", datos, idx1[1] + 16 * j)
                exigir(entrada == (nombre, 16, inicio - 8 - movi[1], largo), "entrada idx1")
            cuadros.append(datos[inicio:inicio + largo])
    exigir(len(cuadros) == total and i + 1 == segmentos, "faltan segmentos")
    return cuadros
