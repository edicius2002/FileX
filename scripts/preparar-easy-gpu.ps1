# Windows x64, CPython 3.12. Requiere los modelos de preparar-comparadores.ps1 -Motor EasyOCR.
# .\scripts\preparar-easy-gpu.ps1 [-PythonExe C:\Python312\python.exe]
[CmdletBinding()]
param([string]$PythonExe)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$prefijo = Join-Path $raiz '.venv-ocr-easy-gpu'
$python = Join-Path $prefijo 'Scripts\python.exe'
$origen = Join-Path $raiz '.venv-ocr-easy\easyocr-cache\model'
$modelos = Join-Path $prefijo 'easyocr-cache\model'
$ruedas = Join-Path $prefijo 'wheels'

function Assert-HuellaEasy([string]$Ruta, [string]$SHA256) {
    if (-not (Test-Path -LiteralPath $Ruta -PathType Leaf) -or
        (Get-FileHash -LiteralPath $Ruta -Algorithm SHA256).Hash -ne $SHA256) {
        throw "Falta el archivo o no coincide su SHA-256. Revisa $Ruta."
    }
}

# Mismos modelos que el comparador CPU. El entorno de origen solo se lee.
$pesos = @{
    'craft_mlt_25k.pth' = '4A5EFBFB48B4081100544E75E1E2B57F8DE3D84F213004B14B85FD4B3748DB17'
    'latin_g2.pth' = 'AAA95BE1C4A9CB3496879BED7C520886CE1164F89E026F0C54488394E74E8C55'
}
foreach ($nombre in $pesos.Keys) {
    Assert-HuellaEasy (Join-Path $origen $nombre) $pesos[$nombre]
}
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    if ($PythonExe) { & $PythonExe -I -m venv $prefijo }
    else { & py.exe -3.12 -I -m venv $prefijo }
    if ($LASTEXITCODE) { throw "No se pudo crear $prefijo. Indica -PythonExe." }
}
$validar = @'
import sys
from pathlib import Path
if (sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32 or sys.prefix == sys.base_prefix
        or not Path(sys.prefix).samefile(sys.argv[1])):
    sys.exit('Se requiere el entorno virtual de EasyOCR GPU con CPython 3.12 x64.')
'@
& $python -I -c $validar $prefijo
if ($LASTEXITCODE) { throw 'Interprete no compatible.' }

New-Item -ItemType Directory -Force -Path $modelos, $ruedas | Out-Null
foreach ($nombre in $pesos.Keys) {
    $destino = Join-Path $modelos $nombre
    if (-not (Test-Path -LiteralPath $destino -PathType Leaf)) {
        Copy-Item -LiteralPath (Join-Path $origen $nombre) -Destination $destino
    }
    Assert-HuellaEasy $destino $pesos[$nombre]
}

# SHA-256 publicados en https://download.pytorch.org/whl/cu130/{torch,torchvision}/
function Save-RuedaEasy([string]$Nombre, [long]$Bytes, [string]$SHA256) {
    $archivo = "$Nombre+cu130-cp312-cp312-win_amd64.whl"
    $ruta = Join-Path $ruedas $archivo
    if (-not (Test-Path -LiteralPath $ruta) -or (Get-Item -LiteralPath $ruta).Length -lt $Bytes) {
        $url = 'https://download-r2.pytorch.org/whl/cu130/' + $archivo.Replace('+', '%2B')
        & curl.exe --fail --location --silent --show-error --retry 3 --continue-at - --connect-timeout 20 --max-time 900 --output $ruta $url
        if ($LASTEXITCODE) { throw "Descarga incompleta de $Nombre. Vuelve a ejecutar para reanudar." }
    }
    Assert-HuellaEasy $ruta $SHA256
    return $ruta
}
$torch = Save-RuedaEasy 'torch-2.9.1' 1862081240 'CD3232A562AD2A2699D48130255E1B24C07DFE694A40DCD24FAD683C752DE121'
$vision = Save-RuedaEasy 'torchvision-0.24.1' 8928138 'D31CEADED0D9B737471FA680CCD9E1ACB6D5F0F70F03EF3A8D786A99C79DA7CF'

# Versiones de la comparativa CPU. --no-deps impide que PyPI sustituya las ruedas CUDA.
$comunes = @(
    'easyocr==1.7.2', 'filelock==4.7.0', 'fsspec==2026.9.0', 'imageio==2.39.0',
    'jinja2==3.1.6', 'lazy-loader==0.6', 'markupsafe==3.0.4', 'mpmath==1.3.0',
    'networkx==3.7', 'ninja==1.13.2', 'numpy==2.5.5', 'opencv-python-headless==5.1.0.95',
    'packaging==26.4', 'pillow==13.0.0', 'pyclipper==1.4.0', 'python-bidi==0.6.12',
    'pyyaml==6.0.5', 'scikit-image==0.26.0', 'scipy==1.18.1', 'setuptools==84.2.1',
    'shapely==2.2.0', 'sympy==1.14.0', 'tifffile==2026.12.12', 'typing-extensions==4.16.0'
)
$pip = @('-I', '-m', 'pip', '--isolated', '--disable-pip-version-check',
         '--cache-dir', (Join-Path $prefijo 'pip-cache'), 'install',
         '--only-binary=:all:', '--no-deps', '--no-compile', '--progress-bar', 'off')
& $python @pip --index-url https://pypi.org/simple @comunes
if ($LASTEXITCODE) { throw 'Fallo la instalacion de las dependencias de EasyOCR.' }
& $python @pip --no-index $torch $vision
if ($LASTEXITCODE) { throw 'Fallo la instalacion de PyTorch CUDA.' }
& $python -I -m pip --isolated --disable-pip-version-check check
if ($LASTEXITCODE) { throw 'Incompatibilidad en el entorno EasyOCR GPU.' }

# Solo metadatos. El sondeo CUDA y la inferencia requieren el candado de GPU de FileX.
$versiones = @'
from importlib.metadata import version
for paquete, esperada in [('easyocr', '1.7.2'), ('torch', '2.9.1+cu130'), ('torchvision', '0.24.1+cu130')]:
    actual = version(paquete)
    if actual != esperada:
        raise SystemExit(f'{paquete} {actual}, se esperaba {esperada}')
    print(paquete, actual)
'@
& $python -I -c $versiones
if ($LASTEXITCODE) { throw 'Versiones distintas de las previstas.' }
Write-Host "Entorno instalado. CUDA pendiente de prueba. FILEX_PY_OCR = $python"
