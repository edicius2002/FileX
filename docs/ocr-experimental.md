# Segunda lectura experimental de OCR

Los cinco modos se piden a la herramienta MCP `ocr` mediante `experimental` o a la CLI mediante `--experimental`. Cada trabajo acepta un solo modo. Con los modos experimentales, `auto` y `cpu` usan CPU. Para activar CUDA solicita `dispositivo="cuda"` en MCP o `--dispositivo cuda` en la CLI. El OCR habitual conserva su comportamiento.

| Modo | Uso | Evidencia |
| --- | --- | --- |
| `experimental_agn_cpu` | Registros con plantilla reconocida o un recorte de un campo | Compara RapidOCR, Tesseract y TrOCR por franja. Propone una edad de una a tres cifras. |
| `experimental_chino_r6` | Columnas verticales en chino tradicional | PP-OCRv6, giro horario 270° por defecto, revisión de 式, barras y desplazamientos. Contrasta EasyOCR, Tesseract, NDL30 y Hanzi cuando hace falta. |
| `experimental_chino_r8` | Diagnóstico de 式 en columnas verticales | Conserva la propuesta R6 en el diagnóstico. Exige geometría estable, contexto y corroboración visual antes de sugerir 弍. |
| `experimental_manuscrito` | Renglones latinos | Contrasta la lectura regional con Kraken M7b. Solo propone texto con letras y tinta suficiente. No se entrenó con las correcciones del usuario. |
| `experimental_consenso` | Documentos históricos con regiones | Compara el original de RapidOCR y Tesseract por región. Solo propone coincidencias tras normalizar Unicode y espacios. |

## Aceleración CUDA

La lectura base usa PP-OCRv6 o RapidOCR en CUDA. En R6 y R8, ONNX Runtime procesa NDL30 y Hanzi y PyTorch procesa EasyOCR. En `experimental_agn_cpu` se mantiene el nombre histórico y TrOCR admite CUDA. El modo manuscrito ejecuta Kraken M7b en CUDA. Tesseract, la segmentación y las reglas de comparación siguen en CPU. En consenso solo se acelera RapidOCR.

FileX mantiene una reserva de GPU durante ambas lecturas. Si la GPU está ocupada, falta VRAM o falla un modelo solicitado, el trabajo falla sin publicar salidas parciales. Para volver a intentarlo en CPU, solicita `cpu`. Los PDF con texto nativo pueden omitir por completo el reconocimiento.

En el JSON, `segunda_lectura.dispositivo_pedido` e `inferencias_cuda` aparecen al pedir CUDA. El contador por etapa registra llamadas a modelos con CUDA, incluidas las que agrupan varios caracteres. `columnas` corresponde a NDL30, `easy` a EasyOCR y los contadores de R6 y R8 a las consultas de Hanzi. Un cero indica que esa etapa omitió el modelo. Si no hubo inferencias de segunda lectura en CUDA, `segunda_lectura.dispositivo` indica `cpu`, incluso cuando la lectura base se aceleró. Es el caso del consenso y puede ocurrir si faltan regiones aptas.

## Ejemplo MCP con un recorte

```json
{
  "entrada": "D:/ejemplos/edad.png",
  "salida": "D:/ejemplos/edad-revision.txt",
  "experimental": "experimental_agn_cpu",
  "dispositivo": "cuda",
  "campo_agn": "edad"
}
```

Usa rutas autorizadas y nuevas para las salidas. Consulta `job` con el identificador devuelto y la acción `resultado`. Para una página completa omite `campo_agn`. El parámetro indica que la imagen completa ya está recortada. Admite `edad`, `numero`, `asiento`, `pasaporte`, `ingreso`, `ingresos`, `numero_fecha`, `salida` y `salidas`.

## Ejemplo local

```powershell
& .\filex.ps1 ocr D:/ejemplos/columna.png D:/ejemplos/columna-revision.txt --experimental experimental_chino_r8 --dispositivo cuda
```

En PDF puedes escoger un intervalo con `paginas`. La capa de texto nativo se conserva y se omite de la segunda lectura salvo que pidas `forzar_ocr`. Los controles de rutas y publicación conjunta se aplican también al JSON.

## Diagnóstico vertical R8

Selecciona experimental_chino_r8 en la CLI o MCP. En cada lectura, diagnostico conserva la propuesta R6, los límites y votos del núcleo, la estabilidad de la caja, la lectura central de NDL de columna cuando coincide la longitud y Hanzi sin margen cuando procede. Una lectura ausente no cuenta como apoyo. Un desfase, una alerta de corte o una proporción dudosa impiden proponer cambios. La revisión está limitada a numerales y ordinales. Para ver también propuestas de desplazamiento usa el modo R6.

Esta variante es conservadora y requiere revisión humana. Las pruebas de desarrollo con otros detectores y recortes no miden su exactitud en páginas nuevas. El TXT queda intacto.

## Cómo interpretar el resultado

El TXT contiene la lectura base del perfil. Las hipótesis se guardan en un JSON privado del mismo nombre o en `salida_json`. Mira `segunda_lectura.paginas[].lecturas[]` y compara `original`, `propuesta`, `motivo` y `bbox`. Una propuesta nula indica abstención. Una coincidencia puede repetir el original. La prioridad de revisión y los votos no son probabilidades de acierto. Los modelos pueden equivocarse incluso cuando coinciden.

Los límites por página son 24 franjas para AGN o M7b y 160 caracteres en columnas verticales de 2 a 30 caracteres para el piloto chino. Comprueba `estado` y las omisiones. Para chino se da prioridad a las columnas con 式. La alineación usa las cajas nuevas, por lo que los porcentajes medidos en el banco privado de R6 no se trasladan a páginas nuevas. Para AGN se usa el OCR regional de la página como base, sin depender de las respuestas guardadas de la ronda 3. Si un modelo necesario falta o falla, el trabajo no publica resultados parciales.

Esta versión depende de los entornos y pesos ya preparados en el equipo local de Windows. Los datos de revisión permanecen en el equipo. La instalación no descarga modelos.
