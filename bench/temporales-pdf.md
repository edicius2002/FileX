# Barrido en Windows y páginas comprimidas

**MEDIDO el 22/12/2026** en Windows x64 con Python 3.11.18. Para repetir las
regresiones desde la raíz del repositorio ejecuta
`python -X utf8 -m unittest pruebas.test_watcher_n pruebas.test_documentos_fiabilidad pruebas.test_pdf_comprimido`.

## N38

Con directorios recién creados, sin candado y umbral de edad cero, quedaron
35 sin recoger en 400 intentos. Con la resta de marcas enteras en nanosegundos
quedaron cero en 2.000. Los controles fijan dos relojes que representan el mismo
instante, una fecha futura y barridos consecutivos. La observación local no
identifica retrospectivamente la causa de los dos fallos en Windows alojado.

## Páginas de Pandoc

Con Docker 29.7.2, `filex-c13@3def4d4b4071` y Ghostscript 10.08.0, tres
conversiones de DOCX, Markdown y TeX generaron PDF de una página. Otro Markdown
generó seis páginas. El contador anterior devolvía cero en los cuatro. Al leer
el árbol de páginas de los objetos comprimidos, los cuatro recuentos coincidieron
con Ghostscript. Para repetir los tres primeros casos ejecuta
`python -m filex certificar --motor doc_pandoc --repetir`.

La comprobación exige una tabla de referencias coherente. Limita el análisis a
8 MiB de entrada y 2 MiB descomprimidos. Cuando no hay páginas visibles y no
puede verificar el árbol comprimido, persiste P1. El recuento no verifica
la fidelidad gráfica.

**PENDIENTE** · Medir N40 con concurrencia real y decidir la distribución de
la imagen para C51. El cambio de imagen obliga a renovar 40 sondeos.
