# Handoff de migración · 29 de diciembre de 2026

Rama local `nucleo/migracion-base`. A2 y las comprobaciones de R1 terminaron. No hay que reiniciar la campaña larga. No se publicó la rama.

## Decisión

Mantener Python persistente para planificar, convertir, verificar y ejecutar OCR. Continuar con Rust para el host Tauri y TypeScript para la interfaz. Conservar `filex-probe` como experimento. No se activó ningún reemplazo de producción.

- **A1** conserva el contrato de referencia. La [auditoría R1](auditoria-r1.md) reprodujo los descartes de DOCX y PPTX al cambiar la etiqueta de la misma imagen Docker. Falta procedencia por captura para confirmar la causa histórica. Mantener la comparación estricta.
- **A2** terminó las dos sesiones de Windows y Linux con lotes de 1, 100 y 1.000. Las 12 series válidas incluyen 1.440 mediciones, 144 calentamientos y 528.480 conversiones medidas. El híbrido redujo la mediana entre 7,4 y 9,8 % en Linux y la aumentó entre 1,0 y 28,3 % en Windows. Ninguna serie alcanzó el 20 % de ahorro de tiempo. En Linux, el pico de memoria incluye archivos de bloqueo en tmpfs que el prototipo omite. Un control con 8.000 conversiones confirmó el efecto de usar destinos nuevos. Falta medir lectura, copias y cruce PyO3 por formato antes de plantear B. D sigue aplazada.
- **C1–C3** integraron el proceso Python, conversión, lotes y OCR. Commits `b45d121`, `c32f08b` y `48bc30f`. Chromium usó selección simulada con un proceso Python real. Tesseract en CPU y RapidOCR en CUDA coincidieron con la CLI en las pruebas documentadas. R1 comprobó los diálogos nativos, el rechazo de sobrescritura y la confirmación de OCR en Tauri. Queda el gesto de arrastre desde el sistema operativo.

## R1 e inicio de R2 · 29 de diciembre

- `f004f81` incorporó el [diagnóstico de lotes HTTP](../../bench/migracion/diagnostico_lote.md). En la segunda sesión de A2, lote de 1.000, turno HTTP 15, faltó `00940.webp` tras dos subtrabajos exitosos. Las 75 filas de ese intento siguen excluidas. En R1 pasaron dos grupos de 10 y otra ejecución de dos grupos de 500 con trazas en publicación, cierre y lectura final. El incidente sigue abierto. Si reaparece, preservar la traza y el directorio de fallo antes de investigar publicación y bloqueos.
- `bdbd8e8` añadió [L0, L1 y la comparación de decisiones](../../bench/migracion/rapido.md). `156ef12` optimizó la planificación en Python. Con 235 aristas ordenadas hubo paridad en los 1.190 pares. Nueve observaciones por versión sitúan la mediana de planificación de diez imágenes en 108,65 y 67,29 ms. El lote completo tuvo mucha variabilidad. No extrapolar el ahorro del planificador a la conversión.
- El cambio en `grafo.py` modifica la huella que usan los certificados locales. No se borraron cachés ni se reutilizaron certificados antiguos. Revalidar los perfiles necesarios con la versión nueva. Para aislar una regresión de este cambio se puede comparar con `bdbd8e8`, que ya incluye los medidores.
- En Windows con Python 3.11.18 pasaron 34 pruebas de migración y 92 de regresión dirigidas, incluidas las seis inicialmente omitidas en el entorno mínimo. Se validaron 12 observaciones guardadas de A1. La ejecución local usó CPU. Los archivos locales de R1 están bajo `.filex-cache/r1/` y `.filex-cache/r1-http/`.

## Primero al retomar

1. **R2.** Medir por separado las tres aperturas de lectura observadas por archivo en el verificador para PNG y WebP. Evaluar una lectura compartida dentro de una sola operación, con pruebas de mutación y truncamiento, sin perder controles. Revisar la huella del contrato antes de cambiar la verificación.
2. Guardar el identificador y la etiqueta del motor, el orden del inventario y la procedencia de los perfiles junto a cada captura. Evaluar los empates con semillas distintas. No ordenar el inventario de producción sin revisar cambios de ruta.
3. Probar el arrastre desde el Explorador a Tauri y medir la espera entre el fin del trabajo y su notificación. Seguir la [guía de escritorio](escritorio.md). Las optimizaciones de paralelismo y PyO3 tienen entregas propias.

## Evidencia y comprobaciones

- [Plan](../superpowers/plans/2026-12-28-migracion-rust-python-typescript.md) · [Decisión](../../bench/migracion/decision.md) · [Protocolo y límites](../../bench/migracion/estudio.md) · [48 filas agregadas](../../bench/migracion/estudio.csv).
- Código productivo medido en `48bc30f`. Medidor en `9a40e2a`. Se usó una copia fija. El código de diagnóstico, la exportación CSV y el control de memoria se añadieron después.
- Solo en este equipo, `.filex-cache/a2-48bc30f/` guarda `err.log` del intento fallido, `resume.log`, `resume.err.log`, `mem-fresh.jsonl`, `mem-reuse.jsonl` y `results/` con `config.json`, `summary.json`, `informe.md`, las 12 series y el intento `*.interrupted`. Las rutas locales y los datos brutos quedan fuera de Git.

Desde la raíz, usar Python 3.11+ con `jsonschema` para la validación de contratos. El último comando solo necesita los resultados locales y no vuelve a convertir archivos.

```powershell
git status --short --branch
python -X utf8 -m unittest discover -s pruebas -p "test_migracion*.py" -v
python -X utf8 -m bench.migracion.validar
python -X utf8 ci/integridad.py
python -X utf8 -m bench.migracion.informe_estudio .filex-cache/a2-48bc30f/results
```
