# Handoff de migración · 29 de diciembre de 2026

Rama local `nucleo/migracion-base`. Último cierre de [R3](ronda-3.md) en `3eecb9f`, código en `c1752d6`. Árbol limpio al preparar esta entrega. Sin publicación remota ni campañas activas. **R4 está pendiente y PyO3 aún no está integrado.** No reiniciar A2.

## Arranque de R4 · decidir si conviene migrar la lectura de transparencia

La primera entrega es una comparación por formato. En [R2](ronda-2.md), el análisis de alfa consumió el 91,65–92,46 % del tiempo de **verificación** de un PNG de 200 × 200 convertido en WebP. La verificación completa ocupó el 18,9–25,0 % del lote en [A2](../../bench/migracion/decision.md). Son experimentos distintos. Medir ambas proporciones en la misma ejecución antes de estimar el ahorro total.

1. **Medir Python persistente.** Partir de [verificacion.py](../../bench/migracion/verificacion.py) y [rapido.py](../../bench/migracion/rapido.py). En [verificador.py](../../filex/verificador.py), separar el tiempo de `_alfa_min_png` y `_alfa_min_webp` desde `_medir_alfa_i2`. Incluir imágenes opacas, con transparencia, truncadas y de varios tamaños. Guardar tiempos de lectura, decodificación y conversión completa.
2. **Evaluar el coste del cruce.** Si hay margen de ahorro, probar PyO3 de forma aislada. Medir llamada, bytes copiados, lectura y pico de memoria. Usar la misma fuente abierta, presupuestos, motores y número de trabajadores. Mantener los seis controles, los avisos y la distinción entre archivo truncado y presupuesto agotado. Evitar cambios en las funciones cubiertas por [huella.py](../../filex/huella.py) durante el experimento.
3. **Decidir por carga.** El [plan](../superpowers/plans/2026-12-28-migracion-rust-python-typescript.md) propone exigir paridad y una reducción repetible de al menos 20 % en la mediana de extremo a extremo o en memoria máxima, con una regresión del p95 de hasta 5 %. Si la evidencia no alcanza, conservar Python y documentar el resultado. Mantener certificaciones separadas por implementación.

Si se retoma en paralelo, repartir entre perfilado Python, casos de paridad, evaluación del cruce PyO3 y coordinación. Ejecutar las mediciones sensibles en serie. Para la primera pasada usar CPU, un trabajador, hasta 10 minutos por prueba y 20 por comparación.

### Comprobación rápida desde la raíz

En este equipo, usar el entorno de mediciones con CPython 3.13.13, ImageMagick en PATH y `corpus/imagen/alpha.png` materializado por Git LFS. Estos comandos crean una carpeta nueva y no cambian la referencia.

```powershell
$py = (Resolve-Path .venv-migracion\Scripts\python.exe).Path
$env:Path = "D:\Work\FileX\.venv-motores\ImageMagick;$env:Path"
Get-Command magick -ErrorAction Stop
$run = Join-Path (Get-Location) ".filex-cache/r4-$([guid]::NewGuid())"
New-Item -ItemType Directory -Path $run
$env:FILEX_CACHE_DIR = Join-Path $run 'cache'
$env:FILEX_CERROJO_DIR = Join-Path $run 'locks'
$env:PYTHONHASHSEED = '1'
$env:MAGICK_OCL_DEVICE = 'OFF'
$env:CUDA_VISIBLE_DEVICES = ''
& $py -B -X utf8 -m unittest pruebas.test_migracion_verificacion pruebas.test_contrato_medido -v
if ($LASTEXITCODE -ne 0) { throw "Fallaron las pruebas de verificación" }
& $py -B -X utf8 -m bench.migracion.rapido L0 --segundos 120 --salida "$run/l0.json"
```

Para la comparación estricta de A1 cambiar a CPython 3.11.18, semilla 0 y `filex-c13:latest`. Seguir el [manifiesto](../../bench/migracion/MANIFIESTO.md). La versión del intérprete afecta a los sondeos.

## Decisión

