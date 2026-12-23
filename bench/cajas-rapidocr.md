# RapidOCR memory peaks during text recognition (B22)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/cajas-rapidocr.md)

Close the last slope B22: *«sound the boxes detected to explain the mechanism of the RapidOCR peaks»*, that `bench/suelo-ppp.md` left as the next useful probe and `bench/psm-suelo-ppp.md` I didn't cover (Tsseract's).

**The starting hypothesis—“a peak with a loss of text and not with poor reading points to the DETECTOR”—was probe in execution and is not supported. The opposite is held: the detector is stable and the recognizer is the one that fails, concentrated in the smaller lyric block (7 pt).**

## State and conditions of action

**MEASURED: 25 cells** (`escaneado_d5c`, native 80 dpi: 12 points; `escaneado_d5a`, native 90 dpi: 13 points — same thin sweep 100–150 plus the native of each).
Config: **RapidOCR v6 +R6** (`PP-OCRv6 small`, `Det.mean/std` ImageNet, `Det.thresh .2`, `Det.box_thresh .45`, `Det.unclip_ratio 1.4`, `Det.max_candidates 3000`), the same as he gave the beaks in `suelo-ppp.md`. Entry by **BGR standard 3-channel** from PNG sRGB — the same way as `suelo-ppp.md`, declared because the road is not interchangeable with the route (pitfall 30). `filex.gpu.Lock` taken by document; VRAM
free 9,0–9,1 GiB before and after each batch, far above the guardian 6 000 MiB.

**n = 3, no ≥ 9, and you have to say why.** What is measured here—number of boxes, area and text by box—is **determinist by construction** (I already established it
`suelo-ppp.md`: RapidOCR is GPU determinist in the 336 cells), not a time measure with machine noise on top. n=3 just confirms that it's still: **25 of 25 cells gave the same number of boxes and the same text in the 3 repetitions**. The Medium-Nine Convention≥9 the project is for noise-threatening magnitudes (time, VRAM); this is not, and forcen=9 I wouldn't have changed a single bit of the answer.

**Reproduces:**

```
"/d/Work/research/FileX/.venv-ai/Scripts/python.exe" \
  bench/salidas-cajas-rapidocr/cajas_rapidocr.py escaneado_d5c --native 80 --reps 3
"/d/Work/research/FileX/.venv-ai/Scripts/python.exe" \
  bench/salidas-cajas-rapidocr/cajas_rapidocr.py escaneado_d5a --native 90 --reps 3
```

**Two noise witnesses, hit 20 s:** `d5c` drift 0,76×, level 1,37× (**idle**, 80,2 s); `d5a` drift 0,76×, level 1,24× (**idle**, 75,5 s).

**Probe in execution, not deducted** (not repeat the already paid error of deducting from PaddleX and obtaining the opposite): `x.text_det.limit_side_len == 736`,
`x.text_det.limit_type == "min"` with this confer R6. And the real size that receives the detector, calling it `get_preprocess()` that uses `TextDetector.__call__` (not a re-implementation of the formula): a 80 native dpi `d5c` (708×517) the detector receives **736×992**; to 100 dpi (885×646), **736×1024** — the same number as I already quoted `suelo-ppp.md`/`CLAUDE.md` without saying where he was coming from
above ~113 dpi for this document the short side of the raster already exceeds 736 and the detector stops re-scaling: only rounds to multiples 32 (120 dpi, min 775 → 768; 135 dpi, min 872 → 864).

## The Finding: 12 boxes, stable area, and missing text is concentrated on UNA line 7 pt

**MEASURED**, `escaneado_d5c` (the document with the peaks: 0,7 % to 80, **18,5 to 100**, 9,7 to 120, 0,8 to 125, 0,3 to 130, **5,0 to 135**):

| dpi | detected boxes | area/page | output characters | bytes UTF-8 | CER |
|---:|---:|---:|---:|---:|---:|
| 80 (native) | 12 | 0,2165 | 609 | 642 | 0,7 % |
| **100** | **12** | 0,2230 | **499** | **523** | **18,5 %** |
| 105 | 12 | 0,2002 | 608 | 641 | 0,7 % |
| 110 | 12 | 0,2107 | 609 | 643 | 0,3 % |
| 115 | 12 | 0,2087 | 609 | 643 | 0,7 % |
| **120** | **12** | 0,1977 | **555** | **584** | **9,7 %** |
| 125 | 12 | 0,1914 | 609 | 641 | 0,8 % |
| 130 | 12 | 0,1893 | 608 | 642 | 0,3 % |
| **135** | **12** | 0,1907 | **581** | **614** | **5,0 %** |
| 140 | 12 | 0,1864 | 610 | 643 | 0,7 % |
| 145 | 12 | 0,1928 | 608 | 642 | 0,3 % |
| 150 | 12 | 0,1927 | 609 | 643 | 0,3 % |

