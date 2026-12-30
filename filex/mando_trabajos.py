"""Canal de cancelación y candados de trabajos en curso.

El hilo del trabajo adquiere su propio candado. El vigilante del proceso
comparte el registro de hilos hasta que se retira el último trabajo.
"""

from __future__ import annotations

import contextlib
import os
import threading
import time

from . import cerrojo, invocacion
from .registro_trabajos import Trabajo, Trabajos, _RE_JID


#: Cada cuánto mira el vigilante si hay un mando de cancelación en el disco.
#: Es la mitad baja de la latencia de una cancelación entre procesos: la otra
#: mitad es lo que tarde el trabajo en cerrar su contrato.
INTERVALO_MANDO = 0.2

#: Cuánto se insiste en tomar el candado del trabajo antes de arrancar su hilo.
#: Normalmente es instantáneo; la espera existe porque `cerrojo.esta_libre()`
#: —que es como OTRO proceso pregunta si el dueño vive— toma y suelta el
#: candado, y sin espera un sondeo ajeno que cayera en ese instante dejaría al
#: trabajo corriendo sin candado, es decir, con pinta de huérfano.
ESPERA_CANDADO = 0.5

#: Sufijo del fichero de mando. Un fichero por trabajo y por orden.
SUFIJO_MANDO = ".cancelar"

#: Prefijo de la clave de candado de un trabajo. No es una ruta: `cerrojo`
#: resume el nombre con `sha256`, así que el directorio de candados no filtra
#: qué trabajos hay en curso.
PREFIJO_TRABAJO = "filex-trabajo:"

# ==========================================================================
# 1 bis. N10 — la cancelación deja de ser DE PROCESO
# ==========================================================================
#
# C34 cerró «cancelar de verdad» y declaró su propio alcance
# (`bench/cancelacion-y-servicio.md` §4.1):
#
#     «Es de PROCESO. El registro vive en la memoria de un `filex`. Cancelar un
#     trabajo leído del disco desde otro proceso no alcanza su `Popen`, y la
#     respuesta lo dice en vez de fingirlo: `motor_detenido: false`.»
#
# Es la MISMA FORMA que el cerrojo de destinos (trampa 26), y aquella se cerró
# en dos mitades que aquí vuelven a hacer falta las dos:
#
# **Mitad 1 — el MANDO.** Un fichero `<job_id>.cancelar` en el directorio de
# trabajos, que ya es el sitio donde las cuatro superficies se ven entre sí
# («los cuatro frentes ven el mismo trabajo»). Quien cancela lo escribe; el
# proceso dueño lo atiende con **un vigilante por proceso, no uno por trabajo**
# —un `scandir` cada `INTERVALO_MANDO`, no un hilo por conversión— y llama al
# `cancelar_hilo` de C34, que es el que ya sabe matar el árbol y el contenedor.
# El mando NO reimplementa la cancelación: la ALCANZA desde fuera del proceso.
#
# **Mitad 2 — la DETECCIÓN, que es la que faltaría si solo se hiciera lo obvio.**
# La lección de N-b y de P es que *un mecanismo que solo alcanza a quien coopera
# resuelve la mitad*: si el proceso dueño MURIÓ, no hay nadie que atienda el
# mando, y sin detección un trabajo `working` en el disco se queda `working`
# **para siempre** —MEDIDO, `bench/cancelacion-entre-procesos.md` §3—. Aquí la
# detección es un candado por trabajo, y usa exactamente el hueco para el que P
# construyó `filex/cerrojo.py`:
#
#     «Lo que necesita no es excluir, es saber si el dueño sigue vivo sin
#     preguntarle a nadie por su PID —que es lo que la trampa 31 dice que en
#     esta máquina no se puede hacer bien—: un trabajo retiene su candado
#     mientras vive, y `esta_libre()` responde por él.»
#
# El candado de rango de bytes **lo suelta el sistema operativo** cuando el
# proceso muere (MEDIDO por N-b: 551,9 µs tras un `taskkill /F`), así que
# «candado libre + disco dice `working`» es un huérfano, y lo es sin consultar
# un solo PID. `dueno()` da además el PID y el instante para el log, que es
# información para el humano y nunca la base de la decisión.
#
# **El trabajo no empieza a existir para el resto del mundo hasta que tiene su
# candado, y esa espera es la que hace que la detección no mienta.** Sin ella
# hay una ventana —trabajo ya escrito en el disco como `working`, candado
# todavía sin tomar— en la que otro proceso lo declararía huérfano siendo un
# trabajo recién nacido y perfectamente vivo. Es la misma familia que la ventana
# entre `Popen()` y el registro que C34 cerró dentro del cerrojo: **una
# detección con una ventana no es una detección, es un falso positivo con
# horario.** Ver `Servicio._arrancar` para por qué el candado se toma dentro del
# hilo y no fuera (afinidad de hilo del mutex, MEDIDO).

#: `FILEX_MANDO=0` apaga las dos mitades y devuelve el comportamiento exacto de
#: C34: cancelar desde otro proceso responde `motor_detenido: false`. Existe por
#: el mismo motivo que el `FILEX_CERROJO_MUTEX` de P —poder medir el antes y el
#: después DENTRO DE LA MISMA TANDA, que es la única comparación honesta en esta
#: máquina— y para que una prueba pueda fallar por el fallo que dice cubrir.
#: El defecto es el seguro.
def mando_activo() -> bool:
    return (os.environ.get("FILEX_MANDO") or "1").strip() != "0"


def clave_de(jid: str) -> str:
    """La clave de candado de un trabajo. **El único sitio que la acuña.**"""
    return PREFIJO_TRABAJO + jid


