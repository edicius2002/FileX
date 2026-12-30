# R5 · Inspección y notificaciones del escritorio

En Windows, para una conversión PNG → WebP, la mediana entre el cierre del trabajo y el resultado visible bajó de **922 a 72 ms** en Chromium. El p95 bajó de 994 a 144 ms. Con el ejecutable de Tauri se midió por separado un p95 de **119 ms** hasta que cambió el texto de la interfaz.

## Qué cambia

- Al seleccionar varios archivos la interfaz envía grupos de hasta 32 rutas por `inspect_batch`. También cuenta los bytes de las rutas escapadas en UTF-8 para respetar el límite de 65.536 bytes por línea. Para 100 rutas cortas pasa de 100 solicitudes de inspección a cuatro. Una selección individual mantiene `inspect` y el catálogo OCR.
- Rust comprueba todas las rutas contra la selección nativa antes de entregar el grupo. Python conserva la comprobación de cada ruta en su carpeta autorizada. Devuelve en orden firma, dimensiones, transparencia y aviso de extensión. Un error de lectura individual se representa con `null`. No se almacenan metadatos entre selecciones.
- El adaptador de escritorio limita a 150 ms el intervalo recomendado para consultar un trabajo activo. El servicio compartido conserva 1.000 ms. Se mantiene una consulta pendiente como máximo en el bucle de seguimiento. El coste de la mejora es una mayor frecuencia de consultas durante trabajos largos. En los lotes medidos de diez imágenes, la mediana pasó de dos a seis.
- Volver a elegir el mismo destino o mantener la misma lista conserva la sesión. Cambiar los permisos la invalida. Windows podía devolver un nombre corto de NTFS para una ruta larga. El host expande esos alias solo en la selección nativa. La [prueba de Windows](r5-nativo.md) incluye permisos, duplicados, Unicode y dos carpetas.

## Tiempo de selección

Medianas en milisegundos desde el clic hasta que la lista muestra la firma y las dimensiones y vuelve a admitir acciones. La columna de visibilidad deja pasar dos fotogramas de Chromium. En frío se crea el proceso de Python al primer pedido, con caché nueva. En caliente se vuelven a seleccionar las mismas rutas en ese proceso.

| Archivos | Muestras por versión | En frío, visible | En caliente, interfaz lista | En caliente, visible | Ahorro visible en caliente |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 1.389 → 1.371 | 8,8 → 7,4 | 37,2 → 25,8 | Sin cambio de método |
| 10 | 6 | 1.412 → 952 | 37,8 → 11,7 | 53,7 → 38,5 | 28,3 % |
| 50 | 6 | 1.185 → 1.329 | 162,3 → 30,4 | 171,5 → 53,7 | 68,7 % |
| 100 | 6 | 1.603 → 1.175 | 355,7 → 54,1 | 364,9 → 77,0 | 78,9 % |

Los tres lotes superaron el objetivo del 20 % con Python activo. El coste de la primera respuesta varió mucho entre procesos y domina la selección en frío. En la primera comparación de 50 archivos, el tiempo visible en frío aumentó un 12,2 %. No se puede extrapolar el ahorro en caliente al arranque.

Para comprobar esa aparente regresión se repitió la selección de 50 PNG en 20 pares, invirtiendo el orden después de cada par y usando copias equivalentes del paquete en la misma carpeta de trabajo. En frío, la mediana visible bajó de 1.607 a 1.417 ms (11,9 %) y el p95 de 1.995 a 1.709 ms. Con Python activo, la mediana bajó de 187 a 54 ms (71,3 %) y el p95 de 269 a 56 ms. El archivo local `confirmacion50.json` conserva esta serie independiente.

## Conversión y notificación

El [medidor de Chromium](../../bench/migracion/ronda5_ui.py) usa la interfaz de Vite compilada, el intérprete real y el proceso de ImageMagick. Se simulan la selección de archivos y el transporte de Tauri con un enlace local JSONL. Se comprueban los metadatos de cada fila, los formatos, el estado final, los archivos y sus hashes. El tiempo de trabajo termina en `Trabajo.fin`, justo antes de guardar el cierre. La demora de notificación incluye la consulta, la respuesta y dos fotogramas. Los relojes se comparan en la misma máquina. La prueba no mide un monitor físico.

