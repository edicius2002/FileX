# Prioridades de FileX

Actualizado el 22/12/2026. La prioridad es poder confiar en una instalación nueva.
La [guía de uso](GUIA-DE-USO.md) explica cómo certificarla y reutilizar los resultados.
El [inventario de investigación](ESTADO-Y-REPARTO.md) conserva las decisiones y las
mediciones históricas.

**OCR experimental.** El comando `ocr` ya permite extraer TXT y comparar
cuatro motores. Tras 720 lecturas de 240 páginas sintéticas con tres motores
CUDA, la prioridad es conservar el orden de lectura en dos columnas y medirlo
con documentos reales independientes. Antes de certificar OCR quedan las pruebas
en una instalación limpia, las mediciones repetidas de memoria y latencia y
los perfiles reutilizables por dispositivo. El
[plan de OCR](PLAN-OCR-GPU.md) registra resultados y próximos pasos.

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
| Verificación | `verificador.py`, `contrato.py`, muestras de formatos | Investigar las cinco parciales de Calibre y los cuatro avisos de FLAC. Añadir una prueba válida y una degradada por propiedad antes de cambiar un veredicto. |
| Documentos y temporales | Docker, `nucleo.py`, `trabajo.py` | Medir N40 con trazas. Coordinar la reconstrucción C51 para conservar la imagen usada como referencia. Vigilar N38 en Windows alojado. |
| Rendimiento | Banco de pruebas y un equipo sin carga concurrente | Medir arranque, conversión, memoria máxima y tamaño de salida. Separar primera ejecución, reutilización y lotes. Comparar con los mismos archivos y comprobar fidelidad antes de aceptar optimizaciones. |
| Integración | CI, guía, historial y publicación | Reunir resultados tras congelar el código. Ejecutar la certificación final fuera de las mediciones de rendimiento y del uso exclusivo de la GPU. |

### Prioridades para ampliar el uso

| Prioridad | Trabajo | Criterio de cierre |
|---|---|---|
| P0 · Seguridad documental | Repetir con sustitución concurrente de enlaces en Linux y Windows la prueba de N40. | Pandoc en Docker real ya recibió el contenido del descriptor validado ante una divergencia inyectada. Falta medir la carrera real. Ver [N39 y su límite](bench/toctou-fd.md). |
| P0 · Fidelidad entre equipos | Repetir la prueba PCM de MP4 → WAV y MP4 → FLAC al cambiar de equipo o compilación. | En Windows local ya se comprobó la primera pista, con y sin certificación. Exigir igualdad de bytes frente a la decodificación directa en cada entorno. |
| P1 · Portabilidad | Repetir la certificación en un segundo equipo físico y con los seis motores en Linux. | En Windows se han probado la instalación aislada del paquete y el rechazo de un informe incompatible. Publicar los resultados por entorno. |
| P1 · Verificación | Ampliar los casos con cobertura incompleta. | Verificar texto y propiedades en MOBI y AZW3 y revisar la profundidad de bits de FLAC. Probar además OpenDML, ICO con múltiples tamaños, documentos complejos y otros árboles de páginas PDF. |
| P1 · Rutas de varios pasos | Ampliar las pruebas de contenido para las rutas encadenadas. | El catálogo y el plan se contrastan para los 1.225 pares posibles. Falta probar todos los recorridos de extremo a extremo y definir cómo elegir un fotograma al extraer una imagen del vídeo. |
| P1 · Compatibilidad de GPU | Distinguir falta de memoria, codificador ausente y error de inicialización en otros equipos. | Probar selección y alternativa por CPU con distintas versiones de FFmpeg y controladores. Informar el motivo real ante un rechazo de la GPU. |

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
| N40 | Mitigada en código | Medir la carrera real al montar una entrada en Docker. |
| C51 | Abierta | Comprobar la recertificación tras reconstruir la imagen y decidir si se distribuye una imagen fija. El [cambio de imagen](bench/contenedor-publicable.md) invalidó 40 sondeos. |
| C28 | Parcial | Revisar la dependencia rota de `msgconvert` y el coste de otra compilación de FFmpeg para los diez codificadores pendientes. Ver [resultados](bench/aristas-escribibles.md). |
| C36 | Parcial | Quedan dos de siete casos de MCP, una repetición con otro modelo y la observación real de `roots/list_changed`. Ver [informe](bench/mcp-cabos-y-techos.md). |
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
