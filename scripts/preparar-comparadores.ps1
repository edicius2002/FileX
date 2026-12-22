# Windows x64. Entornos opcionales de CPU independientes de FileX.
# .\scripts\preparar-comparadores.ps1 -Motor Tesseract
# .\scripts\preparar-comparadores.ps1 -Motor EasyOCR -PythonExe C:\Python312\python.exe
[CmdletBinding()]
param(
    [ValidateSet('Tesseract', 'EasyOCR', 'Ambos')]
    [string]$Motor = 'Ambos',
    [string]$PythonExe
)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot

function New-EntornoComparador([string]$Nombre, [switch]$SinPip) {
    $prefijo = Join-Path $raiz ".venv-ocr-$Nombre"
    $python = Join-Path $prefijo 'Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
        $opciones = @('-m', 'venv')
        if ($SinPip) { $opciones += '--without-pip' }
        if ($PythonExe) { & $PythonExe @opciones $prefijo }
        else { & py.exe -3.12 @opciones $prefijo }
        if ($LASTEXITCODE -ne 0) { throw "No se pudo crear $prefijo. Indica -PythonExe." }
    }
    & $python -I -c 'import sys; sys.exit(not (sys.version_info >= (3,11) and sys.maxsize > 2**32 and sys.prefix != sys.base_prefix))'
    if ($LASTEXITCODE -ne 0) { throw "Se requiere un entorno virtual Python 3.11+ x64 en $prefijo." }
    return $python
}

function Save-PesoOcr([string]$Url, [string]$Destino, [string]$Sha, [string]$ShaZip) {
    if (-not (Test-Path -LiteralPath $Destino -PathType Leaf)) {
        $temporal = "$Destino.$([guid]::NewGuid().ToString('N')).parcial"
        try {
            & curl.exe --fail --location --silent --show-error --max-time 300 --retry 2 --output $temporal $Url
            if ($LASTEXITCODE -ne 0) { throw "No se pudo descargar $Url." }
            $esperado = if ($ShaZip) { $ShaZip } else { $Sha }
            if ((Get-FileHash -LiteralPath $temporal -Algorithm SHA256).Hash -ne $esperado) {
                throw "SHA-256 inesperado en $temporal."
            }
            if ($ShaZip) {
                & tar.exe -xf $temporal -C (Split-Path -Parent $Destino) (Split-Path -Leaf $Destino)
                if ($LASTEXITCODE -ne 0) { throw "No se pudo extraer el modelo de $temporal." }
            } else {
                Move-Item -LiteralPath $temporal -Destination $Destino
            }
        } finally {
            if (Test-Path -LiteralPath $temporal -PathType Leaf) { Remove-Item -LiteralPath $temporal }
        }
    }
    if ((Get-FileHash -LiteralPath $Destino -Algorithm SHA256).Hash -ne $Sha) {
        throw "El modelo local no coincide con la referencia. Revisa $Destino."
    }
}

if ($Motor -ne 'EasyOCR') {
    # Reutiliza el programa del sistema sin modificar su carpeta de idiomas.
    $exe = Get-Command tesseract.exe -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1 -ExpandProperty Source
    if (-not $exe) { $exe = Join-Path $env:ProgramFiles 'Tesseract-OCR\tesseract.exe' }
    if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) {
        throw 'Instala Tesseract 5 para Windows o agrega su ejecutable al PATH y vuelve a ejecutar este script.'
    }
    $python = New-EntornoComparador 'tess' -SinPip
    $datos = Join-Path $raiz '.venv-ocr-tess\tessdata'
    New-Item -ItemType Directory -Force -Path $datos | Out-Null
    $base = 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/87416418657359cb625c412a48b6e1d6d41c29bd'
    Save-PesoOcr "$base/spa.traineddata" (Join-Path $datos 'spa.traineddata') '6F2E04D02774A18F01BED44B1111F2CD7F3BA7AC9DC4373CD3F898A40EA6B464'
    Save-PesoOcr "$base/eng.traineddata" (Join-Path $datos 'eng.traineddata') '7D4322BD2A7749724879683FC3912CB542F19906C83BCC1A52132556427170B2'
    $previo = $env:TESSDATA_PREFIX
    try {
        $env:TESSDATA_PREFIX = $datos
        $idiomas = & $exe --list-langs --tessdata-dir $datos
    } finally {
        $env:TESSDATA_PREFIX = $previo
    }
    if ($LASTEXITCODE -ne 0 -or 'spa' -notin $idiomas -or 'eng' -notin $idiomas) {
        throw 'Tesseract no detecta ambos idiomas.'
    }
    Write-Host "Tesseract spa+eng listo. FILEX_PY_OCR = $python"
}

if ($Motor -ne 'Tesseract') {
    $python = New-EntornoComparador 'easy'
    $prefijo = Join-Path $raiz '.venv-ocr-easy'
    $cache = Join-Path $prefijo 'pip-cache'
    $pip = @('-I', '-m', 'pip', '--disable-pip-version-check', '--cache-dir', $cache,
             'install', '--only-binary=:all:', '--no-compile', '--progress-bar', 'off')
    # El sufijo +cpu evita instalar una distribucion de CUDA en este comparador.
    & $python @pip 'torch==2.9.1+cpu' 'torchvision==0.24.1+cpu' --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo instalar PyTorch para CPU.' }
    & $python @pip 'easyocr==1.7.2' --index-url https://pypi.org/simple
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo instalar EasyOCR.' }
    & $python -I -m pip check
    if ($LASTEXITCODE -ne 0) { throw 'Incompatibilidad en el entorno de EasyOCR.' }
    $datos = Join-Path $prefijo 'easyocr-cache\model'
    New-Item -ItemType Directory -Force -Path $datos | Out-Null
    $base = 'https://github.com/JaidedAI/EasyOCR/releases/download'
    Save-PesoOcr "$base/pre-v1.1.6/craft_mlt_25k.zip" (Join-Path $datos 'craft_mlt_25k.pth') '4A5EFBFB48B4081100544E75E1E2B57F8DE3D84F213004B14B85FD4B3748DB17' '8DC6A1C703A89ED56308EF742D26EBD45C656248CBBBDA6E7FE60E569F873E65'
    Save-PesoOcr "$base/v1.3/latin_g2.zip" (Join-Path $datos 'latin_g2.pth') 'AAA95BE1C4A9CB3496879BED7C520886CE1164F89E026F0C54488394E74E8C55' '29F1920C493378DA65A59793FB70E7E190504662B6BED57AB26F4067EB5F3769'
    $comprobar = @'
import sys, torch, easyocr
from pathlib import Path
if torch.version.cuda is not None:
    sys.exit('Se requiere PyTorch CPU para este entorno.')
torch.set_num_threads(4)
base = Path(sys.prefix) / 'easyocr-cache'
easyocr.Reader(['es', 'en'], gpu=False, verbose=False, download_enabled=False,
               model_storage_directory=str(base / 'model'),
               user_network_directory=str(base / 'user_network'))
'@
    & $python -I -c $comprobar
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo validar EasyOCR con PyTorch CPU.' }
    Write-Host "EasyOCR es+en listo. FILEX_PY_OCR = $python"
}
