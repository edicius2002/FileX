# R4 · Transparencia PNG → WebP con PyO3

**Se mantiene Python en producción.** El prototipo superó el umbral de tiempo de forma repetible en Linux con diez copias de `alpha.png` y dos trabajadores. Es un candidato para una prueba con imágenes distintas en el servicio real. En Windows ninguna configuración repitió un ahorro del 20 %. Los resultados se limitan a las cargas medidas.

## Resultado de extremo a extremo

Se exigió paridad de salida y controles, al menos 20 % de ahorro repetido en mediana o pico de memoria, y como máximo 5 % de regresión en p95. Un valor positivo en las columnas de ahorro indica que PyO3 tardó menos. Los pares indican sesión 1 y sesión 2.

| Imágenes | Trabajadores | Lotes por modo y sesión | Ahorro de mediana en Windows | Ahorro de mediana en Linux |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 20 | 21,0 % / 10,8 % | 18,2 % / 20,6 % |
| 10 | 1 | 3 | 1,9 % / 8,0 % | 16,4 % / 21,5 % |
| 100 | 1 | 1 | 9,7 % / 9,5 % | 13,0 % / 16,9 % |
| 10 | 2 | 3 | 25,6 % / 5,0 % | 22,3 % / 25,4 % |
| 10 | 4 | 3 | 24,3 % / −1,3 % | 27,4 % / 17,8 % |

La fila de 100 imágenes muestra un único tiempo por sesión. Para contrastar la señal en Linux se repitió el lote de diez con tres calentamientos y **30 mediciones por modo, sesión y número de trabajadores**. Los tiempos incluyen planificación, ejecución, verificación y publicación. La extensión se carga antes de cronometrar. Con varios hilos se incluye la creación y cierre del grupo.

| Trabajadores | Mediana Python, ms | Mediana PyO3, ms | Ahorro p50 | Ahorro p95 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 162,94 / 165,58 | 134,96 / 138,43 | 17,2 % / 16,4 % | 14,4 % / 14,6 % |
| 2 | 105,10 / 107,97 | 81,42 / 82,42 | **22,5 % / 23,7 %** | **17,8 % / 23,5 %** |
| 4 | 92,85 / 97,00 | 82,77 / 79,86 | 10,9 % / 17,7 % | 6,9 % / 13,7 % |

El pico de memoria es acumulado desde el arranque del proceso, incluidos calentamientos y cargas anteriores. Se midió con Job Object en Windows y `memory.peak` del cgroup v2 en Linux. En la confirmación con dos trabajadores, Python alcanzó 61,5 y 60,7 MiB frente a 62,0 y 61,6 MiB con PyO3. La ventaja aparente de memoria de la primera sesión Linux no se repitió. La copia de fuentes y la caché de archivos también pueden contar en el cgroup.

## Qué consumía el tiempo

En una pasada instrumentada independiente de diez conversiones con un trabajador se midieron juntos el lote, la verificación y los lectores. Las proporciones de esta tabla usan Python y se calculan dentro de cada pasada de la serie inicial.

| Plataforma | Alfa / verificación | Alfa / lote | WebP Python, ms | WebP PyO3, ms |
| --- | ---: | ---: | ---: | ---: |
| Windows | 91,0 % / 91,6 % | 14,3 % / 15,5 % | 169,28 / 184,14 | 33,45 / 39,00 |
| Linux | 92,9 % / 93,1 % | 21,4 % / 20,9 % | 33,58 / 34,52 | 7,08 / 6,94 |

El lector WebP concentró el coste de alfa. El PNG de referencia utiliza el filtro 0 y permanece en Python. Por imagen, el lector PNG leyó 2.780 bytes y el WebP 2.496. Rust tomó prestados los bytes de WebP. El adaptador copió 4.356 bytes de tablas por llamada VP8L. Una llamada vacía costó 68–95 ns en Windows y 17–18 ns en Linux, mediana de siete series de 100.000 llamadas. Esa cifra excluye la preparación de argumentos. El tiempo del lector sí incluye las copias y el cruce reales.

El [perfilador](../../bench/migracion/perfil_alfa.py) mide apertura, lectura y cierre de la fuente original. El tiempo restante, registrado como decodificación, incluye cabeceras, validaciones, copias, cálculo del mínimo e instrumentación. El [adaptador](../../bench/migracion/r4_native/README.md) sustituye temporalmente tres funciones internas en un proceso aislado. Mantiene la política de lectura y los presupuestos de Python. Los contadores se recogen solo en las pasadas de un trabajador.

