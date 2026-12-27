# Automatic bands and columns with Open Guji CV

**MEASURED on six development pages.** Prefer the [geometry-only column
order](ocr-chinese-columns.md) for these pages. The Guji projection covered
116 of 135 fixed detections. Restoring the other 19 with the geometry-only
order produced the same six permutations as that simpler method. Guji
provided a useful second view of the two bands on page 23. There was no
additional gain in reviewed order.

## Reproduction

Run from the repository root. The replay used Python 3.11.18, Open Guji CV
0.12.46, NumPy 2.4.6 and Pillow 13.0.0 in an isolated CPU environment.
The ordinary tests need only the standard library. One optional synthetic
raster test runs when Guji is installed.

```powershell
python -B -m unittest pruebas.test_segmentacion_chino_guji pruebas.test_orden_chino_columnas pruebas.test_chino_pp
$pages = 3,23,60,61,117,132 | ForEach-Object { Join-Path $cache ('R01_{0:D4}.json' -f $_) }
& $gujiPython -B -m bench.scripts.segmentacion_chino_guji --samples $images --review $review $pages |
    Set-Content -Encoding ascii .filex-cache/results.jsonl
```

Set the four variables to the verified cache directory, isolated interpreter,
PNG directory and private review file. Keep both inputs and output local.
Each JSON must have a same-stem PNG. The script checks the image SHA-256
and replays the saved vertical string before comparing layouts. It writes
one JSON object per page with hashes, versions, slot kinds, zero-based
indices, proposed groups, permutations and counts. The original cache retains
polygons, literal readings and scores. Apply a full permutation to all three
fields together.

Omit `--review` to run without labels. The optional JSON maps each input
JSON's SHA-256 to an object with an `order` array of reviewed detector IDs.
An absent key gives a null review. Optional fields are `columns` (lists of
IDs in reviewed order), `transcript` (full text), or `anchors` (exact record
strings with nulls for uncertain slots) together with `amount` (the suffix
to count). The evaluation reused the fixed first-round IDs, including the
manually reviewed groups for page 132. No region coordinates enter the replay.
Running again without labels reproduced every field except the review on
all six pages.

## What the automatic method does

1. Replay `vertical()` with the [first-round identity adapter](scripts/orden_chino_columnas.py)
   and run `orden_columnas` on the full polygons. These are the two baselines.
2. Require a strict majority of tall rectangles and at least two with
   height over 1.5 times width. Keep those at least two thirds as wide as
   their median. This excludes wide titles and feet, short boxes and narrow
   margin candidates. These are geometric exclusions. The code cannot tell
   a title from a folio.
3. Mask the grayscale page to the remaining bounding rectangles. Spans over
   1.5 times median height abstain from voting on band breaks. Suppress long
   rules using Guji's `long_rules` on ink below level 128. Split between
   occupied rows farther apart than both a median voting width and half a
   median voting height. Reject a cut inside a voter. A tall span crossing
   a cut stays unassigned. A tall box inside a band can still be projected.
4. Mask each band separately, add white padding of one median box width
   above and below, then call Guji's `detect_lines` with default parameters.
   The padding reduces the risk of treating a stroke as a ruling. On page
   23, removing it changed the upper count from 12 to 11 body runs and one
   margin run. The earlier manually cropped pilot used different settings.
5. Keep every run, including empty slots. Require the horizontal box center
   inside exactly one body run with overlapping vertical extent. Within
   each right-to-left run, sort by top and then original index. Repeated
   strings never serve as identity keys. `guji` lists only projected IDs.
   `combined` replaces the assigned subsequence of the geometry-only order,
   keeping every unassigned ID in its geometry-only slot. Every complete
   order must be a permutation.
6. Independently propose each maximal sequence of two or more adjacent
   columns with at least two IDs each. A gap or singleton ends a proposal.
   Score exact column membership separately from within-column order.
   Production supplies bands and ordered boxes without column groups.

## MEASURED layout and coverage

All six 200 dpi images matched the fixed PP-OCRv6 small caches. No OCR ran.
Production and the geometry-only method agreed on band sizes, including a
separate upper box on five pages. The direct Guji diagnostic counts body
runs on the unmasked page. The automatic column counts use the masked bands.
Neither run count measures recognition accuracy.

