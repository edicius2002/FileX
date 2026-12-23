"""Control experimental para las muestras de pruebas.test_libros_r5 y R7.

Sólo libros sintéticos pequeños y sin cifrar. Lee el perfil de Calibre medido
en filex-c13 con la biblioteca estándar. Máximo de 64 registros PalmDB en
total, compresión PalmDOC, UTF-8 y un tráiler de tamaño codificado en un byte.
En KF8 admite ocho páginas y 32 fragmentos consecutivos en un bloque INDX.
No certifica libros arbitrarios ni comprueba la presentación visual.
"""
from dataclasses import dataclass
from io import BytesIO
import posixpath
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


def _texto_palmdoc(registros, longitud):
    """Registros de 4096 bytes salvo el último, con un tráiler y solape UTF-8."""
    _exigir(0 < longitud and len(registros) == (longitud + 4095) // 4096,
            "cantidad de registros PalmDOC")
    texto = bytearray()
    pendiente = b""
    for registro in registros:
        _exigir(bool(registro), "registro PalmDOC vacío")
        tam = registro[-1] & 127
        _exigir(registro[-1] & 128 and 0 < tam < len(registro), "tráiler PalmDOC")
        fin = len(registro) - tam - 1
        solape = registro[fin]
        _exigir(solape <= 3 and fin > solape, "tamaño de solape PalmDOC")
        bloque = _palmdoc(registro[:fin - solape], min(4096, longitud - len(texto)))
        _exigir(bloque.startswith(pendiente), "solape PalmDOC discordante")
        # Los bytes de continuación completan el último carácter del bloque,
        # pero ya forman parte del bloque siguiente.
        extra = registro[fin - solape:fin]
        _exigir(all(128 <= b < 192 for b in extra), "continuación UTF-8 PalmDOC")
        (bloque[len(pendiente):] + extra).decode("utf-8")
        texto.extend(bloque)
        pendiente = extra
    _exigir(not pendiente, "solape PalmDOC final")
    return bytes(texto)


def _indice(registros, pos, mascara, campos, maximo):
    """INDX con un solo bloque de entradas y una máscara fija por tipo."""
    _exigir(2 <= pos < len(registros) - 1, "posición INDX")
    cab, tabla = registros[pos:pos + 2]
    _exigir(cab.startswith(b"INDX") and cab[192:196] == b"TAGX"
            and _entero(cab, 24) == 1 and tabla.startswith(b"INDX"), "cabecera INDX")
    n = _entero(tabla, 24)
    fin = _entero(tabla, 20)
    _exigir(1 <= n <= maximo and tabla[fin:fin + 4] == b"IDXT", "tabla INDX")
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


@dataclass(frozen=True)
class Muestra:
    titulo: str
    autores: tuple[str, ...]
    texto: str
    indice: str
    alternativas: tuple[str | None, ...]


def _texto(nodo):
    return " ".join(" ".join(nodo.itertext()).split())


def _muestra(titulo, autores, paginas, destinos=None):
    """Separar sólo la última página declarada como índice por la guía.

    En estas muestras contiene exclusivamente el título y un enlace por
    capítulo, en orden. Un párrafo con las mismas palabras sigue en el cuerpo.
    """
    indice = ""
    if destinos is not None:
        tabla = paginas[-1]
        paginas = paginas[:-1]
        enlaces = tabla.findall(".//{*}a[@href]")
        _exigir(destinos and [a.get("href") for a in enlaces] == destinos,
                "destinos del índice")
        etiquetas = [_texto(a) for a in enlaces]
        indice = _texto(tabla)
        _exigir(all(etiquetas) and indice == "Table of Contents " + " ".join(etiquetas)
                and tabla.find(".//{*}img") is None, "contenido del índice")
    texto = " ".join(filter(None, map(_texto, paginas)))
    _exigir(titulo and texto, "libro vacío")
    alternativas = tuple(img.get("alt") for p in paginas for img in p.findall(".//{*}img"))
    return Muestra(titulo, tuple(autores), texto, indice, alternativas)


def _xhtml(datos):
    raiz = ET.fromstring(datos.decode("utf-8"))
    cuerpo = raiz.find("{http://www.w3.org/1999/xhtml}body")
    _exigir(cuerpo is not None, "cuerpo XHTML")
    return cuerpo


