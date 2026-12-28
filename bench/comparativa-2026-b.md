# Frente B · Interfaces, lotes y fidelidad

**27 de diciembre de 2026.** Las [25 asignaciones](comparativa-2026/b.csv) corresponden al [plan y sus entradas](../docs/superpowers/plans/2026-12-27-comparativa-filex.md). Hubo 23 entregas válidas, una inválida y una indeterminada. Una entrega válida se abre en el formato solicitado. La fidelidad se evalúa aparte. Las repeticiones confirman el mismo ejemplo y cuentan una vez.

**Alcance.** Se ejecutaron las interfaces de ConvertAgent, los formularios HTTP de ConvertX y la web local de VERT. Para SnapOtter y Transmute se ejecutaron los adaptadores de las revisiones fijadas. Quedan pendientes en ambos la experiencia web, autenticación, cola y gestión de lotes del producto. Una advertencia ausente en el adaptador podría aparecer en otra capa. No comparar velocidades en esta ejecución concurrente.

## Qué comprobar antes de aceptar un resultado

| Caso | Observación medida |
|---|---|
| I1 | Los cinco produjeron WebP de 200 × 200. Los 40 000 bytes de alfa coinciden con el original, incluidos los semitransparentes. El prefijo SHA-256 del canal es `7a8fe0eeea2a712e`. |
| I2 | En ConvertX, Vips informó un fallo. Al elegir ImageMagick, las tres descargas marcadas `Done` como AVIF fueron PNG de 42 868 B. En este entorno, ImageMagick carecía de delegado HEIC. SnapOtter y Transmute entregaron `ftypavif` con AV1, 1920 × 1080 y errores absolutos medios RGB de 0,70034 y 1,40590 sobre 255. |
| I3 | ConvertX y VERT entregaron PNG de 1920 × 1080, con la orientación del JPG y un error absoluto medio de 0,01715 por componente RGB. |
| V1 | El MKV contiene vídeo H.264 y dos pistas AAC diferenciables de aproximadamente 440 y 880 Hz. ConvertAgent, ConvertX, SnapOtter y Transmute devolvieron MP4 H.264 con una sola pista AAC de 10,008 s y lengua `und`, sin advertencia específica en la capa medida. Se repitió tres veces por herramienta. |
| A1 | VERT produjo tres FLAC idénticos (SHA-256 empieza por `a9f1a8a54fc7645b`). Conservó 8 s a 44 100 Hz y 16 bits. El WAV mono se volvió estéreo con canales idénticos, el pico pasó de 4095 a 2896 y el error absoluto medio por canal fue 763,61 unidades PCM. No apareció aviso del cambio. |
| D1 | ConvertAgent y ConvertX mantuvieron dos páginas, «UNO 9-Ñ», «7-B», «4.827,31», «DOS 12-K» e imagen FX. Coincidieron los renderizados de ambas páginas. En Transmute, tres PDF conservaron texto e imagen pero reunieron las dos páginas en una. Los avisos de Pandoc se referían a traducciones. |
| B1 | Los cinco caminos permitieron recuperar nueve WebP y rechazaron la entrada de 16 bytes. ConvertX mostró nueve estados `Done` y una descarga inhabilitada. VERT identificó `10.png`, permitió bajar el ZIP con 01–09 y ofreció reintentar con ImageMagick. En las otras tres pruebas se hizo un bucle externo. Como los nueve PNG son copias idénticas, la identidad se comprobó por nombre. |

## Cómo repetir

Se usó Windows x64, Docker Linux sin red durante la conversión y el entorno de motores `filex-c13:latest` con FFmpeg 8.1.1-4, ImageMagick 7.1.2-24 y LibreOffice 26.2.4.2. Montar solo el corpus y las entradas generadas en lectura, con un directorio de salida nuevo por intento. En LibreOffice usar un usuario existente como `nobody` y un perfil temporal escribible. El UID 1000 sin entrada de usuario produjo `User installation could not be completed`. Se repitió D1 con el perfil operativo. El contenedor de motores procede de una versión previa de ConvertX. Se compiló aparte la aplicación asignada. El resultado I2 depende de los códecs instalados.

