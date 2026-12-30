# R7 · Auditoría estructural antes de la separación

**Primera prioridad.** Mantener `filex.servicio` como punto de importación de CLI, API, MCP, watcher y escritorio. Separar en pasos verificables las respuestas, el registro y el mando. Ninguno de los ciclos detectados pasa por `servicio.py`.

## Método y alcance

Tomar los 58 módulos `.py` de `git ls-tree -r --name-only aa84db9 filex` en esa revisión, salvo `filex/escritorio.py`, tomado del árbol R6 junto con Rust y TypeScript. Comprobar que `git hash-object filex/escritorio.py` empieza por `94c3c3c`. Las 25 970 líneas Python se cuentan con `len(texto.splitlines())`, incluidos comentarios y blancos.

Recorrer `ast.parse` y registrar una arista por par de módulos para `Import` e `ImportFrom`. Resolver nombres relativos y absolutos de `filex`, expandiendo cada nombre en `from . import …` y `from filex import …`. Agrupar los módulos que se alcanzan mutuamente. Excluir primero las importaciones bajo `FunctionDef` o `AsyncFunctionDef` y repetir incluyéndolas. El análisis omite la carga dinámica de `motores.py` en la línea 641 y no determina qué ramas se ejecutan.

## Dependencias

Las 117 aristas fuera de funciones forman un grafo acíclico. Al incluir las locales hay 151 aristas y dos grupos con ciclos. Subir las importaciones diferidas a la cabecera podría introducir dependencias durante la inicialización.

- **Motores y publicación.** `nucleo`, `trabajo`, `motores`, `motor_contenedor`, `sondeo`, `huella`, `perfiles` y `certificacion`. Por ejemplo, `nucleo.py` importa `trabajo` y `trabajo.py` vuelve a importar `mover_a_destino` dentro de una función en la línea 311. Estudiar la publicación por separado de los cambios de trabajos asíncronos.
- **OCR.** `ocr_documental`, `ocr_pdf`, `sidecar`, `ocr_chino_v2`, `estabilizar_chino_v3` y `combinar_chino_v2`. En la línea 61 de `ocr_documental.py`, `_apply_v2` importa `original_boxes` de `estabilizar_chino_v3`, que importa `combinar_chino_v2`, que depende de `ocr_documental`. Aislar la transformación de coordenadas permitiría cortar ese recorrido. Queda otra dependencia diferida en la línea 1085 de `sidecar.py`.

## Prioridades de cambio

1. **Separar responsabilidades de `servicio.py` (1 280 líneas).**
   - En los resúmenes, conservar los filtros de motivos de lotes y páginas y el acceso a `_resumen_conversion` de `pruebas/test_hito4.py`.
   - En persistencia, preservar la reserva SQLite de `filex/escritorio.py` en `Registro._registrar` antes de publicar el JSON y arrancar el hilo.
   - En cancelación, conservar un único vigilante por proceso, el candado en el hilo propietario y la limpieza de `en_curso`. Si se traslada el vigilante, extender el control del árbol sintáctico de `pruebas/test_cancelacion_procesos.py` a su nueva ubicación.
2. **Comprobar la coherencia de los veredictos.** Las líneas 590 y 1018 de `servicio.py` y la 18 de `filex/lotes.py` inicializan los mismos cuatro contadores. Probar las cuatro claves, incluidos ceros, en páginas, lotes y grupos antes de compartir su inicialización. Conservar la distinción entre páginas y PDF intermedio.
3. **Acotar los módulos mayores.** En `filex/verificador.py` (7 525 líneas), aislar una familia de lectores por vez y conservar `verificar` y la ejecución directa. En `filex/sidecar.py` (1 347), separar el cálculo de admisión de la gestión del proceso. En `filex/nucleo.py` (1 241), probar la publicación exclusiva y el reemplazo antes de moverlos.

## Interfaz del escritorio

En `apps/desktop`, `src/filex.ts` agrupa solicitudes y valida respuestas. `src-tauri/src/puente.rs` comprueba la selección y se comunica con `filex.escritorio` por JSONL. Python valida los argumentos, aplica el confinamiento y despacha. `crates/filex-probe` y `bench/migracion/r4_native` siguen siendo prototipos separados.

El tope de 32 entradas para `inspect_batch` se expresa en los tres lenguajes y en `contracts/v1/escritorio.schema.json`. El umbral de agrupación de 65 000 bytes en TypeScript reserva espacio para el mensaje completo de hasta 65 536 bytes. Mantener los controles independientes y contrastar 32 y 33 entradas, rutas multibyte y orden de resultados con `pruebas/test_escritorio.py`, las pruebas del puente y `apps/desktop/tests/inspection.test.ts`.