## Límites y paridad

- El caso principal usa una imagen de 200 × 200 con plano ALPH comprimido sin transformaciones. En los PNG sintéticos de 256 × 256 con transparencia parcial o total se aceleró el filtro PNG, con 256 bytes copiados. El VP8L de salida necesitó el decodificador Python. Con el PNG opaco se omitió el lector WebP.
- En PNG → WebP, I2 admite hasta 65.536 píxeles y 1 MiB por archivo. Los casos de 1080p, 4K y 8K dieron `ok_parcial` en ambas implementaciones. Solo quedó sin cubrir `4_alfa`. Ampliar estos presupuestos cambiaría el contrato.
- Se cotejaron SHA-256, veredictos, avisos, hallazgos y cobertura. Las pruebas incluyen planos completos, corte anticipado, archivos truncados, datos corruptos, límites de bytes y píxeles y rutas de retorno a Python. Se conservan los mensajes de referencia, incluso cuando un mismo mensaje agrupa truncamiento y exceso de tamaño. Los casos dañados se prueban directamente en el verificador, fuera de las series de rendimiento.
- La comparación usa instancias persistentes de FileX, una por hilo. No mide el transporte de HTTP, MCP ni Tauri. Los hilos comparten el GIL. El prototipo carece de paquete de distribución y certificación de producción. Para abandonar la prueba basta con salir del contexto y cerrar el proceso.

## Evidencia y reproducción

[112 filas agregadas](../../bench/migracion/ronda4.csv) · [Medidor](../../bench/migracion/ronda4.py) · [Casos de paridad](../../pruebas/test_migracion_paridad_alfa.py). El CSV excluye calentamientos y omite p95 con menos de 20 muestras. Las columnas de perfil son medianas independientes. En total hubo 5.280 conversiones cronometradas sin instrumentación de fases y 600 de calentamiento o perfilado en las series publicadas.

Se usó la base `aa84db9` con los archivos experimentales de R4, CPU, semilla 1, Rust 1.98.1 y PyO3 0.29.3 en release. Windows usó CPython 3.13.13 e ImageMagick 7.1.2-38. Linux usó CPython 3.13.14 e ImageMagick 7.1.2-36 en `filex-native:r5-imagen` sin red, con 2 CPU y 2 GiB. Se comparan versiones dentro de cada plataforma. Se invirtió el orden de ejecución en la segunda sesión. Cada proceso creó caché, cerrojos y destinos nuevos.

En Windows, [compilar la extensión](../../bench/migracion/r4_native/README.md), mantener su directorio en `PYTHONPATH`, disponer de `magick` en PATH y materializar `corpus/imagen/alpha.png` con Git LFS. Usar una carpeta nueva para cada sesión.

```powershell
$py = (Resolve-Path .venv-migracion\Scripts\python.exe).Path
$env:PYTHONHASHSEED = '1'
$run = New-Item -ItemType Directory -Path ".filex-cache/r4-$([guid]::NewGuid())"
& $py -B -X utf8 -m unittest pruebas.test_migracion_paridad_alfa pruebas.test_migracion_perfil_alfa pruebas.test_migracion_ronda4
if ($LASTEXITCODE) { throw "Falló la paridad" }
foreach ($modo in 'python','pyo3') {
    & $py -B -X utf8 -m bench.migracion.ronda4 --modo $modo | Set-Content -Encoding ascii "$run/$modo.json"
    if ($LASTEXITCODE) { throw "Falló la serie $modo" }
}
& $py -B -X utf8 -m bench.migracion.ronda4 --comparar "$run/python.json" "$run/pyo3.json"
```

En Linux, compilar el mismo crate con `PYO3_BUILD_EXTENSION_MODULE=1` para el intérprete destino, con el nombre de importación `filex_r4.so`. Ejecutar cada modo como PID 1 en un contenedor independiente con cgroup v2 y copiar las fuentes a disco local del contenedor antes de medir. Añadir `--confirmar` a ambos comandos de medición para repetir la serie de 30 lotes. Mantener las series en secuencia y el límite de diez minutos por proceso y veinte por comparación.

Pasaron 62 pruebas de migración en Windows con la extensión y 108 de regresión dirigida, incluidas cuatro de FFmpeg ejecutadas por separado. En Linux pasaron 18 pruebas de R4. Se validaron las 12 observaciones guardadas de A1 sin volver a capturarlas. Los JSON locales están en `.filex-cache/r4/` con prefijos `win-`, `linux-` y `confirmation-`.
