# Replaying Chinese OCR evidence locally

**MEASURED · FileX 0.2.0 at `0f02051` · six development pages.**
[The adapter](scripts/evidencia_chino.py) reconstructed both cached readings
on all six pages using Python 3.11 and the standard library. Five vertical
readings required only a permutation. One also required reversing the
characters of a wide heading. Preserving that distinction lets a reviewer
change reading order without changing a single recognized character.

| Check after saving and reloading | Result |
| --- | ---: |
| Input PNG bytes matching the cached SHA-256 | 6/6 |
| Original indices, literals and quadrilaterals matching the cache | 135/135 |
| Vertices in their original sequence, without rounding | 540/540 |
| Recognition scores preserved at the same index | 135/135 |
| Extra occurrences of identical lines preserved | 1/1 |
| Original UTF-8 TXT matching cached `text` | 6/6 |
| Reordered literals preserving the full multiset of lines | 6/6 |
| Reordered literals alone matching `text_vertical` | 5/6 |
| Legacy replay matching both `text_vertical` and `ocr_chino_pp.vertical` | 6/6 |

**MEASURED.** The six page counts were 16, 26, 16, 18, 21 and 38.
The fourth page had the repeated line. Only the first needed a character
reversal. The inputs were read-only copies of completed v6-small cache rows
and matching PNGs. The rows report RapidOCR 3.9.2, ONNX Runtime 1.29.0 and
CUDA as the original provider. Replay used CPU only and ran no inference.
PNG density was about 200 dpi on both axes. None of the six rows supplied
weight hashes. Their shared script digest differed from the available pilot
script, so even its current weight checks cannot establish historical weights.

**PENDING.** These checks measure preservation. They do not establish correct
reading direction, character error, names, amounts, field associations,
omissions, inversions against a human reference or accuracy on held-out
pages. No new timing, memory or human review measurements were taken.

## Reproduce offline

**MEASURED.** Run from a checkout with Python 3.11 or later. These examples
use synthetic identifiers. Supply one local pilot JSON and its same-stem PNG
per page. Reuse the document and import IDs across the batch. Pass the
one-based PDF page explicitly.

```powershell
python -B -m unittest pruebas.test_evidencia_chino pruebas.test_chino_pp
python -B bench/scripts/evidencia_chino.py .filex-cache/in/demo_0001.json --image .filex-cache/in/demo_0001.png --document-id d1 --page 1 --run-id import1 --save
```

Without `--save` the command only checks the round trip. With it, each call
creates a fresh `.filex-cache/evidence-*` directory in this checkout.
It writes `page.json`, plus `original.txt` and `vertical.txt` when recoverable.
Every file uses exclusive creation and byte readback. The summary contains
counts, replay flags and the generated directory name. A failed conversion
returns a nonzero status and a generic error. Discard any incomplete directory
after an I/O error. Keep this ignored directory private. Use trusted local
inputs and a private checkout. This bench command does not provide the core's
confinement or transactional publication.

To try a new order in memory, load `page.json` as `page` and use the following
check. Reversal here exercises a deliberately different permutation.

```python
from collections import Counter
from bench.scripts.evidencia_chino import render

source = render(page, original=True)
trial = dict(page, order=list(reversed(range(len(page["boxes"])))))
assert Counter(render(trial).split("\n")) == Counter(source.split("\n"))
assert render(trial, original=True) == source
```

## Local contract · `filex.ocr-evidence/1`

**MEASURED.** The following fields describe the serialized page. JSON
`null` denotes unknown data. The output excludes input paths, sample labels,
reference text and images.

| Fields | Meaning |
| --- | --- |
| `document_id`, `page_id`, `pdf_page`, `printed_page`, `run_id` | Persistent caller-assigned document and run tokens. Page ID combines the document token and one-based PDF page. Printed page is unknown. Use a new run token for each distinct capture. A legacy import token identifies the snapshot, since the original invocation ID is unavailable. |
| `source_sha256`, `cache_sha256` | PDF digest from `pdf_sha256` when present and digest of the exact cache bytes read by the CLI. The latter can detect a changed snapshot even if a token was reused. |
| `image` | Cached `sha256`, byte-match flag `verified`, PNG `size_px` in width-height order, horizontal and vertical `dpi` from metric pHYs, `rotation_deg` and `image_to_source`. A supplied PNG must match the cache digest. Without a PNG the dimensions and density remain unknown. |
| `engine` | Variant, RapidOCR, ONNX Runtime and OpenCV versions, provider, threads, historical `ms`, script digest and `weights_sha256` keyed by `det`, `rec`, `cls`. The adapter accepts explicit per-stage digests only. |
| `has_text`, `boxes[]` | Each original slot carries `index`, `polygon`, `literal`, `confidence`, `character_confidence` and a separate `review` with status, correction and reason. Review starts unreviewed. Rendering ignores corrections. |
| `order` | A permutation of all zero-based source indices, initially the identity. The source array stays fixed. The stable occurrence key is the tuple of document ID, PDF page, run ID and index. |
| `legacy_vertical` | Optional verified legacy view with its own permutation and a separate `reverse` list of original indices. Only `render(page, legacy=True)` applies these character reversals. |

Polygons are four ordered image-pixel pairs with origin at the upper left,
x right and y down. A known `image_to_source` is a finite 3×3 homogeneous
matrix multiplying the column vector (x, y, 1) into the source frame before
division by the third component. Missing rotation and transform stay null.
The cache alone cannot recover the PDF mapping, deskew or crop offsets.

**MEASURED · rejection and recovery rules.** The writer joined predictions
with LF. The adapter splits on LF alone, retaining whitespace, empty slots
and repetitions. The original line count or box array disambiguates an empty
page from one empty line. It checks declared line and character counts,
all available array lengths, finite vertex pairs and numeric scores in
[0, 1] before pairing slots. An absent score array or an explicit null score
stays unknown. Zero is preserved. A short array, even an empty one on a
nonempty page, fails. There is no per-character score or calibration in
these cache rows.

Missing geometry leaves a null polygon. Missing literals prevent TXT
reconstruction. Neither case supports verifying the legacy view. When the
inputs exist, replay recomputes the old band sorts with indices attached,
then checks the cached vertical string. It never matches boxes by text.
Duplicate JSON keys, incomplete rows marked false, invalid permutations
and inconsistent replay fail. Equal lengths cannot detect an arbitrary
same-length shuffle of scores. The flat cache also loses embedded LF
boundaries. Future writers should capture one structured record per prediction.

## Proposed integration

**PENDING.** No production code, public options or default TXT behavior changed.

1. Add an opt-in capture at `filex/ocr_chino_pp.py` inside `cargar().leer`,
   immediately after the single reader call. Capture aligned raw predictions
   before `vertical`, with the hashes verified by `_verificar` for that session.
   Keep existing text generation intact.
2. Carry the option from `sidecar.Registro.procesar` to `_trabajador`.
   Return a bounded, versioned page payload on the private worker channel
   alongside the current response. The worker must leave no extra files.
3. In `ocr._leer`, validate indices, image digest, dimensions and run identity
   before combining native PDF text with OCR. Keep native text and text-only
   readers separate. In `_historico` retain per-reader evidence across consensus.
   Publish only requested, verified outputs under core confinement. Expose
   paths, counts and warnings to MCP. Keep text, polygons and reviews local.
4. In the next round, feed region-order proposals into `order` and compare
   repeated occurrences by their keys. Check horizontal controls and mixed
   layouts separately. Record source transforms at rasterization and test
   inverse mapping against synthetic landmarks before enabling crop review.
