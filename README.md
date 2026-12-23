# FileX

[![integridad](https://github.com/edicius2002/FileX/actions/workflows/integridad.yml/badge.svg?branch=main)](https://github.com/edicius2002/FileX/actions/workflows/integridad.yml)
[![Linux](https://github.com/edicius2002/FileX/actions/workflows/suite.yml/badge.svg?branch=main)](https://github.com/edicius2002/FileX/actions/workflows/suite.yml)
[![Windows](https://github.com/edicius2002/FileX/actions/workflows/windows-tests.yml/badge.svg?branch=main)](https://github.com/edicius2002/FileX/actions/workflows/windows-tests.yml)
[![Licencia MIT](https://img.shields.io/badge/licencia-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)

**FileX convierte archivos en tu equipo y verifica el resultado.** Detecta los motores instalados,
elige una ruta y comprueba cada paso. Por ejemplo, al pasar un MKV a MP4 compara las pistas de
entrada y salida para detectar si se perdió una pista de audio.

**FileX 0.2.0** está orientado al uso local con archivos de
confianza. La cobertura depende de los motores disponibles, sus versiones y el contenido del
archivo. Revisa los [límites conocidos](PENDIENTE.md) antes de automatizar un servicio.

**OCR experimental desde el clon.** El comando `ocr` extrae texto de PNG, JPEG y PDF
escaneados. Admite RapidOCR, PaddleOCR y EasyOCR en CPU o NVIDIA CUDA y Tesseract en CPU.
Consulta la [instalación opcional](GUIA-DE-USO.md#6-ocr-experimental) y la
[comparación de calidad](PLAN-OCR-GPU.md). También puedes solicitarlo por
[MCP y el monitor de carpetas](GUIA-DE-USO.md#ocr-en-mcp-y-en-carpetas).
La certificación cubre las conversiones tradicionales. El OCR se valida por separado.

## Primera conversión

En **Windows x64**, con Miniconda y Docker en ejecución, puedes preparar los motores,
certificar el equipo y guardar un informe reutilizable desde PowerShell.

```powershell
.\preparar-filex.ps1 -Documentos -Exportar dist\filex-certificacion.json
.\filex.ps1 motores
.\filex.ps1 --raiz . convertir entrada.mkv salida.mp4
```

Si PowerShell restringe los scripts, consulta las [opciones de arranque](GUIA-DE-USO.md#opción-con-conda-para-los-motores-nativos).
Sin `-Documentos` no se construye la imagen de Docker. El entorno se guarda en
`.venv-motores`. La [guía](GUIA-DE-USO.md) explica las descargas y la importación de informes.

Necesitas Python 3.11 o superior y al menos un motor. Para este ejemplo usa FFmpeg en el
`PATH` y un archivo propio llamado `entrada.mkv`. Desde la raíz del repositorio puedes ejecutar
la CLI con la biblioteca estándar de Python.

```sh
python -m filex motores
python -m filex certificar --motor ffmpeg
python -m filex destinos mkv
python -m filex plan entrada.mkv salida.mp4
python -m filex --raiz . convertir entrada.mkv salida.mp4
```

La certificación es opcional. Ejecuta conversiones de muestra y reutiliza las mediciones locales
compatibles. Al convertir tus archivos, FileX vuelve a verificar cada salida. En la CLI,
`--raiz .` limita las rutas al directorio actual. Si omites esa opción, la conversión se ejecuta
sin lista blanca de rutas.

| Para trabajar con… | Motor que FileX busca |
|---|---|
| Audio, vídeo y GIF desde vídeo | FFmpeg |
| Imágenes y conversión de imágenes a PDF | ImageMagick 7 |
| Páginas PDF a imágenes | Ghostscript |
| Documentos, presentaciones, hojas de cálculo y libros electrónicos | LibreOffice, Pandoc y Calibre en Docker |

La [guía de uso](GUIA-DE-USO.md) explica la instalación, la certificación en un equipo nuevo,
las rutas permitidas y la salida JSON. También puedes usar el [servidor MCP](filex/mcp.py),
el [monitor de carpetas](filex/watcher.py) o la [API HTTP local](filex/api.py).

## Cómo saber qué funciona

- **`motores --json`** muestra el inventario local. Un motor ausente deja sus rutas fuera del grafo.
- **`certificar`** comprueba conversiones directas de los motores disponibles. Un resultado
  favorable cubre la muestra y los parámetros probados. Las combinaciones de varios pasos,
  las variantes de formato y otros equipos requieren sus propias comprobaciones.
- **`plan`** muestra qué pasos elegiría FileX para esas extensiones. Por ejemplo, extraer
  audio exige que la fuente tenga al menos una pista de audio. Se extrae la primera,
  aunque el vídeo marque otra como predeterminada.
- **`convertir --json`** informa del resultado real, la cobertura y los hallazgos por paso.
  `ok_parcial` indica comprobaciones incompletas y `aviso` señala una incidencia. Ambos pueden
  devolver código de salida 0. Para un proceso estricto, comprueba el campo `veredicto` y
  revisa los pasos individuales.

### Certificación del 22/12/2026

**MEDIDO** con los seis motores en Windows x64, Python 3.11.18, FFmpeg 8.1.2,
ImageMagick 7.1.2-38 Q16-HDRI, Ghostscript 10.08.0 y Docker 29.7.2 con
`filex-c13@3def4d4b4071`. Se generó una muestra por origen y se ejecutó cada arista
aplicable por separado. Puedes repetirlo con `filex certificar --repetir --json`.

| Motor | Completas | Parciales | Avisos | Fallos o errores | Omitidas |
|---|---:|---:|---:|---:|---:|
| FFmpeg | 85 | 0 | 0 | 0 | 0 |
| ImageMagick | 67 | 0 | 0 | 0 | 0 |
| Ghostscript | 3 | 0 | 0 | 0 | 1 |
| LibreOffice | 26 | 0 | 0 | 0 | 2 |
| Pandoc | 32 | 0 | 0 | 0 | 0 |
| Calibre | 10 | 5 | 0 | 0 | 2 |
| **Total** | **223** | **5** | **0** | **0** | **5** |

La tabla corresponde al código posterior a [v0.1.0](https://github.com/edicius2002/FileX/tree/v0.1.0).
En esa versión hubo 167 completas, 53 parciales y siete avisos. Al repetir en una
caché vacía se mantuvieron los 167 resultados completos y se verificaron 56 más.
De las 228 salidas actuales, 223 pasaron todos los controles aplicables a su muestra.

- **EPUB → PPTX** · Los metadatos de la muestra ya quedan en las propiedades
  de la presentación. D9 sigue avisando cuando Pandoc hace visible el texto
  alternativo de una ilustración.
- **Parciales** · Calibre en AZW3 → EPUB, MOBI → EPUB, EPUB → AZW3, EPUB → MOBI
  y MOBI → AZW3. La relectura de control con Calibre conservó texto y cifras.
  Un lector independiente cotejó cinco muestras largas sin cifrar. Falta
  verificar esas propiedades en libros de otros diseños desde el verificador general.
- **FLAC** · M4A, MOV, MP4 y WebM coincidieron con el PCM24 decodificado
  directamente de la primera pista. Los bits declarados para AAC u Opus en el
  contenedor no determinan la precisión de la señal decodificada. A6 sigue
  avisando si aumenta la profundidad declarada entre pistas sin pérdida.

Se omitieron PDF → PDF y EPUB → EPUB, y las tres operaciones bloqueadas por sus
adaptadores (DOCX → TXT y EPUB → PDF en LibreOffice, EPUB → HTML en Calibre).
La certificación cubre conversiones directas con parámetros predeterminados.
Las rutas encadenadas y el OCR experimental tienen pruebas independientes.
Para extraer un cuadro de vídeo o GIF usa, por ejemplo,
`filex convertir entrada.mp4 captura.png --fotograma 24`. La cuenta empieza en 1.

### Cobertura histórica del producto

Una **arista** es una conversión directa con un motor y unos parámetros concretos. El mismo
par de formatos puede aparecer varias veces si lo ofrecen motores distintos.

**MEDIDO** en el inventario de referencia de septiembre de 2026, reconstruido desde los
[adaptadores nativos](filex/motores.py), los [documentales](filex/motor_contenedor.py) y los
[sondeos de esa revisión](https://github.com/edicius2002/FileX/tree/474227b/filex/sondeo).
La etiqueta histórica `real` incluye resultados con avisos o con
verificación parcial. La etiqueta `nominal` identifica una prueba fallida del motor o del
verificador en ese entorno.

| Motor | Declaradas | Reales | Nominales |
|---|---:|---:|---:|
| FFmpeg | 85 | 83 | 2 |
| ImageMagick | 67 | 67 | 0 |
| Ghostscript | 4 | 4 | 0 |
| LibreOffice | 28 | 26 | 2 |
| Pandoc | 31 | 31 | 0 |
| Calibre | 17 | 16 | 1 |
| **Total** | **232** | **227** | **5** |

El total incluye dos entradas de origen y destino iguales, PDF y EPUB, que el núcleo rechaza.
En diciembre se incorporó EPUB → PPTX a las 232 entradas históricas. El paquete
actual incluye [173 sondeos](filex/sondeo/) de cinco motores. Las otras 60 entradas
proceden de las tablas de los adaptadores. El [catálogo experimental](bench/aristas-escribibles.md)
estudia muchas más combinaciones y se mantiene separado del producto.

## Pruebas y evidencia

```sh
python -X utf8 ci/integridad.py
python -X utf8 -m unittest discover -s pruebas -v
```

La primera orden valida la documentación y la trazabilidad. La segunda ejecuta las pruebas
descubiertas en tu instalación. Algunas requieren archivos del corpus (`git lfs pull`),
motores concretos, Docker, GPU o paquetes opcionales. Al publicar un recuento indica
intérprete, entorno, pruebas omitidas y estado de la máquina, como pide
[CONTRIBUTING.md](CONTRIBUTING.md).

La CI descubre todos los módulos en [Linux](.github/workflows/suite.yml) y
[Windows](.github/workflows/windows-tests.yml). Con Python 3.11 también construye e instala
el paquete en un entorno temporal y comprueba la CLI con `python ci/paquete.py`.
El [flujo de GPU](.github/workflows/windows-gpu.yml) requiere activación manual y un equipo
autoalojado. Un resultado verde de la CI solo cubre las pruebas ejecutadas en esos entornos.

## Mapa del repositorio

| Objetivo | Referencia |
|---|---|
| Instalar, certificar y convertir | [Guía de uso](GUIA-DE-USO.md) |
| Revisar prioridades y cambios | [Pendientes](PENDIENTE.md) · [Historial](CHANGELOG.md) |
| Entender cómo funciona | [Plan original](PLAN-ORQUESTADOR.md) · [Grafo](filex/grafo.py) · [Núcleo](filex/nucleo.py) · [Verificador](filex/verificador.py) |
| Contribuir | [Reglas de trabajo](CONTRIBUTING.md) · [Decisiones técnicas y 129 trampas ya pagadas](CLAUDE.md) · [Inventario histórico](ESTADO-Y-REPARTO.md) |
| Revisar la investigación | [Mediciones](BENCHMARKS.md) · [Informes](bench/) · [Análisis del ecosistema](ANALISIS-COMPLETO.md) · [Hipótesis evaluadas](HUECOS.md) |

## Convención de los documentos

**MEDIDO** identifica resultados con evidencia y condiciones de reproducción.
**PENDIENTE** indica qué falta comprobar. Los informes conservan sus fechas, entornos
y correcciones. Para reproducir una medición consulta el informe y el `MANIFIESTO.md` de
sus salidas. Las [excepciones a la regeneración](ci/evidencia-irreproducible.txt) conservan
la evidencia que depende de versiones externas cambiantes.

## Licencia

[MIT](LICENSE). Los motores y proyectos estudiados conservan sus [propias licencias](analysis/00-licencias.md).
