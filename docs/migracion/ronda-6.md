# R6 · OCR, carga de modelos y GPU

**Decisión de migración**. Conservar la gestión actual en producción. La carga repetida del modelo consume tiempo medible. La sesión CPU redujo la mediana un 22,0 % y mantuvo la exactitud en esta muestra, pero solo dos de los cinco pares superaron el umbral del 20 %. Se necesita repetir en otra sesión con documentos diversos y carga controlada antes de extender la vida del proceso. El ensayo usa sustituciones temporales de clases en un proceso aislado. El escritorio requeriría préstamo exclusivo entre hilos, caducidad activa aunque no llegue otro trabajo y cierre al finalizar la sesión.

## Reutilización de RapidOCR en CPU

| Por lote de cuatro documentos | Nuevo por documento | Uno por lote |
|---|---:|---:|
| Arranques por lote | 4 | 1 |
| Mediana de la suma de arranques | 12,56 s | 2,70 s |
| Mediana total | 46,67 s | 36,40 s |
| p95 del lote | 60,26 s | 57,04 s |
| p95 por documento | 18,05 s | 13,28 s |

El ahorro por par fue 19,76 %, 35,68 %, 5,35 %, −1,02 % y 28,78 %. La mediana de esos porcentajes es 19,76 %. El 22,0 % compara las dos medianas de duración. El p95 del lote bajó un 5,35 %. Se usa el rango más próximo por exceso. Con cinco lotes por variante el p95 coincide con el máximo y con veinte documentos corresponde al valor 19 en orden ascendente. La comparación incluye los arranques y los cierres. Hubo igualdad de bytes entre variantes para cada entrada, 40 salidas con CER cero y 25 procesos de motor terminados.

## Dónde se emplea el tiempo

PDF escaneado de diez páginas a 200 ppp con RapidOCR. Una ejecución instrumentada por dispositivo. La lectura CUDA coincidió en el tiempo con pruebas unitarias en el equipo. La carga externa varió durante la sesión. Los tiempos sirven para localizar costes y requieren más repeticiones para estimar una aceleración estable.

| Medición | CPU | CUDA |
|---|---:|---:|
| Tiempo total | 63,72 s | 15,30 s |
| Preparación del documento | 976 ms | 954 ms |
| Rasterización incluida en la preparación | 396 ms | 397 ms |
| Arranque hasta confirmar disponibilidad | 2.637 ms | 3.323 ms |
| Importaciones y construcción dentro del arranque | 1.613 + 793 ms | 1.834 + 1.273 ms |
| Admisión acumulada por página | <1 ms | 898 ms |
| Trabajo del motor | 59.838 ms | 9.027 ms |
| Preparación de imágenes dentro del motor | 70 ms | 106 ms |
| ONNX Runtime dentro del motor | 57.724 ms | 7.661 ms |
| Reconstrucción del resultado del lector | 12 ms | 7 ms |
| Cierre del trabajador | 175 ms | 861 ms |
| Publicación | 33 ms | 3 ms |
| Pico RSS del árbol | 445 MiB | 1.470 MiB |
| CPU media del árbol | 435 % | 132 % |

Ambas salidas coincidieron byte por byte. Hubo 30 llamadas a ONNX Runtime por documento, con 183.418.368 bytes de entrada y 182.749.280 de salida en cada dispositivo. La inferencia y las operaciones de ONNX Runtime acumularon el 90,6 % del total en CPU y el 50,1 % en CUDA. La rasterización ya agrupa las páginas seleccionadas en una invocación de Ghostscript. Los costes medidos de preparación de imágenes, reconstrucción y publicación no justifican trasladar esas operaciones a Rust o PyO3. Conservar las comprobaciones de memoria por página.

La primera solicitud de CUDA explícita se rechazó con 4.861 MiB libres frente a los 6.000 exigidos. El modo automático usó CPU con aviso en una página escaneada. La repetición explícita con suficiente memoria comenzó con 6.208 MiB libres según NVML. El uso global pasó de 1.943 a un máximo de 3.156 MiB y acabó en 1.946 MiB. La actividad media fue del 9,37 % y el pico del 27 %. En el ensayo independiente del trabajador CPU residente, la RSS del árbol pasó de 51,46 a 379,40 MiB de pico y terminó en 51,69 MiB. Estas lecturas cubren un lote corto. Queda por medir la retención durante sesiones prolongadas.

## Exactitud y compatibilidad

