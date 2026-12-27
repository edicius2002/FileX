# Offline vertical reading order

This experiment uses the Python standard library and the existing FileX
`vertical()` function. Run it from the checkout root. Keep input caches and
generated output private. It does not load models or modify OCR data.

```powershell
python -m unittest pruebas.test_orden_chino_columnas pruebas.test_chino_pp
$pages = (Get-ChildItem .filex-cache/entrada/*.json).FullName
python -m bench.scripts.orden_chino_columnas $pages
```

The command emits one JSON object per file. Each input needs a `boxes` array
of polygons in detector order. The optional `text` string contains one line
per box. With that string and nonempty polygons the command also reports the
production order and agreement with it. The production adapter uses decimal
labels for box identity and verifies the rendered result against `vertical()`.
Labels disambiguate repeated lines. Agreement alone cannot establish accuracy.

## Ordering rule

`orden_columnas(cajas)` returns a zero-based permutation. Apply it to every
parallel field, including scores. Empty and zero-extent boxes retain their
slots. The diagnostic `bands` array nests bands, columns and original indices.
An empty layout indicates that the function kept the input order.

1. Require at least two tall boxes and a strict majority among valid boxes.
   Tall boxes exceed a height-to-width ratio of 1.5. The reciprocal rule
   isolates wide lines as independent blocks by top edge.
2. Estimate horizontal drift per unit height from the median slope of tall
   quadrilaterals. Project x coordinates onto a common axis for grouping.
   Original polygons and line contents stay untouched.
3. Estimate median body height. Ignore boxes taller than 1.5 times this height
   when finding gaps larger than half the median height. Assign each box to
   one band by its top edge, including spans that cross a gap.
4. Scan each band right to left. Join a column within half the median band
   width of its median axis if horizontal overlap covers at least half the
   narrower of the new box and the median column width. Read each column
   top to bottom, breaking equal tops by original index.

These ratios are experimental. Mixed directions, closely spaced bands, a
majority of spanning lines and unreliable slopes can defeat the assumptions.

## MEASURED on six development pages

The replay used 135 cached PP-OCRv6 small detections at the pilot's reported
200 dpi. All image hashes and all six saved vertical strings matched. No new
inference ran. The reference IDs were fixed before scoring. The table reports
correct positions and inverted pairs within each reviewed sequence.

| Review scope | Production positions | Production inversions | Candidate positions | Candidate inversions |
| --- | ---: | ---: | ---: | ---: |
| Full transcription, unique nearest line within one edit after production heading treatment | 16/16 | 0/120 | 16/16 | 0/120 |
| Exact record anchors, five uncertain records excluded | 19/19 | 0/171 | 19/19 | 0/171 |
| Reviewed section, manually selected input | 3/14 | 33/91 | 14/14 | 0/91 |
| Same section scored after ordering all 38 boxes | 4/14 | 11/91 | 14/14 | 0/91 |

Cropping first removes the tall neighbors that connect rows for production.
The last candidate run consumed only the full page polygons. Four consecutive columns
contained exactly the reviewed groups of 4, 4, 4 and 2. The review window
was used for evaluation only. Section boundaries and the remaining 24 boxes
have no independent full-page score. A separate library transcription gave
13 unique two-character prefix matches, with 5/13 positions and 9/78
inversions. Admitting the single unique one-edit match gave 6/14 and 9/91.
The previously reported 5/14 could not be reproduced as a complete match.

On the fully transcribed page the literal heading raised the whitespace-free
edit count from 2 to 6 over 153 characters. Reapplying the production
heading treatment with the same permutation restored 2 edits. On the record
page both orders retained 24 amount sequences, 12 in each band. Each band
also included one extra box. On all three reviewed sequences the candidate
preserved the expected order in 100 seeded whole-box translations per jitter
bound (one and two pixels independently per axis and box).

## PENDING

The three other pages have no reviewed ordering. Their candidate permutations
differed from production by 1/120, 3/153 and 7/210 pairs. Review those
disagreements and page transitions visually. Compare against automatic layout
segmentation with the same detections. Evaluate heading orientation separately
on historical and modern controls. Independent held-out accuracy, memory,
timing and review effort remain unmeasured.
