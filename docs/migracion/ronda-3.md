# R3 · Lotes de imágenes y publicación segura

En Windows, **cuatro trabajadores redujeron a la mitad la mediana de un lote de 50 PNG pequeños** respecto a uno en R3. El pico de memoria muestreado de la CLI y sus hijos pasó de 49,0 a 99,6 MiB. Se mantiene un trabajador de forma predeterminada. Dos son un punto de partida para equipos con poca memoria. Medir antes de elegir cuatro para originales grandes.

## Cómo usarlo

Con una carpeta de salida existente y vacía, desde una raíz que incluya las entradas y las salidas, ejecutar una de estas órdenes. Las dos últimas inician servidores y se ejecutan por separado.

```powershell
python -m filex --raiz . lote webp converted first.png second.png --trabajadores 2 --json
python -m filex.api --raiz . --trabajadores-lote 4
python -m filex.mcp --raiz . --trabajadores-lote 4
```

La opción del servidor se configura al arrancar y acepta de 1 a 4. HTTP y MCP conservan un único identificador por petición y paginan los fallos después de combinar los grupos. El [diseño](arquitectura-lotes.md) describe la coordinación, la cancelación y los límites por instancia. La CLI rechaza con antelación destinos repetidos o existentes. Los servidores conservan el resultado por entrada y ejecutan en serie cuando hay destinos duplicados o la combinación de formatos queda fuera del modo paralelo. El escritorio conserva su admisión mediante SQLite y un trabajador.

## Resultados de la CLI

Se midió en Windows con CPython 3.13.13, psutil 7.2.2, ImageMagick 7.1.2-38, CPU, semilla de Python 1 y cuatro hilos permitidos por proceso de ImageMagick. Se congelaron dos copias del código y se precompilaron sus módulos con `python -m compileall -q filex bench`. La base es `4ef01d4`. La copia R3 incluye la publicación exclusiva y la revisión al cierre. Después de medir se ajustaron la propagación de cancelación, los reintentos ante un registro ocupado y la recuperación de estados. Los ensayos de CLI no inyectan estas condiciones.

| Imágenes | Trabajadores | Base, ms | R3, ms | Ahorro frente a 1 en R3 | Pico RSS R3, MiB |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 1 | 2.124,71 | 2.034,84 | — | 48,5 |
| 10 | 2 | 1.514,10 | 1.625,55 | 20,1 % | 65,4 |
| 10 | 4 | 1.380,45 | 1.227,14 | 39,7 % | 99,6 |
| 50 | 1 | 8.670,61 | 8.157,95 | — | 49,0 |
| 50 | 2 | 5.784,44 | 5.242,89 | 35,7 % | 66,5 |
| 50 | 4 | 3.886,13 | 4.075,83 | 50,0 % | 99,6 |

La CLI ya admitía varios trabajadores. El ahorro de la tabla mide el efecto de elegir más trabajadores. A igualdad de configuración, las medianas de R3 variaron entre −11,1 % y +7,4 % frente a la base. En particular, con 50 imágenes y cuatro trabajadores, R3 tardó un 4,9 % más que la base. Tres observaciones por celda y carga externa variable son insuficientes para atribuir los cambios a la publicación exclusiva. La novedad es que los servidores también pueden utilizar el reparto y que se detectan pérdidas durante el lote.

El [medidor](../../bench/migracion/lotes.py) registra tiempo de pared, tiempo del trabajo y muestras de RSS cada 100 ms. La tabla usa medianas de pared y el mayor pico muestreado. RSS puede contar páginas compartidas varias veces y omitir procesos muy breves. En la serie R3 quedaron al menos 4,03 GiB de RAM disponible. El mayor uso medio observado de CPU del equipo durante una invocación fue 48 %. Incluye otros procesos.

Para repetir, instalar psutil en el entorno de medición, tener `magick` en PATH y materializar `corpus/imagen/alpha.png` con Git LFS. Usar una salida nueva por versión y ejecutar en serie.

```powershell
$env:PYTHONHASHSEED = '1'
$env:MAGICK_OCL_DEVICE = 'OFF'
$env:CUDA_VISIBLE_DEVICES = ''
python -B -X utf8 -m bench.migracion.lotes --salida .filex-cache/medicion-r3.json
```

