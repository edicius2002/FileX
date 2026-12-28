"""Pruebas locales de conversión directa, sin red ni archivos del repositorio.

Cada resultado describe una muestra y los parámetros por defecto. En particular,
un ICO pequeño no acredita tamaños arbitrarios ni dos segundos de vídeo prueban
todos los códecs. Preparar una muestra y verificar una arista son operaciones
distintas: un fallo de preparación no deshabilita la lectura de ese formato.
"""

from __future__ import annotations

import math
from copy import copy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from . import formatos, invocacion
from .grafo import NOMINAL, SIN_SONDEAR, Arista, Grafo
from .nucleo import FileX


_TEXTO = {
    "txt": "FileX 2026\nTexto de prueba para la conversion de documentos.\n",
    "md": "# FileX 2026\n\nTexto de prueba para la conversion de documentos.\n",
    "csv": "id,producto,cantidad\n1,FileX,2026\n2,Prueba,15\n",
    "rtf": r"{\rtf1\ansi FileX 2026\par Texto de prueba para documentos.}",
    "tex": r"\documentclass{article}\begin{document}FileX 2026\end{document}",
    "html": ('<!doctype html><html><head><title>FileX</title></head>'
             '<body><h1>FileX 2026</h1><p>Texto de prueba.</p></body></html>'),
    "svg": ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128">'
            '<rect width="128" height="128" fill="#ffcc66"/>'
            '<text x="10" y="50" font-size="16">FileX 2026</text></svg>'),
    "ps": ("%!PS-Adobe-3.0\n/Helvetica findfont 20 scalefont setfont\n"
           "40 120 moveto (FileX 2026) show\nshowpage\n"),
}

# Generar el documento de entrada dentro de la misma imagen que lo leerá.
# Las recetas usan únicamente conversiones permitidas por el adaptador.
_DOCUMENTOS = {
    "docx": ("doc_pandoc", "md"),
    "pptx": ("doc_pandoc", "md"),
    "odp": ("doc_libreoffice", "pptx"),
    "odt": ("doc_libreoffice", "rtf"),
    "xlsx": ("doc_libreoffice", "csv"),
    "epub": ("doc_calibre", "html"),
    "mobi": ("doc_calibre", "epub"),
    "azw3": ("doc_calibre", "epub"),
}


def _fuente_ffmpeg(binario: str, salida: Path) -> list[str]:
    """Dos tonos distinguibles para detectar la pérdida de la segunda pista."""
    ext = salida.suffix[1:]
    video = formatos.formato(ext).categoria == "video"
    argv = [binario, "-nostdin", "-v", "error"]
    if video:
        argv += ["-f", "lavfi", "-i", "testsrc2=size=320x180:rate=24:duration=2"]
    for hz in ((440, 880) if video else (440,)):
        argv += ["-f", "lavfi", "-i", f"sine=frequency={hz}:sample_rate=48000:duration=2"]
    if video:
        argv += ["-map", "0:v", "-map", "1:a", "-map", "2:a"]
    return argv + ["-t", "2", "-ac", "2", "-threads", "2", str(salida)]


class _Muestras:
    """Una preparación por formato y pasada, incluso si la preparación falla."""

    def __init__(self, fx: FileX, motor: str, base: Path, timeout: float):
        self.fx = fx
        self.motor = fx.motores[motor]
        self.base = base
        self.timeout = timeout
        self.cache: dict[str, tuple[Path | None, str]] = {}

    def obtener(self, ext: str) -> tuple[Path | None, str]:
        if ext not in self.cache:
            try:
                self.cache[ext] = self._crear(ext)
            except (ValueError, OSError) as exc:
                self.cache[ext] = (None, f"preparación de {ext}: {type(exc).__name__}")
        return self.cache[ext]

    def _crear(self, ext: str) -> tuple[Path | None, str]:
        ruta = self.base / ext / f"muestra.{ext}"
        ruta.parent.mkdir()
        if ext in _TEXTO:
            ruta.write_text(_TEXTO[ext], encoding="utf-8", newline="\n")
            return ruta, ""

        m = self.motor
        if m.nombre == "ffmpeg":
            argv = _fuente_ffmpeg(m.binario, ruta)
        elif m.nombre == "imagemagick":
            # Mantenerse dentro de los límites de ICO, incluso como destino.
            argv = [m.binario, "-size", "128x128", "gradient:#224488-#ffcc66",
                    "-depth", "8", str(ruta)]
        elif m.nombre == "ghostscript" and ext == "pdf":
            ps, motivo = self.obtener("ps")
            if not ps:
                return None, motivo
            argv = [m.binario, "-q", "-dBATCH", "-dNOPAUSE", "-dSAFER",
                    "-sDEVICE=pdfwrite", f"-sOutputFile={ruta}", str(ps)]
        elif ext in _DOCUMENTOS:
            nombre, fuente = _DOCUMENTOS[ext]
            # Evitar depender de Calibre al medir Pandoc, y viceversa.
            if ext == "epub" and m.nombre == "doc_pandoc":
                nombre, fuente = "doc_pandoc", "md"
            elif ext == "docx" and m.nombre == "doc_libreoffice":
                nombre, fuente = "doc_libreoffice", "rtf"
            m = self.fx.motores.get(nombre)
            if not m or not m.disponible:
                return None, f"se necesita {nombre} para generar {ext}"
            entrada, motivo = self.obtener(fuente)
            if not entrada:
                return None, motivo
            argv = m.orden(str(entrada), str(ruta), {}, timeout=self.timeout)
        else:
            return None, f"sin receta para {ext}"

        r = invocacion.ejecutar(argv, cwd=str(ruta.parent), timeout=self.timeout)
        if r.agotado:
            m.parar()
        if not r.ok:
            return None, f"preparación de {ext}: {r.motivo} (rc={r.rc})"
        if not ruta.is_file() or not ruta.stat().st_size:
            return None, f"muestra de {ext} vacía o ausente"
        return ruta, ""


