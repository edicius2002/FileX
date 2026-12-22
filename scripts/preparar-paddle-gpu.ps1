# PaddleOCR GPU opcional, Windows x64, Python 3.11. Requiere los pesos de
# scripts/preparar-paddle.ps1. No importa Paddle ni reserva memoria de GPU.
# https://www.paddlepaddle.org.cn/packages/stable/cu130/paddlepaddle-gpu/
param([string]$PythonExe)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot
$venv = Join-Path $raiz '.venv-ocr-paddle-gpu'
$py = Join-Path $venv 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $py -PathType Leaf)) {
    $local = Join-Path $raiz '.venv-motores\python.exe'
    if ($PythonExe) { & $PythonExe -I -m venv $venv }
    elseif (Test-Path -LiteralPath $local -PathType Leaf) { & $local -I -m venv $venv }
    else { & py.exe -3.11 -I -m venv $venv }
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear .venv-ocr-paddle-gpu.' }
}
& $py -I -c 'import sys; sys.exit(not (sys.prefix != sys.base_prefix and sys.version_info[:2] == (3,11) and sys.maxsize > 2**32))'
if ($LASTEXITCODE -ne 0) { throw 'Usa -PythonExe con Python 3.11 x64.' }
$paquetes = & $py -I -m pip --disable-pip-version-check list --format=freeze
if ($LASTEXITCODE -ne 0) { throw 'No se pudo leer el entorno.' }
if ($paquetes -match '^paddlepaddle==') { throw 'No mezclar PaddlePaddle CPU y GPU en el mismo entorno.' }

# Reutilizar solo los seis archivos de PP-OCRv6 Small de la prueba CPU.
# Verificar cada uno antes y despues de copiarlo.
$origen = Join-Path $raiz '.venv-ocr-paddle\modelos'
$pesos = @{
    'PP-OCRv6_small_det\inference.yml' = '193F435274BF9F0B5F71A929BBFBCF148282DF7E633B34E7C373E8F44741B516'
    'PP-OCRv6_small_det\inference.json' = '89240F689A4A77AAD75EF55A8DF0A15C8E1D4980A327D17E58F24BBADDE5AEAB'
    'PP-OCRv6_small_det\inference.pdiparams' = '5043D4CCC8D63402CCEA8FEEFCEE4DB57077431A873E78D2191836A178A492DA'
    'PP-OCRv6_small_rec\inference.yml' = 'AB078671BB49F06228EADCCD34F1BB501E157F7A047095FFB943BA81512C77D1'
    'PP-OCRv6_small_rec\inference.json' = 'F0BF53C853937A917AFFDD74467472167727F8AB0F0F7BDED01C4A16C27E46E6'
    'PP-OCRv6_small_rec\inference.pdiparams' = '406E1E689C9A7FBB04178007A3FE10CF852AFE7BF8BB3BC6DBB9D532B13BD907'
}
foreach ($nombre in $pesos.Keys) {
    $fuente = Join-Path $origen $nombre
    $destino = Join-Path $venv "modelos\$nombre"
    if (-not (Test-Path -LiteralPath $destino -PathType Leaf)) {
        if (-not (Test-Path -LiteralPath $fuente -PathType Leaf)) {
            throw "Falta $nombre. Ejecuta scripts\preparar-paddle.ps1 primero."
        }
        if ((Get-FileHash -LiteralPath $fuente).Hash -ne $pesos[$nombre]) {
            throw "SHA-256 inesperado en $fuente."
        }
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destino) | Out-Null
        Copy-Item -LiteralPath $fuente -Destination $destino
    }
    if ((Get-FileHash -LiteralPath $destino).Hash -ne $pesos[$nombre]) {
        throw "SHA-256 inesperado en $destino."
    }
}

