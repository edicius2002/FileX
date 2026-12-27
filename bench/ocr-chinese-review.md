# Offline review of one Chinese OCR page

**MEASURED · CPU development pilot.** The [builder](scripts/revision_chino.py)
and [viewer](scripts/revision_chino.html) use a single evidence page and its
matching PNG. The builder needs Python 3.11 or later. Open the generated
`index.html` directly in a browser with JavaScript enabled. No server, model
or network connection is required. Keep the HTML private. It contains the
full image, OCR text, alerts and any imported decisions.

## Review and resume

Run from the checkout root. Substitute your own files for the example paths.
Use [the evidence adapter](ocr-chinese-evidence.md) to create `page.json`.
It must have literal text and an image SHA-256. The builder checks the PNG
digest and dimensions, limits either side to 16,384 pixels and the image
to 40 million pixels, and validates the index permutation.

```powershell
python -m bench.scripts.revision_chino page.json scan.png
python -m bench.scripts.revision_chino page.json scan.png --alerts comparison.json --alerts amounts.json
python -m bench.scripts.revision_chino page.json scan.png --alerts comparison.json --review previous.json
```

1. Select a box by original zero-based index. Switch between detector order,
   evidence order and the [column proposal](ocr-chinese-columns.md). Positions
   start at one. None of the views reverses characters or combines repeated
   literals. Enlarge a crop to inspect small marks.
2. Inspect the original, scores and alternatives. Each optional
   `filex.chino.alerts.v1` file must match the page ID, run ID and image
   SHA-256. Linked group alerts keep all their indices. Empty index lists
   stay at page level. Keep unlocated text there. A missing score stays
   `null`. Agreement, sums and suggestions never create a decision.
3. Enter a reviewer and a reason or source. Explicitly accept the original,
   flag a doubt or enter and save a correction. Each action records UTC
   time and the original index. The latest action for that index replaces
   its in-memory decision. Export before changing a decision if you need
   the prior version. Closing the tab loses unexported changes.
4. **Export decisions** creates a uniquely named JSON download. Save it
   privately. To resume, supply it with `--review` and repeat any desired
   alert arguments. Each invocation creates a fresh `.filex-cache/review-*`
   directory and archives the imported snapshot as `imported.json`. Keep
   previous files. There is no automatic merge.

A `filex.chino.review.v1` snapshot has a random revision ID, nullable parent
ID, page ID, run ID, image SHA-256 and SHA-256 of the complete evidence
object serialized with sorted keys, ASCII escapes and compact separators.
Each decision has `index`, `reviewer`, `reason`, `at`, `status` and `correction`.
Only `corrected` takes nonblank replacement text. Both `accepted` and
`doubtful` require a null correction. Omission means unreviewed. Identity
checks prevent accidental reuse across pages or changed evidence. Reviewer
names and lineage are self-reported. Retain the alert files separately.

## Selective rereading

`prepare` returns ordered `pending` indices and a parallel array of `rects`
indexed by original box number. Targets are the union of linked alerts and
explicit doubts, excluding accepted and corrected indices. Unplaced and
fully clipped boxes remain available for manual review. Bounds round
outwards and clip to the raster, with exclusive right and bottom edges.
A crop can include neighboring ink. Exclusion operates by box index.

The following Python example uses a synthetic callback to exercise the
interface. Supply a trusted local reader for actual recognition. Pillow is
needed only on a cache miss. The callback receives an RGB crop and a fresh
copy of the JSON settings. It must return a literal, source and confidence
in the range 0 to 1 or null. Keep the reader offline and bound any external
engine's runtime in its adapter.

```python
from hashlib import sha256
from bench.scripts import revision_chino as review
from pruebas.test_revision_chino import image, evidence, sidecar

png = image()
page = evidence(png)
alerts = [sidecar(page, [1])]
calls = []

def probe(crop, config):
    calls.append(crop.size)
    return dict(literal="example", source="fixture", confidence=None)

options = dict(reader=probe, model_sha256=sha256(b"fixture").hexdigest(), config={})
first = review.reread(page, png, alerts, **options)
second = review.reread(page, png, alerts, **options)
assert calls == [(5, 20)]
assert second["alerts"][0]["details"]["cache_hit"]
folder = review.save(page, png, [*alerts, second])
```

Pass the current snapshot as `review=...` to both calls when resuming.
Use a digest of the actual model artifacts and include reader version,
preprocessing and all inference settings in `config`. The caller supplies
these values. The cache key also covers the image bytes, exact polygon,
clipped rectangle and crop protocol version. Invalid records fail closed.
Cache files use digest names and exclusive creation under `.filex-cache`.
Use one writer per key. Rereads return a separate unreviewed alert file
object with one alternative per processed box and a cache hit flag.

## MEASURED

```powershell
python -B -m unittest pruebas.test_revision_chino pruebas.test_evidencia_chino pruebas.test_orden_chino_columnas
```

- Windows Python 3.11.18 with Pillow 13.0.0 passed all 35 tests. Python
  3.13.13 without Pillow passed 34 and skipped the pixel test. Synthetic
  tests covered cache invalidation on changed pixels, polygon, configuration
  and model, invalid links, stale decisions, cache corruption and redirection.
- The Orca browser opened a synthetic local file, rendered a closing script
  tag as text and displayed the expected crop pixel. A 4,096-character
  string and 2× zoom fit a 360-pixel viewport without horizontal page
  overflow. The export test intercepted the JSON Blob before download,
  reimported it through Python and checked the correction and parent ID
  in the reopened viewer.
- Six development pages yielded 135/135 usable crops. PNG and source cache
  digests matched before and after replay. The wide heading retained its
  literal direction. Two equal readings retained distinct indices and crops.
  Selecting the previously defined manual section after ordering the full
  page reproduced all 14 positions in groups of 4, 4, 4 and 2.
- For those three cases, synthetic alerts and decisions selected one real
  crop each. The injected probe received three matching pixel buffers,
  then recorded three cache hits. After correction and reimport, zero
  regions remained eligible. The original readings stayed unchanged.

**PENDING.** No new OCR inference, human transcription or independent
accuracy evaluation ran. The probe measured routing and reuse only.
Real alert producers, operating-system download behavior, model quality,
field accuracy, timing, memory, reviewer effort and held-out performance
remain unmeasured.
