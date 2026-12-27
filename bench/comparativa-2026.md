# FileX frente a 15 proyectos de conversión y OCR

**27 de diciembre de 2026 · Windows x64 y contenedores Linux.** En esta muestra, el argumento más sólido a favor de FileX es detectar cambios concretos en el resultado. Encontró pérdidas de pistas y canales y archivos con extensión incorrecta. También hay límites claros. La transcripción puede cambiar un identificador aunque la ejecución termine con éxito, y varias herramientas conservan mejor el aspecto de un PDF mixto.

[Plan](../docs/superpowers/plans/2026-12-27-comparativa-filex.md) · [83 asignaciones](comparativa-2026/resultados.csv) · [Reproducción](comparativa-2026/MANIFIESTO.md) · [Rutas](comparativa-2026-a.md) · [Interfaces](comparativa-2026-b.md) · [Documentos](comparativa-2026-c.md)

## Qué se llegó a comprobar

**12 de los 15 proyectos externos** entregaron al menos una salida válida en sus casos asignados. El conjunto suma 14 casos distintos repartidos entre 16 proyectos contando FileX. Una asignación se cuenta una vez, aunque haya varias configuraciones y repeticiones. «Válida» significa que el formato se pudo utilizar o que el control se ejecutó. Incluye salidas con pérdidas y casos que necesitaron ajustes.

| Frente | Asignaciones | Válidas | Inválidas | Sin soporte | Bloqueadas | Indeterminadas |
|---|---:|---:|---:|---:|---:|---:|
| FileX | 14 | 14 | 0 | 0 | 0 | 0 |
| A · Rutas | 31 | 13 | 1 | 10 | 7 | 0 |
| B · Interfaces | 25 | 23 | 1 | 0 | 0 | 1 |
| C · Documentos | 13 | 9 | 0 | 0 | 4 | 0 |
| **Total** | **83** | **59** | **2** | **10** | **11** | **1** |

Las dos salidas inválidas fueron el falso AVIF de ConvertX y el fragmento RTF de p2r3. De las diez asignaciones sin soporte, siete corresponden a OmniConvert y tres a convertr. OmniConvert sí convirtió CSV a JSON en un control adicional. Se bloquearon siete pruebas de frogConvert por el paquete, los motores WASM y el arranque REST, y cuatro de Polyglot por incompatibilidades de despliegue. ConvertAgent ofreció llamadas HTTP propias, pero no se confirmó interoperabilidad con un cliente MCP estándar. Los bloqueos no prueban que falte una función.

**Alcance.** Para SnapOtter y Transmute se probaron adaptadores, sin verificar sus aplicaciones completas. p2r3, frogConvert, Gotenberg y Docling se probaron con versiones publicadas distintas del objetivo. En Morphos se identificó la imagen por digest. La columna de revisión del CSV consolidado es la solicitada. Las versiones efectivas y correcciones de instalación figuran en los informes por frente. Las tareas asignadas difieren por producto, por lo que comparar porcentajes globales entre ellos sería engañoso.

## ¿Qué aportó la verificación?

**V1 · Audio.** El MKV de 10,023 s contiene dos pistas AAC distintas. FileX entregó MP4 de 10,008 s con ambas. Cada señal se parece más a su propia fuente que a la otra. La similitud normalizada fue 0,999902 y 0,999997 sobre 441.344 muestras PCM por pista. Hay recodificación. p2r3 también conservó ambas y alcanzó 1,000000 al redondear a seis decimales.

En cambio, las salidas de convertr (6), ConvertAgent (4), ConvertX (3) y los adaptadores de Transmute (3) y SnapOtter (3) contenían una pista. Al pasar los 19 archivos de nuevo por el contrato de FileX, la regla V3 rechazó los 19. Los archivos representan solo cuatro hashes distintos. ConvertAgent y ConvertX produjeron los mismos bytes. ffprobe confirmó los recuentos. Son repeticiones y opciones sobre **un mismo original**, insuficientes para estimar la frecuencia de esta pérdida en otros vídeos.

