# Comparación de rutas y contenido AVI

**MEDIDO el 22/12/2026** en Windows x64 con Python 3.11.18, FFmpeg 8.1.2,
ImageMagick 7.1.2-38 y los motores documentales de la
[certificación](../README.md#certificación-del-22122026).

```sh
python -X utf8 -m unittest pruebas.test_rutas_contenido pruebas.test_avi
python -m filex certificar --motor ffmpeg --repetir
```

La ruta por WAV de 16 bits podía silenciar una señal tenue de FLAC de 24 bits
antes de codificar M4A. El paso PNG → PDF → TIFF podía perder el canal alfa y
reducir de 16 a 8 bits. Los controles contrastan esas rutas con la conversión
directa y comprueban también MP3 → M4A y MP3 → Opus. En cinco contenedores con
dos pistas, los diez cotejos de la primera pista hacia WAV y FLAC coincidieron
byte por byte con la decodificación de referencia.

Al renovar los tiempos, la ruta CSV → XLSX → HTML → TXT con un paso intermedio
entre HTML y TXT cambió de Markdown a EPUB. La prueba original exigía Markdown.
La comprobación separa la ruta elegida por coste de las rutas aisladas. En cada
salida exige conservar las dos filas con el importe asociado a cada producto.

En AVI, cuatro orígenes (MP4, MOV, MKV y WebM) daban 2,0907 segundos de
contenedor para dos segundos de vídeo. Se detectaron paquetes AAC de relleno.
Con `-avoid_negative_ts disabled` en la codificación a AVI, los cuatro
resultados duraron 2,0267 segundos y mantuvieron los 48 fotogramas y los tonos
de 440 y 880 Hz en su orden. Se mantuvo la tolerancia de 50 ms.

**PENDIENTE** · La sonda lee cabeceras, bloques e índice de AVI RIFF simple.
OpenDML queda fuera. La decodificación de fotogramas y tonos se efectuó como
prueba independiente. Quedan cuatro avisos sobre profundidad de bits en FLAC
y la repetición en un segundo equipo físico.