Los 24 registros suman 57 salidas y 232 páginas contando repeticiones. Todas conservaron el orden, el origen y la cantidad de páginas. Las 37 instancias de trabajador terminaron al cerrar su lote. El modo automático con memoria disponible escogió CUDA para las diez páginas escaneadas y tardó 14,71 s. El TXT coincidió con las dos selecciones explícitas.

| Caso | Resultado |
|---|---|
| 100 páginas nativas, automático | Ghostscript conservó las 100 páginas en 0,90 s sin cargar modelos. |
| 50 páginas mixtas a 150 ppp | 25 nativas y 25 con Tesseract en CPU en 13,69 s. |
| Una página escaneada con Tesseract | 1,62 / 1,65 / 1,68 / 1,68 s a 150 / 200 / 300 / 400 ppp. |
| PDF buscable a 400 ppp | 1,75 s con Tesseract. La relectura tomó 281 ms y el cotejo con el TSV 1 ms. |
| Imagen china, RapidOCR con zh-Hans+en | 12,42 s en CPU y 9,98 s en CUDA. Coincidieron las huellas. Se aplicó el límite de memoria existente para chino. |

La matriz cubre casos representativos. Las muestras son pequeñas y limpias. El CER cero en ellas no anticipa el resultado en documentos reales, tablas, manuscritos o escaneos degradados. Se mantuvieron los modelos y la configuración de producción.

