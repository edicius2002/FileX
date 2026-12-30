# Handoff de migración · 30 de diciembre de 2026

Rama local `nucleo/migracion-base`. R4 a R7 quedaron guardadas en `11738a7`. La fusión `0d6be93` incorpora `main` hasta `1bac256` (#50). **R8 está activa para nuevos procesos MCP de los perfiles generales de Orca y Codex.** Python continúa en producción. Mantener aislado PyO3 y no reiniciar A2.

## R8 · Instalación local de Windows

- [Operación y reversión](operacion.md). El paquete MCP corresponde a `20e96d6`. Se conservó `e29ef5a`. La comprobación con un proceso nuevo confirmó el catálogo y la inspección. Los clientes abiertos requieren reconexión. Los perfiles de proyecto con lanzador propio se conservaron.
- El escritorio de desarrollo selecciona el paquete mediante el lanzador local. Se probó el adaptador instalado y el arranque del intérprete. Faltan el gesto físico de arrastre y la prueba interactiva de la ventana distribuida. No se publicó un instalador ni se cambió la versión del wheel.
- Para mejorar OCR, fijar un conjunto de documentos anotados con autorización, medir errores y abstenciones por modo y separar los tiempos de carga e inferencia. Repetir las tres comprobaciones CUDA pendientes de R7.5. Mantener las propuestas sin aplicar automáticamente y conservar el incidente HTTP de A2 abierto.

## R7.5 · Consolidación local

- [Informe](ronda-75.md) · [Inventario de ramas](ramas-r75.md) · [Observaciones sintéticas](../../bench/migracion/ronda75.json). Se contrastaron 35 ramas locales y 24 remotas. No hay commits pendientes de la punta de `main` comprobada. Conservar aparte el piloto español, la línea de cobertura histórica y la actualización de CI de Dependabot.
- La CLI y MCP admiten `experimental` y `campo_agn`. Los cinco modos completaron lecturas por MCP. En experimental, `auto` usa CPU y `cuda` se solicita expresamente. El escritorio mantiene sus opciones anteriores. No se sustituyó el servidor conectado ni se publicó la rama.
- En esta máquina, la configuración de prueba `.filex-cache/r75/mcp-local.json` usa una copia verificada del paquete fusionado y una raíz limitada a las muestras. Depende de recursos locales fuera de Git. En R8 comprobar la selección de entornos, la falta de modelos y la versión del SDK antes de distribuir. Revalidar cualquier copia de prueba después de modificar el código.

- CUDA quedó verificada en chino R6 y R8. Repetir consenso, manuscrito y AGN en CUDA cuando haya al menos 6.000 MiB libres. Los tres pasaron en CPU y los intentos en GPU terminaron sin salidas parciales.

## R7 · Organización del servicio

- [Informe y reproducción](ronda-7.md) · [Auditoría previa](auditoria-r7.md) · [Comparación L1](../../bench/migracion/ronda7.json). `filex.servicio` conserva la coordinación y las importaciones públicas. `registro_trabajos` conserva el estado y el JSON, `mando_trabajos` gestiona la cancelación entre procesos y `resumenes_conversion` filtra las respuestas. Los contadores de páginas, lotes y grupos comparten una inicialización. Los módulos extraídos no introducen ciclos.
- El wheel se instaló sin red en un entorno limpio antes y después de la separación. Se mantuvieron las seis comprobaciones y la huella del WebP en L1. Usar el entorno de motores con MCP 2.4 para la integración. El Python global de este equipo tiene MCP 1.30, incompatible con el servidor.
- R8 sigue [E1](../superpowers/plans/2026-12-28-migracion-rust-python-typescript.md#e1-probar-cada-modalidad-de-instalación). Ensayar instalación, actualización y reversión aisladas. Comprobar que los trabajos anteriores siguen legibles, los archivos finales intactos y las capacidades anunciadas corresponden al equipo. Mantener separados escritorio, intérprete y motores opcionales. No publicar artefactos.
- Quedan pendientes el gesto de arrastre desde el Explorador y la causa del incidente HTTP de A2. Mantener fuera de producción los experimentos de R4 y R6.

## R6 · OCR y GPU

- [Informe y reproducción](ronda-6.md) · [Datos por observación](../../bench/migracion/ronda6.jsonl). En cinco pares de lotes de cuatro documentos, el trabajador RapidOCR CPU compartido redujo la mediana de 46,67 a 36,40 s. Solo dos pares superaron el 20 % de ahorro. La reutilización entre documentos queda en el banco de pruebas. Mantener en producción la vida del trabajador por documento y el bloqueo de CUDA.
- Diez páginas escaneadas dieron el mismo TXT en CPU y CUDA. Se midieron 63,72 y 15,30 s en una ejecución por dispositivo. El mayor coste fue ONNX Runtime. Mantener la inferencia y las operaciones auxiliares actuales. Las cinco comprobaciones entre escritorio y CLI coincidieron. Se probaron la denegación por memoria insuficiente, el paso automático a CPU y la recuperación con memoria disponible.

## R5 · Escritorio

- [Informe y reproducción](ronda-5.md) · [Windows y OLE](r5-nativo.md) · [Datos por observación](../../bench/migracion/ronda5.csv). Con Python activo, la mediana visible de selección bajó un 28–79 % en lotes de 10, 50 y 100 archivos. En la confirmación de 50, el ahorro en frío fue del 11,9 %.
- El escritorio agrupa hasta 32 inspecciones, conserva la sesión sin cambios de permisos y expande los alias NTFS de la selección nativa. El intervalo de consulta de 150 ms solo afecta al escritorio. En conversiones individuales el p95 desde el cierre hasta la notificación en Chromium bajó de 994 a 144 ms. En Tauri se midieron 119 ms hasta la actualización del DOM.
- Los diálogos y la entrega OLE pasaron con una ruta de 308 caracteres. Falta el gesto completo de ratón desde el Explorador. Se comprobó la recuperación dentro de la sesión, la cancelación de un lote activo y la conservación de resultados. No se distribuyó un instalador.

## R4 · Transparencia y PyO3

- [Informe y reproducción](ronda-4.md) · [Resultados por carga](../../bench/migracion/ronda4.csv) · [Extensión aislada](../../bench/migracion/r4_native/README.md). Dos sesiones por plataforma. Las pruebas conservaron los seis controles y la cobertura parcial al exceder el presupuesto I2.
- En Windows el análisis de alfa representó el 14,3–15,5 % del lote de referencia con un trabajador. Ninguna carga repitió el 20 % de ahorro. En Linux, diez imágenes con dos trabajadores redujeron la mediana un 22,5 % y un 23,7 % en la confirmación de 30 lotes por configuración. El p95 mejoró en ambas sesiones.
- La mejora se limita al plano WebP probado. Antes de proponer una activación, contrastar imágenes diversas, incluidas las que delegan en Python, en el servicio real. Mantener cachés y certificaciones independientes. No se han tocado la huella, el paquete de producción ni los perfiles distribuidos.
- Archivos locales en `.filex-cache/r4/` y extensión Windows en `.filex-cache/r4-native/`. Pasaron 62 pruebas de migración y 108 de regresión dirigida en Windows, y 18 pruebas R4 en Linux. Para la comparación estricta de A1 usar CPython 3.11.18, semilla 0 y `filex-c13:latest` según el [manifiesto](../../bench/migracion/MANIFIESTO.md).

## Decisión

Mantener Python persistente para planificar, convertir, verificar y ejecutar OCR. Continuar con Rust para el host Tauri y TypeScript para la interfaz. Conservar `filex-probe` como experimento. No se activó ningún reemplazo de producción.

- **A1** conserva el contrato de referencia. La [auditoría R1](auditoria-r1.md) reprodujo los descartes de DOCX y PPTX al cambiar la etiqueta de la misma imagen Docker. Falta procedencia por captura para confirmar la causa histórica. Mantener la comparación estricta.
- **A2** terminó las dos sesiones de Windows y Linux con lotes de 1, 100 y 1.000. Las 12 series válidas incluyen 1.440 mediciones, 144 calentamientos y 528.480 conversiones medidas. El híbrido redujo la mediana entre 7,4 y 9,8 % en Linux y la aumentó entre 1,0 y 28,3 % en Windows. Ninguna serie alcanzó el 20 % de ahorro de tiempo. En Linux, el pico de memoria incluye archivos de bloqueo en tmpfs que el prototipo omite. Un control con 8.000 conversiones confirmó el efecto de usar destinos nuevos. R4 midió el cruce para la transparencia de PNG → WebP. Otros formatos requieren su propia evaluación antes de plantear B. D sigue aplazada.
- **C1–C3** integraron el proceso Python, conversión, lotes y OCR. Commits `b45d121`, `c32f08b` y `48bc30f`. Chromium usó selección simulada con un proceso Python real. Tesseract en CPU y RapidOCR en CUDA coincidieron con la CLI en las pruebas documentadas. R1 comprobó los diálogos nativos, el rechazo de sobrescritura y la confirmación de OCR en Tauri. Queda el gesto de arrastre desde el sistema operativo.

## R1 e inicio de R2 · 29 de diciembre

- `f004f81` incorporó el [diagnóstico de lotes HTTP](../../bench/migracion/diagnostico_lote.md). En la segunda sesión de A2, lote de 1.000, turno HTTP 15, faltó `00940.webp` tras dos subtrabajos exitosos. Las 75 filas de ese intento siguen excluidas. En R1 pasaron dos grupos de 10 y otra ejecución de dos grupos de 500 con trazas en publicación, cierre y lectura final. El incidente sigue abierto. Si reaparece, preservar la traza y el directorio de fallo antes de investigar publicación y bloqueos.
- `bdbd8e8` añadió [L0, L1 y la comparación de decisiones](../../bench/migracion/rapido.md). `156ef12` optimizó la planificación en Python. Con 235 aristas ordenadas hubo paridad en los 1.190 pares. Nueve observaciones por versión sitúan la mediana de planificación de diez imágenes en 108,65 y 67,29 ms. El lote completo tuvo mucha variabilidad. No extrapolar el ahorro del planificador a la conversión.
- El cambio en `grafo.py` modifica la huella que usan los certificados locales. No se borraron cachés ni se reutilizaron certificados antiguos. Revalidar los perfiles necesarios con la versión nueva. Para aislar una regresión de este cambio se puede comparar con `bdbd8e8`, que ya incluye los medidores.
- En Windows con Python 3.11.18 pasaron 34 pruebas de migración y 92 de regresión dirigidas, incluidas las seis inicialmente omitidas en el entorno mínimo. Se validaron 12 observaciones guardadas de A1. La ejecución local usó CPU. Los archivos locales de R1 están bajo `.filex-cache/r1/` y `.filex-cache/r1-http/`.

## R2 · Núcleo Python

- `1b87d99` difiere importaciones para la ayuda, la versión y las órdenes que prescinden de OCR. `865f9ee` conserva 64 cierres recuperables en memoria, además de activos, hilos vivos y resultados sin copia fiable. Se recuperaron 320 de 320 resultados en el ensayo sintético. Consultar las mediciones y límites en el [informe R2](ronda-2.md).
- `16f5b7d` midió la reutilización de descriptores en un experimento aislado. Se conservan el verificador y sus sondeos. El análisis de transparencia absorbió cerca del 92 % del tiempo de verificación en la imagen de prueba.
- `c81b8cb` guarda el inventario real de cada caso en `procedencia.json`. Con CPython 3.11.18, semilla 0 y `filex-c13:latest` coincidieron las 12 observaciones de A1. El otro alias reprodujo los descartes distintos en DOCX y PPTX. Mantener la comparación estricta y revisar la etiqueta junto al ID completo. Los archivos locales están en `.filex-cache/r2/`.

## R3 · Lotes y publicación

- `4c7771e` midió la CLI con uno, dos y cuatro trabajadores. En R3, para 50 imágenes PNG pequeñas, las medianas de pared fueron 8,16, 5,24 y 4,08 s. Pasar de uno a cuatro llevó el pico RSS muestreado de 49,0 a 99,6 MiB. El [informe](ronda-3.md) distingue el efecto del paralelismo del cambio de versión.
- `0ceed07` y `c1752d6` comparten la publicación exclusiva en los lotes y detectan pérdidas al cierre. HTTP y MCP habilitan el reparto con `--trabajadores-lote 2` o `4` al arrancar. La CLI conserva `--trabajadores`. El valor inicial sigue siendo uno. Hay un identificador público por lote y se propaga la cancelación a los grupos.
- Se verificaron 300 conversiones HTTP adicionales en doce trabajos de 25 imágenes. Con cuatro trabajadores la mediana de trabajo fue 1,49 s frente a 3,09 s con uno. Hubo paridad en los 10 archivos de MCP y las 12 observaciones A1. El incidente histórico HTTP sigue abierto. Archivos locales en `.filex-cache/r3/`.
- El cambio de `nucleo.py` invalida perfiles locales anteriores. Revalidar los necesarios sin sustituir los cinco sondeos distribuidos. Pasaron 371 pruebas en Windows y 39 en un contenedor Linux, incluidas las de publicación con enlaces duros. Se omitió una prueba de rasterización por falta de una ruta real. El cruce de volúmenes fue simulado.

## Pendientes

- **HTTP.** Continúa sin explicación la pérdida histórica de `00940.webp`. R3 protege la publicación y comprueba identidad, tamaño y fecha al cerrar. No cubre modificaciones posteriores. Conservar las trazas si reaparece.
- **R5.** Completar la [prueba de arrastre con el ratón](r5-nativo.md) en una sesión interactiva de Windows.

## Evidencia y comprobaciones

- [Plan](../superpowers/plans/2026-12-28-migracion-rust-python-typescript.md) · [Decisión](../../bench/migracion/decision.md) · [Protocolo y límites](../../bench/migracion/estudio.md) · [48 filas agregadas](../../bench/migracion/estudio.csv).
- **R3 local.** En `.filex-cache/r3/`, `base.json` y `cand.json` contienen las series de la CLI, `serie-*/traza.jsonl` las HTTP, `referencia/` la captura A1 y `suite311-final.log` la regresión dirigida. La copia `cand/` es la versión medida, anterior a los últimos ajustes de cancelación y persistencia. Retomar desde Git.
- **A2.** Código productivo medido en `48bc30f`. Medidor en `9a40e2a`. Se usó una copia fija. El código de diagnóstico, la exportación CSV y el control de memoria se añadieron después.
- Solo en este equipo, `.filex-cache/a2-48bc30f/` guarda `err.log` del intento fallido, `resume.log`, `resume.err.log`, `mem-fresh.jsonl`, `mem-reuse.jsonl` y `results/` con `config.json`, `summary.json`, `informe.md`, las 12 series y el intento `*.interrupted`. Las rutas locales y los datos brutos quedan fuera de Git.

Desde la raíz, usar Python 3.11+ con `jsonschema` para la validación de contratos. El último comando solo necesita los resultados locales y no vuelve a convertir archivos.

```powershell
git status --short --branch
python -X utf8 -m unittest discover -s pruebas -p "test_migracion*.py" -v
python -X utf8 -m bench.migracion.validar
python -X utf8 ci/integridad.py
python -X utf8 -m bench.migracion.informe_estudio .filex-cache/a2-48bc30f/results
```
