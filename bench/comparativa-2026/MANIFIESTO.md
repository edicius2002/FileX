# Reproducción de la comparación de diciembre de 2026

[Resultados y límites](../comparativa-2026.md) · [Plan](../../docs/superpowers/plans/2026-12-27-comparativa-filex.md) · [Revisiones](../../docs/superpowers/plans/2026-12-27-comparativa-filex.csv)

## Entradas y entorno

Usar un worktree de pruebas limpio con el código de FileX en `9173d67` y esta carpeta de investigación. Ejecutar desde la raíz. Las rutas de salida bajo `.venv-compara` se reservan para una sola corrida y se excluyen de Git. Mantener los datos brutos localmente. Las recetas de los proyectos externos están en los informes [A](../comparativa-2026-a.md), [B](../comparativa-2026-b.md) y [C](../comparativa-2026-c.md). Cada informe distingue el objetivo fijado del software usado.

- Windows x64, Python 3.11.18 para FileX y MCP 2.4.0. FFmpeg y ffprobe 8.1.2, ImageMagick 7.1.2-38, Ghostscript 10.08.0, Tesseract 5.5.0.20241111 con español. PowerShell debe encontrarlos en PATH.
- Python 3.13.13 con python-docx 1.2.0 y PyMuPDF 1.28.2 para generar y leer muestras. El intérprete de RapidOCR se configura aparte. No instalar estas dependencias en el núcleo.
- Docker 29.7.2, 24 CPU y 15,44 GiB visibles. Imagen de documentos `filex-c13:latest`, ID `sha256:3def4d4b40713da27a9e98137a0dce169231c1663413042b3752cdcc62e6080f`, Pandoc 3.9.0.2. Si se reconstruye la [imagen](../../docker/Dockerfile.c13), anotar el ID y repetir la certificación.
- Se ejecutaron otros procesos y compilaciones en paralelo. Los tiempos de certificación y los de los informes funcionales sirven como diagnóstico. La comparación de latencia se ejecutó aparte. No se midió GPU.
- Antes de empezar, comprobar con `git lfs ls-files` que las entradas están materializadas. [entradas.py](entradas.py) genera DOCX, PPTX, EPUB, PDF y el lote. Los identificadores de los paquetes, las marcas de tiempo y la versión del productor pueden cambiar sus bytes. Distribuir una sola copia a los equipos.

## Procedimiento de referencia

Configurar las variables de intérpretes con rutas locales. `python` corresponde al entorno de motores y `$lector` al de generación y auditoría. Mantener una caché de certificación vacía al inicio.

```powershell
$lab = "bench/comparativa-2026"
$env:FILEX_CACHE_DIR = "$PWD\.venv-compara\R\cache"
$env:PYTHONUTF8 = "1"
$env:PYTHONPATH = "$PWD"
$env:PYTHONDONTWRITEBYTECODE = "1"
$lector = $env:FILEX_PY_LECTOR
& $lector "$lab/entradas.py"
python -m filex motores --json
python "$lab/referencia.py" base
python "$lab/interfaces.py" interfaces
python "$lab/lotes.py"
python "$lab/referencia.py" repro1 O1 O2
python "$lab/referencia.py" repro2 O1 O2
python -c "import sys;sys.path.insert(0,'bench/comparativa-2026');from referencia import root,run;d=root/'retry';d.mkdir();run(d,'certificacion',['certificar','--timeout','210'])"
python "$lab/referencia.py" posterior I1 I2 I3 A1 V1 D1 G1 G2
& $lector "$lab/evaluar.py" base interfaces posterior repro1 repro2
& $lector "$lab/contraste.py"
& $lector "$lab/pistas.py" .venv-compara/A/out/web3/V1-0.mp4
```

`referencia.py base` ejecuta primero las conversiones y después certifica con `--repetir`. Durante la corrida original se iniciaron las interfaces y las repeticiones OCR mientras corría esa certificación. `plan` imprime texto y rechazó el modificador JSON en el primer intento. [interfaces.py](interfaces.py) recupera los planes directamente con `FileX.planificar`, simula la falta de Ghostscript solo en un proceso hijo y prueba trabajos reales en HTTP de bucle local y MCP por stdio. Antes de la certificación se usó el propio intérprete de motores para Tesseract, con `TESSDATA_PREFIX` en el directorio local de idiomas. Las dos repeticiones usaron `FILEX_PY_OCR` apuntando al entorno de Tesseract. La salida textual coincidió en las tres lecturas tras normalizarla.