def _kf8(registros, texto):
    """Hasta ocho páginas con fragmentos consecutivos en el cuerpo del XHTML."""
    cab = registros[0]
    pos = _entero(cab, 192)
    _exigir(2 <= pos < len(registros), "posición FDST")
    fdst = registros[pos]
    n = _entero(cab, 196)
    _exigir(fdst.startswith(b"FDST") and _entero(fdst, 4) == 12
            and 1 <= n <= 8 and n == _entero(fdst, 8)
            and len(fdst) == 12 + n * 8, "tabla FDST")
    fin = 0
    for i in range(n):
        inicio = _entero(fdst, 12 + 8 * i)
        _exigir(inicio == fin, "inicio de flujo FDST")
        fin = _entero(fdst, 16 + 8 * i)
        _exigir(inicio < fin <= len(texto), "fin de flujo FDST")
    _exigir(fin == len(texto), "tamaño FDST")
    html = texto[:_entero(fdst, 16)]
    esqueletos = _indice(registros, _entero(cab, 252), 10, 6, 8)
    pos_frag = _entero(cab, 248)
    fragmentos = _indice(registros, pos_frag, 15, 5, 32)
    _exigir(pos_frag + 2 < len(registros), "posición CNCX")
    referencias = registros[pos_frag + 2]
    _exigir(sum(e[0] for _, e in esqueletos) == len(fragmentos), "número de fragmentos")
    paginas = []
    primeros = []
    cursor = 0
    numero = 0
    for i, (nombre, e) in enumerate(esqueletos):
        primeros.append(numero)
        cantidad, largo = e[0], e[3]
        _exigir(nombre == f"SKEL{i:010d}".encode() and cantidad > 0
                and e == [cantidad, cantidad, cursor, largo, cursor, largo], "esqueleto KF8")
        corte = cursor + largo
        _exigir(cursor < corte <= len(html), "límite de esqueleto KF8")
        cuerpo = re.search(rb'<body\b[^>]*\baid="([0-9A-Z]{1,12})"[^>]*>\s*</body>',
                           html[cursor:corte])
        _exigir(cuerpo is not None, "cuerpo de esqueleto KF8")
        insertar = cursor + cuerpo.end() - len(b"</body>")
        ancla = b"P-//*[@aid='" + cuerpo[1] + b"']"
        fin = corte
        for _ in range(cantidad):
            clave, f = fragmentos[numero]
            _exigir(len(clave) == 10 and clave.isdigit() and int(clave) == insertar + fin - corte
                    and f[1:4] == [i, numero, fin - corte] and f[4] > 0, "fragmento KF8")
            _exigir(referencias.startswith(bytes([128 + len(ancla)]) + ancla, f[0]),
                    "referencia CNCX")
            fin += f[4]
            _exigir(fin <= len(html), "posición KF8")
            numero += 1
        paginas.append(_xhtml(html[cursor:insertar] + html[corte:fin] + html[insertar:corte]))
        cursor = fin
    _exigir(cursor == len(html), "texto KF8 sin asignar")
    guia = _entero(cab, 260)
    if guia == 0xffffffff:
        return paginas, None
    _exigir(_indice(registros, guia, 3, 3, 1) == [(b"toc", [0, primeros[-1], 0])]
            and guia + 2 < len(registros)
            and registros[guia + 2].startswith(b"\x91Table of Contents"), "guía KF8")
    # El perfil admite 32 fragmentos, numerados en base 32 de 0 a V.
    destinos = ["kindle:pos:fid:000" + "0123456789ABCDEFGHIJKLMNOPQRSTUV"[fid]
                + ":off:0000000000" for fid in primeros[:-1]]
    return paginas, destinos


