# Windows x64. No cambia el PATH del usuario ni instala programas globales.
[CmdletBinding()]
param(
    [switch]$Documentos,
    [string]$Importar,
    [string]$Exportar
)

$ErrorActionPreference = 'Stop'
$entorno = Join-Path $PSScriptRoot '.venv-motores'
$python = Join-Path $entorno 'python.exe'
$lanzador = Join-Path $PSScriptRoot 'filex.ps1'

if (-not [Environment]::Is64BitOperatingSystem) {
    throw 'Esta receta requiere Windows de 64 bits.'
}
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    $conda = Get-Command conda.exe -CommandType Application -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($conda) {
        $conda = $conda.Source
    } else {
        $conda = Join-Path $HOME 'miniconda3\Scripts\conda.exe'
    }
    if (-not (Test-Path -LiteralPath $conda)) {
        throw 'Instala Miniconda o agrega conda.exe al PATH. Consulta GUIA-DE-USO.md.'
    }
    $paquetes = @('python=3.11', 'pip', 'setuptools', 'wheel', 'ghostscript')
    if (-not (Get-Command ffmpeg.exe -ErrorAction SilentlyContinue)) {
        $paquetes += 'ffmpeg'
    }
    & $conda create --prefix $entorno --override-channels -c conda-forge --no-default-packages --yes @paquetes
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el entorno de FileX.' }
}

# Se usa la variante con HEIC/AVIF. La edicion de Conda puede carecer de ese delegado.
$magick = Join-Path $entorno 'ImageMagick'
if (-not (Test-Path -LiteralPath (Join-Path $magick 'magick.exe'))) {
    $archivo = Join-Path $entorno 'ImageMagick-7.1.2-38.7z'
    $url = 'https://github.com/ImageMagick/ImageMagick/releases/download/7.1.2-38/ImageMagick-7.1.2-38-portable-Q16-HDRI-x64.7z'
    $sha = '709ceb8d7284812a6f0cf9ab233467271a8e5ed8915cb5383afe91e4fd1da320'
    $candidato = $archivo
    if (-not (Test-Path -LiteralPath $archivo)) {
        # Una descarga interrumpida se reintentara en la siguiente preparacion.
        $candidato = "$archivo.parcial"
        curl.exe --fail --silent --show-error --location --max-time 300 --output $candidato $url
        if ($LASTEXITCODE -ne 0) { throw 'Fallo al descargar ImageMagick.' }
    }
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $candidato).Hash -ne $sha) {
        throw "SHA-256 inesperado. Comprueba el archivo $candidato antes de continuar."
    }
    if ($candidato -ne $archivo) {
        Move-Item -LiteralPath $candidato -Destination $archivo
    }
    New-Item -ItemType Directory -Force -Path $magick | Out-Null
    tar.exe -xf $archivo -C $magick
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo extraer la edicion portatil de ImageMagick.' }
}
if ($Documentos) {
    docker.exe version --format '{{.Server.Version}}' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Inicia Docker antes de usar -Documentos.' }
    $docker = Join-Path $PSScriptRoot 'docker'
    $imagen = docker.exe image ls --quiet filex-c13:latest
    if ($LASTEXITCODE -ne 0) { throw 'No se pudieron consultar las imagenes.' }
    if (-not $imagen) {
        docker.exe build --platform linux/amd64 -f (Join-Path $docker 'Dockerfile.c13') -t filex-c13 $docker
        if ($LASTEXITCODE -ne 0) { throw 'Fallo al construir la imagen documental.' }
    }
}
# "motores" devuelve 0 incluso si solo se detecta parte de la instalacion.
# No exportar una certificacion incompleta como si la preparacion hubiera funcionado.
$inventario = & $lanzador motores --json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$motores = ($inventario | Out-String | ConvertFrom-Json).motores
$requeridos = @('imagemagick', 'ghostscript', 'ffmpeg')
if ($Documentos) { $requeridos += @('doc_libreoffice', 'doc_pandoc', 'doc_calibre') }
$faltan = @($requeridos | Where-Object { -not $motores.$_.disponible })
if ($faltan.Count) {
    throw "Faltan motores requeridos: $($faltan -join ', '). Consulta .\filex.ps1 motores y GUIA-DE-USO.md."
}
foreach ($motor in $motores.PSObject.Properties) {
    if ($motor.Value.disponible) { Write-Host $motor.Value.build }
}
$opciones = @('certificar')
if ($Importar) { $opciones += @('--importar', $Importar, '--completar') }
if ($Exportar) { $opciones += @('--exportar', $Exportar) }
& $lanzador @opciones
exit $LASTEXITCODE
