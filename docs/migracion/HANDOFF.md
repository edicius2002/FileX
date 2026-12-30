# Handoff de migración · 29 de diciembre de 2026

Rama local `nucleo/migracion-base`. El estudio terminó y los procesos de medición y seguimiento se cerraron. No hay que reiniciar la campaña. No se publicó la rama.

## Decisión

Mantener Python persistente para planificar, convertir, verificar y ejecutar OCR. Continuar con Rust para el host Tauri y TypeScript para la interfaz. Conservar `filex-probe` como experimento. No se activó ningún reemplazo de producción.

- **A1** conserva el contrato de referencia. Queda abierta una diferencia histórica en las alternativas descartadas de DOCX y PPTX a PDF. Mantener la comparación estricta.
- **A2** terminó las dos sesiones de Windows y Linux con lotes de 1, 100 y 1.000. Las 12 series válidas incluyen 1.440 mediciones, 144 calentamientos y 528.480 conversiones medidas. El híbrido redujo la mediana entre 7,4 y 9,8 % en Linux y la aumentó entre 1,0 y 28,3 % en Windows. Ninguna serie alcanzó el 20 % de ahorro de tiempo. En Linux, el pico de memoria incluye archivos de bloqueo en tmpfs que el prototipo omite. Un control con 8.000 conversiones confirmó el efecto de usar destinos nuevos. Falta medir lectura, copias y cruce PyO3 por formato antes de plantear B. D sigue aplazada.
- **C1–C3** integraron el proceso Python, conversión, lotes y OCR. Commits `b45d121`, `c32f08b` y `48bc30f`. Chromium usó selección simulada con un proceso Python real. Tesseract en CPU y RapidOCR en CUDA coincidieron con la CLI en las pruebas documentadas. Falta comprobar los diálogos y el arrastre nativos.

## Primero al retomar

1. **Investigar la salida ausente en Windows.** En la segunda sesión, lote de 1.000, turno HTTP 15 (índice desde cero), los dos subtrabajos comunicaron éxito y la lectura posterior no encontró `00940.webp`. Se excluyeron las 75 filas previas del intento y se repitió la serie completa con éxito. La causa sigue abierta. El nuevo diagnóstico de respuesta vacía solo aclara qué trabajador falló.
2. Reproducir de forma acotada con el mismo PNG y dos subtrabajos HTTP de 500. Registrar identificadores, nombres esperados, recuentos y existencia al publicar, al cerrar cada subtrabajo y al verificar el lote. Conservar el directorio temporal únicamente si falla la reproducción. Revisar `bench/migracion/latencia.py` (`grupos_http`, `enviar`, `serie`), `filex/servicio.py` (`Servicio.batch`) y `filex/nucleo.py` (`_publicar_archivo`). Mantener la verificación de bytes y recuentos. Evitar atribuir el incidente a una causa sin evidencia.
3. Probar en la ventana Tauri la selección, el arrastre, el rechazo de un destino existente y la confirmación antes de rasterizar. Seguir la [guía del escritorio](escritorio.md). Preparar después la instalación del escritorio con un intérprete Python seleccionado y validado.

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