### [ConvertAgent · faa0f0b](https://github.com/vid-factory/convertagent/tree/faa0f0b875ee8f5845259d2d0d8f9034fc1528e7)

Con Node 24.24.0, `npm ci` rechazó diferencias entre el manifiesto y el bloqueo. Usar `npm install --ignore-scripts --no-audit --no-fund` en un directorio temporal con el manifiesto y compilar con `node node_modules/typescript/bin/tsc -p tsconfig.json`. La resolución sin bloqueo instaló 163 paquetes. Para el piloto también se confirmó I1 resolviendo desde el archivo de bloqueo.

```sh
node dist/cli.js formats
node dist/cli.js convert /in/imagen/alpha.png --to webp --output /res/I1.webp
PORT=3320 node dist/api/server.js
MCP_PORT=3321 node dist/mcp/server.js
```

Iniciar ambos servicios por separado. Consultar `/health`, `/v1/formats` (20 acciones) y en el segundo `/mcp/tools`. Enviar `{"sourceType":"path","source":"/in/imagen/alpha.png","action":"png->webp"}` a `POST /v1/convert` o `POST /mcp/call/convert_file`. Leer `outputPath`. Cambiar la ruta y acción por `docx->pdf` o `any-video->mp4`. La CLI dedujo `mkv->mp4` y falló. Las tres repeticiones REST de V1 y una solicitud por la ruta propia entregaron el mismo audio.

**X1 queda indeterminada para MCP estándar.** CLI, REST y la segunda API coincidieron en I1 y D1, y rechazaron el PNG roto con salida 1 o HTTP 500. La solicitud JSON-RPC `initialize` a `/mcp` obtuvo 404. Las rutas propias no prueban interoperabilidad MCP.

### [ConvertX · 40a13c3](https://github.com/C4illin/ConvertX/tree/40a13c3cb3d6b9de3772a14bbe61707c336c987e)

Bun 1.2.2 resolvió 144 paquetes con `bun install --ignore-scripts` al no reconocer la versión del bloqueo. Ejecutar `bun run build:client` y `bun run src/index.tsx` en una copia nueva con `NODE_ENV=production`, `PORT=3322`, `MAX_CONVERT_PROCESS=1`, `ALLOW_UNAUTHENTICATED=true` y `HTTP_ALLOWED=true` solo dentro del contenedor sin red. El segundo perfil para D1 usó 3324.

Automatizar desde el bucle local con cookies. Hacer `GET /`, luego `POST /upload` multipart con un campo `file` por fichero. En `POST /convert` enviar el campo `file_names` como arreglo JSON y `convert_to` igual a `webp,vips`, `avif,vips`, `avif,imagemagick`, `png,vips`, `mp4,ffmpeg` o `pdf,libreoffice`. Consultar `/results/{jobId}` hasta los estados finales y leer cada enlace `/download/…`. Se usó un cliente HTTP en lugar de un navegador. En I2 se eligió explícitamente el segundo motor.

### [VERT · 0575327](https://github.com/VERT-sh/VERT/tree/057532724cbc0756448a7b87bbbab56549a4961d)

Bun resolvió 396 paquetes. Con Bun 1.2.2 falló `util.parseEnv`. Compilar con Node 24.24.0 ejecutando los dos pasos de `build` de `package.json`, Paraglide y Vite, con `PUB_DISABLE_ALL_EXTERNAL_REQUESTS=true`, `PUB_ENV=production`, `PUB_HOSTNAME=localhost:3323` y `PUB_VERTD_URL` vacío.

En Playwright con Chromium 153.0.8010.12 usar contextos nuevos en inglés, bloquear los service workers e interceptar las solicitudes. Servir `build/` para `127.0.0.1:3323` con COOP `same-origin` y COEP `require-corp`. Abortar todo otro host. Cargar los archivos con `input[type=file]`, elegir el destino en *Set all to*, pulsar *Convert all* y *Download all*. Abrir el ZIP. Se observaron intentos bloqueados a la raíz de `eu.vertd.vert.sh` y `usa.vertd.vert.sh`. Las conversiones terminaron sin ese servicio. Estas solicitudes por sí solas no prueban subida de archivos.