Cada serie comprueba una conversión individual con seis controles, 12 imágenes de calentamiento y 540 conversiones medidas. Para cada tamaño se rota el orden de los recuentos de trabajadores. Se exige coincidencia de recuentos, veredictos, primeras cinco rutas en orden, nombres y SHA-256 de todas las salidas. El control es un PNG con alfa de 200 × 200 convertido en WebP. El medidor aborta con menos de 3 GiB de RAM libre, al superar 600 segundos por invocación o 1.200 segundos por serie. Los informes locales quedan en `.filex-cache/r3/base.json` y `cand.json`.

## HTTP y MCP

El [diagnóstico HTTP](../../bench/migracion/diagnostico_lote.md) envía dos solicitudes consecutivas de 25 imágenes. Se ejecutaron seis series de 50 archivos con el orden 1, 4, 4, 1, 1, 4. Las seis duraciones por configuración corresponden al campo `ms` del trabajo. Excluyen el intervalo de sondeo del cliente. Incluyen la lectura de diagnóstico al publicar cada archivo.

| Trabajadores | Duración de cada trabajo de 25 imágenes, ms | Mediana, ms |
| ---: | --- | ---: |
| 1 | 3.100,7 · 3.028,5 · 3.093,7 · 3.087,3 · 3.084,3 · 3.162,9 | 3.090,5 |
| 4 | 1.451,7 · 1.462,5 · 1.362,6 · 1.509,1 · 1.555,4 · 1.518,0 | 1.485,8 |

La mediana bajó un 51,9 %. Las 300 salidas coincidieron con el control en publicación, cierre y lectura final. También pasaron dos ensayos iniciales de 50 imágenes, incluido `00940.webp`. MCP por stdio con cuatro trabajadores conservó el orden de las cinco rutas de ejemplo y los 10 hashes esperados. Se usó el SDK instalado con CPython 3.11.18. El SDK sigue avisando de la obsolescencia de roots. Las 12 observaciones públicas de [A1](../../contracts/v1/windows.json) coincidieron, sin actualizar la referencia.

## Fallos reproducidos y límites

- Dos entradas que producían el mismo nombre en HTTP y MCP podían dar dos éxitos con un solo archivo. Ahora se conserva la primera publicación y se informa `destino_repetido` al colisionar con ella. Un nombre ya existente da `destino_existente`. La entrada ausente o denegada conserva el motivo opaco.
- Un tercero podía crear el destino mientras el motor escribía y perder su archivo. Se comparte la publicación exclusiva del escritorio. Se usa renombrado sin reemplazo en Windows y enlace duro en POSIX. Entre volúmenes se copia a un temporal del destino antes de publicar. Las pruebas simulan el cruce y el disco lleno. El sistema POSIX debe admitir enlaces duros. Se probó el enlace duro en el sistema temporal de un contenedor Linux.
- Una salida retirada o sustituida antes del cierre podía seguir contándose como éxito. Se comprueba la identidad del archivo, tamaño y fecha de modificación al cierre y se corrigen índices, totales y rutas. El fallo se identifica como `salida_no_disponible`. Esta comprobación no detecta toda modificación de contenido en el mismo archivo ni garantiza que siga disponible tras el cierre. El incidente histórico de A2 continúa sin causa demostrada.
- Un lector de Windows que mantuvo abierto el JSON durante 40 ms impidió guardar un cierre. Se reprodujo `cancelled` en memoria y `working` en disco. Se reintenta el reemplazo ante un fallo de permisos con esperas acumuladas de hasta 150 ms y se vuelve a leer el registro antes de declarar un huérfano. Si el almacenamiento sigue fallando, el resultado puede quedar disponible solo en memoria.
- El cambio de `nucleo.py` cambia la huella común de los perfiles locales. Se deben revalidar los perfiles necesarios. Se conservan los cinco sondeos distribuidos. Las conversiones individuales de CLI, HTTP y MCP mantienen la política previa.

## Comprobaciones finales

En Windows con CPython 3.11.18 pasaron las 44 pruebas de migración y 327 de las 328 de regresión dirigida. Una prueba se omitió por falta de una ruta real que rasterizara hacia un destino con texto. En el contenedor Linux local, con red desactivada, 2 CPU y 512 MiB de límite, pasaron 39 pruebas de publicación, orden, cancelación, lotes y persistencia. El cruce de volúmenes y la falta de espacio se simularon en las dos plataformas. El paquete se instaló sin red y conservó los cinco sondeos.

Los resultados originales y trazas quedan fuera de Git en `.filex-cache/r3/`. La ronda siguiente estudia la verificación de transparencia y el coste real de PyO3 por formato. El estudio largo A2 se conserva sin repetir.
