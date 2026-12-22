# Windows x64. Por defecto prepara CPU. Con -Cuda instala las DLL en el venv.
[CmdletBinding()]
param([switch]$Cuda, [string]$PythonExe)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $raiz '.venv-ocr'
$python = Join-Path $venv 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    $local = Join-Path $raiz '.venv-motores\python.exe'
    if ($PythonExe) { & $PythonExe -I -m venv $venv }
    elseif (Test-Path -LiteralPath $local -PathType Leaf) { & $local -I -m venv $venv }
    else { & py.exe -3.11 -I -m venv $venv }
    if ($LASTEXITCODE -ne 0) { throw 'Fallo al crear .venv-ocr. Indica -PythonExe.' }
}
& $python -I -c 'import sys; sys.exit(not (sys.prefix != sys.base_prefix and sys.version_info >= (3,11) and sys.maxsize > 2**32))'
if ($LASTEXITCODE -ne 0) { throw 'Se requiere un entorno virtual Python 3.11+ x64.' }

# Las dos distribuciones de ONNX Runtime escriben en el mismo paquete.
$paquetes = & $python -I -m pip --disable-pip-version-check list --format=freeze
if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar el entorno.' }
$conGPU = $paquetes -match '^onnxruntime-gpu=='
if (($Cuda -or $conGPU) -and ($paquetes -match '^onnxruntime==')) {
    throw 'Ya existe ONNX Runtime CPU. Conserva ese entorno con otro nombre antes de preparar CUDA.'
}
$runtime = if ($Cuda -or $conGPU) { 'onnxruntime-gpu[cuda,cudnn]==1.29.0' }
           else { 'onnxruntime==1.29.0' }
& $python -I -m pip --disable-pip-version-check install --only-binary=:all: 'rapidocr==3.9.2' $runtime
if ($LASTEXITCODE -ne 0) { throw 'Fallo de instalacion de RapidOCR.' }
& $python -I -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Dependencias incompatibles.' }
$modelos = Join-Path $venv 'Lib\site-packages\rapidocr\models'
$pesos = @{
    'ch_ppocr_mobile_v2.0_cls_mobile.onnx' = 'E47ACEDF663230F8863FF1AB0E64DD2D82B838FCEB5957146DAB185A89D6215C'
    'PP-OCRv6_det_small.onnx' = '090F04ABCD9D9A7498BC4EBF677E4CB9BDCE1FE4197DDB7E529F1EF44E1FF94F'
    'PP-OCRv6_rec_small.onnx' = '6F327246B50388F3C176AE304BD95767EA6DC0C9AE92153EF8CBE210B3C14884'
}
foreach ($archivo in $pesos.Keys) {
    $hash = Get-FileHash -LiteralPath (Join-Path $modelos $archivo) -Algorithm SHA256
    if ($hash.Hash -ne $pesos[$archivo]) { throw "Modelo inesperado $archivo" }
}
& $python -I -c 'import rapidocr, onnxruntime as ort; print(ort.__version__, ort.get_available_providers())'
if ($LASTEXITCODE -ne 0) { throw 'Fallo de importacion de RapidOCR.' }
Write-Output "Preparado $python. Para verificar el uso real de CUDA ejecuta scripts/sondar_ocr_cuda.py."
