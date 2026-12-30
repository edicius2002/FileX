# OCR round 6 handoff

**Development only.** Keep bulk OCR paused. The experiments in
[`bench/scripts/ocr_r6`](../bench/scripts/ocr_r6/) run offline on supplied inputs.
They leave the CLI, MCP, models and production defaults unchanged.

## MEASURED on the private development sample

| Task | Observation | Next decision |
| --- | --- | --- |
| Historical forms, CPU | 336 to 347 proposals across 520 crops. Exact matches rose from 17 to 20 on 28 provisional positives, all three gains in age. Both methods left 25 provisional blanks empty. | Verify the 25 remaining changes out of 28. Review 173 abstentions, including 72 crops without line bands. |
| Vertical Chinese | 652 boxes. Literal matches on 595 legible boxes were 171 original, 525 selective, 562 contextual and 579 with simulated global replacement. | Resolve 13 review disagreements and inspect the seven alignment recoveries. Test on independent columns containing genuine 式 before considering any deployment. |
| Handwriting | Zero eligible real lines. Training has not started. | Obtain independent readings and adjudication. Recheck provenance, split isolation and target compatibility before training. |

The Chinese sample targets a known confusion. It excludes 37 fragments,
15 blanks and five illegible boxes from accuracy. The original reading counts
when the contextual rule abstains. It gained 45 and lost eight versus selective
correction. Global replacement also changed eight fragments and lacks a
representative negative control. Keep it as a simulation. These numbers
measure selected boxes and fields. Page accuracy and generalization are **PENDING**.

## Reproduce the public checks

Run from the repository root with Python 3.11 or later.

```sh
python -B -X utf8 -m unittest -v pruebas.test_ocr_r6
python -B -X utf8 ci/integridad.py
```

The suite uses synthetic inputs. Two pixel tests require NumPy and OpenCV.
The segmentation test generates 36 negatives and 36 faint samples. Replaying
the private measurements additionally requires the original crops, aligned
engine outputs and frozen human references. Keep these outside Git.

## Reuse the rules

* `segmentar.lineas` takes a grayscale uint8 image and returns local half-open
  candidate boxes. Pass the count of **recognized** bands to `cpu.elegir`.
  Engine variants share a prefix before the first underscore. Use
  `cpu.prioridad` to order reviews. Its score is not a probability.
* `chino.alinear` uses integer positions within one column. Check spacing,
  crop stability and independent column support before accepting a shift.
  `funcion`, `barras` and `decidir` assess context, pixel evidence and
  candidate readings. An empty proposal preserves the source.
* `auditoria.comparar` takes a validated reference mapping and a sparse
  mapping of proposed symbols keyed by the same identifiers. Empty values
  abstain. `BLANCO` declares a blank. Check regressions, geometric risks,
  edge cuts and coverage separately. No score authorizes a write.
* `htr.dictamen` expects prevalidated, reconciled records for two readers
  and an adjudicator. Call `objetivo` with the model's decomposed alphabet
  and available CTC steps. `resumen` reports character errors on positive
  lines and false positives on blank controls separately.

See [the synthetic test cases](../pruebas/test_ocr_r6.py) for input examples.
