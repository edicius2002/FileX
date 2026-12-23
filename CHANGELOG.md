# Changelog

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/).
La versión del paquete se declara en [pyproject.toml](pyproject.toml).

## [0.2.0] · 23/12/2026

- La herramienta MCP `ocr` devuelve un identificador de trabajo. El monitor de
  carpetas admite `--ocr`. Ambos guardan el texto en el destino y devuelven
  sólo metadatos. La búsqueda de Tesseract descarta las rutas relativas.
- Antes de publicar un PDF buscable se cotejan por página los caracteres
  de las palabras de Tesseract con el texto que recupera Ghostscript.
  Consulta el [alcance del cotejo](bench/ronda-12.md).

- Las cadenas por EPUB de Pandoc cotejan texto e índice de libros compatibles
  en MOBI6 y AZW3. El verificador contrasta los recuentos al salir de un GIF
  animado y avisa si el JPG sólo entrega una imagen.
- La CLI de OCR crea PDF buscables con Tesseract en CPU. Para TXT se puede
  combinar una capa nativa con el OCR de la misma página mediante `--completar-texto`
  o solicitar el orden experimental de tablas con `--por-filas`.

- Las conversiones entre EPUB, MOBI6 y AZW3 cotejan el cuerpo, los autores,
  el título y las alternativas de las imágenes en libros pequeños compatibles.
  El escritor MOBI6 conserva las descripciones por aparición. Los libros ilustrados
  conservan cobertura parcial si falta el contraste visual.
- El verificador reconoce índices OpenDML DIB24 y referencias híbridas de PDF
  con tabla clásica y flujo suplementario `/XRefStm` dentro del perfil admitido.
- En OCR de PDF se comprueban las dimensiones antes del rasterizado y se conserva
  el texto nativo por página. Se añaden `--forzar-ocr` y `--perfil-local`.

- Al convertir PPTX directamente a PNG, FileX avisa si hay varias
  diapositivas, incluso ocultas, o si no se puede confirmar el recuento.
- El lector de PDF admite revisiones incrementales con flujos XRef
  comprimidos de generación cero. Comprueba las referencias de cada revisión.
- Los sondeos simultáneos comparten la huella del contrato y el registro de
  motores solo cuando cada uno está completo.
- Receta de prueba de los motores nativos en Linux con complementos de
  lectura de SVG y escritura de AVIF para ImageMagick.
- Las entradas documentales confinadas se cotejan con la copia privada
  antes de iniciar Docker. Se rechazan cambios detectados durante la copia.
- Para AZW3 y MOBI a ODT se prioriza conservar los recursos dentro de un
  paquete y evitar títulos y autores duplicados al pasar por HTML.
- La sonda NVENC distingue la falta de memoria y los errores de inicialización.
  Un fallo transitorio permite volver a probar la GPU en el siguiente trabajo.

- Conversión directa EPUB → PPTX con Pandoc y Lua. Se comprueban las imágenes
  internas del libro antes de escribir las diapositivas. El planificador
  evita rutas que pueden duplicar el título o el autor en el cuerpo.
- Selección mediante `pagina` al rasterizar PDF con Ghostscript. Si el destino
  es BMP y no se especifica página, se guarda la primera y se advierte
  cuando el PDF es múltiple o su recuento es incierto.
- Evaluación en CPU con 18 páginas de pliegos históricos de FoNDUE y sus
  transcripciones revisadas, separada del banco sintético.

- Comando experimental `ocr` para PNG, JPEG y PDF a TXT, con metadatos por
  página y publicación atómica. RapidOCR, EasyOCR y PaddleOCR admiten CPU
  y CUDA. Tesseract funciona en CPU.
- Preparación opcional para Windows, comparación reproducible sobre el corpus
  y comprobación de operaciones CUDA por etapa mediante ONNX Runtime.
- Banco de OCR de 240 páginas sintéticas con medición de caracteres, palabras,
  cifras y orden de lectura en dos columnas.
- RapidOCR, PaddleOCR y EasyOCR usan las cajas de las líneas para leer dos
  columnas de arriba abajo cuando detectan dos márgenes estables.
- Selección de páginas PDF en OCR mediante `--paginas 3` o `--paginas 2-4`,
  con numeración original en los metadatos.
- Matriz reproducible de rutas por catálogo e instalación, con ejecución
  opcional sobre muestras temporales y veredictos por salto.
- Controles de imágenes BMP, ICO y GIF, audio y vídeo en AVI, texto de
  documentos empaquetados y páginas comprimidas en PDF de Pandoc.
- El verificador rechaza contradicciones entre el directorio de un ICO de
  varias imágenes y las dimensiones internas de sus entradas DIB y PNG.
- Ajuste proporcional de las imágenes ICO hasta 256 × 256, con aviso de
  reducción y comprobación del número de cuadros GIF o páginas TIFF.
