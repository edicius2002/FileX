# FileX follow-up on the December comparison

See the [0.3.0rc1 candidate results](candidato.md) for the subsequent interface,
performance, pagination, packaging and multi-step checks.

The [original comparison](../comparativa-2026.md) describes revision `9173d67`. These checks cover subsequent changes in the working tree on Windows x64 with Python 3.11.18 and the [same local engines and test files](MANIFIESTO.md). The original measurements remain unchanged.

## Direct conversions

Two runs with all six engines agreed on the following outcomes. The second used a new cache, `--repetir` and a 210-second timeout. It supplied the measurements for the [174 packaged probes](../../filex/sondeo/), including the new ODP to PDF route.

| Engine | Full checks passed | Partial | Skipped | Failed |
| --- | ---: | ---: | ---: | ---: |
| ImageMagick | 67 | 0 | 0 | 0 |
| Ghostscript | 3 | 0 | 1 | 0 |
| FFmpeg | 85 | 0 | 0 | 0 |
| LibreOffice | 26 | 1 | 2 | 0 |
| Pandoc | 31 | 1 | 0 | 0 |
| Calibre | 14 | 1 | 2 | 0 |
| **234 entries** | **226** | **3** | **5** | **0** |

All three partial results were DOCX to PDF. The standard certification samples have no explicit breaks to check. The five exclusions were same-format PDF and EPUB, LibreOffice DOCX to TXT and EPUB to PDF, and Calibre EPUB to HTML. The separate probe refresh also tested Calibre's internal EPUB rewrite. Certification uses a single sample per direct conversion and excludes multi-step combinations.

## What changed

| Case | Result | Limit |
| --- | --- | --- |
| B1 | HTTP and MCP each reported the truncated PNG at positions 1, 5 and 10. Each job had nine successes and one failure with reason `el_motor_rechazo_la_conversion`. Retrying the corrected input preserved all nine previous modification times. ImageMagick decoded 60 WebP outputs across the six jobs after retry. | The client keeps the original input list and builds the retry. Jobs store all failures locally. Each result page exposes at most 20. Both interfaces returned 41 missing inputs in three ordered pages. |
| G1 | One PPTX export produced two verified 1500 × 844 PNGs. Visual inspection confirmed UNO above red and DOS above blue. The ODP version produced the same two files byte for byte. The intermediate PDF also exported two JPEGs. | The new CLI and Python operation requires a verifiable PDF page tree. A missing slide or failed image prevents publication. The verifier does not compare title strings with pixels. |
| G3 | With Ghostscript in the graph, selecting page 2 produced the same PNG as the second file in G1. Removing its edges suppressed the unusable option in the single-image warning and explained the PDF route. | The installed executable remained on disk during the graph test. |
| D1 | The one-page output from the comparison triggered a point 4 `P1` warning with a minimum of 2 and an observed count of 1. FileX's two-page output passed all six coverage checks. | Only a lower bound from explicit breaks between direct body text runs is checked. Extra pages and the exact placement of breaks remain unverified. |
| I1 | [Profiling 69 runs on Linux](perfil_i1.md) found a median of 181.12 ms from source and 106.02 ms with precompiled bytecode. All output hashes and alpha samples agreed. | This experiment used the original revision. Precompilation time was excluded. No engine cache or startup policy changed. |

## Repeat the checks

Use the [fixture generator](entradas.py) and environment from the [manifest](MANIFIESTO.md). Run the following commands from the repository root in PowerShell with new output folders, ImageMagick on PATH and the MCP SDK installed. The batch check uses a loopback server and a local MCP process. Its temporary copies are discarded on exit.

```powershell
$env:PYTHONPATH = "$PWD"
$env:MAGICK_OCL_DEVICE = "OFF"
$env:FILEX_CACHE_DIR = "$PWD/.venv-compara/follow-up-cache"
python -m filex certificar --repetir --timeout 210 --exportar .venv-compara/follow-up.json
python bench/comparativa-2026/reintentos.py
python -m filex --raiz . exportar-paginas .venv-compara/inputs/G1.pptx .venv-compara/slides --json
python -m filex --raiz . convertir .venv-compara/inputs/G1.pptx .venv-compara/page2.png --pagina 2
Get-FileHash .venv-compara/slides/pagina-002.png, .venv-compara/page2.png
python -m filex --raiz . convertir .venv-compara/inputs/G1.pptx .venv-compara/slides.odp
python -m filex --raiz . exportar-paginas .venv-compara/slides.odp .venv-compara/odp --json
python -m filex --raiz . convertir .venv-compara/inputs/D1.docx .venv-compara/control.pdf --json
python -m unittest pruebas.test_presentaciones_r6.ExportarPaginas pruebas.test_verificacion_cobertura pruebas.test_pdf_comprimido
```
