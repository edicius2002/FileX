"""Admisión, lectura de texto y rasterización selectiva de PDF para OCR."""
from dataclasses import dataclass
import os
from pathlib import Path
import re
import shutil

from . import invocacion, sidecar, verificador


MAX_PAGINAS = 100
MAX_MPX = 50
MAX_LADO = 32768
MAX_MPX_LOTE = 500
MAX_TEXTO = 16 * 1024 * 1024


@dataclass(frozen=True)
class Pagina:
    numero: int
    imagen: Path | None
    nativo: str = ""


def _validar_intervalo(primera: int, ultima: int):
    if (type(primera) is not int or type(ultima) is not int
            or not 1 <= primera <= ultima <= 2**31 - 1 or ultima - primera >= MAX_PAGINAS):
        raise ValueError(f"--paginas requiere un intervalo ascendente de hasta {MAX_PAGINAS} páginas")


def intervalo(paginas: str) -> tuple[int, int]:
    """Convierte N o N-M en los dos límites inclusivos de Ghostscript."""
    patron = r"[1-9][0-9]{0,9}(-[1-9][0-9]{0,9})?"
    if not isinstance(paginas, str) or not re.fullmatch(patron, paginas):
        raise ValueError("--paginas admite una página o un intervalo positivo como 2-4")
    inicio, _, fin = paginas.partition("-")
    primera, ultima = int(inicio), int(fin or inicio)
    _validar_intervalo(primera, ultima)
    return primera, ultima


def _ghostscript():
    # En Windows, which("gs") puede anteponer el directorio de los documentos.
    nombre = "gswin64c.exe" if os.name == "nt" else "gs"
    for carpeta in os.get_exec_path():
        if os.path.isabs(carpeta):
            ruta = shutil.which(os.path.join(carpeta, nombre))
            if ruta:
                return ruta
    return None


# El mismo intérprete resuelve objetos comprimidos, herencia y revisiones.
# NODISPLAY no dibuja. Devolver solo enteros y redondear hacia arriba antes
# de imprimir evita perder precisión al serializar las coordenadas. El giro
# solo intercambia los lados, sin afectar al presupuesto.
_MEDIR = """
FileX (r) file runpdfbegin
pdfpagecount dup = LastPage min /fin exch def
FirstPage 1 fin {
    pdfgetpage
    dup /UserUnit known {dup /UserUnit get} {1} ifelse /unidad exch def
    /MediaBox get /caja exch def
    0 1 1 {
        /i exch def
        caja i 2 add get caja i get sub unidad mul PPP mul 72 div ceiling cvi =
    } for
} for
runpdfend quit
"""


def _ejecutar(orden, carpeta, timeout, tarea):
    resultado = invocacion.ejecutar(orden, cwd=str(carpeta), timeout=timeout)
    if not resultado.ok:
        if resultado.agotado:
            raise ValueError(f"se agotó el tiempo al {tarea} el PDF")
        raise ValueError(f"Ghostscript no pudo {tarea} el PDF completo")
    return resultado.salida_txt


def _medir(orden, entrada, carpeta, timeout, ppp, limites):
    # La ruta es un dato, nunca código PostScript. SAFER solo necesita
    # permiso de lectura para la copia privada del documento.
    salida = _ejecutar([*orden, "-dNODISPLAY", f"--permit-file-read={entrada}",
                        f"-sFileX={entrada}", f"-dPPP={ppp}", "-c", _MEDIR],
                       carpeta, timeout, "medir")
    if not re.fullmatch(r"(?:[0-9]{1,10}\s+){1,201}", salida):
        raise ValueError("no se pudieron comprobar las dimensiones del PDF")
    total, *lados = map(int, salida.split())
    if not total:
        raise ValueError("el PDF no produjo páginas")
    if limites and limites[1] > total:
        raise ValueError("el PDF no contiene todas las páginas del intervalo solicitado")
    if not limites and total > MAX_PAGINAS:
        raise ValueError(f"el OCR admite hasta {MAX_PAGINAS} páginas por PDF")
    primera, ultima = limites or (1, total)
    numeros = range(primera, ultima + 1)
    if len(lados) != 2 * len(numeros):
        raise ValueError("no se midieron todas las páginas del PDF")
    pixeles = 0
    for n, ancho, alto in zip(numeros, lados[::2], lados[1::2]):
        if not (0 < min(ancho, alto) and max(ancho, alto) <= MAX_LADO
                and ancho * alto <= MAX_MPX * 1_000_000):
            raise ValueError(f"página {n} fuera del límite de {MAX_MPX} Mpx "
                             f"y {MAX_LADO} píxeles por lado")
        pixeles += ancho * alto
    if pixeles > MAX_MPX_LOTE * 1_000_000:
        raise ValueError(f"el intervalo supera {MAX_MPX_LOTE} Mpx. Reduce --ppp o --paginas")
    return numeros


