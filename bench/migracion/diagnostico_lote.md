# R1 · Diagnóstico de la salida ausente en HTTP

**Causa abierta.** En el [estudio A2](estudio.md), Windows, sesión 2, turno HTTP 15, los dos subtrabajos de 500 comunicaron éxito. Al reabrir `00940.webp` se produjo `FileNotFoundError`. El fallo de decodificación JSON posterior ocurrió al leer la respuesta vacía del proceso que terminó. Se excluyó el intento interrumpido y la repetición completa pasó.

## Qué sabemos

- [El servicio](../../filex/servicio.py) recorre las entradas en serie en `Servicio.batch` y suma los veredictos de cada conversión. Al cerrar el trabajo devuelve totales y hasta cinco rutas de ejemplo. Esos totales no certifican que los archivos sigan presentes al final del lote.
- [El núcleo](../../filex/nucleo.py) publica antes de soltar la reserva del destino en `FileX.convertir`. El cerrojo protege la publicación. Otro proceso podría modificar el archivo después de la liberación. No hay evidencia que identifique a otro proceso en este incidente.
- [El barrido de huérfanos](../../filex/trabajo.py) selecciona directorios con el prefijo `filex-`. La carpeta del estudio empieza por `fx-timing-`. El directorio de salidas sigue dentro del contexto temporal durante la [lectura posterior](latencia.py). El registro de A2 carece de observaciones intermedias para distinguir pérdida, publicación ausente y otros cambios de ruta.

## Reproducción acotada

Ejecutar desde la raíz con Python 3.11+, `corpus/imagen/alpha.png` materializado, ImageMagick en PATH y acceso HTTP local. Usar una carpeta de informe nueva para cada ejecución.

```powershell
python -B -X utf8 -m unittest pruebas.test_migracion_diagnostico_lote -v
python -B -X utf8 -m bench.migracion.diagnostico_lote --lote 20 --salida .filex-cache/r1-http
python -B -X utf8 -m bench.migracion.diagnostico_lote --lote 50 --trabajadores 4 --salida .filex-cache/r3-http
```

La prueba rápida acepta 10–50 archivos y conserva `00940.webp` en el segundo grupo. Para reproducir el tamaño original una sola vez se admite `--lote 1000` con otra carpeta. Se validan ambos cuerpos JSON antes del envío. Si alguno supera 64 KiB, usar rutas temporales locales más cortas. Se mantiene el límite del servidor y se exigen dos grupos consecutivos. Desde R3, `--trabajadores` selecciona de uno a cuatro trabajadores dentro de cada grupo. El valor predeterminado es uno. Cada cierre registra la duración del trabajo en `trabajo_ms`.

El comando usa un directorio privado y un servidor en `127.0.0.1` con puerto efímero. Crea un control WebP verificado y registra en `traza.jsonl` los nombres previstos, el grupo, la hora UTC y tres puntos de observación.

1. `publicacion` se registra tras volver de la publicación real y antes de liberar la reserva. Una subclase exclusiva del ensayo lee el archivo en ese momento.
2. `cierre` vincula el grupo a su `job_id`, registra los totales HTTP y vuelve a leer todas las salidas acumuladas, también las del grupo anterior.
3. `validacion` repite el recuento y la comparación de bytes. Un cambio previo invalida la prueba aunque vuelva a aparecer el archivo.

El ensayo detecta ausencias, diferencias de bytes, rutas inaccesibles, archivos no regulares, publicaciones omitidas o repetidas y nombres extra. Al fallar la comprobación se copia el directorio temporal en `fallo/`. Mantener estos datos locales porque los registros de trabajo pueden incluir rutas absolutas. Las lecturas adicionales cambian los tiempos de ejecución. La traza documenta observaciones puntuales y no permite deducir quién modificó una salida entre ellas.

## Evidencia

En Windows con ImageMagick 7.1.2-38, el ensayo rápido de dos grupos de diez terminó con 10 y 20 salidas acumuladas. `00940.webp` coincidió con el control al publicarse, al cerrar el segundo grupo y al final. La traza local se guardó en `.filex-cache/r1-http/traza.jsonl`. Las pruebas sin red simulan la pérdida posterior al cierre, la corrupción transitoria y una doble publicación. Estos casos comprueban el detector. El fallo histórico sigue sin reproducirse.

El 29 de diciembre se repitió una vez el tamaño original en una copia de `filex/` de `d47ca02`, con Python 3.13.13 y el mismo ImageMagick. Se fijó un límite externo de 590 segundos. La traza abarca unos 189 segundos desde el control hasta la última lectura. Los dos trabajos devolvieron 500 conversiones verificadas cada uno. Se observaron 500 archivos en el primer cierre y 1.000 en el segundo y al final. Las tres lecturas de `00940.webp` coincidieron con el control. No hubo duplicados ni archivos adicionales. Traza local en `.filex-cache/r1/http-1000/traza.jsonl`.

Conservar el intento original excluido. Si el problema reaparece, cotejar las tres etapas y los ficheros en `fallo/` antes de modificar el servicio. La repetición aislada no reproduce las horas previas de carga de A2.
