# Ejecución compartida de lotes en R3

Base de lectura de Python en `.filex-cache/r3/base`, correspondiente a `4ef01d4`. Las referencias a pruebas, contratos, Rust y TypeScript corresponden al repositorio en esa revisión. Los números de línea son de la base.

## Decisión tras las mediciones

Se mantiene **un trabajador por defecto**. El [informe de R3](ronda-3.md) compara uno, dos y cuatro trabajadores. La mejora observada en imágenes justificó compartir el reparto de la CLI con los servidores. La opción local de arranque `--trabajadores-lote` de HTTP y MCP acepta enteros de 1 a 4. Se conservan las peticiones actuales del cliente, el catálogo MCP y el esquema de escritorio.

La selección y fusión están en [lotes.py](../../filex/lotes.py). Se mantiene el alias `cli._resumen_grupos`. El método `Servicio.grupos` coordina trabajos secuenciales, espera su cierre y revisa las publicaciones de los grupos que acabaron primero. La CLI lo usa directamente. Los servidores mantienen un trabajo público por solicitud y un registro temporal privado para los hijos. Los lotes de imágenes elegibles con destinos únicos se procesan de uno en uno por instancia del servicio, hasta el número solicitado de trabajadores por lote. Los demás conservan el recorrido secuencial. Pueden coincidir con el lote paralelo.

La cancelación pública detiene nuevas entradas. El coordinador observa la señal al lanzar hijos y cada 50 ms mientras espera. Pide parar a todos los hijos activos antes de esperar su salida. Los fallos internos al iniciar un hijo dejan el estado público en `failed`. La respuesta inmediata a una petición local de cancelar puede devolver `motor_detenido=false` mientras el coordinador propaga la orden. Consultar el estado hasta el cierre. Los siguientes apartados describen el análisis previo y las decisiones de diseño.

## Comportamiento de la base 4ef01d4

| Entrada | Conducta que debe conservarse | Referencias |
| --- | --- | --- |
| CLI | `--trabajadores` acepta 1 a 4. Para más de uno se normalizan PNG, JPG, WebP y BMP y se exige que el destino sea distinto del formato de cada origen. Valida los destinos del lote completo antes del reparto. Usa un mismo `FileX` y un almacén temporal por invocación. | [cli.py](../../filex/cli.py) líneas 352–452 y 513, [servicio.py](../../filex/servicio.py) línea 639 |
| HTTP | `POST /lote` delega en `Servicio.despachar`. Para `batch` el filtro admite entradas, carpeta, destino, parámetros y reintentos. En esta revisión descarta `trabajadores`. Un 200 no demuestra que se usara ese valor. | [api.py](../../filex/api.py) línea 326, [servicio.py](../../filex/servicio.py) línea 1099 |
| MCP | El esquema de `batch` admite `entradas`, `directorio_salida`, `formato_destino` y `reintentos`. Excluye propiedades adicionales. | [mcp.py](../../filex/mcp.py) línea 284 |
| Escritorio | Rust comprueba las rutas elegidas. Python autoriza las opciones y valida también las entradas. TypeScript envía una petición de lote y usa un solo identificador de trabajo para consultar y cancelar. | [puente.rs](../../apps/desktop/src-tauri/src/puente.rs), [escritorio.py](../../filex/escritorio.py) líneas 23–130, [esquema v1](../../contracts/v1/escritorio.schema.json) línea 77, [main.ts](../../apps/desktop/src/main.ts) líneas 277 y 318 |

**Riesgo de duplicar la admisión en escritorio.** `Registro.ejecutar` relaciona la petición y su huella con un único trabajo. `Registro._registrar` inserta una fila con el identificador de petición como clave primaria y el trabajo como valor único. Reutilizar ese registro para crear varios trabajos por petición chocaría con la reserva SQLite. Conservar la repetición idempotente del mismo contenido, el conflicto ante otro contenido y el rechazo de identificadores desconocidos.

### Reparto y resultado