def _probar(fx: FileX, a: Arista, muestras: _Muestras) -> dict:
    fila = dict(veredicto="omitida", motivo="", ms=0.0, rc=None, bytes=0,
                cobertura={}, muestra="")
    if a.origen == a.destino:
        return dict(fila, motivo="origen y destino son el mismo formato")
    motor = fx.motores[a.motor]
    if (a.origen, a.destino) in getattr(motor, "_MUERTAS", {}):
        return dict(fila, motivo="conversión excluida por el adaptador")

    fuente, motivo = muestras.obtener(a.origen)
    if not fuente:
        return dict(fila, veredicto="error", motivo=motivo)
    fila["muestra"] = fuente.name
    destino = muestras.base / f"{a.origen}-a-{a.destino}.{a.destino}"

    # El sondeo de otra pasada pudo rechazar este par; volver a medirlo exige
    # permitirlo aquí. No modificar el grafo ni la clasificación del llamante.
    directa = replace(a, estado=SIN_SONDEAR) if a.estado == NOMINAL else a
    fx.grafo = Grafo([directa])
    c = fx.convertir(str(fuente), str(destino), timeout=muestras.timeout)
    if len(c.saltos) != 1 or c.saltos[0].arista != directa:
        return dict(fila, veredicto="error", motivo="no se ejecutó la arista solicitada")
    s = c.saltos[0]
    fila.update(rc=s.rc, ms=round(s.ms, 2), cobertura=s.cobertura)
    if not c.ok:
        estado = "error" if s.rc is None or c.motivo in ("tiempo_agotado", "cancelado") else "fallo"
        return dict(fila, veredicto=estado, motivo=c.motivo.replace(str(muestras.base), "<temporal>"))
    if s.veredicto not in ("ok", "aviso", "ok_parcial") or s.rc != 0:
        return dict(fila, veredicto="error", motivo="sin veredicto válido del contrato")
    if not destino.is_file() or not destino.stat().st_size:
        return dict(fila, veredicto="fallo", motivo="salida ausente o vacía")
    avisos = [f"{h.get('regla')}: {h.get('mensaje')}" for h in s.hallazgos
              if h.get("severidad") == "aviso"]
    if c.aviso:
        avisos.append(c.aviso)
    return dict(fila, veredicto=s.veredicto, bytes=destino.stat().st_size,
                motivo=" | ".join(avisos).replace(str(muestras.base), "<temporal>"))


def certificar(fx: FileX, motor: str, *, timeout: float = 60.0,
               pares: set[str] | None = None) -> dict[str, dict]:
    """Ejecuta cada par seleccionado una vez. El tope se aplica por invocación.

    Las claves son pares normalizados como 'mkv>mp4'. Los datos no se persisten
    aquí. Quien llama decide cuándo volver a medir y qué resultados reutilizar.
    """
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("el tiempo límite debe ser positivo y finito")
    if motor not in fx.motores or not fx.motores[motor].disponible:
        raise ValueError(f"motor no disponible: {motor}")
    aristas = {f"{a.origen}>{a.destino}": a for a in fx.motores[motor].aristas}
    if pares is not None and not pares.issubset(aristas):
        raise ValueError(f"pares desconocidos para {motor}: {sorted(pares - aristas.keys())}")
    local = copy(fx)
    resultados = {}
    with TemporaryDirectory(prefix="filex-cert-") as carpeta:
        muestras = _Muestras(local, motor, Path(carpeta).resolve(), timeout)
        for clave in sorted(aristas if pares is None else pares):
            try:
                resultados[clave] = _probar(local, aristas[clave], muestras)
            except Exception as exc:
                # Un error del adaptador/contrato no refuta una conversión.
                resultados[clave] = dict(veredicto="error", motivo=type(exc).__name__,
                                         ms=0.0, rc=None, bytes=0, cobertura={}, muestra="")
    return resultados
