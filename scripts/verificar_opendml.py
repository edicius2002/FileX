"""Control de laboratorio de los AVI OpenDML sintéticos de las rondas 7 a 9.

De una a 16 pistas DIB24 con igual geometría, a dos cuadros por segundo.
Cada segmento lleva un ixNN por pista, en orden, y el primero un idx1.
No intenta decodificar códecs ni admitir otras disposiciones de los índices.
"""
from itertools import islice
import struct


def cargas(datos: bytes) -> list[bytes]:
    """Mantiene el contrato de una sola pista de la ronda 8."""
    unica, = cargas_por_pista(datos)
    return unica


def cargas_por_pista(datos: bytes) -> list[list[bytes]]:
    """Separa las cargas físicas por pista y comprueba sus índices y orden."""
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

    def superindice(strl, nombre, total, ancho, alto, tam):
        strh, strf, indx = lista(strl, b"strl")
        pista = leer(strh, b"strh", "<4s4sIHH8I4H")
        exigir(pista[:2] == (b"vids", b"DIB ") and pista[6:10] == (1, 2, 0, total), "pista")
        exigir(leer(strf, b"strf", "<IiiHHII16x") == (40, ancho, alto, 1, 24, 0, tam),
               "formato DIB")
        clave, raiz, largo = indx
        exigir(clave == b"indx" and largo >= 24, "falta superíndice")
        a, b, c, segmentos, id_video = struct.unpack_from("<HBBI4s", datos, raiz)
        exigir((a, b, c, id_video) == (4, 0, 0, nombre) and
               1 <= segmentos <= 256 and largo == 24 + 16 * segmentos, "superíndice")
        return raiz, segmentos

    def indice_segmento(ix, raiz, i, nombre, pendientes):
        offset, longitud, duracion = struct.unpack_from("<QII", datos, raiz + 24 + 16 * i)
        exigir(ix == (b"ix" + nombre[:2], offset + 8, longitud - 8) and
               0 < duracion <= pendientes and longitud == 32 + 8 * duracion,
               "referencia al índice de segmento")
        a, b, c, n, id_video, base = struct.unpack_from("<HBBI4sQ", datos, ix[1])
        exigir((a, b, c, n, id_video) == (2, 0, 1, duracion, nombre), "cabecera ixNN")
        return base, n

    exigir(0 < len(datos) <= 8 << 20, "tamaño fuera del perfil")
    for i, (clave, pos, largo) in enumerate(bloques(0, len(datos))):
        tipo = b"AVIX" if i else b"AVI "
        exigir(clave == b"RIFF" and largo >= 4 and datos[pos:pos+4] == tipo, "segmento inválido")
        hijos = bloques(pos + 4, pos + largo)
        if not i:
            hdrl, = islice(hijos, 1)
            cabeceras = lista(hdrl, b"hdrl")
            avih, = islice(cabeceras, 1)
            cab = leer(avih, b"avih", "<14I")
            iniciales, cantidad, ancho, alto = cab[4], cab[6], cab[8], cab[9]
            exigir(1 <= cantidad <= 16 and ancho and alto, "pistas o dimensiones")
            pistas = list(islice(cabeceras, cantidad))
            odml, = cabeceras
            dmlh, = lista(odml, b"odml")
            total, = leer(dmlh, b"dmlh", "<I244x")
            exigir(0 < iniciales <= total <= 65536, "total de cuadros")
            tam = ((ancho * 3 + 3) & ~3) * alto
            ids = {f"{j:02d}db".encode(): j for j in range(cantidad)}
            cuadros = [[] for _ in pistas]
            raices = [superindice(pista, nombre, total, ancho, alto, tam)
                      for pista, nombre in zip(pistas, ids, strict=True)]
            segmentos = raices[0][1]
            exigir(all(n == segmentos for _, n in raices), "segmentos por pista")

        exigir(i < segmentos, "segmento extra")
        movi, = islice(hijos, 1)
        indices = list(islice(hijos, cantidad))
        tablas = [indice_segmento(ix, raices[j][0], i, nombre, total - len(cuadros[j]))
                  for ix, (nombre, j) in zip(indices, ids.items(), strict=True)]
        cantidad_segmento = sum(n for _, n in tablas)
        if not i:
            idx1, = hijos
            exigir(all(n == iniciales for _, n in tablas) and idx1[0] == b"idx1"
                   and idx1[2] == cantidad_segmento * 16, "índice idx1")
        else:
            exigir(next(hijos, None) is None, "bloque extra")
        # Comparar con los límites físicos de cada bloque, incluso si ambas
        # tablas coinciden entre sí pero apuntan a otra carga del mismo tamaño.
        vistos = [0] * cantidad
        for k, (nombre, inicio, largo) in enumerate(lista(movi, b"movi")):
            exigir(nombre in ids and largo == tam, "carga DIB")
            j = ids[nombre]
            base, n = tablas[j]
            exigir(vistos[j] < n, "cuadro extra en la pista")
            rel, medida = struct.unpack_from("<II", datos, indices[j][1] + 24 + 8 * vistos[j])
            exigir((base + rel, medida) == (inicio, largo), "entrada ixNN")
            if not i:
                entrada = struct.unpack_from("<4sIII", datos, idx1[1] + 16 * k)
                exigir(entrada == (nombre, 16, inicio - 8 - movi[1], largo), "entrada idx1")
            cuadros[j].append(datos[inicio:inicio + largo])
            vistos[j] += 1
        exigir(sum(vistos) == cantidad_segmento, "faltan cuadros en el segmento")
    exigir(i + 1 == segmentos and all(len(p) == total for p in cuadros), "faltan segmentos")
    return cuadros