1. Validar antes de lanzar. Dos rutas en carpetas distintas pueden producir el mismo destino. Dividir primero oculta la colisión entre grupos. Mantener las reglas de confinamiento y los mensajes opacos. `Servicio.batch` por sí solo no aplica la revisión global de la CLI. Extenderla a clientes secuenciales cambiaría cuándo reciben un error.
2. Con `W = min(trabajadores, número de entradas)`, lanzar el grupo `i` con `entradas[i::W]` para `0 ≤ i < W`. Cada grupo ejecuta en serie el bucle de [Servicio.batch](../../filex/servicio.py) líneas 904–958. Acepta de cero a dos reintentos enteros, únicamente para `tiempo_agotado` y `MOTIVO_OCUPADO`. La espera de `0,25 × intento` segundos se interrumpe con el evento de cancelación.
3. Conservar los grupos en orden de lanzamiento. La posición local `j` empieza en uno y se convierte en `(j - 1) × W + i + 1`. Sumar los veredictos y los convertidos registrados. Calcular convertidos como total menos fallos incluiría entradas sin empezar tras una interrupción. Incluir `reintentos_realizados` cuando se solicitaron reintentos. Ordenar todos los fallos por índice y tomar solo las cinco primeras rutas exitosas en orden de entrada. La reconstrucción actual de rutas presupone que cada grupo procesa un prefijo en serie. Un reparto dinámico necesitaría guardar el índice junto a cada éxito.
4. Con un trabajador conservar el resultado, tiempo y estado originales. La CLI paralela usa el intervalo desde el primer inicio hasta el último cierre y entrega los fallos completos. Para una futura respuesta remota, combinar primero y paginar después con `job(..., "resultado", pagina_fallos)`, 20 fallos por página. La respuesta inicial sigue teniendo `job_id`, `estado`, `n` y `sondeo_ms` de 1000, con `aviso_cerrojo` si corresponde.

## Presupuesto de hilos de ImageMagick

[ImageMagick.orden](../../filex/motores.py) línea 268 pasa `-limit thread 4` a cada proceso. El binario local de `.venv-motores/ImageMagick` informó de versión 7.1.2-38 Q16-HDRI x64 con OpenMP 2.0. La consulta `magick identify -limit thread 4 -list resource` confirmó un límite de cuatro hilos. Se consultó la configuración sin medir conversiones.

| Trabajadores activos que usan ImageMagick | Procesos simultáneos de ImageMagick | Suma de límites de hilos del motor |
| --- | ---: | ---: |
| 1 | 1 | 4 |
| 2 | 2 | 8 |
| 4 | 4 | 16 |

Son límites nominales para esas operaciones. El uso real depende del códec, la operación y el tamaño. Se añaden hilos Python, el vigilante y posibles delegados. También pueden competir por memoria, disco y CPU con otras peticiones o procesos. El filtro por extensión de la CLI no garantiza qué motor elegirá la ruta. El límite local de cuatro trabajadores tampoco limita otras invocaciones.

Para decidir el valor por defecto, comparar 1, 2 y 4 en el mismo corpus y entorno, sin superponer ejecuciones. Registrar tiempo de pared, CPU, máximo de memoria del árbol de procesos, motor elegido y equivalencia de salidas y veredictos. Si la contención lo justifica, estudiar por separado un límite por proceso específico de ImageMagick. Cambiar `HILOS` globalmente afectaría también a Ghostscript y FFmpeg ([motores.py](../../filex/motores.py) líneas 38, 368 y 521). Evitar cambios concurrentes a variables de entorno del proceso.

## Cancelación y propiedad del trabajo

- **Arranque.** [Servicio._arrancar](../../filex/servicio.py) línea 655 toma el candado dentro del hilo que lo va a liberar. Importa en Windows. `en_curso` registra el directorio y el identificador del trabajo con el hilo dueño. [invocacion.hilo_de](../../filex/invocacion.py) limpia las marcas del hilo al salir. Mantener ese camino para cada trabajo.
- **Dentro del proceso.** [Servicio.job](../../filex/servicio.py) línea 1012 activa primero `t.cancelar` para los intervalos entre operaciones y las esperas. Después `invocacion.cancelar_hilo` intenta detener el árbol del motor en vuelo para ese hilo. El cierre de la verificación y de los temporales puede continuar en estado `working`. En la CLI, `Ctrl+C` devuelve 130. El bloque `finally` manda cancelar a todos los trabajos activos antes de esperar su cierre y salir del directorio temporal.
- **Entre procesos.** Con el mismo directorio de `Trabajos` y el canal de mando activo, el lector recupera un trabajo sin hilo local. El candado permite distinguir al dueño vivo de un huérfano. Este último termina en `failed` con `proceso_dueno_muerto`. Para un dueño vivo, `_cancelar_ajeno` deja `<job_id>.cancelar` y observa el estado hasta tres segundos. El vigilante único del dueño revisa los directorios activos cada 0,2 segundos y aplica evento y parada del motor. Al salir se retira la orden. Con `FILEX_MANDO=0` el solicitante remoto no alcanza el motor. El almacén temporal de la CLI queda fuera del directorio compartido habitual.
- **Interpretación.** En local `motor_detenido` informa del intento efectivo sobre un motor en vuelo. En la ruta remota actual se infiere de haber observado un estado terminal dentro del plazo. Una orden pendiente puede devolver `working` y `motor_detenido=false`. Conservar el sondeo hasta el estado final. Véanse [servicio.py](../../filex/servicio.py) líneas 388–466 y 961–1084, e [invocacion.py](../../filex/invocacion.py) líneas 187, 265 y 492.

