# Follow-up on the FileX 0.3.0rc2 checks

The release package is unchanged from [the local rc2 build](rc2.md).
This follow-up extends the laboratory audit and records two independent
platform checks and a startup experiment. No OCR ran.

## Measured route coverage

The [original audit](rutas_rc2.csv) had 261 multi-step rows, including
two with no image reference. We repeated the two pending conversions
from their original reports, kept only matching engine builds and steps,
and ran [the summarizer](resumir_rutas.py) with `--exigir-referencia`.
The original reports returned exit code 1 in this mode. Replacing the two
pending rows with fresh measurements returned 0.

| Input and target | Reference path from the intermediate | Relative RGB error | PDF verdict |
|---|---|---:|---|
| EPUB to PNG | DOCX to PDF to PNG | 0.106262 | Partial |
| Markdown to PNG | PPTX to PDF to PNG | 0.108724 | OK |

The [PNG checks and negative controls](png_rc2.md) describe the 0.12
threshold and the shared renderer. The two content fields changed from
`sin_referencia` to `coincide`. All other CSV fields stayed the same.
In total, 250 outputs matched the tested properties, six had a single-page
comparison and five a single-frame comparison. All [36 warnings](warnings.csv)
kept the same format pair and rule codes. The 235 direct entries, including
three partial checks and five skips, were unaffected. The plan still reaches
479 distinct pairs across 35 extensions.

For a fresh audit, use the [rc2 environment](candidato.md#package-and-reproduction)
and run the following from the checkout using fresh output paths. Use the same cache throughout.

```powershell
python -B scripts/matriz_rutas.py --instalacion --salida plan.json
python -B scripts/matriz_rutas.py --grupo A3 --ejecutar --auditar --sin-ocr --salida docs.json
python -B scripts/matriz_rutas.py --grupo B3 --ejecutar --auditar --sin-ocr --salida native.json
python -B bench/comparativa-2026/resumir_rutas.py plan.json docs.json native.json --exigir-referencia --salida strict.csv
```

If an earlier A3 report from the same installation still has missing
references, reuse the same inputs and plan. Supply new results first.
The following commands are specific to a previous audit with the two
pending PNG cases. All output names must be unused.

```powershell
python -B scripts/matriz_rutas.py --grupo A3 --origen epub --origen md --ejecutar --auditar --sin-ocr --pendientes docs.json --salida review.json
python -B bench/comparativa-2026/resumir_rutas.py plan.json review.json native.json --previos docs.json --exigir-referencia --salida reviewed.csv
```

The stricter mode retains the CSV for investigation if a reference is
missing. A failed job, unknown content status, error or mismatch fails
with either mode. Inconsistent engine steps and positive matches without
supporting audit evidence are rejected before writing a summary.

## Performance and platform decisions

- The [startup trial](arranque_rc2.md) overlapped two probes. The installed
  CLI gained 2.29 ms in one round and lost 0.965 ms in the next. The
  package keeps the current implementation and the [previous performance
  comparison](rc2.md#timing-on-the-same-i1-cli-workload) still applies.
- The [Linux container](plataformas_rc2.md) reproduced all 156 applicable
  Windows verdicts and coverage fields, including one same-format skip.
  The cache import and reuse checks also passed. Native Linux with six
  engines remains pending.
- The [Windows video checks](plataformas_rc2.md#windows-gpu-and-cpu-fallback)
  decoded all 24 frames from each of four CPU outputs. The 6,000 MiB
  memory guard prevented a GPU attempt. The measured driver reports NVENC
  API 13.0 and the previously tested Windows FFmpeg build requires 13.1.
  A hardware pass remains pending.

## Regression checks

The Windows integration selection ran 492 tests across 41 modules with
Python 3.11 and the local engines. Of those, 490 passed and two skipped.
Windows prevented replacing an open document. The other skip required
the optional PDF reader. All three PDF comparison tests, including that
case, passed separately under Python 3.13 with PyMuPDF.

Six summary tests and eleven selected content checks also passed, as did
all nine repository integrity checks. Ruff found no new diagnostics. The
two existing audit scripts still have 15 prior style findings. The
44 Python and JSON files in the local wheel matched the checkout after
newline normalization.

To reproduce the 41-module run in PowerShell, use the following from the
repository root with the local engines available.

```powershell
$modules = @(
    "test_avi", "test_avi_r7", "test_avi_r8", "test_avi_r9",
    "test_avisos_salida", "test_certificacion", "test_contrato_v", "test_cuadros_r3",
    "test_d9_r3", "test_datos_csv", "test_descubrimiento_cli", "test_documentos_fiabilidad",
    "test_duracion_r7", "test_firmas_cierre", "test_fotograma", "test_grafo_rasteriza",
    "test_hito1", "test_hito5", "test_hito7", "test_ico_r3",
    "test_ico_r5", "test_instalacion", "test_libros_r11", "test_libros_r5",
    "test_libros_r7", "test_libros_r8", "test_libros_r9", "test_odp_pptx",
    "test_pdf_comprimido", "test_perfiles", "test_presentaciones_r3", "test_presentaciones_r6",
    "test_recursos_r4", "test_renovar_sondeos", "test_rutas_contenido", "test_rutas_portables",
    "test_secuencias_r11", "test_sondeo", "test_verificacion_cobertura", "test_visual",
    "test_watcher_n"
)
python -B -X utf8 -m unittest -v ($modules | ForEach-Object { "pruebas.$_" })
```
