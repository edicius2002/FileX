# Regional direction with fixed Chinese OCR

**MEASURED on development data.** The [offline selector](scripts/orientacion_chino.py)
kept the five modern horizontal readings intact. On the historical page with a
provisional transcription, reordering alone gave 6 edits in 153 characters.
An optional right-to-left heading reduced that to 2. Keep the literal as the
default. Geometry alone cannot distinguish a modern heading above historical
columns from a right-to-left heading in exactly the same position.

## Reproduce locally

Run from the checkout root with Python 3.11 or later. The box path uses the
standard library. Image checks also require OpenCV and NumPy. These examples
use placeholder inputs. Keep all inputs and outputs private.

```powershell
python -B -m unittest pruebas.test_orientacion_chino pruebas.test_evidencia_chino pruebas.test_orden_chino_columnas pruebas.test_chino_pp
python -B -m bench.scripts.orientacion_chino .filex-cache/example.json
python -B -m bench.scripts.orientacion_chino .filex-cache/example.json --image .filex-cache/example.png
python -B -m bench.scripts.orientacion_chino --image .filex-cache/grid.png
```

The command emits a JSON plan without OCR text. With both inputs, the
[evidence adapter](ocr-chinese-evidence.md) verifies the PNG digest against
the cache. An image alone supports only a grid check and abstention. With
a page from `evidencia_chino.adapt`, compare three views in memory.

```python
from bench.scripts import evidencia_chino as evidence
from bench.scripts import orientacion_chino as orientation

plan = orientation.select_region(page)
original = evidence.render(page, original=True)
ordered = orientation.render(page, plan)
hypothesis = orientation.render(page, plan, headings=True)
```

Pass `indices` to select one region by original detector IDs. For a ruled
region pass `grid=orientation.inspect_grid(gray_crop)` from the same crop.
The caller supplies boundaries. Without them the whole page is one region.
The returned full permutation starts in detector order. Unselected slots,
missing polygons and zero-width or zero-height boxes stay fixed. A new plan
does not build on an earlier permutation. Keep the plan with its source
evidence and reuse it only on that page and run. `reverse` contains original
indices, independent of the permutation. Reversing an eligible string twice
recovers its literal. The renderer works on copies.

## Experimental decision rules

1. For images at least 64 pixels on each side, use adaptive Gaussian
   thresholding (21-pixel window, offset 10). Morphological opening keeps
   horizontal and vertical strokes at least a tenth of the corresponding
   dimension long. Require nine connected intersections on at least three
   axes each way, separating centers at gaps above 0.6% of the extent.
   This routes to `table` even with misleading OCR. Axis counts are
   diagnostic. They do not identify cells.
2. Require two usable boxes. After alignment a tall or wide line has an
   aspect ratio above 1.5 along its long axis. A tall line votes for
   vertical reading with at least two CJK unified ideographs, at least
   60% of its code points Han and at least one nonnumeric Han.
3. Choose `mixed` for at least two Han and two other alphabetic characters,
   or at least two vertical votes and two wide lines. A strict majority
   of wide lines gives `horizontal`. Only a strict majority of at least
   two vertical votes with reliable alignment gets `vertical_rtl` and
   [column ordering](ocr-chinese-columns.md). Otherwise `abstain`.
   Only the vertical route permutes boxes.
4. Propose a reversal only for one wide line above an otherwise entirely
   voting body, with no other script letters in the region. Require at least
   two exclusively nonnumeric Han characters, height at least 1.2 median
   column widths, center within 15% of the body span from its midpoint and
   at least three axes underneath separated by a median width. A single
   fragment, digits, punctuation or a variation selector cannot trigger it.

### Skew and quarter turns

Image coordinates increase rightward and downward. Positive angles turn
clockwise about the image origin. For elongated quadrilaterals compare
the midpoints of the short edges. Measure residual tilt from the closer
axis using `atan2(dy, dx)` for wide lines and `atan2(-dx, dy)` for tall
lines. Require at least two estimates, a median within ±12° and a strict
majority within 3° of that median. Otherwise skip deskew and veto vertical
ordering. The median is null with fewer than two estimates.