**The 12 cells give 12 boxes and a page area of the 19–22 %: no drop of boxes or area accompanies the three peaks.** What does change is the output text: in the good cells round 608–610 characters (641–643 bytes); in the three peaks falls to
**499 (100 dpi), 555 (120 (dpi) and 581 (135 dpi)**. **The 499 characters / 523 bytes a 100 dpi SON, byte a byte, the figure that `suelo-ppp.md` I was already dating** («523 B versus 641»): this probe reproduces it and puts mechanism behind it.

**The text that disappears is almost always the same block: `pequeña` (7 pt, the 4 lines plus girls from the model `d4_texto.py`).** With the line-to-line detail (`evaluar(...)` with the reference as list of lines, not concatenated — so I already assumed `suelo-ppp.md`, I just didn't publish the detail):

| dpi | Line that collapses (block `pequeña`) | Similarity | Deficit approx. |
|---|---|---:|---:|
| 100 | «Who authorized the exception?…» | **28,3 %** | |
| 100 | «that the orthographic review…» | **46,2 %** | ~110 car. (2 lines) |
| 120 | «that the orthographic review…» | **46,2 %** | ~54 car. (1 line) |
| 135 | «Attention! 7-B…» | **27,5 %** | ~29 car. (1 line, partial) |

**In ALL other cells — including the seven without peak— 1 to 3 of the 4 lines
`pequeña` already show "FAILURE" in similarity 86–98 %: background noise of the body 7 pt, present in the entire document and non-stop.** What separates a good cell from a peak cell is not that there is a failure `pequeña` —that happens always—that's just that **one of those lines is plunging from ~96 % to 27–46 %**. `titulo`, `subtitulo` and the 6 lines `cuerpo` (11 pt) are intact or almost intact (sim ≥98 %) in the
12 cells: the beak does not touch them.

## Control: `escaneado_d5a` (clean document) does not reproduce the peaks with the same boxes

**MEASURED**, 13 cells (80–150 dpi, native 90). De 90 to 150 dpi — the rank above your native, which is the one that matters to the ground— **12 boxes and 608–610 characters in 12 cells, CER ≤1,0 % always**. The only cell with real loss is **80 dpi (for DEBAJO of its native 90)**: there they go down the boxes, **11 instead of 12**, and the text falls 553 characters (CER 10,7 %) — and the line that collapses (sim 27,8 %) is,
again, **a line of block `pequeña`** («is the responsibility of the area…»).

**This separates two different mechanisms, and it is necessary not to confuse them:**

1. **Below the Native of the Document (here only `d5a` to 80 < 90), yes there is loss of CAJA** (11 of 12): with less information on the root ster, the detector stops proposing a region for the smaller line. It is the mechanism that one would expect — less pixels, less box — and it is not surprising.
2. **Above the Native (the regime that matters to the floor 100 dpi and B22), the loss is NOT of box: the 12 boxes are still there, with stable area, and what fails is the RECOGNIZER over the cut off of a specific line of 7 pt.**
   `escaneado_d5a` does not suffer this second mechanism at any point 90 to 150;
   `escaneado_d5c` he suffers in three points not getting (100, 120, 135) and not the other nine. **The box is the same, the cut that comes to the recognizer is not** — something in the interaction between the degraded of its own `d5c` (shadow, curvature or transparency of paper, `bench/corpus-d5.md`) and the re-scaling of the cut at the fixed height used by the recognizer decides, line by line and dpi by
   dpi, if that reading goes well or it gets broken.

## Conclusion on the mechanism — and what is NOT resolved

**MEASURED: the peaks of RapidOCR v6+R6 on `escaneado_d5c` are not a problem of DETECTION (stable boxes and area, 12/12 and ~20 % page on the 12 cells) but of RECONOCATION, and are concentrated almost exclusively in the smallest font block (7 pt) model.** This relies on the hypothesis with which this probe was opened (“aim to the detector, not the recognizer”) and confirms the other half: **it's from the
acknowledgment**. And like the same block `pequeña` is also the only one who collapses by native DEBAJO `d5a` (mechanism 1, loss of cash), **the block 7 pt is the fragile point of the document in the two regimes, by two different mechanisms**.

**PENDING, and does not cover this report:** why the recognizer fails exactly on 100/120/135 dpi over `d5c` and not in the eight neighboring points, when the detected cut (misma box, stable area) does not change visibly in the metadata that this probe captures. Explaining it would require inspecting the cut (`crops`) that
`detect_and_crop` delivers to the recognizer — exactly after his own flat-high re-scalp, not the box — at the three peaks against the nine good, and has not been done here. It is a thinner probe than the one ordered by the slope B22 (which requested boxes and area, already measures) and remains as an open question, not as blocking this closure.

## Manifesto

The 25 PNG Rasters (3,5 MB) were deleted; `bench/salidas-cajas-rapidocr/MANIFIESTO.md` bring name, size, `sha256` and the exact order that reproduces them. JSON, text and logs are versioned.