**I2 · Formato real.** ConvertX con ImageMagick dio por terminadas tres operaciones que entregaron PNG con extensión AVIF. Los ocho primeros bytes fueron `89504e470d0a1a0a`. El verificador rechazó las tres por firma incorrecta, igual que el control renombrado a propósito. Con la misma entrada, FileX produjo un AVIF decodificable de 1920 × 1080 y devolvió `ok_parcial`. Informó la reducción de profundidad y no acreditó el alfa. El resultado depende del adaptador seleccionado.

**A1 · Canales.** FileX y p2r3 conservaron el PCM del WAV mono en FLAC. Las tres conversiones de VERT entregaron dos canales iguales con amplitud menor. El contrato de FileX detectó el cambio en la regla A2. En el registro de revisión aparece también una copia extraída del ZIP. No constituye otro ensayo.

**Límite de la verificación.** En D1 el DOCX tenía un salto de página explícito. convertr por defecto reunió ambas páginas en una con texto e imagen. Su política de calidad conservó dos, como FileX y Gotenberg. Al revisar la salida de una página, el contrato emitió un aviso genérico de árbol PDF. No identificó el salto perdido. Hace falta comparar esa propiedad de la entrada y la salida antes de prometer que se conserva la paginación.

[Revisión de las salidas](comparativa-2026/replay.json) · [Código de verificación](comparativa-2026/replay.py) · [Medición de audio](comparativa-2026/pistas.py). La revisión posterior carece del censo de archivos escritos durante la conversión. Esa limitación explica el `ok_parcial` retrospectivo en controles que obtuvieron `ok` durante la ejecución.

## Rutas, interfaces y pérdidas visibles

- **G1 y G3.** Con Ghostscript, FileX pasó de PPTX a PDF y luego a JPG. Al retirar Ghostscript de PATH en un proceso hijo pasó por PNG. En ambos casos entregó UNO y advirtió que faltaba una diapositiva. Con Ghostscript y `--pagina 2` entregó DOS. Sin Ghostscript el aviso recomienda esa misma opción, que falló en 3/3 intentos por falta del motor. [Pruebas de control](comparativa-2026/controles.json). Gotenberg devolvió en una petición un ZIP con el PDF y los dos JPEG mediante una etapa explícita de renderizado. En p2r3, la primera ruta juntó ambos títulos sin diseño. Al bloquear MuPDF, la ruta alternativa produjo dos JPEG correctos. Una alternativa más larga puede conservar mejor el documento.
- **G2.** FileX eligió EPUB → DOCX con Pandoc y DOCX → RTF con LibreOffice. Se localizaron en orden los dos títulos, el código, el pie y el importe. La imagen quedó incrustada. Esta prueba no cubre la distribución del contenido en un editor.
- **B1.** HTTP y MCP produjeron nueve WebP correctos y rechazaron el PNG truncado. El trabajo quedó en `failed` y el resumen informó nueve aciertos y un fallo, sin señalar el archivo rechazado. Repetir el lote HTTP poniendo el inválido primero y quinto dio el mismo resultado. La salida parcial es útil, pero dificulta reintentar solo los errores. ConvertX mostró el estado por archivo.
- **X1.** En FileX, CLI, HTTP y MCP coincidieron byte a byte para I1. Los PDF de D1 coincidieron en texto y renderizado a 144 ppp. El cliente MCP consultó los trabajos hasta su estado final. El SDK 2.4.0 emitió una advertencia de obsolescencia sobre `roots`.
- **I3.** El PNG de FileX produjo los mismos valores RGB que el JPEG de entrada al decodificar ambos con ImageMagick. FFmpeg encontró 65.576 píxeles distintos de 2.073.600 y una diferencia máxima de 3 niveles. El lector influye en la comparación.

## OCR y PDF buscable

