# Auditoría R1 de FileX · 29 de diciembre de 2026

**Prioridad inmediata.** Aclarar la salida ausente del lote HTTP de Windows, registrar las condiciones exactas del planificador y comprobar el escritorio nativo. El siguiente ahorro que conviene buscar está en las operaciones repetidas de cada solicitud. El [estudio A2](../../bench/migracion/estudio.md) cubre PNG → WebP con un trabajador. No permite generalizar el rendimiento de documentos, OCR, vídeo o PyO3.

Se revisó el código de `d47ca02` y se compararon archivos locales de A1, C1 y C2 sin ejecutar motores, cambiar la referencia ni cargar modelos. La reproducción del grafo también pasó con la optimización de R1 en el árbol de trabajo. Los riesgos y esfuerzos son estimaciones para ordenar las entregas. Las hipótesis de rendimiento requieren mediciones.

## Orden de trabajo

| Orden | Hallazgo y evidencia | Próximo cambio y condición de aceptación | Riesgo del cambio / esfuerzo |
| --- | --- | --- | --- |
| 1 | En Windows A2 se comunicó éxito y faltó `00940.webp` al releer. [Servicio.batch](../../filex/servicio.py) suma veredictos al convertir y [serie](../../bench/migracion/latencia.py) relee el lote tras terminar. La causa sigue abierta. | Comparar publicación, cierre de cada subtrabajo y lectura final, conservando índices y presencia de archivos. Aceptar únicamente resultados con todas las salidas verificadas. Mantener excluido el intento interrumpido. | Bajo para diagnóstico, alto para cambiar publicación / medio |
| 2 | Un alias de Docker basta para cambiar la lista de rutas descartadas en DOCX y PPTX. Véase la reproducción de abajo. | Guardar versión menor de Python, etiqueta, ID de imagen, `build` efectivo, perfiles aplicados y `sondeo.diagnostico()` junto a cada captura. Comparar con entorno equivalente antes de atribuir una regresión. | Bajo para registrar / bajo |
| 3 | En [main.ts](../../apps/desktop/src/main.ts), `select` vacía los metadatos y vuelve a inspeccionar cada ruta en serie. El reintento inspecciona también sus entradas. `SONDEO_MS` es 1.000 en el servicio. | Medir por separado selección → interfaz disponible y fin real → aviso al usuario. Probar 1, 10 y 50 archivos en Tauri con selección, arrastre, destino ocupado y confirmación de OCR. Evaluar inspección por grupos acotados y aviso de fin si el transporte domina. Mantener permisos por sesión y respetar el intervalo anunciado. | Medio / medio |
| 4 | [Grafo._enumerar](../../filex/grafo.py) en la base calcula repetidamente las propiedades del destino y los formatos visitados al examinar aristas. En A2 la planificación costó entre 6,4 y 11,6 % del tiempo por lote. | Optimizar dentro de una búsqueda. Exigir paridad de pasos, costes, empates, avisos, descartes ordenados y tope de expansiones. Publicar por separado el tiempo del planificador y el de la conversión. | Medio / bajo |
| 5 | [Trabajos](../../filex/servicio.py) agrega cada objeto a `_t` y lo conserva después de `terminar`. `get` puede releer desde disco, pero `volcar` tolera errores de escritura. En un servidor persistente puede crecer la memoria de resultados. | Medir antes y después de muchas solicitudes pequeñas. Para limitar retención, verificar primero persistencia y finalización. Probar recuperación, cancelación, paginación y disco sin espacio. Mantener los trabajos activos y los resultados que solo existen en memoria. | Alto / medio |
| 6 | En la CLI de [verificador.py](../../filex/verificador.py), `main` con `--fidelidad` llama a `verificar` y `verificar_fidelidad` sin compartir sondas. Los dos admiten `sonda_ent` y `sonda_sal`. | Contar lecturas en esa CLI con archivos pequeños y grandes. Evaluar una sonda común por operación sobre la misma fuente estable. Comparar cobertura, reglas, avisos y resultados con y sin alfa. No extrapolar al camino normal de [contrato.verificar](../../filex/contrato.py), que solo invoca la primera función. | Medio / medio |

## Responsabilidades, duplicación y limpieza