`--turn` supplies an explicit correction of 0 (default), 90, -90 or 180°.
It cannot be inferred reliably from undirected boxes. With accepted tilt
`s` and requested turn `t`, the saved homogeneous matrices are
`image_to_layout = R(t - s)` and `layout_to_image = R(s - t)` acting on
column vectors. Use zero for rejected tilt. `project` applies these rotations
to point copies. The layout can have negative coordinates. There is no
raster resampling, translation, inferred PDF mapping or mutation of the
evidence transform. The grid check uses the input pixels before alignment.

## MEASURED with fixed inputs

Base `b37f020`. CPU replay with Python 3.11.18 and OpenCV 5.1.0. The 11
cache rows report PP-OCRv6 small, RapidOCR 3.9.2, ONNX Runtime 1.29.0 and
CUDA for the original inference. No new OCR ran. All 11 image hashes and
six available full-text reference hashes matched. Historical PNGs report
about 200 dpi. Horizontal controls lack PNG density. The cache lacks weight
digests. Text scores use NFC and Levenshtein distance after removing
whitespace. All 185 boxes survived exactly once with the original evidence
unchanged. With and without the image check, the six historical pages
routed vertically and the five horizontal controls routed horizontally.

| Development case in input order | Boxes | Estimated tilt | Reversals proposed | Pairs differing from saved vertical | Reviewed subset |
| --- | ---: | ---: | ---: | ---: | --- |
| Provisional transcript | 16 | −0.756° | 1 | 0/120 | 16/16 positions, 0/120 inversions |
| Record anchors | 26 | 0° | 0 | 0/325 | 19/19 positions, 0/171 inversions |
| Continuation A | 16 | 0° | 0 | 1/120 | Unscored |
| Continuation B | 18 | −0.294° | 0 | 3/153 | Unscored |
| Location check | 21 | −0.318° | 0 | 7/210 | Unscored |
| Reviewed subsection | 38 | 0° | 0 | 14/703 | 14/14 positions, 0/91 inversions |

The permutation matched the prior column prototype on all six pages.
The comparisons reused its fixed reference IDs after verifying the cache
digests. The provisional transcript gave 141 edits in detector order and
2 with the saved vertical view. With the candidate order, only the heading
changed between 6 and 2 edits. Both remaining edits were in body lines.
All 24 amount sequences survived and the 19 exact records matched their
slots among 24. Five uncertain records were excluded from text scoring.
The 14-entry review used predefined IDs after ordering all 38 boxes.
Section detection and the other 24 positions remain unverified.

Each of five synthetic horizontal zh-Hant controls had ten boxes and 103
reference characters. The saved vertical view reversed three lines per
control and incurred 20 edits each. The selector proposed zero reversals
and gave 0 edits on each, 0/515 combined against 100/515 forced vertical.
The controls reuse content. They are not five independent transcriptions.

For each of the 11 pages, translating each whole box independently on both
axes by uniform integer offsets within ±1 and ±2 pixels preserved the route,
reversal set and permutation in all 100 trials per bound (Python random
seeds 0 through 99). The largest absolute inverse error over original
vertices was below 0.000001 pixel. These checks measure stability and
round-trip arithmetic. They cannot establish true scan tilt.

| Image-only controls | Native crossings | At 75% | At 50% | Route at all scales |
| --- | ---: | ---: | ---: | --- |
| Dense ruled table | 1470 | 1452 | 1401 | table |
| Sparse ruled form | 11 | 17 | 22 | table |

The two review PNGs differed in digest from the recorded OCR inputs.
The separate text summaries reported four and zero Han respectively.
No paired boxes were available. Area downsampling retained the routing
decision but changed the intersection counts, especially on the form.
Neither result measures field alignment, OCR accuracy or row recovery.

**MEASURED on synthetic tests only.** The tests cover explicit turns with
−5°, 0° and 3° tilt, conflicting tilt, split regions, mixed scripts, an
isolated Han, numeric headings, a folio and random texture with one
spurious detection. The last two abstain. The texture checks a failure
mode of the grid rule and provides no photograph classification evidence.

## PENDING

Real folio-only and NN photograph controls were outside the authorized
development sample. No held-out pages were used. Test mixed layouts,
rotated scans, unruled tables, modern titles above vertical columns and
the historical heading rule on independent samples before enabling it.
Automatic region segmentation, real mixed-script accuracy, continuity
between pages, reviewer effort, timing and memory remain unmeasured.
