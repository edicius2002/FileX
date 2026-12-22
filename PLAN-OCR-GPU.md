# Integración y pruebas de OCR en FileX

**Piloto local del 22/12/2026** sobre [v0.1.0](https://github.com/edicius2002/FileX/tree/v0.1.0).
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
se rechazó por memoria insuficiente. La repetición de tiempos de extremo a
extremo quedó incompleta por esa variación de disponibilidad.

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
- **PDF.** Añadir un límite de recursos previo al rasterizado y selección de páginas.
  Preservar texto nativo en PDF mixtos. Para PDF buscable, conservar cajas y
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
