"""Certificados de ejecución por motor. Sólo se importan informes de confianza.

La huella identifica la instalación, no autentica al autor del informe. Una
medición nunca crea aristas ni cambia los argumentos o el contrato de salida.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import sys
import tempfile
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from . import huella
from .grafo import NOMINAL, REAL
from .verificador import PUNTOS

ESQUEMA = 1
POSITIVOS = {"ok", "ok_parcial", "aviso"}
REINTENTAR = {"error", "fallo"}
_COBERTURA = {*PUNTOS, "4_alfa"}
_CAMPOS = {"veredicto", "motivo", "ms", "rc", "bytes", "cobertura",
           "muestra", "fecha", "importada"}


def directorio() -> Path:
    if os.environ.get("FILEX_CACHE_DIR"):
        return Path(os.environ["FILEX_CACHE_DIR"]).expanduser()
    base = os.environ.get("LOCALAPPDATA" if os.name == "nt" else "XDG_CACHE_HOME")
    return (Path(base) if base else Path.home() / ".cache") / "filex"


@lru_cache(maxsize=1)
def _comunes() -> dict:
    # La versión menor de Python se compara antes de reutilizar cualquier AST.
    return {nombre: huella.de_fichero(str(Path(__file__).with_name(nombre + ".py")))
            for nombre in ("certificacion", "contrato", "formatos", "gpu", "grafo",
                           "nucleo", "confinamiento", "trabajo")}


@lru_cache(maxsize=12)
def _binario(ruta, tamano, modificado, inodo):
    # Los atributos del fichero son parte de la clave de la caché en memoria.
    with open(ruta, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def entorno(motor) -> dict:
    if motor.nombre.startswith("doc_"):
        from .motor_contenedor import entorno as docker
        identidad = docker()["imagen_id"]
        if not identidad:
            raise ValueError("imagen de Docker sin identificar")
    else:
        st = os.stat(motor.ruta)
        identidad = _binario(motor.ruta, st.st_size, st.st_mtime_ns, st.st_ino)
    return dict(esquema=ESQUEMA, motor=motor.nombre, build=motor.build,
                sistema=sys.platform, arquitectura=platform.machine().lower(),
                python=f"{sys.version_info.major}.{sys.version_info.minor}",
                identidad=identidad, codigo={"comunes": _comunes().copy(),
                                             "adaptador": huella.de_motor(motor)})


def _ruta(firma: dict) -> Path:
    clave = hashlib.sha256(json.dumps(firma, sort_keys=True).encode()).hexdigest()
    return directorio() / f"{firma['motor']}-{clave}.json"


def _objeto(pares):
    obj = dict(pares)
    if len(obj) != len(pares):
        raise ValueError("clave duplicada en el informe")
    return obj


def _numero(valor):
    n = float(valor)
    if not math.isfinite(n):
        raise ValueError("número no finito en el informe")
    return n


def leer(ruta: Path) -> dict:
    with ruta.open("rb") as f:
        datos = f.read(4_000_001)
    if len(datos) > 4_000_000:
        raise ValueError("informe demasiado grande")
    try:
        obj = json.loads(datos, object_pairs_hook=_objeto,
                         parse_float=_numero, parse_constant=_numero)
    except (ValueError, RecursionError) as exc:
        raise ValueError("JSON de certificación no válido") from exc
    if not isinstance(obj, dict):
        raise ValueError("se esperaba un objeto JSON")
    return obj


def escribir(ruta: Path, datos: dict) -> None:
    ruta.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    f = tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=ruta.parent, delete=False)
    temporal = Path(f.name)
    try:
        with f:
            json.dump(datos, f, ensure_ascii=False, allow_nan=False, indent=2)
            f.write("\n")
        os.replace(temporal, ruta)
    finally:
        temporal.unlink(missing_ok=True)


def _medicion_valida(fila, origen, opciones):
    if not isinstance(fila, dict) or fila.keys() != _CAMPOS:
        return False
    v, ms, rc = fila["veredicto"], fila["ms"], fila["rc"]
    cobertura, muestra = fila["cobertura"], fila["muestra"]
    if (not isinstance(v, str) or v not in opciones or
            type(ms) not in (float, int) or not 0 <= ms < 1e10 or
            (rc is not None and type(rc) is not int) or
            type(fila["bytes"]) is not int or
            not isinstance(fila["motivo"], str) or
            not isinstance(fila["importada"], bool) or
            not isinstance(cobertura, dict) or
            (cobertura and cobertura.keys() != _COBERTURA) or
            any(type(x) is not bool for x in cobertura.values())):
        return False
    try:
        # Un escape Unicode aislado puede pasar json.loads y fallar al escribir
        # la segunda caché del lote, después de haber sustituido la primera.
        fila["motivo"].encode("utf-8")
        if datetime.fromisoformat(fila["fecha"]).tzinfo is None:
            return False
    except (TypeError, ValueError):
        return False

    esperada = f"muestra.{origen}"
    if v == "omitida":
        return rc is None and not cobertura and muestra == "" and ms == fila["bytes"] == 0
    if v in REINTENTAR:
        return (fila["bytes"] == 0 and muestra in ("", esperada)
                and (v == "error" or rc is not None))
    if rc != 0 or fila["bytes"] <= 0 or muestra != esperada or not cobertura:
        return False
    # El contrato da prioridad al aviso incluso si la cobertura es parcial.
    if v == "aviso":
        return bool(fila["motivo"].strip())
    return (v == "ok") == all(cobertura.values())


def _validar(motor, firma, perfil):
    if (not isinstance(perfil, dict) or perfil.get("entorno") != firma
            or type(perfil["entorno"]["esquema"]) is not int):
        raise ValueError(f"{motor.nombre}: entorno incompatible")
    filas = perfil.get("aristas")
    pares = {f"{a.origen}>{a.destino}": a for a in motor.aristas}
    if not isinstance(filas, dict) or filas.keys() != pares.keys():
        raise ValueError(f"{motor.nombre}: catálogo incompleto o desconocido")
    for par, a in pares.items():
        fila = filas[par]
        excluida = (a.origen == a.destino or
                    (a.origen, a.destino) in getattr(motor, "_MUERTAS", {}))
        opciones = {"omitida"} if excluida else POSITIVOS | REINTENTAR
        if not _medicion_valida(fila, a.origen, opciones):
            raise ValueError(f"{par}: medición no válida")
    return filas


def _anteriores(motor, firma):
    try:
        return _validar(motor, firma, leer(_ruta(firma)))
    except (ValueError, OSError):
        return {}


def aplicar(motor) -> None:
    """Superpone sólo los resultados concluyentes al descubrir el motor."""
    motor.certificados = {}
    try:
        # Evita leer y calcular el SHA-256 de todos los ejecutables cuando el
        # directorio sólo contiene perfiles de otros motores.
        if not any(directorio().glob(f"{motor.nombre}-*.json")):
            return
        filas = _anteriores(motor, entorno(motor))
    except (OSError, RuntimeError, ValueError):
        return  # Sin caché utilizable sigue funcionando el sondeo de referencia.
    motor.certificados = filas
    for i, a in enumerate(motor.aristas):
        fila = filas.get(f"{a.origen}>{a.destino}")
        if not fila or fila["veredicto"] in ("error", "omitida"):
            continue
        origen = "importada" if fila["importada"] else "local"
        estado = REAL if fila["veredicto"] in POSITIVOS else NOMINAL
        motor.aristas[i] = replace(a, estado=estado,
                                   evidencia=f"certificación {origen} ({fila['veredicto']})")


def procesar(fx, motores, *, timeout=60.0, repetir=False, importar=None, completar=False):
    """Valida todo el lote antes de instalar un informe de otro dispositivo."""
    from .certificacion import certificar
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("el tiempo debe ser positivo y finito")
    firmas = {m.nombre: entorno(m) for m in motores}
    compatibles = {}
    if importar is not None:
        if (not isinstance(importar, dict) or type(importar.get("esquema")) is not int
                or importar["esquema"] != ESQUEMA or not importar.get("motores")
                or not isinstance(importar["motores"], dict)):
            raise ValueError("esquema de informe desconocido")
        for m in motores:
            previo = importar["motores"].get(m.nombre)
            if completar and (previo is None or isinstance(previo, dict)
                              and previo.get("entorno") != firmas[m.nombre]):
                continue
            compatibles[m.nombre] = _validar(m, firmas[m.nombre], previo)

    informe = {"esquema": ESQUEMA, "motores": {}}
    for m in motores:
        firma = firmas[m.nombre]
        filas = {} if repetir else _anteriores(m, firma)
        recibidas = 0
        for par, fila in compatibles.get(m.nombre, {}).items():
            if completar and filas.get(par, {}).get("veredicto") in POSITIVOS | {"omitida"}:
                continue
            filas[par] = dict(fila, importada=True)
            recibidas += 1
        nuevas = {}
        if importar is None or completar:
            pendientes = {f"{a.origen}>{a.destino}" for a in m.aristas
                          if filas.get(f"{a.origen}>{a.destino}", {}).get("veredicto")
                          not in POSITIVOS | {"omitida"}}
            nuevas = certificar(fx, m.nombre, timeout=timeout, pares=pendientes) if pendientes else {}
            fecha = datetime.now(timezone.utc).isoformat(timespec="seconds")
            filas.update({k: dict(f, fecha=fecha, importada=False) for k, f in nuevas.items()})
        perfil = dict(entorno=firma, aristas=filas)
        _validar(m, firma, perfil)
        if nuevas or recibidas:
            escribir(_ruta(firma), perfil)
        informe["motores"][m.nombre] = dict(
            perfil, evaluadas=len(nuevas), reutilizadas=len(filas) - len(nuevas),
            resumen=dict(Counter(f["veredicto"] for f in filas.values())))
    return informe
