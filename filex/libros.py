"""Lector acotado de EPUB, MOBI6 y KF8 del perfil de Calibre.

Máximo de 64 registros PalmDB en
total, compresión PalmDOC, UTF-8 y un tráiler de tamaño codificado en un byte.
En KF8 admite ocho páginas y 32 fragmentos consecutivos en un bloque INDX.
No certifica libros arbitrarios ni comprueba la presentación visual.
"""
from dataclasses import dataclass
from io import BytesIO
import posixpath
import re
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile
import zlib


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


def _texto_palmdoc(registros, longitud, con_indice=True):
    """Registros de 4096 bytes salvo el último, con un tráiler y solape UTF-8."""
    _exigir(0 < longitud and len(registros) == (longitud + 4095) // 4096,
            "cantidad de registros PalmDOC")
    texto = bytearray()
    pendiente = b""
    for registro in registros:
        _exigir(bool(registro), "registro PalmDOC vacío")
        tam = 0
        if con_indice:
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


@dataclass(frozen=True)
class _NavegacionPandoc:
    """Enlaces con texto, incluido el retorno a la portada."""
    enlaces: list[str]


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
        pandoc = isinstance(destinos, _NavegacionPandoc)
        if pandoc:
            enlaces = [a for a in enlaces if _texto(a)]
            destinos = destinos.enlaces
        _exigir(destinos and [a.get("href") for a in enlaces] == destinos,
                "destinos del índice")
        etiquetas = [_texto(a) for a in enlaces]
        indice = _texto(tabla)
        if pandoc:
            # Pandoc escribe una guía separada con un enlace a la portada.
            # Se compara todo su texto, incluido el título si existe.
            _exigir(etiquetas[-1] == "Title Page" and indice.endswith(" ".join(etiquetas)),
                    "contenido de navegación")
        else:
            _exigir(all(etiquetas) and indice == "Table of Contents " + " ".join(etiquetas),
                    "contenido del índice")
        _exigir(tabla.find(".//{*}img") is None, "imagen en el índice")
    texto = " ".join(filter(None, map(_texto, paginas)))
    _exigir(titulo and texto, "libro vacío")
    alternativas = tuple(img.get("alt") for p in paginas for img in p.findall(".//{*}img"))
    return Muestra(titulo, tuple(autores), texto, indice, alternativas)


def _xml(datos):
    _exigir(b"\0" not in datos and b"<!ENTITY" not in datos, "XML fuera del perfil")
    return ET.fromstring(datos.decode("utf-8"))


def _xhtml(datos):
    raiz = _xml(datos)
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
            and guia + 2 < len(registros), "guía KF8")
    nombre = b"Table of Contents"
    if len(paginas) == 3 and paginas[-1].find("{*}nav[@id='toc']") is not None:
        nav = paginas[-1]
        nombre = (nav.findtext("{*}nav/{*}h1") or "Table of Contents").encode()
        destinos = ["kindle:pos:fid:0000:off:0000000000"]
        enlaces = nav.findall(".//{*}a[@href]")
        if len(enlaces) == 2:
            # El enlace del único capítulo puede apuntar a una sección
            # interior. Verificar el desplazamiento dentro de su fragmento.
            enlace = enlaces[0].get("href")
            m = re.fullmatch(r"kindle:pos:fid:0001:off:([0-9A-V]{10})", enlace)
            _exigir(m and primeros == [0, 1, 2], "enlace KF8")
            desplazamiento = int(m[1], 32)
            inicio = esqueletos[1][1][2] + esqueletos[1][1][3]
            fragmento = html[inicio:inicio + fragmentos[1][1][4]]
            _exigir(fragmento[desplazamiento:].startswith(b"<section ")
                    and _texto(enlaces[0]) in _texto(paginas[1]), "sección KF8")
            destinos.insert(0, enlace)
        _exigir(0 < len(nombre) < 128 and registros[guia+2].startswith(
            bytes([128 + len(nombre)]) + nombre), "título de guía KF8")
        return paginas, _NavegacionPandoc(destinos)
    _exigir(registros[guia + 2].startswith(b"\x91Table of Contents"), "guía KF8")
    # El perfil admite 32 fragmentos, numerados en base 32 de 0 a V.
    destinos = ["kindle:pos:fid:000" + "0123456789ABCDEFGHIJKLMNOPQRSTUV"[fid]
                + ":off:0000000000" for fid in primeros[:-1]]
    return paginas, destinos


