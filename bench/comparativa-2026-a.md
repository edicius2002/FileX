# Frente A · Rutas y formatos

El 27 de diciembre de 2026 se revisaron las [31 asignaciones](comparativa-2026/a.csv) de la [matriz](../docs/superpowers/plans/2026-12-27-comparativa-filex.csv). Trece dieron entregas válidas, una dio un archivo inválido, diez carecían de ruta y siete quedaron bloqueadas. Una entrega decodificable puede perder información. G3 y X1 son contrastes que no se deben sumar como conversiones independientes.

**Decisión.** Comprobar el contenido después de cada ruta. En convertr el plan etiqueta como libre de pérdidas una ruta que elimina una pista. En p2r3 el segundo itinerario para diapositivas conserva más información que el primero. FileX podría ofrecer todas las páginas con una comprobación de cardinalidad y orden, además de su selección explícita. Ver [resultados de FileX](comparativa-2026/r.csv).

## Condiciones y reproducción

Usar [las muestras y los criterios del plan](../docs/superpowers/plans/2026-12-27-comparativa-filex.md) y [el generador de entradas](comparativa-2026/entradas.py). Copiar los archivos a una carpeta de entradas de solo lectura y crear otra vacía por intento. La corrida local conserva registros en `.venv-compara/A/out` fuera de Git. Los SHA indicados para resultados son prefijos de SHA256. Las revisiones de código se indican con el prefijo del commit. No se midió rendimiento durante las ejecuciones concurrentes.

Los binarios Linux se ejecutaron en Docker con la imagen local `filex-c13:latest` de ID `sha256:3def4d4b40713da27a9e98137a0dce169231c1663413042b3752cdcc62e6080f`. Desde el directorio de prueba que contiene `lab` y `out`, el piloto se reproduce así en PowerShell, con una carpeta nueva para cada salida.

```powershell
docker run --rm --network none --user 1000:1000 --security-opt no-new-privileges --cap-drop ALL --cpus 3 --memory 2g -e HOME=/tmp -e XDG_CONFIG_HOME=/tmp/config -v "${PWD}/lab:/lab:ro" -v "${PWD}/out:/out" -w /out --entrypoint /lab/cv filex-c13:latest /lab/alpha.png -o piloto.webp
```

Se verificaron imágenes con Pillow 12.2.0, documentos con PyMuPDF, LibreOffice y Pandoc, y pistas con ffprobe y FFmpeg 8.1.1. La comprobación de audio usa `ffmpeg -v error -i entrada -map 0:a:0 -f s16le -` y repite con `0:a:1` donde hay segunda pista. Para identificar los tonos se cuentan cruces ascendentes de cero por segundo. Para A1 se compara el SHA256 del PCM sin cambiar frecuencia ni canales.

## convertr · Medido en 6683fd8