Se utilizó una página D5 con referencia conocida de 610 caracteres. Cada resultado de la tabla se repitió tres veces. Se comparó texto NFC con espacios colapsados. Para PDF se usó el mismo extractor PyMuPDF 1.28.2. Las configuraciones y versiones de Tesseract difieren entre sistemas.

| Tarea | Configuración | Ediciones | Error por carácter | Códigos exactos de tres |
|---|---|---:|---:|---:|
| TXT | FileX con RapidOCR v6 small, CPU, 300 ppp, idioma automático | 7 | 1,15 % | 2 |
| TXT | Docling con Tesseract en español | 8 | 1,31 % | 2 |
| TXT | FileX con Tesseract en español, 300 ppp | 16 | 2,62 % | 2 |
| PDF buscable | FileX con Tesseract en español, 300 ppp | 16 | 2,62 % | 2 |
| PDF buscable | OCRmyPDF en español con sobremuestreo a 300 ppp | 20 | 3,28 % | 1 |
| PDF buscable | OCRmyPDF en español, modo skip sin sobremuestreo | 69 | 11,31 % | 0 |
| PDF buscable | Stirling-PDF en español, skip-text | 76 | 12,46 % | 0 |

**El código 9-Ñ falló en todos estos casos.** RapidOCR entregó 9-N y FileX devolvió `ok`. Docling entregó 9-% y Tesseract con FileX produjo 9-4. El veredicto de ejecución no garantiza una transcripción exacta. En el PDF de FileX se pudo buscar 1893 y no 9-Ñ. La selección manual en un visor queda pendiente.

Para el PDF mixto O3, FileX preservó las seis etiquetas de texto nativo al exportar TXT, intercalando las dos columnas por fila. Para PDF rechazó la entrada con texto nativo hasta indicar `--forzar-ocr`. Al forzar, advirtió la rasterización y el rojo de referencia pasó de RGB (255, 0, 0) a (130, 130, 130). OCRmyPDF y Stirling en modo de omitir texto previo conservaron la representación de color. La elección cambia según se priorice la transcripción o la conservación del documento.

## Rendimiento acotado a I1

Se compararon dos CLI en el mismo contenedor Linux sin red, con tres CPU y 2 GiB. Se copió cada programa al sistema de archivos temporal y se alternó el orden. Cada conversión arrancó un proceso nuevo. Se usaron tres perfiles vacíos y veinte repeticiones con caché reutilizada por herramienta. El reloj incluyó arranque, detección y escritura. Cada salida se decodificó después y conservó los 40.000 valores alfa.

| Programa | Tres arranques en ms | Mediana de 20 en ms | p95 en ms | Pico RSS muestreado | Bytes |
|---|---|---:|---:|---:|---:|
| FileX | 215,73 / 201,00 / 194,05 | 193,13 | 199,46 | 88,73 MiB | 2.496 |
| convertr | 15,94 / 15,53 / 14,25 | 14,21 | 17,14 | 23,59 MiB | 2.380 |

En esta imagen pequeña la mediana de FileX fue **13,6 veces** la de convertr. Los motores, los parámetros internos y el trabajo de verificación pueden diferir. El ensayo no atribuye el coste a una etapa concreta. El p95 es el valor 19 de 20 ordenados. La medición definitiva usa una espera de terminación independiente del muestreo de memoria. El muestreo de procesos cada 5 ms puede omitir picos breves o contar páginas compartidas más de una vez. El contenedor tuvo afinidad a CPU 20–22, sin exclusividad física del host. No se compararon tiempos entre aplicaciones web, servicios persistentes y CLI.

[46 ejecuciones](comparativa-2026/tiempos.csv) · [Método y comandos](comparativa-2026/MANIFIESTO.md)

## Certificación de FileX

