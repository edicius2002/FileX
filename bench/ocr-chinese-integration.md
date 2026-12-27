# Opt-in Chinese OCR evidence

**MEASURED on synthetic inputs and development replays.** Keep the profiles
experimental. The [CLI and MCP guide](../GUIA-DE-USO.md#experimental-chinese-document-profiles)
lists the six views. Omitting the profile preserves the legacy reader,
including its historical heading behavior. A JSON destination alone is
invalid because it would otherwise implicitly select a reader.

## Local operation

Set `FILEX_PY_OCR` to the local RapidOCR interpreter when running an
installed package. The PP adapter checks pinned local ONNX weights before
loading them. The same worker supplies OpenCV for the grid check.
The FileX package requires no new dependencies. Choose CPU explicitly to
avoid a CUDA attempt. Use new paths under writable roots. A sample MCP
`ocr` argument object follows. Replace the paths with allowed local paths.

```json
{
  "entrada": "scan.png",
  "salida": "scan.txt",
  "perfil_documental": "chino_auto",
  "salida_json": "scan.json",
  "idioma": "zh-Hant",
  "dispositivo": "cpu"
}
```

MCP returns a job ID. Wait for a completed job before opening either path.
The job summary includes the profile, paths, counts, device, verdict and
controlled warnings. OCR text, images, alternatives, scores, hashes and
model locations stay out of that summary. The service rejects explicit
nulls before creating a job. A fresh local SDK 2.4.0 stdio server and
the serialized catalog agreed on all 14 properties. Cross-field constraints
are enforced in the core. The [probe](scripts/diagnostico_mcp_chino.py)
checks 30 cases, including the earlier null discrepancy. A running client's
cached tool list remains unverified.

The requested language can be `auto`, `zh-Hans`, `zh-Hant`, `zh-Hans+en`
or `zh-Hant+en`. All PP variants use RapidOCR's multilingual configuration.
The document stores the request in `requested_language` and the worker's
actual setting in each OCR page's `engine.language`. Choosing a script
does not convert the literal reading.

## Replay without inference

Both outputs are UTF-8. The document schema is `filex.ocr-document/1`.
Each entry in `pages` extends [filex.ocr-evidence/1](ocr-chinese-evidence.md).
Read only files from a trusted local run.

```python
import hashlib
import json
from pathlib import Path
from filex import ocr_documental, orientacion_chino

doc = json.loads(Path("scan.json").read_bytes())
assert hashlib.sha256(Path("scan.png").read_bytes()).hexdigest() == doc["source_sha256"]
assert ocr_documental.render(doc).encode() == Path("scan.txt").read_bytes()
detector_text = ocr_documental.render(doc, original=True)
page = doc["pages"][0]
proposed_heading = orientacion_chino.render(page, page["layout"], headings=True)
```

- `source_sha256` identifies the staged original. The run ID distinguishes
  repeated reads. The image hash covers the actual input raster per page.
  A standalone image uses page 1. PDF numbers preserve the requested range.
  Rasterized PDFs record the requested dpi. Unknown density, printed page
  numbers and image-to-PDF transforms remain null.
- `engine` records the reader variant, runtime versions, provider, device,
  language, time and verified detector, recognizer and classifier digests.
  Native PDF text uses `txtwrite` with no raster, polygons or confidence.
  The `boxes` list retains original indices, duplicate and empty lines,
  quadrilaterals, uncalibrated line confidence and separate review fields.
  Missing scores remain null.
- `layout` carries the proposed order, band and column groups, grid
  measurements, classification, reason, forward and inverse transforms and
  hypothetical heading indices. `order` is the permutation used for TXT.
  Each page joins literals with LF. The page separator is LF, form feed, LF.
  The optional heading example renders the proposed layout in memory.
- Replay checks the evidence digest, page identities and permutations.
  The selected view also checks the TXT digest. The evidence digest covers
  sorted compact UTF-8 JSON with literal Unicode excluding the digest field.
  These checks detect accidental changes. Anyone who can edit both outputs
  can recompute the hashes.

### Layout limits

The [orientation selector](ocr-chinese-orientation.md) treats a page as one
region. Only reliable vertical evidence activates [columns](ocr-chinese-columns.md).
Mixed, horizontal, table and uncertain decisions keep detector order.
The worker checks crossing rules at up to 1,600 pixels on the longest side.
Unruled tables or missed grid lines can still trigger columns.

The earlier 60% Han vote can abstain on labels with decimal suffixes.
The fallback applies only to weak vertical evidence after reliable tilt
alignment. Every box must be tall and contain at least two nonnumeric Han
followed entirely by decimal digits. At least two columns in one band must
each have two or more boxes. Grid and mixed-script vetoes take precedence.
No character or digit is removed or reversed. This explicit profile path
recovered 32/32 synthetic positions with numeric suffixes. A ruled control
retained all nine tall cells in row order. The same cells without grid
evidence triggered columns. Horizontal labels, isolated Han, numeric-only
lines and a single stack did not activate this fallback.

### Review outside the OCR job

From a checkout, pass the same page object directly to the offline pilots.
The following calls require a second verified PP reading of the same raster,
a local GLM transcript row, manually delimited sections and the exact PNG.

```python
from bench.scripts import alineacion_chino, importes_chino, revision_chino

agreement, ledger = alineacion_chino.compare(page, server_page, glm_row)
entries, amounts = importes_chino.analyze(page, sections, enabled=False)
review = revision_chino.prepare(page, png_bytes, [agreement, amounts])
```

Use [alignment](ocr-chinese-alignment.md) only with separate v6 and
v6-server runs. GLM supplies text without inferred geometry. Shared weights
do not establish independent votes. The [amount pilot](ocr-chinese-amounts.md)
needs original index boundaries and manual provenance. The [viewer](ocr-chinese-review.md)
checks image and run bindings. PDF rasters are disposable and must be
reproduced byte-for-byte for image review. No pilot changes the published
TXT or accepts an identity, amount or correction automatically.

## Limits and publication

Standard OCR admission limits still apply. Profile mode additionally caps
each worker reply at 8 MiB, each page at 3,000 boxes or native lines and
the serialized document at 32 MiB. Split large PDFs with `--paginas`.
A retry on CPU starts with an empty evidence set. Cancellation is checked
between pages, while waiting for a structured reply and during publication.

FileX reserves all destinations before recognition. It verifies the JSON
round trip and exact TXT reconstruction before publication, stages on each
target volume and checks the staged bytes. Hard links create each destination
without replacement. On failure or cancellation the job removes matching
file identities and releases reservations. Use local filesystems with hard
links and, on Linux, mounted procfs. A pair of independent filenames cannot
be committed atomically across crashes. A concurrent observer can briefly
see one path. Wait for job success. Forced termination or filesystem failure
can require manual cleanup.

## Verification

Run from the checkout using Python 3.11 with Ghostscript on PATH for the
first group and the local image dependencies for the second group.

```powershell
$tests = Get-ChildItem pruebas -Filter 'test_*chino*.py' | Where-Object { $_.BaseName -notmatch 'orientacion_chino|revision_chino|segmentacion_chino_guji' } | ForEach-Object { 'pruebas.' + $_.BaseName }
& $MainPython -B -m unittest @tests pruebas.test_ocr_documental.Document pruebas.test_ocr pruebas.test_idiomas_ocr pruebas.test_idioma_interfaces pruebas.test_idioma_motor
& $VisionPython -B -m unittest pruebas.test_orientacion_chino pruebas.test_revision_chino pruebas.test_segmentacion_chino_guji pruebas.test_ocr_documental.WorkerGrid
```

**MEASURED** on Windows at `5c1dd54`, before the explicit-language fix.
The two groups passed 169 and 35 tests with zero skips. They include
legacy and watcher checks, confinement, invalid evidence, cancellation,
a second-destination collision and the three offline pilot interfaces.
A disposable installation made with `pip install --no-index --no-deps
--no-build-isolation --target <private-directory> .` served an ephemeral
MCP request outside the source tree. One synthetic printed PNG on v6 CPU
returned two boxes, two line scores and horizontal order. Both paths and
the TXT digest matched. No active server configuration changed.

Replaying six authorized development cache rows through `evidencia_chino.adapt`
and `ocr_documental.layout` with grid evidence preserved 135/135 polygons,
scores and original literals. All six selected vertical order and matched
the prior column permutation. One heading reversal was proposed and none
applied. Inverse projection error stayed below 0.000001 pixel. The existing
cache lacked observed weight digests. No private inference was repeated.

### Explicit language regression

**MEASURED** at `5c1dd54`. The CLI accepted all six profiles with all five
languages. The 24 explicit requests failed after a simulated v6 response.
A real CPU run of the installed CLI with `chino_auto` and `zh-Hant` exited
2 with `motor OCR desconocido` and left neither output. The language check
used the weight variant as an engine name. The fix resolves the language
through `rapidocr` while retaining the selected PP variant in the evidence.

**MEASURED** after the fix. The two test commands above passed 173 and 35
tests with zero skips. All 30 simulated CLI cases published TXT and JSON
with exact replay. The three PP variants passed explicit-language checks.
Fifteen simulated invalid worker responses covering provider, device and
language were rejected without publication. Unsupported requests failed
before worker invocation.

The six supplemental installed profile probes from `4985b5b` also passed
unchanged, including the historical reader and publication failure cases.
The separate frozen candidate audit remains pending.

The installed CLI, a disposable MCP stdio server and the watcher each ran
v6 on CPU with the same generated PNG and `zh-Hant`. All three produced
identical TXT bytes. Both paired outputs passed source and TXT digest
checks and indexed replay. The watcher kept its TXT-only policy and
skipped the unchanged input on restart. For the CLI check, run from a
private directory outside the checkout with the disposable package on
`PYTHONPATH`, the local worker configured and a synthetic `scan.png`.

```powershell
& $MainPython -B -X utf8 -m filex --raiz . ocr scan.png lang.txt --perfil-documental chino_auto --dispositivo cpu --salida-json lang.json --idioma zh-Hant --json
```

Use the MCP argument object above with fresh output paths. For the
watcher, pass `--ocr rapidocr --idioma zh-Hant` with
`{"perfil_documental":"chino_auto","dispositivo":"cpu"}` in `--params`.
These checks exercise language routing. The synthetic raster supplies
no evidence about script accuracy.

**PENDING** independent blind review, handwriting accuracy, automatic region
segmentation, name and amount accuracy, broader layout controls, resource
benchmarks, CUDA and cross-platform publication checks. The synthetic and
development results establish no blind accuracy gain.
