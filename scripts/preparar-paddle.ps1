# Instalacion opcional en Windows x64, sin activar el entorno ni usar GPU.
# Fuentes: https://www.paddleocr.ai/main/en/version3.x/installation.html
#          https://huggingface.co/PaddlePaddle/PP-OCRv6_small_det
#          https://huggingface.co/PaddlePaddle/PP-OCRv6_small_rec
param([Alias('Python')][string]$PythonExe)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $raiz '.venv-ocr-paddle'
$py = Join-Path $venv 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $py -PathType Leaf)) {
    $local = Join-Path $raiz '.venv-motores\python.exe'
    if ($PythonExe) { & $PythonExe -I -m venv $venv }
    elseif (Test-Path -LiteralPath $local -PathType Leaf) { & $local -I -m venv $venv }
    else { & py.exe -3.11 -I -m venv $venv }
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el entorno de PaddleOCR.' }
}
& $py -I -c "import sys; sys.exit(not (sys.prefix != sys.base_prefix and sys.version_info[:2] == (3,11) and sys.maxsize > 2**32))"
if ($LASTEXITCODE -ne 0) { throw 'Usa -PythonExe con Python 3.11 x64.' }
& $py -I -m pip install --require-virtualenv --cache-dir (Join-Path $venv 'pip-cache') --disable-pip-version-check --only-binary=:all: 'paddlepaddle==3.3.1' 'paddleocr==3.8.0' 'paddlex[ocr-core]==3.8.0'
if ($LASTEXITCODE -ne 0) { throw 'Fallo al instalar PaddleOCR para CPU.' }
& $py -I -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Las dependencias del entorno no son compatibles.' }

# Descargar unicamente pesos y configuraciones. Fijar revision y validar cada archivo.
$modelos = @{
    'PP-OCRv6_small_det' = @{
        revision = '106c97591b235f607453300d9fc8c1cad1b25488'
        'inference.yml' = '193F435274BF9F0B5F71A929BBFBCF148282DF7E633B34E7C373E8F44741B516'
        'inference.json' = '89240F689A4A77AAD75EF55A8DF0A15C8E1D4980A327D17E58F24BBADDE5AEAB'
        'inference.pdiparams' = '5043D4CCC8D63402CCEA8FEEFCEE4DB57077431A873E78D2191836A178A492DA'
    }
    'PP-OCRv6_small_rec' = @{
        revision = 'bd619643acac4b9650c040234da8d944476ee3f1'
        'inference.yml' = 'AB078671BB49F06228EADCCD34F1BB501E157F7A047095FFB943BA81512C77D1'
        'inference.json' = 'F0BF53C853937A917AFFDD74467472167727F8AB0F0F7BDED01C4A16C27E46E6'
        'inference.pdiparams' = '406E1E689C9A7FBB04178007A3FE10CF852AFE7BF8BB3BC6DBB9D532B13BD907'
    }
}
foreach ($modelo in $modelos.Keys) {
    $dir = Join-Path $venv "modelos\$modelo"
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    $datos = $modelos[$modelo]
    foreach ($nombre in 'inference.yml', 'inference.json', 'inference.pdiparams') {
        $ruta = Join-Path $dir $nombre
        if (-not (Test-Path -LiteralPath $ruta)) {
            $url = "https://huggingface.co/PaddlePaddle/$modelo/resolve/$($datos.revision)/$nombre"
            curl.exe --max-time 180 --fail --silent --show-error --location --retry 2 --output "$ruta.parcial" $url
            if ($LASTEXITCODE -ne 0) { throw "Fallo al descargar $nombre de $modelo." }
            if ((Get-FileHash -LiteralPath "$ruta.parcial").Hash -ne $datos[$nombre]) {
                throw "SHA-256 inesperado en $ruta.parcial."
            }
            Move-Item -LiteralPath "$ruta.parcial" -Destination $ruta
        }
        if ((Get-FileHash -LiteralPath $ruta).Hash -ne $datos[$nombre]) {
            throw "SHA-256 inesperado en $ruta. Revisa el archivo antes de continuar."
        }
    }
}
# La importacion sola no detecta incompatibilidades de oneDNN en Windows.
@'
import sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, sys.argv[1])
from filex.sidecar import Registro
with tempfile.TemporaryDirectory() as base, Registro(python=sys.executable) as reg:
    ruta = Path(base) / "prueba.png"
    im = Image.new("RGB", (480, 128), "white")
    ImageDraw.Draw(im).text((40, 20), "FILEX 2026", font=ImageFont.load_default(size=56), fill="black")
    im.save(ruta)
    r = reg.procesar("paddleocr", str(ruta), dispositivo="cpu")
    if not r.get("ok") or r.get("proveedor") != "cpu" or "2026" not in r["texto"]:
        sys.exit("Fallo de la prueba OCR local.")
'@ | & $py -I - $raiz
if ($LASTEXITCODE -ne 0) { throw 'No se pudo verificar PaddleOCR en CPU.' }
Write-Output "PaddleOCR CPU preparado en $py"