Con Python 3.11.18 en Windows y los seis motores, la pasada inicial produjo **226 OK, 5 omisiones y 2 fallos**. Pandoc agotó el límite interno con código 124 en Markdown → PDF y TeX → PDF bajo carga concurrente. En la repetición con límite externo de 210 s, ambas terminaron en 32,40 y 40,95 s. El sistema reutilizó las otras 231 entradas. El balance de la caché quedó en **228 OK, 5 omisiones y 0 fallos**. Cambiaron la carga y el límite, por lo que no se puede aislar una causa única.

Tras la certificación se repitieron las ocho conversiones de I1 a G2. Se mantuvieron las rutas y veredictos. Los hashes cambiaron en I3, D1 y G2 sin cambios en las propiedades medidas. [Detalle por ruta](comparativa-2026/certificacion.csv) · [Resultados y hashes del núcleo](comparativa-2026/filex.json).


## Decisiones para FileX

[Seguimiento de implementación y pruebas sin OCR](comparativa-2026/seguimiento.md). La tabla recoge las propuestas al cierre de la medición original.

| Prioridad propuesta | Evidencia | Cambio que merece una prueba | Criterio de aceptación | Esfuerzo relativo |
|---|---|---|---|---|
| P0 para transcripción sensible | O1 y O2 cambian 9-Ñ en todas las configuraciones ensayadas | Comparar códigos entre lectores en un modo de revisión opcional y presentar el desacuerdo con la página | En D5 advertir sobre el código discrepante, conservar las lecturas literales y medir omisiones y falsos avisos con transcripciones independientes | Medio |
| P1 | O3 pierde color al forzar OCR | Ofrecer un modo que deje intactas las páginas nativas e incorpore texto a los escaneos | Conservar las seis etiquetas una vez, bandas RGB y texto nativo seleccionable, y permitir buscar 1893 en la segunda página | Alto |
| P1 | G3 recomienda una opción inutilizable | Condicionar el aviso a los motores disponibles | Sin Ghostscript explicar el requisito y con Ghostscript exportar DOS al pedir la segunda página | Bajo |
| P1 | B1 exige deducir el fallo por las salidas | Exponer índice y motivo de cada fallo en los resultados de HTTP y MCP, con paginación para lotes grandes | Identificar el PNG truncado en las tres posiciones y permitir reintento sin repetir los nueve éxitos | Bajo |
| P1 | G1 y el renderizado de Gotenberg | Exportar todas las diapositivas como archivos numerados en una operación | Obtener UNO y DOS con títulos y colores en orden y verificar cada archivo | Medio |
| P1 | D1 pierde el salto de página sin diagnóstico preciso | Verificar saltos explícitos cuando sean trazables y declarar cobertura parcial en los demás casos | Detectar la variante de una página sin marcar las dos páginas correctas de D1 | Medio |
| P2 | I1 muestra un coste alto del arranque de la CLI | Separar importación, descubrimiento, conversión y verificación en un perfil de tiempo | Repetir el ensayo con la misma salida y controles, publicar mediana y p95 antes de cambiar la caché | Bajo |

**Mantener como regresiones** el MKV de dos pistas, el falso AVIF, el WAV mono y el cambio de ruta sin Ghostscript. La selección automática de rutas también existe en competidores. El [análisis histórico](../analysis/00-hueco-multisalto.md) queda acotado a su muestra original. Las propuestas anteriores son recomendaciones de ingeniería. El código de producto quedó sin cambios.

## Límites de la ejecución

El estado es **parcial** en rendimiento y cobertura de integración. Se midió latencia emparejada en I1 para dos CLI. Faltan mediciones aisladas equivalentes en los otros proyectos, pruebas en GPU y selección manual del texto buscable. Se conservaron los resúmenes por caso y los intentos detallados disponibles, sin unificar todos los registros crudos en un único formato. Los controles de firma, pista y dígito prueban ejemplos concretos. No se dispone de una muestra independiente suficiente para generalizar tasas de detección, falsos positivos o precisión OCR. Los dos frentes bloqueados requieren otro entorno de despliegue.
