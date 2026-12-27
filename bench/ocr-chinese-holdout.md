# Chinese OCR holdout and visual review

**MEASURED · sampling only.** Two local CPU builds produced byte-identical
manifests and 44 identical blank review sheets. There are 44 distinct RGB
fingerprints, 15 source file hashes and 13 conservative source groups. No OCR
inference ran. Only the custodian should see the private plan and manifest.

| Split | Closing batch | Outside the batch | Pages | Interpretation |
| --- | ---: | ---: | ---: | --- |
| Control | 12 | 2 | 14 | Known examples or additional review controls |
| Page holdout | 22 | 2 | 24 | Unused pages from three sources seen during development |
| Source holdout | 0 | 6 | 6 | Six other source groups from the same library |
| Total | 34 | 10 | 44 | 30 reserved pages |

**MEASURED · sampling labels.** The page holdout has eight print candidates,
eight register candidates and eight Spanish table candidates. The source
holdout has six Spanish-language candidates. The controls cover one print,
five register, two table, one mixed manuscript, one manuscript, one possible
mixed-script example, one Spanish annotation, one photograph and one folio.
These labels guide review. The reviewer must confirm script, layout and
legibility from the original image.

**PENDING · accuracy.** Independent visual reviews completed: 0/44, including
0/30 reserved. No real CER, exact field, association, order, omission, coverage,
abstention or false activation rate is available. The two known manuscript
examples remain controls. Independent Chinese manuscript, mixed-script and
modern horizontal Chinese holdouts are missing. Chinese print and register
pages share a volume with development data. Evidence of generalization to
other Chinese sources is missing. Never pool these groups to claim a library
accuracy rate.

## Rebuild privately

Use Python 3.11+ with Pillow and pypdfium2 for the build and image export.
The measured run used Pillow 13.0.0 and pypdfium2 5.16.0. Tests and scoring
use only the standard library. Run from the worktree root. The custodian
keeps the original recipe as `.filex-cache/plan.json` and the frozen output
in `.filex-cache/bank`. Use an unused directory for each replay.

```sh
python -B bench/scripts/banco_chino_reserva.py build .filex-cache/plan.json .filex-cache/replay
python -B -m unittest pruebas.test_banco_chino_reserva
```

The recipe contains a local `root`, relative `inputs` (sources CSV, page JS
index, frozen cut, closing CSV, readings directory, reports and ancillary
indexes), report keys in `reports`, a private `seed`, `controls` by page key,
`required_links`, extra keys to `exclude`, source `families` by document and
ordered `pools`. Each pool specifies `documents`, `stratum`, `origin`, `split`,
`count` and `per_family`. Optional filters use `min_agreement`, `min_length`
or a character set `marker` with inclusive `min_hits` and `max_hits`.
The private files contain identifying metadata. Keep the seed, page keys,
review sheets, predictions, source paths, images and hashes out of Git and
out of development chats.

**MEASURED · integrity and selection.**

1. The closing CSV and frozen cut agree on 287 pages initially selected at
   less than 5% agreement. All 287 literal file hashes match. The source
   index matches its frozen hash. The live page index has changed, but all
   287 page identities, paths and agreement values still match. The
   manifest records input hashes and the cut's older index hashes. A replay
   with changed inputs requires a new version. The frozen manifest defines
   the evaluation population.
2. Local report links resolve to 17 page keys. The union of linked examples,
   controls and additional exclusions blocks 21 keys from sampling, including
   all six development pages and all four specified control examples.
   Six rotated index rows were skipped. Controls and additional blocked
   images enter duplicate screening before the first reserved draw.
3. The print and register pools use zero versus at least three occurrences
   of selected financial markers in frozen readings. This can bias the bank
   toward what the reader detects. Spanish tables use source-level report
   hints. Additional documents were selected outside the closing batch
   using the Spanish/English index setting, agreement of at least 70% and
   at least 150 indexed characters in each reader. The two extra table
   pages use the outside-batch floor of 5%. These are convenience samples.
   A high agreement value cannot validate a reading.
4. Within a pool the rank is SHA-256 of the seed, source hash and one-based
   page joined by slashes. Document ID breaks ties. Source aliases share
   the same family. The private recipe groups related media and collapses
   numeric filename variants in the external pool, with one draw per
   external family. The source hash and size must match before rendering.
   A source seen among blocked pages can supply only a page holdout.
5. PDFium renders at up to 200 dpi with the long side capped at 3400 pixels.
   Image inputs use native pixels, EXIF orientation and a white background.
   The review raster is separate from the historical engine input.
   Duplicate checks use source hash plus page, dimensioned RGB SHA-256 and
   a 16 by 16 mean-threshold thumbnail at four quarter turns. A Hamming
   distance of four bits or less blocks the candidate. No duplicates were
   flagged in the draw. This heuristic can miss crops and rescans or reject
   similar layouts. Check suspected relatives visually before unblinding
   and quarantine any overlap. An unmet quota fails the build.