def _archivos(carpeta, numeros, ext):
    archivos = sorted(carpeta.iterdir())
    if len(archivos) != len(numeros):
        raise ValueError("el PDF no produjo todas las páginas del intervalo solicitado")
    for indice, (n, archivo) in enumerate(zip(numeros, archivos), 1):
        if (archivo.name != f"pagina-{indice:04d}.{ext}" or archivo.is_symlink()
                or not archivo.is_file()):
            raise ValueError(f"página {n} ausente o inválida")
        yield n, archivo


def _extraer(orden, entrada, carpeta, timeout, numeros):
    carpeta.mkdir()
    _ejecutar([*orden, "-sDEVICE=txtwrite", "-dTextFormat=3",
               "-sOutputFile=pagina-%04d.txt", "-f", str(entrada)],
              carpeta, timeout, "extraer texto de")
    textos = {}
    restante = MAX_TEXTO
    for n, archivo in _archivos(carpeta, numeros, "txt"):
        restante -= archivo.stat().st_size
        if restante < 0:
            raise ValueError("el texto nativo del intervalo supera 16 MiB")
        try:
            texto = archivo.read_text("utf-8-sig").strip()
        except UnicodeError:
            raise ValueError(f"texto nativo inválido en la página {n}") from None
        if "\x00" in texto or "\ufffd" in texto or "\f" in texto:
            raise ValueError(f"texto nativo inválido en la página {n}. Usa --forzar-ocr")
        textos[n] = texto
    return textos


def preparar(entrada: Path, carpeta: Path, *, timeout: float, ppp: int,
             limites: tuple[int, int] | None = None, forzar_ocr=False,
             completar_texto=False, color=False) -> list[Pagina]:
    """Admite el intervalo entero antes de extraer texto o dibujar páginas."""
    if type(ppp) is not int or not 72 <= ppp <= 400:
        raise ValueError("la resolución debe estar entre 72 y 400 ppp")
    if limites is not None:
        _validar_intervalo(*limites)
    with entrada.open("rb") as archivo:
        if not archivo.read(1024).startswith(b"%PDF-"):
            raise ValueError("la entrada no tiene cabecera PDF")
    gs = _ghostscript()
    if not gs:
        raise ValueError("el OCR de PDF necesita Ghostscript en el PATH")
    entrada = entrada.resolve()
    primera, ultima = limites or (1, MAX_PAGINAS)
    base = [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dPDFSTOPONERROR"]
    orden = [*base, f"-dFirstPage={primera}", f"-dLastPage={ultima}"]
    numeros = _medir(orden, entrada, carpeta, timeout, ppp, limites)
    textos = {} if forzar_ocr else _extraer(orden, entrada, carpeta / "texto", timeout, numeros)
    # Un folio, una marca o los caracteres espurios de txtwrite (P6) no
    # bastan para descartar el resto de una página escaneada.
    escaneos = [n for n in numeros if completar_texto or sum(c.isalnum() for c in textos.get(n, ""))
                < verificador.TEXTO_MIN_CHARS]
    imagenes = {}
    if escaneos:
        paginas = carpeta / "paginas"
        paginas.mkdir()
        if len(escaneos) != len(numeros):
            orden = [*base, "-sPageList=" + ",".join(map(str, escaneos))]
        # La plantilla de extranjería distingue los separadores rojos de la tinta.
        dispositivo = "png16m" if color else "pnggray"
        _ejecutar([*orden, f"-sDEVICE={dispositivo}", f"-r{ppp}",
                   "-sOutputFile=pagina-%04d.png", "-f", str(entrada)],
                  paginas, timeout, "rasterizar")
        for n, imagen in _archivos(paginas, escaneos, "png"):
            if not 0 < sidecar.megapixeles(str(imagen)) <= MAX_MPX:
                raise ValueError(f"página {n} inválida o de más de {MAX_MPX} Mpx")
            imagenes[n] = imagen
    return [Pagina(n, imagenes.get(n), textos.get(n, "")) for n in numeros]


def texto_buscable(entrada: Path, numeros, timeout: float):
    """Releer el PDF entero, sin recortar las páginas sobrantes."""
    gs = _ghostscript()
    if not gs:
        raise ValueError("la comprobación del PDF buscable necesita Ghostscript")
    orden = [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dPDFSTOPONERROR"]
    return _extraer(orden, entrada, entrada.parent / "capa", timeout, numeros)


def rasterizar(entrada: Path, carpeta: Path, *, timeout: float, ppp: int,
               limites: tuple[int, int] | None = None) -> list[Path]:
    # Un patrón relativo evita que un % de la carpeta temporal forme parte
    # de la plantilla que Ghostscript interpreta para numerar las páginas.
    return [p.imagen for p in preparar(entrada, carpeta, timeout=timeout, ppp=ppp,
                                       limites=limites, forzar_ocr=True) if p.imagen]