## Opciones estudiadas para ampliar la concurrencia

1. **Mantener una admisión pública.** Si se añade `trabajadores`, hacerlo opcional con valor inicial 1, validar entero estricto de 1 a 4 y mantener la ruta secuencial cuando se omite. Actualizar a la vez el filtro HTTP, el esquema MCP, las listas de escritorio, el contrato versionado y los clientes que lo usen. Aplicar el control global de entradas y destinos antes de admitir el modo paralelo.
2. **Un coordinador por lote paralelo.** Arrancar el trabajo público mediante `_arrancar`. Reservar capacidad de motores por proceso antes de repartir. Si hay varios lotes, asignar en una sola operación hasta `min(solicitados, entradas, 4, plazas disponibles)`. Si no quedan plazas, esperar sin retener ninguna y permitir cancelar. El coordinador no ejecuta motores. Si se busca un límite para toda la aplicación, las conversiones individuales también tendrían que participar y varios procesos requerirían coordinación adicional.
3. **Una sola capa de ejecución.** Lanzar cada grupo por una función de lote secuencial que use `_arrancar`, sin llamar recursivamente al coordinador. Usar un almacén temporal privado de trabajos por lote separado de `Registro`. Conservar referencias a cada `Trabajo` hasta esperar el fin de sus hilos. La caché de cierres persistidos de `Trabajos` es acotada y una lectura desde disco no recupera el hilo. Los identificadores internos no se exponen.
4. **Propagar la señal en el dueño.** Observar el evento del trabajo público durante el lanzamiento y la espera mediante esperas acotadas. Revisarlo antes y después de registrar cada hijo. Ante cancelación o fallo de arranque, impedir nuevos lanzamientos, tomar una copia de los hijos activos y cancelar cada uno mediante su servicio privado antes de esperar a todos. No sostener el bloqueo del registro durante la cancelación ni durante las esperas. Así también se atiende el evento activado por `_vigilar` o `Registro.cerrar`, que no pasan por `Servicio.job` local del padre. Cancelar solo el hilo coordinador dejaría motores activos.
5. **Finalizar una vez.** En `finally`, esperar a todos los hijos, liberar las plazas y limpiar el almacén privado. Publicar el resumen completo del padre con `cancelled` si se canceló, `failed` ante fallo y `completed` en éxito. Tratar un hijo sin resultado como error explícito. No publicar un éxito a partir de resultados incompletos. Mantener el candado público hasta concluir. Definir y probar el significado de `motor_detenido` para varios motores antes de habilitar la opción remota.

## Cobertura a mantener al ampliar el alcance

| Pruebas existentes | Casos que conviene añadir |
| --- | --- |
| [Lote CLI](../../pruebas/test_lote_cli.py) y [paralelismo](../../pruebas/test_lotes_paralelos.py) | Mantener las llamadas simulables a `Servicio.batch`, `Trabajos.get` y `Servicio.job` y el alias de fusión. Probar grupos desiguales, menos entradas que trabajadores, fallo al arrancar el segundo hijo y cancelación durante reintento. |
| [Cancelación local](../../pruebas/test_cancelacion.py) y [entre procesos](../../pruebas/test_cancelacion_procesos.py) | Extender la prueba con proceso dueño a dos motores del lote y un trabajo ajeno que debe continuar. Cubrir canal apagado, dueño muerto, orden durante el alta, liberación de candados y limpieza de marcas. |
| [Escritorio](../../pruebas/test_escritorio.py) y [destinos](../../pruebas/test_destinos_escritorio.py) | Una sola reserva SQLite, repetición del mismo identificador, conflicto al variar el contenido, rechazo de rutas sin autorización y cierre con hijos activos. |
| Contratos de transporte | Probar la omisión de `trabajadores`, rechazo de booleanos y valores fuera de rango, más de 20 fallos entrelazados y lotes concurrentes bajo un cupo común. |

La prueba estructural `ElAndamiajeEsUnMecanismo` en [test_cancelacion_procesos.py](../../pruebas/test_cancelacion_procesos.py) limita la creación de hilos en el servicio a `_arrancar` y `_arrancar_vigilante`. Cada función que crea un trabajo con `nuevo` debe pasar por `_arrancar`. Preservar `hilo_de` y la limpieza centralizada. Estas restricciones permiten verificar el mecanismo sin relajar las pruebas para introducir otro ejecutor.