Mantener Python persistente para planificar, convertir, verificar y ejecutar OCR. Continuar con Rust para el host Tauri y TypeScript para la interfaz. Conservar `filex-probe` como experimento. No se activó ningún reemplazo de producción.

- **A1** conserva el contrato de referencia. La [auditoría R1](auditoria-r1.md) reprodujo los descartes de DOCX y PPTX al cambiar la etiqueta de la misma imagen Docker. Falta procedencia por captura para confirmar la causa histórica. Mantener la comparación estricta.
- **A2** terminó las dos sesiones de Windows y Linux con lotes de 1, 100 y 1.000. Las 12 series válidas incluyen 1.440 mediciones, 144 calentamientos y 528.480 conversiones medidas. El híbrido redujo la mediana entre 7,4 y 9,8 % en Linux y la aumentó entre 1,0 y 28,3 % en Windows. Ninguna serie alcanzó el 20 % de ahorro de tiempo. En Linux, el pico de memoria incluye archivos de bloqueo en tmpfs que el prototipo omite. Un control con 8.000 conversiones confirmó el efecto de usar destinos nuevos. Falta medir lectura, copias y cruce PyO3 por formato antes de plantear B. D sigue aplazada.
- **C1–C3** integraron el proceso Python, conversión, lotes y OCR. Commits `b45d121`, `c32f08b` y `48bc30f`. Chromium usó selección simulada con un proceso Python real. Tesseract en CPU y RapidOCR en CUDA coincidieron con la CLI en las pruebas documentadas. R1 comprobó los diálogos nativos, el rechazo de sobrescritura y la confirmación de OCR en Tauri. Queda el gesto de arrastre desde el sistema operativo.

## R1 e inicio de R2 · 29 de diciembre

- `f004f81` incorporó el [diagnóstico de lotes HTTP](../../bench/migracion/diagnostico_lote.md). En la segunda sesión de A2, lote de 1.000, turno HTTP 15, faltó `00940.webp` tras dos subtrabajos exitosos. Las 75 filas de ese intento siguen excluidas. En R1 pasaron dos grupos de 10 y otra ejecución de dos grupos de 500 con trazas en publicación, cierre y lectura final. El incidente sigue abierto. Si reaparece, preservar la traza y el directorio de fallo antes de investigar publicación y bloqueos.
- `bdbd8e8` añadió [L0, L1 y la comparación de decisiones](../../bench/migracion/rapido.md). `156ef12` optimizó la planificación en Python. Con 235 aristas ordenadas hubo paridad en los 1.190 pares. Nueve observaciones por versión sitúan la mediana de planificación de diez imágenes en 108,65 y 67,29 ms. El lote completo tuvo mucha variabilidad. No extrapolar el ahorro del planificador a la conversión.
- El cambio en `grafo.py` modifica la huella que usan los certificados locales. No se borraron cachés ni se reutilizaron certificados antiguos. Revalidar los perfiles necesarios con la versión nueva. Para aislar una regresión de este cambio se puede comparar con `bdbd8e8`, que ya incluye los medidores.
- En Windows con Python 3.11.18 pasaron 34 pruebas de migración y 92 de regresión dirigidas, incluidas las seis inicialmente omitidas en el entorno mínimo. Se validaron 12 observaciones guardadas de A1. La ejecución local usó CPU. Los archivos locales de R1 están bajo `.filex-cache/r1/` y `.filex-cache/r1-http/`.

## R2 · Núcleo Python

- `1b87d99` difiere importaciones para la ayuda, la versión y las órdenes que prescinden de OCR. `865f9ee` conserva 64 cierres recuperables en memoria, además de activos, hilos vivos y resultados sin copia fiable. Se recuperaron 320 de 320 resultados en el ensayo sintético. Consultar las mediciones y límites en el [informe R2](ronda-2.md).
- `16f5b7d` midió la reutilización de descriptores en un experimento aislado. Se conservan el verificador y sus sondeos. El análisis de transparencia absorbió cerca del 92 % del tiempo de verificación en la imagen de prueba.
- `c81b8cb` guarda el inventario real de cada caso en `procedencia.json`. Con CPython 3.11.18, semilla 0 y `filex-c13:latest` coincidieron las 12 observaciones de A1. El otro alias reprodujo los descartes distintos en DOCX y PPTX. Mantener la comparación estricta y revisar la etiqueta junto al ID completo. Los archivos locales están en `.filex-cache/r2/`.

