"""Muestras R6 y CER por página. Ejecutar fuera del intervalo cronometrado."""
from dataclasses import dataclass, field
from itertools import zip_longest
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unicodedata

from bench.scripts.ocr_eval import METRICA_CANONICA, lev, norm_acentos
from filex import ocr_pdf


@dataclass(frozen=True)
class Documento:
    ruta: Path
    referencia: tuple[str, ...] = field(repr=False)
    nativas: tuple[int, ...]
    tipo: str


def _lineas(n):
    return (f"Ficha {100 + n}", "El niño llevó café al jardín.", "The library opens at nine.")


def _pdf(paginas):
    """PDF sin fechas ni identificadores aleatorios. Cada hoja mide 288 × 108 pt."""
    objetos = [b"<< /Type /Catalog /Pages 2 0 R >>", b"",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"]
    hijos = []

    def flujo(datos, atributos=b""):
        objetos.append(b"<< /Length %d " % len(datos) + atributos
                       + b" >>\nstream\n" + datos + b"\nendstream")
        return len(objetos)

    for lineas, jpeg in paginas:
        contenido = b""
        recursos = b"/Font << /F 3 0 R >>"
        if jpeg:
            imagen = flujo(jpeg, b"/Type /XObject /Subtype /Image /Width 800 /Height 300 "
                           b"/ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /DCTDecode")
            recursos += b" /XObject << /Im %d 0 R >>" % imagen
            contenido += b"q 288 0 0 108 0 0 cm /Im Do Q\n"
        for y, linea in zip((78, 49, 20), lineas):
            if linea:
                dato = linea.encode("cp1252").hex()
                contenido += f"BT /F 17 Tf 18 {y} Td <{dato}> Tj ET\n".encode()
        pagina = flujo(contenido)
        objetos.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 288 108] "
                       b"/Resources << %s >> /Contents %d 0 R >>" % (recursos, pagina))
        hijos.append(b"%d 0 R" % len(objetos))
    objetos[1] = b"<< /Type /Pages /Count %d /Kids [%s] >>" % (len(hijos), b" ".join(hijos))
    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    indice = bytearray(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objetos) + 1))
    for i, obj in enumerate(objetos, 1):
        indice.extend(b"%010d 00000 n \n" % len(pdf))
        pdf.extend(b"%d 0 obj\n" % i + obj + b"\nendobj\n")
    inicio = len(pdf)
    pdf.extend(indice)
    pdf.extend(b"trailer\n<< /Root 1 0 R /Size %d >>\nstartxref\n%d\n%%%%EOF\n"
               % (len(objetos) + 1, inicio))
    return bytes(pdf)


def _dibujar(carpeta, lineas, png):
    gs = ocr_pdf._ghostscript()
    if not gs:
        raise RuntimeError("Se necesita Ghostscript para generar las imágenes R6")
    (carpeta / "texto.pdf").write_bytes(_pdf((fila, None) for fila in lineas))
    dispositivo = "pnggray" if png else "jpeggray"
    subprocess.run([gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dPDFSTOPONERROR",
                    "-dTextAlphaBits=4", "-r200", "-dJPEGQ=92", f"-sDEVICE={dispositivo}",
                    "-sOutputFile=imagen-%03d", "-f", "texto.pdf"],
                   cwd=carpeta, check=True, capture_output=True, timeout=120)
    return [(carpeta / f"imagen-{i:03d}").read_bytes() for i in range(1, len(lineas) + 1)]


def _chino(carpeta, texto):
    fuente = Path(os.environ.get("FILEX_R6_FUENTE", "C:/Windows/Fonts/msyh.ttc"))
    magick = shutil.which("magick")
    if not magick or not fuente.is_file():
        raise RuntimeError("La muestra china requiere ImageMagick y una fuente CJK en FILEX_R6_FUENTE")
    subprocess.run([magick, "-size", "800x180", "xc:white", "-font", fuente.resolve().as_posix(),
                    "-pointsize", "48", "-gravity", "center", "-annotate", "0", texto,
                    "-colorspace", "Gray", "-strip", "chino.png"],
                   cwd=carpeta, check=True, capture_output=True, timeout=30)
    return (carpeta / "chino.png").read_bytes()


