"""Contrastes de laboratorio para --auditar en matriz_rutas.py.

El texto compara marcadores del cuerpo con las recetas de certificación.
Las imágenes contrastan el último ráster intermedio o una lectura del PDF
a 150 ppp. Los ICO se decodifican independientemente en DIB32. No acreditan
los saltos anteriores, tipografía, tiempos, audio ni legibilidad del texto.
Sólo para las muestras locales que prepara el propio script.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import posixpath
import os
import re
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile

from filex.nucleo import FileX
from scripts import validar_ico
from filex.libros import _entero, _palmdoc, _texto_palmdoc


class _Texto(HTMLParser):
    def __init__(self):
        super().__init__()
        self.partes = []
        self.oculto = False

    def handle_starttag(self, tag, attrs):
        if tag in ("head", "style", "script"):
            self.oculto = True

    def handle_endtag(self, tag):
        if tag in ("head", "style", "script"):
            self.oculto = False

    def handle_data(self, data):
        if not self.oculto:
            self.partes.append(data)


def _html(datos):
    lector = _Texto()
    lector.feed(datos.decode("utf-8-sig"))
    lector.close()
    return " ".join(lector.partes)


def _palm(datos, version):
    """Texto PalmDOC, también sin índice de navegación. No valida los enlaces KF8."""
    n = _entero(datos, 76, 2)
    if datos[60:68] != b"BOOKMOBI" or not 4 <= n <= 64:
        raise ValueError("tipo o cantidad PalmDB")
    limites = [_entero(datos, 78 + 8*i) for i in range(n)] + [len(datos)]
    if limites[0] < 78 + 8*n or any(a >= b for a, b in zip(limites, limites[1:])):
        raise ValueError("directorio PalmDB")
    cab = datos[limites[0]:limites[1]]
    cantidad = _entero(cab, 8, 2)
    longitud = _entero(cab, 4)
    if (not 0 < cantidad < n or not 0 < longitud <= 4096 * cantidad
            or cab[16:20] != b"MOBI" or _entero(cab, 36) != version
            or _entero(cab, 28) != 65001 or _entero(cab, 12, 2)
            or _entero(cab, 0, 2) != 2 or _entero(cab, 10, 2) != 4096):
        raise ValueError("perfil MOBI")
    registros = [datos[limites[i]:limites[i+1]] for i in range(1, cantidad + 1)]
    banderas = _entero(cab, 240)
    if banderas == 3:
        texto = _texto_palmdoc(registros, longitud)
    elif banderas == 1 and cantidad == (longitud + 4095) // 4096:
        # Muestras ASCII sin tráiler de índice ni solape UTF-8.
        if any(r[-1] for r in registros):
            raise ValueError("solape PalmDOC no admitido")
        texto = b"".join(_palmdoc(r[:-1], min(4096, longitud - 4096*i))
                         for i, r in enumerate(registros))
    else:
        raise ValueError("banderas PalmDOC")
    if version == 8:
        pos = _entero(cab, 192)
        if not cantidad < pos < n:
            raise ValueError("posición FDST")
        fdst = datos[limites[pos]:limites[pos+1]]
        fin = _entero(fdst, 16)
        if fdst[:4] != b"FDST" or not 0 < fin <= len(texto):
            raise ValueError("flujo HTML")
        texto = texto[:fin]
    return _html(texto)


def _xml(z, parte):
    return ET.fromstring(z.read(parte))


def _epub(z):
    opf = _xml(z, "META-INF/container.xml").find(".//{*}rootfile").attrib["full-path"]
    paquete = _xml(z, opf)
    items = {i.attrib["id"]: i.attrib["href"] for i in paquete.findall("{*}manifest/{*}item")}
    for ref in paquete.findall("{*}spine/{*}itemref"):
        ruta = posixpath.join(posixpath.dirname(opf), items[ref.attrib["idref"]])
        yield _html(z.read(posixpath.normpath(ruta)))


def _documento(ruta):
    ext = ruta.suffix
    if ext in (".mobi", ".azw3"):
        return _palm(ruta.read_bytes(), 8 if ext == ".azw3" else 6)
    if ext == ".html":
        return _html(ruta.read_bytes())
    if ext in (".txt", ".md", ".tex", ".rtf"):
        valor = ruta.read_text(encoding="utf-8-sig")
        if ext == ".rtf":
            valor = re.sub(r"\\[A-Za-z]+-?\d*|[{}]", " ", valor)
        if ext == ".tex":
            valor = valor.split(r"\begin{document}")[-1]
        return valor
    with ZipFile(ruta) as z:
        if ext == ".epub":
            return " ".join(_epub(z))
        if ext == ".pptx":
            partes = sorted((p for p in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", p)),
                            key=lambda p: int(re.search(r"\d+", p)[0]))
            return " ".join(t.text or "" for p in partes for t in _xml(z, p).iterfind(".//{*}t"))
        if ext == ".docx":
            return " ".join(t.text or "" for t in _xml(z, "word/document.xml").iterfind(".//{*}t"))
        if ext in (".odt", ".odp"):
            return " ".join(_xml(z, "content.xml").find("{*}body").itertext())
    raise ValueError("documento fuera del perfil")


def marcadores(origen, texto):
    """Secuencias de palabras completas, sin confundir 2026 con 20260."""
    if origen in ("csv", "xlsx"):
        esperadas = ["1 FileX 2026", "2 Prueba 15"]
    else:
        esperadas = ["FileX 2026"]
        if origen != "tex":
            esperadas.append("Texto de prueba")
    palabras = " " + " ".join(re.findall(r"\w+", texto)) + " "
    faltan = []
    for frase in esperadas:
        pos = palabras.find(" " + frase + " ")
        if pos < 0:
            faltan.append(frase)
        else:
            palabras = palabras[pos + len(frase) + 1:]
    return dict(prueba="marcadores en orden", esperadas=esperadas, faltan=faltan,
                coincide=not faltan)


def _ejecutar(*args):
    return subprocess.check_output(args, timeout=90, stdin=subprocess.DEVNULL)


def _rasterizar(gs, pdf, carpeta):
    salida = carpeta / "pagina-%04d.png"
    _ejecutar(gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=png16m",
              "-r150", f"-sOutputFile={salida}", str(pdf))
    paginas = sorted(carpeta.glob("pagina-*.png"))
    if not paginas:
        raise ValueError("PDF sin páginas")
    return paginas


def _miniaturas(magick, rutas, *, normalizar=False):
    """Forzar lienzos completos antes de reducir, incluidos GIF y WebP optimizados."""
    opciones = ["-coalesce"] if rutas[0].suffix in (".gif", ".webp") else []
    # En PNG sRGB frente a JPEG gris, igualar espacio, alfa y filtro antes
    # de reducir. Los valores predeterminados dependen del tipo de imagen.
    filtro = ["-alpha", "off", "-colorspace", "sRGB", "-filter", "Lanczos"] if normalizar else []
    bruto = _ejecutar(magick, "-limit", "thread", "2", *map(str, rutas), *opciones,
                      "-background", "white", "-alpha", "remove", *filtro, "-resize", "96x96!",
                      "-depth", "8", "rgb:-")
    tam = 96 * 96 * 3
    if not bruto or len(bruto) % tam:
        raise ValueError("lectura RGB incompleta")
    return [bruto[i:i+tam] for i in range(0, len(bruto), tam)]


def _distancia(a, b):
    # Una página blanca no debe pasar por buena aunque la tinta ocupe muy poco.
    error = sum(abs(x-y) for x, y in zip(a, b, strict=True))
    return error / max(1, len(a) * 255 - sum(a))


def comparar(antes, despues, *, primera=False, jpg_video=False):
    """Diferencia RGB respecto de la tinta del original, con tolerancia a compresión."""
    if not antes or not despues or not all(antes) or not all(despues):
        raise ValueError("secuencia vacía")
    comparadas = antes[:1] if primera else antes[-1:] if jpg_video else antes
    errores = [_distancia(a, b) for a, b in zip(comparadas, despues)]
    # Un JPEG de una animación sólo representa una imagen. Registrar qué cuadro
    # se le parece más sin dar por preservada la secuencia.
    r = dict(prueba="miniaturas RGB 96x96", originales=len(antes), finales=len(despues),
             error_relativo_max=round(max(errores), 6), tolerancia=0.12,
             coincide=len(comparadas) == len(despues) and max(errores) <= 0.12)
    if primera or jpg_video:
        distancias = [_distancia(a, despues[0]) for a in antes]
        pos = distancias.index(min(distancias))
        r.update(mas_proxima=pos+1, distancias=[round(d, 6) for d in distancias])
        r["coincide"] &= pos == (0 if primera else len(antes)-1) and distancias.count(min(distancias)) == 1
    if not primera and not jpg_video and len(antes) > 1:
        # El promedio por sí solo no distingue una permuta de cuadros parecidos.
        r["mas_proximas"] = [min(range(len(antes)), key=lambda i: _distancia(antes[i][::13], b[::13])) + 1
                             for b in despues]
        r["coincide"] &= r["mas_proximas"] == list(range(1, len(antes)+1))
    return r


def _leer_raster(origen, salida):
    """Para salidas de Writer o Impress sin PDF o ráster de referencia."""
    exe = shutil.which("tesseract")
    if not exe and os.name == "nt" and os.environ.get("ProgramFiles"):
        exe = Path(os.environ["ProgramFiles"]) / "Tesseract-OCR" / "tesseract.exe"
    if not exe or not Path(exe).is_file():
        raise ValueError("sin imagen de referencia y sin Tesseract")
    texto = _ejecutar(str(exe), str(salida), "stdout", "-l", "eng", "--psm", "11")
    detalle = marcadores(origen, texto.decode("utf-8"))
    detalle["prueba"] = "marcadores por OCR"
    return detalle


def auditar(origen, salida, intermedios, magick, gs, p1, *, sin_ocr=False):
    ext = salida.suffix
    if ext == ".ico":
        datos = salida.read_bytes()
        referencia = validar_ico.referencia(magick, intermedios[-1])
        try:
            detalle = validar_ico.cotejar(datos, *referencia)
        except ValueError as exc:
            return dict(prueba="DIB32 y RGBA", coincide=False, motivo=str(exc))
        return dict(prueba="DIB32 y RGBA", coincide=True, **detalle)
    if ext not in (".jpg", ".png", ".avif", ".webp", ".gif", ".tif", ".bmp", ".pdf"):
        return marcadores(origen, _documento(salida))
    if not intermedios:
        if sin_ocr:
            return dict(prueba="sin ráster de referencia", coincide=None)
        return _leer_raster(origen, salida)
    with tempfile.TemporaryDirectory() as tmp:
        carpeta = Path(tmp)
        referencia = intermedios[-1]
        if p1:
            referencia = next(p for p in intermedios if p.suffix == ".pdf")
        fuente = _rasterizar(gs, referencia, carpeta) if referencia.suffix == ".pdf" else [referencia]
        final = _rasterizar(gs, salida, carpeta) if ext == ".pdf" else [salida]
        jpg_video = referencia.suffix == ".gif" and ext == ".jpg"
        normalizar = ext == ".jpg" and referencia.suffix == ".png"
        datos = comparar(_miniaturas(magick, fuente, normalizar=normalizar),
                         _miniaturas(magick, final, normalizar=normalizar),
                         primera=p1, jpg_video=jpg_video)
        datos.update(referencia=referencia.suffix, primera_pagina=p1, jpg_video=jpg_video)
        if normalizar:
            datos["normalizacion"] = "sRGB y Lanczos"
        if normalizar and not sin_ocr:
            # Un OCR positivo no anula la diferencia medida en el ráster.
            try:
                datos["texto"] = _leer_raster(origen, salida)
            except (OSError, ValueError, subprocess.SubprocessError):
                datos["texto"] = None
        return datos


class Auditar(FileX):
    """Guardar sólo los testigos necesarios antes de que se limpien los saltos."""

    sin_ocr = False

    def _png_oficina(self, arista, entrada, salida, timeout, temporales):
        """Cross-check a direct office raster against a second export of its input."""
        texto = marcadores(self.origen, _documento(Path(entrada)))
        if not texto["coincide"]:
            texto["referencia"] = arista.origen
            return texto

        sin_ref = {"prueba": "sin ráster de referencia", "coincide": None}
        pdf = next((a for a in self.grafo.aristas if a.motor == arista.motor
                    and a.origen == arista.origen and a.destino == "pdf"), None)
        if pdf is None or not all(m in self.motores and self.motores[m].disponible
                                  for m in ("ghostscript", "imagemagick")):
            return sin_ref
        # Share the transaction's temporary directories, never publish the PDF.
        # Calling FileX directly prevents recursion into the audit hook.
        try:
            ref = super()._un_salto(pdf, entrada, str(salida.with_suffix(".pdf")), {},
                                    ultimo=False, timeout=timeout, temporales=temporales)
            if ref.rc != 0 or ref.veredicto not in ("ok", "ok_parcial"):
                return sin_ref
            with tempfile.TemporaryDirectory() as tmp:
                paginas = _rasterizar(self.motores["ghostscript"].binario, Path(ref.ruta), Path(tmp))
                magick = self.motores["imagemagick"].binario
                antes = _miniaturas(magick, paginas, normalizar=True)
                if not antes or any(not p or min(p) == 255 for p in antes):
                    return sin_ref
        except (OSError, ValueError, subprocess.SubprocessError):
            return sin_ref
        datos = comparar(antes, _miniaturas(magick, [salida], normalizar=True))
        datos.update(referencia=f"{arista.origen}>pdf>png", texto=texto,
                     veredicto_pdf=ref.veredicto)
        return datos

    def _un_salto(self, arista, entrada, *args, **kwargs):
        if arista.origen in ("pdf", "gif", "png", "tif"):
            self.intermedios.append(Path(entrada))
        salto = super()._un_salto(arista, entrada, *args, **kwargs)
        self.p1 |= any(h["regla"] == "P1" and h["severidad"] == "aviso" for h in salto.hallazgos)
        if kwargs["ultimo"] and salto.rc == 0 and salto.veredicto != "fallo":
            try:
                if (self.sin_ocr and not self.intermedios and arista.motor == "doc_libreoffice"
                        and arista.origen in ("docx", "pptx") and arista.destino == "png"):
                    self.detalle = self._png_oficina(arista, entrada, Path(salto.ruta),
                                                    kwargs["timeout"], kwargs["temporales"])
                else:
                    self.detalle = auditar(self.origen, Path(salto.ruta), self.intermedios,
                                           self.motores["imagemagick"].binario,
                                           self.motores["ghostscript"].binario, self.p1,
                                           sin_ocr=self.sin_ocr)
            except (ValueError, OSError, subprocess.SubprocessError, ET.ParseError,
                    BadZipFile, KeyError, AttributeError, IndexError, StopIteration) as exc:
                self.detalle = dict(error=type(exc).__name__,
                                    motivo=str(exc) if isinstance(exc, ValueError) else "sin lectura")
        return salto

    def medir(self, ejecutar, fila, base, muestras):
        self.intermedios = []
        self.origen = fila["origen"]
        self.p1 = False
        self.detalle = None
        resultado = ejecutar(self, fila, base, muestras)
        if resultado["estado"] == "ejecutada":
            detalle = self.detalle or {"error": "sin contraste"}
            if "error" in detalle:
                estado = "error"
            elif detalle["coincide"] is None:
                estado = "sin_referencia"
            elif not detalle["coincide"]:
                estado = "diferencia"
            elif detalle.get("jpg_video"):
                estado = "cuadro_unico"
            elif detalle.get("primera_pagina") and detalle["originales"] == 1:
                estado = "pagina_unica"
            else:
                estado = "coincide"
            resultado.update(contenido=estado, auditoria=detalle)
        return resultado