| Page | Baseline boxes per band | Direct Guji runs | Automatic body columns per band | Empty slots | Projected boxes | Unassigned | Lost after restoration |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| 3 | 1 + 15 | 1 | 14 | 0 | 14/16 | 2 | 0 |
| 23 | 13 + 13 | 14 | 12 + 12 | 0 | 24/26 | 2 | 0 |
| 60 | 1 + 15 | 11 | 11 | 3 | 13/16 | 3 | 0 |
| 61 | 1 + 17 | 11 | 11 | 2 | 13/18 | 5 | 0 |
| 117 | 1 + 20 | 8 | 15 | 0 | 19/21 | 2 | 0 |
| 132 | 1 + 37 | 11 | 10 | 6 | 33/38 | 5 | 0 |

Seven boxes failed the initial body filter. The other twelve unmatched
boxes fell outside accepted body runs. The eleven empty slots represent
inferred gaps and carry no IDs. Pages 60, 117 and 132 had respectively
3, 7 and 3 tall nonvoting boxes. These counts describe the development
inputs. Only page 23 has an independent two-band count to check here.

## MEASURED reviewed order

Each cell gives exact positions followed by inverted pairs in the reviewed
subsequence. Incomplete coverage leaves the order score null. The combined
order tied the geometry-only order throughout.

| Page and scope | Production | Geometry only | Guji projection alone |
| --- | --- | --- | --- |
| 3, provisional lines | 16/16, 0/120 | 16/16, 0/120 | 14 covered, 2 missing |
| 23, reviewed records | 19/19, 0/171 | 19/19, 0/171 | 19/19, 0/171 |
| 132, reviewed entries | 4/14, 11/91 | 14/14, 0/91 | 14/14, 0/91 |

- **Page 3.** Guji missed the horizontal heading and a wide first body
  column. Projecting only the other lines cost 10 edits over 153 characters.
  All complete orders gave 6 literal edits and 2 with production heading
  orientation, after NFC normalization and whitespace removal. The heading
  accounted for 4 versus 0 edits over 4 characters. The body stayed at
  2 over 149. No ordering change explains the difference.
- **Page 23.** Two detected bands each contained twelve single-box runs.
  Both baselines also placed twelve amount occurrences per band, plus one
  extra box apiece. All methods retained 24/24 amounts and put 19/19 exact
  record and amount matches in their expected slots among all 24. Five
  uncertain names stayed outside the text score. This checks the automatic
  split without the pilot's manual windows.
- **Page 132.** Both column methods proposed two groups on the full page.
  One matched all four reviewed columns with 4, 4, 4 and 2 entries. The other
  contained 3, 4, 4 and 4. The rule finds a matching candidate alongside
  another plausible region. It does not select the intended section by
  meaning. The remaining 24 boxes lack a reviewed order. The earlier
  manual crop scored a different input and is excluded here.

## MEASURED disagreement and visual checks

The table compares against production restricted to the same IDs for each
column. Each cell gives matching positions followed by inverted pairs.
These are agreement counts. They cannot establish which order is correct.

| Page | Geometry only or combined, all boxes | Guji, projected IDs only |
| --- | --- | --- |
| 60 | 14/16, 1/120 | 11/13, 1/78 |
| 61 | 16/18, 3/153 | 11/13, 3/78 |
| 117 | 15/21, 7/210 | 13/19, 7/171 |
| 132 | 23/38, 14/703 | 18/33, 14/528 |

Local inspection of coarse ink silhouettes against the boxes showed
three vertically separated clusters on each of pages 60 and 61. Production
swapped the lower pair on 60 and reversed the triple on 61. Both column
methods followed the stacks top to bottom. All complete orders kept the
last two boxes of 60 and first two of 61 unchanged. Projection alone
omitted the opening upper box on 61 and one of two identical readings
elsewhere on that page. Restoration kept both IDs. On 117 the disagreements
involve stacks of two and four. Two neighboring boxes overlap slightly
in the longer stack, so a top-edge sort alone cannot verify their contents.

**PENDING.** Pages 60, 61 and 117 lack independent references. Visual
structure does not establish cross-page meaning, identities or transcriptions.
The masks also cannot recover text missed by v6. Keep Guji as an optional
layout diagnostic when band boundaries or gaps need inspection. Before
integration, measure held-out order, horizontal and mixed-layout controls,
semantic section selection, review effort, latency and memory independently.