| Métrica | Una imagen, 20 muestras por versión | Diez imágenes, 6 muestras por versión |
| --- | ---: | ---: |
| Mediana de trabajo | 131,5 → 128,0 ms | 1.191,5 → 840,3 ms |
| Mediana de notificación | 922,4 → 71,9 ms | 607,1 → 112,2 ms |
| Mediana desde el clic hasta el resultado | 1.054,1 → 204,6 ms | 2.052,6 → 996,5 ms |
| p95 de notificación | 994,3 → 144,1 ms | Muestra pequeña, máximo de 917,6 → 164,1 ms |

Las medianas se calculan por columna. El tiempo del motor también varió entre sesiones, en especial en los lotes. El cambio de sondeo solo afecta a la espera. Las salidas de ambas versiones coincidieron en los 160 archivos medidos, con el mismo SHA-256 del WebP de referencia y ocho destinos para PNG.

Se contrastó el cambio en el ejecutable normal de Tauri con WebView2 y los diálogos reales. En un escritorio privado se seleccionaron el PNG y el destino, y se apartó cada WebP antes de la siguiente conversión. Después de un calentamiento, un observador del DOM registró 20 cierres con un rango de 88–121 ms entre `fin` y el cambio de estado. Al dejar el último archivo en destino, el nuevo intento fue rechazado y conservó sus bytes y fecha de modificación. Este control termina en la actualización del DOM, antes del pintado.

## Recuperación

Una prueba con ImageMagick reinició el intérprete tras una conversión y recuperó el mismo identificador y WebP de 2.496 bytes. Otras pruebas detuvieron un lote con un motor simulado durante la segunda entrada. Tras una caída, la consulta indicó resultado incierto. Tras cancelar o cerrar, el estado fue cancelado. En todos los casos se conservó la primera salida y repetir la petición en la misma sesión no volvió a ejecutar el motor. Reiniciar la aplicación completa requiere seleccionar de nuevo las carpetas.

## Reproducción

Pasaron 15 pruebas de TypeScript, 7 de Rust con la interfaz empaquetada, 30 de escritorio y lotes de Python y 65 de migración, incluida R4 con la extensión opcional. Se validaron las 12 observaciones guardadas de A1. La prueba de lotes con ImageMagick corrigió entradas en los puestos 1, 5 y 10 y recuperó 41 fallos paginados sin reemplazar resultados anteriores. Las mediciones con rutas cortas precedieron a la corrección específica de Windows para [entradas largas de ImageMagick](r5-nativo.md).

[Datos por observación](../../bench/migracion/ronda5.csv) · [Guía de escritorio](escritorio.md) · [Control nativo](r5-nativo.md). Base de escritorio en `aa84db9` y candidata R5. Windows, Chromium 153.0.8010.12 sin GPU, CPython 3.13.13, ImageMagick 7.1.2-38, semilla 1 y `corpus/imagen/alpha.png` de Git LFS. Se ejecutaron las series en orden base, candidata, candidata, base. Cada serie descartó un calentamiento por tamaño. Se combinaron las dos sesiones de cada versión para calcular medianas y p95 por rango más cercano.

Compilar con `npm.cmd --prefix apps/desktop run build` en cada versión. Desde la raíz con el medidor R5, usar el directorio de esa compilación y la raíz que contiene su paquete Python. Se necesita Playwright para Python con Chromium y `magick` en PATH. Cambiar las rutas de salida en cada ejecución.

```powershell
$env:PYTHONHASHSEED = '1'
$py = (Resolve-Path .venv-migracion/Scripts/python.exe).Path
$raiz = (Get-Location).Path
$dist = Join-Path $raiz 'apps/desktop/dist'
$run = New-Item -ItemType Directory -Path ".filex-cache/r5-$([guid]::NewGuid())"
python -B -X utf8 -m bench.migracion.ronda5_ui --python $py --raiz-python $raiz --dist $dist --lotes 10 50 100 --conversiones 10 --calentar 1 --repetir 3 --salida "$run/seleccion.json"
python -B -X utf8 -m bench.migracion.ronda5_ui --python $py --raiz-python $raiz --dist $dist --lotes 1 --conversiones 1 --calentar 1 --repetir 10 --salida "$run/individual.json"
```

Las copias, los ocho informes originales, la confirmación y el control con WebView2 están en `.filex-cache/r5/`. El [CSV de comprobaciones adicionales](../../bench/migracion/ronda5_controles.csv) separa las observaciones de 50 archivos de los tiempos nativos hasta la actualización del DOM. La entrega OLE al receptor de WebView2 pasó en el auxiliar de prueba. Queda por probar el gesto físico desde el Explorador, descrito en el [informe nativo](r5-nativo.md).
