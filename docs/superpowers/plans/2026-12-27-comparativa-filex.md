# Plan de comparación de FileX con 15 proyectos

> Para los agentes que ejecuten el plan, usar `superpowers:subagent-driven-development` o `superpowers:executing-plans` y marcar las tareas completadas.

**Objetivo.** Determinar en qué tareas FileX conserva más información, cuándo detecta pérdidas que otros omiten y qué capacidades externas merece la pena incorporar. Entregar una recomendación basada en casos reproducibles para conversión, automatización y OCR.

**Organización.** Una coordinación R fija los datos y evalúa las salidas. Tres equipos A, B y C trabajan en paralelo con la misma matriz. R reserva turnos exclusivos para rendimiento y coordina la revisión cruzada.

**Herramientas.** Python 3.11+, Git LFS, Docker local, navegador aislado, ffprobe, decodificadores de imágenes y Poppler. Cada proyecto conserva su entorno y dependencias.

**Referencias.** [Alcance de FileX](../../../README.md) · [Prioridades](../../../PENDIENTE.md) · [Reglas de evidencia](../../../CONTRIBUTING.md) · [Matriz de revisiones y tareas](2026-12-27-comparativa-filex.csv).

## Punto de partida

El 27 de diciembre de 2026 se fijaron 16 revisiones de origen en el CSV, incluida FileX. Las 83 asignaciones iniciales de proyecto y caso son preguntas de prueba. El CSV inicial conserva **PENDING** como estado de partida. La [síntesis de la ejecución](../../../bench/comparativa-2026.md) y la [matriz observada](../../../bench/comparativa-2026/resultados.csv) contienen el cierre de las 83 asignaciones, incluidos los bloqueos. Las casillas originales describen el protocolo propuesto. Las revisiones fijan el código fuente. Hay que comprobar aparte las imágenes, binarios, modelos y dependencias utilizados.

El [estudio original del multisalto](../../../analysis/00-hueco-multisalto.md) cubrió siete herramientas. Volver a probarlas y contrastarlas con otros planificadores. Tratar [los ensayos de agosto](../../../bench/competidores.md), la [comparación con Gotenberg](../../../bench/oraculo-y-gotenberg.md) y la [ronda 13](../../../bench/ronda-13.md) como antecedentes. No sumar sus resultados a la medición nueva.

## Reglas comunes

- Usar muestras locales de confianza, desechables y sin datos personales. Instalar desde fuentes oficiales en entornos aislados, sin credenciales personales ni montajes del directorio de usuario. Publicar servicios en localhost. Preparar modelos antes de bloquear las salidas de red para la prueba local.
- Congelar primero los casos, los criterios de éxito y los hashes. Dar a cada herramienta los mismos bytes. Medir por separado valores predeterminados y configuraciones equivalentes. Registrar si los motores o parámetros difieren.
- Cada equipo escribe en su propia carpeta externa `<corrida>/<frente>/<proyecto>/<caso>/<intento>/`. Usar salidas nuevas, perfiles y cachés separados. R es el único que consolida. Evitar cambios de producto durante la comparación.
- **PENDING** cubre hipótesis, documentación y pruebas pendientes. **MEASURED** exige muestra, entorno, comando reproducible y resultado. Una instalación fallida puede quedar medida mientras su fidelidad sigue pendiente.

## Riesgos que debe cubrir la revisión

1. Un archivo con la extensión correcta contiene otro formato. I2 valida firma y decodificación.
2. El motor informa éxito tras descartar contenido. V1 y G1 comparan pistas y páginas con la fuente.
3. Hay ruta anunciada y falta una dependencia. G3 contrasta catálogo, plan y ejecución.
4. Un lote termina sin indicar qué elemento falló. B1 comprueba cada salida y su identidad.
5. El PDF parece correcto y cambia cifras o texto seleccionable. O1–O3 comprueban texto y representación visual por separado.

## Reparto y dependencias

| Ola | A · Rutas y formatos | B · Interfaces y lotes | C · Documentos y preservación |
|---|---|---|---|
| 0 | Revisar adaptadores y versiones | Preparar interfaces locales | Congelar referencias de texto e imágenes |
| 1 · Piloto | convertr | ConvertAgent | Gotenberg |
| 2 | p2r3/convert | ConvertX | Docling |
| 3 | frogConvert | VERT | OCRmyPDF |
| 4 | OmniConvert | SnapOtter | Stirling-PDF |
| 5 | Morphos | Transmute | NCSA Polyglot |

