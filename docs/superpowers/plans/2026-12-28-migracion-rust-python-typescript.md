# FileX · Plan de implementación de la migración a Rust, Python y TypeScript

> **Para quien ejecute el plan** — Usar `superpowers:executing-plans` para avanzar por tareas o `superpowers:subagent-driven-development` si se autoriza la delegación. Marcar una casilla solo al guardar evidencia del resultado.

**Objetivo** — Distribuir una aplicación de escritorio local con TypeScript y Tauri, trasladar a Rust las operaciones del núcleo que aporten una ventaja demostrable y mantener el OCR y la investigación en Python.

**Arquitectura** — Primero se conserva el proceso Python que ya atiende conversiones. Rust entra como biblioteca opcional y como anfitrión de escritorio. Una CLI nativa y el traslado de la gestión de procesos quedan sujetos a mediciones y pruebas de equivalencia. Cada operación tiene un único responsable de escribir la salida.

**Tecnologías propuestas** — Python 3.11+, Rust estable con Cargo, PyO3 y maturin para la extensión opcional, TypeScript estricto, Tauri 2, Vite y Vitest para escritorio. Fijar versiones compatibles y archivos de bloqueo en el primer cambio que use cada herramienta.

**Especificación y base** — Este documento contiene el diseño propuesto. El comportamiento de referencia está en la [guía de uso de main](https://github.com/edicius2002/FileX/blob/8da791182e01e1f9345c91885616a33e35b7deae/GUIA-DE-USO.md) y en sus pruebas. Corte del 28 de diciembre de 2026, `main` en `8da7911`, versión `0.3.0rc4`. La [preparación del repositorio](../../migracion/README.md) cubre el entorno de desarrollo. La referencia A1 se registró sin cambios en el paquete de producción.

## Decisión de inversión

Empezar con **dos semanas de evaluación**, sin comprometer el resto del presupuesto. Al final se decide por separado si conviene distribuir una extensión Rust, construir la interfaz gráfica o financiar el núcleo nativo. Si Python persistente satisface la carga real, conservarlo para esa carga.

| Entrega | Resultado utilizable | Depende de | Esfuerzo orientativo |
|---|---|---|---:|
| A. Referencia y prototipo | Comparación reproducible y decisión técnica | Base limpia | 2 semanas |
| B. Biblioteca Rust opcional | Inspección PNG, JPEG y WebP desde Python | A y beneficio medido | 3–6 semanas |
| C. Escritorio | Instalador de prueba, conversión, lotes y OCR | Contratos de A, independiente de B | 4–8 semanas |
| D. Núcleo nativo por etapas | Planificación, verificación y CLI con paridad comprobada | A y B, aprobación por módulo | 14–28 semanas |
| E. Distribución estable | Paquetes, actualización y reversión ensayadas | Entregas que se vayan a publicar | 2–4 semanas |

Estimaciones para una persona a tiempo completo con experiencia en los tres lenguajes. El recorrido completo suma **25–48 semanas** si se ejecuta en serie. Reestimar tras A y antes de D. Fuera del alcance inicial quedan traducir el laboratorio de benchmarks, reentrenar modelos, reemplazar los seis motores y publicar una nueva versión.

## Restricciones globales

- Trabajar durante la implementación en una rama limpia creada desde el `main` elegido. La carpeta principal contiene un piloto con cambios locales. Conservarlo, junto con la rama de español histórico y los lanzadores MCP instalados. Si cambia el commit base, repetir la referencia.
- Conservar la instalación Python sin dependencias obligatorias adicionales. Los usuarios de CLI y MCP deben poder operar sin instalar Node, Rust, Tauri ni la extensión. Mantener `python -m filex`, `filex` y `filex.ps1`.
- Mantener los nombres, argumentos, respuestas, códigos de salida y avisos de CLI, HTTP, MCP y monitor de carpetas. No ampliar los permisos de lectura o escritura por introducir una interfaz nueva.
- Mantener los seis motores externos. Registrar versiones de FFmpeg, ImageMagick, Ghostscript y de la imagen Docker que contiene LibreOffice, Pandoc y Calibre. Distinguir rutas anunciadas de conversiones ejecutadas.
- Conservar en Python los trabajadores OCR, el control de memoria de GPU, los modelos, perfiles y visores existentes. El escritorio puede consumir sus resultados sin copiar los pesos al paquete.
- Usar el corpus público y muestras sintéticas. Excluir materiales familiares, reservas de evaluación, credenciales, textos OCR y rutas personales de informes públicos, registros y artefactos de CI. Nunca versionar `.filex-cache`.
- Ejecutar cada fase primero con pruebas que reproduzcan el comportamiento requerido. Entregar cambios pequeños y reversibles. Una tarea se cierra con resultados, omisiones justificadas y un commit independiente durante la implementación.

## Foco de revisión

| Riesgo que percibiría el usuario | Comportamiento esperado | Tarea |
|---|---|---|
| Archivo renombrado o cabecera truncada | Rechazo o cobertura parcial equivalente, sin bloqueo | B1 |
| Un cambio en Rust reutiliza una certificación antigua | Invalidación de las mediciones afectadas | B2 |
| El escritorio recibe un trabajo completado con advertencias | Mostrar el veredicto y permitir revisar la pérdida | C2 |
| Dos clientes escriben en el mismo destino o cancelan a la vez | Un único propietario, sin archivos parciales ni procesos huérfanos | C1, C2 y D3 |
| Un PDF mixto contiene texto nativo y páginas escaneadas | Mantener textos, orden, opciones y avisos del OCR de referencia | C3 |
| Se pierde la respuesta inicial de una operación de escritura | Recuperar el mismo trabajo sin repetir la ejecución | C1 |
| Dos entradas comparten el nombre de salida | Rechazar el lote completo antes de escribir | C2 |

---

## Mapa de responsabilidades

| Área | Hoy en Python | Destino y decisión |
|---|---|---|
| Inspección y reglas de fidelidad | `filex/verificador.py`, `filex/contrato.py` | Rust por familia de formatos. Python sigue emitiendo el veredicto hasta demostrar equivalencia. |
| Rutas y disponibilidad | `filex/grafo.py`, `filex/motores.py`, `filex/perfiles.py` | Rust para el cálculo sobre un inventario fijo. Conservar las sondas Python durante la comparación. |
| Ejecución y archivos | `filex/nucleo.py`, `invocacion.py`, `cerrojo.py`, `confinamiento.py`, `trabajo.py` | Último traslado. Mantener juntos permisos, bloqueo, cancelación, verificación y publicación. |
| Trabajos e interfaces | `filex/servicio.py`, `api.py`, `mcp.py`, `cli.py`, `watcher.py` | Mantener los adaptadores públicos. Reutilizar `Servicio.despachar` para escritorio. |
| OCR e IA | `filex/ocr.py`, `sidecar.py`, `gpu.py`, módulos históricos | Python estable. Reutilizar los procesos de cada motor y dispositivo. |
| Escritorio | Visores HTML existentes | TypeScript para la interfaz, Rust para las capacidades locales de Tauri. Los visores siguen disponibles sin escritorio. |

```text
Escritorio TypeScript → comandos Tauri en Rust → proceso Python persistente
                                                       ↓
CLI / HTTP / MCP / watcher → núcleo y trabajos Python → motores externos
                                      ├─ extensión Rust opcional
                                      └─ trabajadores OCR Python
```

El diagrama representa la primera versión híbrida. La CLI nativa de D3 podrá usar directamente las bibliotecas Rust para rutas validadas. No arrancar Python por cada imagen desde un lanzador Rust. En escritorio, iniciar el proceso al abrir la sesión y terminarlo ordenadamente al cerrar.

## A. Medir antes de trasladar código

### A1. Fijar el comportamiento de referencia · días 1–3

**Archivos** — Crear `contracts/v1/casos.json`, `bench/migracion/referencia.py`, `bench/migracion/MANIFIESTO.md` y `pruebas/test_migracion_referencia.py`. Consultar `scripts/matriz_rutas.py`, `filex/contrato.py` y `filex/servicio.py`.

- [x] Comprobar `git status --short --branch`, `git rev-parse HEAD`, los originales Git LFS y `python -m filex motores --json`. Conservar el inventario del host, versión de Python, modelos, CPU, GPU y carga concurrente.
- [x] Escribir `test_normalizar_conserva_perdidas`. Un resultado con una pista perdida, un aviso distinto o una cobertura reducida debe diferir del original. Ejecutar `python -m unittest pruebas.test_migracion_referencia -v` y comprobar que falta la implementación.
- [x] Implementar `normalizar(resultado: dict) -> dict` en `referencia.py`. Sustituir únicamente identificadores efímeros, tiempos y prefijos temporales. Conservar orden de pasos, motor, parámetros, formatos, avisos, reglas, valores esperados y observados, cobertura y estado de publicación.
- [x] Capturar casos de CLI, HTTP, MCP y watcher. Incluir PNG de 16 bits, PNG con alfa, MKV con dos pistas, WAV mono, DOCX de dos páginas, PPTX de dos diapositivas, PDF mixto, un archivo truncado y un destino ocupado. Guardar datos reproducibles y referencias al corpus.
- [x] Ejecutar las órdenes siguientes desde la raíz en un entorno preparado. Usar una carpeta de resultados nueva para cada corrida, por ejemplo bajo `.filex-cache/`, y anteponerla a los cuatro nombres JSON siguientes. Fijar `FILEX_CACHE_DIR` a una caché vacía y exclusiva para esta corrida y mantenerla al inventariar y auditar las rutas. Registrar los fallos iniciales y las repeticiones por separado.

```powershell
python -X utf8 ci/integridad.py
python -X utf8 -m unittest discover -s pruebas -v
python -X utf8 ci/paquete.py
python -X utf8 -m filex certificar --repetir --timeout 210 --exportar directas-base.json
python -X utf8 scripts/matriz_rutas.py --instalacion --salida plan-base.json
python -X utf8 scripts/matriz_rutas.py --grupo A3 --ejecutar --auditar --sin-ocr --salida docs-base.json
python -X utf8 scripts/matriz_rutas.py --grupo B3 --ejecutar --auditar --sin-ocr --salida nativas-base.json
```

- [x] En el host de seis motores repetir `python -X utf8 ci/paquete.py --certificar` para validar el paquete instalado, la importación y la reutilización. Comparar las entradas directas por motor, origen, destino, veredicto y cobertura. Registrar por separado las omitidas y los errores. Un catálogo enumerado no demuestra ejecución.
- [x] Repetir el test de normalización y confirmar que pasa. Cerrar el cambio con los casos y el manifiesto, dejando los informes brutos fuera del control de versiones.

**Evidencia del 28 de diciembre** — [Manifiesto, controles y resultados de A1](../../../bench/migracion/MANIFIESTO.md). Las 479 rutas se contrastaron con los seis motores. Una ruta directa tiene cobertura parcial y 38 cadenas emitieron avisos.

**Aceptación** — En el entorno de seis motores del corte se observaron 35 orígenes, 218 pares directos y 261 encadenados, 479 en total. Las 235 entradas por motor incluyen duplicados. La última auditoría encadenada completa documentada corresponde a RC2. Obtener una referencia nueva antes de exigir paridad. La ejecución local previa descubrió 1.282 pruebas, omitió 141 y tuvo cuatro incidencias que pasaron al repetir sus grupos con el entorno preparado. Registrar la ejecución completa nueva antes de declarar la base conforme.

### A2. Comparar coste de arranque y trabajo sostenido · días 4–10

**Archivos** — Ampliar el workspace de `Cargo.toml` y crear `crates/filex-probe/Cargo.toml`, `crates/filex-probe/src/main.rs`, `bench/migracion/latencia.py`, `bench/migracion/decision.md` y `pruebas/test_migracion_latencia.py`. Mantener el prototipo fuera del paquete de producción.

- [x] Escribir `test_excluye_salida_sin_verificar` y `test_compara_mismo_motor_y_parametros`. Ejecutar `python -m unittest pruebas.test_migracion_latencia -v` y comprobar el fallo inicial.
- [x] Implementar `medir(modo: str, entradas: list[str], repeticiones: int) -> list[dict]`. Comparar CLI Python nueva, instancia Python reutilizada, API local persistente y prototipo Rust compilado en modo release. Medir desde la petición hasta la salida verificada, incluyendo el arranque cuando corresponda.
- [x] Limitar el prototipo a PNG → WebP con ImageMagick. Medir por separado descubrimiento, lectura de cabeceras, ejecución y comprobación. Pasar cada salida por el mismo verificador de referencia. Si falta el censo de escritura, declarar cobertura parcial y excluir el caso de la comparación de paridad completa.
- [x] Ejecutar `cargo test -p filex-probe`, `cargo build --release -p filex-probe` y la prueba Python anterior. Comprobar que una extensión falsa y una salida corrupta invalidan el ensayo.
- [x] Ejecutar `python -m bench.migracion.estudio --sesiones 2 --repeticiones 30 --lotes 1 100 1000 --salida .filex-cache/medicion-01` en Windows y Linux. Alternar el orden, separar tres calentamientos, repetir en dos sesiones y fijar imágenes, versiones, almacenamiento y trabajadores. Medir p50, p95, CPU, memoria máxima del árbol de procesos, bytes, cobertura y propiedades de salida.
- [x] Registrar la decisión por carga en `decision.md`. Separar beneficios por persistencia, por lenguaje y por diferencias de motor. Guardar el prototipo y las mediciones como cambio independiente.
- [ ] Antes de financiar B o cada módulo de D, medir su contribución a la carga de referencia con Python persistente y el mismo número de trabajadores. Medir lectura, copias y cruce PyO3 juntos para cada formato de B. Para D, aislar planificación, verificación y ejecución. Si la cuota medida impide el beneficio propuesto en tiempo y no hay hipótesis de ahorro de memoria, posponer ese módulo. Confirmar el beneficio de extremo a extremo antes de activarlo. El prototipo PNG → WebP no autoriza otros formatos.

**Estudio del 28 y 29 de diciembre** — [Protocolo y limitaciones](../../../bench/migracion/estudio.md), [resultados](../../../bench/migracion/estudio.csv) y [decisión por carga](../../../bench/migracion/decision.md). Las 12 series válidas incluyen 1.440 mediciones y 144 calentamientos. Un intento de Windows con una salida ausente se excluyó y se repitió completo. En ningún caso el prototipo híbrido redujo la mediana un 20 %. La diferencia de memoria en Linux incluye los ficheros de bloqueo en tmpfs que omite el prototipo. Se conserva Python persistente. Quedan abiertas la investigación de la salida ausente y la medición del cruce PyO3 por formato antes de financiar B.

**Punto de decisión propuesto** — Para sustituir un módulo, exigir la misma cobertura y una reducción repetible de al menos 20 % en p50 o memoria máxima de la carga elegida, sin empeorar p95 más de 5 %. Si el beneficio solo aparece frente a un proceso nuevo, priorizar la reutilización de Python. Si hay ruido o faltan verificaciones, repetir antes de decidir. El escritorio puede avanzar desde A1.

**Contexto** — En [RC4](https://github.com/edicius2002/FileX/blob/8da7911/bench/comparativa-2026/rc4.md) la CLI sobre Linux midió 144,30 ms por imagen y 960,10 ms por lote de 100 con cuatro trabajadores. En la prueba exploratoria local de Windows se observaron 1.507,64 ms con proceso nuevo y 191,42 ms reutilizando el núcleo. Se usaron diez observaciones por modalidad tras tres calentamientos y hubo carga variable. Estas series no son directamente comparables ni predicen la velocidad de Rust.

## B. Introducir Rust como biblioteca opcional

### B1. Leer cabeceras sin cambiar el veredicto

**Archivos** — Crear `crates/filex-formats/src/lib.rs`, `crates/filex-python/src/lib.rs`, sus respectivos `Cargo.toml`, `crates/filex-python/pyproject.toml`, `filex/nativo.py` y `pruebas/test_paridad_imagen.py`. Añadir los miembros al espacio de trabajo Cargo. Integrar en `filex/verificador.py` sin borrar los lectores originales.

- [ ] Escribir `test_png_16_bits`, `test_jpeg_truncado`, `test_webp_animado` y `test_firma_falsa`. Comparar contra `_png`, `_jpeg` y `_webp`. Probar además entradas vacías, dimensiones extremas, lecturas cortas y campos desconocidos. Confirmar los fallos de la implementación ausente.
- [ ] Implementar en Rust `pub fn inspeccionar(datos: &[u8]) -> Result<Cabecera, ErrorLectura>`. Exponer mediante PyO3 `filex_native.inspeccionar(datos: bytes) -> dict`. Definir un resultado incremental con el intervalo adicional que falta. Leer por tramos desde la misma fuente abierta, con límites de bytes y saltos. Distinguir fin real de presupuesto agotado. Al superar el límite, mantener el lector Python de referencia o devolver cobertura parcial explícita. No abrir por segunda vez una ruta ya validada.
- [ ] Probar un WebP animado con el segundo bloque `ANMF` después de 64 KiB, un JPEG con metadatos antes del SOF y un PNG con `tRNS` tardío. Comparar con Python sobre el archivo completo. No aceptar un recuento parcial como definitivo.
- [ ] Implementar en Python `inspeccionar(datos: bytes, *, modo: str) -> dict` con `FILEX_BACKEND=python|comparar|rust`. El modo predeterminado es `python`. En `comparar`, ambos lectores reciben los mismos bytes y manda el resultado Python. En `rust` explícito, una extensión ausente o incompatible debe producir un error claro.
- [ ] Ejecutar `cargo test -p filex-formats`, instalar el paquete opcional en un entorno de pruebas y ejecutar `python -m unittest pruebas.test_paridad_imagen pruebas.test_fidelidad_rc4 pruebas.test_verificacion_cobertura -v`. Repetir el núcleo Python sin la extensión instalada.
- [ ] Guardar una comparación por formato. Después de B2, habilitar solo lectores con cero discrepancias sin explicar y beneficio medido. El análisis de transparencia completa sigue en Python durante este paso.

### B2. Evitar certificaciones obsoletas

**Archivos** — Modificar `filex/huella.py`, `filex/perfiles.py`, `filex/sondeo.py`, `filex/nativo.py` y `crates/filex-python/src/lib.rs`. Crear `pruebas/test_huella_nativa.py`.

- [ ] Escribir `test_cambio_nativo_invalida_perfil`, `test_perfil_python_no_certifica_rust` y `test_volver_a_python_recupera_su_cache`. Verificar que la huella existente por sí sola es insuficiente para distinguir dos bibliotecas nativas.
- [ ] Implementar `identidad_backend() -> dict[str, str]` con implementación, versión del contrato, plataforma, arquitectura y SHA-256 del binario cargado. Mantener la huella Python basada en AST para su código. Separar las cachés y registrar el motor externo y su versión como hasta ahora.
- [ ] Versionar la firma de los perfiles y de los sondeos. En modo Rust exigir identidad completa y compatible antes de aplicar o importar evidencia de las operaciones afectadas. `huella.diferencias` compara solo componentes ya declarados y el legado de `sondeo.aplicar` acepta informes sin huella. Probar ambos casos con los JSON distribuidos, una importación y una caché local. Preservar las reglas de compatibilidad de Python y evitar que `comparar` certifique Rust.
- [ ] Ejecutar `python -m unittest pruebas.test_huella_nativa pruebas.test_perfiles pruebas.test_sondeo -v`. Cambiar el binario de prueba y comprobar que el perfil anterior se rechaza incluso con la misma versión declarada.
- [ ] Publicar el cambio de caché por separado. Para revertir, volver al backend Python y comprobar que usa únicamente sus mediciones compatibles.

## C. Entregar una aplicación local con TypeScript y Tauri

### C1. Conectar el escritorio con FileX

**Archivos** — Ampliar la configuración y el anfitrión de desarrollo existentes en `apps/desktop/`. Crear `contracts/v1/escritorio.schema.json`, `filex/escritorio.py`, `pruebas/test_escritorio.py`, `apps/desktop/src-tauri/src/lib.rs` y `apps/desktop/src-tauri/src/puente.rs`.

- [x] Escribir `test_rechaza_metodo_ajeno`, `test_raiz_fuera_de_sesion`, `test_no_devuelve_contenido` y `test_caida_no_repite_escritura`. Ejecutar `python -m unittest pruebas.test_escritorio -v` antes de implementar el puente.
- [x] Definir una petición JSON por línea en UTF-8 con `version`, `id`, `metodo` y `args`. La respuesta conserva `version` e `id` y lleva exactamente uno de `resultado` o `error`. Separar diagnóstico en stderr. Validar mensajes y rechazar versiones incompatibles antes de ejecutar el trabajo.
- [x] Implementar `procesar(mensaje: dict, servicio: Servicio) -> dict` en Python y el comando Tauri `solicitar(peticion: Peticion) -> Result<Respuesta, ErrorPuente>` en Rust. El proceso `python -m filex.escritorio` recibe raíces explícitas y reutiliza una instancia de `Servicio`. Permitir únicamente `inspect`, `list_targets`, `convert`, `batch`, `ocr` y `job`.
- [x] Para `convert`, `batch` y `ocr`, conservar el mismo `id` al reconectar. Reservar de forma atómica y persistente la asociación entre sesión autorizada, `id`, huella de petición y `job_id` antes de arrancar el trabajador. Adaptar la creación en `filex/servicio.py` sin cambiar las interfaces públicas. Una repetición idéntica recupera el trabajo y una carga distinta con el mismo identificador se rechaza. Si el resultado es incierto, reconciliar sin volver a ejecutar. Probar dos solicitudes simultáneas iguales, caída tras la reserva, pérdida de la primera respuesta y reinicio.
- [x] Restringir consulta, resultado y cancelación a trabajos de la sesión autorizada, incluidas reconexiones. Comprobar que conocer un `job_id` de otra sesión nunca basta para acceder a él.
- [x] Obtener las raíces mediante selección nativa del usuario. Nunca conceder al navegador ejecución arbitraria de comandos ni acceso general al disco. No incluir texto reconocido o contenido binario en las respuestas. Ante desconexión, consultar el trabajo conocido antes de ofrecer un reintento manual.
- [x] Ejecutar la prueba Python y `cargo test --manifest-path apps/desktop/src-tauri/Cargo.toml`. Verificar dos peticiones simultáneas, identificadores distintos y cierre sin procesos residentes huérfanos. Guardar el puente como entrega independiente.

**Evidencia de C1** — [Arranque, contrato y recuperación](../../migracion/escritorio.md). Se comprobaron las 12 respuestas frente a `9c5061e`. Sigue abierta la diferencia histórica de alternativas descartadas para DOCX y PPTX.

El escritorio puede pedir los destinos de PNG con este mensaje.

```json
{"version":1,"id":"consulta-001","metodo":"list_targets","args":{"formato_origen":"png"}}
```

### C2. Convertir e inspeccionar resultados

**Archivos** — Ampliar `apps/desktop/index.html`, `src/main.ts` y `src/styles.css`. Añadir `src/filex.ts`, `src/trabajos.ts` y `src/trabajos.test.ts` bajo la aplicación. Extraer la validación de lotes de `filex/cli.py` para compartirla con el escritorio.

- [x] Escribir con Vitest los casos `muestraAvisoAunqueComplete`, `indicaCoberturaParcial`, `listaFallosPaginados` y `cancelacionPendiente`. Confirmar el fallo inicial con `npm --prefix apps/desktop test -- --run`.
- [x] Mantener `strict` en TypeScript. Implementar `solicitar<T>(metodo: Metodo, args: Record<string, unknown>, validar: (dato: unknown) => T): Promise<T>` con validación en ejecución. Consultar destinos al backend para cada origen. Evitar mantener un catálogo paralelo.
- [x] Antes de iniciar un lote, validar en Python todos los nombres finales y permisos. Reutilizar las reglas de la CLI para detectar destinos existentes y repetidos, incluidas diferencias de mayúsculas según la plataforma. Probar `a/foto.png` y `b/foto.jpg` hacia WebP y un destino previo, con cero llamadas al motor. Cubrir también la creación concurrente del destino entre validación y publicación. Conservar intacto el archivo del otro escritor y el comportamiento público de HTTP y MCP.
- [x] Implementar selección de archivo y salida, inspección, conversión individual y por lote, estado en curso sin porcentaje inventado mientras el servicio no exponga progreso por entrada, cancelación y detalle de hallazgos. Respetar `sondeo_ms`. Distinguir los estados `working`, `completed`, `failed`, `cancelled` de los veredictos `ok`, `ok_parcial`, `aviso`, `fallo`. Ante un veredicto ausente, indicar que falta información.
- [x] Ejecutar las pruebas Vitest y `npm --prefix apps/desktop run build`. Probar un lote de diez entradas con una corrupta en posiciones 1, 5 y 10, y otro con 41 fallos en tres páginas. Reintentar solo lo corregido y comprobar que no se reescriben los éxitos previos.
- [x] Guardar el primer escritorio funcional. Verificar que puede retirarse sin cambiar el comportamiento de la CLI ni del MCP.

**Evidencia de C2** — [Interfaz, protección de salidas y lotes](../../migracion/escritorio.md#c2-acceptance). Las 12 respuestas se mantuvieron frente a C1. Se probó la interfaz en Chromium con selección simulada y Python real. Queda la comprobación manual del diálogo y el arrastre nativos.

### C3. Incorporar el OCR existente

**Archivos** — Crear `apps/desktop/src/ocr.ts`, `apps/desktop/src/ocr.test.ts` y `pruebas/test_ocr_escritorio.py`. Reutilizar `filex/ocr.py`, `filex/sidecar.py` y `filex/ocr_pdf.py`.

- [x] Escribir `test_pdf_mixto_respeta_paginas`, `test_cuda_explicita_no_degrada_en_silencio` y `test_sin_modelos_sigue_convirtiendo`. Comparar las opciones y salidas con CLI sobre el mismo documento.
- [x] Implementar `iniciarOcr(opciones: OpcionesOcr): Promise<Trabajo>`. Permitir TXT y PDF buscable según el motor, rango de páginas, CPU, CUDA, automático y perfiles disponibles. Presentar el aviso de rasterización antes de forzar OCR en un PDF mixto. Mantener la descarga de modelos fuera del flujo de conversión.
- [x] Ejecutar `python -m unittest pruebas.test_ocr_escritorio pruebas.test_ocr_documental pruebas.test_interfaces_chino_v2 pruebas.test_visor_regional -v` y repetir Vitest. Contrastar texto nativo, orden, avisos, selección de dispositivo y ausencia de contenido OCR en los registros.
- [x] Validar en CPU y en un host CUDA cuando se declare soporte GPU. Registrar hardware ausente como prueba pendiente. Publicar la integración OCR separada de los cambios de precisión.

**Evidencia de C3** — [Aceptación y reproducción](../../migracion/escritorio.md#c3-acceptance). En Windows, Tesseract en CPU y RapidOCR en modo automático y CUDA coincidieron con la CLI sobre O3. Se compararon los bytes del TXT y la capa de texto del PDF buscable. Las cuatro ejecuciones conservaron el veredicto de aviso. Chromium usó selección simulada y el proceso Python real. Queda la comprobación manual del selector y el arrastre nativos.

## D. Ampliar el núcleo Rust solo donde compense

### D1. Reproducir el planificador

**Archivos** — Crear `crates/filex-planner/Cargo.toml`, `crates/filex-planner/src/lib.rs`, `contracts/v1/grafo.json` y `pruebas/test_paridad_grafo.py`. Exponer el cálculo en `crates/filex-python/src/lib.rs` y conectarlo a `filex/grafo.py`.

- [ ] Escribir `test_matriz_completa`, `test_sin_ghostscript`, `test_empate_estable` y `test_rechaza_rasterizacion_con_perdida`. Congelar inventario, orden, costes y perfiles para ambos planificadores. Comprobar que los casos detectan un paso eliminado.
- [ ] Implementar `pub fn planificar(inventario: &Inventario, origen: &str, destino: &str, max_saltos: usize) -> Decision`. Mantener el máximo actual de cuatro pasos, motivos de rechazo y avisos. Nunca ejecutar motores al comparar planes.
- [ ] Ejecutar `cargo test -p filex-planner` y `python -m unittest pruebas.test_paridad_grafo pruebas.test_grafo_rasteriza -v`. Comparar los 1.225 pares ordenados del inventario de referencia, incluidos 35 idénticos y 711 sin ruta. Repetir con motores retirados.
- [ ] Habilitar el nuevo cálculo solo si las rutas y rechazos coinciden a costes fijos. Ante cambios de coste con otros equipos, evaluar una nueva referencia y conservar el planificador anterior hasta resolver divergencias.

### D2. Migrar la verificación por familias

**Archivos** — Crear `crates/filex-verify/Cargo.toml`, `crates/filex-verify/src/lib.rs` y módulos `imagen.rs`, `audio.rs`, `video.rs`, `documento.rs`. Ampliar `filex/nativo.py`, `filex/contrato.py` y `pruebas/test_paridad_veredictos.py`.

- [ ] Escribir `test_sin_censo_no_acredita_escritura` y `test_diferencia_en_regla_bloquea_cambio`. Añadir una prueba negativa por cada regla trasladada antes de implementar esa regla.
- [ ] Implementar `pub fn verificar(caso: &CasoVerificacion) -> Informe`. Mantener la entrada de `contrato.verificar(salida, entrada, pedido, censo)`. Comparar ambos lectores sobre la misma salida y el mismo censo de escritura antes de publicar. Nunca ejecutar dos conversiones sobre el mismo destino.
- [ ] Entregar una familia por cambio. Para imagen comprobar alfa de 16 bits, animaciones y falsos AVIF. Para audio comprobar mono y estéreo. Para vídeo comprobar pérdidas de pista y fotogramas. Para documentos comprobar saltos de página, texto ordenado y cantidad de diapositivas.
- [ ] Ejecutar `cargo test -p filex-verify` y `python -m unittest pruebas.test_paridad_veredictos pruebas.test_verificacion_cobertura pruebas.test_fidelidad_rc4 -v`. Comparar regla, severidad, cobertura y veredicto. Bloquear cualquier pérdida silenciosa o un resultado parcial que pase a completo sin evidencia nueva.
- [ ] Auditar los consumidores directos en `filex/ocr.py`, `filex/ocr_pdf.py` y `filex/perfiles.py` antes de retirar un lector. Conservar en Python las familias aún no validadas.

### D3. Ejecutar una ruta nativa de extremo a extremo

**Archivos** — Crear los paquetes `crates/filex-core/`, `crates/filex-engines/` y `crates/filex-cli/` con sus manifiestos, `src/lib.rs` para las bibliotecas y `src/main.rs` para la CLI. Crear `pruebas/test_cli_nativa.py` y `pruebas/test_publicacion_cruzada.py`.

- [ ] Escribir `test_mismo_destino_dos_procesos`, `test_cancelar_antes_de_publicar`, `test_ruta_fuera_de_raiz`, `test_enlace_sustituido` y `test_timeout_limpia_hijos`. Ejecutar casos Python contra Python, Python contra Rust y Rust contra Rust.
- [ ] Implementar `pub fn convertir(solicitud: &Solicitud, contexto: &Contexto) -> Result<Conversion, Error>`. Empezar solo con PNG → WebP. Mantener el mismo protocolo de exclusión entre procesos, validación del archivo abierto, directorio temporal, censo, verificación y publicación atómica. Si los bloqueos no interoperan, impedir la coexistencia de escritores hasta resolverlo.
- [ ] Distribuir durante el piloto el comando separado `filex-rs`. Elegir el responsable de la operación antes de reservar el destino. Delegar las rutas pendientes al comando Python existente solo antes de cualquier efecto. Si el motor ya empezó, devolver su resultado y limpiar sin relanzar automáticamente.
- [ ] Ejecutar `cargo test --workspace` y `python -m unittest pruebas.test_cli_nativa pruebas.test_publicacion_cruzada pruebas.test_cancelacion_procesos pruebas.test_cerrojo_unico pruebas.test_rutas_portables -v` en Windows y Linux. Comprobar archivos preexistentes, Unicode, rutas largas, enlaces, cancelaciones y temporales.
- [ ] Ampliar por motor y después por rutas encadenadas, repitiendo A1 y A2 en cada entrega. Cambiar el comando predeterminado solo tras demostrar equivalencia completa y una mejora medida. Mantener el OCR bajo control de Python.

## E. Distribución, compatibilidad y reversión

### E1. Probar cada modalidad de instalación

**Archivos** — Crear `.github/workflows/migracion.yml`, `ci/paridad_migracion.py` y `docs/migracion/operacion.md`. Actualizar `ci/paquete.py`, `GUIA-DE-USO.md` y `CHANGELOG.md` únicamente al entregar funciones reales.

- [ ] Escribir pruebas de instalación en directorios vacíos para Python solo, Python con extensión, CLI nativa y escritorio. Verificar el comportamiento con motores opcionales ausentes, una extensión incompatible y un entorno sin modelos.
- [ ] Mantener las pruebas Python de Linux 3.11, 3.12 y 3.13 y Windows 3.11. Añadir compilación Rust en Windows y Linux, pruebas de TypeScript, instalación de los binarios publicados en un entorno limpio y un trabajo independiente para GPU.
- [ ] Preparar artefactos separados. La primera aplicación de escritorio usará una instalación de FileX Python seleccionada y comprobada al iniciar. Documentar la ausencia del intérprete y ofrecer configuración. No incluir automáticamente Docker, motores, modelos ni intérpretes del entorno de desarrollo.
- [ ] Ejecutar `python ci/paridad_migracion.py --referencia contracts/v1/casos.json`. Exigir código cero solo si los casos obligatorios se ejecutaron, no hay diferencias pendientes ni pérdida de cobertura y las capacidades anunciadas coinciden con la instalación. Exigir además las pruebas y la auditoría de A1.
- [ ] Ensayar una actualización y la vuelta a la versión anterior en una instalación aislada. Conservar los trabajos previos legibles y los archivos finales intactos. Guardar versiones, hashes de artefactos, informe y pasos de restauración.
- [ ] Preparar una versión candidata optativa. Revisar dependencias, licencias de redistribución y firma de instaladores antes de publicar. La ejecución de este plan no autoriza por sí sola una publicación externa.

### Respuesta ante regresiones

| Señal | Acción inmediata | Comprobación de recuperación |
|---|---|---|
| Cambia una regla, un aviso o una ruta sin justificación | Desactivar el módulo afectado o seleccionar `FILEX_BACKEND=python` al reiniciar | Repetir el caso y la matriz del módulo |
| Falla una extensión o se reutiliza una certificación incorrecta | Aislar su caché y volver al paquete Python | Verificar identidad, perfil y veredicto con B2 |
| La CLI nativa deja un proceso activo o una salida parcial | Suspender admisión, cancelar o esperar trabajos y volver a la CLI Python | Comprobar propietario, temporales y salida antes de permitir un reintento |
| El escritorio deja de responder | Cerrar la interfaz, consultar el trabajo por su identificador y volver al cliente anterior | Confirmar que ninguna salida se generó dos veces |
| Se degrada el OCR o aparece contenido privado en registros | Desactivar el acceso OCR desde escritorio y conservar el trabajador anterior | Repetir C3 y comprobar que los registros solo contienen metadatos |

## Lista de cierre para cada entrega

- [ ] Registrar commit, sistema, herramientas, motores, modelos, versiones, carga, corpus y comandos exactos.
- [ ] Adjuntar recuentos de pruebas aprobadas, omitidas, fallidas y repetidas. Separar CPU, CUDA y comprobaciones que requieren Docker o archivos LFS.
- [ ] Adjuntar rendimiento por entorno y por carga. Separar medición en frío, proceso reutilizado y transporte de escritorio.
- [ ] Explicar cualquier diferencia de ruta, cobertura, bytes, contenido o consumo de memoria. Impedir que un aviso desaparezca sin una prueba que justifique el cambio.
- [ ] Ensayar la reversión antes de activar una nueva implementación por defecto. Actualizar esta lista y la guía al cerrar cada entrega.

## Rondas de optimización y migración

Estas rondas ordenan las entregas de A–E. Las medidas de una carga se aplican a esa carga. Conservar las protecciones y la verificación en cada cambio.

| Ronda | Resultado o criterio de cierre |
| --- | --- |
| R1 · Auditoría y estabilidad | [Auditoría](../../migracion/auditoria-r1.md) y [diagnóstico HTTP](../../../bench/migracion/diagnostico_lote.md) entregados. El fallo no se reprodujo. Se identificó un mecanismo para las diferencias de DOCX/PPTX. Queda el arrastre desde el Explorador. |
| R2 · Núcleo Python | [Arranque, memoria y verificación](../../migracion/ronda-2.md) completados. Importaciones diferidas, retención acotada de cierres recuperables y procedencia por captura. Las 12 observaciones coinciden con A1. Se conserva el verificador tras medir las reaperturas. |
| R3 · Lotes | [R3 completada](../../migracion/ronda-3.md). Reparto compartido entre CLI y servidores, publicación exclusiva en los lotes y comprobación al cierre. El paralelismo se habilita en el servidor con `--trabajadores-lote`. El valor inicial sigue siendo uno. |
| R4 · PyO3 | [Evaluación de transparencia completada](../../migracion/ronda-4.md). Se mantiene Python por defecto. El prototipo aislado alcanzó el umbral repetidamente en Linux con diez imágenes y dos trabajadores. Falta contrastar esa carga en el servicio y con más imágenes antes de plantear B. |
| R5 · Escritorio | [Inspección agrupada y notificaciones](../../migracion/ronda-5.md) medidas con 1, 10, 50 y 100 archivos para selección y 1 y 10 para conversión. Se validaron permisos, recuperación y receptor OLE. Queda el gesto físico desde el Explorador. |
| R6 · OCR y GPU | [Mediciones en Windows](../../migracion/ronda-6.md) completadas. La reutilización CPU entre documentos redujo la mediana un 22,0 %, con dos de cinco pares por encima del 20 %. Conservar la configuración actual. Mantener el experimento fuera de producción. |
| R7 · Organización | [Separación del servicio](../../migracion/ronda-7.md) realizada en Windows. Persistencia, cancelación y resúmenes en módulos independientes con importaciones compatibles. Se comprobó el wheel aislado y la paridad de salida en L1. |
| R7.5 · Consolidación | [Integración de main hasta #50](../../migracion/ronda-75.md) en la rama de migración. Cinco modos experimentales probados en MCP, sin activación por defecto. Se preservaron los lotes, los metadatos del escritorio y la CLI. |
| R8 · Distribución | [Instalación local de Windows](../../migracion/operacion.md) con actualización y reversión ensayadas. Perfiles generales de MCP actualizados. Pendientes las pruebas interactivas y la distribución multiplataforma. |

Para el ciclo cotidiano usar L0 como comprobación rápida y L1 como comparación dirigida. Reservar L2 para integración y L3 para decisiones de activación. Mantener las mediciones sensibles en serie. En R1 no se repitió la campaña A2.

**Siguiente entrega recomendada** — Medir la calidad del OCR sobre documentos anotados. Completar el gesto de arrastre en Windows interactivo y mantener abierto el incidente HTTP hasta obtener evidencia causal.
