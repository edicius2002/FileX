"""OCR explícito de imágenes y PDF. El texto solo se publica al completar el lote."""

from __future__ import annotations

import os
import sys
import tempfile
import threading
from contextlib import contextmanager
from pathlib import Path

from . import formatos, gpu, invocacion, nucleo, ocr_pdf, sidecar, verificador
from .confinamiento import Denegado


ENTORNOS = {"rapidocr": ".venv-ocr", "easyocr": ".venv-ocr-easy",
            "paddleocr": ".venv-ocr-paddle", "tesseract": ".venv-ocr-tess"}
PROVEEDORES_CUDA = {"rapidocr": "CUDAExecutionProvider", "paddleocr": "gpu:0",
                    "easyocr": "cuda"}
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


def _preparar(fx, entrada, carpeta, ext, ppp, timeout, limites):
    copia = carpeta / f"entrada.{ext}"
    _copiar(fx, entrada, copia)
    if verificador.firma_real(str(copia)) != _FIRMAS[ext]:
        raise ErrorOCR("el contenido no corresponde al formato de entrada")
    if ext == "pdf":
        try:
            paginas = ocr_pdf.rasterizar(copia, carpeta, timeout=timeout, ppp=ppp, limites=limites)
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
    return [copia]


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


def _leer(paginas, motor, dispositivo, timeout):
    # Reintentar en CPU significa empezar el documento entero en CPU, sin
    # mezclar resultados de dos dispositivos. El registro vive dentro del lock.
    textos, filas = [], []
    with sidecar.Registro(python=python_ocr(motor, dispositivo)) as registro:
        for numero, ruta in paginas:
            _comprobar_cancelacion()
            r = registro.procesar(motor, str(ruta), dispositivo=dispositivo, timeout=timeout)
            _comprobar_cancelacion()
            if r.get("rechazada"):
                raise gpu.GpuOcupada(f"VRAM insuficiente para la página {numero}")
            if not r.get("ok"):
                raise sidecar.ErrorTrabajador(f"el motor OCR falló en la página {numero}")
            if r.get("dispositivo") != dispositivo or not r.get("proveedor"):
                raise sidecar.ErrorTrabajador("el trabajador no confirmó el dispositivo solicitado")
            if dispositivo == "cuda" and r["proveedor"] != PROVEEDORES_CUDA[motor]:
                raise sidecar.ErrorTrabajador("el proveedor no confirmó el uso de CUDA")
            texto = r.get("texto")
            if not isinstance(texto, str) or r.get("chars", len(texto)) != len(texto):
                raise ErrorOCR(f"respuesta OCR incompleta en la página {numero}")
            textos.append(texto)
            aviso = "" if texto.strip() else "página sin texto reconocido"
            filas.append(dict(pagina=numero, caracteres=len(texto), motor=motor,
                              dispositivo=dispositivo, proveedor=r["proveedor"],
                              modelo=r.get("modelo"), idioma=r.get("idioma"),
                              version=r.get("version"), providers=r.get("providers"),
                              ms=r.get("ms"), aviso=aviso, veredicto="aviso" if aviso else "ok"))
        if any(t.sobrantes() for t in registro.residentes.values()):
            raise ErrorOCR("el trabajador OCR produjo archivos adicionales")
    return "\n\f\n".join(textos), filas


def _procesar(paginas, motor, dispositivo, timeout):
    aviso = ""
    if dispositivo != "cpu":
        try:
            if motor not in PROVEEDORES_CUDA:
                raise gpu.GpuOcupada(f"CUDA no está habilitada para {motor}")
            if motor != "rapidocr" and dispositivo == "auto":
                raise gpu.GpuOcupada(f"para usar CUDA con {motor} indica --dispositivo cuda")
            with _tarjeta() as aviso:
                texto, filas = _leer(paginas, motor, "cuda", timeout)
                return texto, filas, aviso
        except sidecar.TiempoAgotado:
            raise
        except (gpu.GpuOcupada, sidecar.ErrorTrabajador) as exc:
            if dispositivo == "cuda":
                raise
            aviso = f"Se usó CPU. {exc}"
    texto, filas = _leer(paginas, motor, "cpu", timeout)
    return texto, filas, aviso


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
              dispositivo="auto", timeout=120.0, ppp=200, paginas: str | None = None) -> dict:
    """Devuelve metadatos sin transcripción. El plazo se aplica por invocación."""
    ext = formatos.normaliza(Path(entrada).suffix)
    if ext not in _FIRMAS or Path(salida).suffix.lower() != ".txt":
        raise ValueError("OCR admite PNG, JPEG o PDF como entrada y TXT como salida")
    if paginas is not None and ext != "pdf":
        raise ValueError("--paginas solo se admite para PDF")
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
            imagenes = _preparar(fx, entrada, Path(tmp), ext, ppp, timeout, limites)
            # Ghostscript numera los PNG desde uno. Conservar el número original
            # incluso al repetir todo el lote en CPU tras un fallo de CUDA.
            numeradas = list(enumerate(imagenes, start=limites[0] if limites else 1))
            texto, filas, aviso = _procesar(numeradas, motor, dispositivo, timeout)
        _comprobar_cancelacion()
        if fx._resolver(entrada, salida) != (origen, destino):
            raise Denegado()
        _publicar(Path(destino), texto)
    finally:
        nucleo._soltar_destino(destino)
    inicio = filas[0]
    alternativa = aviso if dispositivo == "auto" and inicio["dispositivo"] == "cpu" else ""
    for fila in filas:
        fila.update(dispositivo_pedido=dispositivo, motivo_alternativa=alternativa)
    if any(f["aviso"] for f in filas):
        aviso = (aviso + " Hay páginas sin texto reconocido.").strip()
    return dict(ok=True, veredicto="aviso" if aviso else "ok", aviso=aviso,
                motor=motor, dispositivo_pedido=dispositivo, dispositivo=inicio["dispositivo"],
                motivo_alternativa=alternativa,
                proveedor=inicio["proveedor"], modelo=inicio["modelo"], version=inicio["version"],
                caracteres=sum(f["caracteres"] for f in filas), paginas=filas)