R prepara FileX durante la ola 0. La ola 1 empieza al cerrar el corpus. R revisa un resultado de cada equipo antes de ampliar la prueba. Tras el piloto, cada columna avanza independientemente. Un bloqueo se documenta y se continúa con el siguiente proyecto. La revisión final intercambia muestras entre A → B → C → A. No contar frogConvert y p2r3 como dos familias independientes al interpretar tendencias.

### Tarea 0 · R y equipos, preparar la referencia

- [ ] Crear `<corrida>/entorno.json` y `<corrida>/entradas.csv`. Guardar sistema operativo, CPU, RAM, GPU, límites de Docker, carga, versiones, hash y tamaño de cada entrada. Comprobar los objetos LFS y abrir las muestras antes del reparto.
- [ ] Usar el entorno con los seis motores. En este worktree comprobar especialmente ImageMagick y Ghostscript. Ejecutar desde la raíz con el intérprete seleccionado y una caché de prueba independiente.

```powershell
git rev-parse HEAD
git lfs ls-files
python -B -X utf8 -m filex motores --json
python -B -X utf8 scripts/matriz_rutas.py
python -B -X utf8 scripts/matriz_rutas.py --instalacion
python -B -X utf8 -m filex plan corpus/video/patologico_2pistas.mkv muestra.mp4
```

- [ ] Ejecutar los casos asignados a FileX, guardar los planes y veredictos. Después ejecutar `python -B -X utf8 -m filex certificar --repetir --json` en esa caché y repetir la planificación y los casos afectados. Separar coste de certificación, reutilización y conversión.
- [ ] Probar primero los evaluadores con una copia intacta y controles alterados deliberadamente en el directorio externo. Renombrar un PNG a AVIF, eliminar una pista de una copia del vídeo y cambiar un dígito de la transcripción. El evaluador debe distinguir los tres cambios sin marcar los controles intactos. Excluir estos controles de las tasas de rendimiento y calidad de los productos.

### Tarea 1 · Fijar los 14 casos

Las rutas de entrada son relativas a [corpus](../../../corpus/). R genera una sola vez los documentos indicados, conserva la receta y verifica el original antes de distribuirlo. Si falta soporte, registrar el alcance real. Una alternativa manual va en otra fila.

| ID | Entrada y objetivo | Comprobación independiente |
|---|---|---|
| I1 | `imagen/alpha.png` → WebP | Dimensiones y mapa alfa decodificado, incluidos píxeles parcialmente transparentes cuando existan. |
| I2 | `imagen/tipico.png` → AVIF | Tipo real del contenedor, decodificación completa, dimensiones y comparación visual. |
| I3 | `imagen/tipico.jpg` → PNG | Firma, dimensiones, orientación y diferencias de píxeles con decodificador común. |
| V1 | `video/patologico_2pistas.mkv` → MP4 | Con ffprobe contar y comparar pistas, códecs, duración e idioma. Decodificar ambas pistas y comprobar si se conserva cada una. Anotar cualquier descarte y aviso. |
| A1 | `audio/trivial.wav` → FLAC | Comparar PCM decodificado con el mismo formato de muestra, frecuencia, canales y longitud. |
| D1 | DOCX sintético de dos páginas → PDF | Crear con salto explícito, tabla de cifras, «9-Ñ» e imagen. Revisar ambas páginas, texto seleccionable, cifras, recortes e imagen. |
| G1 | PPTX de dos diapositivas → JPG | Generar con títulos UNO y DOS y colores distintos. Registrar ruta, número de imágenes, páginas representadas y aviso si solo se entrega una. Evaluar aparte selección explícita. |
| G2 | EPUB de dos capítulos → RTF | Preparar títulos únicos, acentos y un pie de imagen. Medir orden y texto recuperable, saltos automáticos y pérdidas intermedias observables. |
| G3 | Repetir G1 o G2 con un motor fuera del entorno de prueba | Elegir una ruta disponible. Reiniciar en una copia del entorno sin ese motor. Registrar ruta alternativa, rechazo temprano o fallo tardío. Si no se puede variar el motor, documentarlo. |
| B1 | Diez PNG → WebP, nueve copias válidas de I1 con nombres distintos y una truncada a 16 bytes | Verificar correspondencia, nueve éxitos posibles, rechazo explícito del inválido y ausencia de salidas engañosas. Separar lote nativo de bucle externo. |
| O1 | `pdf/escaneado_d5.pdf` → TXT | Comparar con la última línea de `pdf/REFERENCIA-d5.txt`. Medir distancia de edición por carácter, cifras y códigos exactos. Normalizar NFC y espacios, mantener puntuación, acentos y mayúsculas. |
| O2 | El mismo escaneo → PDF buscable | Extraer con pdftotext, comprobar búsqueda y selección manual de «9-Ñ» y cifras. Comparar el renderizado antes y después a 144 ppp. |
| O3 | PDF mixto de dos páginas con texto nativo de color y un escaneo D5 | Crear una página con texto vectorial, dos columnas numeradas y bandas RGB. Añadir la primera página de D5. Comparar TXT con TXT y PDF con PDF, orden, duplicados, texto nativo y color por página. |
| X1 | Repetir I1 y D1 en cada interfaz compatible | Comparar salida semántica, errores y avisos por CLI, HTTP y MCP. En MCP descubrir herramientas y esperar la terminación del trabajo. |

