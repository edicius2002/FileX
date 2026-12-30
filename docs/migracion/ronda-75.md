# R7.5 · Integración de OCR experimental y MCP

El 30 de diciembre de 2026 se guardaron los cambios de R4 a R7 en `11738a7` y se integró `main` en `nucleo/migracion-base`. El commit `0d6be93` tiene como segundo padre `1bac256`, la punta verificada en GitHub. Se conservaron las ramas y el servidor MCP conectado. La integración es local.

## Qué se integró

El [inventario](ramas-r75.md) cubre 35 ramas locales y 24 remotas. Las entregas #48, #49 y #50 incluyen el banco de revisión OCR, las segundas lecturas y CUDA explícita. Se evitaron duplicados de las ramas cuyos parches o árboles ya estaban representados. El piloto español con datos privados, los cambios históricos de cobertura y los flujos de CI de Dependabot requieren revisiones independientes.

Hubo un conflicto en `Servicio.ocr`. El plazo de 600 segundos para chino V2 y modos experimentales se combina con `detalle=self.detalle_ocr`. Los trabajos sin esas opciones conservan su plazo. La CLI sigue difiriendo importaciones y MCP mantiene el parámetro de paralelismo de lotes. El escritorio no solicita la segunda lectura ni reserva su JSON.

## Pruebas con modelos locales

Se usó MCP por stdio con CPython 3.11.18 y el SDK 2.4.0. Se cotejaron los 68 archivos Python del paquete de prueba con el árbol fusionado. En una carpeta aislada se enlazaron los entornos y recursos existentes. El intérprete de OCR fue el de RapidOCR con los datos de idioma de Tesseract indicados mediante `TESSDATA_PREFIX`. Las entradas fueron tres PNG sintéticos con una edad, dos líneas latinas y dos columnas verticales chinas. Los [registros](../../bench/migracion/ronda75.json) conservan huellas y recuentos sin transcripciones.

| Modo de MCP | Solicitud | Lecturas revisadas | Propuestas |
|---|---|---:|---:|
| `experimental_consenso` | auto → CPU | 2 | 2 |
| `experimental_agn_cpu` con `campo_agn=edad` | CPU | 1 | 1 |
| `experimental_manuscrito` | CPU | 2 | 0 |
| `experimental_chino_r6` | CUDA | 2 | 0 |
| `experimental_chino_r8` | CUDA | 2 | 0 |

Las cinco respuestas incluyeron el JSON de revisión con `aplicada=false`. La CLI y MCP coincidieron en los bytes del TXT de AGN y en su segunda lectura. Tesseract confirmó el contraste regional. Los dos modos chinos publicaron un TXT idéntico. Cada uno registró dos inferencias de columna y una de EasyOCR en CUDA. R8 registró además cuatro inferencias propias. La etapa condicional de Hanzi de R6 registró cero. Una abstención deja la lectura base intacta. Estas muestras prueban que la ruta funciona y no miden su precisión en documentos nuevos.

También se solicitó CUDA para consenso, manuscrito y AGN. Los tres trabajos se detuvieron sin publicar TXT ni JSON. MCP devolvió un error de disponibilidad. Al comprobar directamente la reserva de OCR, FileX la rechazó con 4.757 MiB libres frente al mínimo de 6.000 MiB. Los modos chinos usan un umbral de 4.096 MiB. Se mantuvieron ambos límites. Queda pendiente repetir los tres trabajos con suficiente memoria libre.

## Comprobaciones

- El [control de MCP](../../bench/migracion/mcp_r75.py) comprobó las seis herramientas, los cinco modos y los nueve campos. Ejecutó inspección, consulta de destinos, conversión PNG a WebP, lote y consulta de trabajos. Un campo AGN incompatible con chino R8 se rechazó antes de crear un trabajo o una salida.
- Pasaron 98 pruebas de migración y se validaron 12 observaciones de contrato guardadas. En la selección de 203 pruebas de OCR se omitieron tres que requerían visión. Las tres pasaron al repetir sus grupos con NumPy y OpenCV.
- En la tanda de integración pasaron 196 de 197 pruebas. La restante se omitió al faltar una ruta disponible de rasterización hacia un formato con texto. El SDK 2.4 emitió advertencias sobre la obsolescencia de `roots`. Conservar el confinamiento al revisar versiones posteriores.
- El OCR habitual del escritorio y la CLI coincidieron en O3 con Tesseract CPU y RapidOCR CUDA. Pasaron la comprobación de tipos, 15 pruebas TypeScript y 6 pruebas Rust. Los recuentos de las distintas tandas se solapan.
- El wheel se instaló sin red en un entorno sin dependencias adicionales. La CLI y el catálogo incluyeron las opciones experimentales aun sin modelos. La inferencia necesita los entornos y pesos descritos en la [guía de OCR](../ocr-experimental.md).

## Reproducción

Con los entornos locales de motores y migración preparados y el PNG de Git LFS materializado, ejecutar desde el repositorio.

~~~powershell
$motores = "D:\Work\FileX\.venv-motores\python.exe"
& $motores -B -X utf8 bench/migracion/mcp_r75.py
& "D:\Work\FileX\.venv-ocr\Scripts\python.exe" -B -X utf8 -m unittest pruebas.test_ocr_r6 pruebas.test_revision_vertical pruebas.test_ocr_experimental pruebas.test_ocr_documental.WorkerGrid
& .\.venv-migracion\Scripts\python.exe -I -X utf8 bench/migracion/paquete_r7.py
git merge-base --is-ancestor 1bac256 HEAD
~~~

En el equipo de ensayo, `.filex-cache/r75/mcp-local.json` contiene una configuración independiente para `filex-r75` que se comprobó mediante inicialización, catálogo e inspección. Su raíz autorizada se limita a `.filex-cache/r75/datos`. La copia de `.filex-cache/r75/ensayo` es específica de este equipo y esta revisión. La configuración no se registró en ningún cliente. R8 debe ensayar la instalación, actualización y reversión sin asumir que estén presentes esos enlaces, modelos o intérpretes.
