# R4 · Bucles de alfa con PyO3

Experimento para un proceso Python persistente. El crate
tiene su propio workspace y fichero de bloqueo. La extensión se carga al
entrar en `activar()`. Dentro del contexto se sustituyen temporalmente tres
funciones de `filex.verificador` para todo el proceso. Evitar contextos
solapados y usar directorios de certificación separados por implementación.
Para las pruebas con dos o cuatro hilos de CPython con GIL, abrir un único
contexto en un proceso aislado antes de crear el grupo de trabajadores y
cerrarlo una vez que todos hayan terminado. Los contadores carecen de
sincronización y sólo deben usarse en la medición de un trabajador.

## Compilar en Windows

Ejecutar desde la raíz en una sesión de PowerShell para la prueba. Se usa
el compilador MSVC y el intérprete de la medición. Cerrar los procesos que
hayan cargado la extensión antes de volver a copiarla.

```powershell
$env:Path = "$HOME\.cargo\bin;$env:Path"
$env:PYO3_PYTHON = (Resolve-Path .venv-migracion\Scripts\python.exe).Path
$env:PYO3_BUILD_EXTENSION_MODULE = '1'
$salida = Join-Path (Get-Location) '.filex-cache\r4-native'
$env:CARGO_TARGET_DIR = Join-Path $salida 'target'
cargo build --release --locked --manifest-path bench/migracion/r4_native/Cargo.toml
if ($LASTEXITCODE -ne 0) { throw "Falló la compilación de R4" }
Copy-Item -LiteralPath "$env:CARGO_TARGET_DIR\release\filex_r4.dll" -Destination "$salida\filex_r4.pyd"
$env:PYTHONPATH = $salida
& $env:PYO3_PYTHON -B -c "import filex_r4; filex_r4.vacio()"
```

Con las dependencias en caché se puede añadir `--offline` a Cargo. La
extensión es local al intérprete de compilación. Para usarla en el medidor
basta con mantener `PYTHONPATH` apuntando a ese directorio en la sesión.

```python
from bench.migracion.r4_native import activar
from filex import verificador

with activar() as stats:
    resultado = verificador._alfa_min_webp("salida.webp", acotado=True)
print(resultado, stats)
```

## Alcance

Python conserva las lecturas, los presupuestos I2, la comprobación del
contenedor, zlib, el cálculo final del mínimo, sus coordenadas y el dictamen.
Rust recibe datos ya leídos y rellena directamente el `bytearray` de salida
de CPython. El adaptador utiliza los siguientes puntos del verificador.

* `_desfiltrar_carril` acelera los filtros PNG 1 a 4 sobre filas de tipo
  `bytes` con fila previa de igual longitud. El atajo para filas opacas y
  el filtro 0 siguen en Python.
* `_vp8l_decodificar` acelera los literales y las referencias hacia atrás
  de VP8L puro y del plano ALPH comprimido, en flujos de un solo grupo sin
  transformaciones, caché ni metacódigos. Python reutiliza su lector de
  bits y construye las cinco tablas Huffman con el mismo límite de entradas.
  Por encima de 65 536 píxeles o del límite de bytes I2, y en las variantes
  restantes, se usa el decodificador original desde los mismos bytes.
* `_alph_desfiltrar` acelera los filtros espaciales 1 a 3 de planos completos.

## Cómo interpretar los contadores

`llamadas` suma los cruces a Rust de `llamadas_png`, `llamadas_vp8l` y
`llamadas_alph`, incluidos los que terminan en error. `fallback_vp8l`
cuenta las delegaciones al decodificador original. Un archivo puede
provocar varios cruces o ninguno. La función `filex_r4.vacio()` permite
medir la llamada sin argumentos por separado.

`bytes_copiados` suma `bytes_copiados_png` y `bytes_copiados_webp` (VP8L y
ALPH). Mide la carga útil copiada para el cruce, calculada según los
tipos del adaptador. Cada fila anterior o plano mutable convertido
a `bytes` suma su longitud. Cada tabla Huffman suma cuatro bytes por entrada
(`u16` para símbolo y longitud) y la tabla de desplazamientos suma dos por
par (`i8` para cada coordenada). Los `bytes` inmutables se prestan a Rust.
Quedan fuera los escalares de control, las cabeceras de objetos, los datos
ya copiados por el verificador Python antes de la llamada, las reservas de
memoria y las escrituras de salida. Para evaluar el pico de memoria hace
falta medir el proceso por separado.
