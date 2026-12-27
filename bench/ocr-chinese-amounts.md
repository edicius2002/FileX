# Historical amounts in vertical registers

**MEASURED on two development pages.** The 14 records in the selected
section contain 11 whole-yuan proposals worth 241 and three ambiguous
readings. The printed total requires another 60. Giving each of the three
records a value of 20 satisfies the sum. Six other allocations also satisfy
it in a small sensitivity test. Keep all three readings open for review.

## Reproduction

Run from the repository root with local files. The pilot uses the standard
library and the existing [evidence adapter](ocr-chinese-evidence.md) and
[column order](ocr-chinese-columns.md). It needs no inference, GPU or network.

```powershell
python -B -m unittest pruebas.test_importes_chino pruebas.test_evidencia_chino pruebas.test_orden_chino_columnas pruebas.test_chino_pp
python -B -m bench.scripts.importes_chino $cache $image $review --document-id R01 --run-id v6-small --page $page --interpret
```

Supply one cached OCR JSON, its PNG, a private review JSON and the one-based
PDF page. Omit `--interpret` to examine association alone. The CLI checks the
cache digest against the review, verifies the image against the OCR row and
checks the page and run IDs. It prints counts and a fresh folder name under
`.filex-cache/`. Keep all three outputs private.

* `page.json` retains the original boxes, literals, scores, hashes and engine
  metadata. Only the separate `order` permutation describes reading order.
* `sections.json` records each selected box, its zero-based detector index,
  half-open label and amount spans in Python characters, the amount literal,
  value, reason, interpretation state and review status. Read label text from
  the original box. No name normalization or identity matching takes place.
* `alerts.json` follows `filex.chino.alerts.v1` for one page. Ambiguities,
  abstentions and supplied sum checks produce alerts. Literal alternatives
  carry the run ID and null confidence. A box score applies to the whole box.
  Numerical proposals, their sources and arithmetic evidence live in
  `details`. Every alert remains `unreviewed`, including a compatible sum.

This synthetic review assumes the column permutation starts with 2, 1, 0.
Replace the digest with the lowercase SHA-256 of the exact cache bytes.

```json
{
  "page_id": "demo:4",
  "run_id": "trial",
  "cache_sha256": "<digest>",
  "sections": [{
    "first": 2, "last": 0, "form": "marked",
    "source": "manual training example",
    "proposals": {"1": {"values": [10, 20], "source": "sensitivity test"}},
    "subtotals": [{"first": 2, "last": 1, "expected": 28, "source": "manual example"}],
    "total": {"expected": 35, "source": "manual example"}
  }]
}
```

## Association and interpretation

1. Order the full page. Select inclusive manual boundaries by original box
   index in that permutation. Reject overlaps and reversed spans. The supplied
   section form is also manual. `marked` uses a donation marker between the
   label and amount. `suffix` looks for a single terminal currency expression.
   A currency glyph can occur inside a label. Two complete amounts, recognized
   summary markers, missing geometry and split records cause abstention.
   No amount crosses a box boundary. Unmarked labels ending in numerals and
   unexpected OCR characters can still give incorrect splits.
2. With interpretation enabled, accept ordinary and financial digits,
   traditional and simplified variants, descending units through thousands,
   explicit zeros for place gaps, contracted tens and whole-yuan endings.
   Fractions, larger units, malformed tokens and unsupported glyphs get no
   value. The isolated ambiguous token `式拾` gets no numeric mapping. Only an
   explicit per-index proposal for an ambiguous box supplies test values.
   Its parsed value stays null even if only one candidate fits.
3. Check each optional subtotal independently. A section total also checks
   all its subtotals jointly. Use integer arithmetic throughout. Each check
   reports the fixed sum, the remaining requirement and the uncertain indices.
   Residuals are expected minus supplied amounts. The first candidate per
   index defines a comparison baseline without any confidence ranking.
   Every compatible assignment retains its indices, values and signed changes
   from that baseline. A mismatch among fixed readings cannot identify a
   unique erroneous line. Missing candidates or more than 4,096 combinations
   yield `incomplete`. An exhaustive search with zero solutions yields
   `incompatible` for those candidates only.

## MEASURED development replay

Python 3.13.13, CPU, fixed v6-small detections at approximately 200 dpi,
vertical printed registers. Both PNG hashes and stored vertical views passed
the adapter checks. No rotation was applied. Unknown source rotation stays
null. The private page records contain the input fingerprints.

| PDF page | Boxes matching the supplied form on the full page | Inside manual span | Reviewed positions | Pair inversions | Numeric proposals inside span |
| --- | ---: | ---: | ---: | ---: | ---: |
| 23, suffix | 24/26 | 24/24 | 19/19 | 0/171 | 24/24 |
| 132, marked | 32/38 | 14/14 | 14/14 | 0/91 | 11/14 |

The full-page column pass preceded selection. For the first count, rerun
without interpretation over the entire permutation using the same form.
On page 132 this picks up 18 additional boxes outside the reviewed section.
These counts measure pattern coverage. The section boundaries came from
manual image inspection and the prior layout review. Automatic section
detection remains unmeasured.

* **Page 23.** The two bands each contain 12 records. All 24 amount suffixes
  matched the control and yielded 100 each. The 19 non-null anchors matched
  the complete literal records in order. Five uncertain labels were excluded
  from that comparison. The computed sum of 2,400 has no independent total
  in this experiment.
* **Page 132.** The manually selected columns contain 4, 4, 4 and 2 records.
  Position scoring uses their box order. The printed section sum of 301 was
  supplied manually from the development report and checked visually against
  the section and the summary on PDF page 152. The summary supplied no OCR
  boxes, confidence or additional name associations. The primary replay used
  one local hypothesis of 20 for each ambiguous box. It emitted three
  ambiguity alerts and one compatible total alert.
* **Sensitivity controls.** On the same selected boxes, allowing 10, 20 and
  30 per ambiguous index yielded seven solutions for 301, including all six
  permutations of the three distinct values. The hypothetical total 302
  yielded zero. These alternatives test arithmetic only. Synthetic tests
  also exercise overlapping subtotal constraints, a contradiction between
  individually satisfiable checks and a missing candidate.

**PENDING.** Independent amount and name accuracy for page 132, character
error rates, cross-box records, measured runtime and peak memory, real
subtotal references and evaluation on unseen pages. The pilot makes no
production or generalization claim.
