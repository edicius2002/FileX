"""OCR explícito de imágenes y PDF. El texto solo se publica al completar el lote."""

from __future__ import annotations

import os
import sys
import tempfile
import threading
from contextlib import contextmanager, nullcontext
from pathlib import Path

from . import formatos, gpu, invocacion, nucleo, ocr_pdf, ocr_perfil, sidecar, verificador
from .confinamiento import Denegado


ENTORNOS = {"rapidocr": ".venv-ocr", "easyocr": ".venv-ocr-easy",
            "paddleocr": ".venv-ocr-paddle", "tesseract": ".venv-ocr-tess"}
PROVEEDORES_CUDA = {"rapidocr": "CUDAExecutionProvider", "paddleocr": "gpu:0",
                    "easyocr": "cuda"}
PROVEEDORES_CPU = {"rapidocr": "CPUExecutionProvider", "paddleocr": "cpu",
                   "easyocr": "cpu", "tesseract": "CPU"}
DISPOSITIVOS = ("auto", "cpu", "cuda")
_FIRMAS = {"png": "png", "jpg": "jpeg", "pdf": "pdf"}
_MAX_BYTES = 256 * 1024 * 1024


class ErrorOCR(RuntimeError):
    """Error de la operación, sin texto del documento ni salida cruda del motor."""


def python_ocr(motor: str, dispositivo: str = "cpu") -> str:
    configurado = os.environ.get("FILEX_PY_OCR")
    if configurado:
        # No resolver los enlaces del intérprete de un venv en POSIX.
        return str(Path(configurado).expanduser().absolute())
    # Solo se buscan entornos junto al código de un clon. Nunca en la carpeta
    # desde la que se lanza el programa, que puede contener los documentos.
    base = Path(__file__).resolve().parents[1]
    if (base / "pyproject.toml").is_file():
        nombre = ENTORNOS[motor]
        if dispositivo == "cuda" and motor in ("easyocr", "paddleocr"):
            nombre += "-gpu"
        ruta = base / nombre / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        if ruta.is_file():
            return str(ruta)
    return sys.executable


def _comprobar_cancelacion():
    if invocacion.hilo_cancelado():
        raise InterruptedError("OCR cancelado")


def _copiar(fx, entrada, copia):
    with fx._abrir_entrada(entrada) as anclada:
        # Con --raiz el descriptor validado es la única fuente de bytes.
        origen = anclada.ruta if anclada.fd is None else os.dup(anclada.fd)
        with open(origen, "rb") as fuente, copia.open("xb") as destino:
            total = 0
            while bloque := fuente.read(1024 * 1024):
                _comprobar_cancelacion()
                total += len(bloque)
                if total > _MAX_BYTES:
                    raise ErrorOCR("la entrada supera el límite de 256 MiB")
                destino.write(bloque)


def _preparar(fx, entrada, carpeta, ext, ppp, timeout, limites, forzar_ocr):
    copia = carpeta / f"entrada.{ext}"
    _copiar(fx, entrada, copia)
    if verificador.firma_real(str(copia)) != _FIRMAS[ext]:
        raise ErrorOCR("el contenido no corresponde al formato de entrada")
    if ext == "pdf":
        try:
            paginas = ocr_pdf.preparar(copia, carpeta, timeout=timeout, ppp=ppp,
                                       limites=limites, forzar_ocr=forzar_ocr)
        except ValueError as exc:
            _comprobar_cancelacion()
            raise ErrorOCR(str(exc)) from exc
        if not paginas:
            raise ErrorOCR("el PDF no produjo páginas")
        return paginas
    try:
        mpx = sidecar.megapixeles(str(copia))
    except ValueError:
        raise ErrorOCR("no se pudieron determinar las dimensiones de la imagen") from None
    if not 0 < mpx <= ocr_pdf.MAX_MPX:
        raise ErrorOCR(f"dimensiones de imagen no admitidas (máximo {ocr_pdf.MAX_MPX} Mpx)")
    return [ocr_pdf.Pagina(1, copia)]


@contextmanager
def _tarjeta():
    lock = gpu.Lock("filex-ocr")
    if not lock.tomar(espera=0):
        raise gpu.GpuOcupada("otra tarea está utilizando la GPU")
    try:
        aviso = gpu.guardia()
        libre = gpu.vram_libre_mib()
        if libre is None:
            raise gpu.GpuOcupada("no se pudo comprobar la VRAM disponible")
        if libre < gpu.LIBRE_MIN_MIB:
            raise gpu.GpuOcupada(f"VRAM insuficiente ({libre} MiB libres)")
        yield aviso
    finally:
        lock.soltar()