### [Transmute · a648ce8](https://github.com/transmute-app/transmute/tree/a648ce85381113810a75b88d2f6141e1414940a4)

En Python 3.13 cargar `backend/core` y `backend/converters` en el entorno temporal de motores. Instalar las dependencias binarias de los módulos usados según `requirements.txt`, incluidos Pillow 13.0.0, sus complementos AVIF, JXL y HEIF, PyPandoc 1.17 y WeasyPrint 70.0. Fue necesario aportar libmagic y su base 5.47-4 de Debian. Para cada entrada copiar los bytes a `get_settings().upload_dir` con base `uuid.uuid4().hex` y su extensión original. Usar `Clase(ruta_absoluta, directorio_de_salida, origen, destino).convert()` con formatos sin punto. Usar `PillowConverter` para I1, I2 y B1, `FFmpegConverter` para V1 y `PyPandocConverter` para D1. La última ruta pasa por HTML antes de generar el PDF.

### [SnapOtter · d0cce15](https://github.com/snapotter-hq/SnapOtter/tree/d0cce154e9b9eb9689592115eaabf78149cb2618)

La imagen pública amd64 `2.4.0` de 3 887 327 594 B declara `eb42ad0`, anterior a la revisión del plan. Se evitó mezclar versiones. En Node 24 con Sharp 0.35.5 importar `convert` de `packages/image-engine/src/operations/convert.ts` y usar `(await convert(sharp(origen), {format})).toBuffer()` para WebP y AVIF. En B1 capturar el error de cabecera corrupta.

En V1 cargar `apps/api/src/routes/tools/convert-video.ts` con Bun, Zod 4, `lib/media-tool.ts`, `packages/media-engine` y los módulos `shared/src/tool-errors.ts` y `shared/src/server/subprocess-limit.ts`. Se sustituyeron el registro de la ruta por una función que captura la definición y la clase de error de validación de recorte por una clase local sin uso en esta prueba. Se ejecutó el `processV2` original con `settings={format:"mp4"}`, una entrada en memoria con su nombre, directorio temporal por repetición, señal y registro de progreso. Se abrió el `scratchPath` devuelto.

Para O1 ejecutar `runTesseractPdf(ruta, temporal, {language:"es", pages:"all", enhance:false})` desde `packages/ai/src/tesseract-pdf.ts` con los módulos `tesseract`, `tesseract-languages`, errores compartidos, Sharp, Ghostscript y Tesseract 5.5.4 con `eng`, `spa` y `osd`. Repetir con `language:"auto"`. Comparar el campo `text` completo, incluido el encabezado `--- Page 1 ---`, con la última línea de la referencia D5 tras normalizar NFC y espacios. Distancia de edición en español de 31/610 (5,08 %) y automática de 30/610 (4,92 %). Ambas conservaron las cuatro cifras 4.827/2026, 14, 15-402 y 1893, y dos de tres códigos. Leyeron «9-4» en lugar de «9-Ñ».

## Verificación independiente

En FFmpeg 8.1.2 decodificar las imágenes a RGBA y comparar cada cuarto byte desde el índice 3 en I1. Para I2 e I3 medir las diferencias RGB de las imágenes decodificadas y comprobar el tipo por firma y códec. En A1 usar PCM `s16le` sin fijar canales ni frecuencia. En V1 comprobar `ffprobe -v error -show_entries stream=codec_name,duration:stream_tags=language -of compact archivo` y `ffmpeg -v error -i archivo -map 0:a -f streamhash -`. En D1 abrir cada PDF con PyMuPDF 1.28.2, extraer el texto de cada página y revisar las imágenes rasterizadas. Las entradas, salidas y perfiles temporales se mantienen fuera del repositorio.