### Tarea 2 · Ejecutar el piloto y ampliar por frente

Cada proyecto empieza con una conversión sencilla de la matriz, por ejemplo I1, D1 u O1. Si una interfaz o sintaxis difiere en la revisión fijada, conservar su ayuda y adaptar el comando antes de calificar el resultado. En el piloto R debe poder reproducir cada resultado con el comando registrado y los mismos archivos.

**A · Rutas y formatos**

- [ ] [convertr](https://github.com/Mark1708/convertr/blob/main/docs/api.md). Exportar `convertr doctor` y `convertr formats --dot`. Consultar `/api/v1/routes` y contrastar la ruta por defecto, calidad, exclusión de pérdidas y límite de un salto. Verificar si la política mejora el resultado final.
- [ ] [p2r3](https://github.com/p2r3/convert/blob/master/src/TraversionGraph.ts) y [frogConvert](https://github.com/ogfrench/frogConvert/blob/master/docs/INTEGRATIONS.md). Usar navegador local para el primero y `/formats`, `/path`, `/convert` para el segundo. Verificar cargas de motores, ruta y advertencias. Separar navegador, API y MCP.
- [ ] [OmniConvert](https://github.com/kegouro/Omniconvert/blob/main/src/omni_convert/core/pipeline.py). Comparar `omniconvert formats`, `omniconvert path` y `omniconvert convert`. Confirmar el algoritmo en código y contrastar una ruta automática con una elegida mediante `--via`.
- [ ] [Morphos](https://github.com/danvergara/morphos). Probar la API multipart con `targetFormat` y `uploadFile`. Medir qué se gana en despliegue con soporte centrado en imágenes.

**B · Interfaces y lotes**

- [ ] [ConvertAgent](https://github.com/vid-factory/convertagent). Descubrir `/health`, `/v1/formats` y herramientas MCP. Ejecutar por CLI, `/v1/convert` y MCP. En FileX observar `/convertir` y `/trabajos/{id}`. Distinguir aceptación de una solicitud y entrega válida.
- [ ] [ConvertX](https://github.com/C4illin/ConvertX) y [VERT](https://github.com/VERT-sh/VERT/blob/main/docs/DOCKER.md). Automatizar la descarga con un navegador aislado. Compilar VERT con `PUB_DISABLE_ALL_EXTERNAL_REQUESTS=true` y registrar las peticiones. Separar cualquier ejecución con servidor auxiliar.
- [ ] [SnapOtter](https://github.com/snapotter-hq/SnapOtter) y [Transmute](https://github.com/transmute-app/transmute). Usar instalaciones locales nuevas. Repetir I2 y V1 sin presuponer que persisten las pérdidas de versiones previas. Comprobar B1 por elemento y registrar trabajo manual.

**C · Documentos y preservación**

- [ ] [Gotenberg](https://gotenberg.dev/docs/libreoffice/convert). Enviar D1 mediante `curl.exe -fS -F files=@tabla.docx http://127.0.0.1:3104/forms/libreoffice/convert -o tabla.pdf`. En G1 evaluar PPTX → PDF como paso intermedio. Solo comparar el resultado final si se entrega JPG.
- [ ] [Docling](https://docling-project.github.io/docling/reference/cli/). Exportar texto en CPU con Tesseract y español cuando sea compatible. Repetir O3 sin OCR para aislar la extracción nativa. Analizar estructura JSON o Markdown como capacidad adicional.
- [ ] [OCRmyPDF](https://ocrmypdf.readthedocs.io/en/stable/cookbook.html) y [Stirling-PDF](https://github.com/Stirling-Tools/Stirling-PDF). Probar modo predeterminado y conservación del texto existente. Usar `ocrmypdf --mode skip -l spa --output-type pdf --optimize 0 entrada.pdf salida.pdf` si está disponible. Extraer del PDF completo para incluir páginas omitidas por el OCR. En FileX usar `python -m filex --raiz . ocr entrada.pdf salida.pdf --motor tesseract --idioma es --ppp 300 --json`, cambiando la salida a TXT para O1. Registrar la rasterización en grises.
- [ ] [NCSA Polyglot](https://github.com/ncsa/Polyglot). Revisar primero dependencias y motores de su versión de 2018. Si arranca, intentar una ruta directa y una encadenada y repetir en entorno limpio. Si queda bloqueado, separar el [antecedente de diseño](https://ssa.ncsa.illinois.edu/isda/software/polyglot/) de la comparación experimental.

### Tarea 3 · R, medir el valor añadido

- [ ] Consolidar un registro por intento en `<corrida>/resultados.csv`. Usar la siguiente cabecera y un directorio de evidencia por fila con comando, configuración, logs sin secretos, salida, observaciones y motivo de cualquier exclusión.

```csv
id,proyecto,revision,caso,interfaz,modo,intento,entrada_sha256,entorno,plan,ruta_real,estado,veredicto_nativo,aviso,perdida,criterio,salida_sha256,ms,ram_mib,vram_mib,evidencia
```

- [ ] Distinguir `válida`, `inválida`, `fallo`, `sin_soporte`, `bloqueada` e `indeterminada`. Una salida válida puede tener pérdidas. Marcar por separado pérdida observada, aviso específico, aviso genérico o ausencia de aviso. Si la ruta o un dato son invisibles, registrar `desconocido`.
- [ ] Publicar por pareja de programas y caso los recuentos con denominadores. Cobertura = tareas soportadas sobre asignadas, indicando las pendientes. Fiabilidad = entregas válidas sobre ejecuciones iniciadas. Pérdida silenciosa = entregas con pérdida comprobada y sin advertencia sobre entregas evaluables. Calcular también pérdidas advertidas y falsos avisos en controles intactos. Informar por separado avisos genéricos. Una comparación sin casos comunes queda sin estimación.
- [ ] Comparar tareas equivalentes, con la misma entrada y configuración. En OCR publicar errores por carácter, cifras correctas sobre totales y orden exacto por página. Mantener fuera de la clasificación general capacidades exclusivas, por ejemplo edición de PDF, fórmulas y perfiles chinos. Para chino histórico exigir transcripciones independientes antes de afirmar precisión.
- [ ] Para cada par con una tarea equivalente y válida, reservar una ventana aislada. Alternar el orden FileX/otro, realizar tres arranques en frío y 20 repeticiones en caliente por herramienta y caso seleccionado. Separar instalación, inicio, tiempo hasta archivo utilizable, mediana, p95, tamaño y memoria máxima del árbol de procesos. Misma cuota y tipo de entorno. Si no son equiparables, publicar por separado. Una sola tarea GPU a la vez.
- [ ] Repetir discrepancias dos veces desde salidas vacías. El equipo revisor reproduce al menos un éxito y cada pérdida silenciosa que pueda cambiar una prioridad. Si no se reproduce, marcar incertidumbre. Un solo archivo demuestra un caso, no una tasa generalizable.

### Tarea 4 · Entregar decisiones verificables

- [ ] Cada equipo redacta un informe en `bench/comparativa-2026-{a,b,c}.md` con revisiones, casos, costes de instalación, bloqueos, evidencia y pasos de reproducción. Registrar los tres informes y la síntesis en [el inventario](../../../ESTADO-Y-REPARTO.md) cuando existan. Mantener binarios fuera de Git y documentar regeneración en `MANIFIESTO.md`.
- [ ] R consolida `bench/comparativa-2026.md`. Para cada diferencia incluir beneficio para el usuario, pérdida o coste observado, alternativa, esfuerzo estimado y prueba de aceptación. Priorizar una pérdida silenciosa reproducible en FileX como P0, una carencia funcional demostrada como P1 y mejoras de coste o ergonomía como P2. Registrar también ventajas del competidor y empates.
- [ ] Actualizar el alcance del estudio de multisalto con enlaces a las revisiones y ejemplos reproducidos. Mantener visibles los resultados anteriores y sus fechas. Ejecutar `python -X utf8 ci/integridad.py` y revisar los cambios con `git diff --check`.

**Cierre.** Conciliar las 83 asignaciones con resultados o exclusiones justificadas y un estado por proyecto. Separar el número de herramientas ejecutadas del de herramientas estudiadas. Toda afirmación de ventaja debe citar evidencia reproducible de los dos lados. Si persisten bloqueos, entregar un informe parcial con la condición concreta para reabrir cada caso.
