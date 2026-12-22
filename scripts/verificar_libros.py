"""Control experimental para las muestras de pruebas.test_libros_r5.

Sólo libros sintéticos pequeños y sin cifrar. Lee el perfil de Calibre medido
en filex-c13 con la biblioteca estándar. No certifica libros arbitrarios.
"""
from io import BytesIO
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def _exigir(condicion, motivo):
    if not condicion:
        raise ValueError(motivo)


def _entero(datos, pos, ancho=4):
    _exigir(0 <= pos <= len(datos) - ancho, "campo truncado")
    return int.from_bytes(datos[pos:pos + ancho], "big")


def _palmdoc(datos, longitud):
    """Un registro. La copia puede solaparse con su propio origen."""
    _exigir(0 < longitud <= 4096, "longitud PalmDOC")
    salida = bytearray()
    i = 0
    while i < len(datos):
        c = datos[i]
        i += 1
        if 1 <= c <= 8:
            _exigir(i + c <= len(datos), "literal truncado")
            salida.extend(datos[i:i + c])
            i += c
        elif c < 128:
            salida.append(c)
        elif c < 192:
            par = ((c & 63) << 8) | _entero(datos, i, 1)
            i += 1
            distancia = par >> 3
            _exigir(0 < distancia <= len(salida), "referencia PalmDOC")
            for _ in range((par & 7) + 3):
                salida.append(salida[-distancia])
        else:
            salida.extend((32, c ^ 128))
        _exigir(len(salida) <= longitud, "exceso PalmDOC")
    _exigir(len(salida) == longitud, "longitud PalmDOC")
    return bytes(salida)


def _indice(registros, pos, mascara, campos):
    """INDX con un solo bloque de entradas y una máscara fija por tipo."""
    _exigir(2 <= pos < len(registros) - 1, "posición INDX")
    cab, tabla = registros[pos:pos + 2]
    _exigir(cab.startswith(b"INDX") and cab[192:196] == b"TAGX"
            and _entero(cab, 24) == 1 and tabla.startswith(b"INDX"), "cabecera INDX")
    n = _entero(tabla, 24)
    fin = _entero(tabla, 20)
    _exigir(1 <= n <= 2 and tabla[fin:fin + 4] == b"IDXT", "tabla INDX")
    limites = [_entero(tabla, fin + 4 + i * 2, 2) for i in range(n)] + [fin]
    entradas = []
    for inicio, final in zip(limites, limites[1:]):
        _exigir(192 <= inicio < final, "límites INDX")
        entrada = tabla[inicio:final]
        i = 1 + entrada[0]
        _exigir(_entero(entrada, i, 1) == mascara, "máscara INDX")
        clave = entrada[1:i]
        i += 1
        valores = []
        for _ in range(campos):
            valor = 0
            for _ in range(4):
                octeto = _entero(entrada, i, 1)
                i += 1
                valor = valor * 128 + (octeto & 127)
                if octeto & 128:
                    break
            else:
                raise ValueError("campo INDX demasiado largo")
            valores.append(valor)
        _exigir(not any(entrada[i:]), "campos INDX adicionales")
        entradas.append((clave, valores))
    return entradas


def _xhtml(datos):
    raiz = ET.fromstring(datos.decode("utf-8"))
    cuerpo = raiz.find("{http://www.w3.org/1999/xhtml}body")
    _exigir(cuerpo is not None, "cuerpo XHTML")
    return " ".join(cuerpo.itertext())


def _kf8(registros, texto):
    """Reconstruye un único fragmento por esqueleto en el primer flujo."""
    cab = registros[0]
    pos = _entero(cab, 192)
    _exigir(2 <= pos < len(registros), "posición FDST")
    fdst = registros[pos]
    n = _entero(cab, 196)
    _exigir(fdst.startswith(b"FDST") and 1 <= n <= 8 and n == _entero(fdst, 8)
            and len(fdst) == 12 + n * 8, "tabla FDST")
    fin = 0
    for i in range(n):
        inicio = _entero(fdst, 12 + 8 * i)
        _exigir(inicio == fin, "inicio de flujo FDST")
        fin = _entero(fdst, 16 + 8 * i)
        _exigir(inicio < fin <= len(texto), "fin de flujo FDST")
    _exigir(fin == len(texto), "tamaño FDST")
    html = texto[:_entero(fdst, 16)]
    esqueletos = _indice(registros, _entero(cab, 252), 10, 6)
    fragmentos = _indice(registros, _entero(cab, 248), 15, 5)
    _exigir(len(esqueletos) == len(fragmentos), "número de fragmentos")
    paginas = []
    cursor = 0
    for i, ((nombre, e), (clave, f)) in enumerate(zip(esqueletos, fragmentos)):
        largo = e[3]
        _exigir(nombre == f"SKEL{i:010d}".encode()
                and e == [1, 1, cursor, largo, cursor, largo], "esqueleto KF8")
        _exigir(len(clave) == 10 and clave.isdigit() and f[1:4] == [i, i, 0],
                "fragmento KF8")
        insertar = int(clave)
        corte = cursor + largo
        fin = corte + f[4]
        _exigir(cursor < insertar < corte < fin <= len(html), "posición KF8")
        paginas.append(_xhtml(html[cursor:insertar] + html[corte:fin] + html[insertar:corte]))
        cursor = fin
    _exigir(cursor == len(html), "texto KF8 sin asignar")
    return " ".join(paginas)


