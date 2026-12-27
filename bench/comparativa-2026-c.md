# Frente C · Documentos y preservación

**MEASURED, 27 de diciembre de 2026.** Cuatro herramientas ejecutadas. De [13 asignaciones](comparativa-2026/c.csv), nueve entregaron el formato pedido con las opciones indicadas y cuatro quedaron bloqueadas antes de la conversión. Las repeticiones miden estabilidad de una muestra. La validez acredita un archivo utilizable, incluso cuando contiene errores de transcripción.

## Qué se recuperó

- **D1.** Una petición por servicio. Gotenberg con LibreOffice 26.8.3.1 y Stirling Office Convert entregaron dos páginas legibles. Se revisaron visualmente ambas. En la primera se pudieron extraer «UNO 9-Ñ», la tabla «Código / Importe», «7-B» y «4.827,31». La segunda conserva «DOS 12-K» y la imagen FX sin recorte visible. Los PDF pesaron 23 055 y 13 458 bytes respectivamente.
- **G1.** El endpoint de LibreOffice por sí solo entregó dos páginas PDF. Con la etapa explícita `render` en la **misma petición**, Gotenberg entregó 3/3 ZIP íntegros con el PDF y dos JPEG de 1500 × 844. Se decodificaron y revisaron los títulos UNO y DOS y los fondos rojo y azul. RGB central (254,0,0) y (0,0,254). Los JPEG coincidieron byte a byte con los producidos por una segunda petición manual a `/forms/pdf/render`. Con `pages=2` se recibió el PDF y únicamente el JPEG azul. Esto demuestra una cadena solicitada explícitamente. Queda pendiente saber si hay selección automática de esa ruta.
- **O3.** Las salidas válidas conservaron las seis filas nativas una vez cada una en orden de columna. Docling sin OCR devolvió exclusivamente esas filas. Su JSON con OCR contiene seis bloques de texto de la primera página y cuatro de la segunda, incluido un encabezado. En las tres ejecuciones con OCR el detector de orientación de Tesseract indicó pocos caracteres en la primera página. El proceso terminó con código 0 y mantuvo esas seis filas.

### Reconocimiento de D5

Cada fila resume tres repeticiones por caso con la misma distancia de edición. O3 puntúa solo la página escaneada. El denominador es la última línea de [la referencia](../corpus/pdf/REFERENCIA-d5.txt), normalizada a NFC y espacios simples. Una sustitución deliberada en 1893 dio distancia 1 frente a 0 en el control intacto.

| Producto y opciones | Entrega | Casos | Errores / 610 | CER | Códigos exactos de 3 |
|---|---|---|---:|---:|---|
| Docling, Tesseract español | TXT | O1 y O3 | 8 | 1,31 % | 7-B y 12-K |
| OCRmyPDF predeterminado | PDF | O2 | 121 | 19,84 % | Ninguno |
| OCRmyPDF español, skip | PDF | O2 y O3 | 69 | 11,31 % | Ninguno |
| OCRmyPDF español, skip y 300 ppp | PDF | O2 y O3 | 20 | 3,28 % | 12-K |
| Stirling predeterminado | PDF | O2 y O3 | 147 | 24,10 % | Ninguno |
| Stirling español, skip-text | PDF | O2 y O3 | 83 | 13,61 % | Ninguno |

**El lector afecta la puntuación.** La tabla usa el TXT directo de Docling y `pdftotext -enc UTF-8` de Poppler 26.01.0 para los PDF. Al repetir la lectura de los mismos 27 PDF con `pymupdf.open(archivo)[-1].get_text()` de PyMuPDF 1.28.2, OCRmyPDF dio 119, 69 y 20 errores respectivamente. Stirling dio 116 y 76. Por ejemplo, Poppler separó «daño s» y cambió el orden de varias palabras del último párrafo en Stirling con español. Para comparar con FileX se deben usar las cifras del mismo lector.

Todas las filas conservaron literalmente 4.827/2026, 14, 15-402 y 1893. Ninguna recuperó 9-Ñ en el escaneo. Docling leyó 9-% y OCRmyPDF a 300 ppp produjo 7-A y 9-4. OCRmyPDF estimó entre 78 y 97 % de palabras correctas en ese modo, sin identificar estos cambios. Stirling devolvió HTTP 200 y un PDF sin un aviso específico de códigos. La precisión del TXT y la de una capa de texto PDF se interpretan por separado.