Para las alternativas, con un destino nuevo por intento, ejecutar estos comandos. El segundo se repite tres veces con el intérprete de RapidOCR ya preparado en `FILEX_PY_OCR`.

```powershell
New-Item -ItemType Directory -Force -Path .venv-compara/R/alternativas | Out-Null
python -m filex --raiz . convertir .venv-compara/inputs/G1.pptx .venv-compara/R/alternativas/G1segunda.jpg --pagina 2 --json
foreach ($i in 1..3) {
    python -m filex --raiz . ocr corpus/pdf/escaneado_d5.pdf ".venv-compara/R/alternativas/rapid$i.txt" --motor rapidocr --dispositivo cpu --ppp 300 --json
}
```

Tras los ensayos de los tres equipos, conservar los resultados de [controles adicionales](controles.json) y de la evaluación retrospectiva con los siguientes comandos. Los patrones de cruce buscan las rutas de esta corrida. Si se cambia la distribución de directorios, actualizar las rutas y comprobar cuántos archivos coincidieron. Para puntuar un PDF adicional con PyMuPDF y Poppler, usar [medir.py](c/medir.py) como en el informe C.

```powershell
& $lector "$lab/controles.py"
& $lector "$lab/cruce.py"
$registros = python "$lab/replay.py" | ForEach-Object { $_ | ConvertFrom-Json }
ConvertTo-Json -InputObject @($registros) -Depth 12 | Set-Content -Encoding utf8 "$lab/replay.json"
```

## Controles y criterios

- Los hashes, tamaños y observaciones del núcleo están en [filex.json](filex.json). [certificacion.csv](certificacion.csv) incluye una fila por ruta y pasada. Las dos últimas columnas son conteos por motor repetidos en sus filas. En la segunda pasada 231 registros proceden de la primera. Nunca sumar ambos ensayos como intentos independientes.
- [evaluar.py](evaluar.py) comprueba los archivos con FFmpeg, ffprobe y PyMuPDF. Ensaya controles de una pista eliminada y un dígito sustituido. [replay.py](replay.py) incluye un PNG renombrado como AVIF. El archivo [replay.json](replay.json) contiene resultados del contrato de FileX aplicado **después** de la conversión, sin censo de escrituras. Las comprobaciones de terceros no se atribuyen al programa que produjo cada salida.
- [cruce.py](cruce.py) requiere las salidas de los demás equipos en las carpetas indicadas. Las búsquedas del PDF se comprueban con `search_for`. No se midió la selección manual en un visor. Para OCR, el denominador es la última línea de la referencia D5 normalizada a NFC con espacios colapsados, de 610 caracteres. Se cuentan sustituciones, inserciones y omisiones por distancia de Levenshtein.
- El orden de los capítulos se comprueba sobre el RTF y sus marcas de imagen. El indicador no prueba su maquetación en Word. Las diferencias pequeñas entre decodificadores de JPEG se informan aparte. La similitud de las señales de audio de V1 se calcula como producto escalar normalizado sin realinear, PCM mono a 44,1 kHz.

## Ensayo de tiempo reproducible

Compilar el binario Linux de convertr según el frente A y colocarlo en `.venv-compara/A/lab/cv`. Este ejemplo requiere al menos 23 procesadores lógicos visibles. Si se cambia la afinidad hay que anotarlo. Los dos programas se copian al mismo sistema de archivos temporal de Linux antes de iniciar el reloj. Las conversiones se alternan sin solaparse. Se verifica el alfa de cada salida fuera del intervalo medido.

```powershell
docker run --rm --network none --user 1000:1000 --security-opt no-new-privileges --cap-drop ALL --cpus 3 --cpuset-cpus 20-22 --memory 2g --read-only --tmpfs /tmp:rw,exec,nosuid,size=256m -v "${PWD}/filex:/app/filex:ro" -v "${PWD}/bench/comparativa-2026/tiempos.py:/app/tiempos.py:ro" -v "${PWD}/.venv-compara/A/lab/cv:/cv:ro" -v "${PWD}/corpus/imagen/alpha.png:/alpha.png:ro" -w /app --entrypoint python3 filex-c13:latest -B tiempos.py 23 | Set-Content -Encoding utf8 .venv-compara/R/perf2.jsonl
python "$lab/evidencia.py"
python "$lab/consolidar.py"
```

[evidencia.py](evidencia.py) regenera los informes derivados de la referencia y [tiempos.csv](tiempos.csv). [consolidar.py](consolidar.py) verifica la correspondencia exacta de los cuatro CSV con el plan, sin aceptar duplicados. Usar una copia de trabajo distinta para una nueva medición si se quieren conservar los informes originales.
