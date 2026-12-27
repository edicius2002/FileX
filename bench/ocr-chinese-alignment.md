# Local alignment of Chinese OCR readings

**MEASURED · development only · base `336978c` · Python 3.13.13 on CPU.**
[The pilot](scripts/alineacion_chino.py) linked 40 of 42 primary boxes to
v6-server by geometry. GLM supplied 40 nonempty lines, of which 38 linked by
text. No review decision or correction was made. A link measures coverage.
Only a reference or human review could establish accuracy.

## Replay results

**MEASURED.** Each row compares v6-small with one reader on the same PNG.
The two link columns use separate denominators. Ambiguous and unassigned
counts are primary / other. GLM units are nonempty LF-delimited lines.
Each accepted group happened to be one-to-one on these two pages.

| PDF page | Reader and method | Primary linked | Other linked | Identical groups | Different groups | Ambiguous | Unassigned | Column order inversions / pairs |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | v6-server geometry | 16/16 | 16/16 | 9 | 7 | 0 / 0 | 0 / 0 | 0/120 |
| 3 | GLM text | 15/16 | 15/15 | 8 | 7 | 0 / 0 | 1 / 0 | 0/105 |
| 23 | v6-server geometry | 24/26 | 24/24 | 18 | 6 | 0 / 0 | 2 / 0 | 0/276 |
| 23 | GLM text | 23/26 | 23/25 | 23 | 0 | 0 / 0 | 3 / 2 | 0/253 |

**MEASURED.** All 40 spatial pairs had identical input quadrilaterals.
Original PP-OCR order also had zero inversions in 120 and 276 comparable
pairs. The layout on page 3 separated one box from a group of 15. All
seven differing groups for each comparison occurred in the latter group.
On page 23 the two automatic bands each contained 13 primary boxes.
v6-server linked 12 per band with two and four differing groups respectively.
GLM matched 11 and 12 primary literals in those bands. These are locations
of the primary detections only. Two GLM lines had no match anywhere.

**MEASURED.** The sidecars contained 15 and 13 alerts. Across both pages
there were 20 changed intervals and eight unassigned observations across
the two comparisons. We checked saved input digests, accounted for each
original index and each nonempty GLM span exactly once per comparison, and
recovered every alternative from the original readings. Neither page had
duplicate lines. A separate v6-small replay of development page 61 flagged
one repeated literal in two distinct locations and retained both instances.

## Reproduce locally

**MEASURED.** Run from the checkout with same-stem JSON files and a PNG
in private directories. The example uses a synthetic stem. Pass the
one-based PDF page and persistent document ID explicitly. The caller owns
their association with the sample. The command checks sample names, engine
variants and image SHA-256 across the three readings and PNG.

```powershell
python -B -m unittest pruebas.test_alineacion_chino pruebas.test_evidencia_chino pruebas.test_orden_chino_columnas pruebas.test_consenso_chino pruebas.test_chino_pp
python -B -m bench.scripts.alineacion_chino --document-id demo --page 1 --small .filex-cache/small/demo_0001.json --server .filex-cache/server/demo_0001.json --glm .filex-cache/glm/demo_0001.json --image .filex-cache/images/demo_0001.png
```

**MEASURED.** The command prints counts, order diagnostics and a fresh
directory name under the ignored `.filex-cache`. Keep both JSON files
private. The evidence writer uses exclusive creation and byte readback.
Discard incomplete output directories after I/O errors.

- `alerts.json` follows `filex.chino.alerts.v1`. Its identity comes from
  the primary page. Only original zero-based primary indices appear in
  `indices`. A peer-only alert uses an empty list. Every status is
  `unreviewed`. An unassigned observation flags a possible omission,
  including when a changed reading or segmentation could explain it.
- `alignment.json` records input digests, provenance, correlation, order,
  per-run positions and coverage. Each comparison record pairs primary
  indices with peer indices or GLM character spans. Region pairs are
  zero-based band and column labels local to each run. A missing label
  stays null in the position map. No GLM position map is created.

## Linking and interpretation

**MEASURED · [synthetic controls](../pruebas/test_alineacion_chino.py).**
Fourteen pilot tests passed within a 51-test run. Controls include all 24
permutations of four repeated literals with coordinate jitter, a simple
swap, missing columns, split and merged lines, overlapping duplicates,
text ties, missing geometry, incompatible proposals, and digest rejection.

1. `adapt` preserves input order and scores. `orden_columnas` supplies a
   separate order. Its layout supplies local zones and columns. Box
   correspondences map regions even when missing columns shift their
   ordinal numbers. An unsupported layout retains original order.
2. On the shared pixel grid, connect bounding rectangles across engines
   when overlap covers at least 60% of the smaller extent on each axis
   and transverse sizes are within a factor of two. One-to-one links
   also require a smaller-to-larger ratio of at least 0.55 on both axes.
   A split or merge requires at least 75% union coverage on the long
   axis, at least 75% containment of each piece along that axis, and at
   most 20% pairwise overlap relative to the shorter piece. Concatenate
   in increasing long-axis position for comparison only. Conflicting
   components, including many-to-many matches, remain ambiguous.
3. Apply text matching to remaining observations only when at least one
   side lacks geometry. Use reciprocal best `SequenceMatcher` ratios
   with `autojunk=False`, a minimum of 0.72 and a margin of 0.10 over
   competitors in both directions. These are heuristic cutoffs. GLM
   spans refer to its original transcript, including gaps for blank
   lines. Similarity never supplies an OCR confidence or spatial claim.
4. Compare linked groups literally, without normalization. An interval
   is a half-open code-point range within the concatenation of the
   listed literals on its own side. An empty range marks insertion or
   deletion. Keep conflicting proposals from different readers in
   separate alerts. Only a complete single-line alternative can inherit
   its line score. Unknown and partial scores stay null.
5. Count inversions between groups with disjoint rank ranges in both
   readings. Compare GLM transcript order with primary column order.
   Repeated literals are flagged separately from overlapping detections.
   No occurrence is removed.

**MEASURED · provenance.** The cache rows report RapidOCR 3.9.2.
The [current configuration](../filex/ocr_chino_pp.py) shares the PP-OCRv6
small detector with R6 settings. The recognizers are PP-OCRv6 small and
PP-OCRv5 server. The ledger distinguishes configured model hashes from
observed cache hashes and compares each stage separately. The two PP-OCR
runs never count as independent votes. The supplied caches lack historical
weight hashes. GLM has no box scores or separately identified detector.
Both PNGs were approximately 200 dpi. Replay performed no inference.

**PENDING.** A region skipped by the shared detector can leave only an
unplaced GLM line. If all readers skip it, textual comparison has no
observation to flag. Shared character errors, missing repetitions and
shared order errors may also pass silently. Visual coverage checks and
independent review remain necessary. Strong skew, interleaved groups,
different GLM line wrapping and similar formulaic lines can defeat the
heuristics. No held-out evaluation, human accuracy, field or identity
validation, orientation measurement, timing or memory study was performed.