def _autores(cab, exth):
    fin = exth + _entero(cab, exth + 4)
    pos = exth + 12
    autores = []
    for _ in range(_entero(cab, exth + 8)):
        tipo = _entero(cab, pos)
        siguiente = pos + _entero(cab, pos + 4)
        _exigir(pos + 8 <= siguiente <= fin, "tamaño de campo EXTH")
        if tipo == 100:
            autores.append(cab[pos + 8:siguiente].decode("utf-8"))
        pos = siguiente
    _exigir(0 <= fin - pos <= 4 and not any(cab[pos:fin]), "relleno EXTH")
    return autores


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
    cantidad = _entero(cab, 8, 2)
    _exigir(_entero(cab, 0, 2) == 2 and 1 <= cantidad < n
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
    primero = _entero(cab, 80)
    _exigir(cantidad < primero < n, "primer registro auxiliar MOBI")
    referencias = [(200, b"FCIS"), (208, b"FLIS"), (244, b"INDX")]
    if version == 8:
        referencias.extend([(192, b"FDST"), (248, b"INDX"), (252, b"INDX")])
    for campo, marca in referencias:
        pos = _entero(cab, campo)
        _exigir(primero <= pos < n and registros[pos].startswith(marca), "referencia MOBI")
    _exigir(_entero(cab, 244 if version == 6 else 248) == primero, "primer índice MOBI")
    _exigir(_entero(registros[_entero(cab, 200)], 20) == longitud, "longitud FCIS")
    _exigir(registros[-1] == b"\xe9\x8e\r\n", "fin MOBI")
    _exigir(_entero(cab, 240) == 3, "banderas PalmDOC")
    texto = _texto_palmdoc(registros[1:cantidad + 1], longitud)
    autores = _autores(cab, exth)
    if version == 8:
        return _muestra(titulo, autores, *_kf8(registros, texto))

    # El HTML MOBI6 de estas muestras usa filepos sin comillas y saltos mbp.
    posiciones = re.findall(rb' filepos=(\d{10})\b', texto)
    inicio = texto.index(b"<body>") + len(b"<body>")
    salto = b"<mbp:pagebreak/>"
    cortes = [inicio] + [m.end() for m in re.finditer(salto, texto)]
    _exigir(3 <= len(cortes) <= 10 and all(texto.startswith(b"<p ", i) for i in cortes[:-1])
            and list(map(int, posiciones)) == [cortes[-2], *cortes[:-2]]
            and b'<reference type="toc"' in texto[:inicio], "referencias filepos MOBI")
    html = re.sub(rb' filepos=(\d+)', rb' href="\1"', texto.replace(salto, b"<salto/>"))
    cuerpo = ET.fromstring(html.decode("utf-8")).find("body")
    _exigir(cuerpo is not None and not (cuerpo.text or "").strip(), "cuerpo MOBI")
    paginas = [ET.Element("div")]
    for nodo in cuerpo:
        if nodo.tag == "salto" and len(paginas) < len(cortes) - 1:
            _exigir(not (nodo.tail or "").strip(), "salto MOBI")
            paginas.append(ET.Element("div"))
        else:
            paginas[-1].append(nodo)
    return _muestra(titulo, autores, paginas, [f"{i:010d}" for i in cortes[:-2]])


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
        autores = [a.text for a in paquete.findall("{*}metadata/{*}creator")]
        items = paquete.findall("{*}manifest/{*}item")
        recursos = {i.get("id"): i for i in items}
        _exigir(len(recursos) == len(items) and all(i.get("href") in nombres for i in items),
                "manifiesto EPUB")
        paginas = []
        lomos = paquete.findall("{*}spine")
        _exigir(len(lomos) == 1, "orden EPUB")
        orden = lomos[0].findall("{*}itemref")
        _exigir(1 <= len(orden) <= 9, "orden EPUB")
        rutas = []
        for ref in orden:
            item = recursos.get(ref.get("idref"))
            _exigir(item is not None and item.get("media-type") == "application/xhtml+xml",
                    "referencia EPUB")
            paginas.append(_xhtml(z.read(item.get("href"))))
            rutas.append(item.get("href"))
        guia = paquete.findall("{*}guide/{*}reference[@type='toc']")
        destinos = None
        if guia:
            ruta, _, ancla = guia[0].get("href", "").partition("#")
            _exigir(len(guia) == 1 and ruta == rutas[-1] and ancla and len(paginas[-1])
                    and paginas[-1][0].get("id") == ancla, "guía EPUB")
            destinos = []
            for nombre, cuerpo in zip(rutas[:-1], paginas[:-1]):
                if nombre == "titlepage.xhtml" and not _texto(cuerpo):
                    continue
                _exigir(len(cuerpo) and cuerpo[0].get("id"), "ancla EPUB")
                relativo = posixpath.relpath(nombre, posixpath.dirname(ruta) or ".")
                destinos.append(relativo + "#" + cuerpo[0].get("id"))
        return _muestra(titulo, autores, paginas, destinos)


def desglosar_muestra(datos, formato):
    """Devuelve por separado contenido, índice, autores y alternativas de imagen."""
    _exigir(0 < len(datos) <= 1_000_000, "tamaño del libro")
    if formato == "epub":
        return _epub(datos)
    _exigir(formato in ("mobi", "azw3"), "formato desconocido")
    return _mobi(datos, 6 if formato == "mobi" else 8)


def leer_muestra(datos, formato):
    """Devuelve título y texto del cuerpo, incluida la tabla de contenidos."""
    libro = desglosar_muestra(datos, formato)
    return libro.titulo, (libro.texto + " " + libro.indice).rstrip()
