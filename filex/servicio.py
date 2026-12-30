"""El SERVICIO: los trabajos y la lógica de las cinco operaciones, sin protocolo.

Este módulo nació dentro de `filex/mcp.py` en el hito 4, y el hito 7 dejó
escrito por qué tenía que salir de ahí:

    «`Servicio` y `Trabajos` ya no son de MCP: los usan la API HTTP y el
    watcher. Lo dejo señalado, no hecho.»

**Y la prueba de que ya no eran de MCP era una importación al revés:**
`filex/api.py` hacía `from .mcp import Servicio, Trabajos` y `filex/watcher.py`
hacía `from .mcp import COMPLETADO, FALLIDO, Trabajos`. Dos superficies que no
hablan MCP importaban del módulo del protocolo — que es exactamente la forma que
R10 existe para evitar, solo que en el otro sentido: no es validación que se cae
a la superficie, es **núcleo que se quedó atrapado dentro de una**.

Responsabilidades tras N6 y R7

``filex/nucleo.py``
    Convierte y verifica. No sabe qué es un trabajo.
``filex/registro_trabajos.py``
    Define los estados y conserva los trabajos en memoria y en disco.
``filex/mando_trabajos.py``
    Gestiona la vida del candado y el canal de cancelación entre procesos.
``filex/resumenes_conversion.py``
    Selecciona qué datos de las conversiones se devuelven a los clientes.
``filex/servicio.py`` (este fichero)
    Convierte el núcleo en operaciones con **asa**: `convert` devuelve un
    `job_id` al empezar, `job` lo consulta y lo cancela. Cero protocolo.
``filex/mcp.py``, ``filex/api.py``, ``filex/cli.py``, ``filex/watcher.py``
    Transporte. Traducen a JSON-RPC, a HTTP, a `argv` o a un directorio
    vigilado, y **no reimplementan nada**.

**No hay reexportación desde `filex.mcp`, y es deliberado.** Un alias mantendría
viva la respuesta vieja a «¿dónde viven los trabajos?», que es justo la que N6
refuta, y no hay usuarios externos que proteger: esto es un repositorio de
investigación. `filex/mcp.py` sí importa de aquí lo que necesita para su propio
uso —no se puede construir un servidor sin el servicio— y `pruebas/test_hito7.py`
comprueba que **ninguna otra superficie** entra por esa puerta.

CANCELAR DE VERDAD (C34)
------------------------

Hasta el hito 7, `job(..., "cancelar")` era un `threading.Event` que se
consultaba **entre saltos**: el motor en vuelo seguía hasta terminar o hasta
agotar su tope. El propio código lo declaraba PENDIENTE y decía qué faltaba —un
asa del `Popen`—. Ya la hay: `filex.invocacion` lleva un registro de las
invocaciones en vuelo **por hilo**, y como el trabajo corre entero en su hilo,
cancelar es alcanzar ese registro y matar el árbol. Ver `bench/cancelacion-y-servicio.md`
para los números y para lo que NO cubre.
"""

from __future__ import annotations

import os
import tempfile
import threading
import time

from . import cerrojo, confinamiento as _conf
from . import contrato, formatos, invocacion
from .lotes import admite_paralelo, resumen_grupos, veredictos_vacios

# Conservar los puntos de importación de los adaptadores y bancos históricos.
from .mando_trabajos import (
    ESPERA_CANDADO, INTERVALO_MANDO, PREFIJO_TRABAJO, SUFIJO_MANDO,
    borrar_mando as _borrar_mando, clave_de, en_curso, fichero_mando,
    mando_activo as _mando_activo, pedir_mando, tomar_candado as _tomar_candado,
)
from .nucleo import MOTIVO_NO_ES_FICHERO, MOTIVO_OCUPADO, Conversion, FileX
from .registro_trabajos import (
    CANCELADO, COMPLETADO, FALLIDO, TRABAJANDO, Trabajo, Trabajos,
)
from .resumenes_conversion import (
    motivo_lote as _motivo_lote,
    resumen_conversion as _resumen_conversion,
    resumen_paginas as _resumen_paginas,
)

# **`subprocess` no se importa aquí, y no es un descuido: es la comprobación.**
# Todo motor externo se lanza por `filex.invocacion.ejecutar()`, que construye el
# proceso con `stdin=DEVNULL` ANTES de las banderas. Es la defensa que no se
# puede olvidar en un punto de invocación porque **no hay puntos de invocación:
# hay uno**. Y matar uno tampoco se hace aquí: se pide a `invocacion`, que es
# quien tiene el asa.

#: Tope duro de una conversión lanzada desde MCP. Ninguna invocación sin tope:
#: estos motores dejan huérfanos vivos 13 minutos.
TIMEOUT_MAXIMO = 900.0

#: El tope que se aplica cuando el modelo no dice nada — que es siempre, porque
#: `timeout_s` **no está en el catálogo**. Más alto que el de la CLI (120 s)
#: porque aquí la conversión no bloquea a nadie: el asa ya se entregó.
TIMEOUT_MCP = 300.0