En el PDF mixto O3 de [C3](escritorio.md#c3-acceptance) se repitieron cinco comparaciones entre el servicio del escritorio y la CLI. Coincidieron los bytes de TXT de Tesseract CPU y RapidOCR CPU, CUDA y automático, y la capa del PDF buscable de Tesseract. Para comprobar de forma determinista la alternativa de la página 2 se elevó el mínimo de memoria a 9.999 MiB solo en el proceso de prueba. En las dos páginas de O3 el resultado TXT de RapidOCR conservó 816 caracteres, Tesseract conservó 818 y el PDF rasterizado tuvo 3.374. Son controles de paridad entre canales. O3 carece aquí de una referencia para calcular CER.

## Cómo se midió

El [banco](../../bench/migracion/ronda6.py) llama en serie a `ocr.reconocer` sobre entradas sintéticas y destinos nuevos. Cronometra desde la petición hasta el retorno, incluido el último cierre del lote. Generar la muestra, crear FileX y contrastar la salida con la referencia quedan fuera. Frío significa un proceso de motor nuevo por documento. La caché de archivos de Windows puede estar caliente.

Se alternan cinco pares de cuatro documentos de una página, en orden PNG, JPEG, PDF escaneado y PDF con folio nativo e imagen. La [sesión experimental](../../bench/migracion/residencia_ocr.py) permite reutilizar un trabajador RapidOCR en CPU con idioma automático en el mismo hilo. Se comprueban el intérprete, el proveedor, los archivos inesperados, la vida del proceso y la caducidad al siguiente uso. Una excepción en la lectura descarta el trabajador. El cierre final cuenta en el lote y queda fuera del tiempo individual del cuarto documento. Las series de tiempo se ejecutan sin el muestreador de recursos.

Los [documentos](../../bench/migracion/documentos_ocr.py) latinos tienen tres líneas por página, con folio, español e inglés. Cada hoja mide 288 × 108 puntos. El escaneo original se crea a 200 ppp. Subir la resolución de rasterización no añade detalle a la fuente. El mixto de 50 páginas alterna texto nativo e imágenes. La muestra china es una imagen sintética de 11 caracteres. Se calcula la distancia de edición por página y se divide la suma por la longitud de referencia normalizada. La métrica latina conserva acentos y la china usa NFC sin espacios. El banco contrasta folios, número de páginas, origen y ausencia de transcripciones en los metadatos. Para PDF buscable vuelve a extraer la capa publicada.

### Interpretar las mediciones

- Los [datos](../../bench/migracion/ronda6.jsonl) contienen tiempos en milisegundos, controles y huellas de las salidas sintéticas. Las fases se solapan por anidamiento. La preparación incluye la rasterización. El arranque incluye importaciones y construcción del modelo. La diferencia incluye creación del proceso, Python, protocolo y otros costes de inicio. El PDF buscable incluye relectura y cotejo.
- La [sonda de RapidOCR](../../bench/migracion/etapas_ocr.py) se instala en el trabajador de prueba tras construir el lector. La preparación de la imagen incluye apertura y ajuste. Los pasos del lector incluyen ONNX Runtime, recortes y tratamiento intermedio. La reconstrucción corresponde a la creación del resultado en RapidOCR. El motor también ordena las líneas en FileX. Los bytes son tamaños de matrices en la interfaz de ONNX Runtime. El tiempo de ejecución de las sesiones incluye posibles transferencias y sincronización. No se aislaron las copias físicas ni los kernels.
- El [muestreo](../../bench/migracion/recursos_ocr.py) usa psutil y NVML cada 250 ms más el coste de lectura. La suma RSS del árbol puede contar memoria compartida varias veces y omitir hijos breves. El 100 % de CPU equivale a un procesador lógico. La VRAM y la actividad corresponden a toda la tarjeta, incluidas otras aplicaciones. Las muestras de inicio y fin ayudan a interpretar el pico. El banco comprueba la terminación de los procesos de OCR que arranca.
- Cada página de RapidOCR confirma los proveedores de detección, clasificación y reconocimiento. La GPU conserva el bloqueo y la comprobación de memoria de FileX. Las páginas llegan en serie a un único trabajador por documento. Cada sesión CUDA termina antes de soltar el bloqueo. No se agruparon tensores de páginas distintas ni se cambió la entrada por ruta.

## Reproducción

Windows, CPython 3.13.13 en el banco y 3.11.18 en el trabajador. RapidOCR 3.9.2, PP-OCRv6 small con la configuración vigente, ONNX Runtime GPU 1.29.0, GeForce RTX 5060 Laptop de 8.151 MiB, Tesseract 5.5.0, Ghostscript 10.08.0 e ImageMagick 7.1.2-31. El intérprete original del entorno Tesseract apuntaba a Python 3.12 ausente. Se usaron el intérprete operativo de OCR y los pesos ya instalados de Tesseract. Los cambios de entorno se limitan a la consola de prueba.

Con Ghostscript, ImageMagick y Tesseract en PATH, psutil en el intérprete del banco y los modelos instalados, ajustar las rutas de estos ejemplos. Para la muestra china se puede indicar otra fuente mediante FILEX_R6_FUENTE. Cada archivo JSONL debe ser nuevo.

~~~powershell
$py = ".venv-migracion\Scripts\python.exe"
$env:FILEX_PY_OCR = "D:\Work\FileX\.venv-ocr\Scripts\python.exe"
$env:TESSDATA_PREFIX = "D:\Work\FileX\.venv-ocr-tess\tessdata"
$env:MAGICK_OCL_DEVICE = "OFF"
$env:PYTHONHASHSEED = "1"
$base = Join-Path (Get-Location) ".filex-cache\r6-nueva"
New-Item -ItemType Directory -Path $base
$env:FILEX_CACHE_DIR = Join-Path $base "cache"
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\cpu10.jsonl" --modo perfil --paginas 10
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\pares.jsonl" --modo pares --repeticiones 5
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\pares.jsonl" --modo resumen
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\nativo100.jsonl" --tipo nativo --paginas 100 --pedido auto
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\mixto50.jsonl" --tipo mixto --paginas 50 --motor tesseract --ppp 150
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\buscable.jsonl" --motor tesseract --ppp 400 --formato pdf
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\chino.jsonl" --tipo chino --modo perfil --pedido cuda
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\cuda10.jsonl" --modo perfil --paginas 10 --pedido cuda
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\auto.jsonl" --pedido auto
foreach ($dpi in 150,200,300,400) {
    & $py -B -X utf8 -m bench.migracion.ronda6 "$base\tess$dpi.jsonl" --motor tesseract --ppp $dpi
}
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\memoria.jsonl" --modo memoria
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\chinocpu.jsonl" --tipo chino --modo perfil --pedido cpu
& $py -B -X utf8 -m bench.migracion.ronda6 "$base\auto10.jsonl" --modo perfil --paginas 10 --pedido auto
~~~

Cuando CUDA explícita se rechace, conservar el límite y repetir con memoria libre y un destino nuevo. El JSONL publicado agrupa solo ejecuciones completas. El resumen se puede recalcular con `python -m bench.migracion.ronda6 bench/migracion/ronda6.jsonl --modo resumen`.

## Validación

Se ejecutaron las pruebas de migración con la extensión aislada de R4 y se validaron las 12 observaciones de contrato guardadas. De las 175 pruebas que coinciden con `test*ocr*.py`, 174 pasaron en el entorno de migración. La de visión se omitió por dependencias y pasó al ejecutar las 22 de OCR documental en el entorno con OpenCV. Estas selecciones se solapan con las de migración. Pasaron también las 20 pruebas de escritorio y OCR de escritorio con el intérprete que tiene jsonschema. Las 15 de bloqueo de GPU pasaron fuera del entorno restringido después de que la terminación del proceso hijo de prueba agotara el plazo dentro de él.