- La planificación de presentaciones tiene en cuenta el riesgo de perder
  referencias a imágenes al pasar por EPUB de Calibre y Markdown.
- D9 compara las tablas simples de Markdown con las celdas de PPTX y el
  identificador de diapositiva con el ancla de DOCX, ODT o EPUB.
- Al pasar de GIF a PDF o TIFF, se recompone cada cuadro antes de crear la
  página. Las rutas PDF → ICO priorizan conservar las páginas vía TIFF.
- El resumen de conversión da prioridad a un aviso sobre una comprobación
  parcial, aunque aparezca en un paso posterior.
- Corrección del relleno temporal en AVI, de la elección de rutas con riesgo de
  perder precisión o transparencia y del barrido de temporales en Windows.
- A6 compara la profundidad de la primera pista de audio entre códecs sin
  pérdida. Se corrigieron cuatro falsos avisos al convertir AAC y Opus a FLAC.
- Renovados los 173 sondeos del paquete. La certificación local pasó de 167 a
  223 resultados completos de 233 entradas. Quedan cinco parciales de Calibre
  y cinco exclusiones. EPUB → PPTX sigue avisando si aparecen pies visibles.

## [0.1.0] · 22/12/2026

### Certificación local y portabilidad · 22/12/2026

- **Añadido** · `filex certificar` prueba conversiones directas con muestras generadas
  localmente. Permite repetir mediciones, filtrar por motor y exportar o importar informes
  compatibles de confianza. Consulta la [guía de uso](GUIA-DE-USO.md).
- **Añadido** · `filex motores --json` facilita inspeccionar la cobertura del equipo.
- **Corregido** · La importación comprueba los campos y la cobertura de cada medición.
  Los comandos con `--raiz` distinguen la raíz de los nombres de archivo.
- **Corregido** · Windows reconoce raíces con nombres cortos 8.3. El lanzador carga
  el paquete del clon aunque exista un archivo homónimo junto a los documentos.
- **Audio** · La extracción usa la primera pista de audio. Una prueba compara su PCM
  en WAV y FLAC con y sin certificación, con otra pista marcada como predeterminada.
- **Pruebas** · Linux y Windows descubren toda la suite y comprueban la instalación
  del paquete fuera del repositorio. Las pruebas de sesiones MCP usan AnyIO.
- **Instalación** · `preparar-filex.ps1` configura el entorno de Windows x64. El
  paquete instalable incluye los cinco archivos de sondeo.
- **Vídeo** · El paso a CPU por falta de VRAM ya no vuelve a solicitar la GPU por
  los metadatos de salida. SVT-AV1 usa tasa constante cuando se pide un bitrate.
  Se repitieron los 85 pares directos y se actualizaron los 70 sondeos de FFmpeg.
- **Corregido** · El planificador evita pasos intermedios con pérdida innecesaria al
  extraer audio. La enumeración de destinos respeta las restricciones del planificador.
- **Confinamiento** · Cuando hay un descriptor de entrada validado, el núcleo prepara una
  copia privada para el contenedor. Se probó con Pandoc real y una divergencia simulada
  entre el nombre del archivo y el descriptor abierto.
- **Documentación** · Se separan las mediciones históricas de los resultados locales
  y se actualiza la [lista de prioridades](PENDIENTE.md).

### Cierre de la investigación inicial · 04/09/2026

- Se añadió el [flujo de pruebas de Windows](.github/workflows/windows-tests.yml)
  y se documentaron los límites de la [imagen de Docker](bench/contenedor-publicable.md).
- Se corrigió la carrera de enlaces simbólicos en los motores nativos. El
  [informe de confinamiento](bench/toctou-fd.md) describe el límite en contenedores.
- El recuento de referencia de la [suite de septiembre](bench/raices-mixtas.md) §8 fue de
  501 pruebas satisfactorias, 3 omitidas, 0 fallos y 179 subpruebas. El informe describe
  intérprete, entorno, omisiones y carga de la máquina de esa ejecución.

## Historial de desarrollo · 20/08/2026 a 03/09/2026

El repositorio arrancó con el commit `f0a0858`. Las fechas de los hitos proceden de
[PLAN-ORQUESTADOR.md](PLAN-ORQUESTADOR.md) §7.

### Añadido

