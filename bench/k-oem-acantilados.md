# OCR scale factor and engine mode sensitivity (B16, B23, B24)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/k-oem-acantilados.md)

## State and conditions of action

**MEASURED: 234 cells** distributed in three open items sharing grid (B16: 26 cells · B23: 140 · B24: 78 without counting control 10 all determinists, all with `rc` by cell, no configuration with the 100 % from their cells to CER 100 % (pitfall 99). Reference
`d4_texto.BLOQUES` (610 → 596 accentuated) for B23/B24 about the family `d5`;
reference **lega** of 79 characters (`LEGADO["cuerpo"]`,
`bench/salidas-k-motor/ocr_eval_d4.py`) for B16 on `escaneado_d3`, with
**actual quantification 1,27 points by character** — no tenths are published there.

**Evaluator B16: `ocr_eval_km.py` + `ocr_eval_d4.py`, copied byte a byte** of `bench/salidas-k-motor/` (`sha256` identical, verified before touching anything) — the same one that produced the three anchors already quoted in `CLAUDE.md`, to make the new grid comparable to them cell to cell B23/B24: `bench/scripts/ocr_eval.py`, the same as I use in `psm-suelo-ppp.md` and
`cajas-rapidocr.md`.

**Raster:** B16 use the SAME recipe `preparar_km.py` (grey, route, **without** declare pHYs) — by the way, to reproduce the byte a byte anchors;
RapidOCR and PaddleOCR are immune to pHYs (pitfall 29) so this doesn't change its result. B23 use that same recipe for the three non-Tesseract engines and the recipe **declared** (`-units PixelsPerInch -density N`) for Tesseract. B24 always use the declared.

**GPU:** `filex.gpu.Lock` taken by configuration; Tesseract does not take it (CPU).
Free VRAM 8,8–9,1 GiB throughout the session, above the guard 6 000 MiB. Two loudspeakers 20 s in every single tan; **all
`limpia`**.

**Risk that YES materialized, and the log itself says.** The first attempt of the driver taken from B23 (RapidOCR+R6, PaddleOCR, EasyOCR) died in the same second with `rc=2` in the three — two defects: a Linux route passed to `python.exe` Windows (`D:\mnt\d\...`, same pitfall as `wslpath -w` already documented) and `USERPROFILE`/`HOME` without fixing,
corrected (`cd` to worktree + relative route; `WSLENV=` clean + `USERPROFILE` fixed) and relaunched; the corrected driver closed the three, 28/28 cells each, `rc=0`. It is written as what it was: a real failure of the driver-discovered discipline, not a success.

**Finding of method, new and mechanical explanation:** fix
`USERPROFILE`/`HOME` to a value of Windows **from bash of WSL** it is not enough to write the correct value — `HOME` and `USERPROFILE` carry the flag `/p` (translating-like-rut) into `$WSLENV`, and that translator **corrupts a value that YA is of Windows** (is not a WSL route) converting `:` → `;` and `\` → `\uf05c` (a character of private area of use). `C:\Users\krato` arrives at the process as
`C;\uf05cUsers\uf05ckrato`, and a process that resolves `~` with that (PaddleX) creates a real directory with that corrupt name — it is exactly the origin of loose directories `C;\Users\krato` that they had already seen
`bench/salidas-suelo-ppp/` and `bench/salidas-k-motor/` without diagnosis **`WSLENV=` vacuum in the invocation**: without translation, the value passes literal (or, if not fixed, the child process inherits the `USERPROFILE` native of Windows, which is already the right one). The corrupt directory that this same agent created for the same reason was cleaned before diagnosing it.

## B16 — is not a cliff: it is a PEINE, and the mechanism is detection collapse, not degradation

**MEASURED, 26 cells (13 dpi × 2 engines), determinists.** The slope said
*«between ×1,25 and ×1,40»* 'Cause there were only two points,
**there is no clean transition: there is dense oscillation**, almost perfect cells next to almost empty cells separated by 2-3 dpi:

### RapidOCR v6 + R6, `escaneado_d3` (79 reference car, step 1,27 pt)

| factor | dpi | CER | d/79 |
|---:|---:|---:|---:|
| 1,25 | 125 | 2,53 % | 2 |
| 1,28 | 128 | 73,42 % | 58 |
| 1,30 | 130 | 25,32 % | 20 |
| 1,32 | 132 | 6,33 % | 5 |
| **1,35** | **135** | **0,00 %** | **0** |
| 1,38 | 138 | 75,95 % | 60 |
| 1,40 | 140 | 46,84 % | 37 |

### PaddleOCR v6 medium, `escaneado_d3`

| factor | dpi | CER | d/79 |
|---:|---:|---:|---:|
| 1,40 | 140 | 3,80 % | 3 |
| 1,44 | 144 | 8,86 % | 7 |
| 1,48 | 148 | 5,06 % | 4 |
| 1,50 | 150 | 31,65 % | 25 |
| 1,52 | 152 | 75,95 % | 60 |
| 1,56 | 156 | 12,66 % | 10 |
| 1,60 | 160 | 75,95 % | 60 |

The three anchors already published are reproduced accurately (×1,25→2,53; ×1,40→ 46,84 in RapidOCR; ×1,40→3,80, ×1,60→75,95 in PaddleOCR): the new grid is the same measure, the finer.

**The 75,95 % that repeats EXACT in `k` don't get it —1,38/1,52/1,60 in RapidOCR+R6; 1,52/1,60 in PaddleOCR—is collapsed in a way, verified by reading the text, not guessed by the figure:**

```
k1280  DOCUMENTO ESCANEADO R
k1380  DOCUMENTO ESCANEADO
k1520  DOCUMENTO ESCANEADO   (PaddleOCR y RapidOCR+R6, igual)
k1600  DOCUMENTO ESCANEADO   (idem)
```

The five cells return, **letter by letter**, only the first line of the reference (`"DOCUMENTO ESCANEADO"`, 19 characters) and **none of the other two** (`"Texto que solo existe como pixeles."` / `"Debe recuperarse con OCR."`, 60 characters = 75,95 % of 79 is not a bad reading: it is the detector **stop proposing box for the two lines of body** in those
`k`, in two different engines, reproducible, and next, `k1350` read the 60 letters from the body **without a single mistake** (0,00 %) — the same area that causes the total collapse three steps of grid beyond produces the perfect reading. The complete form, with the seven cells of RapidOCR+R6 read letter to letter:

```
k1250  DOCUMENTO ESCANEADO Texto que solo existe coma pireles Debe recuperarse con OCR
k1280  DOCUMENTO ESCANEADO R
k1300  DOCUMENTO ESCANEADO Texto que sulo existe como poxales. con OCR
k1320  DOCUMENTO ESCANEADO Texto que sulo existe coma pirales Dabe recuperarse con OCR
k1350  DOCUMENTO ESCANEADO Texto que solo existe como pixeles Debe recuperarse con OCR
k1380  DOCUMENTO ESCANEADO
k1400  DOCUMENTO ESCANEADO Texto que orarse chn OGR
```

**Conclusion: it is not a step or a ramp. It is a cell comb almost perfect and with total collapse of the body of the page, with a period of 2-3 dpi**, of the same type of mechanism as `bench/cajas-rapidocr.md` measured for the block 7 pt `d5c` (unstable cut at the edge of the detector re-scaling) but here it affects the ENTERE TABLE of a page with only three lines, not a single line of a document with a richer model.
**The boxes of these are not blown up here 26 cells** (what did be done for
`d5c`/`d5a` in the previous round); it remains as the natural slope for those who take up the exact mechanism.

## B23 — the `k` for minimum repentance, on a NETWORK and declared as such

**MEASURED, 140 cells: 5 settings × 4 documents `d5` (60/72/80/90 native dpi, four different page geometries, shared generator with
`d4` for TEXT but not degradation) × 7 factors (0,75 / 0,875 / 1,00 / 1,125 / 1,25 / 1,40 / 1,60).**

**Verified before writing, not later (pitfall 99):** the 140 cells gave `determinista=true` (3/3 identical repetitions), `err.log` empty in the three GPU tandas, and **no text file below 3 bytes** in the 140 — no configuration approaches «100 % from their cells to CER 100 %».
The *script* of this slope does not record `rc` explicit for the three GPU engines (they are called in process, not subprocess; an exception would have thrown the entire script and would have been seen in the `err.log`) not for Tesseract inside `b23_k_d5.py` (unlike `b16_acantilados.py` and `b24_tess.py`, that do) — is a breach of the discipline of the pitfall 99 in this specific file, closed here by direct inspection of the size of each
output instead of a field `rc`, and is scored for those who reuse this script.

**This is NOT the complete cluster that requested the order — it is declared thus, it is not dissimulated.** The original (`k-por-motor.md`) myself **9 settings × 4 documents × 11 factors = 396 cells**; here they go **5 settings** (stay out of Docling defect, Docling+R6, RapidOCR v6 defect and RapidOCR v5 defect — the four engines that the original report itself already marked as "not recommended for production" or redundant with RapidOCR+R6) **and 7
factors** (they stay out of the way 0,50, 0,625, 1,80 — the three ends that in the original sweep almost never won). It is a grid addressed to the settings that FileX would send, not a complete replay.

| Configuration | `k` for minimum repentance | Repentance of the Max. | `k` optimal per document (d5a·d5c·d5·d5b) |
|---|---:|---:|---|
| RapidOCR v6 + R6 | **1,00** | 4,8 pt | 1,00 · 1,00 · 1,00 · 1,125 |
| PaddleOCR v6 medium | **1,00** | 0,3 pt | 1,25 · 1,40 · 1,00 · 1,60 |
| EasyOCR | **1,60**¹ | 0,2 pt | 1,25 · 1,60 · 1,60 · 1,60 |
| Tesseract `psm 3`² | **1,40** | 0,7 pt | 1,40 · 1,60 · 1,60 · 1,40 |
| Tesseract `psm 11`² | **1,60**¹ | 0,2 pt | 1,40 · 1,40 · 1,40 · 1,60 |

1 On the edge of the grid: EasyOCR improves monotonously until 1,60 in 3 of 4 documents, so the real optimal can be above what is measured — **PENDING**, I would have to extend the grid to 1,80 and more.
² **Not comparable in magnitude with `k` published today in `CLAUDE.md` (×0,875 psm 3 / ×0,75 psm 11): that value was measured with pHYs SIN declaring** (the one who owns `k-por-motor.md` warns him in his header), and he is with DECLARATE pHYs. Changing the pHYs statement changes Tesseract machetation analysis (trampas) 8/29), so **the difference ×1,6 to ×2,1 between the old value and the new mix two variables — the corpus and the pHYs — and not
can spread among them without measuring the missing cell** (the `k` excellent with pHYs SIN declare about family `d5`, that hasn't been measured here).

**What YES is comparable, because the three engines are immune to pHYs:** RapidOCR v6+R6 changes from ×1,00 (anchored in the `d4` and the report itself said that he survived 3 of 9) to ×1,00 about the family `d5` —
**match**. PaddleOCR passes from ×1,25 (anchored in `d4`, survived as well) a ×1,00 on `d5` — **near, not identical**. For these two engines, the `k` published today **not refuted**, it **confirms with a second independent corpus** — the first time he `k` of a pHYS-Immune engine is verified outside the corpus that fixed it.

**And the repentance of RapidOCR+R6 (4,8 points) is several times that of the other four (0,2–0,7): reproduces the same comb B16, now about the family `d5`.** `escaneado_d5a` and `escaneado_d5c` give **9,1 %** and **18,5 %** to ×1,25 —a beak isolated, surrounded by good cells to ×1,00 and ×1,40 (0,3 % and 0,7-9,4 %)— exactly the form of peak `cajas-rapidocr.md` already characterized as the collapse of the recognizer, not the detector, on these
documents.

**This adds something to `k-por-motor.md` that his own grid 11 factors could not see: the land where argmin is sought is not smooth.** With spaced points ×0,125–×0,20 (the original grill) an isolated beak 2-3 wide factor points can be dropped whole between two measures and the published argmin seems stable when it is actually glued to the edge of a peak — as it is
come here `escaneado_d5a` in RapidOCR+R6: your optimal ×1,00 it's got a little bit of a beak 9 points right next door, just ×0,25 A hargmin found in thick grid does not come with the guarantee that its neighborhood is flat.

**PENDING, declared and not covered here:** the 4 configurations missing from the cluster 9 (Docling defect, Docling+R6, RapidOCR v6 defect, RapidOCR v5 defect); the grid of factors above 1,60 for EasyOCR and Tesseract `psm 11`; and separate the effect of pHYs from the effect of the corpus in the
`k` of Tesseract.

## B24 — the `--oem` does not exist in practice; `--psm` remaining collapses to 3 classes; Ghostscript already coincides

### `--oem`: there are only DOS usable values, and they are the same

**MEASURED, 32 cells (4 oem × 2 psm × 4 docs `d5`, native dpi).** `oem 0` (legacy) and `oem 2` (legacy+LSTM) **flaws with `rc=1` in the 16 of 16 cells**, always with the same mistake:

```
Error: Tesseract (legacy) engine requested, but components are not present
in C:\Program Files\PDFgear\tessdata/spa.traineddata!!
```

The `spa.traineddata` which distributes PDFgear **does not bring data from legacy engine** — it's LSTM-only, like most of the `.traineddata` modern.
`oem 1` (LSTM) and `oem 3` (defect) give **Identical CER, letter by letter, in the 16 of 16 cells** (1,2/2,5/10,1/28,7 % with `psm 3`; 1,2/2,0/10,2/25,3 % with `psm 11` — the same numbers as `psm-suelo-ppp.md` measured the native dpi). **`--oem` is not a free parameter for this project: with the language data that exists, there is only one possible motor**, and `--oem 3` (the one who did not declare) already chose it by default. **CLOSED, WITHOUT WORKING**: no
need to redo any boards `k` by `--oem`.

### The eight `--psm` remaining: three kinds of behavior, not eight

**MEASURED, 36 cells (9 psm × 4 docs, dpi native, `--oem` by default).**

| Class | `--psm` | Behavior |
|---|---|---|
| **Auto-layout** | 1, 4 (and already measured: 3) | Identical to `psm 3` in the 4×3 cells — same exact CER |
| **Dispensed text** | 12 (and already measured: 11) | Identical to `psm 11` in the 4×2 cells |
| **Single block** | 6 | A third value, always worse than the previous two classes (5,7/9,7/21,1/36,7 %) |
| **No adjustment to the page** | 7, 8, 9, 10, 13 | `rc=0` but **silence (0 B) or atomic account (2-3 B)** in the 4×5 = 20 cells — confirms the pitfall 25 about a new corpus: ways thought for a loose line or word, fed with an entire page |

**The 11 `--psm` Tesseract usable reduces, for a full page document, to 3 actual behaviours.** You don't need a board of `k` with 11 rows by document: with 3 enough, and the others 8 rows are not noise, they are the same pitfall 25 confirmed with new numbers.

### Ghostscript vs ImageMagick, with pHYs declared on both sides: match, 10 of 10

**MEASURED, 10 cells (control `escaneado_d4`@200 dpi + 4 documents `d5` to native, `psm 3` and `psm 11`).** `gswin64c -r<N>` (their native way of declaring resolution) against `magick -units PixelsPerInch -density N`: **pixels
`md5` identical and text of Tesseract identical in the 10 of 10 cells**, including the control reproduced 51,3 %/40,6 % already published `d4`.

**This closes the slope without redoing anything: the board `k` from Tesseract NO need to rebuild with Ghostscript.** It's already valid for the container,
**with the only condition that had already been fulfilled**: the true pHYs. It is the first time that this equivalence is checked about the family `d5` — before it was only measured on `d4`/`d3`/`d4c`.

## Manifesto

The 85 PNG Rasters (16 MB) were deleted; `bench/salidas-k-oem-acantilados/MANIFIESTO.md` bring name, size, `sha256` and the exact order that reproduces them.