def _metadatos(cab, exth):
    fin = exth + _entero(cab, exth + 4)
    pos = exth + 12
    autores = []
    portada = None
    for _ in range(_entero(cab, exth + 8)):
        tipo = _entero(cab, pos)
        siguiente = pos + _entero(cab, pos + 4)
        _exigir(pos + 8 <= siguiente <= fin, "tamaño de campo EXTH")
        if tipo == 100:
            autores.append(cab[pos + 8:siguiente].decode("utf-8"))
        elif tipo == 201:
            _exigir(portada is None and siguiente == pos + 12, "portada EXTH")
            portada = _entero(cab, pos + 8)
        pos = siguiente
    _exigir(0 <= fin - pos <= 4 and not any(cab[pos:fin]), "relleno EXTH")
    return autores, portada


def _imagen(datos, tipo):
    firmas = {"image/png": b"\x89PNG\r\n\x1a\n", "image/jpeg": b"\xff\xd8\xff"}
    _exigir(tipo in firmas and datos.startswith(firmas[tipo]), "tipo de imagen")
    return datos


def _figura(pagina):
    figuras = pagina.findall(".//{*}img")
    _exigir(len(figuras) == 1, "se esperaba una ilustración por capítulo")
    return figuras[0]


def _imagenes_mobi(registros, version, portada, capitulos):
    cab = registros[0]
    inicio = _entero(cab, 108)
    fin = _entero(cab, 192 if version == 8 else 208)  # FDST o FLIS
    _exigir(_entero(cab, 244) < inicio < fin <= len(registros)
            and portada is not None and portada < fin - inicio, "portada MOBI")
    # EXTH 201 cuenta desde cero. recindex y kindle:embed cuentan desde uno.
    cubierta = registros[inicio + portada]
    imagenes = [_imagen(cubierta, "image/png" if cubierta.startswith(b"\x89") else "image/jpeg")]
    for pagina in capitulos:
        figura = _figura(pagina)
        if version == 8:
            ref = re.fullmatch(r"kindle:embed:([0-9A-V]{4})\?mime=(image/png|image/jpeg)",
                               figura.get("src", ""))
            _exigir(ref is not None, "referencia de imagen KF8")
            numero, tipo = int(ref[1], 32), ref[2]
        else:
            ref = figura.get("recindex", "")
            _exigir(re.fullmatch(r"[0-9]{5}", ref), "recindex MOBI")
            numero, tipo = int(ref), "image/jpeg"
        _exigir(1 <= numero <= fin - inicio, "registro de imagen MOBI")
        imagenes.append(_imagen(registros[inicio + numero - 1], tipo))
    return tuple(imagenes)


class LibroDanado(ValueError):
    """El directorio apunta a registros imposibles o al formato incorrecto."""


def _mobi(datos, version, con_imagenes):
    _exigir(datos[60:68] == b"BOOKMOBI", "tipo PalmDB")
    n = _entero(datos, 76, 2)
    _exigir(4 <= n <= 64, "número de registros")
    limites = [_entero(datos, 78 + i * 8) for i in range(n)] + [len(datos)]
    if limites[0] < 78 + n * 8 or any(a >= b for a, b in zip(limites, limites[1:])):
        raise LibroDanado("directorio PalmDB")
    registros = [datos[a:b] for a, b in zip(limites, limites[1:])]
    cab = registros[0]
    _exigir(_entero(cab, 12, 2) == 0, "cifrado no admitido")
    cantidad = _entero(cab, 8, 2)
    _exigir(_entero(cab, 0, 2) == 2 and 1 <= cantidad < n
            and _entero(cab, 10, 2) == 4096, "perfil PalmDOC")
    if len(cab) < 40 or cab[16:20] != b"MOBI" or (
            version == 8 and _entero(cab, 36) == 6):
        raise LibroDanado("versión o codificación MOBI")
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
    con_indice = _entero(cab, 244) != 0xffffffff
    referencias = [(200, b"FCIS"), (208, b"FLIS")]
    if con_indice:
        referencias.append((244, b"INDX"))
    if version == 8:
        referencias.extend([(192, b"FDST"), (248, b"INDX"), (252, b"INDX")])
    for campo, marca in referencias:
        pos = _entero(cab, campo)
        _exigir(primero <= pos < n and registros[pos].startswith(marca), "referencia MOBI")
    if version == 8 or con_indice:
        _exigir(_entero(cab, 244 if version == 6 else 248) == primero, "primer índice MOBI")
    _exigir(_entero(registros[_entero(cab, 200)], 20) == longitud, "longitud FCIS")
    if b"\xe9\x8e\r\n".startswith(registros[-1]) and len(registros[-1]) < 4:
        raise LibroDanado("fin MOBI truncado")
    _exigir(registros[-1] == b"\xe9\x8e\r\n", "fin MOBI")
    _exigir(_entero(cab, 240) == (3 if con_indice else 1), "banderas PalmDOC")
    texto = _texto_palmdoc(registros[1:cantidad + 1], longitud, con_indice)
    autores, portada = _metadatos(cab, exth)
    paginas, destinos = _kf8(registros, texto) if version == 8 else _html_mobi6(texto)
    muestra = _muestra(titulo, autores, paginas, destinos)
    if not con_imagenes:
        return muestra
    capitulos = paginas[:-1] if destinos is not None else paginas
    return muestra, _imagenes_mobi(registros, version, portada, capitulos)


