# R7 · Organización del servicio de FileX

Se separaron tres responsabilidades de `filex/servicio.py`. El archivo pasó de 1.280 a 775 líneas. La CLI, la API HTTP, MCP, el vigilante de carpetas y el escritorio conservan sus importaciones y el mismo formato de trabajo en disco. No cambian los modelos, los motores ni el protocolo del escritorio.

## Dónde hacer cada cambio

| Módulo | Responsabilidad | Condición que debe conservar |
|---|---|---|
| [servicio.py](../../filex/servicio.py) | Admisión, arranque y coordinación de conversiones, OCR y lotes | Cada trabajo se inicia por `Servicio._arrancar`. El resultado de un trabajo leído del disco se vuelve a consultar antes de declararlo huérfano. |
| [registro_trabajos.py](../../filex/registro_trabajos.py) | Estados, persistencia JSON y retención en memoria | El registro de escritorio puede reservar el identificador en SQLite antes de arrancar el hilo. Se retienen los cierres que no se pueden recuperar. |
| [mando_trabajos.py](../../filex/mando_trabajos.py) | Candados, solicitudes de cancelación y vigilancia entre procesos | Un vigilante por proceso. El hilo de trabajo toma y suelta el candado y limpia su registro incluso si falla. |
| [resumenes_conversion.py](../../filex/resumenes_conversion.py) | Respuestas públicas de conversiones y páginas, motivos de fallo de lote | Los datos privados del motor quedan fuera del resumen. El PDF intermedio se contabiliza por separado. |
| [lotes.py](../../filex/lotes.py) | Selección y combinación de grupos, contadores de veredictos | Cada respuesta recibe sus cuatro contadores, incluso cuando valen cero. |

`from filex.servicio import Trabajo, Trabajos` devuelve exactamente las clases del registro. Su atributo `__module__` ahora indica `filex.registro_trabajos`. Los registros persistidos son JSON y se leen sin migración. El módulo anterior `filex/trabajo.py` gestiona directorios temporales de conversión y permanece independiente del registro.

La [auditoría previa](auditoria-r7.md) contó 58 módulos y 117 dependencias fuera de funciones. El mismo análisis tras la extracción contó 61 módulos y 126 dependencias sin ciclos. Al añadir las importaciones locales se pasó de 151 a 160 dependencias. Los dos grupos cíclicos ya existentes en motores y OCR conservan sus integrantes. Ninguno involucra al servicio ni a los módulos extraídos.

## Evidencia

Las tres primeras [pruebas de compatibilidad](../../pruebas/test_migracion_servicio.py) se ejecutaron antes de mover código y tras cada extracción. Una cuarta cubre los contadores en páginas, lotes secuenciales y grupos paralelos. Los controles estructurales de cancelación ahora recorren los cuatro archivos del servicio. Verifican la ubicación de ambos tipos de hilo y el único uso de `invocacion.hilo_de`.

El [control de paquete](../../bench/migracion/paquete_r7.py) reutiliza `ci/paquete.py`. Antes y después se construyó el wheel 0.3.0rc4 sin red, se comprobó la CLI y se instalaron los archivos fuera del repositorio. Un segundo entorno sin pip solo contenía FileX, sin dependencias declaradas. Se comprobaron las importaciones, los cinco sondeos y el visor HTML. La actualización y reversión de una instalación corresponden a R8.

### Comprobaciones del 30 de diciembre de 2026

| Selección en Windows | Resultado |
|---|---|
| Migración con la extensión aislada de R4 | 98 pruebas superadas y 12 observaciones guardadas validadas |
| CLI, HTTP, MCP, vigilancia de carpetas, lotes y escritorio | 196 pruebas superadas de 197. Se omitió el aviso de rasterización porque ningún motor disponible ofrecía una ruta real que rasterizara hacia un formato con texto. |
| Cancelación, recuperación y lotes entre procesos con FFmpeg | 36 pruebas superadas |
| Escritorio | Comprobación de tipos, 15 pruebas TypeScript y 6 pruebas Rust superadas |

Las selecciones se solapan. En una comparación puntual con `aa84db9` coincidieron los árboles sintácticos de las 18 definiciones de primer nivel del servicio tras normalizar los nombres de las funciones trasladadas y la inicialización de los contadores.

La primera tanda de integración se detuvo al quedarse sin avance en el entorno restringido. Al repetir fuera, cuatro pruebas MCP fallaron con el SDK 1.30 del Python global. El servidor requiere MCP 2 o superior. La tanda final usó el intérprete local de motores 3.11.18 con MCP 2.4.0 y tiktoken 0.14.0. El SDK emitió avisos de obsolescencia de `roots` durante la prueba de cambios de raíces. Conservar la comprobación de permisos al revisar futuras versiones del SDK.

### Comparación dirigida en Windows

[Mediciones L1](../../bench/migracion/ronda7.json) con CPython 3.13.13 e ImageMagick 7.1.2-31, tres repeticiones por versión. Se conservaron las huellas de entrada y salida, las tres aperturas de cada formato y los seis controles de verificación para PNG → WebP. Las medianas sirven para detectar regresiones grandes. La carga de la máquina varió y el orden de las versiones fue fijo.

| Mediana | Antes | Después |
|---|---:|---:|
| Arranque de CLI | 392 ms | 235 ms |
| Una conversión por CLI | 1.456 ms | 1.123 ms |
| Lote de diez | 1.803 ms | 1.557 ms |

### Reproducción

Usar el intérprete de migración con las herramientas locales de construcción, ImageMagick en PATH y el corpus materializado. Ejecutar los dos L1 en serie, cada uno en su revisión. Usar archivos de salida nuevos. El control de contrato requiere jsonschema.

~~~powershell
$py = ".venv-migracion\Scripts\python.exe"
& $py -B -X utf8 -m unittest pruebas.test_migracion_servicio pruebas.test_retencion_trabajos
& $py -I -X utf8 bench/migracion/paquete_r7.py
& $py -B -X utf8 -m bench.migracion.rapido L1 --salida .filex-cache/r7-base.json
& $py -B -X utf8 -m bench.migracion.rapido L1 --base .filex-cache/r7-base.json --salida .filex-cache/r7-candidato.json
python -B -X utf8 -m bench.migracion.validar
python -B -X utf8 -m unittest pruebas.test_cancelacion pruebas.test_cancelacion_procesos pruebas.test_lote_entre_procesos
$motores = "D:\Work\FileX\.venv-motores\python.exe"
& $motores -B -X utf8 -m unittest pruebas.test_hito4 pruebas.test_hito7 pruebas.test_watcher_n pruebas.test_grupos_servicio pruebas.test_integridad_lotes pruebas.test_lotes_paralelos pruebas.test_lote_cli pruebas.test_opciones_lote pruebas.test_retencion_trabajos pruebas.test_diagnostico_video pruebas.test_escritorio pruebas.test_ocr_escritorio pruebas.test_migracion_servicio
npm.cmd --prefix apps/desktop run check
npm.cmd --prefix apps/desktop test -- --run
cargo test --offline --locked -p filex-desktop
~~~
