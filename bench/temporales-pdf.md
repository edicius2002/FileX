# Temporary PDF files on Windows and compressed pages

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/temporales-pdf.md)

**MEASURED on 22/12/2026** in Windows x64 with Python 3.11.18. To repeat the regressions from the root of the repository executes
`python -X utf8 -m unittest pruebas.test_watcher_n pruebas.test_documentos_fiabilidad pruebas.test_pdf_comprimido`.

## N38

With newly created directories, without lock and zero-age threshold, they were left 35 without picking up 400 attempts. With the subtraction of entire marks in nanoseconds, zero remained 2.000. The controls set two watches that represent the same instant, a future date and consecutive sweeps. Local observation does not retrospect the cause of the two bugs in Windows hosted.

## Pages of Pandoc

With Docker 29.7.2, `filex-c13@3def4d4b4071` and Ghostscript 10.08.0, three DOCX, Markdown and TeX conversions generated PDF from one page. Another Markdown generated six pages. The previous counter returned zero in the four. When reading the page tree of the compressed objects, the four counts matched Ghostscript. To repeat the first three cases run
`python -m filex certificar --motor doc_pandoc --repetir`.

The check requires a consistent reference table. Limits the analysis to 8 MiB of entry and 2 When there are no visible pages and you can't verify the compressed tree, it persists P1. The count does not verify the graphical fidelity.

**PENDING** · Medir N40 with real concurrence and decide the distribution of the image to C51. The change of image forces to renew 40 probes.
