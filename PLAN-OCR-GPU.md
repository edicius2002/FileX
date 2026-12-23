# Integración y pruebas de OCR en FileX

**Piloto local actualizado el 23/12/2026** sobre [v0.1.0](https://github.com/edicius2002/FileX/tree/v0.1.0).
La [guía de uso](GUIA-DE-USO.md#6-ocr-experimental) explica cómo extraer TXT con
`filex ocr`. Las 232 entradas de la certificación de conversiones permanecen separadas
del OCR. Este piloto mide páginas de referencia y comprueba el funcionamiento local.
Queda pendiente certificar la precisión y el rendimiento en otros equipos.

## Comparación sobre la misma entrada

Una pasada por combinación, con carga concurrente. Se comprobó la igualdad de las
20 huellas SHA-256 entre las cinco pasadas. Se rasterizó la primera página de cada
PDF a sus ppp nativos con Ghostscript 10.08.0. El [índice B11](bench/salidas-ocr-produccion/img_b11/indice.json)
incluye 21 documentos. Se excluyó `tipico_texto` por carecer de referencia fiable.
El [CER](bench/metrica-ocr.md) es la distancia de edición dividida por los caracteres
de referencia normalizados con acentos. Se promedia por página. Cuanto menor, mejor.

| Motor | Dispositivo | Páginas | CER medio | Mediana por página | Arranque del trabajador |
|---|---|---:|---:|---:|---:|
| RapidOCR 3.9.2, ONNX Runtime 1.29.0 | CUDA | 20 | 9,00 % | 379 ms | 1,82 s |
| RapidOCR 3.9.2, ONNX Runtime 1.29.0 | CPU | 20 | 9,01 % | 1.267 ms | 1,37 s |
| PaddleOCR 3.8.0, PaddlePaddle 3.3.1 | CPU | 20 | 10,37 % | 5.818 ms | 3,62 s |
| EasyOCR 1.7.2, PyTorch 2.9.1 | CPU | 20 | 26,16 % | 6.241 ms | 9,75 s |
| Tesseract 5.5.0, spa+eng | CPU | 20 | 26,91 % | 489 ms | 0,13 s |

El tiempo por página incluye la comunicación con el trabajador y la primera
inferencia del lote. Excluye el arranque, la rasterización y el cálculo de la
métrica. Tesseract lanza un ejecutable por página. La razón de medianas de
RapidOCR fue 3,35× a favor de CUDA. En documentos cortos pesa el arranque.
La muestra no permite prometer esa aceleración en el tiempo total.

RapidOCR y PaddleOCR obtuvieron CER cero en los tres controles históricos.
En hojas difíciles la elección depende del documento. Estos son porcentajes de CER.

| Muestra | RapidOCR CUDA | RapidOCR CPU | PaddleOCR | EasyOCR | Tesseract |
|---|---:|---:|---:|---:|---:|
| escaneado_d4a | 7,4 | 7,4 | 0,2 | 0,3 | 0,2 |
| escaneado_d4e | 77,5 | 77,5 | 80,9 | 72,8 | 100 |
| escaneado_d4f | 15,9 | 15,9 | 0,5 | 17,6 | 2,0 |
| realista_d5e | 34,2 | 34,2 | 34,2 | 38,4 | 90,4 |

**Decisión experimental.** Usar RapidOCR Small + R6 por defecto. Mantener la
elección manual del motor. La detección automática de páginas difíciles requiere
otras pruebas. El CER solo se conoce si existe una transcripción de referencia.

## Cómo repetir las pruebas

Tras preparar los entornos y obtener el corpus de Git LFS, ejecuta desde la raíz
del clon en PowerShell. Cada informe JSON incluye hashes y métricas por muestra.
El comparador acepta `--repeticiones 3` para repetir cada página en el mismo proceso.

```powershell
$py = ".\.venv-motores\python.exe"
& $py -X utf8 scripts/comparar_ocr.py --completo --motor rapidocr=.venv-ocr/Scripts/python.exe --motor tesseract=.venv-ocr-tess/Scripts/python.exe --motor easyocr=.venv-ocr-easy/Scripts/python.exe --motor paddleocr=.venv-ocr-paddle/Scripts/python.exe
& $py -X utf8 scripts/comparar_ocr.py --completo --dispositivo cuda --motor rapidocr=.venv-ocr/Scripts/python.exe
& $py -X utf8 -m unittest pruebas.test_ocr pruebas.test_ocr_motores pruebas.test_hito6
```

### Comparar los tres motores con CUDA

Las cifras de la primera tabla de EasyOCR y PaddleOCR corresponden a CPU. Para
comparar las tres implementaciones de GPU se usan entornos distintos, los mismos
pesos que en CPU y el comparador del clon. La CLI admite los tres motores con
`--dispositivo cuda`. La selección automática de CUDA se conserva para RapidOCR.
Tesseract 5.5.0 se mantiene como control en CPU.

En Windows prepara primero los entornos de la [guía](GUIA-DE-USO.md#6-ocr-experimental).
Los preparadores siguientes leen los modelos locales y dejan intactos los entornos
de CPU. Requieren descargas adicionales de varios GB.

```powershell
.\scripts\preparar-easy-gpu.ps1
.\scripts\preparar-paddle-gpu.ps1
$py = ".\.venv-motores\python.exe"
& $py -X utf8 scripts/comparar_ocr.py --completo --dispositivo cuda --repeticiones 3 --esperar-gpu 300 --motor rapidocr=.venv-ocr/Scripts/python.exe --motor easyocr=.venv-ocr-easy-gpu/Scripts/python.exe --motor paddleocr=.venv-ocr-paddle-gpu/Scripts/python.exe
```

El comparador procesa los motores uno por uno. Espera hasta el plazo indicado
en segundos por motor para obtener el candado y comprobar la memoria libre.
Comprueba la admisión de la imagen más grande antes de cargar pesos. Exige el
proveedor solicitado en cada lectura. Si falla alguna combinación, el proceso
termina con código distinto de cero. El campo `completo` solo cubre la selección
indicada. Para comparar equipos, comprueba las huellas por documento, porque
CUDA procesa primero las imágenes de mayor tamaño. El filtro opcional
`--max-mpx 2.5` excluye `escaneado_d4f`. Aplica el mismo filtro a todas las
pasadas que quieras comparar.

La mediana, el p95 y la primera lectura se informan por separado. El p95
usa el rango más próximo. Las tres lecturas de cada página comparten proceso.
El campo `pico_asignado_mib` procede del contador de tensores de PyTorch o
Paddle y excluye la memoria que el controlador y otras bibliotecas administran
por su cuenta. Un valor cero no acredita el uso de GPU.

### Perfil de RapidOCR

Para comprobar el proveedor real, proporciona una imagen con texto legible.
La sonda instrumentaliza las sesiones de RapidOCR 3.9.2 en un proceso temporal
y cuenta los nodos del perfil de ONNX Runtime. No conserva el texto ni el perfil.

```powershell
& $py -X utf8 scripts/sondar_ocr_cuda.py pagina.png
```

En el control PNG de `escaneado_d1`, la sonda registró 190 operaciones CUDA de
detección, 179 de clasificación y 181 de reconocimiento. Hubo además dos operaciones
de reconocimiento en CPU. La VRAM libre pasó de 6.634 a 5.729 MiB entre dos lecturas
globales. El pico y el consumo exclusivo del proceso siguen sin medirse.

En un PDF formado por `escaneado_d1` y `escaneado_d4`, la CLI conservó el orden y
rechazó sobrescribir el TXT. Con CUDA produjo 626 caracteres. Al quedar 1.360 MiB
libres, `auto` usó CPU con aviso y produjo 625. La petición obligatoria de CUDA
se rechazó por memoria insuficiente.

## Segunda medición en la RTX 5060 Laptop

Se usó la orden de comparación con tres repeticiones. Cada combinación procesó las
20 páginas completas, 60 lecturas en un trabajador por motor con reciclado sujeto
a la admisión de memoria. La ejecución CPU se midió por separado. Se compararon
las huellas de entrada por documento y se calculó el CER con acentos. Las cifras
de esta ronda tienen su propio control para evitar mezclar tiempos entre pasadas.

| Motor | CER medio | CER mediano | Mediana | p95 | Arranque |
|---|---:|---:|---:|---:|---:|
| RapidOCR CUDA | 9,00 % | 0,92 % | 380 ms | 464 ms | 8,29 s |
| PaddleOCR CUDA | 10,37 % | 1,51 % | 237 ms | 296 ms | 4,76 s |
| EasyOCR CUDA | 26,17 % | 20,55 % | 902 ms | 1.830 ms | 7,52 s |
| RapidOCR CPU | 9,01 % | 0,92 % | 1.718 ms | 2.656 ms | 2,12 s |

PaddleOCR 3.8.0 y PaddlePaddle 3.3.1 para CUDA 13 informaron el proveedor
`gpu:0` y un pico de 435 MiB de tensores. En la mediana por lectura PaddleOCR
tardó un 38 % menos que RapidOCR. RapidOCR obtuvo 1,37 puntos menos de CER medio.
PaddleOCR mejoró `escaneado_d4f` (0,50 % frente a 15,94 % en RapidOCR), pero
empeoró `escaneado_d5c` (27,52 % frente a 0,67 %). Cada uno de los tres motores
completó las 60 lecturas GPU sin resultados vacíos. La distancia de edición
por página se repitió en las tres lecturas de cada combinación.

EasyOCR 1.7.2 con PyTorch 2.9.1+cu130 y torchvision 0.24.1+cu130 cargó los
pesos del detector y del reconocedor en CUDA. PyTorch informó 3.320 MiB de
pico asignado. EasyOCR obtuvo menor CER que RapidOCR CUDA en `escaneado_d4a`
(0,34 % frente a 7,38 %) y `escaneado_d4e` (73,15 % frente a 77,52 %).
El error de esta última página amerita revisión manual con cualquiera de los dos.

### Tiempo del comando completo con RapidOCR

Se midió desde el lanzamiento de `python -m filex --raiz . ocr` hasta la salida
del proceso, incluyendo Ghostscript a 200 ppp, carga del motor y publicación del
TXT. Cada prueba usó un proceso nuevo con `--json` y dispositivo explícito.
Se alternaron CPU, CUDA, CUDA, CPU, CPU y CUDA. El segundo PDF repite cinco
veces las dos páginas del primero. Se comprobó el número de páginas y los
caracteres del TXT contra los metadatos de cada página en las doce ejecuciones.

| PDF | Mediana CPU | Mediana CUDA | Dispositivo más rápido |
|---|---:|---:|---|
| 2 páginas | 5,86 s | 6,28 s | CPU |
| 10 páginas | 20,09 s | 11,14 s | CUDA |

En este equipo resulta razonable usar CPU en documentos cortos y CUDA en lotes.
Dos tamaños de muestra no determinan el punto de cruce para otros documentos.
El modo automático aún decide por disponibilidad de memoria.

### Comando completo con los tres motores en CUDA

En una tanda independiente se ejecutó el mismo PDF de diez páginas con
`--motor` explícito en la sesión de Windows con acceso a los tres entornos
privados. Se verificaron el proveedor, las diez páginas y los recuentos
de caracteres contra el TXT en cada ejecución.

| Motor | Tres tiempos completos en segundos | Mediana |
|---|---|---:|
| PaddleOCR | 31,68 · 12,43 · 12,88 | 12,88 s |
| RapidOCR | 15,53 · 12,43 · 13,42 | 13,42 s |
| EasyOCR | 37,98 · 21,22 · 19,60 | 21,22 s |

Una ejecución adicional de RapidOCR fue rechazada antes de la inferencia por
quedar 5.263 MiB libres. Se repitió al recuperar el margen. Hubo variaciones de
carga y parte de la tanda coincidió con la suite local. La diferencia de
0,54 s entre las dos mejores medianas es pequeña frente a esa variación.
Se mantiene RapidOCR por defecto por su menor CER medio. PaddleOCR es una
alternativa para medir en lotes donde importe la rapidez de lectura.

## Banco sintético de 240 páginas

**MEDIDO el 22/12/2026.** El banco `sintetico-1` complementa el B11. Genera
240 textos diferentes en ocho plantillas, cada una combinada con seis condiciones
y cinco variantes. La variante 0 se reserva para desarrollo (48 páginas) y las
otras cuatro para evaluación (192). Comparten las plantillas y el vocabulario.
Estas páginas controladas no equivalen a 240 documentos reales independientes.
Se usan tres tipografías. Los textos y las alteraciones se generan con semillas
fijas. Las imágenes se eliminan al salir.

En Windows se usaron Arial, Times New Roman y Courier New, Pillow 13.0.0 y
FreeType 2.14.3. También se admiten las tres fuentes Liberation de Linux.
Un cambio de fuente o rasterizador puede modificar las imágenes. Compara por
documento las huellas de píxeles codificados y referencia antes de juntar resultados.
Se conservaron las mismas 240 huellas de entrada y referencia para cada motor.

```powershell
$py = ".\.venv-ocr\Scripts\python.exe"
& $py -X utf8 scripts/banco_ocr.py --grupo todos --motor rapidocr --motor paddleocr --motor easyocr --dispositivo cuda --esperar-gpu 300
```

El generador usa Pillow del entorno RapidOCR. Cada lectura ocurre en el entorno
del motor seleccionado. Con `--grupo desarrollo` se ejecutan 48 controles rápidos.
Para aislar una familia usa `--grupo evaluacion --tipo columnas`, por ejemplo.
El informe JSON incluye hashes, versiones, métricas por caso y por grupo.
El código de salida es distinto de cero si falla alguna combinación.

### Resultados de evaluación

Se hizo una lectura por página y motor en la RTX 5060 Laptop, en serie, con
otros trabajos de CPU en paralelo. Se completaron 720 lecturas sin cadenas
vacías. La mediana de tiempo usa las 240 páginas por motor y excluye arranque
y generación. El resto de la tabla corresponde a las 192 de evaluación.

| Motor CUDA | CER medio | Error de palabras | Páginas con todas las cifras exactas | Mediana por página |
|---|---:|---:|---:|---:|
| RapidOCR | 7,48 % | 9,90 % | 175/192 | 323 ms |
| PaddleOCR | 7,50 % | 9,97 % | 177/192 | 132 ms |
| EasyOCR | 13,67 % | 21,99 % | 63/192 | 319 ms |

El error de palabras usa la misma normalización acentuada que el CER. Las
cifras se cotejan por separado en orden de aparición, con signos, puntuación
decimal, fechas, horas y porcentajes. El recuento de páginas exactas exige que
coincida la secuencia completa. No comprueba la posición visual de cada cantidad.

| CER por familia, 24 páginas cada una | RapidOCR | PaddleOCR | EasyOCR |
|---|---:|---:|---:|
| Agenda | 0,00 % | 0,02 % | 7,91 % |
| Artículo | 0,52 % | 0,56 % | 7,14 % |
| Bilingüe | 0,02 % | 0,02 % | 9,38 % |
| Carta | 0,25 % | 0,29 % | 6,82 % |
| Dos columnas | 54,98 % | 54,98 % | 56,95 % |
| Factura | 0,08 % | 0,10 % | 3,99 % |
| Inventario | 0,30 % | 0,27 % | 5,39 % |
| Tabla | 3,73 % | 3,72 % | 11,81 % |

Las condiciones incluyen imagen limpia, reducción, inclinación de cuatro grados,
desenfoque, sombra y ruido. El promedio por página excluyendo los boletines de
dos columnas fue 0,70 %, 0,71 % y 7,49 %, respectivamente. Esta exclusión es un
diagnóstico posterior. La comparación principal conserva todas las páginas.

**MEDIDO en una segunda ejecución de las 24 páginas de columnas** con
`--grupo evaluacion --tipo columnas` y los mismos tres motores. La referencia
principal recorre cada columna de arriba abajo. Al evaluar las mismas lecturas
contra una referencia alternativa por filas, el CER bajó a 4,10 %, 4,10 % y
10,12 %. Este contraste identifica el orden de lectura como prioridad. No se
cambió la referencia original ni se reordenó la salida para mejorar el resultado.

### Orden de lectura por geometría

**MEDIDO · Ronda 1, 22/12/2026.** En [el trabajador](filex/sidecar.py) se
comparan los márgenes y alturas de las cajas de texto. Si hay dos grupos de
líneas separados y con recorrido vertical común, se lee primero la columna
izquierda y después la derecha, dejando encabezado y pie fuera del cuerpo.
Cuando faltan cajas, hay solapamiento o predominan celdas cortas o numéricas,
se conserva el orden que entrega el motor.

La referencia sigue leyendo por columnas. Las 24 páginas de evaluación tuvieron
las mismas huellas de imagen y de texto de referencia entre los tres motores.
La columna anterior reproduce la medición histórica de esta misma familia.

| Motor CUDA | CER anterior | CER actual | Error de palabras actual | Cifras exactas |
|---|---:|---:|---:|---:|
| RapidOCR | 54,98 % | 0,38 % | 2,28 % | 24/24 |
| PaddleOCR | 54,98 % | 5,75 % | 8,60 % | 23/24 |
| EasyOCR | 56,95 % | 33,20 % | 41,53 % | 16/24 |

**Evaluación completa de esta ronda** · Una lectura por motor en cada una de
las 192 páginas de evaluación. Coincidieron las huellas de las imágenes y las
referencias entre motores. Ninguna lectura quedó vacía.

| Motor CUDA | CER | Error de palabras | Páginas con todas las cifras exactas |
|---|---:|---:|---:|
| RapidOCR | 0,89 % | 2,22 % | 178/192 |
| PaddleOCR | 1,35 % | 2,84 % | 179/192 |
| EasyOCR | 10,26 % | 17,66 % | 66/192 |

**Cifras por familia** · Páginas donde la secuencia completa de cifras
coincidió con la referencia, incluidas fechas y signos. Cada grupo tiene 24
páginas. Un CER bajo puede ocultar errores en los importes o las cantidades.

| Familia | RapidOCR | PaddleOCR | EasyOCR |
|---|---:|---:|---:|
| Agenda | 23 | 24 | 5 |
| Artículo | 23 | 23 | 13 |
| Bilingüe | 24 | 24 | 9 |
| Carta | 24 | 24 | 2 |
| Dos columnas | 24 | 23 | 16 |
| Factura | 23 | 24 | 14 |
| Inventario | 16 | 15 | 0 |
| Tabla | 21 | 22 | 7 |

En inventarios, RapidOCR y PaddleOCR tuvieron un CER del 0,33 % y aun así
fallaron en al menos una cifra de ocho y nueve páginas respectivamente.
La siguiente validación debe incluir cantidades y códigos de inventario
con referencia independiente, además de importes en facturas.

**Reproducibilidad del banco** · Al cambiar el PATH del proceso generador,
Pillow 13.0.0 encontró RAQM y cambió la composición del texto. Las 192
referencias siguieron iguales, pero cambiaron las 192 imágenes. Se excluyeron
las lecturas con esos PNG. El banco ahora fija `ImageFont.Layout.BASIC` y
declara la composición en el informe. Con las mismas fuentes y FreeType,
las 192 huellas SHA-256 originales se reprodujeron tanto con RAQM disponible
como sin él. Comparar las huellas de imagen y referencia antes de reunir lotes.

**Efecto del orden con las mismas detecciones** · Para aislar el cambio,
cada imagen se procesó una sola vez por motor y se puntuó el texto antes
y después de reordenar las cajas. El CER anterior en esta prueba puede
diferir del histórico, que procede de otra ejecución.

| Motor CUDA | CER antes en columnas | CER después | Páginas que mejoran | Empeoran | Cifras exactas antes y después |
|---|---:|---:|---:|---:|---:|
| RapidOCR | 54,94 % | 0,38 % | 24/24 | 0 | 22 → 24 |
| PaddleOCR | 54,96 % | 5,75 % | 22/24 | 0 | 21 → 23 |
| EasyOCR | 56,34 % | 33,20 % | 11/24 | 0 | 16 → 16 |

Las demás páginas de columnas quedaron idénticas. En los tres motores se
conservó exactamente el texto de las otras 168 páginas, 144 de una columna
y 24 tablas. Las 576 lecturas tuvieron texto. La comparación de RapidOCR y
EasyOCR se completó en lotes tras varias esperas por memoria de GPU. Se
comprobaron las huellas originales de cada imagen y referencia y se reunió
una sola lectura por motor y página.

| Motor CUDA | CER global antes → después | Error global de palabras antes → después |
|---|---:|---:|
| RapidOCR | 7,71 % → 0,89 % | 10,20 % → 2,22 % |
| PaddleOCR | 7,50 % → 1,35 % | 10,05 % → 2,84 % |
| EasyOCR | 13,15 % → 10,26 % | 21,06 % → 17,66 % |

El control
de EasyOCR en CPU reprodujo los dos CER y los 11 cambios en estas 24 páginas.
Su error de palabras después del cambio fue 41,67 % en CPU.

El primer intento de PaddleOCR se interrumpió en
`factura-desenfoque-4`. El motivo quedó indeterminado. La repetición en CUDA
y el control en CPU leyeron los 157 caracteres de esa página sin errores.
El comparador ya distingue admisión, inferencia, proveedor y respuesta inválida.

En desarrollo, RapidOCR pasó de 56,12 % a 0,18 % de CER en seis páginas de
columnas. Las métricas de las otras 42 páginas se mantuvieron página por página,
incluidas las seis tablas. Al comparar con la tabla histórica, cambiaron
algunos resultados en páginas ruidosas. En tres de ellas el control de CPU
reprodujo los errores incluso antes de reordenar las líneas.
No se usaron los tiempos de esta ronda para comparar
rendimiento porque el equipo ejecutaba otras tareas.

```powershell
$py = ".\.venv-ocr\Scripts\python.exe"
& $py -X utf8 scripts/banco_ocr.py --grupo evaluacion --tipo columnas --motor rapidocr --motor paddleocr --motor easyocr --dispositivo cuda --esperar-gpu 300
& $py -X utf8 scripts/banco_ocr.py --grupo evaluacion --motor rapidocr --motor paddleocr --motor easyocr --dispositivo cuda --esperar-gpu 300
foreach ($motor in "rapidocr","paddleocr","easyocr") {
    & $py -X utf8 scripts/auditar_orden_ocr.py --grupo evaluacion --motor $motor --dispositivo cuda --esperar-gpu 300
}
```

**PENDIENTE** · Confirmar en documentos reales. Una tabla de dos columnas con
frases largas en ambas celdas puede parecer un artículo. Las páginas con
tres columnas o secciones entrelazadas requieren controles adicionales.

## C2 · Pliegos históricos de FoNDUE

El conjunto [FoNDUE Spanish chapbooks](https://github.com/DesenrollandoElCordel/FoNDUE-Spanish-chapbooks-Dataset/tree/7a8f90bc654bf4ca6d7cd7ee5a03623a42bbc70d)
de Desenrollando el Cordel (Universidad de Ginebra, CC0) ofrece escaneos reales
del siglo XIX con transcripciones corregidas manualmente por sus autores.
Se reservó la totalidad de [test](https://github.com/DesenrollandoElCordel/FoNDUE-Spanish-chapbooks-Dataset/blob/7a8f90bc654bf4ca6d7cd7ee5a03623a42bbc70d/Split/test.txt)
antes de medir la revisión `786d22e` de FileX. Son **cuatro pliegos**, tres en
castellano (14 páginas) y uno en catalán (4 páginas). Son independientes de
B11 y del banco sintético. No se conoce el material de entrenamiento completo
de los motores. Las páginas de un mismo pliego comparten tipografía y disposición.
Las 1.159 líneas contienen 27.714 caracteres y 5.466 palabras normalizados.

Se validaron nombres y dimensiones contra cada XML de `Data/Groundtruth`.
La referencia sigue las líneas en el orden de ALTO, incluidas las cifras de
paginación. Se conserva la ortografía de época. El evaluador comprueba la
huella conjunta de los 36 originales antes de decodificarlos. Convierte a PNG
RGB a tamaño nativo, sin recortar ni corregir el contraste. Los PNG son
temporales. El JSON local guarda huellas, versiones y recuentos por página.
Omite texto, coordenadas y rutas. No se versionan los datos descargados.

### Medición en CPU

Una inferencia por página. El CER y el WER son medias por página de la
distancia de edición dividida por la longitud de la referencia en caracteres
o palabras. Se normaliza a NFC y minúsculas, sustituyendo puntuación y
separadores por un espacio. Se retienen letras y números Unicode para conservar
también la grafía catalana. La normalización difiere de la de B11.

Para las cifras y las palabras con `áéíóúàèòïüñ` se suman las distancias de
edición por página entre secuencias de elementos completos. Las inserciones
cuentan incluso en páginas sin cifras. Un error en otra letra de una palabra
acentuada también cuenta. La fecha se comprueba como frase completa normalizada
en la primera página de Moreno 026. Las cifras son sobre todo numeración
editorial. Un único ejemplo de fecha no basta para estimar fiabilidad en
facturas o formularios. Las lecturas vacías incluyen cadenas de espacios.

**Ronda 4, 22/12/2026.** Con Pillow 13.0.0 se verificaron las mismas 18
huellas de PNG, JPEG, XML y referencia en ambos informes. Se comprobaron los
proveedores CPU y las 36 lecturas, una por página y motor. El primer arranque
de Tesseract en el entorno restringido no pudo acceder a Python 3.12 y no
produjo lecturas. El lote se ejecutó con acceso al intérprete del entorno
`.venv-ocr-tess`. Las pruebas coincidieron con otras cargas del equipo.

**Ronda 5, 22/12/2026.** Se iniciaron dos pasadas independientes sobre los
18 originales con cuatro hilos por motor. EasyOCR requirió acceso al Python
3.12 de su entorno. El primer intento falló antes de leer páginas. PaddleOCR
y EasyOCR completaron las 18 lecturas en CPU cada uno. Se verificaron las huellas de JPEG, XML,
PNG y referencia contra la ronda 4. Las pasadas coincidieron con otras cargas,
por lo que se comparan las lecturas sin clasificar los motores por velocidad.

| Motor CPU | CER medio | CER mediano | WER medio | Ediciones en cifras (17) | Ediciones en palabras con diacríticos (659) | Fecha exacta | Vacías |
|---|---:|---:|---:|---:|---:|---:|---:|
| RapidOCR Small + R6, ONNX Runtime 1.29.0 | 45,78 % | 65,66 % | 58,77 % | 20 | 421 | 1/1 | 0/18 |
| Tesseract 5.5.0, spa+eng | 21,44 % | 3,11 % | 33,20 % | 86 | 241 | 1/1 | 0/18 |
| PaddleOCR, PP-OCRv6 small, PaddlePaddle 3.3.1 | 46,75 % | 65,64 % | 60,19 % | 35 | 420 | 1/1 | 0/18 |
| EasyOCR 1.7.2 | 70,50 % | 71,12 % | 91,74 % | 159 | 518 | 1/1 | 0/18 |

| Motor CPU | CER castellano (14) | WER castellano (14) | CER catalán (4) | WER catalán (4) |
|---|---:|---:|---:|---:|
| RapidOCR | 40,78 % | 52,17 % | 63,30 % | 81,90 % |
| Tesseract | 19,86 % | 31,81 % | 26,97 % | 38,07 % |
| PaddleOCR | 42,05 % | 53,93 % | 63,19 % | 82,09 % |
| EasyOCR | 71,48 % | 93,15 % | 67,05 % | 86,80 % |

En esta colección de impresos a dos columnas, Tesseract tuvo el menor error
medio de caracteres y palabras. RapidOCR tuvo menos ediciones de cifras.
El CER superó el 50 % en 12 páginas con RapidOCR, 12 con PaddleOCR, 4 con
Tesseract y 17 con EasyOCR. La peor página de los cuatro fue `Moreno_292_1`
(83,74 %, 99,76 %, 101,46 % y 113,59 %, respectivamente). Las inserciones
pueden elevar la distancia por encima del tamaño de la referencia.
El CER de `Moreno_078_2` fue 71,9 % con RapidOCR y 1,5 % con Tesseract. Conviene revisar
el orden de lectura en estas páginas. La distancia por sí sola no distingue
entre líneas desordenadas y errores de reconocimiento. Esta muestra no
justifica cambiar el motor predeterminado para todos los documentos.

### Controles de orientación

Se tomaron las cuatro portadas de los originales como control a 0°. Se midieron
por separado tras girarlas 90°, 180° y 270° en sentido antihorario. Cada
fila compara las mismas cuatro referencias. Se verificaron las huellas de
entrada entre motores por cada ángulo. No hubo lecturas vacías.

| Giro | CER RapidOCR | WER RapidOCR | CER Tesseract | WER Tesseract |
|---|---:|---:|---:|---:|
| 0° | 49,88 % | 61,99 % | 60,81 % | 90,99 % |
| 90° | 68,31 % | 91,64 % | 77,04 % | 110,20 % |
| 180° | 69,20 % | 96,44 % | 83,47 % | 125,72 % |
| 270° | 69,15 % | 92,75 % | 41,77 % | 59,57 % |

En las portadas el resultado depende del giro. El descenso de CER de
Tesseract a 270° se concentra en `Varios_105_1` (55,65 % a 5,54 %) y
`Moreno_292_1` (101,46 % a 74,76 %). Cuatro portadas no permiten elegir
una rotación común para los documentos de entrada.

**Control de página blanca.** La colección de pliegos carece de páginas en
blanco. Se interrumpió la primera prueba auxiliar para liberar memoria.
Tras los lotes principales, se pasó un PNG RGB blanco uniforme de 640 × 900
píxeles por `filex.ocr._leer` en CPU, de un motor a la vez. Los cuatro
devolvieron cero caracteres y el aviso «página sin texto reconocido».
Estas cuatro lecturas sintéticas se excluyen de las métricas de FoNDUE.

**Seguimiento.** Los giros de PaddleOCR y EasyOCR se midieron en R10.
Reservar
escaneos vacíos con ruido y documentos con fechas, importes y códigos de
inventario para evaluar el uso administrativo.

### Reproducción

El evaluador escribe el informe al final de cada pasada. Si falla una lectura,
el JSON puede contener filas previas con `completo=false`. Para comparar un
motor en los originales se exige `completo=true`, 18 documentos distintos en
el orden previsto, una lectura por documento, proveedor CPU y las mismas
huellas de JPEG, XML, PNG y referencia que en la ronda 4.

Desde PowerShell, con los entornos OCR locales ya preparados, esta descarga
opcional guarda solo los 18 JPEG y sus 18 XML en una carpeta temporal nueva
(13,9 MB). El evaluador también acepta una copia local de `Data/Groundtruth`.
No requiere conexión para medir.

```powershell
$rev = '7a8f90bc654bf4ca6d7cd7ee5a03623a42bbc70d'
$url = "https://raw.githubusercontent.com/DesenrollandoElCordel/FoNDUE-Spanish-chapbooks-Dataset/$rev/Data/Groundtruth"
$dir = (New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))).FullName
$pliegos = [ordered]@{Moreno_026=8; Moreno_078=4; Moreno_292=2; Varios_105=4}
foreach ($pliego in $pliegos.Keys) {
    $ext = if ($pliego -eq 'Moreno_292') { 'jpeg' } else { 'jpg' }
    foreach ($pagina in 1..$pliegos[$pliego]) {
        foreach ($tipo in @($ext, 'xml')) {
            $nombre = "${pliego}_$pagina.$tipo"
            Invoke-WebRequest -UseBasicParsing "$url/$nombre" -OutFile (Join-Path $dir $nombre)
        }
    }
}
$py = ".\.venv-ocr\Scripts\python.exe"
foreach ($giro in @(0,90,180,270)) {
    & $py -X utf8 scripts/evaluar_ocr_real.py $dir --giro $giro --motor rapidocr --motor tesseract
    if ($LASTEXITCODE) { throw "Evaluación incompleta con giro de $giro grados" }
}
foreach ($motor in @("paddleocr","easyocr")) {
    & $py -X utf8 scripts/evaluar_ocr_real.py $dir --motor $motor --giro 0
    if ($LASTEXITCODE) { throw "Evaluación incompleta de $motor" }
}
& $py -X utf8 -m unittest pruebas.test_ocr_real
```

Conserva solo los argumentos `--motor` que correspondan a entornos instalados.
Con giro cero se miden los 18 originales. Con otros giros se usan únicamente
las cuatro portadas rotadas en sentido antihorario. Estos controles derivados
se informan aparte y no aumentan el tamaño de la muestra real.

## Ronda 6 · Cifras y orden en dos tablas históricas

**Medición en CPU del 22/12/2026.** Se usaron dos recortes reales de
[A Century of Population Growth, U.S. Census Bureau, junio de 1909](https://www.census.gov/library/publications/1909/decennial/century-populaton-growth.html).
Son las tablas 11 y 12 del [capítulo IV](https://www2.census.gov/library/publications/1909/decennial/century-populaton-growth-part05.pdf#page=7),
páginas impresas 57 y 58, páginas 7 y 8 del PDF. Solo se usaron datos
agregados de New England y Middle states. Cada bloque incluye diez estados
y dos filas regionales, sin encabezados. El primero muestra población en
doce censos de 1790 a 1900. El segundo muestra densidad en 1790 y 1900.

Las 168 cantidades se transcribieron visualmente antes de ejecutar los motores.
Los 24 subtotales de población se comprobaron sumando los estados de cada
región y década. Las densidades no se suman. El [evaluador](scripts/evaluar_tablas_ocr.py)
verifica la huella del PDF antes de rasterizar en gris a 300 ppp. Recorta
los bloques y enmascara los bordes oblicuos de la tabla 11 sin enderezarla.
Los cuatro controles adicionales aíslan cada fila regional en la misma imagen.

| Bloque | Motor CPU | Cifras leídas | Presentes | En orden | Etiquetas únicas | Filas exactas |
|---|---|---:|---:|---:|---:|---:|
| Población | RapidOCR | 145 | 140/144 | 56/144 | 12/12 | 2/12 |
| Población | Tesseract | 162 | 70/144 | 70/144 | 8/12 | 0/12 |
| Densidad | RapidOCR | 24 | 22/24 | 22/24 | 12/12 | 10/12 |
| Densidad | Tesseract | 14 | 10/24 | 10/24 | 5/12 | 0/12 |

Las cifras se extraen con el patrón del [banco sintético](scripts/banco_ocr.py).
Se respetan signos, comas de millares y puntos decimales. Un espacio dentro
de una cifra puede dividirla. «Presentes» cuenta coincidencias de cantidades
completas, limitadas a las repeticiones de la referencia. «En orden» mide
la subsecuencia común más larga, de izquierda a derecha y de arriba abajo.
Puede omitir inserciones y no exige que el nombre de fila sea correcto.

Una fila exacta exige que su etiqueta aparezca una sola vez y que todas las
cifras desde ella hasta la siguiente etiqueta reconocida o el final coincidan
en cantidad, contenido y orden. Se ignoran mayúsculas y espacios repetidos.
Una etiqueta perdida puede perjudicar a la fila anterior. El criterio permite
filas completas desplazadas. El JSON indica por separado si las etiquetas
aparecen en el orden esperado y da el detalle por fila en orden de referencia.
La evaluación usa texto plano y no verifica coordenadas de celdas.

En población, las dos únicas filas exactas de RapidOCR fueron los subtotales.
Al **aislar las filas regionales** conservó 22/24 cifras en orden y una de
las dos filas completas. Tesseract conservó 9/24 y ninguna fila completa.
En los controles de densidad se conservaron 4/4 y 0/4 cifras en orden,
respectivamente. Estos controles reutilizan los bloques y no amplían la
muestra. El CER auxiliar que devuelve el comparador combina bloques y
controles y no mide la asociación entre filas y cantidades.

Se verificaron las seis huellas de imagen y referencia entre motores y los
proveedores CPU de RapidOCR Small + R6 (ONNX Runtime 1.29.0) y Tesseract
5.5.0 (spa+eng). Las doce lecturas devolvieron texto. El primer arranque
de Tesseract falló por falta de acceso a Python 3.12 en el entorno restringido.
Se repitió solo ese motor con acceso a su intérprete. Se usaron Ghostscript
10.08.0 y Pillow 13.0.0. Hubo otras cargas en el equipo.

**Límite.** La diferencia entre 140 cifras presentes y 56 en orden muestra
por qué conviene revisar la asignación a filas al reutilizar el TXT. Son dos
fragmentos de un solo libro en inglés, transcritos sin segunda anotación
independiente. Quedan pendientes inventarios reales en castellano, códigos
alfanuméricos, importes y fechas. Este ensayo no certifica esos usos.

### Ensayo de orden por filas

Al ver los errores de orden se probó una variante para tablas conocidas.
El [ensayo](scripts/ensayar_filas_ocr.py) estima la inclinación a partir
de pares de cajas y agrupa sus centros por altura. Dentro de cada fila
ordena de izquierda a derecha. Ambos resultados usan una única lectura de
RapidOCR en CPU por bloque. Se comprobó que mantienen las mismas líneas,
incluidas las repeticiones, y que el orden habitual reproduce las métricas
de la primera medición sobre las mismas imágenes.

| Bloque | Cantidades presentes | En orden habitual → por filas | Filas exactas habituales → por filas |
|---|---:|---:|---:|
| Población | 140/144 | 56 → 140 | 2 → 9 de 12 |
| Densidad | 22/24 | 22 → 22 | 10 → 10 de 12 |

Se reutilizaron los dos bloques tras observar sus errores. El resultado
es exploratorio y no cambia el TXT de producción. La variante presupone
filas horizontales con poca inclinación. Falta contrastarla en tablas
reservadas de otros documentos, comprobar importes, celdas vacías y
renglones partidos, y detectar cuándo conviene conservar la lectura por
columnas en prosa.

### Repetir el ensayo de tablas

La descarga opcional es de 2,77 MB. El ensayo admite una copia local del
capítulo y se ejecuta sin red en los entornos OCR ya preparados. De forma
predeterminada ejecuta Tesseract y después RapidOCR. Para medirlos por
separado añade `--motor tesseract` o `--motor rapidocr`. Al comparar informes
exige `completo=true` en cada motor y las mismas seis entradas en `muestras`.

```powershell
$pdf = Join-Path $env:TEMP ("censo-" + [guid]::NewGuid().ToString() + ".pdf")
Invoke-WebRequest -UseBasicParsing "https://www2.census.gov/library/publications/1909/decennial/century-populaton-growth-part05.pdf" -OutFile $pdf
$py = ".\.venv-ocr\Scripts\python.exe"
$env:OMP_THREAD_LIMIT = "4"
& $py -X utf8 scripts/evaluar_tablas_ocr.py $pdf
if ($LASTEXITCODE) { throw "Ensayo de tablas incompleto" }
& $py -X utf8 -m unittest pruebas.test_tablas_ocr
$informe = Join-Path $env:TEMP ("filas-" + [guid]::NewGuid().ToString() + ".json")
& $py -X utf8 -m scripts.ensayar_filas_ocr $pdf $informe --gs .\.venv-motores\Library\bin\gswin64c.exe
```

## Ronda 7 · Inventarios en castellano y prosa a dos columnas

El 23/12/2026 se reservaron los inventarios de Bienes Nacionales de República
Dominicana de [marzo de 2019, página 4](https://wp.bn.gob.do/wp-content/uploads/2024/05/Inventario-de-Almacen-Enero-Marzo-2019.pdf#page=4)
y [marzo de 2024, página 2](https://wp.bn.gob.do/wp-content/uploads/2024/05/Inventario-de-Almacen-Enero-Marzo-2024.pdf#page=2).
El [ensayo](scripts/evaluar_r7_ocr.py) verifica las huellas SHA-256 de los dos
PDF y de las 101 filas de texto nativo extraídas con Ghostscript antes de
ejecutar el OCR. Se fijaron los recortes y las divisiones de la tabla por
inspección visual. Se excluyeron cabeceras, totales y pies de página.
Ambos informes proceden del mismo organismo y tienen diseños similares.
Son documentos digitales rasterizados a 300 ppp, sin ruido de escáner.

Cada recorte pasa una vez por RapidOCR en CPU. Se comparan el orden habitual
y el ensayo por filas de la ronda 6 sin cambiar sus reglas. Se verifica que
ambos devuelven las mismas cajas, incluidas las repeticiones. La cuadrícula
de referencia solo interviene al puntuar. Se asigna cada caja por su centro
y se exige una caja por celda ocupada con texto idéntico, incluidos espacios,
signos y ceros iniciales. Una caja fusionada o partida puede penalizar el
resultado aunque sus caracteres sean correctos. Una fila exacta exige las
ocho celdas contiguas y en orden, incluida la descripción del producto.
El recuento de celdas en orden usa la subsecuencia común más larga de
posiciones exactas y distingue valores repetidos.

| Inventario | Filas exactas habitual → por filas | Celdas exactas en orden habitual → por filas | Fechas | Códigos | Cantidades | Importes |
|---|---:|---:|---:|---:|---:|---:|
| Marzo 2019 | 43 → 43 de 52 | 407 → 407 de 416 | 104/104 | 52/52 | 52/52 | 104/104 |
| Marzo 2024 | 46 → 46 de 49 | 389 → 389 de 392 | 98/98 | 49/49 | 49/49 | 98/98 |

Los dos órdenes empatan en 89 de 101 filas. Las 12 diferencias corresponden
a descripciones de producto. En 2024 hubo 395 cajas para 392 celdas.
Las fechas, códigos, cantidades e importes coincidieron en ambos órdenes.
Se midió con RapidOCR 3.9.2, ONNX Runtime 1.29.0, Ghostscript 10.08.0 y
Pillow 13.0.0.

En el inventario sintético, ambos órdenes conservaron las seis filas de
cuatro columnas, con 19 celdas ocupadas exactas y ninguna caja en los cinco
huecos. El TXT no marca las columnas vacías. En la prosa sintética el orden
habitual conservó la secuencia de las ocho posiciones por columnas. La
variante por filas la alteró. Solo cuatro líneas coincidieron literalmente
con la referencia y la subsecuencia de líneas exactas en orden bajó de
cuatro a tres. Se mantiene el orden habitual en producción. Queda por probar
un inventario escaneado de otra entidad con celdas partidas o vacías.

### Repetir la medición de inventarios

Desde la raíz del clon, con los entornos locales de OCR y Ghostscript
preparados, se descargan 720 kB solo si faltan los PDF. El informe incluye
huellas, versiones y recuentos sin conservar el texto de las lecturas.

```powershell
$dir = ".filex-cache/r7-ocr"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$base = "https://wp.bn.gob.do/wp-content/uploads/2024/05/Inventario-de-Almacen-Enero-Marzo-"
if (!(Test-Path "$dir/bn.pdf")) { Invoke-WebRequest -UseBasicParsing ($base + "2019.pdf") -OutFile "$dir/bn.pdf" }
if (!(Test-Path "$dir/bn24.pdf")) { Invoke-WebRequest -UseBasicParsing ($base + "2024.pdf") -OutFile "$dir/bn24.pdf" }
$py = ".\.venv-ocr\Scripts\python.exe"
$env:OMP_THREAD_LIMIT = "4"
& $py -X utf8 -m scripts.evaluar_r7_ocr "$dir/bn.pdf" "$dir/bn24.pdf" "$dir/resultado.json" --gs .\.venv-motores\Library\bin\gswin64c.exe
if ($LASTEXITCODE) { throw "Ensayo R7 incompleto" }
& $py -X utf8 -m unittest pruebas.test_ocr_r7 pruebas.test_tablas_ocr
```

## Ronda 8 · Inventario escaneado y orden de prosa

El 23/12/2026 se tomó la primera página del
[inventario de julio de 2018 de la Dirección General de Ganadería de República Dominicana](https://ganaderia.portales-dev.ogtic.gob.do/wp-content/uploads/2026/05/Inventario-en-Almacn-Julio-2018.pdf#page=1).
Es un escaneo de CamScanner. Se reservaron las 13 primeras filas, por encima
del sello y la firma. Para prosa en inglés se eligieron dos recortes de las
páginas 1 y 9 del [capítulo IV del censo de 1909](https://www2.census.gov/library/publications/1909/decennial/century-populaton-growth-part05.pdf).
El PDF ya se usó para las tablas de la ronda 6 en otra página.

El [ensayo R8](scripts/evaluar_r8_ocr.py) comprueba los SHA-256 de los PDF
y ejecuta RapidOCR una vez por recorte en CPU. Se usan las mismas cajas en
ambos órdenes, sin ajustar reglas. Las divisiones de la cuadrícula y las
cifras se tomaron por inspección visual. Las 13 multiplicaciones de cantidad
por precio coinciden con sus totales al comprobarlas con decimales.

| Recorte | Posiciones ocupadas | En orden habitual | En orden por filas | Partidas | Ausentes |
|---|---:|---:|---:|---:|---:|
| Ganadería a 400 ppp | 117 | 117 | 117 | 0 | 0 |
| Prosa a dos columnas, p. 1 a 300 ppp | 16 | 16 | 9 | 0 | 0 |
| Prosa a una columna, p. 9 a 300 ppp | 13 | 13 | 13 | 0 | 0 |

La tabla mide la subsecuencia común más larga de **posiciones**, incluso si
el texto tiene errores. Se espera el orden por filas para el inventario y
por columnas para la prosa. El centro de cada caja se asigna a una posición
solo al puntuar. Dos o más centros en la misma posición ocupada cuentan como
una celda partida, aunque también podrían indicar una duplicación.
Los [controles](pruebas/test_ocr_r8.py) simulan una partición, un hueco
ocupado, una omisión y una caja fuera de la cuadrícula.

En ambos órdenes se leyeron literalmente y en secuencia los 13 códigos
institucionales, 26 importes (precios y totales), 26 fechas, 13 cantidades
y 13 existencias. Se exigió una única caja por valor, incluidos signos y
separadores. La columna de códigos de Bienes Nacionales tenía 13 huecos y
ninguno recibió caja. El TXT sigue sin señalar los huecos. De las
descripciones, las unidades y la prosa solo se evaluó la posición.

Se conserva el orden habitual en producción. En esta muestra, ordenar por
filas intercaló las dos columnas de prosa y no mejoró la tabla. Quedan por
medir huecos intercalados en una misma columna, celdas de varias líneas y
particiones reales en otros escaneos.

### Repetir la medición R8

Se usaron RapidOCR 3.9.2, PP-OCRv6 small + R6, ONNX Runtime 1.29.0 con
`CPUExecutionProvider`, Ghostscript 10.08.0 y Pillow 13.0.0. El JSON incluye
versiones, huellas, recortes y recuentos, sin texto de las lecturas.

```powershell
$dir = ".filex-cache/r8-ocr"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$ganaderia = "https://ganaderia.portales-dev.ogtic.gob.do/wp-content/uploads/2026/05/Inventario-en-Almacn-Julio-2018.pdf"
$censo = ".filex-cache/r6-ocr/censo.pdf"
if (!(Test-Path "$dir/ganaderia.pdf")) { Invoke-WebRequest -UseBasicParsing $ganaderia -OutFile "$dir/ganaderia.pdf" }
if (!(Test-Path $censo)) {
    $censo = "$dir/censo.pdf"
    if (!(Test-Path $censo)) { Invoke-WebRequest -UseBasicParsing "https://www2.census.gov/library/publications/1909/decennial/century-populaton-growth-part05.pdf" -OutFile $censo }
}
$py = ".\.venv-ocr\Scripts\python.exe"
$env:OMP_THREAD_LIMIT = "4"
& $py -X utf8 -m scripts.evaluar_r8_ocr "$dir/ganaderia.pdf" $censo "$dir/informe.json" --gs .\.venv-motores\Library\bin\gswin64c.exe
if ($LASTEXITCODE) { throw "Ensayo R8 incompleto" }
& $py -X utf8 -m unittest pruebas.test_ocr_r8 pruebas.test_ocr_r7 pruebas.test_tablas_ocr
```

## Ronda 9 · Cifras partidas, etiquetas multilínea y huecos entre códigos

El 23/12/2026 se ampliaron los controles con tres recortes sin solapamiento
con las tablas anteriores. Se usaron los dos PDF de R8. El
[ensayo R9](scripts/evaluar_r9_ocr.py) vuelve a comprobar sus huellas y usa
las mismas cajas en ambos órdenes. La referencia se transcribió visualmente.
La selección fue exploratoria, incluida la búsqueda de particiones reales.

| Recorte | Posiciones esperadas | En orden habitual | Por filas | Con varias cajas | Sin caja |
|---|---:|---:|---:|---:|---:|
| Ganadería, p. 3 a 400 ppp | 133 | 133 | 133 | 0 | 0 |
| Censo, tabla 11, sur, p. 7 a 300 ppp | 37 | 37 | 37 | 1 | 0 |
| Censo, tabla 8, p. 4 a 300 ppp | 84 | 73 | 73 | 14 | 11 |
| Prosa a dos columnas de R8, p. 1 a 300 ppp | 16 | 16 | 9 | 0 | 0 |

El orden se mide con la subsecuencia común más larga de posiciones de R8.
Los rótulos de Maryland y Virginia ocupan dos líneas cada uno. Cada línea
tiene su propia posición antes de las cifras, sin añadir huecos ficticios.
Las cifras se comparan literalmente, incluidos separadores y ceros iniciales.
Se exige una sola caja para acreditar un acierto.

- **Inventario.** En las 14 primeras filas, ambos órdenes conservaron las
  28 fechas, los 21 códigos, las 14 cantidades y las 14 existencias. De
  28 importes acertaron 26. En dos, una coma se leyó como punto. Se respetó
  el total impreso de la fila 10 (`26,599.98`) en la referencia aunque
  4 × 6.650,00 da 26.600,00. Ninguno de los siete huecos de Bienes Nacionales
  recibió caja, incluidos los dos entre los códigos de las filas 8 y 11.
- **Población.** Se acertaron 25 de las 28 cifras de 1790 a 1820. Aunque
  las 37 posiciones aparecen en orden, hay 38 cajas. Un centro adicional
  cayó en una posición numérica. La coincidencia de la subsecuencia no
  garantiza una lectura limpia.
- **Superficie.** Se midió el orden de siete columnas y la exactitud de
  los años y totales. Faltaron 11 años y el restante se leyó mal. Ninguno
  de los 12 totales fue exacto en una sola caja. Nueve tenían varias cajas.
  Solo uno se recuperó al concatenar los textos en el orden de lectura
  (`820,` y `377` en la fila de 1800). Esta comprobación usa la cuadrícula
  de referencia y no modifica la salida. Varias cajas también pueden
  indicar ruido o duplicaciones, como comprueban los
  [controles sin motor](pruebas/test_ocr_r9.py).

El control de prosa vuelve a perder siete posiciones por filas. Se mantiene
el orden habitual. El TXT sigue sin identificar huecos ni reconstruir celdas.

### Repetir la medición R9

Se usaron las versiones de R8 y el proveedor de CPU. Con los PDF descargados
según la sección anterior, ejecuta lo siguiente en PowerShell desde la raíz del clon.

```powershell
$dir = ".filex-cache/r9-ocr"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$censo = ".filex-cache/r6-ocr/censo.pdf"
if (!(Test-Path $censo)) { $censo = ".filex-cache/r8-ocr/censo.pdf" }
$py = ".\.venv-ocr\Scripts\python.exe"
$env:OMP_THREAD_LIMIT = "4"
& $py -X utf8 -m scripts.evaluar_r9_ocr .filex-cache/r8-ocr/ganaderia.pdf $censo "$dir/informe.json" --gs .\.venv-motores\Library\bin\gswin64c.exe
if ($LASTEXITCODE) { throw "Ensayo R9 incompleto" }
& $py -X utf8 -m unittest pruebas.test_ocr_r9 pruebas.test_ocr_r8 pruebas.test_ocr_r7 pruebas.test_tablas_ocr
```

## Ronda 11 · OCR en CPU

**MEDIDO · 23/12/2026.** El banco ejecutó un arranque, una primera lectura
y dos lecturas en caliente por motor y documento. Las celdas muestran la mediana
en caliente en segundos y la RSS máxima muestreada en MiB, incluidos los hijos.
Se usaron los pesos locales. Las 27 lecturas de las nueve series completas
devolvieron texto. Hubo otras conversiones en el equipo durante las pruebas.

| Motor | escaneado_d2 | escaneado_d1 | escaneado_d4f |
|---|---:|---:|---:|
| RapidOCR | 3,68 / 230 | 6,67 / 362 | 21,97 / 680 |
| PaddleOCR | 7,51 / 526 | 12,71 / 731 | 37,25 / 1337 |
| EasyOCR | 6,03 / 1185 | 14,32 / 1797 | 89,67 / 4366 |

El intento inicial agotó el plazo conjunto de 480 s en EasyOCR con d4f.
La celda recoge la repetición de ese documento con plazo propio de 360 s.
Los informes están en `.filex-cache/r11/prueba-ocr.json` y `easy-d4f.json`.
Para repetir, usar `scripts/medir_rendimiento_ocr.py` con `--lotes 1 --lecturas 2`
y un `--motor nombre=python` por entorno. El intérprete del banco requiere psutil.

**PENDIENTE.** Medir sin carga los lotes de 1, 10 y 50 páginas y veinte
lecturas en caliente de cada tamaño. La muestra corta sólo confirma que los
tres motores procesan los documentos. No permite comparar percentiles con R10.

**CLI.** La prueba de dos páginas comprueba el orden de las cifras al extraer
la nueva capa de texto y la protección de una salida ya existente. Con el
escaneo d2 del corpus a 100 ppp se releyeron 297 caracteres. Falta validar
selección manual y geometría en documentos de otras fuentes. Los modos
`--por-filas` y `--completar-texto` se activan a petición. Los ejemplos y
límites se detallan en [la guía](GUIA-DE-USO.md#6-ocr-experimental).

**MEDIDO · Inventario de R8.** Con `--motor tesseract --paginas 1 --forzar-ocr`
se generaron tres PDF buscables del mismo original. Ghostscript extrajo la
capa de texto completa. Se buscaron los 13 totales de la referencia de
[Ganadería](scripts/evaluar_r8_ocr.py) como cadenas completas, sin otros
dígitos, comas ni puntos contiguos.

| Resolución | Caracteres extraídos | Importes presentes | Exactos en su celda |
|---|---:|---:|---:|
| 200 ppp | 8.724 | 5/13 | 2/13 |
| 300 ppp | 9.503 | 11/13 | 11/13 |
| 400 ppp | 7.837 | 13/13 | 13/13 |

Para la última columna se usó `txtwrite` con `-dTextFormat=0`. Se proyectó
el centro de cada `bbox` a la rejilla de R8 a 400 ppp y se exigió un solo
fragmento con el valor exacto en la fila y columna de importe. La coincidencia
en un visor y la calidad de las demás filas siguen sin medirse.
En el recorte reservado de 13 filas a 400 ppp,
RapidOCR conservó el orden de las 117 cajas y las 26 cifras de precio e
importe tanto en el modo habitual como con el algoritmo de `--por-filas`.
Las 13 celdas vacías quedaron sin caja. La prueba se limita a un inventario.

## Ronda 10 · OCR en CPU

El 23/12/2026 se compararon los giros de la portada `Moreno_078_1` con el
control sin rotar de R5. Se comprobaron las huellas de los originales,
las referencias y las imágenes giradas. Los ángulos son antihorarios.
La muestra de un solo documento impide generalizar a otras páginas.

| Giro | EasyOCR CER / WER | PaddleOCR CER / WER |
|---|---|---|
| 0° | 57,55 % / 82,18 % | 61,22 % / 81,19 % |
| 90° | 85,10 % / 100,00 % | 69,59 % / 99,01 % |
| 180° | 77,35 % / 102,97 % | 69,39 % / 98,02 % |
| 270° | 86,53 % / 100,00 % | 69,59 % / 87,13 % |

Ninguna de las ocho lecturas quedó vacía. Las inserciones pueden llevar el
error de palabras por encima del 100 %. Con las cuatro portadas a 90°,
EasyOCR registró 83,67 % de CER y 100 % de WER. Para repetir un giro se
puede usar `python scripts/evaluar_ocr_real.py Groundtruth --giro 90 --motor paddleocr --portada Moreno_078_1`.

**Márgenes.** El [control de blancos](scripts/evaluar_blancos_ocr.py)
usa cuatro márgenes inferiores sin líneas anotadas y un PNG uniforme.
Tesseract, RapidOCR, PaddleOCR y EasyOCR devolvieron cero caracteres y
aviso en las veinte lecturas. Faltan páginas completas escaneadas en blanco.
Ejemplo de ejecución con los originales locales y Pillow instalado en el
intérprete del ensayo, `python -m scripts.evaluar_blancos_ocr Groundtruth --motor easyocr`.

**Perfiles locales.** Los cuatro motores de CPU con pesos locales superaron
el control `TEXTO 2026` de Ghostscript y reutilizaron su perfil. Se compararon
las huellas dentro de cada entorno. EasyOCR devolvió un error de ejecución
en dos controles con `OMP_THREAD_LIMIT=2`. Se completaron dos lecturas de
la CLI sin esa variable manteniendo dos hilos en OMP y MKL. La comprobación
de perfil se repite antes del documento y no guarda transcripciones.
El bloqueo de conexiones en el trabajador alcanza los sockets Python.
Siguen pendientes la instalación limpia, el aislamiento de red del sistema
y la medición de los perfiles CUDA.

**Rendimiento bajo carga.** El [banco](scripts/medir_rendimiento_ocr.py)
abrió tres trabajadores Tesseract 5.5.0 en CPU. Cada lote repitió el mismo
escaneo `escaneado_d2` de 647 × 850 a 100 ppp. En 81 lecturas no hubo
salidas vacías. La mediana y el percentil 95 del arranque fueron 603,01
y 961,79 ms. En veinte lecturas calientes fueron 1.454,13 y 1.755,76 ms.
El tiempo de cada lote incluye el arranque y excluye el rasterizado.

| Páginas | Mediana por página | p95 por página | Total | RSS máxima muestreada |
|---:|---:|---:|---:|---:|
| 1 | 2.006,12 ms | 2.006,12 ms | 2,968 s | 58,51 MiB |
| 10 | 1.213,45 ms | 1.824,86 ms | 13,003 s | 58,53 MiB |
| 50 | 1.361,99 ms | 2.067,32 ms | 74,549 s | 59,86 MiB |

La memoria incluye los procesos hijos durante las lecturas. El muestreo
puede perder picos. Había conversiones concurrentes. RapidOCR agotó el
plazo del ensayo corto. Se requiere otra tanda sin carga para comparar
motores, tamaños y VRAM en CUDA. Para repetir la medición con Ghostscript
en PATH y psutil disponible en el intérprete del banco se puede ejecutar
`python scripts/medir_rendimiento_ocr.py --motor tesseract=.venv-ocr-tess/Scripts/python.exe --documentos escaneado_d2`.

**Segunda tanda de Tesseract.** Tras terminar la suite y las conversiones,
se repitió el banco completo con `OMP_THREAD_LIMIT=2` y sin limitar
`--documentos`. Se completaron 243 lecturas y ninguna quedó vacía.
La ocupación media de CPU del equipo por tanda fue del 39,4 %, 38,7 %
y 27,5 % respectivamente. Los tiempos se refieren a tres documentos
distintos. El contenido y la resolución varían juntos.

| Muestra | Mpx | ppp | Arranque mediana / p95 (ms) | Caliente mediana / p95 (ms) |
|---|---:|---:|---:|---:|
| d2 | 0,55 | 100 | 302,77 / 421,74 | 594,79 / 737,87 |
| d1 | 1,26 | 150 | 313,07 / 323,88 | 606,44 / 709,27 |
| d4f | 3,23 | 240 | 283,09 / 304,78 | 1.603,75 / 2.090,83 |

| Muestra | Páginas | Mediana (ms) | p95 (ms) | Total con arranque (s) | RSS máxima (MiB) |
|---|---:|---:|---:|---:|---:|
| d2 | 1 | 536,25 | 536,25 | 0,958 | 58,49 |
| d2 | 10 | 543,88 | 655,09 | 5,819 | 59,84 |
| d2 | 50 | 589,59 | 990,21 | 31,763 | 59,87 |
| d1 | 1 | 613,51 | 613,51 | 0,927 | 60,78 |
| d1 | 10 | 698,31 | 885,49 | 7,417 | 60,80 |
| d1 | 50 | 712,75 | 957,51 | 36,522 | 60,55 |
| d4f | 1 | 1.458,34 | 1.458,34 | 1,763 | 70,53 |
| d4f | 10 | 1.573,39 | 1.659,38 | 15,902 | 70,60 |
| d4f | 50 | 1.540,65 | 1.624,90 | 77,577 | 70,52 |

**PDF.** Una página nativa, una escaneada y otra nativa conservaron ese
orden en el TXT con 177, 81 y 177 caracteres. Se usó RapidOCR en CPU.
La selección se limita antes de dibujar. El máximo es de 100 páginas,
32.768 píxeles por lado, 50 Mpx por página y 500 Mpx por selección.
La capa nativa se limita a 16 MiB. Un mínimo de diez caracteres
alfanuméricos evita rasterizar la página y genera un aviso. Una página
con imagen y pie de texto puede requerir `--forzar-ocr`.

En el [ensayo de PDF buscable](scripts/comprobar_pdf_buscable.py),
Tesseract generó una página con seis palabras a 144 ppp. Ghostscript
extrajo todas en orden y se identificaron las seis por sus coordenadas
con una desviación máxima de un píxel en el inicio y la línea de base.
ImageMagick contó cero píxeles distintos sobre 1.200 × 600 en gris.
Los controles rechazaron una cifra alterada y una capa desplazada.
Quedan por comprobar la selección con ratón, la búsqueda en un visor y
documentos reales antes de integrar esta salida en la CLI.

## Equipo y límites

**MEDIDO** en esta HP OMEN 16-am0xxx con Windows 11 Home x64 10.0.26300 y Python 3.11.18.

| Recurso | Resultado | Consecuencia para la primera prueba |
|---|---|---|
| CPU y RAM | Intel Core i7-14650HX, 16 núcleos, 24 hilos, 31,64 GiB utilizables | Comparar CPU con 4 y 8 hilos y un trabajador. |
| Gráficos | Intel UHD y NVIDIA RTX 5060 Laptop, capacidad de cómputo 12.0 | Seleccionar el dispositivo NVIDIA de forma explícita y registrar el proveedor efectivo. |
| Memoria NVIDIA | 8.151 MiB totales. Dos lecturas de 1.278 y 1.283 MiB libres | Aplazar la prueba CUDA hasta disponer de margen. Usar CPU en modo automático si está instalada. |
| Controlador y toolkit | 592.27, CUDA 13.1 anunciada por `nvidia-smi`, toolkit activo 11.2.152 según `nvcc.exe` | Cargar DLL compatibles en el entorno privado de OCR y conservar intacto el toolkit global. |
| Entorno | Sin RapidOCR, ONNX Runtime, PyTorch, PaddleOCR ni EasyOCR en `.venv-motores` | Preparar entornos opcionales independientes del conversor. |

Comprobación de solo lectura, sin carga de modelos. Las cifras libres cambian con la sesión.

```powershell
Get-CimInstance Win32_ComputerSystem | Select-Object Model
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,OSArchitecture,TotalVisibleMemorySize
Get-CimInstance Win32_VideoController | Select-Object Name
nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version,compute_cap --format=csv
nvidia-smi | Select-Object -First 4
nvcc.exe --version
.\.venv-motores\python.exe -c "import importlib.util as u; print({n:bool(u.find_spec(n)) for n in ('rapidocr','onnxruntime','torch','paddleocr','easyocr')})"
```

**MEDIDO en código** con las fórmulas de [sidecar.py](filex/sidecar.py) y margen de
500 MiB. Son estimaciones de admisión en frío heredadas de la [RTX 3060 de 12.288 MiB](CLAUDE.md).
El pico real de la 5060 queda **PENDIENTE**. La fila de 8,882 Mpx reproduce el tamaño
del ráster de `escaneado_d4` a 400 ppp.

| Entrada | RapidOCR | PaddleOCR | EasyOCR |
|---|---:|---:|---:|
| 2,32 Mpx | 1.473 MiB | 2.370 MiB | 3.647 MiB |
| 8,70 Mpx, A4 aproximado a 300 ppp | 2.033 MiB | 6.957 MiB | 10.537 MiB |
| 8,882 Mpx | 2.033 MiB | 7.088 MiB | 10.734 MiB |

```powershell
.\.venv-motores\python.exe -c "from filex import sidecar as s; print({k:[m.coste_previsto(x)+s.MARGEN_MIB for x in (2.32,8.70,8.882)] for k,m in s.MOTORES.items()})"
```

La [guardia común](filex/gpu.py) exige por defecto 6.000 MiB libres y avisa por
debajo de 7.500. La CLI mantiene el candado durante la vida del trabajador CUDA.
Rechaza memoria desconocida en el arranque y aplica además la admisión por página.

## Proyectos evaluados y referencias

Fuentes consultadas el 22/12/2026. Las licencias corresponden al código principal.
Verificar pesos y bibliotecas por separado antes de redistribuirlos.

| Proyecto y licencia | Aplicación propuesta |
|---|---|
| [RapidOCR](https://github.com/RapidAI/RapidOCR) · Apache-2.0 | Reutilizar la receta Small + R6 de FileX. La [matriz de modelos](https://github.com/RapidAI/RapidOCRDocs/blob/main/docs/model_list.md) recoge español. Comprobar los pesos escogidos por los selectores actuales `CH`, el diccionario y los acentos. El informe previo documenta que forzar `latin` falló con v6 Small. |
| [ONNX Runtime](https://github.com/microsoft/onnxruntime) · MIT | Evaluar [1.29.0](https://github.com/microsoft/onnxruntime/releases/tag/v1.29.0), que enumera 120a en Windows x64 para CUDA 12.8 y 13.x y ofrece [wheel CPython 3.11](https://pypi.org/project/onnxruntime-gpu/1.29.0/). Verificar qué variante contiene el binario real. La máquina anterior tuvo una caída silenciosa a CPU con esa versión. |
| [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) · Apache-2.0 | Segundo candidato para documentos difíciles si se verifica PaddlePaddle GPU para Windows y esta arquitectura. Comparar precisión y memoria a 150 y 200 ppp antes de probar páginas mayores. |
| [EasyOCR](https://github.com/JaidedAI/EasyOCR) · Apache-2.0 | Comparador en español e inglés para imágenes pequeñas. El modelo histórico supera la memoria total de esta GPU en A4 a 300 ppp. Usar una pareja compatible de [torch y torchvision](https://pytorch.org/get-started/previous-versions/). |
| [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) · MPL-2.0 | Para PDF buscable, probar un [complemento que entrega texto y cajas](https://ocrmypdf.readthedocs.io/en/latest/plugins.html). [ocrmypdf-paddleocr](https://github.com/clefru/ocrmypdf-paddleocr) · MPL-2.0 sirve de referencia para GPU. Verificar compatibilidad de su API y dependencias antes de adoptarlo. |

El preparador instala [RapidOCR 3.9.2](https://github.com/RapidAI/RapidOCR/releases/tag/v3.9.2)
con ONNX Runtime. La [precarga de DLL](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html)
usa el entorno privado en CUDA. [Tesseract](https://github.com/tesseract-ocr/tesseract)
se probó como comparador de CPU. OCRmyPDF queda para una futura capa de texto.

## Trabajo pendiente

- **Portabilidad.** Repetir la instalación desde cero en otros equipos con y
  sin GPU. Comprobar la inferencia con red bloqueada. Crear perfiles de OCR
  por modelo, hashes de pesos, rasterizador, adaptador, dispositivo y versiones.
  Exigir una prueba corta en el equipo de destino antes de reutilizarlos.
- **Calidad.** Investigar los casos difíciles, medir error de palabras, comprobar
  cifras, fechas, tildes y rotaciones, y separar los conjuntos de ajuste y evaluación.
  Los avisos actuales detectan páginas sin texto, pero pueden pasar errores de lectura.
- **Velocidad y memoria.** Repetir tres arranques y veinte lecturas por tamaño
  en condiciones controladas. Medir mediana, p95, tiempo total, RAM máxima y
  VRAM libre mínima para lotes de 1, 10 y 50 páginas. El modo automático actual
  elige por disponibilidad, sin estimar la ganancia de tiempo de cada documento.
- **PDF.** Combinar texto e imagen en zonas distintas de la misma página.
  Para PDF buscable, conservar cajas y
  comprobar alineación, búsqueda, selección y fidelidad visual de cada página.
- **Integraciones.** Una vez validado el contrato, ampliar a MCP y al monitor
  de carpetas. Revisar cómo resuelve Windows los ejecutables externos antes
  de admitir directorios de trabajo sin confianza.

## Apéndice de reproducción local

En Windows 11 con Python 3.11.18, Ghostscript 10.08.0 y el corpus de Git LFS,
el módulo de trabajadores pasó las 55 pruebas al regenerar los rásteres y activar
la prueba real de CUDA bajo el candado. El siguiente control reproduce la parte
sin GPU. Para los cinco tamaños de `escaneado_d4` los hashes originales
cambiaron frente a Ghostscript 10.07.0. Al igualar solo el metadato Software
y su CRC en memoria coincidieron los cinco.

En la salida, cada línea de imagen indica resolución, megapíxeles, coincidencia en bruto y coincidencia al igualar el metadato. Después se simula una página de 8,70 Mpx con 1.269 MiB libres, sin modelo residente, y se ejecutan las pruebas del módulo. Los PNG se eliminan con el directorio temporal.

```powershell
@'
import os
os.environ.pop("FILEX_PRUEBAS_SIDECAR", None)
import hashlib, json, subprocess, tempfile, unittest, zlib
from pathlib import Path
from unittest.mock import patch
from pruebas import test_hito6
from filex import sidecar

gs = Path(".venv-motores/Library/bin/gswin64c.exe").resolve()
version = subprocess.check_output([gs, "--version"], text=True).strip()
indice = json.loads(Path("bench/salidas-hito6/img/indice.json").read_text("utf-8"))

def bloque(v):
    b = b"tEXtSoftware\0GPL Ghostscript " + v.encode("ascii")
    return b + zlib.crc32(b).to_bytes(4, "big")

with tempfile.TemporaryDirectory() as tmp, patch.object(test_hito6, "IMG_H6", tmp):
    for f in indice:
        if f["doc"] != "escaneado_d4":
            continue
        png = Path(tmp) / Path(f["png"]).name
        subprocess.run([gs, "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER",
            "-sDEVICE=pnggray", "-r" + str(f["ppp"]), "-dFirstPage=1",
            "-dLastPage=1", "-sOutputFile=" + str(png),
            "corpus/pdf/escaneado_d4.pdf"], check=True, timeout=60)
        datos = png.read_bytes()
        normal = datos.replace(bloque(version), bloque("10.07.0"), 1)
        print(f["ppp"], round(sidecar.megapixeles(str(png)), 3),
              hashlib.sha256(datos).hexdigest() == f["sha256_g5"],
              hashlib.sha256(normal).hexdigest() == f["sha256_g5"])
    for nombre, motor in sidecar.MOTORES.items():
        d = sidecar.decidir(motor, 8.70, 1269)
        print(nombre, d.coste_previsto_mib + d.margen_mib, d.veredicto)
    pruebas = unittest.defaultTestLoader.loadTestsFromModule(test_hito6)
    resultado = unittest.TextTestRunner().run(pruebas)
    raise SystemExit(0 if resultado.wasSuccessful() else 1)
'@ | .\.venv-motores\python.exe -X utf8 -
```