Compilar [la revisión fijada](https://github.com/Mark1708/convertr/tree/6683fd8705cee216cc1930e34f006b39779df26a) con Go 1.26.5, `GOOS=linux`, `GOARCH=amd64`, `CGO_ENABLED=0`, `go mod download` y `go build -buildvcs=false -o cv ./cmd/convertr`. Binario de unos 17 MB, SHA256 `c783f0a41b25db42`. Conservar `cv doctor` y `cv formats --dot`. Los motores detectados incluyen ImageMagick 7.1.2-24, LibreOffice 26.2.4.2 y Pandoc 3.9.0.2.

Ejecutar `cv entrada -o salida` por defecto y en directorios distintos con `--route-policy quality`, `--avoid-lossy` y `--max-hops 1`. Iniciar `cv serve --addr 127.0.0.1:3310 --api-only` en el mismo contenedor. Consultar [GET /api/v1/routes](https://github.com/Mark1708/convertr/blob/6683fd8705cee216cc1930e34f006b39779df26a/docs/api.md) con `from` y `to`, y luego con `mode=quality`, `avoid_lossy=true` y `max_hops=1` por separado. Para X1 enviar el campo multipart `file` a `/api/v1/upload`, pasar `upload_id`, `from` y `to` en JSON a `/api/v1/convert` y consultar `/api/v1/jobs/{id}` hasta `done` antes de descargar el resultado. El primer sondeo de D1 terminó demasiado pronto. Al ampliar la espera, la descarga HTTP se completó.

| Caso | Resultado observado |
|---|---|
| I1 | Las cuatro políticas y HTTP entregan el mismo WebP de 200 × 200, SHA256 `90ee6be60a81393a`. Los 40 000 valores alfa coinciden. |
| V1 | FFmpeg pasa de H.264 con dos AAC a H.264 con un AAC. La duración pasa de 10,023 a 10,008 s. Dos tonos de 440 y 880 Hz pasan a uno de 440 Hz. Sin idioma declarado en la fuente, salida `und`. Seis MP4 idénticos, SHA256 `7e91d6bd14c1c4a9`, tres por defecto y uno por cada variante. Código 0, sin aviso de descarte. La API marca `lossy=false`. |
| D1 | El PDF de Pandoc reúne las dos páginas en una, tres veces por defecto. Se leen UNO 9-Ñ, Código, Importe, 7-B, 4.827,31 y DOS 12-K. Conserva la imagen y añade el número 1. No advierte del salto perdido. Ocurre también con `--avoid-lossy`, un salto máximo y HTTP. Calidad cambia a LibreOffice y mantiene las dos páginas. |
| G1 y G2 | La API devuelve `not_found` y la CLI sale con código 1 en las cuatro políticas. Ni PPTX a JPG ni EPUB a RTF ofrecen una ruta inicial para G3. |
| X1 | Igualdad binaria en I1 y concordancia de texto, imagen y número de páginas en D1, incluida la misma pérdida. |

## p2r3 · Medido en la imagen publicada a65b5d6

La imagen no correspondía al objetivo `4d86414`. El [diff entre revisiones](https://github.com/p2r3/convert/compare/a65b5d60db0e0f58afb08895e4b4311df4339129...4d86414078d3a0c74397df826ed999eb24f4c921) afecta al manejador SQLite y su prueba. El CSV identifica la revisión efectivamente medida. Las capas comprimidas suman unos 266 MB.

Obtener `ghcr.io/p2r3/convert@sha256:73ad5ced1f0ac8b7dc27efb26d454b2c7ccaa075305e9a193e02710de933fd9e`. Crear un contenedor detenido con `docker create` y copiar `/usr/share/nginx/html` con `docker cp`. Servir su carpeta `convert` localmente con los [encabezados del proyecto](https://github.com/p2r3/convert/blob/a65b5d60db0e0f58afb08895e4b4311df4339129/src/securityHeaders.cjs). En Chrome 159.0.8154.113 con Playwright, perfil temporal, service workers deshabilitados y solicitudes externas bloqueadas, esperar la inicialización del grafo. Adjuntar el archivo, buscar la extensión, pulsar el botón exacto `Convert` y guardar las descargas de `Save`. Leer los registros de la página. Para G3 denegar en el navegador solo `**/*mupdf*` antes de cargar la aplicación. No incluir en los resultados los intentos de automatización que pulsaron la cabecera o adjuntaron el fichero antes de la inicialización.

| Caso | Resultado observado |
|---|---|
| I1 | Fallan meyda y qoiFu. canvasToBlob entrega WebP 200 × 200 con alfa exacta. |
| I2 | ImageMagick entrega AVIF 1920 × 1080, 2116 bytes. Tres salidas idénticas, SHA256 `5c7b7475e3d44a05`. Error absoluto medio RGB de 0,78, 0,56 y 0,91 sobre 255. En 1320 píxeles de la esquina superior izquierda el alfa baja de 255 a 254. |
| V1 | Mediabunny conserva H.264 y ambas AAC mono a 44,1 kHz en tres intentos. Duración de contenedor de 10,008 s. Los tonos decodificados son de 440 y 880 Hz. |
| A1 | Mediabunny entrega FLAC de 8 s, 44,1 kHz mono. Las 352 800 muestras PCM coinciden, SHA256 `11947a6ccc547b5c`. |
| G1 | MuPDF a SVG y svgToBlob a JPEG producen una sola página blanca vertical de 420 × 595 con ambos títulos negros. Se pierden las áreas roja y azul y el diseño, sin aviso. Tres JPEG idénticos, SHA256 `617466df2376c3fa`. |
| G2 | EPUB a HTML y Pandoc a RTF. Tres fragmentos idénticos, SHA256 `74dd2fc004b9e8a6`, sin cabecera `{\rtf`. Con `pandoc -f rtf -t plain` se recuperan Árbol UNO, Código 9-Ñ, imagen, Pie rojo, Río DOS e Importe 4.827,31 en orden. Con `soffice --headless --convert-to txt:Text` aparecen los códigos literales. Se clasifica como archivo inválido por falta de estructura RTF autónoma. |
| G3 | Al fallar MuPDF, el sitio avisa, reconstruye el grafo y elige pptxRenderer a PDF y pdfjs a JPEG. Anuncia dos salidas en tres intentos. En el primero el capturador solo recogió la primera. En los dos siguientes se guardaron ambas y se verificaron UNO rojo y DOS azul, 1280 × 720, SHA256 `827ddd68d8a20d43` y `7d77e60e34273d00`. |

## frogConvert · Paquete MCP medido, REST bloqueada

El ZIP de código `2c18e30` quedó incompleto tras 110 segundos y npm respondió 404 para `frogconvert/3.6.2`. Se probó el [paquete oficial de la versión 3.6.2](https://github.com/ogfrench/frogConvert/releases/tag/v3.6.2), commit `fa3bed2`, archivo `frogconvert-chatgpt-linux-x64-v3.6.2.zip` de 82 MB y SHA256 `6d712b41450919102590b7aec13de16eff5e8c52228beb7e5e52188a878393d0`. Esta medición se limita al paquete Linux. Comparte origen con p2r3.

Ejecutar `bin/frogconvert mcp` por stdio con `FROGCONVERT_ESSENTIALS=1`, `FROGCONVERT_DISABLE_BROWSER_BRIDGE=1` y `FROGCONVERT_DENY_OVERWRITE=1` según el manifiesto del ZIP. Tras `initialize`, `notifications/initialized` y `tools/list` se descubrieron ocho herramientas. `list_formats` muestra ocho extensiones orientadas a datos. `find_conversion_path` y `convert_file` rechazaron I1, I2, V1, G1, G2 y D1. Sin Essentials el grafo creció a 453 nodos y 60 420 aristas, pero falló la inicialización WASM de ImageMagick y Pandoc. El intento `bin/frogconvert api --port 3311` no ofreció HTTP en 3311 ni en 3000. Reabrir con el árbol completo de la revisión objetivo, sus submódulos y la API operativa. No inferir cobertura general de esta distribución.

## OmniConvert · Medido en bb312b1

Con Python 3.13.13, Typer 0.30.1 y Rich 15.0.0 aislados, usar el [árbol fijado](https://github.com/kegouro/Omniconvert/tree/bb312b13d3218f08daff81c967a38c2b8e8271cd) con `src` en `PYTHONPATH`. Ejecutar `python -m omni_convert formats`, `path origen destino` y `convert entrada salida`. Tras un plazo agotado en un subproceso se llamó a la misma aplicación Typer con los argumentos de cada comando en un intérprete único. El registro contiene 17 pares. Se rechazaron I3, A1, D1, G1, G2 y O1 antes de ejecutar motores. No hay candidato para G3. El [algoritmo](https://github.com/kegouro/Omniconvert/blob/bb312b13d3218f08daff81c967a38c2b8e8271cd/src/omni_convert/core/pipeline.py) usa BFS con una cola y agrupa tramos si se indica `--via`.

Como control fuera de la matriz, crear `m.sqlite` con una tabla `datos(n INT)` y una fila 9. Tanto `convert m.sqlite salida.json` como la variante `--via csv` anuncian SQLite → CSV → JSON y fallan al 50 % en los tres intentos por variante. El primer conversor entrega un directorio y el segundo intenta leerlo como archivo. Windows devuelve permiso denegado en `paso_0.csv`. Un CSV normal con cabecera n y valor 9 sí se convierte en JSON. Este control muestra por qué conviene distinguir archivos y directorios al encadenar motores.

## Morphos · Compilación cruzada bloqueada

Se compiló [13ee176](https://github.com/danvergara/morphos/tree/13ee176a273e1bcee62bc78b1fe1b0f59f66bd35) con Go 1.26.5 en Windows, `GOOS=linux`, `GOARCH=amd64`, `CGO_ENABLED=1`, Zig 0.13.0 como `CC` y `CXX` con destino `x86_64-linux-gnu.2.31`, `go mod download` y `go build -buildvcs=false -o morphos .`. El compilador Zig requirió una descarga de 80 MB. Con `MORPHOS_PORT=3312` el servidor falla al escuchar con `bad file descriptor`, incluso al variar el resolvedor y el enlace externo. Un control con `httptest` falló al inicializar el runtime de Go. No se atribuye el bloqueo al producto ni se decide qué formatos admite a partir de su README. Reabrir con compilación nativa Linux. Comprobar `GET /api/v1/formats` y enviar `POST /api/v1/upload` con campos multipart `uploadFile` y `targetFormat` para WebP, AVIF y PNG.

## Morphos · Recuperación con el contenedor oficial

**MEASURED.** La imagen de GHCR con digest `sha256:3d6f64ef386cbb6a7c5d55526e1a69da2d3661a1996d757897e92bf4369088f5` sí arrancó. La imagen no publicó una etiqueta OCI que acreditara el commit objetivo. Se informa el resultado para ese digest. El servidor y el cliente compartieron un espacio de red aislado. [Cliente HTTP](comparativa-2026/morphos.py) · [Nueve respuestas](comparativa-2026/morphos.json).

En las tres repeticiones de cada conversión se obtuvo HTTP 200 y el mismo SHA-256 por caso. Pillow decodificó WebP 200 × 200 de 2.262 B con el alfa original, AVIF 1920 × 1080 de 1.718 B y PNG 1920 × 1080 de 29.811 B. Al comparar los píxeles RGBA decodificados, en los tres casos hubo diferencias frente al original.

```powershell
$out=New-Item -ItemType Directory -Path ".venv-compara/R/morphos"
$cid=docker run --rm -d --network none --cap-drop ALL --security-opt no-new-privileges --memory 2g --cpus 2 --tmpfs /tmp:rw,nosuid,size=320m ghcr.io/danvergara/morphos-server@sha256:3d6f64ef386cbb6a7c5d55526e1a69da2d3661a1996d757897e92bf4369088f5
if ($LASTEXITCODE -eq 0 -and $cid -match '^[a-f0-9]{64}$') {
 try {
 docker run --rm --network "container:$cid" --cap-drop ALL --security-opt no-new-privileges --memory 1g --user 1000:1000 -v "${PWD}/corpus/imagen:/in:ro" -v "${PWD}/.venv-compara/R/morphos:/out" -v "${PWD}/bench/comparativa-2026/morphos.py:/test.py:ro" --entrypoint python3 filex-c13:latest -B /test.py | Tee-Object -FilePath "$out/log.txt"
 docker logs --tail 4 $cid
 } finally { docker stop $cid }
}
```
