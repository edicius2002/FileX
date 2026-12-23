# Guía de uso de FileX

## 1. Requisitos

Para la CLI necesitas Python 3.11 o superior y al menos un motor. Instala sólo los que
necesites y comprueba desde la misma terminal que sus ejecutables están en el `PATH`.

| Trabajo | Motor o paquete | Comprobación |
|---|---|---|
| Audio y vídeo | FFmpeg con los códecs necesarios | `ffmpeg -version` |
| Imágenes | ImageMagick 7 | `magick -version` |
| PDF a imágenes en Windows | Ghostscript | `gswin64c --version` |
| PDF a imágenes en Linux o macOS | Ghostscript | `gs --version` |
| Documentos y libros | Docker con la imagen documental | `docker image inspect filex-c13` |

Para usar la CLI con tus propios archivos puedes prescindir del corpus en Git LFS.
La GPU es opcional para las conversiones habituales de FFmpeg por CPU. Los servicios
adicionales, como MCP y el proceso de OCR, tienen sus propios requisitos.

## 2. Arrancar desde el repositorio

```sh
git clone https://github.com/edicius2002/FileX.git
cd FileX
python --version
python -m filex --version
python -m filex motores
```

Si tu intérprete se llama `python3` o `py -3.12`, sustituye `python` por ese comando
en todos los ejemplos. Usa el mismo intérprete al certificar y al convertir.

También puedes instalar FileX en un entorno virtual. La instalación editable conserva
la conexión con la copia de trabajo.

**Windows, PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\filex.exe motores
```

**Linux o macOS**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/filex motores
```

En el resto de esta guía, puedes sustituir `python -m filex` por el ejecutable instalado.

### Opción con Conda para los motores nativos

En Windows x64, desde la raíz del clon, [preparar-filex.ps1](preparar-filex.ps1)
crea un entorno local con Miniconda. Usa el FFmpeg del sistema si existe, o solicita
el de conda-forge al crear el entorno. Descarga ImageMagick 7.1.2-38 portátil y verifica
su SHA-256 antes de extraerlo con `tar.exe`. Requiere `curl.exe` y una versión de
`tar.exe` compatible con 7z. En esta prueba, la edición de ImageMagick de Conda
carecía de AVIF. El lanzador [filex.ps1](filex.ps1) da prioridad a la edición portátil.

```powershell
.\preparar-filex.ps1 -Documentos -Exportar dist\filex-certificacion.json
.\filex.ps1 plan entrada.mp4 salida.wav
```