def _html_mobi6(texto):
    # El HTML MOBI6 de estas muestras usa filepos sin comillas y saltos mbp.
    posiciones = re.findall(rb' filepos=(\d{10})\b', texto)
    inicio = texto.index(b"<body>") + len(b"<body>")
    salto = b"<mbp:pagebreak/>"
    cortes = [inicio] + [m.end() for m in re.finditer(salto, texto)]
    pandoc = b">Title Page</" in texto[cortes[-2]:] if len(cortes) >= 3 else False
    if len(cortes) == 2 and not posiciones and texto.startswith(b"<html><head></head><body>"):
        return [_xml(texto.replace(salto, b"")).find("body")], None
    destinos = cortes[:-2]
    if pandoc:
        _exigir(len(cortes) == 4, "páginas MOBI")
        # MOBI6 mueve la portada vacía detrás del capítulo con título.
        # Una cubierta con título es la primera página. Si falta el título,
        # Calibre deja una página vacía al principio o antes del índice.
        cubierta = texto[inicio:cortes[1]]
        titulo = re.search(rb'<reference type="toc" title="([^"]+)"', texto[:inicio])
        _exigir(titulo is not None, "título de guía MOBI")
        visible = re.sub(rb"<[^>]*>", b"", cubierta).strip()
        portada = inicio if not visible or visible == titulo[1] else cortes[1]
        destinos = [portada]
        if len(posiciones) == 3:
            destinos.insert(0, cortes[1] if portada == inicio else inicio)
    else:
        _exigir(all(texto.startswith(b"<p ", i) for i in cortes[:-1]), "páginas MOBI")
    _exigir(3 <= len(cortes) <= 10 and list(map(int, posiciones)) == [cortes[-2], *destinos]
            and b'<reference type="toc"' in texto[:inicio], "referencias filepos MOBI")
    html = re.sub(rb' filepos=(\d+)', rb' href="\1"', texto.replace(salto, b"<salto/>"))
    cuerpo = _xml(html).find("body")
    _exigir(cuerpo is not None and not (cuerpo.text or "").strip(), "cuerpo MOBI")
    paginas = [ET.Element("div")]
    for nodo in cuerpo:
        if nodo.tag == "salto" and len(paginas) < len(cortes) - 1:
            _exigir(not (nodo.tail or "").strip(), "salto MOBI")
            paginas.append(ET.Element("div"))
        else:
            paginas[-1].append(nodo)
    enlaces = [f"{i:010d}" for i in destinos]
    return paginas, _NavegacionPandoc(enlaces) if pandoc else enlaces


def _imagenes_epub(z, paquete, recursos, rutas, capitulos):
    metas = paquete.findall("{*}metadata/{*}meta[@name='cover']")
    _exigir(len(metas) == 1 and metas[0].get("content") in recursos, "portada EPUB")
    portada = recursos[metas[0].get("content")].get("href")
    declarados = {i.get("href"): i.get("media-type") for i in recursos.values()}
    _exigir(len(declarados) == len(recursos), "rutas EPUB duplicadas")
    imagenes = [_imagen(z.read(portada), declarados[portada])]
    if rutas[0] == "titlepage.xhtml":
        guia = paquete.findall("{*}guide/{*}reference[@type='cover']")
        _exigir(len(guia) == 1 and guia[0].get("href") == rutas[0], "guía de portada EPUB")
        svg = capitulos[0].findall(".//{*}image")
        _exigir(len(svg) == 1 and svg[0].get("{http://www.w3.org/1999/xlink}href") == portada,
                "portada SVG")
        capitulos, rutas = capitulos[1:], rutas[1:]
    for ruta, pagina in zip(rutas, capitulos, strict=True):
        src = _figura(pagina).get("src", "")
        nombre = posixpath.normpath(posixpath.join(posixpath.dirname(ruta), src))
        _exigir(nombre in declarados and not nombre.startswith(("/", "../")), "imagen EPUB")
        imagenes.append(_imagen(z.read(nombre), declarados[nombre]))
    return tuple(imagenes)