## Visual reference procedure

Freeze the candidate, settings and baseline before opening reserved results.
Give a reviewer only the opaque sheet and corresponding image. The custodian
can render one locally using the sheet's pixel hash. The command checks the
recipe, source and pixels and refuses to overwrite a file.

```sh
python -B bench/scripts/banco_chino_reserva.py render .filex-cache/plan.json .filex-cache/bank PIXEL_HASH
python -B bench/scripts/banco_chino_reserva.py score .filex-cache/review.json .filex-cache/prediction.json .filex-cache/result.json
```

- Start at `pending`. Record a pseudonymous reviewer, review date, printed
  page if visible, profile and regions. Keep historical proposals, OCR,
  arithmetic and consensus in a separate `provisional` record. Never show
  them to the initial transcriber. Use `disputed` until a second visual
  check resolves disagreements. Only `verified` with `independent_visual`
  provenance, reviewer and matching image fingerprint is eligible. The
  program checks declarations. Independence requires human supervision.
- Mark regions and stable unit IDs on the original image before comparing
  predictions. Keep polygons, section and column evidence locally. Use
  one line or one register entry per unit. Preserve literal characters,
  historical forms, spaces, punctuation and repeated amounts. Never infer
  a name or numeral from context. Omit inapplicable fields. Set unreadable
  fields to JSON null with an `excluded` reason of `illegible`, `uncertain`
  or `cut`. Split partially readable text at visible boundaries or exclude
  the whole uncertain text unit. Its other legible fields remain eligible.
- Keep uncertain ordering out of ordered regions. Split regions into
  unambiguous sequences where possible. Record exclusions and counts
  alongside results. Use an empty unit list for a verified blank control.
  Hold any page with unresolved scope out of scoring.
- Align observations by visual location and original box identity without
  consulting text. Preserve prediction order and give unmatched outputs
  fresh IDs. Repeated observations of one unit reuse its ID. The first
  observation supplies the literal fields. `owner` is the predicted ID of
  the entry to which the observed amount was attached. Alignment is a
  separate review step. The script does not detect regions or infer links.

Synthetic review and corresponding prediction, shown separately:

```json
{
  "pixels": "sample", "status": "verified", "provenance": "independent_visual",
  "reviewer": "r", "profile": "horizontal", "printed_page": null, "exclusions": [],
  "regions": [{"id": "body", "ordered": true, "units": [
    {"id": "a", "text": "A1", "name": "A", "amount": "1"},
    {"id": "b", "text": null, "excluded": {"text": "cut"}}
  ]}]
}
```

```json
{
  "pixels": "sample", "profile": "horizontal",
  "units": [{"id": "a", "text": "A1", "name": "A", "amount": "1", "owner": "a"}]
}
```

## Denominators and release decision

Each result is a numerator and denominator. Report zero denominators as
unavailable. Publish counts of reviewed, eligible and missing pages per
split, source group, stratum and run. Keep region-level pairs for paired
comparisons. Sum counts only within a stated group.

| Metric | Numerator | Denominator |
| --- | --- | --- |
| CER per region | Sum of literal Unicode code-point Levenshtein edits per unit, including full deletions for misses | Legible reference code points |
| Exact name or amount | Identical literal field at the expected unit | All legible instances of that field, including misses |
| Association | Both fields exact and amount attached to the correct unit | Entries with both fields legible |
| Positions | Correct ranks in observed first-occurrence order within the ordered region | All expected units there, including omissions |
| Inversions | Reversed matched pairs within ordered regions | Comparable matched pairs |
| Comparable pairs | Matched pairs | All expected pairs within ordered regions |
| Coverage and omissions | Distinct matched IDs and absent IDs respectively | All visually located reference units |
| Duplicates and spurious outputs | Repeats after the first and distinct unknown IDs respectively | All emitted units |
| Abstention | Explicit profile abstentions | All evaluated pages including fallbacks |
| False vertical activation | Vertical or mixed treatment on verified horizontal or non-Chinese pages | All verified horizontal or non-Chinese pages |

Unknown units and duplicates are counted separately from aligned CER.
Missing units can shift later positions. Report pair coverage with inversions.
A missing prediction file is a failed run and cannot disappear from the
page ledger. Use an explicit empty prediction only for actual empty output.
Use `horizontal`, `non_chinese`, `vertical`, `mixed` or null for reference
profiles. A predicted `mixed` profile means some vertical treatment was
applied. Record fallback treatment separately from an `abstain` decision.

**PENDING · decision.** Keep v6 literals, original box indices and weights
fixed for order-only trials. Log versions, weight and raster hashes, dpi,
orientation, inverse transform, manual versus automatic boundaries, runtime,
memory and reviewer effort separately. Evaluate rotation changes in a
different run. Require better reserved order without regressions in names,
amounts, horizontal reading or false activations. Report manuscripts
separately. After inspection, retire the split from further tuning claims.