Si PowerShell bloquea los scripts locales y tu política permite ejecutarlos, puedes
usar una sesión limitada al proceso. Ejecuta las órdenes desde un clon de confianza.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\preparar-filex.ps1 -Documentos -Exportar dist\filex-certificacion.json
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\filex.ps1 motores
```

Si el equipo está administrado, respeta su política y usa `python -m filex` con los
motores en el `PATH`. El preparador comprueba que los tres motores nativos estén
disponibles. Con `-Documentos` también exige los tres motores documentales.

En el equipo de destino copia tu informe de confianza y ejecuta
`.\preparar-filex.ps1 -Documentos -Importar informe.json`. El preparador
conserva los éxitos locales, importa las mediciones compatibles y prueba el resto.
La opción `-Documentos` requiere Docker y construye la imagen
solo si falta. Omítela para evitar la descarga. Cada ejecución comprueba los motores
disponibles, incluidos los de imágenes de Docker que ya estén instaladas.

Si ya tienes FFmpeg en el `PATH`, puedes instalar Python 3.11, ImageMagick y
Ghostscript en un entorno privado del proyecto. En una terminal con Conda inicializado,
desde la raíz del repositorio, ejecuta la primera orden una sola vez.

```sh
conda create --prefix ./.venv-motores --override-channels -c conda-forge python=3.11 pip setuptools wheel imagemagick ghostscript
conda activate ./.venv-motores
python -m filex motores
```

En Windows, el lanzador de PowerShell detecta `.venv-motores` desde la raíz. Una vez
creado el entorno, puedes usarlo sin volver a activarlo en cada terminal.

```powershell
.\filex.ps1 motores
.\filex.ps1 certificar --motor ffmpeg
```

### Activar LibreOffice, Pandoc y Calibre

Desde la raíz del repositorio, con Docker en ejecución y soporte de contenedores Linux,
construye la imagen si falta. La construcción puede descargar varios gigabytes.

```sh
docker build --platform linux/amd64 -f docker/Dockerfile.c13 -t filex-c13 docker/
python -m filex motores
```

FileX busca primero la imagen configurada en `FILEX_IMAGEN_DOC`, después `filex-c13` y
finalmente `ghcr.io/c4illin/convertx:latest` entre las imágenes locales. La imagen elegida
puede cambiar al reconstruirla aunque uses la misma receta. El
[informe de reproducibilidad](bench/contenedor-publicable.md) documenta cómo ese cambio
invalidó 40 sondeos históricos. Vuelve a ejecutar la certificación tras reconstruir.

**Precaución con las carpetas compartidas** · Docker vuelve a resolver la ruta de entrada
al montar el archivo. Cuando el núcleo dispone de un descriptor de entrada validado,
prepara una copia privada para el contenedor. En la prueba de [N40](bench/toctou-fd.md)
con Pandoc real y una divergencia simulada entre ruta y descriptor, la salida conservó
el contenido validado. Falta medir una carrera real de enlaces. Usa directorios de confianza
donde terceros no puedan sustituir archivos o enlaces durante la conversión.

## 3. Certificar una instalación y reutilizar el trabajo

Una prueba directa usa una muestra temporal generada en tu equipo y ejecuta un motor
concreto. Por ejemplo, para FFmpeg se generan vídeos de dos segundos con dos pistas
de audio. Esta comprobación evita que una ruta alternativa oculte el fallo de un motor.
La certificación es opcional y funciona sin el corpus de Git LFS. Usa su propio
directorio temporal y no admite la opción global `--raiz`.

```sh
python -m filex motores --json
python -m filex certificar --motor ffmpeg
python -m filex certificar --exportar informe.json
```

En el inventario, `estados` incluye las referencias históricas y `certificacion` cuenta
los resultados compatibles guardados en este equipo. La segunda orden limita las pruebas
a FFmpeg. La tercera incluye todos los motores disponibles y guarda un informe en UTF-8.
Elige una ruta libre para el informe, pues la exportación sustituye el archivo si existe.
Los nombres de motor son `ffmpeg`,
`imagemagick`, `ghostscript`, `doc_libreoffice`, `doc_pandoc` y `doc_calibre`.

FileX guarda las mediciones en `%LOCALAPPDATA%\filex` en Windows y en
`$XDG_CACHE_HOME/filex` o `~/.cache/filex` en los demás sistemas. La variable
`FILEX_CACHE_DIR` permite elegir una carpeta propia. Usa una ubicación privada, con
permisos de escritura.
En posteriores ejecuciones, `certificar` reutiliza los resultados satisfactorios compatibles
y vuelve a intentar los fallos. Para repetir incluso las pruebas satisfactorias o ajustar
el límite de tiempo por invocación del motor, usa las siguientes opciones.

```sh
python -m filex certificar --motor ffmpeg --repetir --timeout 60
python -m filex certificar --json
```

### Pasar a otro equipo

1. En el equipo de origen, genera el informe con `certificar --exportar informe.json`.
2. Instala FileX y los motores en el equipo de destino. Copia allí tu informe por un
   canal de confianza.
3. Desde la carpeta donde se encuentra la copia, ejecuta las órdenes siguientes con
   FileX instalado o ajusta la ruta del informe si ejecutas desde el repositorio.

```sh
python -m filex motores --json
python -m filex certificar --importar informe.json
python -m filex certificar
```

La importación compara la plataforma y arquitectura, la versión mayor y menor de Python,
la compilación del motor y las huellas del código y del ejecutable o imagen. Valida
el conjunto seleccionado antes de sustituir los perfiles locales de esos motores.
Si solo coincide FFmpeg, usa `certificar --motor ffmpeg --importar informe.json`.
Importar no ejecuta las conversiones. La última orden completa las mediciones que
falten en la instalación de destino.

Si hay diferencias entre los equipos, puedes resolverlo en una sola pasada con
`python -m filex certificar --importar informe.json --completar`. Se conservan
los éxitos locales y se importan los registros compatibles. Los motores disponibles
que falten, sean incompatibles o tengan errores se prueban localmente.

Para comprobar si se repitió trabajo, consulta `evaluadas`, `reutilizadas` y `resumen`
por motor en la salida de `certificar --json`. En `motores.ffmpeg.aristas["mkv>mp4"]`,
por ejemplo, `importada` identifica la procedencia y `fecha` registra el momento de la
prueba. Las siguientes ejecuciones de FileX aplican los resultados compatibles al
planificador. Una arista con `fallo` se descarta y una con `error` conserva la clasificación
de referencia.

**Importa únicamente informes de confianza.** La coincidencia de huellas permite evaluar la
compatibilidad, pero no autentica al autor. Si cambian permisos, controladores, códecs o
configuraciones del sistema, usa `--repetir` en el equipo de destino. Evita subir la caché
o informes locales al repositorio.

### Interpretar los resultados

- Las rutas de origen y destino iguales y las conversiones documentales bloqueadas por
  fallos conocidos quedan excluidas. Comprueba las omisiones antes de usar un total.
- `error` puede indicar que faltó una muestra o se agotó el tiempo. Un `fallo` indica
  que la conversión se ejecutó y fue rechazada. Consulta `motivo` para distinguirlos.
- El código de salida 0 admite avisos y verificaciones parciales. El código 1 indica
  que no había motores seleccionados disponibles, faltaron resultados satisfactorios
  o hubo fallos de ejecución o de archivos. El código 2 indica uso incorrecto o un
  informe inválido o incompatible. Revisa `motores` para identificar motores ausentes
  aunque los disponibles hayan aprobado.
- Una muestra certificada cubre ese motor, formato y configuración. Para comprobar un
  archivo representativo de tu trabajo, ejecútalo también con `convertir`. Con vídeo,
  prueba varias pistas y subtítulos. En documentos, revisa texto, páginas e imágenes.

### Renovar los sondeos de referencia del paquete

Este paso es para quienes mantienen FileX. Para uso normal basta con la
certificación local. En el repositorio, usa Python 3.11, los seis motores,
una carpeta privada vacía en `FILEX_CACHE_DIR` y un informe local nuevo.

```sh
python -m filex certificar --repetir --exportar informe.json
python scripts/renovar_sondeos.py informe.json
python scripts/renovar_sondeos.py informe.json --escribir
python -X utf8 -m unittest pruebas.test_sondeo
```

Antes de usar `--escribir`, revisa los fallos, avisos y exclusiones del informe.
El script comprueba la compatibilidad del entorno y la procedencia local de las
mediciones seleccionadas. Además ejecuta el paso interno EPUB → EPUB de Calibre
con una muestra temporal en cada invocación. La CLI excluye este par por
coincidir los formatos. Solo la orden con `--escribir` reemplaza los cinco JSON
de `filex/sondeo`. Revisa sus 173 entradas y conserva el informe fuera de Git.
Al cambiar la imagen de Docker caducan los 41 sondeos documentales.

### Probar los motores nativos en un contenedor Linux

Con la imagen documental local `filex-c13` ya preparada, esta prueba crea
otra imagen para comprobar ImageMagick, Ghostscript y FFmpeg en Linux.
Desde la raíz del repositorio en PowerShell ejecuta las dos órdenes.

```powershell
docker build --platform linux/amd64 -f docker/Dockerfile.nativos -t filex-native:prueba docker/
docker run --rm --network none --cpus 1 --memory 512m --mount "type=bind,source=$PWD/filex,target=/app/filex,readonly" -w /app -e FILEX_CACHE_DIR=/tmp/cache -e MAGICK_OCL_DEVICE=OFF -e HOME=/tmp --entrypoint python3 filex-native:prueba -B -X utf8 -m filex certificar --repetir --json
```

Para usar otra etiqueta local, añade `--build-arg BASE=filex-c13:etiqueta`
al construir. La instalación de Debian puede actualizar ImageMagick junto
con los complementos. Comprueba que `magick -list format` muestre escritura
para AVIF y lectura para SVG. El contenedor no usa el socket de Docker y
solo certifica los tres motores nativos. La prueba de los seis motores en
un sistema Linux independiente sigue pendiente.

## 4. Elegir una ruta y convertir

Al extraer audio de un vídeo, FileX selecciona la primera pista de audio en el orden
del archivo. Si tienes varias pistas de idioma, comprueba su orden antes de convertir.
La pista marcada como predeterminada puede ser otra.

Si FFmpeg no puede iniciar NVENC, revisa `degradado_motivo` en la decisión
del códec. FileX distingue la ausencia del codificador en la compilación,
la falta de soporte de la tarjeta y los diagnósticos de memoria o del
controlador. Si la sonda falla por memoria o al iniciar el controlador, se
selecciona la alternativa de CPU y se puede reintentar NVENC en el próximo
trabajo. La reserva de memoria de la GPU también puede activar la vía de CPU.

Con AV1 y NVENC, FileX usa 4:2:0 tanto en la prueba inicial como en la
conversión. Admite 8 y 10 bits. En material 4:4:4 se reduce la resolución
de color. La lista de codificadores de FFmpeg no garantiza que el controlador
permita abrirlos. Para comprobar tu equipo desde el repositorio ejecuta
`python -m scripts.medir_nvenc informe.json`. El informe de las cuatro
muestras indica qué codificador se usó, el formato de píxel y los cuadros
decodificados. Un resultado correcto puede corresponder a la CPU.

El planificador da prioridad a conservar el texto y evitar pérdidas antes de
comparar tiempos. Penaliza los pasos por WAV de 16 bits o FLAC cuando pueden
redondear muestras y los PDF intermedios que al renderizar una imagen pueden
perder transparencia o profundidad. Si la ruta elegida conserva alguno de
estos riesgos, el plan lo indica.

El catálogo limita las rutas a cuatro saltos. Los GIF animados que FFmpeg crea desde
vídeo no sirven de paso intermedio hacia PNG o BMP. ImageMagick produciría un archivo
por fotograma. Se puede convertir un GIF de una sola imagen a PNG o BMP.

Para guardar un cuadro concreto de MP4, MKV, MOV, WebM, AVI o GIF, usa
`--fotograma N`. El primero es el 1. El índice cuenta cuadros decodificados
de la primera pista de vídeo, sin contar las carátulas adjuntas. No mide
segundos. Por ejemplo, para ver el plan y extraer el cuadro 24:

```console
filex plan entrada.mp4 captura.png --fotograma 24
filex convertir entrada.mp4 captura.png --fotograma 24
```

FFmpeg genera el PNG directamente. JPG y BMP requieren además ImageMagick.
Para JPG también se admiten `calidad` y `fondo`. En la API o en MCP pasa
`{"fotograma": 24}` en `parametros`. Si el índice excede la duración de la
secuencia, la conversión falla y se conserva la salida anterior. Estos planes
requieren un índice explícito y se miden aparte del catálogo predeterminado.

Para GIF → PDF o TIFF se recompone cada cuadro antes de escribir la página.

**Elegir una página o diapositiva.** Cuando Ghostscript convierte un PDF
a JPG o PNG, FileX guarda una sola imagen. También lo hace al generar un BMP
mediante un PDF. Sin índice, usa la primera página y avisa si hay varias
o si no pudo confirmar que sea una sola. Para conservar todas las páginas,
convierte el PDF a TIFF. Hacia ICO o BMP se prefiere TIFF como intermedio.

Usa `--pagina N` desde 1. En PPTX hacia JPG o PNG, el índice pide una ruta
por PDF aunque LibreOffice pueda generar directamente un PNG. La ruta
directa PPTX → PNG entrega una sola imagen. FileX avisa si la presentación
contiene varias diapositivas, incluidas las ocultas, o si no puede confirmar
el recuento. Con `--pagina N`, el índice corresponde al PDF intermedio,
que puede excluir las diapositivas ocultas.
El catálogo actual admite ODP como destino y carece de ruta de ODP a imagen.

```powershell
filex plan diapositivas.pptx segunda.jpg --pagina 2
filex convertir diapositivas.pptx segunda.jpg --pagina 2
filex convertir informe.pdf portada.png --pagina 1
```

En Python usa el parámetro `pagina`. También se admite en `parametros`
del servicio y de MCP, o en `--params` de la CLI.

```python
fx.convertir("diapositivas.pptx", "segunda.jpg", {"pagina": 2})
fx.convertir("libro.mobi", "pagina.bmp", {"pagina": 2})
```

Si la página no existe o la ruta no rasteriza un PDF con Ghostscript, se
conserva la salida anterior. Elige solo una opción entre `--pagina` y
`--fotograma`. Al convertir imágenes a PDF, `dpi` siempre se interpreta en
puntos por pulgada, aunque el PNG original indique píxeles por centímetro.

Al escribir un ICO, FileX limita cada imagen a 256 × 256 píxeles, conserva
la proporción y avisa si tuvo que reducirla. Las imágenes pequeñas mantienen
su tamaño por defecto. Si pides `ancho` o `alto`, usa enteros de 1 a 256.
Una medida incompatible con la proporción o el límite impide publicar el
archivo. Por ejemplo, una imagen de 320 × 180 se guarda como 256 × 144.

Desde un GIF animado, cada cuadro se recompone y se guarda como una imagen
estática dentro del ICO. Un visor de iconos puede mostrar solo una de ellas.
Se pierden los tiempos de animación. Desde TIFF se cotejan hasta 64 páginas
en orden y se rechaza la salida si no se pudo contar el archivo completo.
La comprobación de dimensiones de un ICO múltiple no acredita el color
ni la transparencia de cada imagen.

Para TXT → PPTX se prefiere ODT cuando está disponible. Los libros AZW3
y MOBI pasan por EPUB antes de crear la presentación. La ruta EPUB → PPTX
requiere Pandoc con Lua en la imagen de Docker. El filtro rechaza imágenes
externas o ausentes. Para crear ODP se convierte después el PPTX con LibreOffice.

FileX guarda el título y el autor en las propiedades del PPTX y añade la
fecha del EPUB a la descripción. Así evita una diapositiva automática de
metadatos y conserva las repeticiones del cuerpo y las portadas gráficas.
Revisa los avisos D9 si una imagen tiene texto alternativo, que Pandoc puede
hacer visible. Si hay varios autores, comprueba también su orden. Si el plan usa
Markdown entre el libro y la presentación, puede perder las imágenes
incrustadas. En documentos sin título o autor, Calibre puede rellenar los
metadatos con el nombre temporal o con `Unknown`.

Coloca un MKV con audio en una carpeta de trabajo. Elige un nombre de salida libre.
Si usas la copia del repositorio, puedes dejar el archivo en una subcarpeta y ajustar
los ejemplos.

```sh
python -m filex destinos mkv
python -m filex plan entrada.mkv salida.mp4
python -m filex --raiz . convertir entrada.mkv salida.mp4
```

`destinos` enumera formatos alcanzables con los motores disponibles. `plan` calcula la
ruta por extensiones y muestra alternativas, sin convertir el archivo. El contenido
determina si esa ruta funciona. Por ejemplo, pedir un MP3 de un vídeo sin audio fallará.

La opción global `--raiz` va antes del subcomando. Puede repetirse para permitir varias
carpetas existentes. Con esa opción, tanto origen como destino deben estar dentro de
las raíces autorizadas. La CLI **sin `--raiz` permite acceder a rutas sin lista blanca**
y muestra un aviso al convertir. El mensaje `ruta no accesible` puede significar que
el archivo no existe o que la ruta está fuera de las raíces permitidas.

```sh
python -m filex --raiz entradas --raiz salidas convertir entradas/foto.png salidas/foto.webp --json
```

Para reproducir el ejemplo de las dos pistas de audio desde el repositorio, descarga
los objetos Git LFS si aún no están disponibles.

```sh
git lfs pull
python -m filex --raiz . convertir corpus/video/patologico_2pistas.mkv ejemplo.mp4 --json
```

## 5. Comprobar la salida

Cada paso verifica la firma del archivo, los flujos, las propiedades, lo pedido y las
escrituras del motor. La comprobación del canal alfa tiene su propia casilla de cobertura.
Consulta [el verificador](filex/verificador.py) y [el contrato](filex/contrato.py) para
conocer los detalles por formato.

| Veredicto | Interpretación | Acción recomendada |
|---|---|---|
| `ok` | Pasaron las comprobaciones aplicables. | Revisa la ruta si necesitas conservar propiedades específicas. |
| `ok_parcial` | Alguna comprobación quedó sin cubrir. | Consulta `cobertura` en cada paso. |
| `aviso` | La conversión terminó y el verificador encontró una incidencia. | Revisa `hallazgos` antes de aceptar el archivo. |
| `fallo` | La operación no se pudo completar o el contrato rechazó el resultado. | Consulta `motivo` y los pasos ejecutados. |

Para automatizar, usa `convertir … --json`. El código de salida 0 admite `ok`,
`ok_parcial` y `aviso`. El código 1 corresponde a una operación rechazada y el 2 a un
problema de uso o entrada. Si necesitas comprobación completa, exige `veredicto == "ok"`
y comprueba `saltos`, `cobertura` y `hallazgos`. Un `aviso` tiene prioridad
sobre `ok_parcial` sin importar el orden de los pasos. Mantén los originales hasta revisar
el resultado.

En EPUB → MOBI, EPUB → AZW3, MOBI → AZW3 y la vuelta de MOBI o AZW3 a EPUB,
FileX coteja texto, título, autores y descripciones de imágenes en el perfil
de Calibre probado. Un cambio de esos campos produce D9. El lector admite
hasta 1.000.000 de bytes por libro, 64 registros PalmDB o 32 entradas de
EPUB con hasta 2.000.000 de bytes expandidos. Un libro cifrado, un índice
no compatible o ilustraciones sin contraste visual pueden dar `ok_parcial`.
Revisa por separado la portada, la tipografía y la maquetación.

## 6. OCR experimental

Desde la raíz de este clon en Windows x64, prepara una sola vez el entorno
privado de RapidOCR con Python 3.11. Usa `-Cuda` para instalar además las
bibliotecas NVIDIA en ese entorno. Omítelo en un equipo solo CPU. La primera
instalación descarga paquetes y modelos. El script verifica los tres pesos.

```powershell
.\scripts\preparar-rapidocr.ps1 -Cuda
.\filex.ps1 --raiz . ocr corpus\pdf\escaneado_d1.pdf lectura.txt --dispositivo auto --json
```

El ejemplo requiere el PDF del corpus descargado con Git LFS y Ghostscript
en el entorno de motores o en PATH. Para una imagen a TXT basta con el motor de OCR.
Usa una ruta de salida nueva en una carpeta existente bajo la raíz permitida.

```powershell
.\filex.ps1 --raiz . ocr foto.jpg foto.txt --dispositivo cpu
.\filex.ps1 --raiz . ocr pagina.png pagina.txt --dispositivo cuda
.\filex.ps1 --raiz . ocr informe.pdf informe.txt --ppp 200 --timeout 120 --json
.\filex.ps1 --raiz . ocr informe.pdf extracto.txt --paginas 2-4 --json
.\filex.ps1 --raiz . ocr mixto.pdf combinado.txt --completar-texto
.\filex.ps1 --raiz . ocr inventario.png tabla.txt --por-filas --dispositivo cpu
.\filex.ps1 --raiz . ocr escaneo.pdf buscable.pdf --motor tesseract --ppp 200
```

- `auto` intenta CUDA con RapidOCR si hay memoria y la tarjeta está libre.
  Si falla la admisión o el proveedor, reinicia el documento en CPU y da el
  motivo. Con `cuda` obligatorio, la operación falla si no se puede usar la GPU.
  Una cancelación o un plazo agotado interrumpen el trabajo.
- El TXT está en UTF-8. El separador entre páginas es `\n\f\n`. El JSON indica
  el dispositivo, el proveedor, el modelo, los tiempos y los caracteres por
  página para la salida TXT. El JSON omite la transcripción. Un aviso de página sin texto
  puede significar que el reconocimiento falló. Incluso con `ok`, revisa cifras,
  tildes y el orden de lectura.
- Para PDF, `--paginas 3` selecciona una sola página y `--paginas 2-4` incluye
  la segunda, la tercera y la cuarta. La numeración comienza en 1. El JSON
  conserva los números originales. Si falta alguna página solicitada no se
  publica la salida. Sin esta opción se procesa el PDF completo.
- El límite de entrada es 256 MiB. Se admiten hasta 100 páginas por operación a 72–400 ppp
  (200 por defecto). Antes de rasterizar un PDF se comprueban los límites de
  50 Mpx por página, 32.768 píxeles por lado y 500 Mpx por selección.
  La capa de texto extraída puede ocupar hasta 16 MiB en total.
  Reserva espacio temporal para el documento completo. El plazo se aplica a
  Ghostscript y a cada lectura de página. La carga del motor tiene su propio plazo.
- En cada página con al menos diez caracteres alfanuméricos de texto nativo se
  conserva esa capa y se avisa del riesgo de que falte texto de una imagen.
  Las páginas con menos texto pasan por OCR y se conservan las líneas nativas
  ausentes de la lectura. Usa `--forzar-ocr` si necesitas releer todas las
  páginas seleccionadas. El TXT pierde la maquetación.
- Para PDF a TXT, `--completar-texto` pasa todas las páginas seleccionadas por OCR
  y antepone las líneas nativas que faltan. Compara líneas completas sin distinguir
  mayúsculas y conserva las repeticiones. Revisa el orden y posibles duplicados si
  el OCR cambió una palabra. Es incompatible con `--forzar-ocr`.
- Para tablas escaneadas, `--por-filas` agrupa las cajas de RapidOCR, PaddleOCR
  o EasyOCR por altura y las lee de izquierda a derecha. Es experimental y avisa.
  Conserva una línea por caja, sin reconstruir celdas vacías. Evítalo en prosa
  a dos columnas. El texto nativo de PDF mantiene el orden de Ghostscript.
- La salida `.pdf` requiere `--motor tesseract`, CPU, los idiomas `spa` y `eng`,
  `pdf.ttf` y Ghostscript. No admite `--perfil-local`. El plazo se aplica al lote
  completo de Tesseract. La salida tiene un máximo de 256 MiB. Ghostscript relee
  cada página antes de publicar y se avisa si no hay texto. Comprueba las cifras
  y la selección en un visor. El PDF de entrada se rasteriza en gris y pierde
  elementos como enlaces, formularios y firmas. Si tiene texto nativo, se exige
  `--forzar-ocr` para reemplazarlo. Conserva siempre el original.
- Con `--perfil-local`, el trabajador debe reconocer un control de Ghostscript
  antes del documento. Se cotejan los pesos, el motor, el dispositivo, las
  versiones y el código del adaptador. El JSON informa de creación o reutilización
  en `perfil_local`. Si todas las páginas se leen de la capa nativa, el campo
  queda a `null`. Los perfiles viven en la subcarpeta `ocr` de la caché.
  El control bloquea conexiones de los sockets de Python del trabajador.
  Las bibliotecas nativas y los programas externos requieren aislamiento aparte.

### Otros motores y entornos de CPU

Instala únicamente los que quieras evaluar. El preparador de Tesseract requiere
Tesseract 5 instalado y añade los idiomas español e inglés al entorno privado.
Los comparadores de Tesseract y EasyOCR usan por defecto `py -3.12`. El de
PaddleOCR usa Python 3.11 x64.

```powershell
.\scripts\preparar-comparadores.ps1 -Motor Ambos
.\scripts\preparar-paddle.ps1
.\filex.ps1 --raiz . ocr pagina.png tesseract.txt --motor tesseract --dispositivo cpu
.\filex.ps1 --raiz . ocr pagina.png easy.txt --motor easyocr --dispositivo cpu
.\filex.ps1 --raiz . ocr pagina.png paddle.txt --motor paddleocr --dispositivo cpu
```

El clon localiza los intérpretes junto al código. Si instalaste FileX como
paquete, indica la ruta al Python del motor con `FILEX_PY_OCR`. Esta variable
tiene prioridad sobre la detección automática para **todos** los motores.
Consulta las [pruebas y los límites medidos](PLAN-OCR-GPU.md) antes de elegir.

### OCR en MCP y en carpetas

Prepara el motor OCR en el equipo que ejecuta FileX. En MCP llama a `ocr`
con rutas permitidas por las raíces de la sesión. Por ejemplo, para una página
escaneada usa estos argumentos con las rutas de tu instalación.

```json
{"entrada":"D:/datos/factura.png","salida":"D:/datos/factura.pdf","motor":"tesseract","dispositivo":"cpu"}
```

Consulta `job` con el `job_id` recibido y `accion` igual a `resultado` o
`cancelar`. El trabajo guarda metadatos y el archivo de salida contiene el
texto. Al cancelar durante una lectura puede tardar hasta que termine esa
lectura. Los trabajos OCR requieren un destino nuevo.

Para procesar una carpeta desde la raíz del clon, crea antes las carpetas
de entrada y salida. Usa el mismo intérprete con el que ejecutas FileX.

```powershell
python -m filex.watcher --raiz . --vigilar .\entrada --salida .\leidos --destino txt --ocr tesseract --json
```

El monitor acepta PNG, JPEG y PDF. Usa `--destino pdf` con Tesseract para
crear PDF buscables. Las opciones exclusivas de PDF en `--params`, como
`{"forzar_ocr":true}`, restringen la entrada a PDF. El monitor omite la
carpeta de salida al recorrer subdirectorios. Para documentos con el mismo
nombre y extensiones distintas usa `--conservar-extension`.

La comprobación del PDF compara los caracteres por página con el registro
de Tesseract. Revisa visualmente el orden de selección y las cifras. Una
página sin palabras se señala con un aviso.

### PaddleOCR y EasyOCR con NVIDIA CUDA

Con los modelos de CPU ya preparados, instala las variantes GPU en entornos
independientes. Se necesitan varios GB de descarga para PyTorch y PaddlePaddle.
En el clon, deja `FILEX_PY_OCR` sin definir para que FileX elija el entorno de
cada combinación. Usa `--dispositivo cuda` explícito para estos dos motores.
Con `auto`, ambos conservan su comportamiento anterior en CPU.

```powershell
.\scripts\preparar-paddle-gpu.ps1
.\scripts\preparar-easy-gpu.ps1
.\filex.ps1 --raiz . ocr informe.pdf paddle-gpu.txt --motor paddleocr --dispositivo cuda --json
.\filex.ps1 --raiz . ocr informe.pdf easy-gpu.txt --motor easyocr --dispositivo cuda --json
```

En el corpus local, RapidOCR dio el menor error medio y PaddleOCR la menor
mediana por página en GPU. El arranque y el contenido afectan el tiempo total.
La [comparación reproducible](PLAN-OCR-GPU.md) permite medirlo en otro equipo.
El [banco sintético](PLAN-OCR-GPU.md#banco-sintético-de-240-páginas) añade
facturas, tablas y páginas en columnas. Mide palabras y cifras por separado.
Los tres motores con cajas de texto intentan reconstruir dos columnas. Para
tablas de dos columnas con frases largas revisa especialmente que cada celda
siga asociada a su fila.
