# PNG checks for EPUB and Markdown

The [rc2 audit](rc2.md) recorded two PNGs without a reference raster.
A follow-up with the [same six engines](MANIFIESTO.md) rechecked only
those two pairs on Windows, using CPU and no OCR. Both matched the new
reference check. The original [route table](rutas_rc2.csv) stays unchanged.

## What the check covers

For LibreOffice PNG exports without a prior raster or PDF, the lab auditor
reads the native DOCX or PPTX body and checks the fixture markers
`FileX 2026` and `Texto de prueba` in order. It exports that same intermediate
to a temporary PDF using a separate LibreOffice invocation. Ghostscript
renders the PDF at 150 dpi. ImageMagick normalizes both renders to sRGB
on white and reduces them to 96 × 96 pixels using Lanczos. The existing
RGB comparison divides total absolute channel error by the reference
image's distance from white. The maximum allowed ratio remains 0.12.

| Input | Intermediate | Reference PDF verdict | First ratio | Repeat ratio |
|---|---|---|---:|---:|
| EPUB | DOCX | ok_parcial | 0.105730 | 0.108352 |
| Markdown | PPTX | ok | 0.108724 | 0.108724 |

Both runs found the markers and a single matching page per fixture. The
EPUB fixture carries a timestamp that varies between runs. The DOCX has
no explicit page break for the PDF verifier to check. The audit records
that partial result separately. Missing engines, an unusable PDF or a
blank reference leave the result at `sin_referencia`. The next run with
`--pendientes` now retries such rows.

In separate negative controls using the original rc2 input fixtures,
both untouched PNGs passed. Whitening the entire image or the lower band
containing the sample sentence failed in all four cases. The band started
at row 209 in the 817 × 1057 EPUB render and row 120 in the 960 × 540
Markdown render, counting from zero.

| Input | Untouched | Entire image white | Body sentence erased |
|---|---:|---:|---:|
| EPUB | 0.108460 | 1.000000 | 0.552248 |
| Markdown | 0.108724 | 1.000000 | 0.708873 |

The two branches share LibreOffice's document import and layout. They can
share a rendering defect. The thumbnails can miss individual glyph changes,
fine detail or a change in aspect ratio. These checks apply only to the
laboratory fixtures. They leave production conversion verdicts and the
[36 warnings](warnings.md) unchanged.

## Reproduction

Use the original installation and cache with the same route timings and
an unused output path. A prior full audit can also be supplied through
`--pendientes` to select the two unresolved pairs.

```powershell
$env:PYTHONHASHSEED = "0"
$env:MAGICK_OCL_DEVICE = "OFF"
python -B scripts/matriz_rutas.py --grupo A3 --origen epub --origen md --ejecutar --auditar --sin-ocr --salida png-review.json
python -B -m unittest pruebas.test_auditar_cadenas.Contenido.test_pendientes_compara_el_plan_completo_y_repite_diferencias pruebas.test_auditar_cadenas.Contenido.test_png_oficina_contrasta_el_pdf_sin_publicarlo_ni_ocultar_perdidas pruebas.test_auditar_cadenas.Contenido.test_png_oficina_texto_perdido_o_referencia_inconclusa
```
