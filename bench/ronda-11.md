# Round 11 · Conversion coverage and OCR verification

**Measured on 23 December 2026 · Windows x64 · Python 3.11.** The local branch
`nucleo/r11-p1` started from the end of Round 10. Certification used one sample
per direct conversion and the installation's default parameters.

| Evaluation | Total | Passed | Partial | Warnings | Skipped | Failed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct conversions across six engines | 233 | 228 | 0 | 0 | 5 | 0 |
| A3 document routes | 203 | 177 | 0 | 26 | 0 | 0 |
| B3 native routes | 40 | 29 | 0 | 11 | 0 | 0 |
| A3 and B3 combined | 243 | 206 | 0 | 37 | 0 | 0 |

All 233 entries retained their Round 10 verdict and coverage. The 173 probes
were refreshed with contract fingerprint `451e47d50544e67c`. Reusing the 233
entries in another cache produced identical results. The local planner chose
216 direct and 243 multi-step routes. The 233 certification entries include
overlapping engine capabilities and excluded operations.

## Changes since Round 10

The same 243 format pairs were tested. The planner changed 15 routes, two
from PPTX, eleven from TeX, and two from TXT. The original 166 passes, 19 ICO
reduction warnings, and 13 page warnings remained. Of 45 partial results, 40
passed and five received warnings. The final cross-check found 231 matches,
seven single-page outputs, and five single-frame outputs, consistent with
the expected result for each output type.

### E-books

The evaluation retained intermediate EPUB files and the AZW3 and MOBI outputs
for ten source formats. The reader supports Pandoc's `EPUB/content.opf` package
with a cover, one chapter, and an external guide. It checks anchors, body text,
title, authors, and navigation. For PalmDOC it distinguishes the variant without
an index from the variant with a trailer on each record. Calibre coverage
remains limited to the supported profile.

All 20 samples matched. Changing a visible digit in the EPUB body while keeping
the index and table attributes unchanged triggered D9 in all 20. The
[e-book tests](../pruebas/test_libros_r11.py) cover a missing anchor and cases
with and without a chapter title. Other profiles and the visual content of
illustrations need separate checks.

### Video and images

The intermediate GIF began with an opaque full-canvas frame and used transparency
to retain pixels from earlier frames. The probe retains alpha coverage only
when the control fields and rectangles support this composition. WebP counts
ANMF blocks without adding the canvas. AVIF image tracks use sample and timing
tables for comparison.

`I-SEQ` checks the number of images or pages. An independent thumbnail comparison
covered 24 frames in 16 outputs and 25 frames in four outputs across AVIF, PDF,
TIFF, and WebP. In the five JPEG outputs, the single image most closely resembled
the last frame. FileX warns when it loses a sequence. Use `--fotograma N` to
choose a source frame. These comparisons cannot establish audio preservation,
timing, or pixel equality. See the [sequence tests](../pruebas/test_secuencias_r11.py).

## OCR and portability

The final Windows suite ran 851 tests in 536.17 seconds. Of these, 844 passed
and seven were skipped. Three required NVENC, one required CUDA, one depended
on an unavailable rendering route, one needed a local raster, and Windows
prevented replacement of an open file in the last case. After regenerating the
raster at 400 dpi, all five geometry tests passed separately. The suites overlap.
All nine integrity checks and offline package installation passed. The five
probe files were intact.

The [CPU measurements](../PLAN-OCR-GPU.md#round-11--ocr-on-cpu) cover RapidOCR,
EasyOCR, PaddleOCR, and searchable PDF output from Tesseract. Row ordering is
experimental and opt-in. On one inventory page, the number of exact amounts
in the correct cell was 2 of 13 at 200 dpi, 11 at 300 dpi, and 13 at 400 dpi.

A blank synthetic PDF produced zero characters and a warning. On a D2 scan with
an added native text line, combined recognition retained that line exactly once.
Blank scanned sheets with noise, markings, and bleed-through still need evaluation.

In the offline `filex-native:r5-receta` container with Python 3.13.14 and
read-only source, 155 ImageMagick, Ghostscript, and FFmpeg entries passed.
PDF to PDF was skipped. Of 75 targeted tests, 74 passed and one was skipped
because Docker was unavailable inside the container. The test for changes
during copying uses a simulated engine.

## Reproduction

Run from the repository root with Python 3.11, all six engines, and a new
`FILEX_CACHE_DIR`. Choose unused report filenames.

```powershell
python -X utf8 -m filex certificar --repetir --timeout 120 --exportar cert.json
python -X utf8 scripts/renovar_sondeos.py cert.json
python -X utf8 scripts/matriz_rutas.py --instalacion --grupo A3 --ejecutar --auditar --salida a3.json
python -X utf8 scripts/matriz_rutas.py --instalacion --grupo B3 --ejecutar --auditar --salida b3.json
python -X utf8 -m unittest discover -s pruebas -v
python -X utf8 ci/integridad.py
python -X utf8 ci/paquete.py --sin-red
```

Local Round 11 evidence lives in `.filex-cache/r11/` outside Git. Matrix reports
record the initial HEAD, which predates the commit for the changes being
measured. The contract fingerprint identifies the verifier under test.
The [user guide](../GUIA-DE-USO.md) explains when to refresh probes.

**Pending.** Repeat validation on a second physical computer and on native Linux
with all engines. Test full offline installation, compatible CUDA and NVENC on
Windows, long OCR batches without competing workloads, and text selection in a
viewer. Free VRAM measured 5,734 and 5,714 MiB, below the 6,000 MiB minimum.
