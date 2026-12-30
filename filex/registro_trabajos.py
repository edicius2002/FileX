"""Estado, retención y persistencia de trabajos compartidos entre procesos."""

from __future__ import annotations

import json
import math
import os
import re
import threading
import time
import uuid
from collections import OrderedDict
from dataclasses import dataclass, field


#: Vocabulario de estado de SEP-1686. Se conserva aunque el mecanismo ya no
#: exista en el protocolo: es el que los clientes y los modelos reconocen.
TRABAJANDO, COMPLETADO, FALLIDO, CANCELADO = (
    "working", "completed", "failed", "cancelled")

#: Un `job_id` entra por la superficie —lo escribe el modelo o el usuario— y
#: aquí se usa para COMPONER NOMBRES DE FICHERO. `../` dentro de un `job_id`
#: sacaría el mando (y la lectura del trabajo) del directorio. Lista blanca,
#: denegar por defecto: es R1 aplicado a un identificador en vez de a una ruta.
_RE_JID = re.compile(r"^[0-9a-f]{6,64}$")


@dataclass
class Trabajo:
    id: str
    tipo: str
    estado: str = TRABAJANDO
    creado: float = field(default_factory=time.time)
    fin: float | None = None
    resultado: dict | None = None
    cancelar: threading.Event = field(default_factory=threading.Event)
    hilo: threading.Thread | None = None

    @property
    def ms(self) -> float:
        return ((self.fin or time.time()) - self.creado) * 1000


class Trabajos:
    """Registro de trabajos, **persistido en disco**.

    `PLAN-ORQUESTADOR.md` §5.3: *el fallo de origen es que el trabajo sobrevivió
    a quien lo esperaba*. Si el `job_id` solo vive en el proceso del servidor
    MCP, una caída o una reconexión reproducen exactamente el fallo que se
    quería arreglar. Un JSON por trabajo sirve además a la CLI, al watcher y a
    la API: **los cuatro frentes ven el mismo trabajo**.

    Conserva en memoria los activos, los que no se pueden recuperar y los
    últimos 64 cierres persistidos. La CLI conserva el hilo del trabajo recién
    iniciado y las consultas antiguas recuperan el resultado completo del JSON.
    """

    _RECIENTES = 64

    def __init__(self, directorio: str | None = None) -> None:
        self.dir = directorio or os.path.join(
            os.environ.get("TEMP") or "/tmp", "filex-trabajos")
        os.makedirs(self.dir, exist_ok=True)
        self._t: dict[str, Trabajo] = {}
        self._persistidos: OrderedDict[str, Trabajo] = OrderedDict()
        self._lock = threading.Lock()

    def _fichero(self, jid: str) -> str:
        return os.path.join(self.dir, f"{jid}.json")

    def nuevo(self, tipo: str) -> Trabajo:
        t = Trabajo(id=uuid.uuid4().hex[:12], tipo=tipo)
        self._registrar(t)
        return t

    def _registrar(self, t: Trabajo) -> None:
        """Allow a transport to durably reserve the ID before worker startup."""
        with self._lock:
            self._t[t.id] = t
        self.volcar(t)

    def get(self, jid: str) -> Trabajo | None:
        if not isinstance(jid, str):
            return None
        with self._lock:
            t = self._t.get(jid)
        if t is not None:
            return t
        d = self._leer(jid)
        if d is None:
            return None
        return Trabajo(id=d["job_id"], tipo=d.get("tipo", "?"),
                       estado=d.get("estado", FALLIDO),
                       creado=d.get("creado", 0.0), fin=d.get("fin"),
                       resultado=d.get("resultado"))

    def _leer(self, jid: str) -> dict | None:
        # Puede ser un registro anterior, de otra sesión o de otra superficie.
        # **Y aquí el `job_id` deja de ser un identificador y pasa a ser parte
        # de una ruta**, así que se filtra antes de tocar el disco: es el
        # predicado léxico de R1 sobre un identificador. Sin esto, un `job_id`
        # con `../` convierte `job` en un lector de JSON ajenos — la misma forma
        # del oráculo de existencia que R4 evita, con otro nombre.
        if not _RE_JID.fullmatch(jid):
            return None
        try:
            with open(self._fichero(jid), encoding="utf-8") as fh:
                d = json.load(fh)
            if (not isinstance(d, dict) or d.get("job_id") != jid
                    or d.get("estado", FALLIDO) not in (TRABAJANDO, COMPLETADO, FALLIDO, CANCELADO)
                    or not isinstance(d.get("tipo", "?"), str)):
                return None
            for campo in ("creado", "fin"):
                marca = d.get(campo, 0.0)
                if campo == "fin" and marca is None:
                    continue
                if type(marca) not in (int, float) or not math.isfinite(marca):
                    return None
            resultado = d.get("resultado")
            if resultado is not None and (not isinstance(resultado, dict)
                                          or not isinstance(resultado.get("fallos", []), list)):
                return None
        except (OSError, ValueError, OverflowError, RecursionError):
            return None
        return d

    @staticmethod
    def _registro(t: Trabajo) -> dict:
        return {"job_id": t.id, "tipo": t.tipo, "estado": t.estado,
                "creado": t.creado, "fin": t.fin, "resultado": t.resultado}

    def _retener_recientes(self, t: Trabajo) -> None:
        vencidos = []
        with self._lock:
            if self._t.get(t.id) is not t:
                return  # un huérfano leído de disco no es un trabajo local
            self._persistidos[t.id] = t
            for _ in range(len(self._persistidos)):
                if len(self._persistidos) <= self._RECIENTES:
                    break
                jid, anterior = self._persistidos.popitem(last=False)
                if anterior.hilo is not None and anterior.hilo.is_alive():
                    self._persistidos[jid] = anterior
                else:
                    vencidos.append(anterior)
        # Nunca retener el candado del registro durante E/S. Si el archivo
        # cambió o desapareció, mantenemos la única copia fiable en memoria.
        for anterior in vencidos:
            if self._leer(anterior.id) == self._registro(anterior):
                with self._lock:
                    if self._t.get(anterior.id) is anterior:
                        del self._t[anterior.id]

    def volcar(self, t: Trabajo) -> None:
        tmp = self._fichero(t.id) + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(self._registro(t), fh, ensure_ascii=False)
            # En Windows un lector del JSON puede impedir el reemplazo mientras
            # lo tiene abierto. Reintentar solo la publicación, hasta 150 ms.
            for demora in (0.01, 0.02, 0.04, 0.08):
                try:
                    os.replace(tmp, self._fichero(t.id))
                    break
                except PermissionError:
                    time.sleep(demora)
            else:
                os.replace(tmp, self._fichero(t.id))
        except OSError:
            return  # el disco no manda aquí
        if t.estado in (COMPLETADO, FALLIDO, CANCELADO):
            self._retener_recientes(t)

    def terminar(self, t: Trabajo, estado: str, resultado: dict) -> None:
        t.resultado, t.fin, t.estado = resultado, time.time(), estado
        self.volcar(t)
