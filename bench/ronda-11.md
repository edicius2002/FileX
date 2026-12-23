# FileX · Ronda 11

**MEDIDO · 23/12/2026 · Windows x64 y Python 3.11.** La rama local
`nucleo/r11-p1` parte del cierre de R10. La certificación usa una muestra
por conversión directa y los parámetros predeterminados de la instalación.

| Evaluación | Total | Completas | Parciales | Avisos | Omitidas | Fallos |
|---|---:|---:|---:|---:|---:|---:|
| Directas, seis motores | 233 | 228 | 0 | 0 | 5 | 0 |
| A3, cadenas documentales | 203 | 177 | 0 | 26 | 0 | 0 |
| B3, cadenas nativas | 40 | 29 | 0 | 11 | 0 | 0 |
| A3 y B3 | 243 | 206 | 0 | 37 | 0 | 0 |

Las 233 entradas conservaron su veredicto y cobertura respecto de R10.
Se renovaron 173 sondeos con la huella `451e47d50544e67c` y se reutilizaron
las 233 entradas en otra caché sin diferencias. El plan local eligió
216 rutas directas y 243 encadenadas. La cifra de 233 incluye adaptadores
que pueden conectar el mismo par de formatos y operaciones excluidas.

## Qué cambió

Los 243 pares coinciden con los de R10. Cambiaron 15 recorridos elegidos
por el planificador, dos desde PPTX, once desde TeX y dos desde TXT.
Se conservaron los 166 resultados completos, los 19 avisos de reducción
de ICO y los 13 avisos de página. De los 45 parciales, 40 pasaron a completos
y cinco a aviso. El contraste final registró 231 coincidencias, siete salidas
de página única y cinco de cuadro único. Todos los controles de las muestras
coincidieron con el resultado esperado para ese tipo de salida.

### Libros

Se guardaron los EPUB intermedios y sus salidas de diez orígenes a AZW3
y MOBI. El lector admite el paquete `EPUB/content.opf` de Pandoc con
portada, un capítulo y guía externa. Comprueba anclas, cuerpo, título,
autores y navegación. Para PalmDOC distingue la variante sin índice de
la que incluye un tráiler por registro. El perfil de Calibre sigue acotado.

Las 20 muestras coincidieron. Al cambiar una cifra visible del cuerpo del
EPUB sin alterar el índice ni los atributos de la tabla, las 20 dieron D9.
Las [pruebas de libros](../pruebas/test_libros_r11.py) incluyen un ancla
ausente y controles con y sin título de capítulo. Los perfiles desconocidos
y el contenido visual de las ilustraciones requieren comprobación aparte.

### Vídeo e imágenes

El GIF intermedio empezaba con un cuadro opaco a lienzo completo y después
usaba transparencia para conservar píxeles anteriores. La sonda mantiene
la cobertura de alfa sólo cuando los controles y rectángulos permiten esa
composición. WebP cuenta los bloques ANMF sin sumar el lienzo. Para una
pista de imágenes AVIF se cotejan las tablas de muestras y tiempos.

La regla `I-SEQ` contrasta el número de imágenes o páginas. El ensayo
independiente de miniaturas cotejó 24 cuadros en 16 salidas y 25 en cuatro
salidas a AVIF, PDF, TIFF y WebP. En los cinco JPG la única imagen se
parecía más al último cuadro. Se avisa de la pérdida de secuencia.
Para elegir un cuadro en el original se puede usar `--fotograma N`.
El recuento y las miniaturas no prueban audio, temporización ni igualdad
píxel a píxel. Véanse las [pruebas del verificador](../pruebas/test_secuencias_r11.py).

## OCR y portabilidad

La suite final de Windows ejecutó 851 pruebas en 536,17 s. Pasaron 844 y
se omitieron siete. Tres requieren NVENC, una requiere CUDA, una depende
de una ruta de rasterizado ausente, una necesita un ráster local y Windows
impidió sustituir un archivo abierto en la última. Tras regenerar el ráster
a 400 ppp, pasaron aparte las cinco pruebas de geometría. Estos conjuntos
se solapan. Pasaron los nueve controles de integridad y la instalación
aislada sin red del paquete con los cinco archivos de sondeos intactos.

Las [mediciones de CPU](../PLAN-OCR-GPU.md#ronda-11--ocr-en-cpu) incluyen
RapidOCR, EasyOCR y PaddleOCR, además del PDF buscable generado con
Tesseract. El orden por filas es experimental y sólo se activa por petición.
La primera página del inventario tuvo 2 de 13 importes exactos en su celda
a 200 ppp, 11 a 300 y 13 a 400. Se evaluó una sola página.
Un PDF sintético en blanco produjo cero caracteres y aviso. En la página
del escaneo d2 con una línea nativa añadida, la lectura combinada conservó
esa línea una sola vez. Quedan por evaluar hojas escaneadas en blanco con
ruido, marcas y transparencias del reverso.

En el contenedor local `filex-native:r5-receta` con Python 3.13.14, sin red
y con la fuente en solo lectura, pasaron 155 entradas de ImageMagick,
Ghostscript y FFmpeg. PDF → PDF se omitió. De 75 pruebas dirigidas, 74
pasaron y una se omitió por falta de Docker dentro del contenedor.
La prueba de modificación durante la copia usa un motor simulado.

## Reproducción

Con los seis motores disponibles y `FILEX_CACHE_DIR` en una carpeta nueva,
ejecutar desde la raíz con Python 3.11. Elegir nombres de informe nuevos.

```powershell
python -X utf8 -m filex certificar --repetir --timeout 120 --exportar cert.json
python -X utf8 scripts/renovar_sondeos.py cert.json
python -X utf8 scripts/matriz_rutas.py --instalacion --grupo A3 --ejecutar --auditar --salida a3.json
python -X utf8 scripts/matriz_rutas.py --instalacion --grupo B3 --ejecutar --auditar --salida b3.json
python -X utf8 -m unittest discover -s pruebas -v
python -X utf8 ci/integridad.py
python -X utf8 ci/paquete.py --sin-red
```

La evidencia local de R11 está en `.filex-cache/r11/` fuera de Git.
Los informes de matriz registran el HEAD de inicio, anterior al commit
de los cambios que se estaban midiendo. La huella de contrato identifica
el verificador probado. La [guía](../GUIA-DE-USO.md) describe cuándo
renovar los sondeos.

**PENDIENTE.** Validación en otro equipo físico, Linux nativo con todos
los motores, instalación completa sin red, CUDA y NVENC compatibles en
Windows, lotes largos de OCR sin carga concurrente y verificación de la
selección en visor. La VRAM disponible en dos consultas fue 5.734 y
5.714 MiB, por debajo de los 6.000 MiB requeridos.