def fichero_mando(directorio: str, jid: str) -> str:
    """El fichero de mando de un trabajo, o `""` si el `job_id` no es válido."""
    if not _RE_JID.match(jid or ""):
        return ""
    return os.path.join(directorio, jid + SUFIJO_MANDO)


def pedir_mando(directorio: str, jid: str) -> bool:
    """Deja la orden de cancelar en el disco. Devuelve si se pudo escribir.

    Es la única escritura de este canal, y es **de un solo sentido**: quien
    cancela no espera respuesta por aquí. La respuesta es el estado del trabajo,
    que ya se publica en el disco y que las cuatro superficies ya leen.
    """
    f = fichero_mando(directorio, jid)
    if not f:
        return False
    try:
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(f"{os.getpid()}\t{int(time.time())}\n")
        return True
    except OSError:
        return False


def borrar_mando(directorio: str, jid: str) -> None:
    f = fichero_mando(directorio, jid)
    if not f:
        return
    try:
        os.remove(f)
    except OSError:
        pass


#: `(directorio de trabajos, job_id) -> (ident de hilo, Trabajo)`. Lo que este
#: proceso puede atender. Un mando de un trabajo que no está aquí no es nuestro.
_EN_CURSO: dict[tuple[str, str], tuple[int, Trabajo]] = {}
_CERROJO_MANDO = threading.Lock()
_VIGILANTE: threading.Thread | None = None


def _arrancar_vigilante() -> None:
    """Arranca el vigilante si no lo hay. **Se llama con `_CERROJO_MANDO` tomado.**"""
    global _VIGILANTE
    if _VIGILANTE is None:
        _VIGILANTE = threading.Thread(target=_vigilar, daemon=True,
                                      name="filex-mandos")
        _VIGILANTE.start()


def _vigilar() -> None:
    """Un `scandir` cada `INTERVALO_MANDO` mientras haya trabajos en curso.

    **Uno por proceso, no uno por trabajo**, y sin hilo cuando no hay nada que
    vigilar: el hilo nace con el primer trabajo y muere con el último. La
    decisión de morir se toma bajo el mismo cerrojo con el que se decide nacer,
    así que no hay ventana en la que un trabajo se registre contra un vigilante
    que ya estaba saliendo.
    """
    global _VIGILANTE
    while True:
        time.sleep(INTERVALO_MANDO)
        with _CERROJO_MANDO:
            items = list(_EN_CURSO.items())
            if not items:
                _VIGILANTE = None
                return
        pedidos: set[tuple[str, str]] = set()
        for d in {clave[0] for clave, _ in items}:
            try:
                with os.scandir(d) as it:
                    for e in it:
                        if e.name.endswith(SUFIJO_MANDO):
                            pedidos.add((d, e.name[:-len(SUFIJO_MANDO)]))
            except OSError:
                continue
        for clave, (ident, t) in items:
            if clave not in pedidos:
                continue
            # Las DOS cosas, igual que en `job(..., "cancelar")` dentro del
            # proceso: el `Event` cubre la ventana entre saltos, donde no hay
            # ningún `Popen` que matar, y `cancelar_hilo` mata el motor que esté
            # en vuelo ahora. Y el `Event` primero: si el hilo sale de
            # `communicate` entre las dos líneas, tiene que encontrarlo puesto o
            # el trabajo terminaría en `failed` en vez de en `cancelled`.
            t.cancelar.set()
            invocacion.cancelar_hilo(ident)


def tomar_candado(t: Trabajo):
    """El candado que dice «este trabajo sigue vivo». `None` si no hay vía.

    No se hace `raise` si no se puede tomar: un trabajo tiene que poder correr
    aunque el directorio de candados no se deje escribir. Lo que NO se hace es
    callarlo — `convert` devuelve el aviso —, porque degradar en silencio es la
    trampa 13 y aquí la degradación es invisible desde fuera: un trabajo sin
    candado tiene la misma pinta que un huérfano.
    """
    if not mando_activo():
        return None
    c = cerrojo.Candado(clave_de(t.id), metadatos=f"{t.tipo}\t{t.id}")
    return c if c.tomar(espera=ESPERA_CANDADO) else None


@contextlib.contextmanager
def en_curso(trabajos: Trabajos, t: Trabajo, candado):
    """Todo el andamiaje de un trabajo en vuelo, atado a su `with`.

    Tres cosas que antes estaban sueltas por el código y había que acordarse de
    hacer en cada clase de trabajo:

    1. `invocacion.hilo_de()` — el rastro del hilo, borrado pase lo que pase
       (N11: era un `finally` copiado en dos sitios).
    2. El registro del mando — lo que hace al trabajo alcanzable desde OTRO
       proceso (N10).
    3. El candado — lo que hace que otro proceso pueda saber que seguimos vivos,
       y su liberación, que es lo que le dice que ya no.
    """
    ident = threading.get_ident()
    clave = (trabajos.dir, t.id)
    with _CERROJO_MANDO:
        _EN_CURSO[clave] = (ident, t)
        _arrancar_vigilante()
    try:
        with invocacion.hilo_de():
            yield
    finally:
        with _CERROJO_MANDO:
            _EN_CURSO.pop(clave, None)
        if candado is not None:
            candado.soltar()
        # El mando se borra AL FINAL y siempre: si se quedara, el siguiente
        # trabajo con ese `job_id` nacería cancelado. No puede pasar con
        # `uuid4`, pero un fichero de mando que sobrevive a su trabajo es
        # basura con capacidad de hacer daño, y son 20 µs quitarla.
        borrar_mando(trabajos.dir, t.id)
