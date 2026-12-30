# Pruebas rápidas L0 y L1

Desde la raíz del repositorio, usar Python 3.11+, ImageMagick (`magick` en PATH) y el PNG de Git LFS materializado en `corpus/imagen/alpha.png`. El medidor utiliza CPU y un único trabajador persistente. Desactiva OpenCL de ImageMagick, oculta las tarjetas CUDA y mantiene temporales, cachés y bloqueos de la prueba en un directorio privado. No requiere Rust, Docker, HTTP ni psutil.

```powershell
python -X utf8 -m unittest pruebas.test_migracion_rapido -v
python -X utf8 -m bench.migracion.rapido L0
python -X utf8 -m bench.migracion.rapido L1 --lote 10 --salida .filex-cache/r1-antes.json
```

Tras el cambio, repetir en el mismo equipo, con el mismo entorno, almacenamiento y carga externa. Ejecutar las mediciones de una en una.

```powershell
python -X utf8 -m bench.migracion.rapido L1 --lote 10 --base .filex-cache/r1-antes.json --salida .filex-cache/r1-despues.json
```

- **L0** da una observación de funcionamiento con un presupuesto predeterminado de 120 segundos.
- **L1** da tres observaciones y su mediana con un presupuesto de 600 segundos. Usar `--segundos` entre 1 y 600 por ejecución y `--lote` entre 1 y 50 (10 por defecto). Una comparación de dos ejecuciones tiene como máximo 20 minutos de medición. El supervisor interrumpe al trabajador al agotar el presupuesto.
- La prueba comprueba la versión de la CLI, el motor, la calidad 80, el límite de cuatro hilos y la ruta directa PNG → WebP. El control inicial comprueba una imagen de 200 × 200 con alfa. Cada conversión exige los seis controles de [A2](estudio.md). Fuera del cronómetro se comprueban las rutas resultantes y el SHA-256 de cada WebP frente al control. Un fallo impide publicar el informe. Los archivos de salida del informe deben ser nuevos.

## Lectura del JSON

`inicio_filex_ms` mide una inicialización del núcleo y su inventario para PNG. En `mediana_ms` y `muestras_ms`, `arranque_cli` mide un proceso nuevo con `filex --version` y `cli_una` incluye el arranque y una conversión verificada de una imagen. `lote` mide el lote completo con la instancia Python ya inicializada. `plan`, `ejecucion` y `verificacion` desglosan ese lote con los mismos límites de etapa que A2. Queda fuera de esas tres etapas el coste de publicación, bloqueos y limpieza. Cada mediana se calcula por separado.

`aperturas_verificador` cuenta las aperturas de lectura realizadas mediante `open` en el módulo verificador al convertir una sola imagen de control, antes de cronometrar. Un recuento alto orienta la revisión de firmas, cabeceras y transparencia. Cada comprobación sigue siendo necesaria.

`cambio_pct` indica la variación de las medianas frente a la base. Un valor negativo significa menos tiempo. La comparación exige nivel, tamaño, repeticiones, plataforma, versión de Python, motor, controles y huellas de entrada y salida iguales. Usar estas muestras pequeñas para detectar tendencias y regresiones. Para decidir una migración siguen siendo necesarias las comprobaciones de paridad y el [estudio completo](estudio.md).

## Prueba de planificación con inventario fijo

El comando `python -m bench.migracion.planificacion --salida .filex-cache/plan-antes.json` recorre las declaraciones estáticas de seis adaptadores, sin iniciar motores. Ejecutar primero en una copia con el planificador de `d47ca02` y el medidor de R1. Repetir con el código nuevo y `--base .filex-cache/plan-antes.json --salida .filex-cache/plan-despues.json` usando la ruta de la base guardada. Los directorios deben existir y los archivos de salida deben ser nuevos.

La prueba fija el orden de adaptadores y ordena por clave las aristas de cada uno. La lista de formatos ráster de ImageMagick se declara con un conjunto en Python. Sin fijar el orden, una repetición exploratoria dio 89 diferencias. El informe ahora exige la misma huella de inventario antes de comparar las decisiones completas. La normalización solo se usa en el experimento. El planificador de producción mantiene el orden que recibe. La estabilidad de los empates entre procesos con inventarios ordenados de forma distinta queda como asunto independiente.

## Mediciones del 29 de diciembre de 2026

Windows, CPython 3.13.13, ImageMagick 7.1.2-38, un trabajador, OpenCL desactivado y cachés de prueba privadas. Las 235 aristas dieron 1.190 pares origen–destino. Cada decisión incluye el camino seleccionado, sus costes, el aviso, el motivo de rechazo y las alternativas en orden. Las cuatro pasadas, con semillas de Python 1 y 2, coincidieron en los 1.190 pares. La suma del tiempo de búsqueda excluye la creación del inventario, la serialización y el cálculo de huellas. El tiempo PNG → WebP es la mediana de siete grupos de 20 búsquedas dividida por 20.

| Orden | Versión | Semilla | Matriz completa (ms) | PNG → WebP (ms) |
| ---: | --- | ---: | ---: | ---: |
| 1 | Base | 1 | 9.052 | 8,76 |
| 2 | R1 | 2 | 3.994 | 5,95 |
| 3 | R1 | 1 | 3.829 | 5,05 |
| 4 | Base | 2 | 9.705 | 10,49 |

Para L1 se usaron seis ejecuciones de tres muestras con lotes de diez, en orden base, R1, R1, base, base y R1. Las dos primeras se tomaron en el árbol principal antes y después de la edición. Las siguientes alternaron el árbol actualizado y una copia de la base en el mismo volumen. El [CSV](rapido.csv) conserva las 18 muestras sin rutas locales. Cada WebP coincidió con el control de A2. El verificador abrió tres veces el PNG y tres el WebP en cada control.

| Mediana de nueve observaciones por versión | Base (ms) | R1 (ms) |
| --- | ---: | ---: |
| Planificación de diez entradas | 108,65 | 67,29 |
| Ejecución de ImageMagick | 1.382,33 | 1.336,87 |
| Verificación | 344,37 | 342,90 |
| Lote completo | 2.092,45 | 1.923,70 |

La mediana de planificación bajó un 38,1 %. El tiempo total varió mucho. La primera comparación dio un lote un 6,1 % más lento y dos muestras nuevas superaron los cinco segundos. La mediana agregada del lote fue un 8,1 % menor. También varió el coste de `--version`, que no usa el algoritmo modificado. La evidencia respalda la mejora de la búsqueda y no permite atribuirle una mejora estable de extremo a extremo. Estas pruebas cortas no sustituyen a A2.

La optimización cambia la huella de `grafo.py`. Los certificados locales generados con la huella anterior quedan fuera de la nueva clave de caché por diseño. Las mediciones no reutilizan perfiles anteriores. Se mantienen el control de vigencia y las evidencias originales.