def _epub(datos, con_imagenes):
    with ZipFile(BytesIO(datos)) as z:
        nombres = z.namelist()
        _exigir(0 < len(nombres) <= 32 and len(set(nombres)) == len(nombres)
                and all(i.compress_type in (ZIP_STORED, ZIP_DEFLATED)
                        and not i.flag_bits & 1 for i in z.infolist())
                and sum(i.file_size for i in z.infolist()) <= 2_000_000, "límites ZIP")
        _exigir(nombres[0] == "mimetype" and z.read("mimetype") == b"application/epub+zip"
                and "META-INF/encryption.xml" not in nombres, "perfil EPUB")
        contenedor = _xml(z.read("META-INF/container.xml"))
        opf = contenedor.findall(".//{*}rootfile")
        _exigir(len(opf) == 1 and opf[0].get("full-path") in
                ("content.opf", "EPUB/content.opf"), "paquete EPUB")
        prefijo = "EPUB/" if opf[0].get("full-path") == "EPUB/content.opf" else ""
        paquete = _xml(z.read(prefijo + "content.opf"))
        titulo = paquete.findtext("{*}metadata/{*}title")
        autores = [a.text for a in paquete.findall("{*}metadata/{*}creator")]
        items = paquete.findall("{*}manifest/{*}item")
        recursos = {i.get("id"): i for i in items}
        _exigir(len(recursos) == len(items) and all(i.get("href") and
                prefijo + i.get("href") in nombres for i in items),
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
            paginas.append(_xhtml(z.read(prefijo + item.get("href"))))
            rutas.append(item.get("href"))
        guia = paquete.findall("{*}guide/{*}reference[@type='toc']")
        destinos = None
        if prefijo:
            _exigir(not con_imagenes and rutas == ["text/title_page.xhtml", "text/ch001.xhtml"]
                    and len(guia) == 1 and guia[0].get("href") == "nav.xhtml"
                    and "nav" in recursos and recursos["nav"].get("properties") == "nav"
                    and recursos["nav"].get("href") == "nav.xhtml", "perfil Pandoc")
            nav = _xhtml(z.read(prefijo + "nav.xhtml"))
            enlaces = nav.findall(".//{*}a[@href]")
            _exigir(2 <= len(enlaces) <= 3 and enlaces[-1].get("href") == rutas[0]
                    and _texto(enlaces[-1]) == "Title Page", "portada Pandoc")
            for enlace in enlaces[:-1]:
                ruta, _, ancla = enlace.get("href").partition("#")
                _exigir(ruta == rutas[1] and ancla and
                        sum(n.get("id") == ancla for n in paginas[1].iter()) == 1,
                        "ancla Pandoc")
            destinos = _NavegacionPandoc([a.get("href") for a in enlaces if _texto(a)])
            paginas.append(nav)
            titulo = titulo or "Unknown"
            autores = autores or ["Unknown"]
        elif guia:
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
        muestra = _muestra(titulo, autores, paginas, destinos)
        if not con_imagenes:
            return muestra
        if guia:
            rutas, paginas = rutas[:-1], paginas[:-1]
        return muestra, _imagenes_epub(z, paquete, recursos, rutas, paginas)


def desglosar_muestra(datos, formato, *, con_imagenes=False):
    """Lee texto y metadatos. Con imágenes devuelve (muestra, imágenes).

    En el perfil ilustrado de R9 se exige una portada y una figura por capítulo.
    Devuelve los bytes vinculados en ese orden, sin decodificar píxeles.
    """
    _exigir(0 < len(datos) <= 1_000_000, "tamaño del libro")
    if formato == "epub":
        return _epub(datos, con_imagenes)
    _exigir(formato in ("mobi", "azw3"), "formato desconocido")
    return _mobi(datos, 6 if formato == "mobi" else 8, con_imagenes)


def _leer(ruta, formato):
    with open(ruta, "rb") as archivo:
        datos = archivo.read(1_000_001)
    return desglosar_muestra(datos, formato)


def cotejar(salida, destino, entrada, origen, sal):
    """La falta de un lector compatible no demuestra una pérdida."""
    sal["texto_conservado"] = None
    try:
        try:
            obtenido = _leer(salida, destino)
        except LibroDanado:
            sal.update(categoria="ilegible", error="estructura PalmDB incompatible o truncada")
            return
        sal.update(categoria="documento", contenido_vacio=False)
        if not entrada:
            return
        esperado = _leer(entrada, origen)
    except (OSError, ValueError, LookupError, BadZipFile, NotImplementedError,
            ET.ParseError, zlib.error, EOFError, OverflowError):
        return
    campos = ("titulo", "autores", "texto", "alternativas")
    if esperado.indice:
        campos += ("indice",)
    cambios = [c for c in campos if getattr(esperado, c) != getattr(obtenido, c)]
    if cambios:
        sal.update(texto_conservado=False, diferencias_libro=cambios)
    elif not esperado.alternativas:
        # En libros ilustrados el cotejo textual no prueba la fidelidad visual.
        sal["texto_conservado"] = True