def crear(carpeta: Path, tipo: str, paginas: int = 1) -> Documento:
    """Genera una entrada nueva. Mixto de una hoja conserva solo el folio como texto."""
    imagen = tipo in ("png", "jpeg", "chino")
    if not imagen and tipo not in ("nativo", "escaneado", "mixto"):
        raise ValueError("tipo de muestra OCR desconocido")
    if type(paginas) is not int or not 1 <= paginas <= ocr_pdf.MAX_PAGINAS or imagen and paginas != 1:
        raise ValueError("número de páginas no válido")
    extension = {"png": "png", "jpeg": "jpg", "chino": "png"}.get(tipo, "pdf")
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"{tipo}-{paginas}.{extension}"
    numeros = range(1, paginas + 1)
    nativas = tuple(n for n in numeros if tipo == "nativo" or
                    (tipo == "mixto" and paginas > 1 and n % 2))
    referencia = tuple("\n".join(_lineas(n)) for n in numeros)
    with tempfile.TemporaryDirectory() as tmp:
        if tipo == "chino":
            referencia = ("春天到了花园里的花开了",)
            datos = _chino(Path(tmp), referencia[0])
        else:
            parcial = tipo == "mixto" and paginas == 1
            escaneos = [("", *_lineas(n)[1:]) if parcial else _lineas(n)
                        for n in numeros if n not in nativas]
            fotos = _dibujar(Path(tmp), escaneos, tipo == "png") if escaneos else []
            if imagen:
                datos = fotos[0]
            else:
                cola = iter(fotos)
                datos = _pdf((_lineas(n), None) if n in nativas else
                             (_lineas(n)[:1] if parcial else (), next(cola)) for n in numeros)
    with ruta.open("xb") as archivo:
        archivo.write(datos)
    return Documento(ruta, referencia, nativas, tipo)


def _sin_espacios(texto):
    return "".join(unicodedata.normalize("NFC", texto).split())


def _cadenas(valor):
    if isinstance(valor, str):
        yield _sin_espacios(valor).casefold()
    elif isinstance(valor, dict):
        for clave, dato in valor.items():
            if clave in ("texto", "transcripcion", "referencia") and dato:
                raise ValueError("Campo de transcripción en metadatos")
            yield from _cadenas(dato)
    elif isinstance(valor, (list, tuple)):
        for dato in valor:
            yield from _cadenas(dato)


def calidad(documento: Documento, salida: Path, info: dict) -> dict:
    """Suma distancias por página y penaliza páginas ausentes o añadidas."""
    bloques = salida.read_text(encoding="utf-8").split("\n\f\n")
    filas = info["paginas"]
    referencia = documento.referencia
    campos = set(_cadenas(info))
    registro = "\n".join(campos)
    for pagina in (*referencia, *bloques):
        for linea in pagina.splitlines():
            fragmento = _sin_espacios(linea).casefold()
            if fragmento and (fragmento in campos or len(fragmento) >= 5 and fragmento in registro):
                raise ValueError("Los metadatos contienen texto de la transcripción")
    chino = documento.tipo == "chino"
    normalizar = _sin_espacios if chino else norm_acentos
    caracteres = sum(len(normalizar(p)) for p in referencia)
    errores = sum(lev(normalizar(a), normalizar(b))
                  for a, b in zip_longest(referencia, bloques, fillvalue=""))
    validas = len(filas) == len(bloques) == len(referencia) and all(p.strip() for p in bloques)
    orden = validas and all(f["pagina"] == i for i, f in enumerate(filas, 1))
    if not chino:
        orden = orden and all(re.findall(r"\d+", p) == [str(100 + i)]
                              for i, p in enumerate(bloques, 1))
    parcial = documento.tipo == "mixto" and len(referencia) == 1
    origen = validas and all(
        fila["origen"] == ("nativo" if i in documento.nativas else "ocr")
        or (parcial and fila["origen"] == "mixto") for i, fila in enumerate(filas, 1))
    return dict(metrica="nfc_sin_espacios" if chino else METRICA_CANONICA,
                cer=errores / caracteres, errores=errores, caracteres_ref=caracteres,
                paginas_validas=validas, orden_valido=orden, origen_valido=origen)
