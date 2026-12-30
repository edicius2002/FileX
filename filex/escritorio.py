"""Private desktop adapter. Only the native host chooses roots and session."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys

from . import cerrojo, formatos, invocacion, ocr
from .nucleo import FileX, MOTIVO_OCUPADO, MOTIVO_NO_ES_FICHERO
from .confinamiento import Denegado
from .idiomas_ocr import IDIOMAS
from .servicio import ErrorLote, Servicio, Trabajos

MAX_LINE = 65536
MAX_INSPECT = 32
DESKTOP_POLL_MS = 150
WRITES = {"batch", "convert", "ocr"}
REQUIRED = {
    "inspect_batch": {"entradas"},
    "inspect": {"ruta"}, "list_targets": {"formato_origen"},
    "convert": {"entrada", "salida"}, "ocr": {"entrada", "salida"},
    "batch": {"entradas", "directorio_salida", "formato_destino"},
    "job": {"job_id"},
}
OPTIONAL = {
    "inspect_batch": set(),
    "inspect": set(), "list_targets": {"formato_destino"},
    "convert": {"formato_destino", "parametros", "timeout_s", "todas_las_paginas"},
    "ocr": set(ocr.OPCIONES + ocr.OPCIONES_REVISION),
    "batch": {"parametros", "reintentos"}, "job": {"accion", "pagina_fallos"},
}
ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
JOB = re.compile(r"[a-f0-9]{12}")


def _digest(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


class Registro(Trabajos):
    """One private directory per native session and ordered pair of roots."""

    def __init__(self, directory):
        super().__init__(str(directory))
        self.db = directory / "reservas.sqlite3"
        with closing(sqlite3.connect(self.db)) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS reservas "
                         "(id TEXT PRIMARY KEY, huella TEXT NOT NULL, trabajo TEXT UNIQUE NOT NULL)")

    def _registrar(self, t):
        # Servicio has checked the operation. Commit before exposing working
        # state or starting a thread. A failed INSERT must stop dispatch.
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("INSERT INTO reservas VALUES (?, ?, ?)", (*self.peticion, t.id))
        super()._registrar(t)

    def _buscar(self, ident):
        with closing(sqlite3.connect(self.db)) as conn:
            return conn.execute("SELECT huella, trabajo FROM reservas WHERE id=?",
                                (ident,)).fetchone()

    def ejecutar(self, service, msg):
        method, args, ident = msg["metodo"], msg["args"], msg["id"]
        if method not in WRITES | {"job"}:
            return service.despachar(method, args)
        # Serialize admission only. Workers run outside this lock. A second
        # process must not declare a job orphaned during the startup gap.
        lock = cerrojo.Candado("filex-desktop:" + self.dir)
        if not lock.tomar(espera=5):
            return {"error": "ocupado"}
        try:
            if method == "job":
                with closing(sqlite3.connect(self.db)) as conn:
                    known = conn.execute("SELECT 1 FROM reservas WHERE trabajo=?",
                                         (args["job_id"],)).fetchone()
                if not known:
                    return {"error": "desconocido"}
                return self._consultar(service, **args)

            fingerprint = _digest(msg)
            previous = self._buscar(ident)
            if previous:
                if previous[0] != fingerprint:
                    return {"error": "conflicto"}
                return self._consultar(service, previous[1])
            if method in WRITES:
                _validar_destinos(service, method, args)
            self.peticion = (ident, fingerprint)
            result = service.despachar(method, args)
            if "error" in result and (saved := self._buscar(ident)):
                return self._consultar(service, saved[1])
            return result
        finally:
            lock.soltar()

    def _consultar(self, service, job_id, **args):
        result = service.job(job_id, **args)
        if "error" in result:
            # Reserved, but the process disappeared before creating the job.
            return {"job_id": job_id, "estado": "failed", "incierto": True}
        if result.get("estado") == "failed":
            job = self.get(job_id)
            if result.get("huerfano") or (job and (job.resultado or {}).get("motivo")
                                          == "proceso_dueno_muerto"):
                result["incierto"] = True
        return result

    def cerrar(self):
        with self._lock:
            active = [t for t in self._t.values() if t.hilo and t.hilo.is_alive()]
        for t in active:
            t.cancelar.set()
        for t in active:
            invocacion.cancelar_hilo(t.hilo.ident)
            t.hilo.join()


def _validar_destinos(service, method, args):
    fx = service.fx
    if method == "batch":
        folder = fx.confinamiento.resolver(args["directorio_salida"], escritura=True)
        dst = formatos.normaliza(args["formato_destino"])
        if not formatos.conocido(dst) or not os.path.isdir(folder) or not os.access(folder, os.W_OK):
            raise Denegado()
        service.validar_destinos(args["entradas"], folder, dst, validar_entradas=True)
        return
    salida = args["salida"]
    if args.get("formato_destino") and not args.get("todas_las_paginas"):
        dst = formatos.normaliza(args["formato_destino"])
        if formatos.normaliza(os.path.splitext(salida)[1]) != dst:
            salida = os.path.splitext(salida)[0] + "." + dst
    if not fx.validar(args["entrada"], salida) or not os.access(os.path.dirname(salida), os.W_OK):
        raise Denegado()
    if os.path.lexists(salida):
        raise ErrorLote("destino_existente", 1)


class FileXEscritorio(FileX):
    def _un_salto(self, arista, entrada, destino_final, pedido, **opciones):
        # Only after FileX has opened and validated the input. The Windows
        # ImageMagick build otherwise rejects paths beyond MAX_PATH.
        if (os.name == "nt" and arista.motor == "imagemagick"
                and len(entrada.encode("utf-16-le")) >= 260 * 2
                and not entrada.startswith(("\\\\?\\", "\\\\.\\"))):
            if entrada.startswith("\\\\"):
                entrada = "\\\\?\\UNC\\" + entrada[2:]
            else:
                entrada = "\\\\?\\" + entrada
        return super()._un_salto(arista, entrada, destino_final, pedido, **opciones)

    def _publicar_archivo(self, origen, destino, *, exclusivo=True):
        return super()._publicar_archivo(origen, destino, exclusivo=True)


def abrir(lectura, escritura, estado, sesion):
    if not re.fullmatch("[a-f0-9]{32}", sesion):
        raise ValueError("invalid native session")
    inputs = lectura if isinstance(lectura, list) else [lectura]
    reads = [str(Path(p).resolve(strict=True)) for p in inputs]
    writes = [str(Path(escritura).resolve(strict=True))] if escritura else []
    state = Path(estado).resolve()
    if not reads or any(not p.is_dir() or p.is_relative_to(state) or state.is_relative_to(p)
                        for p in map(Path, reads + writes)):
        raise ValueError("select data folders separate from desktop state")
    key = _digest([sesion, reads, writes])
    directory = state / key
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    return Servicio(FileXEscritorio(reads, writes), Registro(directory), detalle_ocr=True)


def _valido(m, args):
    if not isinstance(m, str) or m not in REQUIRED or type(args) is not dict:
        return False
    if not REQUIRED[m] <= args.keys() <= REQUIRED[m] | OPTIONAL[m]:
        return False
    for k, v in args.items():
        if k == "entradas":
            if not isinstance(v, list) or not v or not all(_path(p) for p in v):
                return False
            if m == "inspect_batch" and len(v) > MAX_INSPECT:
                return False
        elif k in {"entrada", "salida", "directorio_salida", "ruta", "salida_json"}:
            if not _path(v):
                return False
        elif k in {"formato_origen", "formato_destino"}:
            if not isinstance(v, str) or not re.fullmatch(r"[a-zA-Z0-9]{1,16}", v):
                return False
        elif k == "job_id":
            if not isinstance(v, str) or not JOB.fullmatch(v):
                return False
        elif k == "accion":
            if v not in ("estado", "resultado", "cancelar"):
                return False
        elif k == "pagina_fallos":
            if type(v) is not int or v < 1:
                return False
        elif k == "parametros":
            if type(v) is not dict:
                return False
        elif k == "timeout_s":
            if type(v) not in (int, float) or not 0 < v <= 900:
                return False
        elif k == "reintentos":
            if type(v) is not int or not 0 <= v <= 2:
                return False
        elif k in {"todas_las_paginas", "forzar_ocr", "perfil_local", "por_filas",
                   "completar_texto", "verificar_cobertura", "recuperar_omisiones",
                   "revision_chino", "contrastar_chino"}:
            if type(v) is not bool:
                return False
        elif k == "ppp":
            if type(v) is not int:
                return False
        elif type(v) is not str:
            return False
    return True


def _path(v):
    return isinstance(v, str) and "\0" not in v and Path(v).is_absolute()


# Project metadata by field and type. Never forward engine output, free-form
# reasons, exception messages, recognized text or arbitrary nested dictionaries.
NUMBERS = set("n ms ms_motor inspect_ms sondeo_ms bytes ancho alto duracion_s n_imagenes "
              "paginas caracteres paginas_nativas paginas_mixtas fallidos convertidos pagina_fallida siguiente_pagina_fallos "
              "reintentos_realizados saltos canales frecuencia_hz bits".split())
FLAGS = set("ok posible tiene_alfa motor_detenido incierto huerfano alternativa_cpu texto_nativo".split())
STRINGS = set("job_id estado veredicto firma origen destino ruta_salida directorio_salida "
              "motor dispositivo dispositivo_pedido idioma_pedido perfil_documental patron".split())
LISTS = {"motores", "destinos", "camino", "evidencia", "primeras_rutas"}
REASONS = {
    "el destino ya existe": "destino_existente",
    "no se pudo validar la entrada o la salida OCR": "ocr_no_validado",
    "OCR no disponible, revisa el motor y el dispositivo": "ocr_no_disponible",
    "no se pudo completar el OCR": "ocr_fallido",
    MOTIVO_OCUPADO: "destino_ocupado",
    MOTIVO_NO_ES_FICHERO: "destino_ocupado",
    "otra conversión está escribiendo ya esa ruta de salida": "destino_ocupado",
    "ruta no accesible": "ruta_no_accesible",
    "tiempo_agotado": "tiempo_agotado",
    "motor_no_disponible": "motor_no_disponible",
    "el_motor_rechazo_la_conversion": "rechazo_del_motor",
    "verificacion_fallida": "verificacion_fallida",
    "sin_ruta_de_conversion": "sin_ruta_de_conversion",
}


def _metadata(data):
    result = {}
    for k, v in data.items():
        if ((k in NUMBERS and type(v) in (int, float) and math.isfinite(v))
                or (k in FLAGS and type(v) is bool) or (k in STRINGS and type(v) is str)
                or (k in LISTS and type(v) is list and all(type(i) is str for i in v))):
            result[k] = v
    if data.get("aviso") or data.get("aviso_cerrojo"):
        result["aviso"] = True
    if "paginas_con_aviso" in data:
        result["paginas_con_aviso"] = [n for n in data["paginas_con_aviso"] if type(n) is int]
    if "veredictos" in data:
        result["veredictos"] = {k: n for k, n in data["veredictos"].items()
                                if k in {"ok", "aviso", "ok_parcial", "fallo"} and type(n) is int}
    if data.get("motivo") in REASONS:
        result["motivo"] = REASONS[data["motivo"]]
    if "fallos" in data:
        result["fallos"] = [{"indice": f["indice"],
                             "motivo": REASONS.get(f.get("motivo"), "conversion_fallida")}
                            for f in data["fallos"]
                            if type(f.get("indice")) is int]
    if "sin_verificar" in data:
        result["sin_verificar"] = [
            {"paso": p["paso"], "controles": [k for k in p["controles"]
                                              if isinstance(k, str) and re.fullmatch(r"\d+_\w+", k)]}
            for p in data["sin_verificar"] if type(p.get("paso")) is int]
    if "hallazgos" in data:
        result["hallazgos"] = [
            h.split(":", 1)[0] for h in data["hallazgos"]
            if isinstance(h, str) and re.match(r"^\w+/[A-Za-z0-9_-]+:", h)]
    return result


def _inspeccion_breve(servicio, ruta):
    """One list row. Keep confinement and the same warnings as single inspection."""
    try:
        data = servicio.inspect(ruta)
        if "error" in data:
            return None
        metadata = _metadata(data)
        return {k: metadata[k] for k in ("firma", "ancho", "alto", "tiene_alfa", "aviso")
                if k in metadata}
    except Exception as exc:
        # A failed parser must not hide the rest of the selection.
        print(type(exc).__name__, file=sys.stderr)
        return None


def procesar(mensaje: dict, servicio: Servicio) -> dict:
    msg = mensaje if type(mensaje) is dict else {}
    ident = msg.get("id")
    valid_id = isinstance(ident, str) and ID.fullmatch(ident)
    header = {"version": 1, "id": ident if valid_id else ""}
    try:
        if (not valid_id or set(msg) != {"version", "id", "metodo", "args"}
                or type(msg["version"]) is not int or msg["version"] != 1
                or not _valido(msg["metodo"], msg["args"])):
            return dict(header, error="peticion_invalida")
        if not isinstance(servicio.trabajos, Registro) or servicio.fx.confinamiento is None:
            return dict(header, error="sin_sesion")
        if msg["metodo"] == "inspect_batch":
            items = [_inspeccion_breve(servicio, path) for path in msg["args"]["entradas"]]
            return dict(header, resultado={"elementos": items})
        result = servicio.trabajos.ejecutar(servicio, msg)
        if "error" in result:
            code = result["error"]
            if code not in ("conflicto", "desconocido", "ocupado"):
                code = "operacion_rechazada"
            return dict(header, error=code)
        metadata = _metadata(result)
        if metadata.get("estado") == "working" and "sondeo_ms" in metadata:
            metadata["sondeo_ms"] = min(metadata["sondeo_ms"], DESKTOP_POLL_MS)
        if msg["metodo"] == "inspect" and metadata.get("firma") in {"pdf", "png", "jpeg"}:
            # Supported settings only. Loading workers or weights belongs to an explicit job.
            metadata.update(motores_ocr=list(ocr.ENTORNOS), idiomas_ocr=list(IDIOMAS),
                            perfiles_ocr=list(ocr.PERFILES))
        return dict(header, resultado=metadata)
    except ErrorLote as exc:
        return dict(header, error=exc.codigo)
    except Denegado:
        return dict(header, error="operacion_rechazada")
    except Exception as exc:
        print(type(exc).__name__, file=sys.stderr)
        return dict(header, error="error_interno")


def _objeto(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate field")
    return obj


def _servir(service, source, sink):
    while line := source.readline(MAX_LINE + 1):
        msg = None
        if len(line) > MAX_LINE or not line.endswith(b"\n"):
            while line and not line.endswith(b"\n"):
                line = source.readline(MAX_LINE + 1)
        else:
            try:
                msg = json.loads(line.decode("utf8"), object_pairs_hook=_objeto)
                json.dumps(msg, allow_nan=False)
            except (ValueError, RecursionError):
                msg = None
        reply = procesar(msg, service)
        sink.write(json.dumps(reply, ensure_ascii=False, allow_nan=False).encode("utf8") + b"\n")
        sink.flush()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lectura", action="append", required=True)
    parser.add_argument("--escritura")
    for name in ("estado", "sesion"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    # Keep the original pipe private even if a dependency writes to stdout.
    with os.fdopen(os.dup(sys.stdout.fileno()), "wb") as sink:
        os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
        service = abrir(**vars(args))
        try:
            _servir(service, sys.stdin.buffer, sink)
        except BrokenPipeError:
            pass
        finally:
            service.trabajos.cerrar()


if __name__ == "__main__":
    main()
