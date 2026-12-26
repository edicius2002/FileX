# Ejecutar desde el clon sin activar Conda ni cambiar el PATH de la terminal.
$ErrorActionPreference = 'Stop'
$entorno = Join-Path $PSScriptRoot '.venv-motores'
$interprete = Join-Path $entorno 'python.exe'
$rutaInicial = $env:Path
$pythonPathInicial = $env:PYTHONPATH
try {
    if (Test-Path -LiteralPath $interprete -PathType Leaf) {
        $env:Path = "$entorno\ImageMagick;$entorno\Library\bin;$entorno\Scripts;$entorno;$env:Path"
    } else {
        $interprete = Get-Command python.exe -CommandType Application -ErrorAction Stop |
            Select-Object -First 1 -ExpandProperty Source
    }
    # -P (Python 3.11+) evita que un filex.py junto a los documentos tenga
    # prioridad sobre el clon. Se conserva el directorio para las rutas relativas.
    $env:PYTHONPATH = $PSScriptRoot
    if ($pythonPathInicial) { $env:PYTHONPATH += ";$pythonPathInicial" }
    if ($args.Count -gt 0 -and $args[0] -eq 'mcp') {
        $argumentosMcp = @($args | Select-Object -Skip 1)
        & $interprete -P -X utf8 -m filex.mcp @argumentosMcp
    } else {
        & $interprete -P -X utf8 -m filex @args
    }
    $resultado = $LASTEXITCODE
} finally {
    $env:Path = $rutaInicial
    $env:PYTHONPATH = $pythonPathInicial
}
exit $resultado
