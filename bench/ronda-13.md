# Round 13 · Table reading order, searchable PDFs and transparency

**26 December 2026 · Windows build 26300 · Python 3.11.18.** Measurements
compare the working tree with the 0.2.0 installation on this computer.
All documents for the checks below are synthetic or come from the repository.

## Table reading order

**MEASURED** on the 240 synthetic layouts below. An intermediate version
used nearby pairs when fewer than five distant pairs qualified. The final
`--por-filas` implementation scores slopes between −6% and +6% in steps of
0.5 percentage points on up to 256 boxes. It applies the winning slope to
all boxes. The default reading mode is unchanged.

The [reproducible sweep](../scripts/ensayar_filas_ocr.py) uses 240 generated
layouts with 3 or 7 rows, 4, 6 or 9 columns, four column spacings, five
slopes, and two noise levels. Each layout has a deterministic shuffle,
gaps and repeated values. The expected order comes from the original grid.

| Result | Previous | Intermediate | Final |
| --- | ---: | ---: | ---: |
| Tables in exact reading order | 162/240 | 211/240 | 240/240 |
| Cell strings retained, including repetitions | 6,190 | 6,190 | 6,190 |

The intermediate version improved 49 cases and regressed on none.
Of its 29 ordering errors, 27 occurred at slopes of ±0.055. That version
was never committed. The command below reproduces the final column.
The same layouts guided development, so the result measures ordering on
a known regression set. **PENDING** validation on independent scans.
OCR can also misread a
digit, split a cell, or omit it. Empty positions have no placeholder in
the plain text. Independent real tables are still needed.

```powershell
python -m scripts.ensayar_filas_ocr --sinteticas
python -m unittest pruebas.test_tablas_ocr
```

## Searchable PDF controls

The [PDF check](../scripts/comprobar_pdf_buscable.py) uses Tesseract with
English data, Ghostscript and ImageMagick. The two-column case checks a
fixed word order and locations defined before recognition, even if the
PDF and TSV share the same error. The original six-word case and the new
20-word case each had a maximum displacement of one pixel against TSV
at 144 dpi. Rendering the PDFs back to grayscale produced zero differing
pixels. The tests reject interleaved columns, a shifted layer, changed
digits and invalid coordinates. Mouse selection, copy and search in a
viewer still require a separate check.

```powershell
python -m unittest pruebas.test_pdf_buscable
python scripts/comprobar_pdf_buscable.py --gs (Get-Command gswin64c).Source --magick (Get-Command magick).Source --tesseract "C:\Program Files\Tesseract-OCR\tesseract.exe" --dos-columnas
```

## PNG to WebP

Four PNG inputs covered the corpus palette image, a gradient, uniform
partial opacity and a single transparent pixel. ImageMagick 7.1.2-38
confirmed identical alpha planes for each original conversion. Separate
copies were flattened against white. Previously all eight outcomes were
`ok_parcial`. The new verifier accepted the four transparent images and
reported `fallo` with rule `I2` for the four flattened copies.

The automatic check establishes the presence of actual transparency.
It does not compare every alpha value. Its budget is 65,536 pixels and
1 MiB per file. Unsupported or ambiguous planes remain unverified.

```powershell
python -m unittest pruebas.test_verificacion_cobertura.Imagenes
python -m filex --raiz . convertir corpus/imagen/alpha.png prueba-r13.webp --json
```

## Integration

All six engines were recertified from an empty cache. The 233 entries
matched the previous verdicts and coverage, with 228 passes and five
expected skips. The 173 packaged probes were refreshed only after this
comparison. Contract fingerprint on Python 3.11 is `d84cd99da0156daa`.
Use the [Round 11 commands](ronda-11.md#reproduction) with new report paths
to repeat certification and audits.

Three local workers audited 243 chains using separate temporary directories.
All 203 document routes and 40 native routes ran. The verdicts were unchanged
from Round 11, with 206 passes and 37 warnings. The final content checks
recorded 231 matches, seven single-page outputs and five single-frame
outputs. Three chains changed their steps compared with the previous plan.
EPUB to RTF used LibreOffice for the last step. PPTX to JPEG and TIFF
went through PDF. All three passed their final content checks.

The Windows setup used FFmpeg 8.1.2, ImageMagick 7.1.2-38, Ghostscript
10.08.0 and Docker 29.7.2 with the local `filex-c13` image. The package
installed offline and retained all five probe files. An independent cache
reused all 233 entries. A real MCP client using SDK 2.4.0 received one
`ok` and one `ok_parcial` in a batch with 200 × 200 and 257 × 257 PNGs.

Of 345 targeted tests across 19 modules, 341 passed and four were skipped.
After rendering the missing 400 dpi fixture separately, all five geometry
tests passed, including that skip. The other skips covered a missing
rasterization route, an opt-in GPU worker and replacement of an open file
that Windows blocked. Free GPU memory at the initial check was 5,521 MiB,
below the 6,000 MiB threshold. CPU load was 20% at that check. The suite
overlapped the chain audit, so its timing is unsuitable for benchmarking.
