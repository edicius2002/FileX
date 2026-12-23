# Pendientes de FileX

Actualizado el 23/12/2026. La prioridad es poder confiar en una instalación nueva.
La [guía de uso](GUIA-DE-USO.md) explica cómo certificarla y reutilizar los resultados.
El [inventario de investigación](ESTADO-Y-REPARTO.md) conserva las decisiones y las
mediciones históricas.

**Versión 0.2.0** · [Rondas 1 a 12](https://github.com/edicius2002/FileX/pull/38).
La [ronda 12](bench/ronda-12.md) incorpora OCR por MCP y vigilancia.

**Punto de partida histórico** · `main` en `30a5627`, tras integrar [OCR y CUDA](https://github.com/edicius2002/FileX/pull/36)
y [fiabilidad y sondeos](https://github.com/edicius2002/FileX/pull/37).
En `v0.1.0` la certificación local de 232 entradas dio **218
completas, 5 parciales, 4 avisos, 5 omisiones y 0 fallos**. La suite de Windows
registró 650 pruebas aprobadas, seis omitidas y ningún fallo.

**Avance local de las [rondas de trabajo](PLAN-RONDAS.md)** · Con los seis motores
se midieron 233 entradas tras incorporar EPUB → PPTX.
**228 completas, 0 parciales, 0 avisos, 5 omitidas y 0 fallos** en Windows R11.
El EPUB de certificación ya no añade una diapositiva de metadatos.
Se renovaron los 173 sondeos con la certificación R11. Las 233 entradas se
reutilizaron en otra caché del mismo equipo sin diferencias de veredicto ni cobertura.
El [borrador de las rondas 1–8](https://github.com/edicius2002/FileX/pull/38)
pasó la CI en `f6ed2ab`. La rama local `nucleo/r11-p1` acumula las rondas 9–11.
Entre las 243 cadenas de R11 hubo 206 completas y 37 avisos. No quedaron
parciales ni fallos. Véase el [informe de la ronda](bench/ronda-11.md).

## Lista de trabajo

### P0 · Seguridad y fidelidad entre equipos

- [x] **JPG y PNG multipágina por Ghostscript.** Con dos diapositivas
  se entrega una sola imagen. La primera por defecto da aviso y las dos
  seleccionadas con `--pagina` coinciden en RGB con su referencia. El índice
  3 dejó intacta la salida. TIFF sigue admitiendo varias páginas.
- [x] **PNG directo de LibreOffice.** Una diapositiva dio `ok` y dos
  produjeron P1, también con la segunda oculta. La selección explícita
  por PDF conservó la segunda página al rechazarse el índice 3.

- [ ] **N40 · Entrada documental en Docker.** Repetir en Linux nativo. FileX
  rechazó las seis modificaciones durante la copia en Windows y WSL2, antes
  de invocar el motor simulado. La doble lectura del descriptor no garantiza
  una instantánea atómica. En Windows
  y en WSL2 con Docker de Windows, Pandoc leyó la copia original tras modificar la
  entrada en otro hilo. WSL2 también permitió sustituir la ruta. Windows denegó
  la sustitución hasta cerrar el archivo. Se probó el intervalo entre completar
  la copia y lanzar Docker.
  Véase [el límite de N39](bench/toctou-fd.md).
- [ ] **Audio en otro equipo.** Los cuatro cotejos locales volvieron a coincidir.
  Repetir MP4 → WAV y MP4 → FLAC con dos pistas,
  con y sin certificación. Comparar la primera pista byte a byte con el PCM
  decodificado directamente y registrar versiones de FFmpeg y del sistema.

### P1 · Conversiones y portabilidad

- [x] **Calibre · Cinco parciales.** Se verificó el texto en AZW3 → EPUB,
  MOBI → EPUB, EPUB → AZW3, EPUB → MOBI y MOBI → AZW3. Comprobar también las
  propiedades internas cuando el destino sea MOBI o AZW3. Incluir muestras
  íntegras y degradadas. La relectura a TXT con el propio Calibre conservó
  las cinco frases y distinguió cinco controles con una cifra alterada.
  El [lector independiente de muestras](scripts/verificar_libros.py) también
  distinguió los cinco importes y 24 daños estructurales. En el libro de
  160 lotes con cinco registros de texto por salida PalmDB se detectaron
  15 cambios de importe y 43 daños. En [el ensayo de tres capítulos](pruebas/test_libros_r7.py)
  se separó el índice del cuerpo y se detectaron otras 33 alteraciones. Los
  tres pares con MOBI perdieron el texto alternativo de las tres imágenes.
  En [la ronda 9](pruebas/test_libros_r9.py) se contrastaron la portada,
  las tres ilustraciones y sus referencias en los cinco pares. Se reprodujo
  la pérdida de alternativas al pasar por MOBI6. En R10 se corrigió el escritor
  y el [lector acotado](filex/libros.py) pasó al contrato. Las cinco muestras
  simples dieron `ok`. Una cifra alterada en cada una produjo D9. Se recuperaron
  las tres alternativas en MOBI6 y sus derivados. Las ilustraciones siguen
  requiriendo cotejo visual y los perfiles no admitidos conservan cobertura parcial.
- [x] **FLAC · Cuatro avisos A6.** M4A, MOV, MP4 y WebM → FLAC coincidieron con
  el PCM24 directo de la primera pista. Se detectó la eliminación intencional de
  los ocho bits inferiores en las cuatro muestras. A6 sigue avisando al ampliar
  PCM16 a FLAC24. Véase `pruebas.test_rutas_contenido.Audio`.
- [x] **Alternativas a las tres operaciones bloqueadas.** DOCX → MD → TXT y
  EPUB → HTML con Pandoc y EPUB → PDF con Calibre conservaron la frase de
  prueba. Los adaptadores originales siguen bloqueados. PDF → PDF y EPUB → EPUB
  siguen excluidos por identidad de formato.
- [ ] **Instalación limpia.** Repetir la certificación en un segundo equipo
  físico y con los seis motores en Linux nativo. Windows y Ubuntu bajo WSL2
  coincidieron en los veredictos y la cobertura de las 233 entradas.
  `--completar` repitió las incompatibles y el informe de cada entorno
  permitió reutilizar las 233 entradas en otra caché. En el contenedor Linux
  [con complementos](docker/Dockerfile.nativos) pasaron las 155 entradas
  nativas aplicables. PDF → PDF se omitió.
- [x] **C51 · Docker.** En este corte se distribuye la receta con base
  fijada por digest. No se publica una imagen binaria. Las reconstrucciones
  con otro identificador requieren certificar la instalación. Se repitió
  la instalación de paquetes con `--no-cache` y otra etiqueta. Se conservaron
  la base por digest, la imagen de referencia y los 156 resultados nativos.
  Se repitieron las 77 entradas documentales con los mismos veredictos y se
  renovaron 41 sondeos de la imagen alternativa fuera del paquete.
- [x] **Siete fallos de la ronda 3.** Las cinco presentaciones conservan los
  recursos del EPUB intermedio en la prueba dirigida. Los BMP de AZW3 y MOBI
  usan la primera página con aviso o la indicada mediante `pagina`. Las siete
  conversiones entregaron archivo con aviso en la matriz.
- [x] **Revisión de las 243 cadenas.** En R10 se contrastaron las 64
  parciales de R9 y los 32 avisos. La instalación eligió 216 directas y
  243 cadenas con 166 `ok`, 45 parciales, 32 avisos y cero fallos.
  Véanse los [contrastes y límites](PLAN-RONDAS.md#ronda-10-local--prioridad-p1).
- [x] **Cobertura de las 45 cadenas parciales.** En R11 se cotejaron
  20 libros y 20 secuencias. Las cinco salidas JPG avisan de imagen única.
  Permanecen los 19 avisos de ICO y los 13 de página. Los libros fuera
  del perfil conservan cobertura parcial. El recuento no acredita tiempos ni audio.
- [x] **Árboles PDF clásicos de una revisión.** El lector acotado dejó de
  sumar páginas por menciones en el título, los comentarios o el contenido.
  El recuento coincidió con Ghostscript en 24 PDF del corpus. Solo el escaneo
  de más de 8 MiB requirió estimación tras la ronda 8.
- [x] **PDF mixtos y revisiones clásicas acotadas.** En las
  [cuatro muestras](pruebas/test_pdf_r8.py) se contaron las hojas vigentes
  y alcanzables. Nueve daños o excesos de límites produjeron P1.
- [x] **Revisiones con XRef comprimida.** Coincidieron el número y orden
  de páginas con Ghostscript tras una y dos actualizaciones. Siete controles
  inválidos conservaron el aviso P1. En R10 se añadió el perfil híbrido con
  `/XRefStm`. Quedan fuera los saltos directos de tipo por `/Prev` y las
  generaciones distintas de cero.
- [x] **Imágenes con densidad en centímetros.** Al generar un PDF se interpreta
  `dpi` en puntos por pulgada. SVG → PNG → PDF mantuvo 80 × 40 píxeles
  a 150 ppp en Debian, Ubuntu y Windows.
- [x] **Orden de autores y descripciones.** EPUB → PPTX → ODP conservó tres
  autores en orden con Pandoc 3.9.0.2. Las alternativas siguen en la descripción
  accesible y se conserva el aviso D9 por el pie visible.
- [x] **AVI OpenDML.** Los [dos AVI de prueba](pruebas/test_avi_r7.py)
  se decodificaron con los píxeles esperados. Sin el segundo segmento, FFprobe
  anuncia cuatro cuadros y lee dos. El [control independiente](scripts/verificar_opendml.py)
  rechazó 844 truncados y 15 daños internos para una pista DIB24. Con dos
  pistas se rechazaron [1.288 truncados y 14 daños](pruebas/test_avi_r9.py).
  En R10 se integró DIB24 a dos cuadros por segundo con hasta 16 pistas
  de igual geometría, 256 segmentos, 65.536 cuadros por pista y 8 MiB.
- [x] **ICO y páginas de GIF.** Las 19 rutas a ICO que fallaban entregan
  archivos legibles con aviso. En la ronda 5 se comprobaron las 137 imágenes
  de las 19 salidas contra los intermedios reducidos. En las muestras de vídeo,
  las 121 miniaturas
  del GIF coincidieron con las páginas de PDF y TIFF tras recomponer los cuadros.
- [x] **Selección de fotograma.** `--fotograma N` cuenta desde 1 en el vídeo
  original o en el GIF y admite PNG, JPG y BMP. En seis formatos de entrada,
  el [control de capturas](scripts/medir_fotogramas.py) verificó 18 PNG
  píxel a píxel y seis rechazos sin sobrescribir el destino. En la ronda 7
  se verificaron los seis cuadros de una pista de frecuencia variable, con
  otra pista preferida y una carátula. Un audio con carátula se rechazó.
- [ ] **FFmpeg y GPU.** Pasaron las 85 conversiones con FFmpeg 8.1.1-4
  en el contenedor Linux. Se confirmó la elección de CPU en Windows con poca
  memoria de vídeo libre. Al disponer de 6.296 MiB, FFmpeg 8.1.2 en Windows
  rechazó NVENC con el controlador 592.27 por incompatibilidad de API.
  FileX reintentó la sonda y produjo los 24 cuadros por CPU en H.264, HEVC
  y AV1. En Ubuntu bajo WSL2, con FFmpeg 8.0.1 y la sonda AV1 corregida,
  se verificaron los tres codificadores NVENC, incluido AV1 de 10 bits.
  Falta repetir con una combinación compatible en Windows.

### P1 · OCR experimental

El [banco OCR](PLAN-OCR-GPU.md#banco-sintético-de-240-páginas) ya cubre 720
lecturas de 240 páginas sintéticas con RapidOCR, PaddleOCR y EasyOCR en CUDA.
Las 48 páginas de desarrollo y las 192 de evaluación comparten plantillas.

- [ ] **Orden de lectura.** De 24 páginas en columnas mejoraron 24 con
  RapidOCR, 22 con PaddleOCR y 11 con EasyOCR. Ninguna empeoró. Las otras
  168 conservaron el mismo texto con los tres motores. Falta revisar las
  páginas donde no se activó el cambio con PaddleOCR y EasyOCR y
  ampliar la prueba a tablas de texto y documentos reales de diseño variable.
  Véase la [evaluación por columnas](PLAN-OCR-GPU.md#orden-de-lectura-por-geometría).
- [x] **Primer conjunto real independiente.** Se reservaron 18 páginas de
  [pliegos históricos de FoNDUE](PLAN-OCR-GPU.md#c2--pliegos-históricos-de-fondue)
  con transcripciones revisadas. Hay 14 en castellano y cuatro en catalán.
  Las 72 lecturas en CPU dieron un error medio de caracteres por página del
  21,44 % con Tesseract, 45,78 % con RapidOCR, 46,75 % con PaddleOCR y
  70,50 % con EasyOCR. RapidOCR registró menos ediciones en las secuencias
  de cifras. La referencia incluye solo 17 grupos.
- [x] **Primeras tablas reales.** En [dos tablas de un censo](PLAN-OCR-GPU.md#ronda-6--cifras-y-orden-en-dos-tablas-históricas)
  se revisaron 168 cantidades. RapidOCR conservó 2/12 filas de población y
  10/12 de densidad. Tesseract no conservó ninguna fila completa en estos
  recortes. Ordenar las cajas mejoró las filas de población de 2 a 9 sobre
  12 y mantuvo las de densidad. El [ensayo](scripts/ensayar_filas_ocr.py)
  requiere validación en tablas independientes antes de integrarlo.
- [x] **Inventarios en castellano.** En [dos inventarios digitales](PLAN-OCR-GPU.md#ronda-7--inventarios-en-castellano-y-prosa-a-dos-columnas)
  RapidOCR en CPU conservó 89/101 filas y 796/808 celdas exactas en orden.
  Las doce diferencias fueron de descripción. Ambos órdenes empataron en
  inventarios. La variante por filas alteró la prosa a dos columnas.
- [x] **Inventario escaneado de otra entidad.** En las 13 primeras filas de
  [Ganadería](PLAN-OCR-GPU.md#ronda-8--inventario-escaneado-y-orden-de-prosa),
  RapidOCR conservó 117/117 posiciones, 91/91 campos cotejados y 13 huecos.
  En prosa a dos columnas, ordenar por filas bajó de 16 a 9 posiciones correctas.
  Mantener el orden habitual. Las descripciones y unidades se midieron solo por posición.
- [x] **Celdas partidas, multilínea y huecos intercalados.** En los
  [tres recortes adicionales](PLAN-OCR-GPU.md#ronda-9--cifras-partidas-etiquetas-multilínea-y-huecos-entre-códigos)
  se conservaron siete huecos y 26 de 28 importes del inventario. En el
  censo, ninguno de los doce totales se leyó correctamente en una sola caja.
  Se mantiene el orden habitual de la prosa.
- [ ] **Documentos reales.** Ampliar el banco con inventarios escaneados
  de otras entidades, renglones partidos, celdas vacías y páginas
  escaneadas sin texto. Los cuatro motores devolvieron cero caracteres con
  aviso en un PNG blanco sintético y en cuatro márgenes escaneados.
  Se midieron los tres giros de una portada con PaddleOCR y EasyOCR en
  [la ronda 10](PLAN-OCR-GPU.md#ronda-10--ocr-en-cpu).
  De 24 inventarios sintéticos, conservaron todas las cifras 16 con RapidOCR,
  15 con PaddleOCR y ninguno con EasyOCR.
- [ ] **Velocidad y memoria.** Hacer tres arranques y veinte lecturas por tamaño
  y motor. Para lotes de 1, 10 y 50 páginas registrar mediana, percentil 95,
  tiempo total, RAM máxima y VRAM libre mínima. Tesseract completó en CPU
  los tres tamaños de R10, con 243 lecturas sin salidas vacías. Quedan los
  lotes completos de los otros tres motores y la medición de VRAM en CUDA.
  El [ensayo corto de R11](PLAN-OCR-GPU.md#ronda-11--ocr-en-cpu) cubre un
  arranque y dos lecturas calientes en cada combinación de motor y tamaño.
- [ ] **Perfiles por dispositivo.** Probar instalaciones limpias con y sin GPU
  e inferencia sin red. `--perfil-local` valida modelo, pesos, rasterizador,
  adaptador, dispositivo y versiones con una lectura corta antes de cada uso.
  Los cuatro motores crearon y reutilizaron perfiles de CPU en este equipo.
  El bloqueo de sockets en Python no cubre bibliotecas nativas.
- [x] **Selección de páginas PDF.** `--paginas 3` o `--paginas 2-4` limita el
  intervalo que procesa Ghostscript y conserva la numeración original en el JSON.
- [x] **PDF mixto por páginas.** Se limitaron los recursos antes del
  rasterizado y se conservó la capa nativa en dos páginas que rodeaban
  un escaneo. Permanece el aviso por capas parciales en la misma página.
- [x] **PDF a TXT con capas mixtas.** `--completar-texto` combina líneas
  de texto nativo y OCR en la misma página. Quedan por medir duplicados y
  orden en documentos reales con cabeceras, imágenes y texto intercalado.
- [x] **PDF buscable desde la CLI.** R11 cubre Tesseract en CPU, una prueba
  de dos páginas y una página de inventario a tres resoluciones.
- [ ] **Precisión de la capa de texto.** Comprobar la selección en un visor,
  medir varias fuentes de escaneos y validar páginas completas en blanco.
  El orden experimental `--por-filas` requiere más tablas independientes.

### Publicación y trabajo posterior

- [x] **Preparación de 0.2.0.** Versión unificada en paquete, CLI y servidor MCP.
  Instalación sin red comprobada en un entorno temporal. Ver [cambios](CHANGELOG.md).
- [x] **Integraciones OCR.** MCP y monitor de carpetas con destino nuevo.
  La búsqueda de Tesseract descarta rutas relativas. Usar archivos de confianza.
- [ ] **Seguimiento histórico.** Revisar C28, C36 y C7 en la
  [sección 3](#3-seguimiento-del-inventario-histórico) y la comprobación
  externa de la [sección 4](#4-fuera-del-código).

## 1. Base 0.1.0 y reparto en paralelo

**Alcance de 0.1.0** · Conversión local de archivos de confianza. Para automatizaciones
estrictas exige `ok` en todos los pasos. Reserva los avisos y resultados parciales para
revisión. El uso con archivos de terceros y la certificación universal siguen pendientes.

### Condiciones para integrar en main

1. Repetir la certificación de los seis motores y explicar cada cambio frente a las
   232 entradas del [informe de referencia](README.md#certificación-del-22122026).
   Bloquear la integración ante fallos nuevos o pérdida de cobertura sin investigar.
2. Ejecutar la suite local con el corpus, los nueve controles de integridad y la instalación
   aislada del paquete. Registrar las omisiones. Conservar fuera de Git los informes locales.
3. Revisar en la propuesta de GitHub la integridad, Linux 3.11 a 3.13 y Windows 3.11.
   Integrar el mismo cambio probado y comparar la revisión de main con el remoto.
4. Si aparece una regresión tras integrar, conservar las trazas y preparar una reversión
   mediante otra propuesta con los mismos controles. No reescribir el historial.

### Trabajo que se puede ejecutar de forma independiente

| Frente | Archivos o recursos asignados | Entrega y dependencia |
|---|---|---|
| Instalación y portabilidad | Lanzadores, `ci/paquete.py`, segundo equipo | Probar un clon sin caché, importar un informe compatible y repetir solo lo incompatible. Comparar Windows y Linux. |
| Fidelidad audiovisual | `motores.py`, `grafo.py`, FFmpeg por CPU | Comparar las muestras PCM en otro equipo. Renovar los sondeos afectados después de cambiar el adaptador. |
| Verificación | `verificador.py`, `contrato.py`, muestras de formatos | Ampliar los perfiles de libros y comprobar la secuencia de cuadros con una muestra válida y otra degradada por propiedad. |
| Documentos y temporales | Docker, `nucleo.py`, `trabajo.py` | Medir N40 durante la copia y en Linux nativo. Completar C51 sin capas previas. Vigilar N38 en Windows alojado. |
| Rendimiento | Banco de pruebas y un equipo sin carga concurrente | Medir arranque, conversión, memoria máxima y tamaño de salida. Separar primera ejecución, reutilización y lotes. Comparar con los mismos archivos y comprobar fidelidad antes de aceptar optimizaciones. |
| Integración | CI, guía, historial y publicación | Reunir resultados tras congelar el código. Ejecutar la certificación final fuera de las mediciones de rendimiento y del uso exclusivo de la GPU. |

### Cómo comprobar un avance

```sh
python -m filex motores --json
python -m filex certificar --repetir --exportar informe.json
python -X utf8 ci/integridad.py
python ci/paquete.py
python -X utf8 -m unittest discover -s pruebas -v
```

El informe local contiene mediciones del equipo. Conserva fuera del repositorio la caché
y los informes de uso personal. Al publicar resultados, documenta el intérprete, los
motores, la preparación del corpus, las omisiones y la carga del equipo. Las
[reglas de contribución](CONTRIBUTING.md) detallan qué evidencia incorporar.

## 2. Qué está medido

**MEDIDO después de 0.1.0, 22/12/2026** · Windows x64, Python 3.11.18 y los
seis motores del [README](README.md#certificación-del-22122026). Se repitieron
las 232 entradas desde una caché vacía, sin reutilizar resultados. De 53
parciales, pasaron a completas 20 de imagen, 24 documentales y cuatro de AVI.
También se resolvieron tres avisos de recuento de páginas de Pandoc. Ningún
resultado completo retrocedió. Se renovaron los [172 sondeos](filex/sondeo/)
mediante el [procedimiento de mantenimiento](GUIA-DE-USO.md#renovar-los-sondeos-de-referencia-del-paquete).
Al ejecutar `certificar --importar informe.json --completar` con otra caché
vacía del mismo equipo se recuperaron las 232 entradas sin repetir conversiones.
Queda pendiente comprobarlo en otro equipo físico.

Los controles de contenido incluyen diez cotejos PCM de la primera pista en
cinco contenedores hacia WAV y FLAC. En las cuatro salidas AVI se decodificaron
48 fotogramas y dos tonos en el orden esperado. El contador PDF coincidió con
Ghostscript en tres archivos de una página y uno de seis de Pandoc. La sonda
AVI comprueba la estructura RIFF simple y el contador PDF admite árboles
comprimidos acotados. Los resultados de estas muestras no garantizan el
contenido de cada fotograma ni la composición visual de todas las páginas.

**MEDIDO durante la estabilización** · En Windows x64, Python 3.11.18 y FFmpeg 8.1.2,
`python -m unittest pruebas.test_rutas_portables.FidelidadAudio` comparó un MP4 de dos
segundos a 48 kHz con dos pistas y la segunda marcada como predeterminada. Tras elegir
explícitamente la primera pista, las cuatro comparaciones PCM coincidieron byte a byte
en WAV y FLAC, con y sin certificación. La recertificación completa de los seis motores
reprodujo los totales de 0.1.0. La instalación con `python ci/paquete.py --sin-red`
comprobó la versión de la CLI, el registro de adaptadores y los cinco sondeos del wheel.

**MEDIDO en 0.1.0 el 22/12/2026** con los seis motores del [informe de ejecución](README.md).
Se produjeron 227 salidas de muestra, de las que 53 recibieron verificación parcial
y siete avisos. En una instalación limpia del paquete en la misma máquina, la
importación recuperó 232 registros, incluidas las cinco exclusiones, sin convertir
de nuevo. Un cambio de identidad del ejecutable provocó el rechazo del informe.
La prueba de `--completar` usa dos motores simulados para comprobar que solo se
vuelve a medir el incompatible.

**Suite de estabilización del 22/12/2026** · Windows x64, Python 3.11.18, corpus LFS materializado,
Docker activo y los seis motores de la tabla del README. Se ejecutó el descubrimiento
de `unittest` en `pruebas` con recuento de subpruebas. El primer intento detectó un fallo
con varios Python en el PATH. Tras corregirlo, de 561 pruebas pasaron 555,
se omitieron seis y no hubo fallos ni errores. Se registraron 299 subpruebas.
La máquina compartía carga con la comprobación del paquete. Se dejaron fuera tres
comprobaciones propias de la GPU de referencia (`FILEX_GPU_REFERENCIA=1`), una
ruta de rasterización no disponible, un ráster ausente y el proceso opcional de GPU
(`FILEX_PRUEBAS_SIDECAR=1`). En Linux, Python 3.13.14 dentro de `filex-c13`, pasaron
114 pruebas y se omitieron 31 de 145 con `python3 -m unittest pruebas.test_certificacion pruebas.test_rutas_portables pruebas.test_perfiles pruebas.test_sondeo pruebas.test_instalacion pruebas.test_hito4`.
El contenedor se ejecutó sin red, sin AnyIO ni los componentes específicos de Windows.
Los resultados remotos se consultan en la [propuesta de integración](https://github.com/edicius2002/FileX/pull/34/checks).

Los casos encadenados DOCX → MD → TXT, DOCX → PNG → WebP y CSV → PDF → PNG
dieron `ok`. MD → PDF → JPG dio `aviso` y MD → PPTX → ODP dio `ok_parcial`.
En una muestra MP4, pasar por GIF animado produjo múltiples archivos al solicitar
un solo PNG o BMP. El planificador excluye esos recorridos y explica el motivo.

**MEDIDO antes de estos cambios** en el commit `474227b`, Windows, Python 3.12.10 y
FFmpeg 8.1.2. El barrido del 22/12/2026 ejecutó 85 pares directos de FFmpeg, uno por
par, sobre archivos del corpus y derivados de las [recetas de referencia](bench/salidas-acuerdo-y-cruce/_preparar_fuentes_r7.py).
Se aisló cada arista mediante `Grafo([arista])`, se usó `FileX.convertir()` y se leyeron
las salidas con `ffprobe`. Hubo 78 resultados `ok`, cuatro `ok_parcial` hacia AVI y
tres `aviso` hacia FLAC. Las 20 conversiones de vídeo a vídeo conservaron las dos
pistas de audio. Los otros cinco motores no estaban disponibles. El comando
`certificar` usa muestras generadas localmente y constituye una medición independiente.

En la misma revisión, el planificador eligió MP4 → MP3 → WAV. Al decodificar la primera
pista como PCM de 16 bits, 440 159 de 441 354 muestras diferían del original frente a
cero diferencias por la ruta directa. La medición explica por qué el plan elegido y
el resultado de una arista aislada requieren pruebas separadas.

**Referencia de septiembre** · El [inventario del producto](README.md) cuenta 232 entradas.
Los cinco casos que entonces fallaron merecen un seguimiento distinto.

| Motor y ruta | Qué comprobar |
|---|---|
| FFmpeg, MKV → M4A y MOV → M4A | El verificador rechazó la duración en el entorno original. Ambas conversiones pasaron en el barrido anterior. Repetir con muestras de distinta duración y frecuencia. |
| LibreOffice, DOCX → TXT y EPUB → PDF | El primer caso se colgó y el segundo falló al leer EPUB. Mantener las exclusiones del adaptador y comprobar rutas alternativas. |
| Calibre, EPUB → HTML | Probar con Pandoc si está disponible. Calibre rechazó la salida HTML. |

La [investigación del catálogo ampliado](bench/aristas-escribibles.md) dejó
62 557 de 133 717 combinaciones indeterminadas. Es una población experimental
distinta de las conversiones que ofrece FileX.

## 3. Seguimiento del inventario histórico

**MEDIDO** con `python -X utf8 ci/integridad.py`. La sección 3 de
[ESTADO-Y-REPARTO.md](ESTADO-Y-REPARTO.md) contiene 132 filas, de las cuales
121 están cerradas, seis son históricas, tres abiertas y dos parciales.
Los identificadores de esta tabla corresponden a las cinco filas aún activas.
Las prioridades de producto de la sección 1 incluyen pruebas adicionales.

| Fila | Estado | Próximo paso |
|---|---|---|
| N40 | Parcial | Se probaron cambios durante y después de la copia en Windows y WSL2. Falta repetir en Linux nativo. |
| C51 | Cerrado en R10 | Se mantiene la [receta con base fijada](docker/Dockerfile.c13) y certificación por identificador local. No se publica una imagen binaria en este corte. |
| C28 | Parcial | La receta añade la dependencia comprobada de `msgconvert`. Falta ensayar un MSG real y medir otra compilación de FFmpeg para los diez codificadores pendientes. Ver [resultados](bench/aristas-escribibles.md). |
| C36 | Parcial | [R12](bench/ronda-12.md) observó `roots/list_changed` por stdio con el SDK. Falta repetir con otro modelo y contrastar la notificación en el cliente interactivo original. |
| C7 | Aplazada | Medir la demanda con uso real en producción, según la decisión registrada. |

La lista anterior a diciembre seguía presentando B3, C5, C6 y C16 como tareas vivas.
El inventario ya cerró B3 y C6 por descarte documentado, C5 mediante medición y C16
como cota inferior. El problema descubierto en C5 se trató en N39 para motores nativos y
queda el límite de N40 para Docker.

## 4. Fuera del código

La retirada de una credencial del historial no cambia su valor en el contenedor
de investigación. Si la instalación antigua de SnapOtter sigue activa, verificar la
rotación de la credencial y revisar el acceso a las copias anteriores a la limpieza.
La existencia de esas copias y la rotación siguen sin confirmarse. Conservar los
archivos de evidencia descritos en [CONTRIBUTING.md](CONTRIBUTING.md).