def _leer(paginas, motor, dispositivo, timeout, perfil_ppp):
    # Reintentar en CPU significa empezar el documento entero en CPU, sin
    # mezclar resultados de dos dispositivos. El registro vive dentro del lock.
    textos, filas = [], []
    contexto = nullcontext()
    perfil = None
    if any(p.imagen for p in paginas):
        python = python_ocr(motor, dispositivo)
        if perfil_ppp is not None:
            contexto = sidecar.Registro(fabrica=lambda m, d: sidecar.Trabajador(
                m, d, python=python, perfil_local=True))
        else:
            contexto = sidecar.Registro(python=python)
    with contexto as registro:
        if registro is not None and perfil_ppp is not None:
            proveedor = (PROVEEDORES_CUDA if dispositivo == "cuda" else PROVEEDORES_CPU)[motor]
            perfil, instalacion = ocr_perfil.validar(
                registro, motor, dispositivo, proveedor, timeout, perfil_ppp)
        for pagina in paginas:
            _comprobar_cancelacion()
            numero, nativo = pagina.numero, pagina.nativo
            if pagina.imagen is None:
                textos.append(nativo)
                filas.append(dict(pagina=numero, caracteres=len(nativo), motor="txtwrite",
                                  origen="nativo", dispositivo="cpu", proveedor="Ghostscript",
                                  modelo=None, idioma=None, version=None, providers=None,
                                  ms=None, aviso="", veredicto="ok"))
                continue
            r = registro.procesar(motor, str(pagina.imagen), dispositivo=dispositivo, timeout=timeout)
            _comprobar_cancelacion()
            if r.get("rechazada"):
                raise gpu.GpuOcupada(f"VRAM insuficiente para la página {numero}")
            if not r.get("ok"):
                raise sidecar.ErrorTrabajador(f"el motor OCR falló en la página {numero}")
            if r.get("dispositivo") != dispositivo or not r.get("proveedor"):
                raise sidecar.ErrorTrabajador("el trabajador no confirmó el dispositivo solicitado")
            if dispositivo == "cuda" and r["proveedor"] != PROVEEDORES_CUDA[motor]:
                raise sidecar.ErrorTrabajador("el proveedor no confirmó el uso de CUDA")
            if perfil and (r["proveedor"] != proveedor or
                           registro.residentes[motor, dispositivo].meta.get("instalacion") != instalacion):
                raise sidecar.ErrorTrabajador("la instalación OCR cambió tras validar el perfil")
            texto = r.get("texto")
            if not isinstance(texto, str) or r.get("chars", len(texto)) != len(texto):
                raise ErrorOCR(f"respuesta OCR incompleta en la página {numero}")
            aviso = "" if texto.strip() else "página sin texto reconocido"
            origen = "ocr"
            if nativo:
                # Con capas breves se reconoce la página completa. Añadir solo
                # líneas nativas ausentes, sin suprimir repeticiones del OCR.
                lineas = {s.strip().casefold() for s in texto.splitlines()}
                faltan = [s for s in nativo.splitlines() if s.strip().casefold() not in lineas]
                if faltan:
                    origen = "mixto"
                    texto = "\n".join([*faltan, texto]).rstrip()
                aviso = "capa nativa breve, revisa el texto y su orden"
            textos.append(texto)
            filas.append(dict(pagina=numero, caracteres=len(texto), motor=motor, origen=origen,
                              dispositivo=dispositivo, proveedor=r["proveedor"],
                              modelo=r.get("modelo"), idioma=r.get("idioma"),
                              version=r.get("version"), providers=r.get("providers"),
                              ms=r.get("ms"), aviso=aviso, veredicto="aviso" if aviso else "ok"))
        if registro is not None and any(t.sobrantes() for t in registro.residentes.values()):
            raise ErrorOCR("el trabajador OCR produjo archivos adicionales")
    return "\n\f\n".join(textos), filas, perfil