OCRmyPDF predeterminado rechazó O3 en 3/3 intentos por texto previo (código 6). El modo `skip` sí conservó el texto y el color. En **todos** los PDF OCR entregados, las muestras RGB de PyMuPDF 1.28.2 a 144 ppp fueron idénticas a las de entrada, por página. Se comprobó la capa de texto con Poppler 26.01.0 y búsqueda y extracción por rectángulo en PyMuPDF. Queda pendiente la selección manual en un visor. Poppler intercala columnas en la primera página tanto en el original como en la salida. PyMuPDF lee una columna completa y luego la otra en ambos.

## Versiones y costes

Ver la [matriz de revisiones objetivo](../docs/superpowers/plans/2026-12-27-comparativa-filex.csv) y el [registro de intentos](comparativa-2026/c/intentos.csv). El registro conserva 53 filas de conversiones y diagnósticos, con código de proceso o HTTP y SHA-256 de cada salida. Las columnas RGB indican igualdad por página. Los PDF llevan fechas y sus hashes pueden variar. Los tiempos concurrentes no sirven para clasificar velocidad.

- Docker Desktop 4.90.0, Engine 29.7.2, Linux amd64 en Windows, 2 CPU y 2 GiB por herramienta. Sin privilegios adicionales, sin volúmenes del anfitrión ni puertos publicados. Las pruebas HTTP se hicieron por loopback dentro de cada contenedor. La preparación de dependencias tuvo red y se desconectó antes de copiar documentos.
- Gotenberg 9.17.1-libreoffice, 387 MB comprimidos. La [diferencia de dos commits](https://github.com/gotenberg/gotenberg/compare/v9.17.1...99a55985ab8349054e417da7b1ec182a4d54802a) incluye cambios en PDF. El resultado corresponde a la imagen publicada.
- Docling Slim 2.159.2. Se interrumpió la descarga del archivo fuente al aislar la prueba. Se usó PyPI. Los [cinco commits adicionales](https://github.com/docling-project/docling/compare/v2.159.2...168a5cba42d953604ff1c2fd7c6fe6e848e0efcb) no cambiaron los módulos PDF. Los dos juegos de pesos de diseño descargados ocupaban 164 MiB cada uno. En CPU se utilizó PyTorch 2.10.0. El intento `spa1` falló por ausencia de Rtree. Se instaló 1.4.1 y se repitió como `es1–3`. La instalación reducida carecía de XlsxWriter para python-pptx, ajeno a las entradas PDF.
- OCRmyPDF 17.16.0 reinstalado desde el commit exacto. Python 3.13.14, Tesseract 5.5.4 y Ghostscript 10.07.1. En la imagen base, `PATH` incluía una carpeta inaccesible del usuario root. La búsqueda de jbig2 abortó O2 (código 15, `default1–3`). Las filas `clean1–3` repiten los valores predeterminados con un PATH legible. `ppp300-` añade únicamente sobremuestreo al modo `skip`.
- Stirling-PDF 3.6.3, revisión OCI exacta, 699 MB comprimidos. Java 25.0.5. El registro confirmó OCRmyPDF 17.14.2 como motor con Tesseract 5.3.4. Por tanto, Stirling y OCRmyPDF comparten componentes. El arranque de fábrica sin root falló al crear un enlace en `/usr/local/bin`. Se lanzó el JAR directamente. La API exigió autenticación HTTP 401, por lo que se creó una instancia efímera sin red y sin inicio de sesión. La imagen carecía de español. Se copió el mismo `spa.traineddata` de la base local, SHA-256 `6f2e04d02774a18f01bed44b1111f2cd7f3ba7ac9dc4373cd3f898a40ea6b464`.

## Repetición local

Comandos para Bash con Docker. Partir de la raíz, con D1, G1 y O3 preparados por [el generador común](comparativa-2026/entradas.py). La base local `filex-native:r5-receta` tenía ID `sha256:87877b6d07ef82548b8926f906d86315d036c80ef4675a19f94f7013ef246158`. Para otra máquina usar una imagen equivalente con Python 3.13, venv, Ghostscript, Tesseract con spa y eng y Poppler. Documentar cualquier diferencia. Cada repetición usa nuevos nombres de salida.

```bash
base=filex-native:r5-receta
g=gotenberg/gotenberg@sha256:c2f555e834bebc3a51602d0a6911002880576a0b86b35424f28b39635edf7864
s=stirlingtools/stirling-pdf@sha256:140fb187a1a4d6b3fc2d10713c24c52eced6f0898743ce277a77d14ca57d8667
in=.venv-compara/inputs
cfg=bench/comparativa-2026/c
limits=(--security-opt no-new-privileges --cap-drop ALL --cpus 2 --memory 2g)
docker run -d --name c-got --network none "${limits[@]}" "$g" gotenberg --api-port=3330
docker cp "$in/D1.docx" c-got:/tmp/
docker cp "$in/G1.pptx" c-got:/tmp/
url=http://127.0.0.1:3330/forms/libreoffice/convert
docker exec c-got curl -fsS -F files=@/tmp/D1.docx "$url" -o /tmp/D1.pdf
docker exec c-got curl -fsS -F files=@/tmp/G1.pptx "$url" -o /tmp/G1.pdf
docker exec c-got curl -fsS -F files=@/tmp/G1.pptx --form-string 'stages=[{"op":"render","format":"jpeg"}]' "$url" -o /tmp/todos.zip
docker exec c-got curl -fsS -F files=@/tmp/G1.pptx --form-string 'stages=[{"op":"render","format":"jpeg","pages":"2"}]' "$url" -o /tmp/dos.zip
docker exec c-got curl -fsS -F files=@/tmp/G1.pdf -F format=jpeg http://127.0.0.1:3330/forms/pdf/render -o /tmp/manual.zip
```

Usar los [paquetes de Docling](comparativa-2026/c/doc-final.txt) y [los de OCRmyPDF](comparativa-2026/c/ocr-deps.txt). La segunda lista corresponde a la preparación previa a reinstalar el código.

```bash
for c in c-doc c-ocr; do
  docker run -d --name "$c" "${limits[@]}" --user 1000:1000 -e HOME=/tmp -e USER=benchmark --entrypoint sleep "$base" 3600
  docker exec "$c" python3 -m venv /tmp/v
done
docker cp "$cfg/ocr-deps.txt" c-ocr:/tmp/deps.txt
docker exec c-ocr /tmp/v/bin/pip install --only-binary=:all: -r /tmp/deps.txt
docker exec c-ocr /tmp/v/bin/pip install --no-deps --force-reinstall https://codeload.github.com/ocrmypdf/OCRmyPDF/zip/be105958dda2e06e22ac6bafd12fac6092f3f676
docker cp "$cfg/doc-final.txt" c-doc:/tmp/deps.txt
docker exec c-doc /tmp/v/bin/pip install --no-deps --index-url https://download.pytorch.org/whl/cpu torch==2.10.0+cpu torchvision==0.25.0+cpu
docker exec c-doc /tmp/v/bin/pip install --no-deps --only-binary=:all: -r /tmp/deps.txt
docker exec c-doc env HF_HUB_DISABLE_XET=1 /tmp/v/bin/docling-tools models download layout
docker exec c-doc sha256sum /tmp/.cache/docling/models/docling-project--docling-layout-heron/model.safetensors
for c in c-doc c-ocr; do
  docker network disconnect bridge "$c"
  docker cp "$in/O3.pdf" "$c:/tmp/O3.pdf"
done
docker cp corpus/pdf/escaneado_d5.pdf c-doc:/tmp/O1.pdf
docker cp corpus/pdf/escaneado_d5.pdf c-ocr:/tmp/O2.pdf
doc=(docker exec c-doc env HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2 PATH=/tmp/v/bin:/usr/local/bin:/usr/bin:/bin docling convert --device cpu --num-threads 2 --artifacts-path /tmp/.cache/docling/models --no-tables --fail-on partial)
for i in O1 O3; do
  "${doc[@]}" --ocr --ocr-engine tesseract --ocr-lang spa --to text --output-file "/tmp/$i.txt" "/tmp/$i.pdf"
done
"${doc[@]}" --no-ocr --to text --output-file /tmp/native.txt /tmp/O3.pdf
"${doc[@]}" --ocr --ocr-engine tesseract --ocr-lang spa --image-export-mode placeholder --to json --output-file /tmp/O3.json /tmp/O3.pdf
ocr=(docker exec c-ocr env PATH=/tmp/v/bin:/usr/local/bin:/usr/bin:/bin ocrmypdf)
opts=(--mode skip -l spa --output-type pdf --optimize 0)
for i in O2 O3; do
  "${ocr[@]}" "${opts[@]}" "/tmp/$i.pdf" "/tmp/$i-skip.pdf"
  "${ocr[@]}" "${opts[@]}" --oversample 300 "/tmp/$i.pdf" "/tmp/$i-300.pdf"
  "${ocr[@]}" "/tmp/$i.pdf" "/tmp/$i-default.pdf"
done
```

El modelo Heron usado corresponde a `8f39ad3c0b4c58e9c2d2c84a38465abf757272d8` y el SHA-256 de los pesos fue `00333a43451945aaf89db8ca9c0a17e75d1537c17db60fdb91aa95f4c7929e0c`. Revisar el hash antes de interpretar cambios.

```bash
work=$(mktemp -d)
lang=/usr/share/tesseract-ocr/5/tessdata/spa.traineddata
docker cp "c-ocr:$lang" "$work/spa.traineddata"
docker create --name c-stir --network none "${limits[@]}" --user stirlingpdfuser -e SERVER_PORT=3331 -e SECURITY_ENABLELOGIN=false -e SYSTEM_ENABLEANALYTICS=false --entrypoint java "$s" -Xmx1050m -jar /app/app.jar
docker cp "$work/spa.traineddata" "c-stir:$lang"
docker cp "$in/D1.docx" c-stir:/tmp/
docker cp "$in/O3.pdf" c-stir:/tmp/
docker cp corpus/pdf/escaneado_d5.pdf c-stir:/tmp/O2.pdf
docker start c-stir
docker exec c-stir curl --retry 10 --retry-connrefused --retry-delay 3 -fsS http://127.0.0.1:3331/v1/api-docs -o /tmp/spec.json
url=http://127.0.0.1:3331/api/v1
docker exec c-stir curl -fsS -F fileInput=@/tmp/D1.docx "$url/convert/file/pdf" -o /tmp/D1.pdf
for i in O2 O3; do
  docker exec c-stir curl -fsS -F "fileInput=@/tmp/$i.pdf" "$url/misc/ocr-pdf" -o "/tmp/$i-default.pdf"
  docker exec c-stir curl -fsS -F "fileInput=@/tmp/$i.pdf" -F languages=spa -F ocrType=skip-text "$url/misc/ocr-pdf" -o "/tmp/$i-skip.pdf"
done
docker cp c-doc:/tmp/O1.txt "$work/O1.txt"
python -X utf8 "$cfg/medir.py" "$work/O1.txt"
docker cp c-ocr:/tmp/O3-300.pdf "$work/O3-300.pdf"
docker exec c-ocr pdftotext -enc UTF-8 /tmp/O3-300.pdf - > "$work/O3.txt"
python -X utf8 "$cfg/medir.py" "$work/O3.txt" --pdf "$in/O3.pdf" "$work/O3-300.pdf"
```

Aplicar [el evaluador](comparativa-2026/c/medir.py) a cada salida. Para Stirling copiar el PDF a `c-ocr` con otro nombre antes de extraer su texto con el mismo Poppler. Recuperar los ficheros de interés con `docker cp` y retirar los cuatro contenedores temporales al finalizar. Docker marcó Stirling como `unhealthy` porque la comprobación incorporada consulta el puerto fijo 8080. La API del ensayo escuchaba en 3331 y sus entregas se verificaron por separado.

## Polyglot

**MEASURED en preparación, PENDING en conversión.** Descargar el [Compose de 2018](https://github.com/ncsa/Polyglot/blob/280065f15e5b5a2602e0ac06688f4d38bb84cb8c/docker-compose.yml). `docker compose -f docker-compose.yml config --services` en Compose 5.5.1 rechazó los cinco servicios declarados en la raíz. `docker manifest inspect ncsa/polyglot:develop` devolvió un manifiesto v2. `docker manifest inspect ncsa/converters-imagemagick:develop` rechazó el tipo `application/vnd.docker.distribution.manifest.v1+prettyjws`. Corregir solo el YAML no resuelve I3.

El [Dockerfile](https://github.com/ncsa/Polyglot/blob/280065f15e5b5a2602e0ac06688f4d38bb84cb8c/docker/polyglot/Dockerfile) menciona ejecución como root y dependencias de Bintray. No se arrancó la pila. Para reabrir I3, G1, G2 y G3 se necesita una receta reproducible con imágenes compatibles y conversores pertinentes, un servicio aislado y una primera ruta funcional antes de retirar un motor. El [grafo descrito por NCSA](https://ssa.ncsa.illinois.edu/isda/software/polyglot/) se conserva como antecedente de diseño.
