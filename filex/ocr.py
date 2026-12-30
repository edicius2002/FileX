"""OCR explícito de imágenes y PDF. El texto solo se publica al completar el lote."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import threading
from collections import Counter
from contextlib import ExitStack, contextmanager, nullcontext
from pathlib import Path

from . import formatos, gpu, invocacion, nucleo, ocr_pdf, ocr_perfil, sidecar, verificador
from .confinamiento import Denegado
from .consenso_chino import comparar
from .idiomas_ocr import resolver
from .ocr_documental import Documento, PERFILES as PERFILES_CHINOS
from .ocr_historico import DocumentoHistorico, PERFILES as PERFILES_HISTORICOS
from .ocr_publicacion import publish
from .ocr_experimental import EXPERIMENTALES, CAMPOS_AGN, configurar, anotar


ENTORNOS = {"rapidocr": ".venv-ocr", "easyocr": ".venv-ocr-easy",
            "paddleocr": ".venv-ocr-paddle", "tesseract": ".venv-ocr-tess"}
PROVEEDORES_CUDA = {"rapidocr": "CUDAExecutionProvider", "paddleocr": "gpu:0",
                    "easyocr": "cuda"}
PROVEEDORES_CPU = {"rapidocr": "CPUExecutionProvider", "paddleocr": "cpu",
                   "easyocr": "cpu", "tesseract": "CPU"}
DISPOSITIVOS = ("auto", "cpu", "cuda")
PERFILES = (*PERFILES_CHINOS, *PERFILES_HISTORICOS)
CHINO_HISTORICO = (*sidecar.CHINOS_PP, *sidecar.CHINOS_VLM, "consenso")
_CONSENSO = ("v6", "v6-server", "glm")
_FIRMAS = {"png": "png", "jpg": "jpeg", "pdf": "pdf"}
_MAX_BYTES = 256 * 1024 * 1024


class ErrorOCR(RuntimeError):
    """Error de la operación, sin texto del documento ni salida cruda del motor."""


def python_ocr(motor: str, dispositivo: str = "cpu") -> str:
    vlm = motor in sidecar.CHINOS_VLM
    configurado = os.environ.get("FILEX_PY_VLM" if vlm else "FILEX_PY_OCR")
    if configurado:
        # No resolver los enlaces del intérprete de un venv en POSIX.
        return str(Path(configurado).expanduser().absolute())
    # Solo se buscan entornos junto al código de un clon. Nunca en la carpeta
    # desde la que se lanza el programa, que puede contener los documentos.
    base = Path(__file__).resolve().parents[1]
    if (base / "pyproject.toml").is_file():
        nombre = ".venv-ocr-vlm" if vlm else ENTORNOS["rapidocr" if motor in sidecar.CHINOS_PP else motor]
        if dispositivo == "cuda" and (vlm or motor in ("easyocr", "paddleocr")):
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


def _preparar(fx, entrada, carpeta, ext, ppp, timeout, limites, forzar_ocr,
              completar_texto=False, *, color=False):
    copia = carpeta / f"entrada.{ext}"
    _copiar(fx, entrada, copia)
    if verificador.firma_real(str(copia)) != _FIRMAS[ext]:
        raise ErrorOCR("el contenido no corresponde al formato de entrada")
    if ext == "pdf":
        try:
            paginas = ocr_pdf.preparar(copia, carpeta, timeout=timeout, ppp=ppp,
                                       limites=limites, forzar_ocr=forzar_ocr,
                                       completar_texto=completar_texto, **({"color": True} if color else {}))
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
def _tarjeta(*, chino_pp=False):
    lock = gpu.Lock("filex-ocr")
    if not lock.tomar(espera=0):
        raise gpu.GpuOcupada("otra tarea está utilizando la GPU")
    try:
        minimo = gpu.CHINO_PP_MIN_MIB if chino_pp else gpu.LIBRE_MIN_MIB
        aviso = gpu.guardia(minimo=minimo)
        libre = gpu.vram_libre_mib()
        if libre is None:
            raise gpu.GpuOcupada("no se pudo comprobar la VRAM disponible")
        if libre < minimo:
            raise gpu.GpuOcupada(f"VRAM insuficiente ({libre} MiB libres)")
        yield aviso
    finally:
        lock.soltar()


def _leer(paginas, motor, dispositivo, timeout, perfil_ppp, por_filas=False, idioma="auto", ppp=200,
          *, por_pagina=False, documento=None):
    # Reintentar en CPU significa empezar el documento entero en CPU, sin
    # mezclar resultados de dos dispositivos. El registro vive dentro del lock.
    textos, filas = [], []
    regional = isinstance(documento, DocumentoHistorico)
    contexto = nullcontext()
    perfil = None
    if any(p.imagen for p in paginas):
        python = python_ocr(motor, dispositivo)
        if regional:
            contexto = sidecar.Registro(fabrica=lambda m, d: sidecar.Trabajador(
                m, d, python=python_ocr(m, d), perfil_local=m == "rapidocr", idioma=idioma))
        elif documento is not None and documento.chino_v2:
            contexto = _RegistroChino(fabrica=lambda m, d: sidecar.Trabajador(
                m, d, python=python, chino_v2=documento.chino_v2, giro_chino=documento.giro_chino))
        elif motor in CHINO_HISTORICO:
            contexto = _RegistroChino(python=python)
        elif perfil_ppp is not None or idioma != "auto":
            contexto = sidecar.Registro(fabrica=lambda m, d: sidecar.Trabajador(
                m, d, python=python, perfil_local=perfil_ppp is not None, idioma=idioma))
        else:
            contexto = sidecar.Registro(python=python)
    with contexto as registro:
        if registro is not None and perfil_ppp is not None:
            proveedor = (PROVEEDORES_CUDA if dispositivo == "cuda" else PROVEEDORES_CPU)[motor]
            perfil, instalacion = ocr_perfil.validar(
                registro, motor, dispositivo, proveedor, timeout, perfil_ppp, idioma)
        for pagina in paginas:
            _comprobar_cancelacion()
            numero, nativo = pagina.numero, pagina.nativo
            if pagina.imagen is None:
                if documento is not None:
                    documento.add(pagina, nativo)
                textos.append(nativo)
                filas.append(dict(pagina=numero, caracteres=len(nativo), motor="txtwrite",
                                  origen="nativo", dispositivo="cpu", proveedor="Ghostscript",
                                  modelo=None, idioma=None, version=None, providers=None,
                                  ms=None, aviso="", veredicto="ok"))
                continue
            opciones = {"por_filas": True} if por_filas else {}
            if documento is not None:
                opciones["evidencia"] = True
                if regional:
                    opciones["perfil_regional"] = documento.profile
            if motor == "tesseract" and idioma.startswith("zh-"):
                # La resolución inferida puede romper una línea en bloques aislados.
                opciones["ppp"] = ppp
            r = registro.procesar(motor, str(pagina.imagen), dispositivo=dispositivo,
                                  timeout=timeout, **opciones)
            _comprobar_cancelacion()
            if r.get("rechazada"):
                raise gpu.GpuOcupada(f"VRAM insuficiente para la página {numero}")
            if not r.get("ok"):
                raise sidecar.ErrorTrabajador(f"el motor OCR falló en la página {numero}")
            if r.get("dispositivo") != dispositivo or not r.get("proveedor"):
                raise sidecar.ErrorTrabajador("el trabajador no confirmó el dispositivo solicitado")
            if motor in CHINO_HISTORICO:
                esperado = (dispositivo if motor in sidecar.CHINOS_VLM else
                            (PROVEEDORES_CUDA if dispositivo == "cuda" else PROVEEDORES_CPU)["rapidocr"])
                if r["proveedor"] != esperado or r.get("idioma") != "multilingüe":
                    raise sidecar.ErrorTrabajador("el trabajador chino no confirmó la configuración")
            elif dispositivo == "cuda" and r["proveedor"] != PROVEEDORES_CUDA[motor]:
                raise sidecar.ErrorTrabajador("el proveedor no confirmó el uso de CUDA")
            # PP variants identify the weights. RapidOCR owns their language mapping.
            motor_idioma = "rapidocr" if motor in sidecar.CHINOS_PP else motor
            if idioma != "auto" and r.get("idioma") != resolver(motor_idioma, idioma):
                raise sidecar.ErrorTrabajador("el motor no confirmó la configuración de idioma")
            if perfil and (r["proveedor"] != proveedor or
                           registro.residentes[motor, dispositivo].meta.get("instalacion") != instalacion):
                raise sidecar.ErrorTrabajador("la instalación OCR cambió tras validar el perfil")
            texto = r.get("texto")
            if not isinstance(texto, str) or r.get("chars", len(texto)) != len(texto):
                raise ErrorOCR(f"respuesta OCR incompleta en la página {numero}")
            if documento is not None:
                try:
                    if regional:
                        texto = documento.add(pagina, texto, r, registro=registro,
                                              timeout=timeout, cancelar=_comprobar_cancelacion)
                    else:
                        texto = documento.add(pagina, texto, motor, r)
                except (KeyError, TypeError, ValueError, ArithmeticError, IndexError):
                    raise ErrorOCR(f"evidencia OCR inválida en la página {numero}") from None
            aviso = "" if texto.strip() else "página sin texto reconocido"
            origen = "ocr"
            if nativo:
                # Cada línea reconocida cubre una sola aparición nativa.
                lineas = Counter(s.strip().casefold() for s in texto.splitlines())
                faltan = []
                for linea in nativo.splitlines():
                    clave = linea.strip().casefold()
                    if lineas[clave]:
                        lineas[clave] -= 1
                    elif clave:
                        faltan.append(linea)
                if faltan:
                    origen = "mixto"
                    texto = "\n".join([*faltan, texto]).rstrip()
                aviso = "capa nativa y OCR, revisa el texto y su orden"
            textos.append(texto)
            filas.append(dict(pagina=numero, caracteres=len(texto), motor=motor, origen=origen,
                              dispositivo=dispositivo, proveedor=r["proveedor"],
                              modelo=r.get("modelo"), idioma=r.get("idioma"),
                              version=r.get("version"), providers=r.get("providers"),
                              ms=r.get("ms"), aviso=aviso, veredicto="aviso" if aviso else "ok"))
        if registro is not None and any(t.sobrantes() for t in registro.residentes.values()):
            raise ErrorOCR("el trabajador OCR produjo archivos adicionales")
    return (textos if por_pagina else "\n\f\n".join(textos)), filas, perfil


class _RegistroChino(sidecar.Registro):
    """Run one variant per process under an exclusive GPU reservation."""

    def admitir(self, motor, mpx, dispositivo="cuda"):
        if motor == "v6":
            return super().admitir(motor, mpx, dispositivo)
        if dispositivo == "cpu":
            return sidecar.Decision("admitir", "CPU", 0, None, 0, mpx, motor, float("inf"))
        # No fitted memory curve for sharing. _historico reserves the card
        # and closes the previous worker before loading each variant.
        libre = self.vram_libre()
        minimo = gpu.CHINO_PP_MIN_MIB if motor in sidecar.CHINOS_PP else gpu.LIBRE_MIN_MIB
        if self.residentes:
            minimo = self.margen_mib
        ok = libre is not None and libre >= minimo
        return sidecar.Decision("admitir" if ok else "rechazar", "GPU exclusiva", None,
                                libre, minimo, mpx, motor, float("inf") if ok else 0)


def _historico(paginas, variante, dispositivo, timeout):
    motores = _CONSENSO if variante == "consenso" else (variante,)
    lecturas = {}
    for motor in motores:
        _comprobar_cancelacion()
        textos, filas, _ = _leer(paginas, motor, dispositivo, timeout, None, por_pagina=True)
        if motor == motores[0]:
            principal, detalles = textos, filas
        else:
            lecturas[motor] = textos
            for original, segunda in zip(detalles, filas, strict=True):
                if original["origen"] != "nativo":
                    original.setdefault("comparado_con", []).append(
                        {k: segunda[k] for k in ("motor", "modelo", "proveedor", "version", "ms")})
    if variante == "consenso":
        for i, fila in enumerate(detalles):
            if fila["origen"] == "nativo":
                continue
            _comprobar_cancelacion()
            diferencias = comparar(principal[i], {m: paginas_motor[i] for m, paginas_motor in lecturas.items()})
            fila["discrepancias"] = diferencias
            if diferencias:
                fila["veredicto"] = "aviso"
                fila["aviso"] = (fila["aviso"] + " Revisa las discrepancias del consenso.").strip()
    return "\n\f\n".join(principal), detalles, None


def _procesar(paginas, motor, dispositivo, timeout, perfil_ppp, por_filas=False, idioma="auto", ppp=200,
              chino_historico=None, documento=None, *, reservas_cuda=None):
    def ejecutar(equipo):
        if documento is not None:
            documento.restart()
            if isinstance(documento, DocumentoHistorico):
                return _leer(paginas, "rapidocr", equipo, timeout, None,
                             idioma=idioma, documento=documento)
            return _leer(paginas, chino_historico or "v6", equipo, timeout, None,
                         idioma=idioma, documento=documento)
        if chino_historico:
            return _historico(paginas, chino_historico, equipo, timeout)
        return _leer(paginas, motor, equipo, timeout, perfil_ppp, por_filas, idioma, ppp)

    aviso = ""
    if dispositivo != "cpu" and any(p.imagen for p in paginas):
        try:
            if motor not in PROVEEDORES_CUDA:
                raise gpu.GpuOcupada(f"CUDA no está habilitada para {motor}")
            if motor != "rapidocr" and dispositivo == "auto":
                raise gpu.GpuOcupada(f"para usar CUDA con {motor} indica --dispositivo cuda")
            chino_pp = (isinstance(documento, Documento) or chino_historico in sidecar.CHINOS_PP
                        or (not chino_historico and documento is None and motor == "rapidocr"
                            and idioma.startswith("zh-")))
            if reservas_cuda is not None and dispositivo == "cuda":
                # La segunda lectura comparte la reserva hasta terminar el documento.
                aviso = reservas_cuda.enter_context(_tarjeta(chino_pp=chino_pp))
                return (*ejecutar("cuda"), aviso)
            with _tarjeta(chino_pp=chino_pp) as aviso:
                return (*ejecutar("cuda"), aviso)
        except sidecar.TiempoAgotado:
            raise
        except (gpu.GpuOcupada, sidecar.ErrorTrabajador) as exc:
            if dispositivo == "cuda":
                raise
            aviso = f"Se usó CPU. {exc}"
    return (*ejecutar("cpu"), aviso)


def _cotejar_capa(tsv, capa, *, desordenadas=None, orden_texto=None):
    """Check character counts and flag changes in digit or text order."""
    from unicodedata import normalize

    def caracteres(texto):
        return Counter(c for c in normalize("NFKC", texto) if not c.isspace())

    if not tsv.is_file() or tsv.stat().st_size > _MAX_BYTES:
        raise ErrorOCR("falta el registro de palabras del PDF buscable o excede el límite")
    numeros = list(capa)
    palabras = {}
    cuentas = {}
    with tsv.open(encoding="utf-8-sig") as datos:
        if not datos.readline().startswith("level\tpage_num\t"):
            raise ErrorOCR("registro de palabras no válido")
        for linea in datos:
            campos = linea.rstrip("\r\n").split("\t", 11)
            if len(campos) != 12 or not campos[1].isdecimal() or len(campos[1]) > 4:
                raise ErrorOCR("registro de palabras incompleto")
            indice = int(campos[1]) - 1
            if campos[0] == "1" and indice == len(palabras) and indice < len(numeros):
                numero = numeros[indice]
                palabras[numero] = 0
                cuentas[numero] = Counter()
                pagina = normalize("NFKC", capa[numero])
                cifras = filter(str.isdecimal, pagina)
                secuencia = (c for c in pagina if not c.isspace())
            elif indice < 0 or indice != len(palabras) - 1 or campos[0] not in ("2", "3", "4", "5"):
                raise ErrorOCR("paginación de palabras no válida")
            elif campos[0] == "5" and campos[-1].strip():
                numero = numeros[indice]
                palabras[numero] += 1
                cuentas[numero].update(caracteres(campos[-1]))
                if orden_texto is not None and numero not in orden_texto:
                    palabra = normalize("NFKC", campos[-1])
                    if any(next(secuencia, None) != c for c in palabra if not c.isspace()):
                        orden_texto.add(numero)
                # PDF readers can change column order. Keep the result for
                # review and report only the source page, never its digits.
                if desordenadas is not None and numero not in desordenadas:
                    digitos = filter(str.isdecimal, normalize("NFKC", campos[-1]))
                    if any(next(cifras, None) != d for d in digitos):
                        desordenadas.add(numero)
    for numero, texto in capa.items():
        if cuentas.get(numero) != caracteres(texto):
            raise ErrorOCR(f"la capa buscable no coincide con el OCR en la página {numero}")
    return palabras


def _buscable(paginas, carpeta, ppp, timeout, idioma="auto"):
    """Tesseract genera el PDF completo en privado. Ghostscript relee cada página."""
    if any(p.imagen is None or p.nativo for p in paginas):
        raise ErrorOCR("el PDF contiene texto nativo. Usa --forzar-ocr para rasterizarlo")
    exe = sidecar.buscar_tesseract()
    if not exe:
        raise ErrorOCR("falta Tesseract para crear el PDF buscable")
    # Los pesos del entorno OCR pueden estar separados de la fuente PDF.
    local = Path(python_ocr("tesseract")).parent.parent / "tessdata"
    fuentes = [local, exe.parent / "tessdata"]
    if os.environ.get("TESSDATA_PREFIX"):
        fuentes.insert(1, Path(os.environ["TESSDATA_PREFIX"]).absolute())
    if os.name != "nt":
        fuentes.extend(sorted(Path("/usr/share/tesseract-ocr").glob("*/tessdata")))
        fuentes.append(Path("/usr/share/tessdata"))
    datos = carpeta / "tessdata"
    datos.mkdir()
    lenguas = resolver("tesseract", idioma)
    archivos = [f"{codigo}.traineddata" for codigo in lenguas.split("+")]
    for archivo in [*archivos, "pdf.ttf"]:
        recurso = next((d / archivo for d in fuentes if (d / archivo).is_file()), None)
        if not recurso:
            raise ErrorOCR(f"falta Tesseract con el recurso {archivo}")
        shutil.copyfile(recurso, datos / archivo)
    lista = "".join(p.imagen.relative_to(carpeta).as_posix() + "\n" for p in paginas)
    (carpeta / "lista.txt").write_text(lista, encoding="ascii", newline="\n")
    version = invocacion.ejecutar([str(exe), "--version"], cwd=str(carpeta), timeout=timeout)
    if not version.ok or not version.salida_txt.strip():
        raise ErrorOCR("no se pudo identificar Tesseract")
    resultado = invocacion.ejecutar(
        [str(exe), "lista.txt", "buscable", "--tessdata-dir", "tessdata", "--dpi", str(ppp),
         "-l", lenguas, "--psm", "3", "-c", "tessedit_create_pdf=1",
         "-c", "tessedit_create_tsv=1"],
        cwd=str(carpeta), timeout=timeout)
    _comprobar_cancelacion()
    pdf = carpeta / "buscable.pdf"
    if resultado.agotado:
        raise ErrorOCR("se agotó el tiempo al crear el PDF buscable")
    if not resultado.ok or not pdf.is_file() or pdf.stat().st_size > _MAX_BYTES:
        raise ErrorOCR("Tesseract no produjo un PDF válido de hasta 256 MiB")
    capa = ocr_pdf.texto_buscable(pdf, [p.numero for p in paginas], timeout)
    desordenadas, orden_texto = set(), set()
    palabras = _cotejar_capa(carpeta / "buscable.tsv", capa, desordenadas=desordenadas,
                             orden_texto=orden_texto)
    filas = []
    for numero, texto in capa.items():
        aviso = "" if texto.strip() else "página sin texto reconocido"
        if numero in desordenadas:
            aviso = f"Página {numero}: el orden de las cifras del PDF difiere del OCR. Revisa el original."
        elif numero in orden_texto:
            aviso = f"Página {numero}: el orden del texto del PDF difiere del OCR. Revisa el original."
        if idioma.startswith("zh-"):
            aviso = (aviso + " PDF en chino experimental. Comprueba espacios y líneas omitidas "
                     "con el original.").strip()
        filas.append(dict(pagina=numero, caracteres=len(texto), palabras=palabras[numero],
                          motor="tesseract", origen="ocr",
                          dispositivo="cpu", proveedor="CPU", modelo="tesseract", idioma=lenguas,
                          version=version.salida_txt.splitlines()[0], aviso=aviso,
                          veredicto="aviso" if aviso else "ok"))
    return pdf, filas


def _publicar(destino: Path, texto: str | Path):
    # Temporal en el mismo volumen. Windows rename y POSIX link fallan
    # atómicamente si otro escritor crea el destino durante la conversión.
    temporal = tempfile.NamedTemporaryFile(dir=destino.parent, delete=False)
    try:
        with temporal:
            if isinstance(texto, Path):
                with texto.open("rb") as pdf:
                    shutil.copyfileobj(pdf, temporal)
            else:
                temporal.write(texto.encode("utf-8"))
        _comprobar_cancelacion()
        if os.name == "nt":
            os.rename(temporal.name, destino)
        else:
            os.link(temporal.name, destino)
    finally:
        Path(temporal.name).unlink(missing_ok=True)


OPCIONES_REVISION = ("revision_chino", "contrastar_chino")
CHINO_V2 = ("rapido", "medio", "libro", "libro-medio")
GIROS_CHINO = ("0", "90", "180", "270", "auto")
OPCIONES = ("motor", "dispositivo", "ppp", "paginas", "forzar_ocr",
            "perfil_local", "por_filas", "completar_texto", "idioma", "chino_historico",
            "perfil_documental", "salida_json", "chino_v2", "giro_chino",
            "verificar_cobertura", "recuperar_omisiones")


def ruta_libro(salida):
    return str(Path(salida).with_suffix(".libro.txt"))


def rutas_revision(salida, salida_json=None):
    """Destinos compartidos por la admisión MCP y la publicación del visor."""
    txt = Path(salida)
    return (str(txt.with_suffix(".json")) if salida_json is None else salida_json,
            str(txt.with_suffix(".html")))


def validar(entrada, salida, *, motor="rapidocr", dispositivo="auto", timeout=120.0,
            ppp=200, paginas=None, forzar_ocr=False, perfil_local=False,
            por_filas=False, completar_texto=False, idioma="auto", chino_historico=None,
            perfil_documental=None, salida_json=None, verificar_cobertura=None, recuperar_omisiones=None,
            revision_chino=False, contrastar_chino=False, chino_v2=None, giro_chino=None,
            experimental=None, campo_agn=None):
    """Validación previa de CLI, MCP y vigilancia, sin acceso al disco."""
    if (not isinstance(motor, str) or not isinstance(dispositivo, str)
            or type(ppp) is not int or (paginas is not None and not isinstance(paginas, str))
            or any(type(v) is not bool for v in (forzar_ocr, perfil_local, por_filas, completar_texto))):
        raise ValueError("tipo de opción OCR no válido")
    if experimental is not None or campo_agn is not None:
        perfil_documental, chino_v2, giro_chino, salida_json, dispositivo = configurar(
            experimental, campo_agn, salida, perfil_documental, chino_v2, giro_chino,
            salida_json, dispositivo, verificar_cobertura, recuperar_omisiones)
    ext = formatos.normaliza(Path(entrada).suffix)
    formato = Path(salida).suffix.lower()
    if ext not in _FIRMAS or formato not in (".txt", ".pdf"):
        raise ValueError("OCR admite PNG, JPEG o PDF como entrada y TXT o PDF como salida")
    if formato == ".pdf" and (motor != "tesseract" or dispositivo == "cuda" or perfil_local):
        raise ValueError("PDF buscable requiere --motor tesseract en CPU sin --perfil-local")
    if por_filas and motor == "tesseract":
        raise ValueError("--por-filas requiere RapidOCR, PaddleOCR o EasyOCR")
    if completar_texto and (ext != "pdf" or formato != ".txt" or forzar_ocr):
        raise ValueError("--completar-texto requiere PDF a TXT sin --forzar-ocr")
    if paginas is not None and ext != "pdf":
        raise ValueError("--paginas solo se admite para PDF")
    if forzar_ocr and ext != "pdf":
        raise ValueError("--forzar-ocr solo se admite para PDF")
    limites = ocr_pdf.intervalo(paginas) if paginas is not None else None
    if motor not in ENTORNOS or dispositivo not in DISPOSITIVOS:
        raise ValueError("motor o dispositivo OCR desconocido")
    resolver(motor, idioma)
    if type(revision_chino) is not bool or type(contrastar_chino) is not bool:
        raise ValueError("opciones de revisión no válidas")
    if giro_chino is not None and (chino_v2 is None or giro_chino not in GIROS_CHINO):
        raise ValueError("--giro-chino requiere --chino-v2 y un giro válido")
    if chino_v2 is not None:
        if chino_v2 not in CHINO_V2:
            raise ValueError("modo de --chino-v2 desconocido")
        if contrastar_chino or chino_historico is not None or perfil_documental not in (None, "chino_auto"):
            raise ValueError("--chino-v2 requiere chino_auto, sin --chino-historico ni --contrastar-chino")
        perfil_documental = "chino_auto"
    if contrastar_chino and not revision_chino:
        raise ValueError("--contrastar-chino requiere --revision-chino")
    if revision_chino:
        if perfil_documental is None:
            perfil_documental = "chino_auto"
        if perfil_documental not in PERFILES_CHINOS:
            raise ValueError("--revision-chino requiere un perfil chino")
    if salida_json is not None:
        if (not isinstance(salida_json, str) or "\x00" in salida_json
                or Path(salida_json).suffix.lower() != ".json" or perfil_documental is None):
            raise ValueError("--salida-json requiere una ruta .json nueva y "
                             "--perfil-documental, --revision-chino o --chino-v2")
    if perfil_documental is not None:
        if perfil_documental not in PERFILES:
            raise ValueError("perfil documental desconocido")
        if chino_historico is not None and (
                perfil_documental not in ("chino_historico", "chino_registros")
                or chino_historico not in sidecar.CHINOS_PP):
            raise ValueError("solo los perfiles histórico y registros admiten variantes PP")
    regional = perfil_documental in PERFILES_HISTORICOS
    for opcion in (verificar_cobertura, recuperar_omisiones):
        if opcion is not None and (not regional or type(opcion) is not bool):
            raise ValueError("Cobertura y recuperación requieren booleanos y un perfil regional")
    if regional:
        if motor != "rapidocr" or formato != ".txt" or perfil_local or por_filas or completar_texto:
            raise ValueError("Los perfiles regionales requieren RapidOCR a TXT sin ajustes de filas o capa")
    elif chino_historico is not None or perfil_documental is not None:
        if chino_historico is not None and chino_historico not in CHINO_HISTORICO:
            raise ValueError("variante de chino histórico desconocida")
        if motor != "rapidocr" or formato != ".txt" or perfil_local or por_filas or completar_texto:
            raise ValueError("OCR chino requiere TXT y motor predeterminado, sin "
                             "--perfil-local, --por-filas ni --completar-texto")
        if idioma != "auto" and not idioma.startswith("zh-"):
            raise ValueError("OCR chino requiere auto o un idioma chino")
    if (type(timeout) not in (int, float) or not 0 < timeout <= threading.TIMEOUT_MAX
            or not 72 <= ppp <= 400):
        raise ValueError("se requiere un tiempo positivo y una resolución de 72 a 400 ppp")
    return ext, formato, limites


def reconocer_trabajo(fx, entrada, salida, opciones, timeout, *, detalle=False):
    """Resumen limitado para bitácoras. No propagar texto ni errores del motor."""
    try:
        info = reconocer(fx, entrada, salida, timeout=timeout, **opciones)
    except Denegado:
        raise
    except FileExistsError:
        return dict(ok=False, motivo="el destino ya existe")
    except InterruptedError:
        return dict(ok=False, motivo="OCR cancelado")
    except (ValueError, ErrorOCR):
        return dict(ok=False, motivo="no se pudo validar la entrada o la salida OCR")
    except (sidecar.ErrorTrabajador, gpu.GpuOcupada):
        return dict(ok=False, motivo="OCR no disponible, revisa el motor y el dispositivo")
    except Exception:
        return dict(ok=False, motivo="no se pudo completar el OCR")
    aviso = info["aviso"]
    if info["motivo_alternativa"]:
        aviso = "Se usó CPU como alternativa. " + aviso.removeprefix(info["motivo_alternativa"]).strip()
    resumen = {}
    for key in ("ruta_revision", "alertas_revision", "contraste_chino", "dispositivo_contraste",
                "proveedor_contraste", "perfil_documental", "ruta_json", "regiones", "regiones_para_revision",
                "regiones_reintentadas", "paginas_sin_contraste", "paginas_con_alertas",
                "experimental", "propuestas", "revisadas", "chino_v2", "giro_chino", "ruta_libro"):
        if key in info:
            resumen[key] = info[key]
    if "chino_historico" in info:
        resumen["chino_historico"] = info["chino_historico"]
        if info["chino_historico"] == "consenso":
            resumen["paginas_con_discrepancias"] = [
                f["pagina"] for f in info["paginas"] if f.get("discrepancias")]
    if detalle:
        filas = info["paginas"]
        resumen.update(
            alternativa_cpu=bool(info["motivo_alternativa"]),
            texto_nativo=any(p["origen"] in ("nativo", "mixto") for p in filas),
            paginas_nativas=sum(p["origen"] == "nativo" for p in filas),
            paginas_mixtas=sum(p["origen"] == "mixto" for p in filas),
            paginas_con_aviso=[p["pagina"] for p in filas if p.get("aviso")],
            dispositivo_pedido=info["dispositivo_pedido"],
        )
    return dict(ok=True, ruta_salida=salida, paginas=len(info["paginas"]), **resumen,
                aviso=aviso.strip(), idioma_pedido=info.get("idioma_pedido", "auto"),
                **{k: info[k] for k in ("motor", "dispositivo", "veredicto", "caracteres")})


def reconocer(fx: nucleo.FileX, entrada: str, salida: str, *, motor="rapidocr",
              dispositivo="auto", timeout=120.0, ppp=200, paginas: str | None = None,
              forzar_ocr=False, perfil_local=False, por_filas=False, completar_texto=False,
              idioma="auto", chino_historico=None, perfil_documental=None, salida_json=None,
              verificar_cobertura=None, recuperar_omisiones=None,
              revision_chino=False, contrastar_chino=False, chino_v2=None, giro_chino=None,
              experimental=None, campo_agn=None) -> dict:
    """Devuelve metadatos sin transcripción. El plazo se aplica por invocación."""
    ext, formato, limites = validar(
        entrada, salida, motor=motor, dispositivo=dispositivo, timeout=timeout,
        revision_chino=revision_chino, contrastar_chino=contrastar_chino,
        chino_v2=chino_v2, giro_chino=giro_chino,
        ppp=ppp, paginas=paginas, forzar_ocr=forzar_ocr, perfil_local=perfil_local,
        por_filas=por_filas, completar_texto=completar_texto, idioma=idioma,
        chino_historico=chino_historico, perfil_documental=perfil_documental, salida_json=salida_json,
        verificar_cobertura=verificar_cobertura, recuperar_omisiones=recuperar_omisiones,
        experimental=experimental, campo_agn=campo_agn)
    if experimental:
        perfil_documental, chino_v2, giro_chino, salida_json, dispositivo = configurar(
            experimental, campo_agn, salida, perfil_documental, chino_v2, giro_chino,
            salida_json, dispositivo, verificar_cobertura, recuperar_omisiones)
        if perfil_documental in PERFILES_HISTORICOS:
            recuperar_omisiones = False
    _comprobar_cancelacion()
    if chino_v2:
        perfil_documental = "chino_auto"
        giro_chino = giro_chino or "0"
    if revision_chino:
        perfil_documental = perfil_documental or "chino_auto"
        salida_json, salida_html = rutas_revision(salida, salida_json)
    origen, destino = fx._resolver(entrada, salida)
    rutas = [(salida, destino)]
    if salida_json:
        rutas.append((salida_json, fx._resolver(entrada, salida_json)[1]))
    if revision_chino:
        rutas.append((salida_html, fx._resolver(entrada, salida_html)[1]))
    libro = ruta_libro(salida) if chino_v2 in ("libro", "libro-medio") else None
    if libro:
        rutas.append((libro, fx._resolver(entrada, libro)[1]))
    revision = {}

    def comprobar():
        _comprobar_cancelacion()
        for pedida, resuelta in rutas:
            if fx._resolver(entrada, pedida) != (origen, resuelta):
                raise Denegado()

    with ExitStack() as reservas:
        for _, ruta in rutas:
            if not os.path.isfile(origen) or not os.path.isdir(os.path.dirname(ruta)):
                raise Denegado()
            if os.path.lexists(ruta):
                raise FileExistsError()
            if not nucleo._reservar_destino(ruta):
                raise ErrorOCR("otra conversión ya está escribiendo esa ruta de salida")
            reservas.callback(nucleo._soltar_destino, ruta)
        with tempfile.TemporaryDirectory(prefix="filex-ocr-") as tmp:
            numeradas = _preparar(fx, entrada, Path(tmp), ext, ppp, timeout, limites,
                                  forzar_ocr, completar_texto, color=perfil_documental in PERFILES_HISTORICOS)
            if perfil_documental:
                primera, ultima = limites or (1, len(numeradas))
                if (not 0 < len(numeradas) <= ocr_pdf.MAX_PAGINAS
                        or [p.numero for p in numeradas] != list(range(primera, ultima + 1))):
                    raise ErrorOCR("intervalo de páginas incompleto")
                if any(p.imagen and max(sidecar.dimensiones(str(p.imagen))) > ocr_pdf.MAX_LADO
                       for p in numeradas):
                    raise ErrorOCR("dimensiones de imagen no admitidas")
            documento = None
            fuente = Path(tmp) / f"entrada.{ext}"
            if revision_chino:
                from . import visor_chino
                visor_chino.comprobar_tamano(numeradas)
            if perfil_documental in PERFILES_HISTORICOS:
                documento = DocumentoHistorico(fuente, perfil_documental, idioma, ppp,
                                               verificar_cobertura, recuperar_omisiones)
            elif perfil_documental:
                documento = Documento(fuente, perfil_documental, idioma, ppp)
            if chino_v2:
                documento.chino_v2 = chino_v2
                documento.giro_chino = giro_chino
            if formato == ".pdf":
                texto, filas = _buscable(numeradas, Path(tmp), ppp, timeout, idioma)
                perfil = None
                aviso = ""
            else:
                texto, filas, perfil, aviso = _procesar(
                    numeradas, motor, dispositivo, timeout, ppp if perfil_local else None,
                    por_filas, idioma, ppp, chino_historico, documento,
                    reservas_cuda=reservas if experimental else None)
            comprobar()
            if documento is None:
                _publicar(Path(destino), texto)
            else:
                outputs = [(Path(destino), texto.encode())]
                if salida_json:
                    datos = documento.encode(numeradas, texto)
                    if experimental:
                        datos, revision = anotar(datos, numeradas, experimental, campo_agn,
                                                 Path(tmp), timeout, dispositivo)
                    outputs.append((Path(rutas[1][1]), datos))
                if revision_chino:
                    otra = None
                    contraste = {}
                    if contrastar_chino and any(p.imagen for p in numeradas):
                        variante = "v6" if chino_historico == "v6-server" else "v6-server"
                        otro = Documento(fuente, perfil_documental, idioma, ppp)
                        lectura, filas_extra, _, aviso_extra = _procesar(
                            numeradas, motor, dispositivo, timeout, None, idioma=idioma,
                            ppp=ppp, chino_historico=variante, documento=otro)
                        otra = otro.encode(numeradas, lectura)
                        usada = next(f for f in filas_extra if f["origen"] != "nativo")
                        contraste = dict(contraste_chino=variante, dispositivo_contraste=usada["dispositivo"],
                                         proveedor_contraste=usada["proveedor"])
                        if aviso_extra and aviso_extra != aviso:
                            contraste["aviso_contraste"] = aviso_extra
                    html, cantidad = visor_chino.crear(outputs[1][1], numeradas, otra)
                    outputs.append((Path(rutas[2][1]), html))
                    revision.update(ruta_revision=salida_html, alertas_revision=cantidad, **contraste)
                if libro:
                    outputs.append((Path(rutas[-1][1]), documento.libro().encode()))
                publish(fx, outputs, comprobar)
    inicio = next((f for f in filas if f["origen"] != "nativo"), filas[0])
    alternativa = aviso if dispositivo == "auto" and inicio["dispositivo"] == "cpu" else ""
    for fila in filas:
        fila.update(dispositivo_pedido=dispositivo,
                    motivo_alternativa="" if fila["origen"] == "nativo" else alternativa)
    avisos = dict.fromkeys(f["aviso"] for f in filas if f["aviso"])
    resumen = {}
    if isinstance(documento, DocumentoHistorico):
        resumen = documento.resumen()
        if not experimental:
            avisos["Perfil regional experimental. Coteja filas, cifras y firmas. Sin lector manuscrito especializado."] = None
        if resumen["paginas_sin_contraste"]:
            avisos["No se pudo contrastar con Tesseract en todas las páginas."] = None
    elif perfil_documental:
        avisos["Perfil chino experimental. Revisa el orden y las lecturas con el original."] = None
        if perfil_documental == "chino_manuscrito":
            avisos["Lectura literal sin modelo especializado en manuscritos."] = None
        if perfil_documental == "chino_registros":
            avisos["No se validaron nombres ni importes."] = None
    elif chino_historico and inicio["origen"] != "nativo":
        avisos["Chino histórico experimental. Revisa nombres, importes y orden de lectura."] = None
    if formato == ".txt" and inicio["motor"] == "tesseract" and idioma.startswith("zh-"):
        avisos["Revisa posibles líneas omitidas en chino. Contrasta con RapidOCR."] = None
    if formato == ".pdf" and ext == "pdf":
        avisos["PDF rasterizado en escala de grises."] = None
    if por_filas:
        avisos["Orden experimental por filas en las imágenes. Revisa las celdas y los importes."] = None
    if any(f["origen"] == "nativo" for f in filas):
        avisos["Se conservó el texto nativo. Si la capa está incompleta, usa --forzar-ocr."] = None
    if experimental:
        avisos["Segunda lectura experimental en JSON. Conservar el TXT base y revisar propuestas."] = None
        if revision["propuestas"] == 0:
            avisos["Sin propuestas experimentales para estas páginas."] = None
    aviso = " ".join(filter(None, [aviso, *avisos]))
    return dict(ok=True, veredicto="aviso" if aviso else "ok", aviso=aviso,
                motor=inicio["motor"], motor_pedido=motor, dispositivo_pedido=dispositivo,
                dispositivo=inicio["dispositivo"], idioma_pedido=idioma, idioma=inicio["idioma"],
                motivo_alternativa=alternativa,
                proveedor=inicio["proveedor"], modelo=inicio["modelo"], version=inicio["version"],
                caracteres=sum(f["caracteres"] for f in filas), paginas=filas, **resumen, **revision,
                **({"chino_historico": chino_historico} if chino_historico else {}),
                **({"perfil_documental": perfil_documental} if perfil_documental else {}),
                **({"chino_v2": chino_v2, "giro_chino": giro_chino} if chino_v2 else {}),
                **({"ruta_libro": libro} if libro else {}),
                **({"ruta_json": salida_json} if salida_json else {}),
                **({"perfil_local": perfil} if perfil_local else {}))
