# Lanzador para una copia local junto a filex-desktop.exe.
[CmdletBinding()]
param(
    [string]$Paquete,
    [string]$Interprete,
    [switch]$Comprobar
)
$ErrorActionPreference = 'Stop'
if (!$Paquete) { $Paquete = $PSScriptRoot }
if (!$Interprete) { $Interprete = Join-Path $Paquete '.venv-motores\python.exe' }
$anterior = @{}
foreach ($nombre in 'FILEX_HOME','FILEX_PYTHON','PATH','PYTHONPATH') {
    $anterior[$nombre] = [Environment]::GetEnvironmentVariable($nombre, 'Process')
}
try {
    $exe = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot 'filex-desktop.exe')).Path
    $env:FILEX_HOME = (Resolve-Path -LiteralPath $Paquete).Path
    $env:FILEX_PYTHON = (Resolve-Path -LiteralPath $Interprete).Path
    $env:PYTHONPATH = $env:FILEX_HOME
    $motores = Split-Path -Parent $env:FILEX_PYTHON
    $env:PATH = "$motores\ImageMagick;$motores\Library\bin;$motores\Scripts;$motores;$env:PATH"
    & $env:FILEX_PYTHON -B -s -P -X utf8 -c 'import os,sys,pathlib,filex.escritorio as e; sys.exit(0 if sys.version_info >= (3,11) and pathlib.Path(e.__file__).resolve().parents[1] == pathlib.Path(sys.argv[1]).resolve() else 1)' $env:FILEX_HOME
    if ($LASTEXITCODE) { throw 'No se pudo iniciar FileX. Revise -Paquete e -Interprete (Python 3.11 o posterior).' }
    if ($Comprobar) {
        Write-Output "FileX listo en $env:FILEX_HOME con $env:FILEX_PYTHON"
    } else {
        & $exe
    }
} finally {
    foreach ($nombre in $anterior.Keys) {
        [Environment]::SetEnvironmentVariable($nombre, $anterior[$nombre], 'Process')
    }
}
