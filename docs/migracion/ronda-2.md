# R2 · Arranque, memoria y verificación de FileX

Base local `f217a07`. Esta ronda mantiene el núcleo Python, el host Tauri en Rust y la interfaz TypeScript. Se midió el coste de operaciones concretas antes de elegir el siguiente componente para migrar.

## Arranque y conversión

[La CLI](../../filex/cli.py) difiere la importación del núcleo hasta necesitar un motor y prepara las opciones OCR solo cuando corresponden. Conserva `from filex.cli import FileX`, la clase original, el parser público completo, el punto de entrada y las opciones abreviadas de lote y conversión.

| Mediana de tiempo | Base | R2 | Cambio |
| --- | ---: | ---: | ---: |
| `--version`, ocho procesos por versión | 437,91 ms | 215,58 ms | −50,77 % |
| `--help`, ocho procesos por versión | 443,43 ms | 211,23 ms | −52,36 % |
| CLI, una conversión PNG → WebP | 833,31 ms | 756,32 ms | −9,24 % |
| Python persistente, diez conversiones | 1.340,00 ms | 1.280,80 ms | −4,42 % |

La mejora clara está en los comandos informativos. La conversión ya usaba un parser abreviado y sigue necesitando el núcleo. El lote persistente ni siquiera arranca la CLI. En L1 también variaron la ejecución del motor y la verificación, que conservaron el mismo código. Con seis observaciones por versión, los dos últimos resultados son orientativos y no demuestran una aceleración estable.

Windows, CPython 3.13.13, ImageMagick 7.1.2-38, CPU, semilla de Python 1. Se copiaron los archivos de cada versión a carpetas separadas y se ejecutó `python -m compileall -q filex bench` en cada una. Las dos tenían los 57 módulos de FileX precompilados. Se excluyó la exploración inicial porque la base carecía de bytecode y el árbol local tenía algunos módulos precompilados. Las mediciones finales se hicieron en serie.

Para la ayuda y la versión, iniciar un proceso nuevo con `python -B -X utf8 -m filex` y el argumento indicado. Cronometrar con `perf_counter_ns` hasta recibir ambas salidas, exigir código cero y comprobar igualdad de los bytes de salida y error. Descartar una pareja de calentamiento y alternar el orden de ocho parejas. Para conversión y lote, usar [L1](../../bench/migracion/rapido.md) con diez imágenes y orden base, R2, R2, base. Cada ejecución aporta tres observaciones. El lote usa una instancia persistente y un trabajador. Se comprueban seis controles, la ruta y los hashes de entrada y salida.

## Resultados en memoria

[Trabajos](../../filex/servicio.py) conserva los 64 cierres recuperables más recientes, además de trabajos activos, hilos vivos y resultados sin copia fiable. Se eligieron 64 para mantener en memoria un historial corto por proceso, holgado para los cuatro trabajadores habituales de la CLI. La cifra limita el número de resultados recuperables, sin imponer un límite de bytes. La retención puede crecer si el almacenamiento falla.

Antes de liberar un trabajo antiguo se relee el JSON fuera del candado y se comprueba que coincide con el registro en memoria. Esto añade una lectura por expulsión. Las consultas de trabajos antiguos leen del disco sin llenar de nuevo la memoria. Si el archivo desaparece o se corrompe después de la expulsión, deja de estar disponible. No se borran ficheros de trabajos ni de bloqueo.

| Prueba sintética con 320 trabajos | Base | R2 |
| --- | ---: | ---: |
| Trabajos vivos tras la recolección | 320 | 64 |
| Bytes rastreados por Python tras la recolección | 5.820.854 | 1.230.715 |
| Pico de bytes rastreados | 5.963.854 | 1.481.474 |
| Resultados recuperados íntegros | 320 | 320 |

El ahorro de **78,86 %** corresponde a asignaciones rastreadas con `tracemalloc` para resultados sintéticos de unos 16 KiB. La memoria residente del proceso y la de los motores externos quedan fuera de esta medida. Para repetir, ejecutar en un proceso independiente por versión con CPython 3.13.13 y temporales privados.

