"""Rasterización temporal de PDF para OCR explícito, sin alterar el grafo."""
import os
from pathlib import Path
import shutil

from . import invocacion, sidecar


MAX_PAGINAS = 100
MAX_MPX = 50


def _ghostscript():
    # En Windows, which("gs") puede anteponer el directorio de los documentos.
    nombre = "gswin64c.exe" if os.name == "nt" else "gs"
    for carpeta in os.get_exec_path():
        if os.path.isabs(carpeta):
            ruta = shutil.which(os.path.join(carpeta, nombre))
            if ruta:
                return ruta
    return None


def rasterizar(entrada: Path, carpeta: Path, *, timeout: float, ppp: int) -> list[Path]:
    """Genera hasta una página extra para detectar un documento truncado."""
    if not 72 <= ppp <= 400:
        raise ValueError("la resolución debe estar entre 72 y 400 ppp")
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
    orden = [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-dPDFSTOPONERROR",
             "-sDEVICE=pnggray", f"-r{ppp}", f"-dLastPage={MAX_PAGINAS + 1}",
             "-sOutputFile=pagina-%04d.png", "-f", str(entrada.resolve())]
    resultado = invocacion.ejecutar(orden, cwd=str(paginas), timeout=timeout)
    if not resultado.ok:
        if resultado.agotado:
            raise ValueError("se agotó el tiempo al rasterizar el PDF")
        raise ValueError("Ghostscript no pudo rasterizar el PDF completo")
    archivos = sorted(paginas.iterdir())
    if len(archivos) > MAX_PAGINAS:
        raise ValueError(f"el OCR admite hasta {MAX_PAGINAS} páginas por PDF")
    if not archivos:
        raise ValueError("el PDF no produjo páginas")
    for indice, imagen in enumerate(archivos, start=1):
        if (imagen.name != f"pagina-{indice:04d}.png" or imagen.is_symlink()
                or not imagen.is_file() or not 0 < sidecar.megapixeles(str(imagen)) <= MAX_MPX):
            raise ValueError(f"página {indice} ausente, inválida o de más de {MAX_MPX} Mpx")
    return archivos