def _procesar(paginas, motor, dispositivo, timeout, perfil_ppp):
    aviso = ""
    if dispositivo != "cpu" and any(p.imagen for p in paginas):
        try:
            if motor not in PROVEEDORES_CUDA:
                raise gpu.GpuOcupada(f"CUDA no está habilitada para {motor}")
            if motor != "rapidocr" and dispositivo == "auto":
                raise gpu.GpuOcupada(f"para usar CUDA con {motor} indica --dispositivo cuda")
            with _tarjeta() as aviso:
                return (*_leer(paginas, motor, "cuda", timeout, perfil_ppp), aviso)
        except sidecar.TiempoAgotado:
            raise
        except (gpu.GpuOcupada, sidecar.ErrorTrabajador) as exc:
            if dispositivo == "cuda":
                raise
            aviso = f"Se usó CPU. {exc}"
    return (*_leer(paginas, motor, "cpu", timeout, perfil_ppp), aviso)


def _publicar(destino: Path, texto: str):
    # Temporal en el mismo volumen. Windows rename y POSIX link fallan
    # atómicamente si otro escritor crea el destino durante la conversión.
    temporal = tempfile.NamedTemporaryFile(dir=destino.parent, delete=False)
    try:
        with temporal:
            temporal.write(texto.encode("utf-8"))
        _comprobar_cancelacion()
        if os.name == "nt":
            os.rename(temporal.name, destino)
        else:
            os.link(temporal.name, destino)
    finally:
        Path(temporal.name).unlink(missing_ok=True)


def reconocer(fx: nucleo.FileX, entrada: str, salida: str, *, motor="rapidocr",
              dispositivo="auto", timeout=120.0, ppp=200, paginas: str | None = None,
              forzar_ocr=False, perfil_local=False) -> dict:
    """Devuelve metadatos sin transcripción. El plazo se aplica por invocación."""
    ext = formatos.normaliza(Path(entrada).suffix)
    if ext not in _FIRMAS or Path(salida).suffix.lower() != ".txt":
        raise ValueError("OCR admite PNG, JPEG o PDF como entrada y TXT como salida")
    if paginas is not None and ext != "pdf":
        raise ValueError("--paginas solo se admite para PDF")
    if forzar_ocr and ext != "pdf":
        raise ValueError("--forzar-ocr solo se admite para PDF")
    limites = ocr_pdf.intervalo(paginas) if paginas is not None else None
    if motor not in ENTORNOS or dispositivo not in DISPOSITIVOS:
        raise ValueError("motor o dispositivo OCR desconocido")
    if not 0 < timeout <= threading.TIMEOUT_MAX or not 72 <= ppp <= 400:
        raise ValueError("se requiere un tiempo positivo y una resolución de 72 a 400 ppp")
    _comprobar_cancelacion()
    origen, destino = fx._resolver(entrada, salida)
    if not os.path.isfile(origen) or not os.path.isdir(os.path.dirname(destino)):
        raise Denegado()
    if os.path.lexists(destino):
        raise FileExistsError()
    if not nucleo._reservar_destino(destino):
        raise ErrorOCR("otra conversión ya está escribiendo esa ruta de salida")
    try:
        with tempfile.TemporaryDirectory(prefix="filex-ocr-") as tmp:
            numeradas = _preparar(fx, entrada, Path(tmp), ext, ppp, timeout, limites, forzar_ocr)
            texto, filas, perfil, aviso = _procesar(
                numeradas, motor, dispositivo, timeout, ppp if perfil_local else None)
        _comprobar_cancelacion()
        if fx._resolver(entrada, salida) != (origen, destino):
            raise Denegado()
        _publicar(Path(destino), texto)
    finally:
        nucleo._soltar_destino(destino)
    inicio = next((f for f in filas if f["origen"] != "nativo"), filas[0])
    alternativa = aviso if dispositivo == "auto" and inicio["dispositivo"] == "cpu" else ""
    for fila in filas:
        fila.update(dispositivo_pedido=dispositivo,
                    motivo_alternativa="" if fila["origen"] == "nativo" else alternativa)
    avisos = dict.fromkeys(f["aviso"] for f in filas if f["aviso"])
    if any(f["origen"] == "nativo" for f in filas):
        avisos["Se conservó el texto nativo. Si la capa está incompleta, usa --forzar-ocr."] = None
    aviso = " ".join(filter(None, [aviso, *avisos]))
    return dict(ok=True, veredicto="aviso" if aviso else "ok", aviso=aviso,
                motor=inicio["motor"], motor_pedido=motor, dispositivo_pedido=dispositivo,
                dispositivo=inicio["dispositivo"],
                motivo_alternativa=alternativa,
                proveedor=inicio["proveedor"], modelo=inicio["modelo"], version=inicio["version"],
                caracteres=sum(f["caracteres"] for f in filas), paginas=filas,
                **({"perfil_local": perfil} if perfil_local else {}))