#: Cuánto debe esperar el modelo entre sondeos de `job`. Es el «intervalo
#: sugerido por el servidor» del vocabulario de SEP-1686 (`PLAN-ORQUESTADOR.md`
#: §5.3), que fue eliminado de la especificación y hay que reconstruir a mano.
SONDEO_MS = 1000

# Limit each public result while retaining all failures in the job record.
FALLOS_POR_PAGINA = 20
MAX_REINTENTOS = 2

#: Cuánto espera `job(..., "cancelar")` a ver el efecto de un mando entregado a
#: OTRO proceso, antes de responder «entregado, todavía no atendido». Tope, no
#: bucle de reintento. La cancelación no es síncrona y no debe fingir que lo es:
#: esto no es una promesa, es hasta cuándo se mira.
ESPERA_MANDO = 3.0


class ErrorLote(ValueError):
    def __init__(self, codigo, indice):
        self.codigo = codigo
        self.indice = indice
        super().__init__(codigo)


class Servicio:
    """Toda la lógica de las cinco herramientas, sin una línea de protocolo.

    Separarlo así no es estética: es lo que permite que `pruebas/test_hito4.py`
    ejercite las cinco herramientas **sin levantar un servidor**, y es también
    lo que hace evidente que aquí no hay validación propia — el único camino a
    disco pasa por `FileX`.
    """

    def __init__(self, fx: FileX, trabajos: Trabajos | None = None, *, detalle_ocr=False,
                 trabajadores_lote=1) -> None:
        if type(trabajadores_lote) is not int or not 1 <= trabajadores_lote <= 4:
            raise ValueError("se requieren entre 1 y 4 trabajadores")
        self.trabajadores_lote = trabajadores_lote
        self._turno_paralelo = threading.Lock()
        self.fx = fx
        self.trabajos = trabajos or Trabajos()
        self.detalle_ocr = detalle_ocr

    # ---------------------------------------------------------------- útiles

    @staticmethod
    def _denegado() -> dict:
        # R4: el MISMO mensaje que da el núcleo para «prohibido» y para «no
        # existe». Distinguirlos convierte el conversor en un oráculo de
        # existencia sobre el disco ajeno.
        return {"error": _conf.MENSAJE_OPACO}

    def _salida_de(self, entrada: str, directorio: str, destino: str) -> str:
        base = os.path.splitext(os.path.basename(entrada))[0]
        return os.path.join(directorio, f"{base}.{destino}")

    def validar_destinos(self, entradas, directorio, formato, *, validar_entradas=False):
        """Check every final name before dispatch. CLI reports unreadable inputs per item."""
        nombres = set()
        for indice, entrada in enumerate(entradas, 1):
            salida = self._salida_de(entrada, directorio, formato)
            self.fx.validar_nombre_salida(salida)
            clave = os.path.normcase(os.path.basename(salida))
            if clave in nombres:
                raise ErrorLote("destino_repetido", indice)
            if validar_entradas and (not self.fx.validar(entrada, salida)
                                     or not os.path.isfile(entrada) or not os.access(entrada, os.R_OK)):
                raise _conf.Denegado()
            if os.path.lexists(salida):
                raise ErrorLote("destino_existente", indice)
            nombres.add(clave)

    def _arrancar(self, t: Trabajo, cuerpo) -> str:
        """Lanza el hilo de un trabajo. **La única puerta, y por eso es un
        mecanismo y no una disciplina.**

        N11. Antes cada clase de trabajo construía su propio `threading.Thread`
        y tenía que acordarse de llamar a `invocacion.olvidar_hilo()` en un
        `finally`; C34 lo dejó escrito como pendiente: *«quien añada una tercera
        clase de trabajo tiene que hacer lo mismo, y eso es una disciplina que
        hay que recordar»*. Ahora el andamiaje entero —el rastro del hilo, el
        candado y el registro del mando— vive en `en_curso`, y una tercera clase
        de trabajo no puede olvidarse de él porque **no construye hilos**: llama
        aquí. `pruebas/test_cancelacion_procesos.py::ElAndamiajeEsUnMecanismo`
        lo comprueba sobre el AST de este fichero, no sobre su comportamiento.

        Devuelve el aviso de degradación, o `""`.

        **El candado se toma DENTRO del hilo del trabajo, y esta función espera
        a que esté tomado antes de volver.** Las dos mitades de esa frase son
        deliberadas y cada una arregla una cosa distinta:

        * *Dentro del hilo*, porque **un mutex de Windows tiene afinidad de
          hilo** y `cerrojo.Candado` toma uno — MEDIDO
          (`bench/salidas-cancelacion-procesos/sonda_afinidad.json`, celda C):
          `ReleaseMutex` desde un hilo que no es el dueño devuelve `False` con
          `ERROR_NOT_OWNER` (288). Soltar desde otro hilo *parece* funcionar
          —`esta_libre()` dice `True` después, celda B— pero funciona por el
          `CloseHandle` que viene detrás, no por el `ReleaseMutex` que falla.
          **Un mecanismo que se apoya en un efecto colateral no es un
          mecanismo**, y el día que `cerrojo` cachee asas dejaría de serlo sin
          avisar.
        * *Esperando a que esté tomado*, porque el trabajo ya figura `working`
          en el disco desde `Trabajos.nuevo()`, y un trabajo `working` sin
          candado es **un falso huérfano**: otro proceso lo declararía muerto
          estando recién nacido. La espera reduce esa ventana al tiempo de
          tomar el candado y le pone tope.
        """
        listo = threading.Event()
        caja: dict = {}

        def corre():
            # Tomar y soltar, los dos en ESTE hilo: ver el docstring.
            caja["candado"] = _tomar_candado(t)
            listo.set()
            with en_curso(self.trabajos, t, caja["candado"]):
                cuerpo()

        t.hilo = threading.Thread(target=corre, daemon=True, name=f"filex-{t.id}")
        t.hilo.start()
        # Tope siempre, también aquí: si el hilo no llegara a arrancar, quien
        # pidió la conversión no se queda colgado — se queda sin candado, que es
        # lo que dice el aviso.
        listo.wait(ESPERA_CANDADO + 1.0)
        if _mando_activo() and caja.get("candado") is None:
            return ("sin candado de trabajo: otro proceso no podrá saber si "
                    "este sigue vivo")
        return ""

    # ------------------------------------------------------------ herramientas

    def list_targets(self, formato_origen: str, formato_destino: str = "") -> dict:
        o = formatos.normaliza(formato_origen)
        if not formato_destino:
            d = self.fx.destinos(o)
            return {"origen": o, "destinos": d, "n": len(d),
                    "nota": "lista exhaustiva con los motores presentes; lo que "
                            "no está aquí no se puede hacer"}
        dst = formatos.normaliza(formato_destino)
        dec = self.fx.grafo.camino(o, dst)
        if not dec.hay:
            return {"origen": o, "destino": dst, "posible": False,
                    "motivo": dec.motivo}
        r = {
            "origen": o, "destino": dst, "posible": True,
            "camino": dec.camino.formatos,
            "motores": [p.arista.motor for p in dec.camino.pasos],
            "saltos": dec.camino.saltos,
            # `real` = se ejecutó y salió bien. **El 41,0 % de las aristas que
            # los catálogos del sector declaran no existen**: decir «sin_sondear»
            # cuando no se ha medido es la diferencia con ellos.
            "evidencia": sorted({p.arista.estado for p in dec.camino.pasos}),
        }
        if dec.aviso:
            r["aviso"] = dec.aviso
        rech = [m for _, m in dec.rechazados if "rasteriza" in m or "pierde" in m]
        if rech:
            r["descartado"] = rech[0]
        return r

    def inspect(self, ruta: str) -> dict:
        """R8 y R18 NO aplican aquí, y está MEDIDO por qué.

        `bench/mcp-cabos-2.md` §5.3: el `inspect` **en proceso** cuesta
        **0,04–0,06 ms**; el staging que R8 le impondría, de **1,7 ms (1 MB) a
        166 ms (256 MB)** — de 30× a más de 3.000× la operación **a cambio de
        cero seguridad**, porque una lectura de cabeceras en proceso nunca
        entrega la ruta a un lector ajeno. Y no escribe nada, así que no hay
        censo que hacer: exento también de R18.

        **La validación de la ruta NO se salta**: la hace el núcleo, igual que
        para convertir. Lo que se salta es la copia, no el permiso.
        """
        if self.fx.confinamiento is not None:
            try:
                ruta = self.fx.confinamiento.resolver(ruta)
            except _conf.Denegado:
                return self._denegado()
        else:
            ruta = os.path.abspath(ruta)
        if not os.path.isfile(ruta):
            return self._denegado()

        v = contrato.verificador()
        if v is None:
            return {"error": "verificador_no_disponible"}
        t0 = time.perf_counter()
        s = dict(v.sondear_en_proceso(ruta))
        s["inspect_ms"] = round((time.perf_counter() - t0) * 1000, 3)
        s.pop("motor", None)
        ext = formatos.normaliza(os.path.splitext(ruta)[1])
        if s.get("firma") and ext and not _coherente(s["firma"], ext):
            # R11: el tipo real se decide por CONTENIDO, no por extensión. En un
            # conversor la extensión ELIGE EL MOTOR, así que la discrepancia no
            # es cosmética.
            s["aviso"] = (f"la extensión dice '{ext}' y la firma dice "
                          f"'{s['firma']}': manda la firma")
        return s

    def convert(self, entrada: str, salida: str, formato_destino: str = "",
                parametros: dict | None = None, timeout_s: float | None = None,
                todas_las_paginas: bool = False) -> dict:
        if type(todas_las_paginas) is not bool:
            return {"error": "todas_las_paginas debe ser un booleano"}
        if todas_las_paginas:
            d = formatos.normaliza(formato_destino or "png")
            if parametros or d not in ("png", "jpg") or formatos.normaliza(
                    os.path.splitext(entrada)[1]) not in ("pdf", "pptx", "odp"):
                return {"error": "todas_las_paginas requiere PDF, PPTX u ODP y PNG o JPG sin ajustes"}
        elif formato_destino:
            d = formatos.normaliza(formato_destino)
            if formatos.normaliza(os.path.splitext(salida)[1]) != d:
                salida = os.path.splitext(salida)[0] + "." + d
        tope = min(float(timeout_s or TIMEOUT_MCP), TIMEOUT_MAXIMO)

        # El plan se calcula AQUÍ, antes de devolver el asa: es puro, cuesta
        # microsegundos, y es lo que hace que el modelo sepa desde el primer
        # turno que el camino rasteriza — en vez de descubrirlo al recoger.
        if todas_las_paginas:
            dec = self.fx.planificar(entrada, "pagina." + d, {"pagina": 1})
        elif parametros and ("fotograma" in parametros or "pagina" in parametros):
            dec = self.fx.planificar(entrada, salida, parametros)
        else:
            dec = self.fx.planificar(entrada, salida)
        if not dec.hay or (dec.camino is not None and dec.camino.saltos == 0):
            # **Falla AQUÍ, no dentro del trabajo.** Que no haya camino se sabe
            # en microsegundos y sin tocar el disco: devolver un `job_id` para
            # que el modelo descubra dos turnos después que era imposible es
            # gastar dos turnos en decir «no». `PLAN-ORQUESTADOR.md` §4.4:
            # *`convert` falla explícitamente ante una combinación no soportada,
            # nombrando la alternativa. El silencio es el modo de fallo
            # peligroso, no el error.*
            return {"error": dec.motivo or "origen y destino son el mismo formato",
                    "sugerencia": "list_targets con formato_origen dice a qué "
                                  "formatos se llega de verdad desde ahí"}
        # C36-7 (`hito4-mcp.md` §8.6): una ruta denegada se descubría solo
        # DENTRO del hilo (`fx.convertir()`), así que gastaba un `job_id`, un
        # JSON en disco y un arranque de hilo con espera de candado por nada.
        # MEDIDO (`bench/salidas-suelo-n32/resultado_job_denegado.json`,
        # n=200): sin este gate, un `convert` denegado costaba 2 601,65 µs de
        # mediana —el mismo orden que uno válido (2 799,40 µs)— y gastaba
        # 200/200 `job_id`. Con el gate, el denegado cae a 19,40 µs y 0/200
        # `job_id`, a cambio de un `validar()` extra en la vía válida (barato:
        # sin ecualizar para MCP, N9 §1.1): +448,75 µs de mediana (+16 %).
        if not self.fx.validar(entrada, salida):
            return self._denegado()
        t = self.trabajos.nuevo("convert")
        r = {"job_id": t.id, "estado": TRABAJANDO, "sondeo_ms": SONDEO_MS,
             "camino": dec.camino.formatos,
             "motores": [p.arista.motor for p in dec.camino.pasos]}
        if dec.aviso:
            r["aviso"] = dec.aviso

        def corre():
            try:
                if todas_las_paginas:
                    conv = self.fx.exportar_paginas(entrada, salida, d, timeout=tope)
                else:
                    conv = self.fx.convertir(entrada, salida, parametros or {}, timeout=tope)
                if conv.ok:
                    estado = COMPLETADO
                elif t.cancelar.is_set():
                    # C34: una conversión cancelada NO es una conversión fallida.
                    # Confundirlas es la misma familia que la trampa 25: dos
                    # causas distintas con la misma pinta de fallo.
                    estado = CANCELADO
                else:
                    estado = FALLIDO
                resumen = _resumen_paginas(conv, d) if todas_las_paginas else _resumen_conversion(conv)
                self.trabajos.terminar(t, estado, resumen)
            except Exception as e:                      # nunca la traza al modelo
                self.trabajos.terminar(t, FALLIDO, {"ok": False, "motivo": type(e).__name__})

        # El `finally` con `invocacion.olvidar_hilo()` que había aquí —y su
        # gemelo en `batch`— ya no está: lo hace `en_curso`, dentro de
        # `_arrancar`. N11.
        aviso = self._arrancar(t, corre)
        if aviso:
            r["aviso_cerrojo"] = aviso
        return r

    def ocr(self, entrada: str, salida: str, **opciones) -> dict:
        from . import ocr
        if not isinstance(entrada, str) or not isinstance(salida, str):
            return {"error": "OCR requiere rutas de entrada y salida"}
        if set(opciones) - set(ocr.OPCIONES + ocr.OPCIONES_REVISION + ("experimental", "campo_agn")):
            return {"error": "opción OCR desconocida"}
        if any(v is None for v in opciones.values()):
            return {"error": "omite las opciones OCR sin valor"}
        if not self.fx.validar(entrada, salida):
            return self._denegado()
        try:
            ocr.validar(entrada, salida, **opciones)
        except ValueError as exc:
            return {"error": str(exc)}
        if opciones.get("experimental"):
            opciones.setdefault("salida_json", ocr.rutas_revision(salida)[0])
        if opciones.get("revision_chino"):
            adicionales = list(ocr.rutas_revision(salida, opciones.get("salida_json")))
        else:
            adicionales = [opciones["salida_json"]] if "salida_json" in opciones else []
        if opciones.get("chino_v2") in ("libro", "libro-medio"):
            adicionales.append(ocr.ruta_libro(salida))
        if any(not self.fx.validar(entrada, ruta) for ruta in adicionales):
            return self._denegado()
        t = self.trabajos.nuevo("ocr")

        def corre():
            try:
                timeout = 600.0 if opciones.get("chino_v2") or opciones.get("experimental") else TIMEOUT_MCP
                info = ocr.reconocer_trabajo(self.fx, entrada, salida, opciones, timeout,
                                             detalle=self.detalle_ocr)
            except _conf.Denegado:
                info = {"ok": False, "motivo": _conf.MENSAJE_OPACO}
            estado = COMPLETADO if info["ok"] else CANCELADO if t.cancelar.is_set() else FALLIDO
            self.trabajos.terminar(t, estado, info)

        aviso = self._arrancar(t, corre)
        r = {"job_id": t.id, "estado": TRABAJANDO, "sondeo_ms": SONDEO_MS}
        if aviso:
            r["aviso_cerrojo"] = aviso
        return r

    def grupos(self, entradas, directorio, formato, cantidad, reintentos,
               parametros=None, cancelar=None):
        """CLI o registro privado del coordinador. Un trabajo secuencial por grupo."""
        if not entradas or type(cantidad) is not int or not 1 <= cantidad <= 4:
            raise ErrorLote("lote o cantidad de trabajadores no válida", 0)
        cantidad = min(cantidad, len(entradas))
        trabajos = []
        marcas = []
        try:
            for i in range(cantidad):
                if cancelar is not None and cancelar.is_set():
                    break
                marcas.append({})
                inicio = self.batch(entradas[i::cantidad], directorio, formato, parametros,
                                    reintentos, _publicaciones=marcas[i], _cancelar=cancelar)
                if "error" in inicio:
                    raise ErrorLote(inicio["error"], 0)
                trabajos.append(self.trabajos.get(inicio["job_id"]))
            for trabajo in trabajos:
                while trabajo.hilo.is_alive():
                    if cancelar is not None and cancelar.is_set():
                        break
                    trabajo.hilo.join(0.05 if cancelar is not None else 0.2)
        finally:
            activos = [t for t in trabajos if t.hilo.is_alive()]
            for t in activos:
                self.job(t.id, "cancelar")
            for t in activos:
                t.hilo.join()
        if any(not t.resultado or "veredictos" not in t.resultado for t in trabajos):
            raise ErrorLote("sin_resultado", 0)
        if cantidad == 1 and trabajos:
            t = trabajos[0]
            return t.resultado, t.estado, t.ms
        # Una salida de un grupo temprano pudo desaparecer mientras acababan los demás.
        grupos = []
        for t, publicadas in zip(trabajos, marcas):
            r = t.resultado
            copia = dict(r, fallos=list(r["fallos"]), veredictos=dict(r["veredictos"]))
            self._comprobar_publicaciones(copia, publicadas)
            grupos.append(copia)
        resultado = resumen_grupos(grupos, directorio, reintentos, cantidad=cantidad)
        resultado["n"] = len(entradas)
        estado = FALLIDO if resultado["fallidos"] else COMPLETADO
        if cancelar is not None and cancelar.is_set():
            estado = CANCELADO
        elif any(t.estado != COMPLETADO for t in trabajos):
            estado = FALLIDO
        ms = (max(t.fin for t in trabajos) - min(t.creado for t in trabajos)) * 1000 if trabajos else 0
        return resultado, estado, ms

    def _lote_paralelo(self, entradas, directorio, formato, parametros, reintentos):
        """Un único identificador público. Los hijos no ocupan reservas de escritorio."""
        t = self.trabajos.nuevo("batch")

        def coordinar():
            try:
                while not self._turno_paralelo.acquire(timeout=0.05):
                    if t.cancelar.is_set():
                        vacio = resumen_grupos([], directorio, reintentos)
                        vacio["n"] = len(entradas)
                        self.trabajos.terminar(t, CANCELADO, vacio)
                        return
                try:
                    with tempfile.TemporaryDirectory() as tmp:
                        privado = Servicio(self.fx, Trabajos(tmp))
                        resultado, estado, _ = privado.grupos(
                            entradas, directorio, formato, self.trabajadores_lote,
                            reintentos, parametros, t.cancelar)
                finally:
                    self._turno_paralelo.release()
            except Exception:
                estado, resultado = FALLIDO, {"ok": False, "motivo": "error_interno"}
            self.trabajos.terminar(t, CANCELADO if t.cancelar.is_set() else estado, resultado)

        aviso = self._arrancar(t, coordinar)
        return {"job_id": t.id, "estado": TRABAJANDO, "n": len(entradas),
                "sondeo_ms": SONDEO_MS, **({"aviso_cerrojo": aviso} if aviso else {})}

    def batch(self, entradas: list[str], directorio_salida: str,
              formato_destino: str, parametros: dict | None = None, reintentos: int = 0,
              *, _publicaciones=None, _cancelar=None) -> dict:
        if type(reintentos) is not int or not 0 <= reintentos <= MAX_REINTENTOS:
            return {"error": f"reintentos debe ser un entero de 0 a {MAX_REINTENTOS}"}
        d = formatos.normaliza(formato_destino)
        if (_publicaciones is None and self.trabajadores_lote > 1 and len(entradas) > 1
                and admite_paralelo(entradas, d)):
            destinos = {os.path.normcase(self._salida_de(e, directorio_salida, d)) for e in entradas}
            # El orden de los nombres repetidos decide quién conserva la salida.
            if len(destinos) == len(entradas):
                return self._lote_paralelo(entradas, directorio_salida, d, parametros, reintentos)
        t = self.trabajos.nuevo("batch")

        def cancelado():
            # Parar un hijo durante la limpieza de un error no cancela al padre.
            return t.cancelar.is_set() or (_cancelar is not None and _cancelar.is_set())

        def corre():
            veredictos = veredictos_vacios()
            publicadas = {} if _publicaciones is None else _publicaciones
            nombres = set()
            fallos = []
            extras = 0
            for indice, e in enumerate(entradas, 1):
                if cancelado():
                    break
                try:
                    salida = self._salida_de(e, directorio_salida, d)
                    for intento in range(reintentos + 1):
                        if intento:
                            if t.cancelar.wait(0.25 * intento) or cancelado():
                                break
                            extras += 1
                        conv = self.fx.convertir(e, salida, parametros or {}, timeout=TIMEOUT_MCP,
                                                 exclusivo=True)
                        if conv.ok or conv.motivo not in ("tiempo_agotado", MOTIVO_OCUPADO):
                            break
                except _conf.Denegado:
                    motivo = _conf.MENSAJE_OPACO
                except Exception:
                    motivo = "error_interno"
                else:
                    veredicto = conv.veredicto
                    clave = os.path.normcase(salida)
                    if veredicto != "fallo":
                        veredictos[veredicto] += 1
                        marca = getattr(conv.saltos[-1], "publicacion", None) if conv.saltos else None
                        publicadas[indice] = (conv.salida, veredicto, marca)
                        nombres.add(clave)
                        continue
                    if conv.motivo == "destino_existente":
                        motivo = "destino_repetido" if clave in nombres else "destino_existente"
                    else:
                        motivo = _motivo_lote(conv)
                fallos.append({"indice": indice, "motivo": motivo})
            fallidos = len(fallos)
            veredictos["fallo"] = fallidos
            hechos = sum(veredictos.values()) - fallidos
            resumen = {"n": len(entradas), "convertidos": hechos, "fallidos": fallidos,
                       "veredictos": veredictos, "fallos": fallos,
                       **({"reintentos_realizados": extras} if reintentos else {}),
                       "directorio_salida": directorio_salida}
            self._comprobar_publicaciones(resumen, publicadas)
            self.trabajos.terminar(t, CANCELADO if cancelado() else
                                   (FALLIDO if resumen["fallidos"] else COMPLETADO), resumen)

        r = {"job_id": t.id, "estado": TRABAJANDO, "n": len(entradas),
             "sondeo_ms": SONDEO_MS}
        aviso = self._arrancar(t, corre)
        if aviso:
            r["aviso_cerrojo"] = aviso
        return r

    def _comprobar_publicaciones(self, resumen, publicadas):
        """Reconcile final names before reporting success, without reopening their contents."""
        rutas = []
        perdidas = []
        for indice, (ruta, veredicto, marca) in publicadas.items():
            if marca is not None and not self.fx.conserva_publicacion(ruta, marca):
                perdidas.append(indice)
                resumen["veredictos"][veredicto] -= 1
                resumen["veredictos"]["fallo"] += 1
                resumen["convertidos"] -= 1
                resumen["fallidos"] += 1
                resumen["fallos"].append({"indice": indice, "motivo": "salida_no_disponible"})
            elif len(rutas) < 5:
                rutas.append(ruta)
        for indice in perdidas:
            del publicadas[indice]
        if perdidas:
            resumen["fallos"].sort(key=lambda f: f["indice"])
        resumen["primeras_rutas"] = rutas

    # ------------------------------------------------- N10, entre procesos

    def _es_huerfano(self, t: Trabajo) -> bool:
        """¿El trabajo dice `working` y su proceso dueño ya no vive?

        **La detección, y su coste es una llamada.** `cerrojo.esta_libre` lo
        contesta tomando y soltando el candado, que es la única forma honesta:
        preguntar por el PID del dueño es justo lo que la trampa 31 declara
        imposible de automatizar en esta máquina. El candado de rango de bytes
        **lo suelta el sistema operativo** cuando el proceso muere, así que
        «libre» aquí significa «nadie vivo lo retiene», no «nadie lo tomó».
        """
        return cerrojo.esta_libre(clave_de(t.id))

    def _recoger_huerfano(self, t: Trabajo) -> dict:
        """Cierra un trabajo cuyo dueño murió. **Un `working` eterno es peor que
        un `failed`**: el primero hace esperar para siempre a las cuatro
        superficies y al modelo."""
        self.trabajos.terminar(t, FALLIDO, {
            "ok": False, "motivo": "proceso_dueno_muerto"})
        return {"job_id": t.id, "estado": FALLIDO, "motor_detenido": False,
                "huerfano": True,
                "nota": "el proceso dueño del trabajo ya no vive: el trabajo se "
                        "cierra como fallido en vez de quedarse working para "
                        "siempre"}

    def _cancelar_ajeno(self, t: Trabajo) -> dict:
        """Cancela un trabajo que corre en OTRO proceso vivo.

        Se deja el mando en el disco y se mira **con tope** si surte efecto. No
        se promete nada: lo que se devuelve es lo que se vio.
        """
        t0 = time.perf_counter()
        if not pedir_mando(self.trabajos.dir, t.id):
            return {"job_id": t.id, "estado": t.estado, "motor_detenido": False,
                    "nota": "no se pudo dejar la orden de cancelar en el disco"}
        estado = t.estado
        while time.perf_counter() - t0 < ESPERA_MANDO:
            time.sleep(0.02)
            otro = self.trabajos.get(t.id)
            if otro is not None and otro.estado != TRABAJANDO:
                estado = otro.estado
                break
        ms = round((time.perf_counter() - t0) * 1000, 1)
        atendido = estado != TRABAJANDO
        return {"job_id": t.id, "estado": estado, "motor_detenido": atendido,
                "via": "entre procesos", "ms": ms,
                "nota": "el proceso dueño atendió el mando y mató su motor"
                        if atendido else
                        "orden dejada en el disco; el proceso dueño vive y la "
                        "atenderá, pero no lo ha hecho todavía"}

    def job(self, job_id: str, accion: str = "estado", pagina_fallos: int = 1) -> dict:
        if type(pagina_fallos) is not int or pagina_fallos < 1:
            return {"error": "pagina_fallos debe ser un entero positivo"}
        t = self.trabajos.get(job_id)
        if t is None:
            return {"error": "job_id desconocido"}
        # **Ajeno = está en el disco y no tiene hilo aquí.** Se mira en las dos
        # acciones y no solo al cancelar: un `working` cuyo dueño murió engaña
        # igual a quien pregunta por el estado, y es donde más se pregunta.
        ajeno = (_mando_activo() and t.hilo is None and t.estado == TRABAJANDO)
        if ajeno and self._es_huerfano(t):
            # El dueño pudo publicar el cierre y soltar el candado DESPUÉS
            # de nuestra primera lectura. No sobrescribir ese resultado.
            t = self.trabajos.get(job_id)
            if t is None:
                return {"error": "job_id desconocido"}
            if t.estado == TRABAJANDO and t.hilo is None:
                return self._recoger_huerfano(t)
            ajeno = False
        if accion == "cancelar" and ajeno:
            return self._cancelar_ajeno(t)
        if accion == "cancelar":
            # C34, CERRADO. Antes esto solo ponía un `Event` que se consultaba
            # ENTRE saltos: el motor en vuelo seguía hasta terminar o hasta
            # agotar su tope —que por MCP son 300 s—. Ahora se hacen las DOS
            # cosas, y hacen falta las dos: el `Event` cubre la ventana entre
            # saltos, donde no hay ningún proceso que matar, y `cancelar_hilo`
            # mata el árbol del motor que esté en vuelo AHORA.
            #
            # **La cancelación no es síncrona y no debe fingir que lo es.**
            # Matado el motor, el hilo del trabajo todavía tiene que salir de
            # `communicate`, pasar por el contrato y borrar su desechable; el
            # estado cambia ahí, no aquí. Lo que sí es inmediato —y es lo que se
            # devuelve— es si había un motor que matar.
            t.cancelar.set()
            hilo = t.hilo
            matado = False
            if hilo is not None and hilo.is_alive():
                matado = invocacion.cancelar_hilo(hilo.ident)
            elif hilo is None and t.estado == TRABAJANDO:
                # Trabajo leído del disco y **sin canal de mando**: solo se
                # llega aquí con `FILEX_MANDO=0`, es decir, midiendo el antes.
                # Con el canal puesto, este caso lo atienden `_cancelar_ajeno` o
                # `_recoger_huerfano` unas líneas más arriba.
                #
                # Y la nota vieja decía una cosa que NO era verdad — MEDIDO
                # (`bench/cancelacion-entre-procesos.md` §3.1): *«la cancelación
                # queda anotada»*. No quedaba anotada en ninguna parte.
                # `Trabajos.get` construye un `Trabajo` NUEVO al leerlo del
                # disco y **no lo guarda en `self._t`**, así que el
                # `t.cancelar.set()` de la línea de arriba marca un objeto que
                # se tira al volver de esta función. Es la trampa 25 en su forma
                # de mensaje: una respuesta honesta sobre el motor («no se
                # toca») acompañada de una promesa falsa sobre el resto.
                return {"job_id": t.id, "estado": t.estado,
                        "motor_detenido": False,
                        "nota": "el trabajo no corre en este proceso y no hay "
                                "canal de mando: el motor no se toca"}
            if t.estado == TRABAJANDO:
                return {"job_id": t.id, "estado": TRABAJANDO,
                        "motor_detenido": matado,
                        "nota": "motor detenido; el trabajo cierra su "
                                "verificación y pasa a cancelled"
                                if matado else
                                "cancelación pedida entre saltos; no se "
                                "arrancará el siguiente motor"}
            return {"job_id": t.id, "estado": t.estado, "motor_detenido": matado}
        base = {"job_id": t.id, "estado": t.estado, "ms": round(t.ms, 1)}
        if t.estado == TRABAJANDO:
            base["sondeo_ms"] = SONDEO_MS
            return base
        if accion == "resultado" and t.resultado:
            base.update(t.resultado)
            if t.tipo == "batch" and "fallos" in base:
                # Slice only the response. Older records have counts but no details.
                fin = pagina_fallos * FALLOS_POR_PAGINA
                if fin < len(base["fallos"]):
                    base["siguiente_pagina_fallos"] = pagina_fallos + 1
                base["fallos"] = base["fallos"][fin - FALLOS_POR_PAGINA:fin]
        return base

    # ----------------------------------------------------------- despachador

    #: Nombre → (método, obligatorios). Un `enum` mal puesto no debe llegar al
    #: núcleo como un `TypeError`.
    _RUTAS = {
        "ocr": ("ocr", ("entrada", "salida")),
        "convert": ("convert", ("entrada", "salida")),
        "inspect": ("inspect", ("ruta",)),
        "list_targets": ("list_targets", ("formato_origen",)),
        "batch": ("batch", ("entradas", "directorio_salida", "formato_destino")),
        "job": ("job", ("job_id",)),
    }

    def despachar(self, nombre: str, args: dict) -> dict:
        r = self._RUTAS.get(nombre)
        if r is None:
            return {"error": f"herramienta desconocida: {nombre}"}
        metodo, obliga = r
        faltan = [k for k in obliga if args.get(k) in (None, "", [])]
        if faltan:
            return {"error": f"faltan parámetros obligatorios: {', '.join(faltan)}"}
        permitidos = {"convert": ("entrada", "salida", "formato_destino",
                                  "parametros", "timeout_s", "todas_las_paginas"),
                      "ocr": args.keys(),  # ocr rechaza opciones desconocidas, incluso nulas
                      "inspect": ("ruta",),
                      "list_targets": ("formato_origen", "formato_destino"),
                      "batch": ("entradas", "directorio_salida", "formato_destino",
                                "parametros", "reintentos"),
                      "job": ("job_id", "accion", "pagina_fallos")}[nombre]
        kw = {k: v for k, v in args.items() if k in permitidos
              and (nombre == "ocr" or k in ("pagina_fallos", "reintentos", "todas_las_paginas")
                   or v is not None)}
        try:
            return getattr(self, metodo)(**kw)
        except _conf.Denegado:
            return self._denegado()
        except Exception as e:
            # Ni la traza ni el mensaje de la excepción: solo su clase. El error
            # de un motor puede dirigir la siguiente acción del agente.
            return {"error": "la operación no se pudo completar",
                    "clase": type(e).__name__}


_FAMILIAS = {
    "jpeg": {"jpg", "jpeg"}, "tiff": {"tif", "tiff"}, "matroska": {"mkv", "webm"},
    "isobmff": {"mp4", "mov", "m4a", "avif"}, "mp4": {"mp4", "mov", "m4a"},
    "texto": {"txt", "csv", "tsv", "json", "md", "html", "svg"},
}


def _coherente(firma: str, ext: str) -> bool:
    if firma == ext:
        return True
    fam = _FAMILIAS.get(firma)
    return bool(fam and ext in fam)
