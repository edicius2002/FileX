"""Control de lectura e identidad de un entorno OCR local, sin documentos del usuario."""

import hashlib
import json
from pathlib import Path
import tempfile

from . import invocacion, ocr_pdf, perfiles, sidecar


def _sha(ruta):
    with open(ruta, "rb") as archivo:
        return hashlib.file_digest(archivo, "sha256").hexdigest()


# El último carácter de 2026年 se dibuja con trazos para no depender de
# fuentes CJK locales. Es común a las dos escrituras.
_ANIO = """(2026) show gsave 136 30 translate 3 setlinewidth 1 setlinejoin 1 setlinecap
10 36 moveto 3 25 lineto 8 32 moveto 37 32 lineto
8 21 moveto 35 21 lineto 10 21 moveto 10 10 lineto
2 10 moveto 39 10 lineto 23 32 moveto 23 -3 lineto stroke grestore"""


def _control(carpeta, timeout, chino=False):
    gs = ocr_pdf._ghostscript()
    if not gs:
        raise sidecar.ErrorTrabajador("--perfil-local requiere Ghostscript para el control")
    version = invocacion.ejecutar([gs, "--version"], cwd=str(carpeta), timeout=timeout)
    muestra = _ANIO if chino else "(TEXTO 2026) show"
    orden = [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pnggray",
             "-r144", "-g720x180", "-sOutputFile=control.png", "-c",
             f"/Helvetica-Bold 44 selectfont 28 30 moveto {muestra} showpage"]
    resultado = invocacion.ejecutar(orden, cwd=str(carpeta), timeout=timeout)
    if version.agotado or resultado.agotado:
        raise sidecar.TiempoAgotado("se agotó el tiempo del control de Ghostscript")
    imagen = carpeta / "control.png"
    if (not version.ok or not version.salida_txt.strip() or not resultado.ok
            or not imagen.is_file() or imagen.is_symlink()
            or sidecar.megapixeles(str(imagen)) != 0.1296):
        raise sidecar.ErrorTrabajador("Ghostscript no generó el control del perfil")
    identidad = dict(version=version.salida_txt.strip(), sha256=_sha(gs), control=_sha(imagen))
    dll = Path(gs).with_name("gsdll64.dll")
    if dll.is_file():
        identidad["dll"] = _sha(dll)
    return imagen, identidad


def _guardar(firma):
    clave = hashlib.sha256(json.dumps(firma, sort_keys=True).encode()).hexdigest()
    ruta = perfiles.directorio() / "ocr" / f"{clave}.json"
    if ruta.exists():
        try:
            guardado = perfiles.leer(ruta)
        except ValueError:
            raise sidecar.ErrorTrabajador("perfil OCR local dañado") from None
        if json.dumps(guardado, sort_keys=True) != json.dumps(firma, sort_keys=True):
            raise sidecar.ErrorTrabajador("el perfil OCR local no coincide con su huella")
        estado = "reutilizado"
    else:
        perfiles.escribir(ruta, firma)
        estado = "creado"
    return dict(huella=clave, estado=estado, control="ok")


def validar(registro, motor, dispositivo, proveedor, timeout, ppp, idioma="auto"):
    """El control usa la misma admisión, trabajador y proveedor que el documento."""
    chino = idioma.startswith("zh-")
    esperado = "2026年" if chino else "TEXTO2026"
    with tempfile.TemporaryDirectory(prefix="filex-perfil-ocr-") as tmp:
        imagen, rasterizador = _control(Path(tmp), timeout, chino)
        r = registro.procesar(motor, str(imagen), dispositivo=dispositivo, timeout=timeout)
    texto = r.get("texto")
    if (not r.get("ok") or not isinstance(texto, str) or r.get("chars") != len(texto)
            or "".join(texto.upper().split()) != esperado or r.get("motor") != motor
            or r.get("dispositivo") != dispositivo or r.get("proveedor") != proveedor
            or not r.get("modelo") or not r.get("version")):
        raise sidecar.ErrorTrabajador("el motor no superó el control de lectura del perfil OCR")
    trabajador = registro.residentes[motor, dispositivo]
    instalacion = trabajador.meta.get("instalacion")
    if not instalacion or not instalacion.get("pesos") or trabajador.sobrantes():
        raise sidecar.ErrorTrabajador("no se pudo confirmar la instalación OCR local")
    firma = dict(esquema=1, motor=motor, dispositivo=dispositivo, proveedor=proveedor,
                 modelo=r["modelo"], idioma=r.get("idioma"), idioma_pedido=idioma, version=r["version"],
                 instalacion=instalacion, rasterizador=rasterizador, ppp=ppp,
                 adaptador={p: _sha(Path(__file__).with_name(p + ".py"))
                            for p in ("ocr", "ocr_pdf", "ocr_perfil", "sidecar", "idiomas_ocr")})
    return _guardar(firma), instalacion
