"""Rasterización temporal de PDF para OCR explícito, sin alterar el grafo."""
import os
from pathlib import Path
import re
import shutil

from . import invocacion, sidecar


MAX_PAGINAS = 100
MAX_MPX = 50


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


def rasterizar(entrada: Path, carpeta: Path, *, timeout: float, ppp: int,
               limites: tuple[int, int] | None = None) -> list[Path]:
    """Sin selección, genera hasta una página extra para detectar un PDF truncado."""
    if not 72 <= ppp <= 400:
        raise ValueError("la resolución debe estar entre 72 y 400 ppp")
    if limites is not None:
        _validar_intervalo(*limites)
    with entrada.open("rb") as archivo:
        if not archivo.read(1024).startswith(b"%PDF-"):
            raise ValueError("la entrada no tiene cabecera PDF")
    gs = _ghostscript()
    if not gs:
        raise ValueError("el OCR de PDF necesita Ghostscript en el PATH")
    paginas = carpeta / "paginas"
    paginas.mkdir()
    # Un patrón relativo evita que un % de la carpeta temporal forme parte
    # de la plantilla que Ghostscript interpreta para numerar las páginas.
    primera, ultima = limites or (1, MAX_PAGINAS + 1)
    orden = [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dPDFSTOPONERROR",
             "-sDEVICE=pnggray", f"-r{ppp}", f"-dFirstPage={primera}", f"-dLastPage={ultima}",
             "-sOutputFile=pagina-%04d.png", "-f", str(entrada.resolve())]
    resultado = invocacion.ejecutar(orden, cwd=str(paginas), timeout=timeout)
    if not resultado.ok:
        if resultado.agotado:
            raise ValueError("se agotó el tiempo al rasterizar el PDF")
        raise ValueError("Ghostscript no pudo rasterizar el PDF completo")
    archivos = sorted(paginas.iterdir())
    if len(archivos) > MAX_PAGINAS:
        raise ValueError(f"el OCR admite hasta {MAX_PAGINAS} páginas por PDF")
    if limites and len(archivos) != ultima - primera + 1:
        raise ValueError("el PDF no produjo todas las páginas del intervalo solicitado")
    if not archivos:
        raise ValueError("el PDF no produjo páginas")
    for indice, imagen in enumerate(archivos, start=1):
        if (imagen.name != f"pagina-{indice:04d}.png" or imagen.is_symlink()
                or not imagen.is_file() or not 0 < sidecar.megapixeles(str(imagen)) <= MAX_MPX):
            numero = primera + indice - 1
            raise ValueError(f"página {numero} ausente, inválida o de más de {MAX_MPX} Mpx")
    return archivos