```python
import gc, tempfile, tracemalloc, weakref
from filex.servicio import COMPLETADO, Servicio, Trabajos

with tempfile.TemporaryDirectory() as folder:
    jobs = Trabajos(folder)
    service = Servicio(None, jobs)
    refs = []
    tracemalloc.start()
    for i in range(320):
        job = jobs.nuevo("batch")
        jobs.terminar(job, COMPLETADO, {"n": 1, "i": i, "ok": True, "info": str(i) + "A" * 16384})
        refs.append((job.id, weakref.ref(job)))
        del job
    gc.collect()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(current, peak, sum(ref() is not None for _, ref in refs))
    for i, (jid, _) in enumerate(refs):
        data = service.job(jid, "resultado")
        assert data["i"] == i and data["info"] == str(i) + "A" * 16384
    print(len(refs), sum(ref() is not None for _, ref in refs))
```

## Verificación de PNG → WebP

Ejecutar `python -m bench.migracion.verificacion --repeticiones 30` con ImageMagick en PATH. El [experimento](../../bench/migracion/verificacion.py) alterna ambos órdenes tras dos calentamientos y verifica que coinciden los resultados, la cobertura y los hashes. Una tercera pasada separa el coste de abrir y cerrar descriptores repetidos. Se usó la imagen de 200 × 200 con transparencia del corpus.

| Sesión | Actual, ms | Lectura compartida, ms | Cuatro reaperturas, ms | Tiempo dedicado a alfa |
| --- | ---: | ---: | ---: | ---: |
| 1 | 33,25 | 31,39 | 1,38 | 92,46 % |
| 2 | 54,92 | 49,41 | 1,47 | 91,65 % |

Reducir seis aperturas a dos en el experimento ahorró 5,59 % y 10,04 % de la mediana de verificación. Las reaperturas por sí solas costaron 4,15 % y 2,67 %. El tiempo de alfa incluye algunas de esas lecturas. La variación entre sesiones es grande y la prueba sobre archivos privados no establece equivalencia ante escrituras concurrentes. Se mantiene el verificador de producción y los cinco sondeos distribuidos. En R4 conviene aislar la decodificación y comprobación de transparencia, incluidas las copias y el coste de cruzar PyO3. Falta medir otros tamaños y archivos opacos.

## Contrato y procedencia

Cada [captura](../../bench/migracion/MANIFIESTO.md) guarda su inventario real junto al caso. En Windows con CPython 3.11.18, caché de certificación vacía y `filex-c13:latest`, las **12 observaciones** coincidieron con [A1](../../contracts/v1/windows.json). Los procesos de HTTP, MCP y watcher descubrieron 235 aristas cada uno. En CLI se registraron entre 71 y 156 según la entrada. El control de perfiles comprobó que un certificado con la huella anterior del grafo se ignora y que una medición nueva conserva el archivo anterior.

Al repetir DOCX y PPTX con `filex-c13`, el ID completo de la imagen siguió siendo `sha256:3def4d4b40713da27a9e98137a0dce169231c1663413042b3752cdcc62e6080f`. Con `:latest`, los tres motores documentales aparecen en `build_distinto`. Sin ese sufijo, la lista queda vacía. Solo cambió `resultado.descartados` en ambos casos. Esto reproduce en vivo el mecanismo de [R1](auditoria-r1.md). Las capturas históricas carecen de registros por proceso para atribuirles esa causa. Se mantienen el orden de producción, las etiquetas y la comparación estricta.

## Alcance de las comprobaciones

Con CPython 3.11.18 se ejecutaron las pruebas de migración y una selección de regresión sobre arranque, rutas, perfiles, contratos, sondeos, trabajos, cancelación entre procesos, HTTP, MCP, watcher y escritorio. Pasaron las 39 de migración y 279 de las 280 de regresión. La restante se omitió porque el inventario no ofrecía una arista que rasterizara hacia un destino con texto. Se comprobó la recuperación tras reinicio y la conservación de trabajos ante JSON dañado, registros antiguos, escrituras fallidas y cierres simultáneos.

Los resultados brutos quedan en `.filex-cache/r2/` fuera de Git. Se mantienen abiertos el incidente HTTP de A2 y el gesto físico de arrastre desde el Explorador. La próxima ronda mide lotes con 1, 2 y 4 trabajadores en la CLI existente antes de cambiar el servicio.