## R3 · Lotes y publicación

- `4c7771e` midió la CLI con uno, dos y cuatro trabajadores. En R3, para 50 imágenes PNG pequeñas, las medianas de pared fueron 8,16, 5,24 y 4,08 s. Pasar de uno a cuatro llevó el pico RSS muestreado de 49,0 a 99,6 MiB. El [informe](ronda-3.md) distingue el efecto del paralelismo del cambio de versión.
- `0ceed07` y `c1752d6` comparten la publicación exclusiva en los lotes y detectan pérdidas al cierre. HTTP y MCP habilitan el reparto con `--trabajadores-lote 2` o `4` al arrancar. La CLI conserva `--trabajadores`. El valor inicial sigue siendo uno. Hay un identificador público por lote y se propaga la cancelación a los grupos.
- Se verificaron 300 conversiones HTTP adicionales en doce trabajos de 25 imágenes. Con cuatro trabajadores la mediana de trabajo fue 1,49 s frente a 3,09 s con uno. Hubo paridad en los 10 archivos de MCP y las 12 observaciones A1. El incidente histórico HTTP sigue abierto. Archivos locales en `.filex-cache/r3/`.
- El cambio de `nucleo.py` invalida perfiles locales anteriores. Revalidar los necesarios sin sustituir los cinco sondeos distribuidos. Pasaron 371 pruebas en Windows y 39 en un contenedor Linux, incluidas las de publicación con enlaces duros. Se omitió una prueba de rasterización por falta de una ruta real. El cruce de volúmenes fue simulado.

## Pendientes independientes de R4

- **HTTP.** Continúa sin explicación la pérdida histórica de `00940.webp`. R3 protege la publicación y comprueba identidad, tamaño y fecha al cerrar. No cubre modificaciones posteriores. Conservar las trazas si reaparece.
- **R5.** Probar el arrastre desde el Explorador a Tauri y medir la espera entre el fin del trabajo y su notificación. Seguir la [guía de escritorio](escritorio.md).

## Evidencia y comprobaciones

- [Plan](../superpowers/plans/2026-12-28-migracion-rust-python-typescript.md) · [Decisión](../../bench/migracion/decision.md) · [Protocolo y límites](../../bench/migracion/estudio.md) · [48 filas agregadas](../../bench/migracion/estudio.csv).
- **R3 local.** En `.filex-cache/r3/`, `base.json` y `cand.json` contienen las series de la CLI, `serie-*/traza.jsonl` las HTTP, `referencia/` la captura A1 y `suite311-final.log` la regresión dirigida. La copia `cand/` es la versión medida, anterior a los últimos ajustes de cancelación y persistencia. Retomar desde Git.
- **A2.** Código productivo medido en `48bc30f`. Medidor en `9a40e2a`. Se usó una copia fija. El código de diagnóstico, la exportación CSV y el control de memoria se añadieron después.
- Solo en este equipo, `.filex-cache/a2-48bc30f/` guarda `err.log` del intento fallido, `resume.log`, `resume.err.log`, `mem-fresh.jsonl`, `mem-reuse.jsonl` y `results/` con `config.json`, `summary.json`, `informe.md`, las 12 series y el intento `*.interrupted`. Las rutas locales y los datos brutos quedan fuera de Git.

Desde la raíz, usar Python 3.11+ con `jsonschema` para la validación de contratos. El último comando solo necesita los resultados locales y no vuelve a convertir archivos.

```powershell
git status --short --branch
python -X utf8 -m unittest discover -s pruebas -p "test_migracion*.py" -v
python -X utf8 -m bench.migracion.validar
python -X utf8 ci/integridad.py
python -X utf8 -m bench.migracion.informe_estudio .filex-cache/a2-48bc30f/results
```
