# FileX R8 en Windows

El 30 de diciembre de 2026 se instaló el paquete Python de `20e96d6` junto al de `e29ef5a`. Ambos declaran `0.3.0rc4`. Para distinguirlos, consultar `VERSION.txt` y `sha256.json` en cada carpeta. Las modificaciones del repositorio posteriores a la copia requieren otra instalación para llegar al cliente.

## Inicio y selección del intérprete

~~~powershell
$mcp = Join-Path $env:LOCALAPPDATA 'FileX\mcp'
$actual = Join-Path $mcp 'migracion-r8-20e96d6'
$anterior = Join-Path $mcp 'ocr-experimental-cuda-e29ef5a'
& "$actual\filex.ps1" --version
& "$actual\filex-escritorio.ps1" -Comprobar
~~~

Para abrir la ventana, ejecutar la última línea sin `-Comprobar`. El lanzador acepta `-Paquete` y `-Interprete` con rutas de confianza. Usa por defecto su propia carpeta y `.venv-motores\python.exe`. Si falta el intérprete o la importación proviene de otro paquete, corregir esas rutas. El binario de desarrollo incluye la interfaz compilada. El host inicia el adaptador de Python al abrir una sesión con documentos seleccionados.

Una compilación con `custom-protocol` también puede usar un wheel instalado. Definir `FILEX_PYTHON` con la ruta absoluta al intérprete del entorno, dejar `FILEX_HOME` sin definir e iniciar el ejecutable directamente. En ese caso Python se ejecuta con `-I`. Para una copia independiente del código fuente, el lanzador comprueba `FILEX_HOME` y usa `-s -P`. El directorio de documentos queda fuera de la búsqueda de módulos.

El MCP usa el SDK 2.4.0 del entorno de motores con Python 3.11.18. La copia local tiene 77 archivos verificados en el manifiesto del paquete, nueve enlaces a entornos y cinco a recursos OCR. Conservar los destinos de los enlaces al actualizar. El wheel independiente no instala los motores ni los modelos. La utilidad Rust `filex-probe` y la extensión PyO3 de R4 son experimentos de banco. La CLI de uso cotidiano sigue siendo Python.

## Activación y vuelta atrás

En los dos perfiles generales, `$HOME\.codex\config.toml` y el `config.toml` de la cuenta de Orca en `$env:CODEX_HOME`, se sustituyó únicamente la ruta de `filex.ps1` en `[mcp_servers.filex]`. Se conservó `--raiz .`. Los perfiles específicos de otros proyectos conservan sus propias rutas. Una sesión que ya está ejecutándose conserva el proceso previo hasta reconectar el MCP o reiniciar el cliente.

1. Dejar terminar los trabajos activos antes de reconectar. Consultar `respaldo-mcp.json` en la carpeta nueva. Contiene solo las secciones previas de FileX, por perfil. `lanzadores-previos.json` guarda las rutas.
2. Para revertir, confirmar que existe `$anterior\filex.ps1`. En cada perfil actualizado, cambiar solo el argumento que sigue a `-File` por la ruta anterior del respaldo. Si el argumento ya cambió desde R8, revisar el cambio antes de editar. Conservar las raíces autorizadas y el resto del perfil.
3. Reconectar y comprobar `inspect` con un PNG permitido y `job` con un trabajo previo terminado. Para volver a R8 repetir el cambio hacia `$actual\filex.ps1`. No borrar registros, salidas ni entornos compartidos.

## Comprobaciones reproducibles

En la raíz del repositorio, usar el entorno preparado según el [manifiesto de A1](../../bench/migracion/MANIFIESTO.md). Se necesitan los archivos de Git LFS, los documentos de prueba y la imagen local `filex-c13:latest`. Para revisar la captura guardada sin iniciar motores añadir `--captura .filex-cache\r8\captura` al comando de paridad.

~~~powershell
$python = Join-Path $actual '.venv-motores\python.exe'
& $python -X utf8 ci/paridad_migracion.py --referencia contracts/v1/casos.json
& $python -X utf8 -m bench.migracion.actualizacion_mcp "$anterior\filex.ps1" "$actual\filex.ps1"
& .\.venv-migracion\Scripts\python.exe -I -X utf8 ci/paquete.py --sin-red
~~~

Con `--edad <PNG>` el ensayo de actualización incorpora un recorte sintético de edad. Cada arranque trabaja sobre la misma carpeta de datos y el mismo registro temporal. Al volver a la versión anterior se pudieron consultar los trabajos de ambas versiones, incluido AGN. Se conservaron los TXT, JSON y WebP. Los tres WebP tuvieron la misma huella SHA-256, `e6678b82dd9cf4053eac7630b5ce7b421fbcab00c774af14e1c6e145ef5ffe6f`.

Las 12 respuestas de A1 coincidieron con la referencia y se comprobaron sus inventarios. Los sondeos documentales indicaron `build_distinto`, como en la captura local de R3. Se usó la imagen `sha256:3def4d4b40713da27a9e98137a0dce169231c1663413042b3752cdcc62e6080f`. El SDK advierte sobre la obsolescencia de `roots`. Conservar el confinamiento al actualizar el SDK.

Pasaron 101 pruebas de migración, nueve de Rust y la compilación de TypeScript. Se verificó el adaptador del wheel desde un directorio con un `filex.py` ajeno, la independencia de una extensión incompatible, el prototipo PyO3 en su intérprete y el WebP de la sonda Rust frente al de la CLI. Se comprobó el lanzador de escritorio sin abrir la ventana. La distribución local no constituye una publicación multiplataforma.

| Artefacto local ensayado | SHA-256 |
|---|---|
| filex-0.3.0rc4-py3-none-any.whl | `74cc1148717c119c1710d4bf75d9e30d9f212dae773e759ca6d8e6b4dbe76b0c` |
| filex-desktop.exe, desarrollo con interfaz incluida | `cca7a9cc75a14c778f93454f21b5d2c679c51ada03af99778ed1ec096b418ce7` |
| filex-escritorio.ps1 | `317845791b95a27b62a3f4dd095694616cd6e6d2b649e03f51b91f3c754798bb` |
| filex-probe.exe | `b0d9e120b517607b4139238d19c1056f87d1b8a0e7dc5037c5eaa07ca3caba4b` |
| filex_r4.pyd | `ae022364c892995ee89885aede77d52159e8b25813d1b9570e4244ff79449d41` |
