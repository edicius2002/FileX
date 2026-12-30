# R5 · Selección nativa en Windows

El 29 de diciembre de 2026 se probaron el selector nativo del ejecutable de desarrollo y el receptor OLE de WebView2. **Queda pendiente el gesto de ratón desde una ventana del Explorador.** Se usó un escritorio privado de Windows sin activarlo ni enviar entrada global. Allí `GetCursorPos` devolvió acceso denegado. Una ejecución de `DoDragDrop` agotó el tiempo y la siguiente devolvió `E_FAIL` antes de la entrega.

## Regresión de rutas largas

El diálogo y el objeto de datos del Shell entregaron la ruta de 308 caracteres mediante un alias NTFS de 190 caracteres que terminaba en `PRUEBA~1.PNG`. La sesión de Python había expandido la carpeta de lectura. Dentro de la misma sesión, `Servicio.inspect` rechazó el alias con «ruta no accesible» y leyó el nombre largo como PNG de 64 × 64, 316 bytes. La interfaz mostraba «No se pudo inspeccionar».

El [host Rust](../../apps/desktop/src-tauri/src/lib.rs) expande los alias con `GetLongPathNameW` al recibir una selección nativa. Así conserva el nombre para la interfaz y la autorización por archivo. El filtro de permisos del servicio sigue vigente.

Una segunda comprobación aisló la lectura en ImageMagick. El motor local rechazó una entrada de 327 caracteres y pudo abrirla al emplear la sintaxis extendida de Windows. El [adaptador de escritorio](../../filex/escritorio.py) usa esa sintaxis para el paso de ImageMagick una vez que FileX ha validado y abierto la entrada. La ruta visible sigue siendo la seleccionada. Se comprobó a través del adaptador una conversión con entrada de 327 caracteres y salida de 328. Dio `ok` y produjo un WebP de 2.496 bytes con el mismo SHA-256 que la CLI sobre el original de referencia. Se rechazó el siguiente intento con `destino_existente` sin alterar el archivo. La prueba con rutas largas usó disco local.

## Resultado con la corrección

Ambas vías pasaron la misma secuencia de cinco entregas. Las cinco operaciones OLE devolvieron `S_OK` y efecto de copia en las tres fases.

| Caso | Resultado en el diálogo y por OLE |
| --- | --- |
| Elegir dos veces `Lámina.雪 01.PNG` | Una entrada con firma PNG, 200 × 200 y transparencia. |
| Agregar `Foto 02.jpg` desde otra carpeta | Dos entradas. Firma JPEG de 1920 × 1080. Los siete formatos coinciden con la intersección de las respuestas de `list_targets` para PNG y JPEG con ImageMagick disponible. |
| Solicitar acceso antes de elegir, inspeccionar un vecino sin seleccionar o incluirlo en `inspect_batch` | El puente devolvió `sin_sesion` en los tres casos. |
| Quitar el PNG y vaciar después la lista | Al quitar el PNG perdió acceso solo ese archivo. Al vaciar la lista también se denegó el JPEG. El botón de conversión permaneció desactivado sin carpeta de salida. |
| Elegir dos veces la ruta de 308 caracteres | Una entrada con la ruta completa, `prueba larga.png` y PNG de 64 × 64. |

Los formatos comunes fueron AVIF, BMP, GIF, ICO, PDF, TIF y WebP. Las carpetas locales de estas pruebas en `.filex-cache/r5-nativo/` fueron `FileXR577c4754f5964` para el diálogo y `FileXR5c7a0787c4731` para OLE.

En una prueba adicional del ejecutable normal, el diálogo de destino conservó una carpeta de 303 caracteres terminada en `resultado Ñ`. Se seleccionó una copia de `corpus/imagen/alpha.png` de ruta corta llamada `Ronda.png`. FileX publicó `Ronda.webp` de 2.496 bytes en la carpeta larga. Se comprobó la firma RIFF/WEBP. La segunda solicitud se rechazó por nombre ocupado y conservó los bytes y la fecha de modificación en nanosegundos. Esta prueba usó el auxiliar local `.filex-cache/r5-nativo/carpeta.py` adaptado de R1. La salida quedó en `FileXR54eacd063921d`. La entrada de 308 caracteres se probó hasta la inspección.

## Reproducción con el diálogo

Usar Windows x64, los [requisitos de escritorio](escritorio.md), los originales de Git LFS de `corpus/imagen`, ImageMagick en `PATH` y un Python de automatización con `pywin32` y `playwright`. Playwright se conecta al WebView2 instalado. El proceso de FileX puede usar otro intérprete.

```powershell
$env:FILEX_PYTHON = (Resolve-Path .venv-migracion/Scripts/python.exe).Path
npm.cmd --prefix apps/desktop run build
cargo build --locked --manifest-path apps/desktop/src-tauri/Cargo.toml --features custom-protocol
python -X utf8 -m bench.migracion.r5_nativo
```

El [comprobador](../../bench/migracion/r5_nativo.py) crea archivos y un perfil WebView2 únicos en `.filex-cache/r5-nativo/`. Abre el diálogo desde la interfaz y escribe la ruta en el control de Windows. Restringe los mensajes al proceso de prueba. Comprueba los nombres completos, las firmas y la lista de formatos en el DOM. Las comprobaciones negativas de permisos llaman al puente real de Tauri. No se inicia una conversión. FileX usa su directorio local habitual de sesiones.

## Entrega OLE y alcance

Un auxiliar local de banco enlazó la biblioteca de escritorio de la misma compilación con el contexto de Tauri y la interfaz empaquetada. En el hilo de interfaz obtuvo un `IDataObject` del Shell mediante `SHParseDisplayName`, `SHBindToParent` e `IShellFolder::GetUIObjectOf`. Invocó `DragEnter`, `DragOver` y `Drop` en el `IDropTarget` registrado en `Chrome_WidgetWin_0` y repitió las comprobaciones del diálogo. La automatización observó el cambio en la lista antes de evaluar cada resultado, incluso en el duplicado.

En este equipo, tras configurar el entorno del bloque anterior, el auxiliar se vuelve a enlazar con `.filex-cache/r5-nativo/build.cmd` y se ejecuta con `python -X utf8 .filex-cache/r5-nativo/ole.py`. Las rutas de compilación de Cargo y la propiedad interna de Windows que permite localizar el receptor dependen de esta instalación. El auxiliar queda fuera del repositorio y del producto. La prueba cubre la entrega al receptor y la propagación a Rust, TypeScript y Python. No cubre la selección visual en el Explorador, la trayectoria del puntero ni la elección del receptor por Windows.

Para cerrar la prueba manual, abrir el ejecutable normal, arrastrar el PNG desde el Explorador, repetirlo y añadir el JPEG de la otra carpeta. Verificar que solo hay dos entradas y que los formatos coinciden con la intersección. Vaciar la lista y arrastrar el PNG de la ruta larga dos veces. Debe aparecer una sola fila con `prueba larga.png` y la firma PNG de 64 × 64.