- **Ejecución.** La [CLI](../../filex/cli.py) divide lotes de imágenes entre uno y cuatro trabajadores. Cada grupo usa el mismo `Servicio.batch` secuencial que [HTTP](../../filex/api.py) y [MCP](../../filex/mcp.py) alcanzan mediante `Servicio.despachar`. El [watcher](../../filex/watcher.py) llama directamente a `FileX.convertir`. Antes de compartir el reparto de lotes, probar índices originales, cancelación y destinos duplicados con [test_lotes_paralelos.py](../../pruebas/test_lotes_paralelos.py). No apilar otro grupo de trabajadores sobre los de CLI.
- **Destinos.** CLI y [escritorio](../../filex/escritorio.py) hacen comprobaciones previas con `validar_destinos`. HTTP y MCP no llaman a ese método desde `batch`. El escritorio también publica de forma exclusiva. Dos entradas con el mismo nombre base en carpetas distintas merecen una prueba por interfaz. Esa posibilidad por sí sola no explica A2, que usa nombres únicos. En TypeScript [main.ts](../../apps/desktop/src/main.ts) y [ocr.ts](../../apps/desktop/src/ocr.ts) derivan nombres con expresiones similares. Probar nombres con varios puntos, mayúsculas y rutas Windows antes de extraer una función compartida. Conservar la autoridad de Python sobre permisos, reserva y publicación.
- **Tamaño y mantenimiento.** El análisis estático de los 57 archivos `filex/*.py` de la base contó 25.668 líneas físicas. `verificador.py` concentra 7.525 líneas y 177 funciones incluidas las anidadas. `sidecar.py` tiene 1.347, `nucleo.py` 1.171 y `servicio.py` 1.083 líneas. Al comparar con `ast.dump` los cuerpos de funciones de siete líneas o más, sin posiciones, no aparecieron copias exactas. Esta comprobación no detecta equivalencias semánticas. Separar familias de verificación gradualmente y mantener los puntos públicos de importación antes de plantear movimientos masivos.
- **Dependencias y arranque.** [pyproject.toml](../../pyproject.toml) declara Python ≥ 3.11, cero dependencias obligatorias y el paquete explícito `filex`. Crear subpaquetes exige comprobar su inclusión en el wheel. MCP importa su SDK al usarlo. El parser completo de CLI importa opciones de OCR y la carga de `perfiles` y `nucleo` alcanza el verificador. Medir `python -X importtime -m filex --version`, ayuda, conversión y lote por separado. Proteger la API `cli.FileX` utilizada por las pruebas y mantener los parsers abreviados. Los imports de módulos OCR no demuestran carga de pesos.
- **Cachés.** [perfiles._comunes](../../filex/perfiles.py) incluye la huella de `grafo.py`. Cambiar el algoritmo puede invalidar una certificación preexistente aunque las decisiones coincidan a inventario fijo. Comparar con un perfil nuevo y comprobar por separado el rechazo de la caché anterior. Guardar los experimentos en un `FILEX_CACHE_DIR` propio. No reutilizar una certificación Python para validar una futura extensión Rust.
- **Temporales.** [DirectorioDeTrabajo](../../filex/trabajo.py) conserva la salida privada hasta el censo de escritura. [cerrojo._soltar_fichero](../../filex/cerrojo.py) mantiene los archivos de bloqueo en POSIX para evitar carreras. Los 4.001 frente a 1.001 bloqueos observados en el control de A2 explican parte del coste de tmpfs. Preservar esa protección. Usar el barrido de huérfanos del núcleo y aislar los ensayos en directorios desechables. Evitar borrar por antigüedad sesiones SQLite del escritorio, informes de certificación, datos de prueba de `.venv-compara` o los registros excluidos del estudio.

## DOCX y PPTX · mecanismo reproducido, atribución histórica pendiente

El [manifiesto A1](../../bench/migracion/MANIFIESTO.md) declara CPython 3.11.18 y dos etiquetas para una misma imagen. Los archivos locales `cases-2/casos.json` y `cases-3/casos.json` coinciden con las 12 observaciones de [windows.json](../../contracts/v1/windows.json). Las tres capturas C1 y la C2 coinciden entre sí. Al comparar ambos grupos, 10 de 12 observaciones son idénticas. En las otras dos solo cambia `resultado.descartados`, con ocho alternativas por caso. La ruta directa mediante LibreOffice, los avisos, la cobertura y el resultado se conservan.

