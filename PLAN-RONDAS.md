# FileX · Plan de trabajo por rondas

**En ejecución · 23/12/2026.** Base de planificación
`30a5627`. El seguimiento de cada problema vive en [PENDIENTE.md](PENDIENTE.md).
Este plan indica quién puede empezar, qué debe entregar y qué depende de ello.

## Resultados de las rondas locales

### Ronda 11 local · Prioridad P1

**MEDIDO · 23/12/2026.** En `nucleo/r11-p1`, a partir de la ronda 10,
las 233 entradas directas conservaron veredicto y cobertura. Las 243
cadenas pasaron de 166 a 206 completas, de 45 a cero parciales y de 32 a
37 avisos. Las cinco imágenes JPG nuevas con aviso muestran un solo cuadro.
No falló ninguna cadena. El [informe de R11](bench/ronda-11.md) distingue
las propiedades verificadas de los controles específicos de las muestras.

La CLI incorpora PDF buscable con Tesseract, OCR por filas a petición y
combinación de texto nativo y reconocido dentro de una página. Se midieron
[tres tamaños en CPU y tres resoluciones del inventario de R8](PLAN-OCR-GPU.md#ronda-11--ocr-en-cpu).

**PENDIENTE.** Segundo equipo físico, Linux nativo, instalación aislada
de los seis motores, CUDA y NVENC compatibles en Windows. El PR de las
rondas 1–8 conserva el corte anterior.

### Ronda 10 local · Prioridad P1

**Corte del 23/12/2026.** Rama `nucleo/r10-p1` a partir de `d615d96`.
El PR #38 conserva el corte anterior. Con Python 3.11 y seis motores en
Windows se repitieron las 233 entradas en una caché nueva. Las cinco
omisiones por identidad o bloqueo no cambiaron. De las otras 228, todas
dieron `ok`. Solo cambiaron los cinco pares de Calibre. Se renovaron los
173 sondeos de la instalación, con huella de contrato `9804c11b617a0c69`.
Se importaron las 233 entradas en otra caché sin ejecutar conversiones ni
cambiar veredictos o cobertura. La instalación del paquete sin red y las
nueve comprobaciones de integridad pasaron.

**Regresión de Windows.** La suite completa ejecutó 838 casos en 651,56 s,
con 831 aprobados, siete omisiones y cero fallos. Se repitieron 58 pruebas
de OCR, PDF y auditoría, incluidas dos añadidas durante la suite. Pasaron
las cinco de geometría tras generar el PNG a 400 ppp. Las seis omisiones
restantes se deben a tres pruebas NVENC, una de CUDA, una conversión que
ya no rasteriza y la sustitución de un archivo abierto en Windows. La GPU
tenía 3.977 MiB libres en la consulta de esta ronda. Se mantuvo el umbral
de 6.000 MiB. Los [ensayos de CPU](PLAN-OCR-GPU.md#ronda-10--ocr-en-cpu)
incluyen perfiles, giros, márgenes escaneados, PDF y consumo de memoria.

**Libros.** El lector de EPUB, MOBI6 y KF8 comprueba el texto en orden,
autores, título y alternativas, además de la guía del índice cuando la
fuente la declara. Solo distingue un índice generado si sus enlaces y
anclas concuerdan. En las cinco muestras se cambió una cifra y apareció
D9. En PalmDB un final truncado produjo G2 y el cifrado quedó parcial.
El escritor MOBI6 de la imagen de referencia descartaba el atributo
`alt`. Se conserva por aparición durante la conversión en ese proceso
de Calibre, antes de que se calculen posiciones y compresión. El cambio
depende de la interfaz interna de MobiMLizer. Se releyeron las tres
descripciones, incluso con la misma imagen en tres capítulos. Las cinco
salidas ilustradas mantienen el cotejo visual separado de la cobertura
general. MOBI6 vuelve a comprimir sus imágenes.

**Rutas.** Con las firmas anteriores invalidadas se eligieron 251 cadenas.
El recuento siguiente usa los sondeos renovados y la instalación de seis
motores. Entre 1.225 pares hubo 35 identidades, 731 sin ruta, 216 directas
y 243 cadenas. Siete recorridos variaron respecto de R9, todos con `ok`
antes y después. Se repitieron las 243 cadenas. Los controles del
[auditor](scripts/auditar_cadenas.py) usan las muestras de certificación.
Para reproducirlos, ejecutar por separado
`python scripts/matriz_rutas.py --instalacion --grupo A3 --ejecutar --auditar --salida A3.json`
y el mismo comando con `B3` y otro nombre de archivo. Las tres imágenes sin
referencia ráster requieren Tesseract con el idioma inglés.

| Resultado de R9 | Resultado de R10 | Cadenas | Contraste final |
|---|---|---:|---|
| Correcto | Correcto | 147 | Marcadores, imágenes o iconos |
| Parcial | Correcto | 19 | Se completó el cotejo de libros |
| Parcial | Parcial | 20 | Marcadores en AZW3 y MOBI procedentes de diez formatos |
| Parcial | Parcial | 20 | Imágenes desde GIF hacia AVIF, PDF, TIFF y WebP |
| Parcial | Parcial | 5 | JPG más próximo al último cuadro del GIF |
| Aviso | Aviso | 19 | ICO limitado a 256 píxeles |
| Aviso | Aviso | 13 | Selección preventiva o efectiva de la primera página |

Los 101 cotejos de marcadores, 3 por OCR, 119 de miniaturas y 20 de ICO
pasaron tras repetir cuatro contrastes de imagen. Se conservó el umbral
de 0,12 de error relativo a la tinta. Para DOCX → PNG → JPG el error
bajó de 0,144802 a 0,034653 igualando espacio de color, canal alfa y
filtro de reducción. El texto también coincidió. Los 19 ICO con aviso
contenían 137 imágenes y se cotejaron 5.226.496 píxeles. El ICO de SVG
no requirió reducción. En los seis avisos de
MOBI se eligió la primera de tres páginas. Los seis PDF intermedios de
AZW3 y el de EPUB tenían una página. En las cinco salidas JPG de vídeo
solo se representa un cuadro, el 25 de AVI y el 24 en las restantes.
En los otros veinte destinos de vídeo se cotejaron en orden los 24 o 25
cuadros de cada salida. De los veinte libros parciales, dieciocho
procedían de EPUB de Pandoc y dos de EPUB de Calibre.
Estos controles no demuestran que se conserven el sonido, los tiempos,
la tipografía ni todas las palabras del original.

**Formatos.** El lector de OpenDML comprueba segmentos, tamaños, índices
y recuentos por pista para el perfil DIB24 descrito en PENDIENTE. En PDF
se admiten suplementos `/XRefStm` de objetos comprimidos sin ambigüedad
entre la tabla y el flujo. Ghostscript 10.08 en modo estricto confirmó las
páginas de 105 y 104 píxeles de la revisión híbrida y las cuatro de la
revisión siguiente. Los 24 PDF del corpus conservaron su resultado. Se
mantiene P1 al alternar directamente tabla y flujo con `/Prev`. Ghostscript
rechazó cuatro controles en modo estricto y al repararlos llegó a devolver
cuatro páginas en lugar de una.

**Distribución.** Se mantiene la receta de Docker con base por digest para
este corte local. Una reconstrucción cambia la identidad de la imagen y
exige medir sus aristas. No se subió una imagen ni se cambió el registro.

### Ronda 9 local · Resultados del 23/12/2026

**Corte de las rondas 1–8.** El [PR #38](https://github.com/edicius2002/FileX/pull/38)
está en borrador contra `main` en `f6ed2ab`. Pasaron integridad, Linux con
Python 3.11, 3.12 y 3.13, Windows con 3.11 y la [comparación manual de
Linux](https://github.com/edicius2002/FileX/actions/runs/51303703778).
Se midieron 53 módulos aptos en ambos ejecutores. En ausencia de Calibre se
omite el ensayo que necesita libros intermedios. La sonda de Windows escapa
los bytes de las cabeceras al imprimirlos en la consola. El trabajo siguiente
está en `nucleo/r9-fidelidad` y queda fuera de ese PR.

**Imagen.** Antes del cambio se reprodujo el `ok` incorrecto de LibreOffice
con dos diapositivas, tanto visibles como con la segunda oculta. En
`7f4b13d`, PPTX → PNG directo dio P1 en ambos casos y `ok` con una sola.
El recuento usa las diapositivas de la presentación. Una parte huérfana
del ZIP no lo incrementó y una referencia rota dio aviso. En la prueba de
dos diapositivas visibles, las páginas 1 y 2 por PDF produjeron PNG distintos
y el índice 3 conservó la salida anterior. La numeración del PDF puede
excluir las diapositivas ocultas.

**PDF.** Se ampliaron las [pruebas de revisiones](pruebas/test_pdf_r8.py)
con dos actualizaciones sucesivas de un PDF con objetos comprimidos. Se
contrastaron las posiciones físicas con cada flujo XRef y su enlace
`/Prev`. Ghostscript a 72 ppp confirmó dos páginas de 104 y 106 píxeles
de ancho tras la primera actualización, y de 104 y 107 tras la segunda.
Siete controles con referencias obsoletas, rangos inválidos, tamaño
incoherente, truncado o exceso de revisiones quedaron sin recuento fiable.
El lector limita el conjunto a 16 revisiones, 4.096 filas y 2 MiB de
datos inflados. No admite cadenas híbridas ni cambios de generación.

**OpenDML.** En [dos pistas DIB24 intercaladas](pruebas/test_avi_r9.py)
coincidieron 24 cuadros decodificados por FFmpeg en cuatro variantes.
Al retirar el segundo segmento, FFprobe anunció cuatro cuadros por pista y
leyó dos. El control independiente rechazó 1.288 truncados, un segmento
extra y 14 daños, incluidos índices cruzados. Sustituir un cuadro sin
cambiar su longitud conservó índices válidos. El perfil de laboratorio
admite hasta 16 pistas DIB24 de igual geometría a dos cuadros por segundo.
El verificador general sigue sin acreditar esta estructura.

**Libros.** El [lector de las muestras](scripts/verificar_libros.py)
confirmó título, autores, texto, índice y cuatro recursos en los cinco
pares parciales. Los dos sin MOBI conservaron los PNG byte por byte.
Los tres con MOBI6 perdieron las tres alternativas y guardaron JPEG
con diferencias de hasta 2 sobre 255 por canal. Los controles detectaron
recursos sustituidos y daños en la portada y la guía. En PPTX y ODP
se conservaron los avisos D9. Quitar solo los pies visibles en copias de
control mantuvo las descripciones y dio `ok`. Cambiar un importe devolvió D9.

**OCR.** En [tres recortes nuevos](PLAN-OCR-GPU.md#ronda-9--cifras-partidas-etiquetas-multilínea-y-huecos-entre-códigos)
se separaron el orden y el valor. RapidOCR en CPU respetó siete huecos y
acertó 26 de 28 importes del inventario. En el censo acertó 25 de 28 cifras
de población y ninguno de doce totales de superficie en una sola caja.
Se mantiene el orden habitual, con 16 de 16 posiciones en la prosa de control
frente a nueve al ordenar por filas.

**Arranque concurrente.** Al repartir la matriz entre cuatro hilos, uno
inició FileX sin ImageMagick. Se descartaron sus 40 resultados y las 40
cadenas pasaron en un proceso independiente. La [prueba de regresión](pruebas/test_sondeo.py)
aisló dos lecturas posibles durante el arranque, una sin la clave
`contrato` y otra sin la clase del motor. Desde `ca60fcf` cada estructura
se publica completa. Se vació la caché de huellas antes de cada una de
tres tandas de cuatro hilos. Los doce arranques encontraron los mismos
seis motores y los mismos pasos en los 1.225 pares.

**Certificación.** En Windows x64 con Python 3.11.18, corpus LFS y Docker
Desktop con `filex-c13@3def4d4b4071`, las dos certificaciones de la ronda
coincidieron en veredicto y cobertura con las 233 entradas de la ronda 8.
Hubo 223 completas, cinco parciales de Calibre y cinco omisiones. Se
renovaron 173 sondeos en `5a8f6e9`. La corrección de concurrencia mantuvo
sus firmas y el informe final se reutilizó íntegro en una caché nueva.
Debian en contenedor sin red coincidió en las 156 entradas comunes.

**Matriz final en `ca60fcf`.** Se planificaron 35 identidades, 731 pares
sin ruta, 216 directas y 243 cadenas. Volvieron a ejecutarse las 243 en
cuatro hilos con los seis motores disponibles en cada uno. En las 203
documentales hubo 138 `ok`, 39 parciales y 26 avisos. En las 40 nativas,
nueve `ok`, 25 parciales y seis avisos. El total fue de 147 completas,
64 parciales, 32 avisos y cero fallos. Los 19 avisos hacia ICO y los 13
de primera página se conservan. Cambiaron siete rutas desde TEX, hacia
AVIF, BMP, GIF, ICO, ODT, PNG y WebP. Ninguna cambió de veredicto.
El control por salto deja abierta la fidelidad del contenido final.

**Pruebas y límites.** Con la matriz y pruebas dirigidas en paralelo,
Windows ejecutó 805 casos en 461,021 s con siete omisiones y cero fallos.
La ejecución empezó antes de integrar las tres pruebas OCR y la de arranque
simultáneo. Esos cuatro casos pasaron aparte, al igual que la geometría
del ráster de 8,882 Mpx. Entre 809 casos únicos pasaron 803. Quedaron fuera
tres pruebas de NVENC de referencia, el trabajador CUDA, una ruta de
rasterizado ausente y la sustitución de una entrada abierta en Windows.
En WSL2 pasaron cinco pruebas con el cliente Docker de Windows y el
adaptador temporal de rutas, incluida esa sustitución. En Debian pasaron
26 pruebas dirigidas. El paquete se instaló sin red y conservó los cinco JSON.
Las cuatro muestras de vídeo se decodificaron por completo, 24 cuadros
por muestra. Con 4.353 MiB libres se usó CPU en H.264, HEVC y AV1 a ocho
y diez bits. Siguen pendientes Linux nativo, otro equipo físico y NVENC
compatible en Windows. Los tres módulos de prueba nuevos de esta rama
esperan medición en los ejecutores de GitHub.

Además de la [matriz de rutas](#reproducción), ejecutar con los
seis motores disponibles y una caché nueva por entorno. Para el OCR,
seguir el [procedimiento de CPU](PLAN-OCR-GPU.md#repetir-la-medición-r9).

```powershell
python -X utf8 -m filex certificar --repetir --exportar .filex-cache/r9-certificacion.json
python -X utf8 -m unittest discover -s pruebas -v
python -X utf8 -m unittest pruebas.test_sondeo.ArranqueSimultaneo pruebas.test_pdf_r8 pruebas.test_avi_r9 pruebas.test_libros_r9 pruebas.test_ocr_r9 pruebas.test_rutas_contenido.Documentos
python -X utf8 -m scripts.medir_nvenc .filex-cache/r9-video.json
python -X utf8 ci/paquete.py --sin-red
python -X utf8 ci/integridad.py
```

### Reparto original de la ronda 9

| Frente | Tarea | Criterio de cierre |
|---|---|---|
| Imagen | Dar prioridad al PNG directo de LibreOffice cuando la presentación tiene varias diapositivas | Contrastar una y varias diapositivas, también ocultas. Advertir de las omitidas. Comprobar la selección explícita y el destino previo. |
| OCR | Buscar tablas escaneadas con celdas partidas, texto multilínea y huecos entre valores | Separar orden y exactitud de las cifras. Conservar el orden de la prosa a dos columnas. |
| Libros | Revisar los cinco parciales de Calibre, la pérdida de alternativas en MOBI y el pie visible de las presentaciones | Contrastar texto, recursos y guía con lectores independientes. Conservar avisos ante pérdidas. |
| Contenedores | Extender OpenDML a varias pistas y PDF a revisiones comprimidas | Comparar cuadro por cuadro y página por página. Conservar controles truncados y de referencias obsoletas. |
| Portabilidad | Repetir en otro equipo y Linux nativo, con memoria disponible y controlador compatible con NVENC | Comparar las 233 entradas, primera pista PCM, copia documental y codificador real de cuatro muestras. |

### Ronda 8 local · Resultados del 23/12/2026

**Imágenes.** Por Ghostscript, PPTX → PDF → JPG y PPTX → PDF → PNG
entregaron una sola imagen. La primera por defecto produjo P1. Al indicar
`--pagina 1` o `--pagina 2`, los píxeles coincidieron con la referencia
correspondiente y el resultado fue `ok`. Pedir la página 3 mantuvo intacto
el archivo anterior. En PDF de tres páginas también se verificaron los
índices, la CLI y el servicio. TIFF conserva la secuencia. Véanse las
[pruebas de contenido](pruebas/test_rutas_contenido.py).

**Ruta directa pendiente.** En la instalación medida, PPTX → PNG usa
LibreOffice y entregó una imagen con `ok` para dos diapositivas. Para elegir
una concreta se puede usar `--pagina N`, que pasa por PDF. ODP se pudo
generar, pero el catálogo instalado carecía de lector para volver a imagen.
Los intentos con ODP preservaron la salida.

**Densidad.** En Debian, el PNG intermedio de SVG → PNG → PDF heredó
píxeles por centímetro. Al leer el PDF a 150 ppp, una imagen de 80 × 40
quedó en 31 × 16. Indicando pulgadas antes de aplicar la densidad se
recuperaron 80 × 40. También se comprobó la escala de un PNG de 300 × 150
al escribir el PDF a 75 y 150 ppp en los tres entornos.

**Matriz y certificación.** Con el código `b686d84` y los 173 sondeos de
`d7547b9`, se planificaron 1.225 pares en Windows. Hubo 216 directas, 243
cadenas, 35 identidades y 731 pares sin ruta. Solo cambió la ruta de
TEX → ODT, que pasó por DOCX en lugar de HTML. De las 243 cadenas ejecutadas,
147 dieron `ok`, 64 quedaron parciales y 32 dieron aviso. Sin fallos.
Los avisos fueron 19 ICO por tamaño y 13 selecciones de primera página.
Estas incluyen los dos BMP anteriores, cinco rutas de AZW3 y otras cinco de
MOBI hacia AVIF, GIF, JPG, PNG o WebP y una de EPUB a JPG. Las once últimas
figuraban como completas en la ronda 7. El control por salto deja pendiente
la comparación del contenido final de cada cadena.

En Windows y Ubuntu 26.04 en WSL2 coincidieron los veredictos y la cobertura
de las 233 entradas directas por motor. En cada entorno hubo 223 completas,
cinco parciales de Calibre y cinco omitidas, sin fallos ni avisos. Se
reutilizaron las 233 entradas en otra caché por entorno. En Debian sin red
coincidieron las 156 entradas comunes, 155 completas y una omitida.
Los seis motores compartieron equipo y los tres documentales compartieron
Docker Desktop. Siguen pendientes Linux nativo y un segundo equipo físico.

**Pruebas.** En Windows se ejecutaron 793 casos con siete omisiones y cero
fallos. Pasaron aparte el ráster de 8,882 Mpx y el trabajador RapidOCR CUDA.
En total, 788 aprobados y cinco omitidos. Tres dependen de la combinación
histórica de GPU, una de una ruta ausente y una de sustituir una entrada
abierta, que Windows impidió. Pasaron 64 pruebas dirigidas en Ubuntu,
incluida la sustitución de ruta, y 43 en Debian. También pasó la instalación
aislada del paquete en Windows sin red.

**Vídeo.** Las cuatro muestras en cada sistema conservaron códec, formato
de píxel y 24 cuadros decodificables, incluido AV1 a diez bits. En Windows
había 5.508 MiB libres y en la primera ejecución de Ubuntu 4.988 MiB, por
debajo de los 6.000 MiB de reserva exigidos para la sonda. Se usó CPU en
ambos, también al repetir en Ubuntu. La comprobación NVENC de Ubuntu
corresponde a la ronda 7.

**PDF y AVI.** En [cuatro PDF mixtos o incrementales](pruebas/test_pdf_r8.py)
los recuentos cambiaron de 6, 6, 2 y 3 a 2, 4, 4 y 4, en el orden leído
por Ghostscript. Nueve controles de daños o límites dieron P1. Se admiten
hasta 16 revisiones clásicas de generación cero con 4.096 filas acumuladas
o una revisión con XRef completa comprimida. Se validaron 23 árboles entre
24 PDF del corpus. El escaneo superior a 8 MiB requirió estimación.
El lector acepta el campo adicional `DocChecksum` de LibreOffice.
El [control de índices OpenDML](scripts/verificar_opendml.py) rechazó los
844 truncados, 15 daños internos y un segmento sobrante. Se cotejaron
píxeles con FFmpeg incluso al sustituir un color sin cambiar la longitud,
caso que los índices por sí solos aceptan. El ensayo se limita a una pista
DIB24 a dos cuadros por segundo y queda fuera del verificador general.

**Libros.** En Pandoc 3.9.0.2 se corrigió el orden de tres autores de EPUB
a PPTX y ODP. Se mantuvieron tres textos alternativos en las descripciones
accesibles y el título adicional. El pie visible sigue dando D9. En
[el ensayo de libros](pruebas/test_libros_r8.py) AZW3 conservó las tres
alternativas y MOBI6 perdió las tres. Al retirar la guía explícita del índice
se conservó la página final en el cuerpo.

**OCR.** En [las 13 filas de Ganadería](PLAN-OCR-GPU.md#ronda-8--inventario-escaneado-y-orden-de-prosa)
RapidOCR en CPU conservó 117 posiciones, los 91 valores cotejados y 13
huecos. Las descripciones y unidades se evaluaron por posición. El ensayo
por filas bajó el acierto de orden de 16 a 9 posiciones en prosa a dos
columnas y conservó 13 de 13 a una columna. Se mantiene el orden habitual.

### Ronda 7 local · Resultados del 23/12/2026

**Pruebas en Windows.** Con la última revisión se ejecutaron 773 casos,
766 aprobados, siete omitidos y cero fallos. Pasaron por separado las
pruebas de geometría y del trabajador RapidOCR CUDA con el ráster de
8,882 Mpx. Balance de 768 aprobados y cinco omitidos en Windows. Quedan
tres pruebas de la combinación histórica de GPU y controlador, una de
rasterizado sin ruta aplicable y la sustitución del archivo abierto que
Windows impidió. Esta última pasó en Ubuntu. Los nueve controles de
integridad pasaron.

**Certificación de la revisión `a5a470c`.** En Windows y en Ubuntu bajo
WSL2 coincidieron los veredictos y la cobertura de las 233 entradas de los
seis motores. Hubo 223 completas, cinco parciales, cinco omitidas y cero
avisos o fallos por entorno. En cada uno se importaron las 233 entradas en
una caché nueva y se comprobó que solo cambió la marca de importación.
Los 173 sondeos de referencia se renovaron en Windows. En el contenedor
Debian sin red coincidió la parte nativa, con 155 completas y una omitida.
Pasaron 26 pruebas dirigidas en Debian, 38 en Ubuntu y la instalación
aislada del paquete en Windows sin usar la red.

**Matriz predeterminada.** Se recalcularon los 1.225 pares tras renovar
los sondeos. Hubo 216 rutas directas, 243 cadenas, 35 identidades y 731
pares sin ruta. Se volvieron a ejecutar todas las cadenas. Las 158 completas,
64 parciales y 21 con aviso conservaron el veredicto de la ronda 6. No
hubo fallos en las muestras de la matriz. Los avisos correspondieron a
19 ICO y a dos BMP derivados de la primera página de PDF.

**Caso adicional fuera de la matriz.** Solo cambió el recorrido de
PPTX → JPG, que antes pasaba por PNG y ahora por PDF. En una presentación
de dos diapositivas, sin `pagina`, se obtuvieron dos JPEG consecutivos
con veredicto `ok`. Los 65.738 bytes coincidieron exactamente con la
concatenación de las dos salidas de 32.154 y 33.584 bytes. ImageMagick
leyó el primero. Con `pagina` 1 y 2,
cada resultado coincidió en RGB con la página respectiva del PDF. Pedir
la página 3 falló y conservó el archivo anterior. El veredicto de la
muestra de una diapositiva no cubre el comportamiento multipágina.

**Alcance de Ubuntu.** Se ejecutó Python 3.14.4 en Ubuntu 26.04 bajo WSL2,
con FFmpeg 8.0.1, ImageMagick 7.1.2-18 y Ghostscript 10.06.0. Se extrajeron
los paquetes de Ubuntu en una carpeta temporal, incluidos los complementos
de AVIF y SVG. Los tres motores documentales compartieron con Windows la
imagen `filex-c13@3def4d4b4071`. Un adaptador temporal convirtió con
`wslpath` los orígenes de montaje para `docker.exe`. Los temporales de
conversión se ubicaron en DrvFs. El cerrojo de Linux es por usuario.
Pasaron los controles de copia y sustitución de ruta y los cotejos PCM de
la primera pista a WAV y FLAC con y sin certificación. Queda la repetición
en un segundo equipo y en Linux nativo con su propio cliente Docker.

**PDF.** El lector de árboles admite una revisión con tabla de referencias
clásica completa, objetos de generación cero y longitudes de flujo directas
o indirectas. Dejó de contar menciones de `/Type /Page` en un literal, un
comentario y un flujo. En esa muestra el recuento bajó de siete a cuatro.
Una hoja fuera del árbol tampoco cuenta. Ghostscript confirmó las cuatro
hojas de cada uno de los cuatro documentos sintéticos en el orden previsto.
Ocho daños internos produjeron P1. En los 24 PDF del corpus, FileX y
Ghostscript contaron una página. El lector validó el árbol en 22. Para
`patologico_escaneado.pdf` (más de 8 MiB) y `tipico_texto.pdf` (mixto)
se utilizó la estimación anterior.

**Vídeo.** Las capturas PNG de los seis cuadros de la primera pista de un
MP4 coincidieron con la decodificación secuencial en RGB. Los tiempos fueron
0, 0,2, 0,6, 1,2, 2 y 3 segundos. Otra pista de mayor tamaño figuraba como
predeterminada. Ni esa pista ni la carátula se usaron para la captura.
Se mantuvo el destino al pedir el cuadro siete o un cuadro de un audio con
carátula. En [OpenDML](pruebas/test_avi_r7.py) coincidieron los píxeles de
los dos AVI de prueba con uno y dos segmentos. Al suprimir el segundo
segmento, FFprobe seguía anunciando cuatro cuadros y solo decodificaba dos.
FileX sigue sin verificar los índices OpenDML.

**NVENC.** En la RTX 5060 Laptop con controlador 592.27, el primer intento
se aplazó al quedar 5.020 MiB libres. Con 6.296 MiB disponibles, FFmpeg
8.1.2 de Windows informó que requería API NVENC 13.1 y encontraba 13.0.
Las tres familias completaron la conversión por CPU y se reintentó la
inicialización. No se cambió el controlador. En Ubuntu 26.04 bajo WSL2,
FFmpeg 8.0.1 abrió H.264 y HEVC. La prueba RGB de AV1 escogía YUV444P y
devolvía «No capable devices found» aun cuando YUV420P y NV12 sí funcionaban.
La sonda y el codificador AV1 ahora negocian juntos 4:2:0 a 8 o 10 bits.
El [control de codificadores](scripts/medir_nvenc.py) leyó la etiqueta de
FileX y usó FFprobe para decodificar y contar los cuadros. Las cuatro
salidas de cada entorno conservaron los 24 cuadros y la profundidad pedida.

| Entrada 4:2:0 | Windows | Ubuntu en WSL2 |
|---|---|---|
| 8 bits a H.264 | libx264 | h264_nvenc |
| 8 bits a HEVC | libx265 | hevc_nvenc |
| 8 y 10 bits a AV1 | libsvtav1 | av1_nvenc |

**Duración de audio.** La primera certificación de Ubuntu falló en
MKV → M4A. El MKV declaraba 2,003 s sin duración individual de pista. En
el M4A, el medio AAC duraba 2,0387 s y la lista de edición indicaba 2,020 s
reproducibles tras omitir 880 muestras a 48 kHz. FFprobe confirmó los
2,020 s. Se usa ese intervalo para M4A si falta la duración de la pista de
origen, hay una sola edición a velocidad normal y los relojes concuerdan.
La tolerancia sigue siendo una trama. Se probaron versiones 0 y 1 de la
lista y cinco controles de duración, velocidad o retardo incoherentes.

**Libros.** Las cinco conversiones de [tres capítulos](pruebas/test_libros_r7.py)
conservaron cuerpo, título y los tres autores en orden. Dos añadieron un
índice y las otras tres lo heredaron. El lector distinguió la guía de dos
frases idénticas dentro del cuerpo y detectó las 33 alteraciones. Los tres
pares que pasan por MOBI perdieron los textos alternativos de las tres
imágenes. Siguen los cinco parciales de Calibre. En PPTX y ODP los autores
aparecieron en orden inverso. D9 avisó al hacer visible el texto alternativo
y ante el cambio de un importe.

**OCR.** En [dos inventarios en castellano](PLAN-OCR-GPU.md#ronda-7--inventarios-en-castellano-y-prosa-a-dos-columnas),
RapidOCR en CPU acertó las 202 fechas, los 101 códigos, las 101 cantidades
y los 202 importes. Ambos órdenes lograron 89/101 filas y 796/808 celdas
exactas en orden. Las doce diferencias afectaron a las descripciones.
Son dos PDF digitales del mismo organismo. En los controles sintéticos no
apareció texto en los cinco huecos. La variante por filas alteró la prosa
a dos columnas, por lo que se mantuvo el orden habitual en producción.

#### Reparto original de la ronda 7

| Frente | Trabajo | Comprobación para cerrar |
|---|---|---|
| OCR | Reservar inventarios en castellano y tablas de otras fuentes antes de ajustar el orden | Comparar filas exactas, cifras, fechas y códigos. Revisar celdas vacías y confirmar que la prosa a dos columnas sigue en orden. |
| Libros y presentaciones | Probar más diseños MOBI y KF8, varios autores e imágenes con texto alternativo | Detectar alteraciones en los cinco pares parciales y distinguir un índice añadido de texto perdido. Mantener D9 ante cambios de contenido. |
| Vídeo y documentos | Probar índice con frecuencia variable, pistas múltiples y carátulas. Revisar OpenDML y árboles de páginas PDF | Comparar capturas con las secuencias decodificadas y los recuentos con una herramienta independiente. |
| Portabilidad | Repetir en un segundo equipo y con seis motores en Linux nativo | Contrastar la reutilización del informe, la copia documental y la primera pista de audio. Registrar el controlador y la admisión de NVENC. |

Integración reunirá las mediciones por separado y repetirá las entradas
afectadas antes de proponer una versión. La publicación sigue pendiente.

### Ronda 6 local · Presentaciones, vídeo, libros y tablas

**Pruebas.** La suite de Windows ejecutó 750 casos con 743 aprobados,
siete omitidos y cero fallos. Con el ráster de 8,882 Mpx del corpus en
la caché pasaron aparte dos omisiones, la geometría y el trabajador real
RapidOCR en CUDA. Pasaron también dos pruebas nuevas de orden de filas.
En total, 747 aprobados y cinco omitidos entre 752 casos distintos.
Quedaron tres controles de la GPU de referencia, uno de rasterizado a un
formato con texto sin ruta aplicable y una sustitución de archivo que
Windows impidió. En la RTX 5060 Laptop con controlador 592.27, FileX
aplazó las sondas de NVENC al medir 5.158 MiB libres frente al mínimo de
6.000 MiB. La disponibilidad de los codificadores no quedó determinada.
Pasaron las nueve comprobaciones de integridad del repositorio.

**Conversión directa.** En Windows se ejecutaron 233 entradas con los seis
motores. De las 228 salidas, 223 pasaron todos los controles de la muestra
y cinco quedaron parciales. Las dos identidades y las tres exclusiones
siguen omitidas. Frente a la ronda 5 solo cambió EPUB → PPTX, de aviso a
`ok`. Se renovaron 173 sondeos, se reutilizaron las 233 entradas en otra
caché y se instaló el paquete en un entorno nuevo sin red. En el contenedor
Linux sin red pasaron 155 de las 156 entradas nativas. PDF → PDF se omitió.
El contenedor usa el mismo equipo físico y no prueba los motores documentales.

**Rutas.** Con los tiempos renovados se volvieron a calcular los 1.225 pares
en la revisión `0e27777`. Se eligieron 216 directas, 243 cadenas, 35
identidades y 731 pares sin ruta. Los otros doce casos directos aplicables
son alternativas de motor. Se ejecutaron las 243 cadenas, incluidas las
21 que cambiaron de recorrido. El balance por pasos fue de **158 completas,
64 parciales, 21 avisos y cero fallos**. Se mantienen los avisos por ajustes
de ICO en 19 rutas y por la primera página de PDF en AZW3 y MOBI → BMP.
Falta verificar el contenido de extremo a extremo en las cadenas.

**Presentaciones.** Los seis avisos D9 de la matriz desaparecieron.
EPUB y TXT → ODP pasaron a completas. AZW3 y MOBI → PPTX y ODP conservan
la verificación parcial de Calibre en el primer paso. El filtro fijo de
Pandoc separa las propiedades de las diapositivas. El EPUB de certificación
produce una diapositiva en lugar de dos. En las pruebas dirigidas se
conservaron la portada gráfica, la ilustración, las repeticiones del cuerpo
y la fecha del libro junto a la descripción. D9 detectó el cambio de un
importe y el texto alternativo que Pandoc hizo visible. En una muestra con
dos autores, Pandoc invirtió su orden al leer el EPUB.

**Vídeo.** `--fotograma N` selecciona desde 1 el cuadro de la primera pista
de vídeo en MP4, MKV, MOV, AVI, WebM o GIF. La extracción se mide aparte
para que una conversión ordinaria no pierda el resto de los cuadros.
`python -m scripts.medir_fotogramas informe.json` comparó los cuadros 1, 24
y 48 con la decodificación secuencial en RGB. Coincidieron los 18 PNG.
Los seis intentos con índice 49 conservaron la salida previa. La suite
también probó BMP y JPEG, la CLI y el servicio en Windows y Linux.

**Libros.** El lector de muestras recuperó el título y el cuerpo de 160
lotes en los cinco pares parciales. Hubo 12.170 caracteres normalizados
y 24 más de índice en los tres pares con MOBI. Las tres salidas PalmDB
tenían cinco registros de texto cada una. Se detectaron los 15 cambios
de importe en registros iniciales, centrales y finales, y 43 daños
estructurales. Se probó una letra acentuada partida entre registros.
El lector se limita a los diseños de prueba sin cifrar. La certificación
general sigue exigiendo revisión de los cinco pares.

**OCR.** Las [dos tablas del censo](PLAN-OCR-GPU.md#ronda-6--cifras-y-orden-en-dos-tablas-históricas)
incluyeron 168 cantidades y 24 filas. RapidOCR y Tesseract procesaron los
dos bloques y cuatro controles derivados en CPU. En población, RapidOCR
recuperó 140 de 144 cantidades, pero solo 56 en orden. Al ordenar las mismas
cajas por filas, las 140 quedaron en orden y las filas exactas pasaron de
2 a 9 sobre 12. En densidad se mantuvieron 10/12 filas. El ensayo se
desarrolló sobre los mismos bloques y queda fuera de producción.

### Ronda 5 local · Integridad y portabilidad en `407ea94`

**Verificación final.** En el primer pase de Windows, durante las cargas
paralelas, dos conversiones HEVC excedieron el tiempo y se interrumpió una
conexión local de la API. Las tres pasaron en la segunda ejecución, que
incluyó además cuatro controles nuevos de libros. El resultado fue de 735
pruebas, 724 aprobadas, 11 omitidas y ningún fallo. Cuatro omisiones
correspondían a la detección de Docker. Al repetir las cuatro pruebas de
cancelación con una caché nueva, todas pasaron. En conjunto, 728 aprobadas
y siete omitidas. Se comprobó la instalación del paquete sin red.

**OCR.** Se completaron las [72 lecturas de los cuatro motores en CPU](PLAN-OCR-GPU.md#c2--pliegos-históricos-de-fondue).
En los 18 originales, Tesseract tuvo el menor error de caracteres (21,44 %).
RapidOCR registró menos ediciones en las secuencias de cifras (20), seguido
de PaddleOCR (35), Tesseract (86) y EasyOCR (159). La referencia solo tiene
17 grupos de cifras. Hace falta un lote real de tablas e inventarios.
La concurrencia de otras pruebas impide comparar rendimiento.

**Certificación.** Se repitieron las 233 entradas en Windows y coincidieron
con los 233 veredictos de la ronda 4. La nueva imagen documental se construyó
con `docker build --no-cache --platform linux/amd64 -f docker/Dockerfile.c13
-t filex-c13:r5-7f1b8da docker/`. Docker reutilizó la base por digest y
volvió a ejecutar la instalación de paquetes. Se conservó `3def4d4b4071`.
Con la imagen alternativa `ab4df0b2b395` y una caché vacía, `--importar` y
`--completar` reutilizaron las 156 entradas nativas y repitieron las 77
documentales. No cambió ningún veredicto. Se regeneraron los 41 sondeos
documentales de la imagen alternativa fuera del paquete.

**Motores nativos en Linux.** Se ejecutó FileX con Python 3.13.14 en un
contenedor sin red, con una CPU, 512 MiB y el paquete de solo lectura. La
imagen documental incluía ImageMagick 7.1.2-24 con AVIF de solo lectura y
sin lector SVG. Hubo ocho errores de preparación de AVIF y tres rechazos de
SVG. En otros siete casos se escribió un formato distinto bajo la extensión
AVIF con retorno cero. La comprobación de firma G3 rechazó los siete.

Se instalaron `libheif-plugin-aomenc`, `libmagickcore-7.q16-10-extra` y
`librsvg2-bin` en una imagen aparte. Debian actualizó ImageMagick a
7.1.2-36. La [receta](docker/Dockerfile.nativos) se repitió con
`--build-arg BASE=filex-c13:r5-7f1b8da` y coincidieron los 156 resultados.

| Entorno | Completas | Fallos | Errores de preparación | Omitidas |
|---|---:|---:|---:|---:|
| Linux, imagen documental | 137 | 10 | 8 | 1 |
| Linux, con complementos | 155 | 0 | 0 | 1 |

En ambas imágenes pasaron 85 entradas de FFmpeg y tres de Ghostscript.
Se excluyó PDF → PDF. No se habilitó Docker dentro del contenedor. Esta
medición y la prueba de los tres motores documentales desde Windows son
instalaciones distintas. Falta la prueba conjunta en Linux nativo.

El balance combinado de las 243 cadenas es de **156 completas, 60 parciales,
27 con aviso y cero fallos**. Se repitieron los dos planes que cambiaron y
las 19 salidas ICO. Para las demás cadenas se conservó la evidencia de la
ronda 4. La matriz incluye la procedencia de los resultados.

**Libros.** El [lector de control](scripts/verificar_libros.py) interpreta
las muestras sin volver a invocar Calibre. En los cinco pares parciales
coincidieron el título y la frase con el importe. En los tres pares con MOBI
apareció además «Table of Contents Start». Las [pruebas](pruebas/test_libros_r5.py)
distinguieron cinco importes y tres títulos alterados y rechazaron 24 daños
estructurales. El lector solo cubre los archivos sintéticos sin cifrar de
este ensayo. En MOBI 6 y KF8 admite UTF-8 y un registro PalmDOC de hasta
4.096 bytes. El control KF8 admite hasta dos páginas con un fragmento por
página. Las cinco aristas siguen parciales en el verificador general.

**Texto en ODT.** Al comparar los 1.225 planes con la ronda 4 cambiaron
solo AZW3 y MOBI → ODT. Se repitieron ambas rutas. Calibre creó el EPUB
y el DOCX, y Pandoc produjo el ODT. En el texto extraído de los dos ODT
apareció una sola vez la frase «FileX 2026Texto de prueba.» y desaparecieron
el autor artificial y la fecha. El MOBI mantuvo el índice. Ambos casos
pasaron de aviso D9 a parcial por la primera conversión. Los seis avisos D9
restantes en cadenas corresponden a presentaciones.

**Copia documental N40.** En una entrada de 3 MiB se sincronizó la escritura
de otro hilo con el primer bloque de la copia privada. Antes del cambio,
FileX llegaba al punto de invocar Docker en los tres casos. Tras el cambio,
Windows y Ubuntu en WSL2 rechazaron los tres casos en cada entorno. Se probó
la reescritura del mismo tamaño, el truncado y la ampliación. El ejecutor
simulado no recibió ninguna petición, se conservó la salida anterior y se
eliminaron los temporales. Con Pandoc real en Windows, un cambio posterior
a la copia dejó intacto el texto original. Windows impidió sustituir la ruta
abierta.

En las entradas confinadas se limita la copia documental al tamaño inicial,
se comprueban las fechas y se cotejan los bytes desde el descriptor ya abierto.
Dos lecturas coincidentes no garantizan una instantánea atómica. Sigue pendiente
Linux nativo. Véanse [las pruebas de concurrencia](pruebas/test_documentos_fiabilidad.py).

**Iconos.** Se repitieron las 19 cadenas con aviso I1. Se decodificaron
137 imágenes DIB32 de forma independiente. Los 5.240.320 píxeles RGBA
coincidieron con la reducción de los intermedios mediante ImageMagick,
en el mismo orden y con las dimensiones esperadas. Se cotejaron 121 cuadros
de cinco GIF recompuestos, 11 páginas de nueve TIFF y cinco PNG. Todos eran
opacos. Una prueba separada incluyó alfa 0, 128 y 255 con y sin reducción.
El [cotejo de ICO](scripts/validar_ico.py) valida el último paso. Los avisos
de reducción y pérdida de tiempos de animación siguen siendo pertinentes.

**FFmpeg.** En el contenedor Linux de este mismo equipo, con Python 3.13.14
y FFmpeg 8.1.1-4, pasaron las 85 conversiones directas por CPU y las seis
pruebas de audio sin red. En Windows se comprobaron las decisiones de FFmpeg
8.1.2. Con 776 MiB libres y 6.000 MiB de mínimo, FileX eligió `libx264`,
`libx265` y `libsvtav1`. Se probó un nombre de codificador inexistente.
Las respuestas de falta de memoria y error de controlador se simularon.
Tras un error transitorio la siguiente petición puede volver a probar NVENC.
Queda probar otro controlador y repetir en un segundo equipo físico.

### Ronda 4 local · Libros, presentaciones y páginas en `0bcd7ac`

**MEDIDO el 22/12/2026** en Windows con los seis motores de referencia.
La certificación de 233 entradas dio 222 completas, cinco parciales de
Calibre, un aviso D9, cinco exclusiones y ningún fallo. El nuevo paso
EPUB → PPTX de Pandoc convirtió una muestra generada desde Markdown.
Al inspeccionar el XML, la primera diapositiva contenía una fecha ISO
procedente de los metadatos. La segunda contenía el título y el párrafo
originales. El control D9 siguió señalando el texto adicional.

Se renovaron los 173 sondeos, 41 de ellos documentales. La importación
en otra caché del mismo equipo reutilizó las 233 entradas con idénticos
veredictos. Se mantuvieron los 232 veredictos anteriores, incluida cada
omisión. De los 1.225 pares de la matriz, 35 son idénticos y 731 no
tienen ruta con el límite actual. El catálogo elige 208 pares directos
y 251 cadenas. En la instalación con sondeos son 216 y 243. Hay 144 cadenas
de dos saltos, 90 de tres y nueve de cuatro. Cambian 72 recorridos respecto
al catálogo. Se mantienen 459 pares alcanzables.

| Cadenas medidas | Total | `ok` | `ok_parcial` | `aviso` | Fallo |
|---|---:|---:|---:|---:|---:|
| Documentos con Docker | 203 | 147 | 33 | 23 | 0 |
| Motores nativos | 40 | 9 | 25 | 6 | 0 |
| Total | 243 | 156 | 58 | 29 | 0 |

Las 243 cadenas se ejecutaron de nuevo. Se cotejaron los motores y saltos
con el plan final. Los veredictos corresponden a cada paso. Aún se necesitan
controles de contenido de origen a destino para generalizar los resultados.
Las siete cadenas que fallaban ahora entregan archivo con aviso.

De los 29 avisos, 19 son de ICO, dos de página en BMP y ocho de texto D9.
De las 18 cadenas con D9 en la ronda anterior, seis pasaron a completas,
diez a parciales y dos mantienen D9 (AZW3 y MOBI → ODT). Los otros seis
avisos de texto se dieron al crear presentaciones, incluidas las cinco que
fallaban y EPUB → ODP. EPUB → PPTX se cuenta aparte como conversión directa.

En la repetición de AZW3 y MOBI → ODT se extrajo el texto de cada paso.
Pandoc añadió título, `Unknown` y fecha al pasar del EPUB a HTML. Al crear
el ODT se repitieron título y autor. El párrafo de la prueba se mantuvo.
Hay que evitar esa duplicación sin borrar repeticiones propias del documento.

**Pruebas dirigidas de las siete conversiones que fallaron en la ronda 3**

- AZW3 y MOBI → BMP entregaron la primera página del PDF intermedio con
  un aviso P1. También se extrajo la segunda por petición explícita. En un
  PDF de tres páginas de color sólido se cotejó cada píxel de las tres
  selecciones. Una página inexistente dejó intacto el archivo anterior.
  La conversión a ICO conservó las tres imágenes en el orden original.
- TXT → ODP y AZW3 o MOBI → PPTX u ODP pasaron por EPUB sin separar el
  libro de sus imágenes. En la prueba con ilustraciones se cotejaron texto,
  importes y las huellas de los recursos de EPUB, PPTX y ODP. El control
  de identidad de las imágenes empieza en el EPUB intermedio. Al fabricar
  la muestra MOBI, Calibre ya había transformado un PNG en JPEG.
- En la imagen `filex-c13@3def4d4b4071`, Pandoc 3.9.0.2 con Lua rechazó
  cinco imágenes ausentes o externas sin publicar el PPTX. Se comprobó
  además la relación entre los recursos y las diapositivas. Véanse
  [las pruebas del adaptador](pruebas/test_recursos_r4.py).

**Títulos y autores** · El [banco de metadatos](scripts/medir_metadatos.py)
compara los pasos comunes a las 18 cadenas con D9 de la ronda anterior y
controles adicionales. Hubo 10 avisos con Pandoc. Los 14 pasos alternativos
con Calibre conservaron el texto normalizado sin avisos, incluidas dos
repeticiones intencionales de un título y un autor. Queda por comprobar la
fidelidad de las propiedades del documento. Calibre puede insertar
`Unknown` o `salida` en propiedades vacías y Pandoc puede perder el título
y el autor al pasar de DOCX a ODT. La planificación tiene en cuenta las
secuencias que duplican metadatos y las que pierden formato al pasar por TXT.

**OCR** · El [banco independiente de FoNDUE](PLAN-OCR-GPU.md#c2--pliegos-históricos-de-fondue)
incluye 18 páginas de cuatro pliegos con referencias corregidas. Se mide
aparte de las conversiones y del banco sintético. Los dos motores leyeron
las mismas páginas en CPU. Se verificaron las huellas de los originales,
los PNG, las referencias y los XML.

| Motor | Error de caracteres | Error de palabras | Ediciones en las secuencias de cifras |
|---|---:|---:|---:|
| Tesseract | 21,44 % | 33,20 % | 86 |
| RapidOCR | 45,78 % | 58,77 % | 20 |

Las referencias solo incluyen 17 grupos de cifras. Las inserciones explican
que las ediciones puedan superar ese total. Estas muestras de impresos del
siglo XIX no bastan para elegir un motor de lectura de importes.

Se completaron 60 lecturas en CPU, 36 originales y 24 controles de giro.
No hubo salidas vacías. Faltan otras familias de documentos, páginas en
blanco, PaddleOCR y EasyOCR. Sigue abierta la
[validación entre equipos y de rendimiento](#ronda-4--portabilidad-y-rendimiento).

**Integración** · La suite de Windows registró 724 pruebas y siete omisiones.
Fallaron tres subcasos de una misma prueba que simulaba la salida de Calibre
tomando el último argumento como destino. Con la opción de portada al final,
la simulación escribía en otro nombre. Tras corregirla en `77eb9b7`, se
repitió el módulo completo de certificación y pasaron las siete pruebas.
En conjunto quedaron 717 aprobadas y siete omitidas. Pasaron los nueve
controles de integridad y la instalación aislada del paquete sin red.

### Ronda 3 · Revisión de las cadenas en `ffede1c`

**MEDIDO el 22/12/2026** en Windows con los seis motores de referencia. La
certificación directa se repitió sin reutilizar entradas. Se mantuvieron 222
completas, cinco parciales de Calibre y cinco omitidas, sin avisos ni fallos.
En otra caché del mismo equipo se reutilizaron las 232 entradas. Se renovaron
los 172 sondeos y se comprobó la instalación aislada sin red.

| Grupo | Pares | `ok` | `ok_parcial` | `aviso` | Fallo |
|---|---:|---:|---:|---:|---:|
| Documentos con Docker | 204 | 141 | 25 | 31 | 7 |
| Motores nativos | 40 | 9 | 25 | 6 | 0 |
| Total | 244 | 150 | 50 | 37 | 7 |

Los recuentos anteriores quedan en [la matriz histórica](#matriz-de-rutas).
En la instalación final se eligieron 215 pares directos y 244 encadenados
(142 de dos pasos, 90 de tres y 12 de cuatro). El catálogo sin sondeos eligió
207 directos y 252 encadenados (147, 91 y 14). Cambiaron 78 planes respecto
al catálogo y 30 cadenas respecto a la medición de `708695d`. Se mantuvieron
35 pares idénticos y 731 sin ruta.

Tras el barrido completo, se repitieron 99 recorridos, incluidos los 12 que
cambiaron con la última calibración, los destinos ICO, BMP, PPTX y ODP y las
rutas que pasan por GIF. Se conservaron 145 mediciones con los mismos pasos
y motores. Se cotejó cada recorrido con el plan final, sin pares duplicados ni
omitidos. El estado refleja los controles de cada salto. La fidelidad integral
se ha comprobado solo en las muestras descritas.

**Cambios frente a los 25 fallos anteriores**

- Las 19 conversiones a ICO producen una salida legible con aviso de ajuste
  proporcional. Se conserva cada cuadro de GIF como imagen estática. Se
  cotejaron las 121 entradas de los cinco vídeos a 256 × 144 con el directorio.
- TXT → PPTX funciona por ODT, con HTML o DOCX antes de Markdown. Los
  controles incluyeron dos secciones, tildes, lista y cantidades.
- Siguen fallando TXT → ODP y AZW3 o MOBI → PPTX u ODP. Pandoc devuelve
  99 en Markdown → PPTX. Falta conservar los recursos del libro intermedio.
- AZW3 y MOBI → BMP volvieron a fallar al pasar por TIFF. ImageMagick
  escribió varios BMP y faltó la salida única (G1). El resultado previo
  por PNG conservaba únicamente la primera página.

**Páginas y cuadros** · Se cotejaron los píxeles de un PDF de tres páginas
de colores y los PDF de dos y tres páginas generados desde AZW3 y MOBI.
Pasando por TIFF, las ocho imágenes ICO coincidieron en orden con sus páginas
reducidas. Por PNG solo apareció la primera de cada documento. Se prioriza TIFF
frente a PNG o JPEG para PDF → ICO o BMP. Queda por definir la selección de
página o la entrega de varios BMP.

En las 30 rutas de vídeo se compararon miniaturas RGB de 32 × 18 contra
cada cuadro recompuesto del GIF. Antes del ajuste coincidió la posición más
próxima en 77 de 121 páginas PDF y 81 de 121 TIFF. Tras recomponer los cuadros
antes de escribir páginas, las 121 miniaturas coincidieron exactamente en
ambos formatos. AVIF, WebP e ICO también conservaron la posición más próxima
en las 121 imágenes. Los cinco JPEG se parecieron más al último cuadro.
Estas medidas no acreditan la duración ni la fidelidad a resolución completa.

**Avisos y parciales** · Hay 19 rutas con aviso de ICO y 18 con diferencias de
texto D9. D9 se activó en 20 pasos. AZW3 → ODT y MOBI → ODT lo activaron dos veces.
Ocho avisos de D9 antes quedaban ocultos por un parcial de Calibre en un
paso anterior. El resumen ahora prioriza el aviso. De los 18 avisos D9
anteriores, ocho se resolvieron al contrastar celdas o anclas, seis quedaron
completos y dos conservan un parcial posterior. Siguen pendientes las adiciones
visibles de metadatos. Los 50 parciales se reparten entre 25 documentales y
25 rutas por GIF.

**Regresión** · Durante la integración se ejecutaron 705 pruebas con el corpus.
Pasaron 698 y se omitieron siete por las mismas causas que en los
[controles locales](#docker-y-controles-locales). Tras los últimos cambios de
planificación, cuadros y prioridad se ejecutaron 126 pruebas específicas,
todas aprobadas. Los dos recuentos se solapan.

```sh
python -X utf8 scripts/medir_gif.py --comparar-cuadros
python -X utf8 -m unittest pruebas.test_cuadros_r3 pruebas.test_grafo_rasteriza pruebas.test_rutas_contenido.Imagen pruebas.test_ico_r3 pruebas.test_d9_r3 pruebas.test_verificacion_cobertura pruebas.test_presentaciones_r3 pruebas.test_rutas_portables.Catalogo pruebas.test_sondeo
```

### Punto de partida de las rondas

**MEDIDO** en Windows, Python 3.11.18, con el [entorno del README](README.md#certificación-del-22122026)
y trabajo concurrente. Las cifras describen calidad y cobertura. Los tiempos
de esta ronda incluyen carga de otras tareas.

| Encargo | Resultado | Pendiente |
|---|---|---|
| A1 | Pandoc conservó el texto tras actualizar el original en Windows y WSL2. En WSL2 también se sustituyó la ruta. En ambos se eliminó la copia privada. | Linux nativo y cambios durante la copia. En WSL2 se usaron DrvFs y el cliente Docker de Windows. |
| B1 y B2 | Cuatro cotejos PCM correctos. Cuatro FLAC coincidieron con PCM24 y el error máximo respecto a las muestras flotantes fue inferior a un paso PCM24. Los cuatro controles truncados se distinguieron. | Otro equipo físico. |
| C1 | [Comparación sobre 24 páginas por motor](PLAN-OCR-GPU.md#orden-de-lectura-por-geometría) con referencia original por columnas. | Validación en documentos reales independientes. |
| I1 | Matriz reproducible con dos listas disjuntas y comparación del plan local con la referencia. | Verificar el contenido de cada ruta, incluida cualquier alternativa seleccionada al cambiar los costes. |
| A2 | Las tres alternativas documentales conservaron el texto de prueba. Las cinco conversiones de libros superaron la relectura y el control de cifra modificada. | Un lector independiente y verificación interna de MOBI y AZW3. |
| I2 | La certificación recuperó los cuatro casos de FLAC. Hubo 222 completas, cinco parciales, cinco omisiones y cero fallos. Se renovaron los 172 sondeos. | Comprobar en una instalación física distinta. |
| C3 | Se seleccionó el intervalo 2–3 de un PDF de cuatro páginas con Ghostscript y RapidOCR en CPU. El JSON conservó la numeración de origen. | PDF mixto, límites previos al rasterizado y capa buscable. |
| I3 | Se clasificaron los 244 pares encadenados sin duplicados. Se repitieron los 33 recorridos que cambiaron de plan. | Los veredictos por salto aún requieren cotejos independientes de extremo a extremo. |

### Docker y controles locales

**C51** · Se conservó `filex-c13` (`3def4d4b4071`) y se construyó
`filex-c13:r4-708695d` (`50acccc9bfde`) con Docker 29.7.2. La compilación
reutilizó la capa de instalación de paquetes. El cambio de identidad invalidó
40 sondeos, 16 de LibreOffice, 16 de Pandoc y ocho de Calibre. Con la nueva
imagen y una caché vacía, `--importar` y `--completar` reutilizaron las 156
entradas nativas y evaluaron de nuevo las 76 documentales. Se obtuvieron
67 completas, cinco parciales y cuatro omitidas entre las documentales.
Los 40 sondeos se regeneraron fuera del paquete para preservar la referencia.
Quedan por probar la instalación sin capas previas y otra máquina, y por
decidir si se distribuye una imagen fija.

```powershell
docker build --platform linux/amd64 -f docker/Dockerfile.c13 -t filex-c13:r4-708695d docker/
# En una sesión de prueba, con un informe previo de la imagen de referencia.
$env:FILEX_IMAGEN_DOC = "filex-c13:r4-708695d"
$env:FILEX_CACHE_DIR = "$PWD\.filex-cache\prueba-c51"
python -X utf8 -m filex certificar --importar informe.json --completar --exportar c51.json
```

**Regresión local en `708695d`** · Con el corpus LFS y los seis motores,
`python -X utf8 -m unittest discover -s pruebas -v` ejecutó 678 pruebas en
Windows. Pasaron 671 y se omitieron siete. Tres requerían la configuración
GPU de referencia, una requería una ruta de rasterizado a texto, otra el
trabajador OCR opcional, otra un ráster ausente y la última sustituir una
entrada abierta en Windows. El paquete aislado pasó `python ci/paquete.py
--sin-red`, incluida la comprobación de sus cinco archivos de sondeos.
Tras ajustar la composición del banco en `0d848c8`, pasaron sus ocho pruebas
específicas con `python -X utf8 -m unittest pruebas.test_banco_ocr -v`.
Los 192 PNG de evaluación coincidieron byte por byte con la referencia
tanto con RAQM disponible como sin él.
En `3c90ea1` se repitieron los módulos afectados con
`python -X utf8 -m unittest -v pruebas.test_banco_ocr pruebas.test_rutas_portables.DocumentosEnDocker`.
Pasaron 12 de 13 pruebas. Windows impidió la sustitución de la entrada abierta.
Esta repetición incluye los dos controles nuevos de contenido en PPTX.

### Matriz de rutas

**MEDIDO** sobre 35 extensiones. Las dos configuraciones conservan 35 pares
idénticos y 731 sin ruta. Cada fila de esta tabla cuenta pares de formatos.
La certificación directa cuenta cada opción de motor por separado.

| Configuración | Directos | Dos pasos | Tres pasos | Cuatro pasos | A3 | B3 |
|---|---:|---:|---:|---:|---:|---:|
| Catálogo sin sondeos adicionales | 207 | 147 | 92 | 13 | 209 | 43 |
| Seis motores con sondeos renovados | 215 | 142 | 91 | 11 | 204 | 40 |

Al cruzar los pares elegidos con la certificación por motor, las 215 rutas
directas de la instalación corresponden a 210 completas y cinco parciales.
Las otras 17 entradas del informe de 232 son 12 alternativas completas que el
planificador no eligió como directas y las cinco omisiones. Los 731 pares
sin ruta no generan una conversión que se pueda certificar.

En la primera medición local, 109 pares cambiaron de pasos o motor frente al
catálogo. Ocho pasaron a ser directos. Un ejemplo de cambio de puente es
DOCX → EPUB → TXT en vez de DOCX → MD → TXT. La prueba de la alternativa con
Markdown aísla esa cadena para que la elección por coste no oculte su resultado.

**Barrido inicial** · Se ejecutaron los 244 planes de la instalación tras el
ajuste de A6 y antes del control de ICO múltiples. Se usó una muestra generada
por origen y motor inicial. Las cifras de la tabla son veredictos de los pasos.

| Grupo | Planes | `ok` | `ok_parcial` | `aviso` | Fallo |
|---|---:|---:|---:|---:|---:|
| A3 · Documentales | 204 | 135 | 31 | 17 | 21 |
| B3 · Nativos | 40 | 9 | 30 | 0 | 1 |
| Total | 244 | 144 | 61 | 17 | 22 |

**A3** · Los 13 orígenes documentales fallaron al escribir ICO. AZW3 y MOBI
fallaron también hacia BMP al pasar por PDF y TIFF. En el control MOBI,
ImageMagick produjo tres BMP numerados y faltó el archivo único solicitado.
Las otras seis rutas fallaron al convertir Markdown a PPTX, con origen AZW3,
MOBI o TXT y destino PPTX u ODP. Pandoc devolvió 99. En los controles de TXT y
AZW3 el Markdown referenciaba imágenes ausentes del EPUB intermedio.

**B3** · De 40 planes nativos ejecutados, nueve dieron `ok` y los 30 que
pasaron por GIF animado dieron `ok_parcial`. Falló PDF → TIFF → ICO por
dimensiones. En controles separados con PNG intermedio se compararon tamaño y
dos bandas de color en once pares de PDF y SVG. Un A4 a 150 ppp produjo
1.240 × 1.754 píxeles, fuera del límite de ICO. A 20 ppp se obtuvo un icono
de 165 × 234. No se cambió el tamaño predeterminado.

**Corrección posterior al barrido** · `python -X utf8 scripts/medir_gif.py`
registró 24 cuadros de GIF por vídeo y 25 para AVI. AVIF, WebP, PDF y TIFF
conservaron el recuento. JPEG produjo una imagen por vídeo. Los cinco ICO
publicados como parciales declararon anchura 64 aunque los 121 cuadros medían
320. Tras contrastar cada entrada del directorio con las cabeceras DIB o PNG,
los cinco casos devolvieron G2 y ninguno publicó el archivo. En esta versión,
el comando devuelve código distinto de cero al reproducir esos rechazos.
El control de dimensiones no demuestra fidelidad visual ni orden de fotogramas.

**Balance tras renovar los sondeos de ICO** · En `708695d`, el plan de 85
pares difiere del catálogo base. Entre las dos mediciones locales cambiaron
33 cadenas. Se volvieron a ejecutar esas cadenas, los fallos anteriores y todos
los destinos ICO, en total 50 pares distintos. Para los otros 194 se conservó
la medición del mismo recorrido. Se comprobó que los 244 recorridos coinciden
con el plan final. El balance combina las dos pasadas.

| Grupo | Planes | `ok` | `ok_parcial` | `aviso` | Fallo |
|---|---:|---:|---:|---:|---:|
| A3 · Documentales | 204 | 136 | 31 | 18 | 19 |
| B3 · Nativos | 40 | 9 | 25 | 0 | 6 |
| Total | 244 | 145 | 56 | 18 | 25 |

Los 25 fallos se distribuyen entre 14 rechazos del motor al escribir ICO,
cinco ICO incoherentes detenidos por G2 y seis rutas de presentación que
requieren imágenes ausentes. El cambio de TIFF a PNG permitió producir un BMP
desde MOBI y AZW3. Queda por confirmar qué página conserva cada salida y cómo
debe tratar FileX los documentos multipágina con destino de imagen única.

**Alternativas hacia PPTX** · Se forzaron ocho cadenas de cuatro pasos.
TXT → ODT → HTML → MD → PPTX y TXT → ODT → DOCX → MD → PPTX produjeron
una diapositiva con `FileX 2026` y la frase completa. En las otras seis,
TXT, MOBI y AZW3 pasaron por EPUB, luego HTML o DOCX y por último Markdown.
Pandoc volvió a devolver 99 al escribir PPTX. Los dos recorridos que dieron
resultado no sustituyen la planificación predeterminada ni modifican el
balance de los 244 pares. Añadir ODP al final exigiría un quinto paso.

De las 56 cadenas parciales, 25 pasan por GIF y terminan en AVIF, JPEG,
PDF, TIFF o WebP. En las otras 31 se registraron 30 pasos parciales de
Calibre y dos de Markdown a PPTX con Pandoc. Una cadena reúne dos pasos
parciales. Los 18 avisos proceden de seis conversiones de Pandoc.

| Paso con aviso | Cadenas afectadas |
|---|---:|
| HTML → EPUB | 7 |
| MD → PPTX | 3 |
| MD → EPUB | 3 |
| EPUB → DOCX | 3 |
| MD → DOCX | 1 |
| MD → ODT | 1 |

**Control D9** · Se repitieron las 18 rutas y coincidieron todos los pasos y
veredictos. En otra pasada se comparó el texto que coteja D9 tras normalizar
Unicode y retirar espacios. Se observaron cuatro diferencias en las muestras.

| Origen | Rutas | Diferencia en el paso con aviso |
|---|---:|---|
| CSV, XLSX | 3 | Desaparecen dos separadores Markdown de 24 guiones al escribir PPTX. |
| PPTX | 5 | Desaparece el identificador `{#slide-1}` al pasar de Markdown a DOCX, EPUB u ODT. |
| RTF, TEX | 7 | Al escribir EPUB desde HTML el texto extraído incorpora `salidasalida`. |
| TXT | 3 | Al escribir DOCX desde EPUB el texto extraído incorpora `salidaUnknown`. |

Se abrieron los paquetes de seis controles. Desde CSV y XLSX las nueve celdas
de PPTX conservaron fila, columna y valor. Desde PPTX, el DOCX conserva el
encabezado y su párrafo sin el identificador Markdown. Desde RTF y TEX el título
HTML `salida` aparece en la portada y como encabezado del capítulo en EPUB.
Desde TXT, el título `salida` y el autor `Unknown` de los metadatos del EPUB
pasan a párrafos visibles de DOCX con estilos `Title` y `Author`.

Se mantienen los avisos porque las adiciones pueden ser visibles. La prueba
`DocumentosEnDocker.test_tabla_de_csv_y_xlsx_conserva_celdas_y_orden_en_pptx`
pasó en los dos orígenes. Falta verificar casos con filas vacías, celdas
combinadas, enlaces al identificador y títulos deliberadamente repetidos.
Retirar guiones, llaves o palabras de forma general podría ocultar cambios.

**Prioridades registradas antes de la revisión de la ronda 3**

1. Comprobar la conservación de páginas y recursos al convertir libros en
   imágenes o presentaciones. Resolver el traslado de la portada en las
   rutas que usan EPUB → Markdown → PPTX. Evaluar si conviene priorizar
   ODT para TXT → PPTX en documentos con listas, tablas y varias secciones.
2. Definir el tamaño de salida ICO y la selección de fotograma. Conservar
   los rechazos si el directorio no coincide con el contenido real.
3. Validar las cuatro diferencias de D9 y los 56 resultados parciales por salto. Cruzar los
   145 resultados `ok` con controles independientes de contenido antes de
   atribuir fidelidad a toda la cadena.

### Reproducción

Ejecutar desde el clon, con los motores en el PATH y un nombre nuevo para cada
informe. Los JSON de ejecución incluyen los veredictos por salto. El campo
`contenido` queda pendiente porque los cotejos de texto, PCM y colores son
pruebas independientes. Las dos últimas órdenes ejecutan conversiones reales
con muestras temporales. Un bloqueo o fallo da un código de salida distinto de cero.

```sh
python -X utf8 -m unittest -v pruebas.test_rutas_portables pruebas.test_rutas_contenido
python -X utf8 scripts/matriz_rutas.py --grupo A3 --salida A3.json
python -X utf8 scripts/matriz_rutas.py --grupo B3 --salida B3.json
python -X utf8 scripts/matriz_rutas.py --instalacion --salida instalacion.json
python -X utf8 scripts/matriz_rutas.py --grupo A3 --ejecutar --salida documentos.json
python -X utf8 scripts/matriz_rutas.py --grupo B3 --ejecutar --salida nativas.json
```

## Reparto

Tres responsables técnicos (A, B y C) y una persona de coordinación (I).
Las letras identifican encargos que se pueden reasignar al cambiar de ronda.
**Se avanza por dependencia.** Si falta el segundo equipo, queda pendiente la
medición externa y pueden seguir los trabajos locales independientes.

| Ronda | A · Documentos y Docker | B · Conversiones y CPU | C · OCR y GPU | I · Coordinación |
|---|---|---|---|---|
| 1 | N40 | Audio y portabilidad | Orden de lectura | Matriz de rutas |
| 2 | Calibre y alternativas | FLAC y controles PCM | Evaluación independiente | Integrar verificadores |
| 3 | Cadenas documentales | Cadenas restantes | PDF y OCR | Conciliar cobertura |
| 4 | C51 e instalación | FFmpeg y GPU | Perfiles y rendimiento | Comparar entornos |
| 5 | Entorno limpio | Regresión de formatos | Regresión OCR | Certificar la candidata |

## Ronda 1 · Arranque simultáneo

Los cuatro encargos parten de la misma revisión. Antes de comenzar, I registra
el SHA, la identidad de la imagen Docker y las versiones de los motores.
En cada árbol de trabajo se comprueba que el corpus LFS contiene archivos
reales y se asignan una caché y un directorio de resultados propios.

### A1 · `cpu/r1-n40` · Docker de referencia

- [x] Revisar [el límite de N39](bench/toctou-fd.md) y las pruebas de
  `EntradaDeContenedor` en `pruebas/test_rutas_portables.py`. Reservar
  `filex/nucleo.py`, `filex/trabajo.py` y las nuevas pruebas de N40 para A.
- [ ] Con archivos de prueba controlados, comprobar en Windows y Linux que el
  contenido recibido coincide con el validado o que la operación se rechaza
  de forma segura. Conservar trazas de la concurrencia efectiva y de la limpieza.
- [ ] Entregar por plataforma los intentos, los casos con concurrencia
  confirmada, los rechazos y las discrepancias. Si no se observó concurrencia,
  la prueba queda inconclusa. Una discrepancia bloquea la integración afectada.

### B1 · `cpu/r1-audio` · FFmpeg por CPU

- [ ] Ejecutar `python -X utf8 -m unittest -v pruebas.test_rutas_portables.FidelidadAudio`
  en el segundo equipo. Registrar sistema, intérprete, FFmpeg y pista elegida.
- [ ] Entregar cuatro cotejos PCM de la primera pista de un MP4 de dos pistas,
  hacia WAV y FLAC, con y sin certificación. Exigir igualdad byte a byte.
- [x] Si solo está disponible el primer equipo, preparar las muestras A6 de B2
  en `pruebas/test_rutas_contenido.py`. La repetición local no cierra B1.

### C1 · `gpu/r1-columnas` · Único acceso a CUDA

- [x] Reservar `filex/sidecar.py`, `filex/ocr.py` y las pruebas OCR. Conservar
  las cajas de texto y reconstruir el orden de las columnas. Ajustar solo con
  desarrollo. Incluir controles de una columna y cabeceras de ancho completo.
- [x] Comparar antes y después con la referencia original por columnas y los
  mismos motores e imágenes. Usar [el banco y sus órdenes](PLAN-OCR-GPU.md#banco-sintético-de-240-páginas).
  Informar por motor el error de caracteres y palabras, cifras exactas y vacíos.
- [x] Medir el efecto del orden por página y familia. En las 24 páginas de
  columnas mejoraron 24 con RapidOCR, 22 con PaddleOCR y 11 con EasyOCR.
  Ninguna empeoró. Las otras 168 conservaron el texto en los tres motores.
- [ ] Alcanzar mejora en las 24 páginas de dos columnas con cada motor.
  Faltan dos con PaddleOCR y 13 con EasyOCR. Conservar la referencia original.

### I1 · `nucleo/r1-matriz` · Planificación sin conversiones

- [x] Crear un enumerador reproducible en `scripts/matriz_rutas.py` siguiendo
  `Catalogo.test_todos_los_pares_del_catalogo_de_adaptadores`. Registrar revisión,
  motores, origen, destino, pasos, motivo de descarte y advertencias.
- [x] Contrastar los 1.225 pares del catálogo base con el recuento previo de
  35 iguales, 731 sin ruta, 207 directos y 252 encadenados (147 de dos pasos,
  92 de tres y 13 de cuatro). Explicar diferencias por instalación o perfil.
- [x] Cruzar con `pruebas/test_rutas_contenido.py` y los informes existentes.
  Distinguir plan calculado, ejecución, verificación de contenido y bloqueo.
  Entregar dos listas sin solapamiento para A3 y B3. Recalcular si cambia el grafo.

## Ronda 2 · Conversiones directas y precisión OCR

| Tarea | Puede empezar cuando | Entrega para cerrar |
|---|---|---|
| A2 · Libros y documentos | A1 libera el Docker de referencia | Cinco pares de Calibre con texto y propiedades internas comprobados en muestras íntegras y degradadas. Medir por separado DOCX → MD → TXT con Pandoc, EPUB → PDF con Calibre y EPUB → HTML con Pandoc. Registrar cada motor original bloqueado aunque su alternativa funcione. |
| B2 · FLAC | Hay muestras de los cuatro orígenes | Comparar la precisión efectiva de M4A, MOV, MP4 y WebM hacia FLAC. Documentar por qué se conserva o cambia cada aviso A6 y añadir un control degradado. |
| C2 · Calidad OCR | La reserva de documentos reales puede empezar en R1. La evaluación final requiere C1 congelado | Corpus independiente con referencias revisadas. Informar errores, fechas, cifras, tildes, rotaciones y páginas vacías por motor. Mantener los resultados reales separados de los sintéticos. |
| I2 · Verificación | A2 o B2 aporta sus casos | Integrar por separado los cambios en `filex/verificador.py` y `filex/contrato.py`. Comparar los 12 casos con la referencia. Conservar aparte las dos exclusiones por formato idéntico. |

A2 y B2 entregan pruebas en módulos separados. I2 es el único responsable de
editar los dos archivos compartidos. Se mantiene cualquier aviso o resultado
parcial que la evidencia todavía justifique.

## Ronda 3 · Cadenas y PDF

- [ ] **A3**, tras I1 y los cambios documentales de I2, ejecuta cada plan que
  use Docker. Comprobar texto, importes, tablas y páginas en documentos complejos.
- [ ] **B3**, tras I1 y los cambios audiovisuales de I2, ejecuta el resto.
  Comprobar pistas, fotogramas, transparencia y profundidad cuando corresponda.
  Incluir OpenDML, ICO con varios tamaños y selección de fotograma. Registrar
  las decisiones pendientes sobre vídeo → imagen fuera de la cuenta de éxitos.
- [ ] **C3**, tras C1, trabaja en `filex/ocr_pdf.py` y `filex/ocr.py`. Limitar
  recursos antes de rasterizar, seleccionar páginas y conservar texto nativo
  en PDF mixtos. Probar por separado la capa buscable, su alineación, la
  selección y la fidelidad visual. Incluir varios árboles PDF.
- [x] **I3** reúne ambas listas por par y revisión. Registrar el camino real,
  veredicto por paso, propiedad final cotejada y motivo de cada bloqueo. Si una
  ruta cambió desde I1, registrar el nuevo plan y repetirla. Cerrar el recuento
  sin duplicados ni pares sin clasificar. Informar cuántos siguen sin verificar.

## Ronda 4 · Portabilidad y rendimiento

- [x] **A4 · Docker**, al terminar los usos de la imagen de referencia en A1, A2 y A3,
  conserva su identificador y reconstruye C51 con otra etiqueta. Comprobar la
  renovación de los 40 sondeos documentales.
- [ ] **A4 · Portabilidad**. Probar instalación limpia en Linux
  con los seis motores y en otro equipo físico. Al importar un informe con
  `--completar`, comparar entradas reutilizadas y repetidas con las incompatibles.
- [ ] **B4** prueba FFmpeg con otros controladores y compilaciones. Distinguir
  falta de memoria, ausencia del codificador y fallo de inicialización. Verificar
  la alternativa por CPU. Coordinar cambios de `filex/gpu.py` con C4.
- [ ] **C4** comprueba instalaciones con y sin GPU, inferencia sin red y perfiles
  por dispositivo. Validar pesos, modelo, rasterizador, adaptador y versiones con
  una prueba corta. Medir tres arranques y veinte lecturas por tamaño y motor.
  En lotes de 1, 10 y 50 páginas registrar mediana, p95, total, RAM máxima y
  VRAM libre mínima.
- [ ] **I4** compara plataformas y registra omisiones reales. En una sola GPU,
  reservar primero B4 y después C4 bajo el candado del proyecto. Durante las
  mediciones de rendimiento, suspender las cargas concurrentes en esa máquina.

## Ronda 5 · Integración y candidata

- [ ] I congela una revisión, reúne los cambios aceptados, renueva los sondeos
  afectados y registra las limitaciones pendientes. A prueba la instalación
  limpia, B revisa las regresiones de formatos y C repite OCR sobre la revisión
  congelada. Usar equipos distintos o ventanas separadas para las pruebas pesadas.
- [ ] I ejecuta los [controles de integración](PENDIENTE.md#condiciones-para-integrar-en-main).
  Contrastar las 232 entradas originales con las 218 completas, 5 parciales, 4 avisos,
  5 omisiones y 0 fallos de referencia. Investigar cada retroceso y explicar
  cualquier cambio del inventario. Medir aparte la nueva EPUB → PPTX y
  comprobar D9 con texto alterado. Informar el OCR y las cadenas por separado.
- [ ] Revisar suite con corpus, nueve controles de integridad, paquete aislado
  y CI de Linux y Windows. Elegir versión y actualizar guía, historial y metadatos
  antes de validar la revisión definitiva. Verificar el SHA remoto al integrar.
  La publicación de la etiqueta queda como decisión aparte.

## Entrega entre rondas

Cada tarea usa una rama y un directorio de resultados propios según
[CONTRIBUTING.md](CONTRIBUTING.md#2-los-carriles). Solo I consolida
`PENDIENTE.md`, inventarios de CI y sondeos comunes. Quien requiera cambios en
un archivo de otro responsable entrega la prueba y acuerda el traspaso.
Los informes personales y las cachés se mantienen fuera de Git.

**Formato de entrega** · ID, SHA, responsable, archivos modificados, comando,
intérprete, entorno y carga, muestra, resultado, omisiones con causa, evidencia
y siguiente dependencia. Distinguir **MEDIDO** de **PENDIENTE**. Si una tarea
queda bloqueada, registrar qué falta y qué otras tareas pueden seguir.

**Seguimiento independiente** · C28, C36, C7 y la comprobación externa de
SnapOtter siguen en [el inventario](PENDIENTE.md#3-seguimiento-del-inventario-histórico).
MCP y el monitor de carpetas esperan al contrato OCR validado y a la revisión
de la resolución de ejecutables en Windows.