def _mobi(datos, version):
    _exigir(datos[60:68] == b"BOOKMOBI", "tipo PalmDB")
    n = _entero(datos, 76, 2)
    _exigir(4 <= n <= 64, "número de registros")
    limites = [_entero(datos, 78 + i * 8) for i in range(n)] + [len(datos)]
    _exigir(limites[0] >= 78 + n * 8 and all(a < b for a, b in zip(limites, limites[1:])),
            "directorio PalmDB")
    registros = [datos[a:b] for a, b in zip(limites, limites[1:])]
    cab = registros[0]
    _exigir(_entero(cab, 12, 2) == 0, "cifrado no admitido")
    _exigir(_entero(cab, 0, 2) == 2 and _entero(cab, 8, 2) == 1
            and _entero(cab, 10, 2) == 4096, "perfil PalmDOC")
    _exigir(cab[16:20] == b"MOBI" and _entero(cab, 28) == 65001
            and _entero(cab, 36) == version, "versión o codificación MOBI")
    exth = 16 + _entero(cab, 20)
    _exigir(cab[exth:exth + 4] == b"EXTH", "cabecera EXTH")
    inicio = _entero(cab, 84)
    fin = inicio + _entero(cab, 88)
    _exigir(exth + _entero(cab, exth + 4) <= inicio < fin <= len(cab), "título MOBI")
    titulo = cab[inicio:fin].decode("utf-8")
    longitud = _entero(cab, 4)
    for campo, marca in ((200, b"FCIS"), (208, b"FLIS"), (244, b"INDX")):
        pos = _entero(cab, campo)
        _exigir(2 <= pos < n and registros[pos].startswith(marca), "referencia MOBI")
    _exigir(_entero(registros[_entero(cab, 200)], 20) == longitud, "longitud FCIS")
    _exigir(registros[-1] == b"\xe9\x8e\r\n", "fin MOBI")
    # Un único tráiler con tamaño de un byte y cero bytes de solape UTF-8.
    texto = registros[1]
    tam = texto[-1] & 127
    _exigir(_entero(cab, 240) == 3 and texto[-1] & 128 and 0 < tam < len(texto)
            and texto[-tam - 1] == 0, "tráiler PalmDOC")
    texto = _palmdoc(texto[:-tam - 1], longitud)
    if version == 8:
        return titulo, _kf8(registros, texto)

    # El HTML MOBI6 de estas muestras usa filepos sin comillas y saltos mbp.
    html = re.sub(rb' filepos=(\d+)', rb' filepos="\1"', texto)
    raiz = ET.fromstring(html.replace(b"<mbp:pagebreak/>", b"<br/>").decode("utf-8"))
    cuerpo = raiz.find("body")
    _exigir(cuerpo is not None, "cuerpo MOBI")
    return titulo, " ".join(cuerpo.itertext())


def _epub(datos):
    with ZipFile(BytesIO(datos)) as z:
        nombres = z.namelist()
        _exigir(0 < len(nombres) <= 32 and len(set(nombres)) == len(nombres)
                and sum(i.file_size for i in z.infolist()) <= 2_000_000, "límites ZIP")
        _exigir(nombres[0] == "mimetype" and z.read("mimetype") == b"application/epub+zip"
                and "META-INF/encryption.xml" not in nombres, "perfil EPUB")
        contenedor = ET.fromstring(z.read("META-INF/container.xml"))
        opf = contenedor.findall(".//{*}rootfile")
        _exigir(len(opf) == 1 and opf[0].get("full-path") == "content.opf", "paquete EPUB")
        paquete = ET.fromstring(z.read("content.opf"))
        titulo = paquete.findtext("{*}metadata/{*}title")
        items = paquete.findall("{*}manifest/{*}item")
        recursos = {i.get("id"): i for i in items}
        _exigir(len(recursos) == len(items) and all(i.get("href") in nombres for i in items),
                "manifiesto EPUB")
        paginas = []
        lomos = paquete.findall("{*}spine")
        _exigir(len(lomos) == 1, "orden EPUB")
        orden = lomos[0].findall("{*}itemref")
        _exigir(1 <= len(orden) <= 3, "orden EPUB")
        for ref in orden:
            item = recursos.get(ref.get("idref"))
            _exigir(item is not None and item.get("media-type") == "application/xhtml+xml",
                    "referencia EPUB")
            paginas.append(_xhtml(z.read(item.get("href"))))
        return titulo, " ".join(paginas)


def leer_muestra(datos, formato):
    """Devuelve título y texto del cuerpo, incluida la tabla de contenidos."""
    _exigir(0 < len(datos) <= 1_000_000, "tamaño del libro")
    if formato == "epub":
        titulo, texto = _epub(datos)
    else:
        _exigir(formato in ("mobi", "azw3"), "formato desconocido")
        titulo, texto = _mobi(datos, 6 if formato == "mobi" else 8)
    _exigir(titulo and texto.strip(), "libro vacío")
    return titulo, " ".join(texto.split())