- **Los siete hitos del plan de construcción, todos HECHOS** — commit `907de96`, 28/08/2026,
  *«LOS SIETE HITOS, HECHOS — y el último se cerró refutando su propia premisa»*:
  - **Hito 1 — Registro, grafo y CLI** (22/08, commit `6e66406`). El registro de motores, el
    grafo dirigido con coste por arista, y `filex convertir/motores/plan/destinos` por línea
    de comandos. Con ffmpeg e ImageMagick cubre ~75 % de los formatos. Resuelve caminos de
    dos saltos explicando por qué descarta uno que rasteriza cuando el destino admite texto.
  - **Hito 2 — NVENC con sondeo y degradación** (28/08, commit `c980927`). `hevc_nvenc` por
    defecto en destino HEVC; `av1_nvenc` se sondea, falla si no está disponible y degrada a
    `libsvtav1` sin intervención, dejando constancia (`filex.degradado_de=...`) en el
    fichero de salida.
  - **Hito 3 — Contrato de verificación** (22/08, commit `c2f6a59`). Cinco puntos de
    verificación que corren dentro de la conversión, no después: firma real, flujos,
    propiedades declaradas frente a obtenidas, y que el motor no escribió nada fuera de lo
    declarado. Reproduce y atrapa los tres fallos de verificación encontrados en los
    competidores (extensión falsa, pista de audio perdida, degradación de bits silenciosa).
  - **Hito 4 — Capa MCP** (22/08, commit `c2f6a59`). Servidor MCP con cinco herramientas
    escritas a mano, catálogo generado desde el mismo registro que usa la CLI (añadir un
    motor no toca esta capa) y lista blanca de rutas con denegación por defecto.
  - **Hito 5 — Motor documental en contenedor** (22/08, commit `0c35af2`).
    `docx/xlsx/pptx/odt/epub → pdf` vía un contenedor con LibreOffice, Pandoc y Calibre
    (`filex-c13`), con el tope de tiempo puesto dentro del contenedor.
  - **Hito 6 — Sidecar de IA para OCR y transcripción** (28/08, commit `2a939ef`). Proceso
    Python persistente con registro LRU por VRAM, TTL y admisión por una recta de coste
    medida antes de cada página; faster-whisper y Docling+RapidOCR, un trabajador por
    (motor, dispositivo) tras medir que dos modelos en el mismo proceso pueden matarlo en
    silencio.
  - **Hito 7 — Watcher de carpetas y API HTTP local** (23/08, commit `5ff449a`). Las cuatro
    superficies completas (CLI, MCP, watcher, API HTTP), todas sobre el mismo núcleo — una
    prueba estructural comprueba que ninguna reimplementa la resolución de rutas o la
    invocación de motores por su cuenta.
- **Confinamiento por lista blanca de raíces** (`--raiz`, repetible), con denegación por
  defecto y mensaje opaco compartido entre «ruta prohibida» y «ruta inexistente», para no
  filtrar esa diferencia a quien esté sondeando el sistema.
- **CI en GitHub Actions**, dos flujos (commit `62ba538`, 01/09/2026): `integridad` (las
  nueve comprobaciones documentales de `ci/integridad.py`, en cada push y PR) y `suite` (los
  módulos de prueba que un runner de Linux puede ejecutar de verdad, medidos uno a uno con
  `ci/sonda_linux.py` en vez de deducidos).
- **`ci/integridad.py`**: nueve comprobaciones —citas de commit vivas, inventario contado a
  máquina, un emoji de estado por fila, trampas sin huecos, informes registrados,
  manifiestos de las salidas binarias, ausencia de secretos, binarios sueltos fuera de LFS y
  ausencia de cabeceras «en curso»— cada una nacida de un defecto real encontrado a mano.

### Cambiado

- **El corpus de pruebas se movió a Git LFS** y el repositorio se preparó para hacerse
  público (commit `710d4ab`, 31/08/2026): la credencial de un contenedor de investigación
  local se borró del repositorio y de las 65 revisiones de su historia
  (`git filter-repo --replace-text`), y se liberaron 598 MB de entornos virtuales ya
  cerrados.
- **La huella del código pasó a declarar el intérprete de sellado** en vez de comparar entre
  versiones de Python distintas sin decirlo (commit `42f090d`, 02/09/2026) — antes, cambiar
  de intérprete caducaba las 215 aristas selladas sin que el código hubiera cambiado una
  línea.
- **El runner de CI para lo que sólo corre en la máquina del proyecto** (GPU, NTFS,
  contenedores locales) se decidió **autoalojado, con aprobación manual para PRs de
  terceros** (02/09/2026) — el registro del runner en GitHub queda fuera de este repositorio,
  es una acción del usuario.

### Corregido

- Tres fallos de verificación reproducidos y cerrados contra los propios competidores
  (`ConvertX`, `SnapOtter`): una extensión de salida que no coincide con el contenido real,
  una pista de audio que desaparece en silencio al convertir un `.mkv` con dos pistas, y una
  degradación de profundidad de bits de 16 a 8 sin aviso — los tres declarados «éxito» por
  el software que los produjo, los tres detectados por el contrato de FileX.

## Cómo se cuenta esto

Cada hito, commit y cifra de esta lista se puede volver a comprobar: `git log --oneline` y
los informes de `bench/` citados en `PLAN-ORQUESTADOR.md` §7 son la fuente, no este fichero.
Si una cifra de aquí y una de `bench/` no coinciden, la de `bench/` es la que manda —
avísalo en vez de corregir este fichero en silencio (es la misma regla que sigue el resto del
proyecto: ver la «Convención de los documentos» de `README.md`).