El adaptador [motor_contenedor.py](../../filex/motor_contenedor.py) incluye la etiqueta textual en el identificador de compilación. [sondeo.aplicar](../../filex/sondeo.py) exige coincidencia exacta antes de superponer costes y estados. Los dos inventarios usan Docker 29.7.2 y el mismo prefijo de imagen `3def4d4b4071`. Con el sufijo `:latest` se descartan los sondeos documentales de LibreOffice, Pandoc y Calibre. Sin ese sufijo se aplican. Cambian las opciones que caben entre los ocho candidatos de menor coste. Por ejemplo, PPTX → ODP → PDF pasa a encabezar los descartes de C2. En la reconstrucción bastó aplicar juntos los sondeos de LibreOffice y Pandoc.

| Inventario local con CPython 3.11.18 | Etiqueta | Coincidencias CLI con A1 | Coincidencias CLI con C2 |
| --- | --- | ---: | ---: |
| `migration-six-d94e69e/inventory.log` | `filex-c13:latest` | 9/9 | 7/9 |
| `migration-a1-d94e69e/c1-inventory.json` | `filex-c13` | 7/9 | 9/9 |

Como control adicional, Python 3.13.13 sin perfiles locales descartó los sondeos de imagen y vídeo por versión. Reprodujo solo 2/9 casos de A1. Aplicar durante la simulación los estados de las filas compatibles por versión y compilación de `directas-base.json` tampoco cambió la matriz de 3.11. Esa simulación no certifica una instalación.

Los inventarios y las capturas son archivos separados. `casos.json` no registra qué etiqueta, imagen o caché estaba activa en cada invocación. La tabla demuestra un mecanismo suficiente, pero no prueba qué ocurrió en cada ejecución histórica. Conservar la referencia y la comparación estricta. Antes de tocar la resolución de etiquetas, repetir con una etiqueta fijada y guardar la procedencia de cada ejecución.

### Reproducción de solo lectura

Desde la raíz con CPython 3.11 y los archivos locales conservados, ejecutar este bloque Python. Reconstruye el grafo sin sondear ejecutables ni importar perfiles de usuario. Compara los datos de decisión que expone la CLI, incluido el orden y el motivo de todos los descartes. El caso de destino ocupado no expone saltos ejecutados. Los costes internos no están en el contrato. La salida lista las discrepancias con A1 y C2, seguidas de los motores con compilación distinta.

```python
import json, sys
from pathlib import Path
from filex import motores, sondeo
from filex.grafo import Grafo
from filex.motor_contenedor import (LibreOfficeEnContenedor, PandocEnContenedor,
                                     CalibreEnContenedor)

assert sys.version_info[:2] == (3, 11)
def leer(path):
    return json.loads(path.read_bytes())

root = Path(".filex-cache/migration-a1-d94e69e")
a1 = leer(Path("contracts/v1/windows.json"))
c2, = root.glob("c2-*/casos.json")
c2 = leer(c2)
clases = [motores.ImageMagick, motores.Ghostscript, motores.FFmpeg,
          LibreOfficeEnContenedor, PandocEnContenedor, CalibreEnContenedor]
for archivo in (root.parent/"migration-six-d94e69e/inventory.log", root/"c1-inventory.json"):
    builds = leer(archivo)["motores"]
    diferencias = [[], []]
    for caso, observacion in a1.items():
        if not caso.endswith("/cli"):
            continue
        origen, destino = observacion["resultado"]["camino"]
        grafo = Grafo()
        for clase in motores._para_entrada(clases, origen):
            motor = clase()
            motor.version = builds[motor.nombre]["build"].split(" ", 1)[1]
            for arista in sondeo.aplicar(motor.nombre, motor.build, motor._aristas()):
                grafo.añadir(arista)
        dec = grafo.camino(origen, destino)
        assert dec.hay
        pasos = [str(p.arista) for p in dec.camino.pasos]
        descartados = [dict(camino=c.formatos, motivo=m) for c, m in dec.rechazados]
        for i, esperado in enumerate((a1, c2)):
            dato = esperado[caso]["resultado"]
            assert dato["camino"] == dec.camino.formatos and dato["aviso"] == dec.aviso
            if dato["saltos"]:
                assert pasos == [s["arista"] for s in dato["saltos"]]
            if dato["descartados"] != descartados:
                diferencias[i].append(caso)
    print(archivo.name, diferencias, sondeo.diagnostico()["build_distinto"])
```