# Las versiones de PaddlePaddle no distinguen la variante CUDA.
# Las huellas de las dependencias NVIDIA se contrastan con PyPI.
$archivos = [ordered]@{
    'paddlepaddle_gpu-3.3.1-cp311-cp311-win_amd64.whl' = 'A4698E0B95B803634E7C1C31CCEC06C5347C36AC1C45CDE0808D8FA7CC4C9B6E'
    'nvidia_cuda_runtime-13.0.88-py3-none-win_amd64.whl' = '0156cf8f3453025938aab80bcca909506f4e82f1584a17736df7edeba882cc02'
    'nvidia_cudnn_cu13-9.13.0.50-py3-none-win_amd64.whl' = '216f6af23842823dfa84a32c3b91c9180aca9c036eebce0b8e05489c6bfc4b5c'
    'nvidia_cublas-13.0.2.14-py3-none-win_amd64.whl' = '5f7a90456b1392db60e28719547ba6e00696bfa81304b6887cf287f9edf2c1d7'
    'nvidia_cufft-12.0.0.61-py3-none-win_amd64.whl' = '2abce5b39d2f5ae12730fb7e5db6696533e36c26e2d3e8fd1750bdd2853364eb'
    'nvidia_curand-10.4.0.35-py3-none-win_amd64.whl' = '65b1710aa6961d326b411e314b374290904c5ddf41dc3f766ebc3f1d7d4ca69f'
    'nvidia_cusolver-12.0.4.66-py3-none-win_amd64.whl' = '16515bd33a8e76bb54d024cfa068fa68d30e80fc34b9e1090813ea9362e0cb65'
    'nvidia_cusparse-12.6.3.3-py3-none-win_amd64.whl' = 'cbcf42feb737bd7ec15b4c0a63e62351886bd3f975027b8815d7f720a2b5ea79'
    'nvidia_nvjitlink-13.5.79-py3-none-win_amd64.whl' = '999db16f69b485ca0ce1c81fbdd28a308137662d8f6585790ab75b49510c83b8'
}
$ruedas = foreach ($archivo in $archivos.Keys) {
    $paquete = ($archivo.Split('-')[0]).Replace('_','-')
    $rueda = Join-Path $venv $archivo
    $url = "https://paddle-whl.cdn.bcebos.com/stable/cu130/$paquete/$archivo"
    if ($paquete -eq 'nvidia-nvjitlink') {
        $url = "https://files.pythonhosted.org/packages/8c/e0/386cbba6ed9cf24475c44c4e85275c5e3c07fdc7a398c5dc6468cacadb39/$archivo"
    }
    if (-not (Test-Path -LiteralPath $rueda -PathType Leaf)) {
        for ($i = 1; $i -le 6; $i++) {
            curl.exe --continue-at - --connect-timeout 30 --max-time 1800 --fail --silent --show-error --location --output "$rueda.parcial" $url
            if ($LASTEXITCODE -eq 0) { break }
            if ($LASTEXITCODE -notin 18, 28, 35, 56, 92 -or $i -eq 6) {
                throw "Fallo al descargar $archivo. Codigo curl $LASTEXITCODE."
            }
        }
        if ((Get-FileHash -LiteralPath "$rueda.parcial").Hash -ne $archivos[$archivo]) {
            throw "SHA-256 inesperado en $rueda.parcial."
        }
        Move-Item -LiteralPath "$rueda.parcial" -Destination $rueda
    }
    if ((Get-FileHash -LiteralPath $rueda).Hash -ne $archivos[$archivo]) {
        throw "SHA-256 inesperado en $rueda."
    }
    $rueda
}
$opciones = @('install', '--require-virtualenv', '--cache-dir', (Join-Path $venv 'pip-cache'),
              '--disable-pip-version-check', '--only-binary=:all:', '--timeout', '90')
& $py -I -m pip @opciones 'pip>=25.3'
if ($LASTEXITCODE -ne 0) { throw 'Hace falta pip >=25.3 para reanudar descargas.' }
& $py -I -m pip @opciones --resume-retries 12 @ruedas 'paddleocr==3.8.0' 'paddlex[ocr-core]==3.8.0'
if ($LASTEXITCODE -ne 0) { throw 'No se pudo instalar PaddleOCR GPU.' }
& $py -I -m pip check
if ($LASTEXITCODE -ne 0) { throw 'Las dependencias del entorno no son compatibles.' }

# Leer el archivo generado al compilar evita inicializar CUDA durante la instalacion.
@'
import ast, sys
from pathlib import Path
sitio = Path(sys.prefix) / 'Lib' / 'site-packages'
config = (sitio / 'paddle' / 'version' / '__init__.py').read_text(encoding='utf-8')
versiones = {}
for n in ast.parse(config).body:
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
        campo = n.targets[0].id
        if campo in ('cuda_version', 'cudnn_version', 'compiled_cuda_archs'):
            versiones[campo] = ast.literal_eval(n.value)
if versiones.get('cuda_version') != '13.0' or 120 not in versiones.get('compiled_cuda_archs', []):
    sys.exit('PaddlePaddle no corresponde a la rueda CUDA 13 con arquitectura 120.')
dlls = {p.name for p in (sitio / 'nvidia').rglob('*.dll')}
faltan = {'cudart64_13.dll', 'cudnn64_9.dll', 'cublas64_13.dll', 'cublasLt64_13.dll'} - dlls
if faltan:
    sys.exit('Faltan bibliotecas NVIDIA: ' + ', '.join(sorted(faltan)))
print(versiones)
'@ | & $py -I -
if ($LASTEXITCODE -ne 0) { throw 'Fallo de la validacion estatica de CUDA.' }
Write-Output "PaddleOCR preparado en $py. Falta comprobar la inferencia con CUDA."
