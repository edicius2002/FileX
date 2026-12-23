# Resolution curves and normalization checks

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/ppp-y-normalizacion.md)

**Task P1 (B9 + B10).** Close or refute **two rules in force supported by less evidence than the project standard requires**: the absolute ceiling 200 dpi
`CLAUDE.md` pitfall 8 / `PLAN-ORQUESTADOR.md` §4.5, and standardization correction of the RapidOCR detector `bench/corpus-d4.md` §7.4, action on 5 documents of one page.

**Machine:** RTX 3060 12 288 MiB (driver) 572.61, CUDA 12.8), 12 yarns, Windows 10, Python 3.11.9. **Date:** 2026-08-21, 11:10–13:40.
**Test harness:** `bench/lib/harness.sh`, exclusive lock in the **five** GPU (A · B+C · D · F · E), **6 procurement** counting the B re-entry.
**Outputs:** `bench/salidas-ppp-norm/` (+ `MANIFIESTO.md`).
**Device set in all regressions: GPU (CUDA, `gpu:0`).** Only the two instrumentation probes (`probe_norm.py`, `sonda_detector.py`) run on CPU, and they don't produce any CER number.

---

## 0. Verdict, first

**The two mandatory sentences of the order:**

> **The current dpi rule after this sweep is that there is NO dpi REGULATION: there is one per motor.** Safe formulation is `ppp_ocr = ppp_nativos × k(motor)` with `k`
> **measured by motor** —of **×0,88** (Docling+RapidOCR corrected) to **×1,60** (Docling+RapidOCR by default) on the same document, and **×1,50 compulsory** for Tesseract according to the external measure P2— plus a floor 100 dpi whose rise should not go from **×1,25**. **Unity is a FACTOR ON NATIVE BRAZTER, never a number of dpi**: the ppps are **measured as irrelevant** in §2.4, where three documents with
> the same JPEG and different density declared **19,13 / 19,63 / 36,24 %** of CER to the same number of dpi and **figures identical to the hundredth** to the same number of pixels.
> And so **`clamp(nativos, 100, 200)` is on the wrong design site**: the choice of dpi belongs to the **adapter for each motor**, not the orchestrator. *(§2.8)*

> **Standardization correction is NOT ready for production as a general change, and YES is attached to it `PP-OCRv6 small` (and `Docling + RapidOCR`, that solves that same model).** On `PP-OCRv6 small` it didn't get worse **nor a** of the 15 cells of the validation of n=9 and improved 6, up to **−72,15 points**; blindly applied to the whole family gets worse **12 of 42** cell, with a case of **+42,50 points**
> (`PP-OCRv4 mobile` about a gold standard rasterization).

And the nine results, in order of what changes:

1. **MEASURED, and is the main result of B9 — ceiling can NOT be written on dpi.** The same JPEG `escaneado_d4` packaged in three pages of different size (100, 200 and 400 native dpi) da, **to 200 dpi**, CER **19,13 / 19,63 / 36,24 %** with PaddleOCR and **30,70 / 18,62 / 30,70 %** with RapidOCR; and **to the same width in pixels**, the three rows match **to the hundredth** in the 24 cells. *(§2.4)*
2. **MEASURED — but it is not an absolute width in pixels or a fixed factor.** PaddleOCR breaks in `d4` to 1 812 px (×1,4) and **no** it breaks in `d4c` to 2 070 px (×1,6) nor in `d4f` to 2 587 px (×1,67); on `escaneado_d3` it breaks 1 035 px (×1,6). **None of the three candidate units predicts the eight pairs (document, motor) measures.** *(§2.3)*
3. **MEASURED, and it is the answer that has the most consequences — the rule is FOR ENGINE.** About the same `escaneado_d4` and the same 17 rasterizations, the optimal falls
   **×0,88** for corrected Docling+RapidOCR, **×1,00** for RapidOCR v6 small corrected,
   **×1,25** for PaddleOCR, **×1,60** for Docling+RapidOCR by default and **×1,80** for EasyOCR. And on the same `escaneado_d3`, ×1,4 is **safe for PaddleOCR** (3,80 %) and
   **catastrophic for corrected RapidOCR** (2,53 → **46,84 %**). The external evidence of P2 about Tesseract points to the same place from outside of my four engines. **Therefore the choice of dpi belongs to the adapter of the engine, not the orchestrator.** *(§2.7, §2.8)*
4. **MEASURED — `clamp(nativos, 100, 200)` is wrong in the direction no one looked.** His roof only acts **descending** the resolution of originals of more than 200 dpi, and lower it costs: reduce `d4` of 200 to 100 dpi (×0,5) climb RapidOCR+R6 of **18,62 % to 30,70 %**, **+12,08 points**. The evidence that led to the change to absolute ceiling —`d4` to 280 dpi—it's **a case that the relative rule never produces**: with natives=200,
   `clamp(200, 100, 280)` returns **200**, no 280. *(§2.6)*
5. **MEASURED — the "acantilate" is not of the resolution: it is of the margin left to the motor.** On `patologico_escaneado`, PaddleOCR and RapidOCR+R6 give **0,00 % in the seven points 100 to 400 dpi** (×0,5 to ×2,0). The roof of dpi **only exists in documents that are already near to fail**. *(§2.3)*
6. **MEASURED — RapidOCR throws the pixels out of it without saying.** `Global.max_side_len: 2000` (`rapidocr/config.yaml:10`) cut the image before the detector: `d4`,
   **of 233 dpi forward the array that enters the network is literally the same** (1 504×1 984 px). Their "tolerance to high ppps" is not tolerance: it is that you do not see them, and to sterling over there is paid work in exchange for nothing. PaddleOCR, instead, uses `limit_side_len=64, limit_type='min'` and **don't cut**: see 2 588 px.
   *(§2.5)*
7. **MEASURED — B10: the correction is safe on `PP-OCRv6 small`, and just there.** 15 documents, n=9, GPU: **6 improvements, 9 empathy, 0 worsening**. Includes four rasterizations of the **gold standard** (`bench/salidas-referencia/pdf/`, read and not touched). *(§3.3)*
8. **MEASURED, and that's what the order asked to look for — the correction YES worsens things.** On `PP-OCRv5 mobile` gets worse **4 of 15** cells (up to **+8,89**); on
   `PP-OCRv4 mobile`, **4 of 6** of the maiden, **+42,50 points** in
   `tipico_texto` of the gold standard (0,83 → 43,33 %). *(§3.4)*
9. **MEASURED — the defect is ALL family, not PP-OCRv6.** The **eight**
   `inference.yml` which Baidu distributes, `PP-OCRv3_mobile_det` to `PP-OCRv6_tiny_det`, declare ImageNet; `rapidocr/config.yaml` applicable `0,5/0,5/0,5` what is v6 is not the defect: it is **the damage it does**. *(§3.1, §3.5)*

---

## 1. How he measured himself, and what's contaminated

### 1.1 Arnes: copied, not modified

| original (intact) | cop used here | why |
|---|---|---|
| `bench/scripts/ocr_eval.py` | — (unused) | he's blind to the tilds |
| `bench/salidas-corpus-d4/ocr_eval_d4.py` | `salidas-ppp-norm/ocr_eval_d4.py` (**copy byte a byte**) | **is the file that produced the d4 figures and therefore the only one comparable to them** |
| `bench/salidas-corpus-d4/d4_texto.py` | idem, copy byte a byte | unique source of truth of the text |
| `bench/salidas-corpus-d4/ocr_lote_d4.py` | `ocr_lote_pn.py` | + R6, + two witnesses, + cash count |
| `bench/salidas-corpus-d4/docling_lote_d4.py` | `docling_lote_pn.py` | + dpi list, + R6 by `rapidocr_params` |
| `bench/salidas-corpus-d4/preparar_img.py` | `preparar_pn.py` | + dpi list, + pixel width |

**The evaluator used, with all the letters: `bench/salidas-corpus-d4/ocr_eval_d4.py`, copied without a single change `bench/salidas-ppp-norm/ocr_eval_d4.py`** (sha256 in the
`MANIFIESTO.md`). `ocr_eval_pn.py` it's a wrapper 70 lines **it matters** that file and only adds two references that d4 did not have (`tipico`, and the deduction of the reference from the file name). **All CER figures in this report are reported in the two readings: `cer_acentos` / `cer_ascii`.**

`bench/scripts/ocr_eval.py`, `ocr_motor.py`, `gen_corpus_ocr.sh`, `verificador.py` and everything `bench/salidas-corpus-d4/` they're left **without touching**. Checked out at the end.

### 1.2 The two noise witnesses, and what they caught

Each batch records **two** witnesses, at first and in the end:

- **witness 1, drift**: Python monohile loop (400 000 iterations). Detects that the batch is slowly getting. **He's blind to multi-core containment.**
- **witness 2, level**: median of 5 launches `ffprobe -version` with
  `stdin=DEVNULL` and `timeout=60`. Calibration at the rest of the project: **26,65 ms**.

**MEASURED — the second witness won again, and for a lot:**

| batch | drift (monoilo) | level (processing) | verdict |
|---|---:|---:|---|
| A · PaddleOCR | **0,83** («there's no drift») | 99,3 → 191,3 ms = **×7,18** | **CONTAMINADA** |
| A · RapidOCR v5 | 1,04 | 31,3 → 26,6 ms = ×1,17 | idle |
| A · RapidOCR v6 def | 0,72 | 31,4 → 51,6 ms = ×1,94 | dudosa |
| A · RapidOCR v6 + R6 | 1,11 | 25,5 → 40,9 ms = ×1,54 | dudosa |
| D2 · RapidOCR v6 + R6 | 1,04 | 23,5 → 23,0 ms = **×0,88** | **idle** |

**The monohile labeled "without drifting» (0,83) the same batch that the trial witness measured ×7,18 of the rest.** It's the same fault that you documented `verificador-ghostscript.md` §4, reproduced here without seeking.

### 1.3 The cause, identified — and a real hole on GPU lock

**MEASURED, and it is a method finding that should be pointed out:** the first execution of the B-shot remained **12 minutes without processing a single image**, with `vram_base` of
**11 754 of 12 288 MiB** and the GPU to 100 %. The cause was identified by PID:

```
PID 34300  D:\Work\research\ASR\.venv-gpu\Scripts\python.exe
           …\Temp\claude\D--Work-research-ASR\…\scratchpad\t01_vram.py
           iniciado 11:44:34
```

**Another session of Claude, in another project of the same machine, was running a test of VRAM saturation.** The `gpu_acquire`/`gpu_release` of
`bench/lib/harness.sh` use a lock file **inside `bench/`**: it's a lock **project**, not machine. Excludes other agents from FileX and **he sees nothing more**.

Consequences, separated:

- **CERs are not affected.** The 28+15+24+17 cells came out **determinists** (`det=si`: the text is identical in the 9 repetitions) and the device is fixed.
  A busy GPU changes time, not the result of a convolution.
- **The times of the A and B tandas are NOT usable.** They are published marked, not used for any conclusion. Two mediums give it up alone: `d4` to 400 dpi with PaddleOCR gave **9 872 ms** compared with 970 ms to 360 dpi, and `d4f` to 400 dpi gave 7 457 ms.
- **It was reinvented once** (rule of the two attempts) after seeing the VRAM go down, and the second execution loaded the model into **12,6 s** instead of 159,8 and completed.

**Recommendation that came out of this and was not in the plan:** GPU lock has to be
**machine**, no repository — a file in `%TEMP%` or a mutex with a name. **It's a PENDING**, and it's not on this charge.

All the tandas were labeled `SUCIA` by the criteria of use of harness GPU (such as 26 to the 100 %): with the active remote desktop session is
**structural**, as he says `CLAUDE.md` §3.

---

## 2. TASK 1 (B9) — the dpi curve

### 2.1 The sweep over `escaneado_d4` (200 native dpi)

**MEASURED**, median n=9, GPU, 17 points 100 to 400 dpi. Format: **CER accents / CER ascii**, `c` = rennuffs returned by the detector (the page has **12**),
`peq` = CER of the block 7 pt. The four columns share input image.

| dpi | px wide | factor | PaddleOCR v6 medium | RapidOCR v5 mobile (defecto) | RapidOCR v6 small (defect)) | **RapidOCR v6 small + R6** |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 647 | ×0,50 | 19,13 / 18,12 · c12 | 40,44 / 37,58 · c8 | 36,58 / 35,91 · c8 | 30,70 / 29,87 · c9 |
| 125 | 809 | ×0,63 | **16,95** / 15,77 · c12 | 40,94 / 38,09 · c8 | 36,74 / 36,07 · c8 | 26,68 / 25,17 · c11 |
| 150 | 970 | ×0,75 | 17,11 / 16,11 · c12 | 41,28 / 38,59 · c8 | 36,58 / 35,91 · c8 | 18,96 / 17,62 · c11 |
| 175 | 1 132 | ×0,88 | 21,64 / 20,97 · c13 | 42,11 / 38,93 · c8 | 37,25 / 36,07 · c8 | 21,31 / 20,30 · c12 |
| **200 (native)** | **1 294** | **×1,00** | 19,30 / 18,46 · c12 | 41,78 / 38,59 · c8 | 36,91 / 36,24 · c8 | **18,62** / 17,62 · **c12** |
| 225 | 1 456 | ×1,13 | 20,97 / 20,13 · c12 | 42,28 / 39,43 · c8 | 42,79 / 42,28 · c8 | 23,32 / 22,15 · c11 |
| 250 | 1 617 | ×1,25 | **13,09** / 12,08 · c12 | 41,61 / 38,59 · c8 | 32,72 / 32,05 · c9 | 24,50 / 23,49 · c10 |
| 255 | 1 650 | ×1,28 | 15,10 / 14,09 · c12 | 41,44 / 38,42 · c8 | 36,91 / 36,24 · c8 | 31,38 / 30,37 · c9 |
| 260 | 1 682 | ×1,30 | 23,66 / 22,82 · c12 | 41,95 / 38,93 · c8 | 33,22 / 32,72 · c9 | 25,00 / 24,16 · c10 |
| 265 | 1 715 | ×1,33 | 16,44 / 15,44 · c13 | 41,61 / 38,42 · c8 | 36,74 / 36,07 · c8 | 24,83 / 23,83 · c13 |
| 270 | 1 747 | ×1,35 | 13,09 / 11,58 · c12 | 40,94 / 38,09 · c8 | 37,08 / 36,41 · c8 | 23,15 / 21,98 · c11 |
| 275 | 1 779 | ×1,38 | 21,31 / 20,30 · c12 | 41,44 / 38,26 · c8 | 36,74 / 36,24 · c8 | 25,34 / 24,16 · c13 |
| **280** | **1 812** | **×1,40** | **36,24** / 35,91 · **c8** | 41,95 / 38,76 · c8 | 36,58 / 35,91 · c8 | 28,86 / 27,68 · c10 |
| 300 | 1 941 | ×1,50 | 25,17 / 24,50 · c11 | 41,61 / 38,59 · c8 | 36,58 / 35,91 · c8 | 30,20 / 29,19 · c9 |
| 320 | 2 070 | ×1,60 | 36,24 / 35,91 · c8 | 41,28 / 38,26 · c8 | 33,05 / 32,55 · c9 | 23,83 / 22,99 · c12 |
| 360 | 2 329 | ×1,80 | 36,41 / 35,91 · c8 | 41,61 / 38,59 · c8 | 36,91 / 36,41 · c8 | 29,19 / 28,52 · c10 |
| 400 | 2 588 | ×2,00 | 36,24 / 35,91 · c8 | 41,61 / 38,59 · c8 | 36,74 / 36,24 · c8 | 25,34 / 24,50 · c10 |

**Four readings, and only one of them was expected:**

1. **The band ×0,5 to ×1,38 it's not trendy.** PaddleOCR ranges between 13,09 and 23,66 with **12 boxes of 12 always**. The canonical figure of `corpus-d4.md` (19,30 % a native) **it's not a minimum**: there are three better points (250, 270, 125). The curve doesn't have a knee on it 200; **200 it's not special**.
2. **The deterioration begins ×1,4 and consolidated ×1,6.** A 280, 320, 360 and 400 the CER is planted in **36,24-36,41 % with 8 boxes**: they lose **the four lines of 7 pt**, always the same. **But it's not a clean cliff**: to 300 dpi (×1,5) the detector recovers 11 boxes and the CER goes down to 25,17. The six-point refinement between 250 and 280 (§batch F) **he didn't find a cut-off point**, found a band.
3. **The block of 11 pt is indifferent to everything.** Your CER stays between 0,64 and 2,24 in the seventeen points, including 400 dpi. **The whole effect of dpi lives in the block 7 pt.** A small-letter document has no dpi roof to measure.
4. **The two configurations with the standardization defect are flat.** RapidOCR v5 mobile stays in 40-42 % and v6 small in 36-37 % **in the seventeen points**, with 8 it's not robust: it's that your detector never finds the small block, so there's nothing the resolution can spoil. **Measure the dpi roof with a poorly configured engine da «no roof».**

### 2.1b The other two sweeping engines: docling and EasyOCR

**MEASURED**, n=9 (docling) and n=3 (EasyOCR, passed with VRAM sampling, GPU, same
`escaneado_d4`, the same rasterizations.

| dpi | factor | Docling+RapidOCR torch **defect** | Docling+RapidOCR torch **+R6** | EasyOCR (boxes) |
|---:|---:|---:|---:|---:|
| 100 | ×0,50 | 36,58 | 37,92 | 62,58 (24) |
| 125 | ×0,63 | **54,70** | 23,49 | 62,25 (32) |
| 150 | ×0,75 | 36,74 | 25,34 | 61,58 (25) |
| 175 | ×0,88 | 36,91 | **18,12** | 63,26 (28) |
| **200 (native)** | ×1,00 | 36,91 | 19,63 | 61,41 (37) |
| 225 | ×1,13 | 32,72 | 19,13 | 62,42 (36) |
| 250 | ×1,25 | 33,22 | 22,82 | 61,41 (34) |
| 280 | ×1,40 | 33,05 | 23,15 | 60,91 (34) |
| 320 | ×1,60 | **32,89** | 22,82 | 62,42 (34) |
| 360 | ×1,80 | — | — | **58,39** (31) |
| 400 | ×2,00 | 33,39 | 25,00 | 60,74 (32) |

**Two things that don't fit into anything of the above:**

1. **Docling without correcting BEST when you climb dpi**: 36,91 % a native, **32,89 %** to ×1,6. It is the behavior contrary to that of PaddleOCR on the same file. And with the correction applied it is given the turn: the optimal is going to **×0,88**.
2. **EasyOCR is flat and detects more**: 58,4-63,3 % 11 points, with **24 to 37 boxes** for a page **12 linens**. It's not like I lose text: **fragment**.
   Your dpi curve has no information because your failure is not resolution.

And the case of `OcrOptions.scale` by default (3,0 → 216 dpi), finally measured on the five scans with `docling` **without** correct:

| document | native dpi | CER to natives | **CER with `scale=3,0` (216 dpi)** | defect verdict |
|---|---:|---:|---:|---|
| `patologico_escaneado` | 200 | 0,00 | 0,00 | indifferent |
| `escaneado_d1` | 150 | 0,00 | 0,00 | indifferent |
| `escaneado_d2` | 100 | 0,00 | 0,00 | indifferent |
| `escaneado_d3` | 100 | 75,95 | **58,23** | **the defect is BEST, −17,72** |
| `escaneado_d4` | 200 | 36,91 | 36,91 | indifferent |

**The docling defect was not the problem that seemed.** `ocr-ppp-nativos.md` he pointed it out because `d3` get in ×2,16, and here's that ×2,16 **improvement 17,72 points**. It is still mandatory to set it — a parameter that no one chose is not a defense — but **setting it to native ppps was the wrong part of the recommendation**.

### 2.2 The doubt that solves the refinement

`bench/ocr-ppp-nativos.md` §5 found `d3` **a cliff** between ×1,4 and ×1,6, and the order asked to check if the same thing happens. **MEASURED: `d4` there's a band, not a cliff.** Six new points between 250 and 280 dpi (255, 260, 265, 270, 275) give 15,10 / 23,66 / 16,44 / 13,09 / 21,31: **oscillate inside the same band as 100-250**.
The fall to 36,24 occurs in the step 275 → 280, but **300 undoing partly**.
On `d3` yes, it's a cliff, and it's confirmed down.

### 2.3 Other documents: no absolute dpi, no factor, no pixels

**MEASURED**, n=9, GPU. CER accents, `c` = boxes.

**`escaneado_d3` — 100 native dpi, 3 linens**

| dpi | factor | px wide | PaddleOCR v6 medium | RapidOCR v6 small + R6 | RapidOCR v5 mobile (def.) |
|---:|---:|---:|---:|---:|---:|
| 75 | ×0,75 | 485 | 11,39 · c3 | 22,78 · c3 | 75,95 · c1 |
| **100 (native)** | ×1,00 | 647 | **2,53** · c3 | 3,80 · c3 | 77,22 · c1 |
| 125 | ×1,25 | 809 | 5,06 · c3 | **2,53** · c3 | 75,95 · c1 |
| 140 | ×1,40 | 906 | **3,80** · c3 | **46,84** · c3 | 74,68 · c2 |
| 160 | ×1,60 | 1 035 | **75,95** · c1 | 75,95 · c1 | 75,95 · c1 |
| 200 | ×2,00 | 1 294 | 75,95 · c1 | 53,16 · c2 | 65,82 · c3 |
| 280 | ×2,80 | 1 812 | 75,95 · c1 | 44,30 · c2 | 63,29 · c2 |

**`escaneado_d4c` (200 natives) and `escaneado_d4f` (240 natives)**

| document | dpi | factor | px | PaddleOCR | RapidOCR v6 small + R6 |
|---|---:|---:|---:|---:|---:|
| `d4c` | 150 | ×0,75 | 970 | 1,34 | 0,84 |
| `d4c` | **200 (nat.)** | ×1,00 | 1 294 | 0,67 | 1,17 |
| `d4c` | 250 | ×1,25 | 1 617 | 0,84 | 1,01 |
| `d4c` | 280 | ×1,40 | 1 812 | **1,17** | **9,56** |
| `d4c` | 320 | ×1,60 | 2 070 | **1,01** | 9,23 |
| `d4f` | 100 | ×0,42 | 647 | 0,84 | 17,79 |
| `d4f` | 150 | ×0,63 | 970 | 0,84 | **1,01** |
| `d4f` | 200 | ×0,83 | 1 293 | 0,67 | 16,28 |
| `d4f` | **240 (nat.)** | ×1,00 | 1 552 | 0,67 | 7,05 |
| `d4f` | 280 | ×1,17 | 1 811 | 0,67 | 7,72 |
| `d4f` | 336 | ×1,40 | 2 173 | 0,84 | 16,11 |
| `d4f` | 400 | ×1,67 | 2 587 | **0,50** | — |

**`patologico_escaneado` — 200 native dpi, the only scan of the corpus that does not come out of the synthetic generator**

| dpi | 100 | 150 | **200 (nat.)** | 250 | 280 | 320 | 400 |
|---|---:|---:|---:|---:|---:|---:|---:|
| PaddleOCR | **0,00** | **0,00** | **0,00** | **0,00** | **0,00** | **0,00** | **0,00** |
| RapidOCR v6 small + R6 | **0,00** | **0,00** | **0,00** | **0,00** | **0,00** | **0,00** | **0,00** |

**Now the three candidate units, one by one, against this data:**

| candidate | what would predict | what is measured | verdict |
|---|---|---|---|
| **absolute dpi** (ceiling 200) | they all break up as they pass 200 dpi | `d3` it breaks **160**; `d4c`/`d4f`/`patológico` **they don't break up 400** | **REFUTED** |
| **factor on native** (×1,4) | all break the same factor | PaddleOCR breaks in `d4` to ×1,4, in `d3` to ×1,6, and **never** in `d4c` (×1,6) nor `d4f` (×1,67) | **REFUTED** |
| **width in pixels** | all break in the same width | `d3` it breaks **1 035 px**; `d4c` **no** it breaks **2 070 px** | **REFUTED** |

**And the one that does hold:** the remix costs when the engine **it's close to failing in that document**. On `patologico_escaneado`, that the two engines solve 0,00 %, can be rastered ×0,5 to ×2,0 **at no cost** — 14 cells to zero `d4`, that PaddleOCR solves 19 %, ×1,4 costs 17 points. **The dpi roof is not a property of the resolution: it is the remaining margin to the engine.**

### 2.4 The decisive experiment: pixels themselves, different page

If the dpi were the unit, two documents with **the same bit map** and different density declared would have to behave equal to the same number of dpi. The test was built: the JPEG embedded in the `corpus/pdf/escaneado_d4.pdf` (100 545 B, 1 294×1 716) and repackaged in three PDFs with `magick … -units PixelsPerInch -density {100,200,400}`, which is **the same order of the generator of the corpus**. Result:
three documents with the same content and pages 931,68 / 465,84 / 232,92 st, i mean **100, 200 and 400 native dpi**.

**MEASURED**, n=9, GPU, 24 cells. ordered by **width in pixels**, which is the candidate variable:

| px wide | document | native dpi | used dpi | factor | PaddleOCR | RapidOCR v6 small + R6 |
|---:|---|---:|---:|---:|---:|---:|
| **647** | `d4_pg100` | 100 | 50 | ×0,50 | **19,13** | **30,70** |
| **647** | `d4_pg200` | 200 | 100 | ×0,50 | **19,13** | **30,70** |
| **647** | `d4_pg400` | 400 | 200 | ×0,50 | **19,13** | **30,70** |
| **1 294** | `d4_pg100` | 100 | 100 | ×1,00 | **19,63** | **18,62** |
| **1 294** | `d4_pg200` | 200 | 200 | ×1,00 | **19,63** | **18,62** |
| **1 294** | `d4_pg400` | 400 | 400 | ×1,00 | **19,63** | **18,62** |
| **1 812** | `d4_pg100` | 100 | 140 | ×1,40 | **36,24** | **31,21** |
| **1 812** | `d4_pg200` | 200 | 280 | ×1,40 | **36,24** | **31,21** |
| **1 812** | `d4_pg400` | 400 | 560 | ×1,40 | **36,24** | **31,21** |
| **2 588** | `d4_pg100` | 100 | 200 | ×2,00 | **36,24** | **25,34** |
| **2 588** | `d4_pg200` | 200 | 400 | ×2,00 | **36,24** | **25,34** |
| **2 588** | `d4_pg400` | 400 | 800 | ×2,00 | **36,24** | **25,34** |

**With all the letters, and they are 24 cells:**

- **The same number of PÍXELES, the three geometries match the hundredth.** No “they seem to be»: 19,13 = 19,13 = 19,13; 30,70 = 30,70 = 30,70. Twelve exact couples.
- **The same dpi number, they don't match at all.** A **200 dpi**: PaddleOCR da
  **19,13 / 19,63 / 36,24** and RapidOCR da **30,70 / 18,62 / 30,70**, according to page size. **17,1 points of difference to the same dpi, with the same document inside.**
- Input files **no** are binaryly identical between geometries (Ghostscript rasterizes each density separately; the `sha256` that the CER matches the hundredth with different-but-equivalent inputs is stronger than if they were the same file.

**The ppps are not a document property that the OCR can use: they are a division between the pixels that are there and the size that the PDF says has the page.** The engine receives a bit map. A rule written in dpi is written in the wrong drive.

### 2.5 How many pixels really reach the detector

Probe in execution, not deducted (`sonda_detector.py`, hooks the inner re-scaling of each motor). **MEASURED**, on the 17 rasterizations `d4`:

| dpi | PNG input | **RapidOCR → network** | **PaddleOCR → network** |
|---:|---|---|---|
| 100 | 647×858 | 736×960 *(increases)* | 640×864 |
| 150 | 970×1 287 | 960×1 280 | 960×1 280 |
| 200 | 1 294×1 716 | 1 280×1 728 | 1 280×1 728 |
| 250 | 1 617×2 145 | **1 504×1 984** | 1 632×2 144 |
| 280 | 1 812×2 402 | **1 504×1 984** | 1 824×2 400 |
| 320 | 2 070×2 746 | **1 504×1 984** | 2 080×2 752 |
| 400 | 2 588×3 432 | **1 504×1 984** | 2 592×3 424 |

- **RapidOCR has a hard top**: `Global.max_side_len: 2000` in
  `rapidocr/config.yaml:10`, applied `rapidocr/main.py:286` via
  `rapidocr/utils/process_img.py:113-114`. With the page `d4` (617,76 pt = 8,58 in), that cap is reached to **233 dpi**: **from there on the array is identical**. The planness of your curve above 250 dpi is an engine harness device, not a motor property. And it also has a **floor**: below 736 px short side (`Det.limit_side_len: 736`, `limit_type: min`) **wide**, that's what happens to 100 dpi.
- **PaddleOCR does not cut**: `limit_side_len=64`, `limit_type='min'`. Go 2 592 px.
  *(Notice: Reading the PaddleX code deducts the opposite —`_TEXT_DET_MAX_LIMIT_MODELS` list the eight detectors with `limit_type='max'`, 960— and **is fake for the route you use `paddleocr` 3.7.0**. The probe detracts from it. It is a more case of “sounding in execution, not deducing».)*

**Operational implications, MEASURED:** rasterize `d4` to 400 dpi for RapidOCR produces a PNG 2 588×3 432 that the engine reduces to 1 504×1 984 before looking at it. The cost of rasterization and loading that file is real; the effect on the result is **null by construction**. The rule R1 not only protects quality: **avoids work that the engine pulls**.

### 2.6 What's wrong with him `clamp(nativos, 100, 200)`

The current rule is `ppp_ocr = clamp(ppp_nativos, 100, 200)`, with ceiling **absolute**.
Three things, measures:

**((a) The roof only acts by going down, and downhill.** With `nativos ≤ 200` the expression returns the natives and the ceiling does nothing. It only intervenes with originals of more than 200 dpi, to which **reduces**. What it costs to reduce is measured: `d4` to ×0,5 (200 → 100 dpi) rise RapidOCR+R6 of **18,62 % to 30,70 %** (**+12,08 points**) and `d3` to ×0,75 up PaddleOCR from **2,53 % to 11,39 %** (**+8,86 points**). The absolute roof of
200 dpi is, in practice, **a rule to degrade the original good**.

**((b) The evidence that motivated him does not touch the rule that replaced him.** `corpus-d4.md` §8 myself `d4` to 280 dpi and concluded that “apply the roof ×1,4 about an original 200 dpi gets worse at the best engine 16,9 points”. However, `clamp(200, 100, 200×1,4) = clamp(200, 100,
280) = **200**`: **la regla relativa nunca pide 280 ppp para ese documento.** Se midió un punto que la fórmula no produce. La conclusión sobre `d4` at 280 dpi is correct — it is reproduced here, 36,24 %— but **it's not evidence against the relative ceiling**. It's a self-prediction of the project that this report corrects.

**((c) The only place where the relative ceiling does act is the floor, and it is measured there.**
`clamp` just go up when `nativos < 100`, and the roof `nativos × 1,4` how much.
The safe up factor is collected by the data: **×1,25 it's safe in 6 of the 8 couples (document, motor) measures and ×1,4 alone 4**. On `d3`, ×1,25 improves to RapidOCR+R6 (3,80 → **2,53**) and ×1,4 it's sinking (**46,84**). An original 80 dpi taken to 100 is ×1,25: **right inside**. One of the 72 taken to 100 is ×1,39: **just outside**.

### 2.7 The fourth answer: the rule is by ENGINE

The three candidates for the order —absolute, relative, or pixel size— **there's the three refuted** by §2.3 and §2.4. There's one fourth left, and that's the one that keeps the data up.

**The same document (`escaneado_d4`), the same evaluator, the same device.
Where the minimum of each engine falls.** *(17 dpi points for those who consume PNG — PaddleOCR, RapidOCR, EasyOCR—; 10 for the two docling, which rasterize themselves from the PDF with `OcrOptions.scale`.)*

| motor / configuration | CER to native dpi | **better CER** | **to what factor** | range of sweep |
|---|---:|---:|---:|---|
| Docling + RapidOCR torch **+R6** | 19,63 | **18,12** | **×0,88** (175 dpi) | 18,1 – 37,9 |
| RapidOCR v6 small **+R6** (ONNX) | **18,62** | **18,62** | **×1,00** (200 dpi) | 18,6 – 31,4 |
| PaddleOCR v6 medium | 19,30 | **13,09** | **×1,25** (250 dpi) | 13,1 – 36,4 |
| RapidOCR v6 small (defect)) | 36,91 | **32,72** | **×1,25** (250 dpi) | 32,7 – 42,8 |
| RapidOCR v5 mobile (defecto) | 41,78 | **40,44** | **×0,50** (100 dpi) | 40,4 – 42,3 *(plain)* |
| Docling + RapidOCR torch (defect)) | 36,91 | **32,89** | **×1,60** (320 dpi) | 32,7 – 54,7 |
| EasyOCR (CRAFT) + latin_g2) | 61,41 | **58,39** | **×1,80** (360 dpi) | 58,4 – 63,3 |

**Seven configurations on the same document, and their optimal distributions ×0,50 and ×1,80.** There is no dpi value, not a factor, that will serve seven.

And it's not just where the best is: **is where the precipice is.** On
`escaneado_d3`, same document and same rasterizations:

| factor on native | PaddleOCR v6 medium | RapidOCR v6 small +R6 |
|---:|---:|---:|
| ×1,00 (100 dpi) | **2,53** | 3,80 |
| ×1,25 (125 dpi) | 5,06 | **2,53** |
| **×1,40 (140 dpi)** | **3,80 — still works** | **46,84 — she falls** |
| ×1,60 (160 dpi) | 75,95 | 75,95 |

**A ×1,4, the same file is safe for one engine and catastrophic for the other.** An orchestrator who chooses the dpi without knowing what engine they're going to consume is throwing a coin 43 points.

**The mechanism is already measured and explains why it had to be like this (§2.5):** each engine carries its own internal wiring, with different constants —RapidOCR
`min 736 / max 2000`, PaddleOCR `min 64 / sin tope`— so **the function of “dpi rasterization” to “pixels that see the network” is different in each motor**. Asking a single dpi constant to serve for everyone is asking you to compensate for three different re-scalates at once.

**Converging external evidence, out of my four engines.** `bench/invocacion-aristas.md` §9 (agent P2, Tesseract 5.5.0 in container, metric accent, n=1) measure over
`escaneado_d2` **32,10 % to its 100 native dpi and 0,00 % to 150 dpi** — I mean, for Tesseract **to show ×1,5 is not tolerable: it is mandatory**, exactly the other way around that for RapidOCR corrected over `d3`, where ×1,4 costs 43 points. And the same report measures that `d4` Tesseract does have the native (51,15 % compared with 82,89 % to 150 dpi): **not even inside a motor there is a single factor**, but the cast between
engines is much greater than the cast within one. **That measure is from another agent, with another harness and n=1; it is quoted as convergent, it has not been reproduced here.**

### 2.8 The proposed rule, and where he lives

```
# R1 revised — the dpi election is the MOTOR ADAPTADOR, not the orchestrator.
#
# What the ORQUESTTOR calculates and passes to the adapter:
ppp_nativos = ancho_imagen_px / (ancho_pagina_pt / 72)    # o None si no hay imagen
#
# What the ADAPTADOR decides, with his k measured:
ppp_ocr = min(max(ppp_nativos, 100), ppp_nativos * 1.25) * k_motor
#
#   k measured over escaneado_d4 (bench/ppp-y-normalizacion.md §2.7):
#     PaddleOCR v6 medium = 1,25
#     RapidOCR v6 small + R6 ......... k = 1,00
#     Docling+RapidOCR torch + R6 .... k = 1,00   (the 0,88 measured in the noise)
#     EasyOCR = 1,00   (flat curve: 58,4-63,3 in 17 points)
#     Tesseract = 1,50   [P2, n=1, PENDIENTE de barrer]
#
#   Soil: upward 100 dpi, NEVER more than x1,25 about the native.
#   Quality fabric: there is no one global. The one of each engine is in its k.
#   COSTE roof: the inner top of the engine, no 200 dpi:
#       RapidOCR : Global.max_side_len = 2000 px long side (config.yaml:10)
#       PaddleOCR: Don't cut (limit_side_len=64, limit_type=min)
#     Rasterization above the engine top is pure cost, zero effect.
```

| | previous rule | proposed rule | support |
|---|---|---|---|
| **where he lives** | orchestrator, global | **motor adapter** | §2.7, 7 optimal between ×0,50 and ×1,80 |
| unit | dpi (absolute)) | **factor on native raster** | §2.4, 24 cells |
| defect | `clamp(nat,100,200)` | `= nativos × k(motor)` | §2.1, §2.3, §2.7 |
| uphill maximum (floor) | ×1,4 | **×1,25** | §2.3, `d3` ×1,4 → 46,84 % |
| descent | up to 200 dpi | **no one for quality** | ×0,5 costs 12,08 points |
| ceiling per cost | 200 dpi | **the engine top** (2 000 px in RapidOCR) | §2.5 |

**And the design consequence, with all the letters:** `clamp(ppp_nativos, 100, 200)` it is today written as **global rule** in `CLAUDE.md` pitfall 8 and in `PLAN-ORQUESTADOR.md` §4.5. **He's in the wrong place.** It is not a constant of the domain: it is a parameter of the engine, of the same range as `Det.mean` or `OcrOptions.scale`. If FileX leaves it in the orchestrator, every new engine that adds in silence the ppps that convinced him
another — which is literally what happens to Tesseract today, to which R1 he assigns to him 100 dpi over `escaneado_d2` and it costs **32,10 points**.

**With a `k` by default 1,00 the rule is still safe**: in the seven measurement configurations, the native is never the worst point of the sweep and in five of seven is less than 1,7 the best points `k` the rest: the 6,2 PaddleOCR points and the 32 points of Tesseract about `d2`.

**What does NOT change:** the floor 100 dpi is still measured (`ocr-ppp-nativos.md` §5: to 75 dpi RapidOCR breaks in d2; here, a 75 dpi over `d3`, PaddleOCR passes from 2,53 to 11,39 % and RapidOCR+R6 of 3,80 to 22,78 %). AND
**`OcrOptions.scale` explicit, always** — with a new and measured tape: its default 3,0 (216 dpi) **it's not always bad**. On `escaneado_d3` with docling **without** correct, the defect gives **58,23 %** compared with the **75,95 %** to rasterize native dpi. It is exactly the same phenomenon: to *that's it* engine, `k > 1`. Fixing it is still mandatory; setting it **to native ppps** was the part that was over.

---

## 3. TASK 2 (B10) — validate standardization correction

### 3.1 The mechanism, with file and line

Documented by `probe_norm.py`, accurately enough to report it upstream.

**What the model declares.** The `inference.yml` which Baidu distributes **next to the weights** (`~/.paddlex/official_models/<modelo>/inference.yml`, block
`PreProcess.transform_ops[].NormalizeImage`):

| detector | `mean` | `std` | ImageNet? |
|---|---|---|---|
| `PP-OCRv3_mobile_det` | `[0.485, 0.456, 0.406]` | `[0.229, 0.224, 0.225]` | **yes** |
| `PP-OCRv4_mobile_det` | same as above | same as above | **yes** |
| `PP-OCRv4_server_det` | same as above | same as above | **yes** |
| `PP-OCRv5_mobile_det` | same as above | same as above | **yes** |
| `PP-OCRv5_server_det` | same as above | same as above | **yes** |
| `PP-OCRv6_tiny_det` | same as above | same as above | **yes** |
| `PP-OCRv6_small_det` | same as above | same as above | **yes** |
| `PP-OCRv6_medium_det` | same as above | same as above | **yes** |

**The eight, from PP-OCRv3 to PP-OCrv6.**

**What RapidOCR applies.** `rapidocr` 3.9.2, `<site-packages>/rapidocr/config.yaml`, section `Det:` — **one block for all versions**, without conditioning
`ocr_version`:

```yaml
141:    limit_side_len: 736
142:    limit_type: min
143:    std: [ 0.5, 0.5, 0.5 ]      # <-- el modelo declara [0.229, 0.224, 0.225]
144:    mean: [ 0.5, 0.5, 0.5 ]     # <-- el modelo declara [0.485, 0.456, 0.406]
146:    thresh: 0.3                 # <-- el modelo declara 0.2
147:    box_thresh: 0.5             # <-- el modelo declara 0.45
148:    max_candidates: 1000        # <-- el modelo declara 3000
149:    unclip_ratio: 1.6           # <-- el modelo declara 1.4
```

**Where you read:** `rapidocr/ch_ppocr_det/main.py:33-34` (`self.mean = cfg.get("mean")`, `self.std = cfg.get("std")`) and `:79` (`return DetPreProcess(limit_side_len, self.limit_type, self.mean, self.std)`).

**Where applicable:** `rapidocr/ch_ppocr_det/utils.py:53-54` and **`:71`**

```python
return (img.astype("float32") * self.scale - self.mean) / self.std
```

With `scale = 1/255`, the standard entry is in `[-1, 1]` uniform for the three channels, when the network trained `[-2,1, +2,6]` with different deviations per channel. **There is no notice, no check and no error.**

**Declared compared with applied, read of the object already built in memory** (file: `TextDetector` live):

| configuration | `mean` in memory | `std` in memory | `thresh` | `box_thresh` | `unclip` | `max_cand` |
|---|---|---|---:|---:|---:|---:|
| v6 small, flaw | `[0.5, 0.5, 0.5]` | `[0.5, 0.5, 0.5]` | 0,3 | 0,5 | 1,6 | 1 000 |
| v5 mobile, flaw | `[0.5, 0.5, 0.5]` | `[0.5, 0.5, 0.5]` | 0,3 | 0,5 | 1,6 | 1 000 |
| v4 mobile, flaw | `[0.5, 0.5, 0.5]` | `[0.5, 0.5, 0.5]` | 0,3 | 0,5 | 1,6 | 1 000 |
| anyone + R6 | `[0.485, 0.456, 0.406]` | `[0.229, 0.224, 0.225]` | 0,2 | 0,45 | 1,4 | 3 000 |

**What you have to report upstream, in a sentence:** *`rapidocr/config.yaml` fixed
`Det.mean` and `Det.std` to 0,5 for all PP-OCR versions, while the eight
`inference.yml` that PaddleOCR distributes with weights declare statistics of ImageNet; the unjustness is applied in `ch_ppocr_det/utils.py:71` and it costs up to 72,15 CER points.*

### 3.2 The A/B, broken down

`corpus-d4.md` §7.4 separated the normalization of the post-process. Here it reproduces on six documents and seven detectors (§3.5). The breakdown on `PP-OCRv6 small`, that is the canonical case — **MEASURED**, CER accents:

| variant | `d3` | `d4` | `d4c` | `tipico` (gold) |
|---|---:|---:|---:|---:|
| defect of RapidOCR | 75,95 | 36,91 | 29,36 | 0,83 |
| **only `mean`/`std` of ImageNet** | **11,39** | 20,13 | 1,01 | 0,83 |
| only post-process of PaddleX | 75,95 | 36,58 | 32,21 | 0,83 |
| **both (R6)** | **3,80** | **18,62** | 1,17 | 0,83 |

**Play exactly `corpus-d4.md`**: normalization only is worth **64,56 points** in d3; post-process only, **0,00**; the two of them together **3,80 %**, the number of PaddleOCR.
The independent reproduction of a foreign result, with another harness and another weight directory, is itself a data.

### 3.3 Validation outside the corpus d4: 15 documents, n=9, GPU

**MEASURED.** Format **CER accents / CER ascii**. The four rows `oro__` are rasterizations **of the gold standard** `bench/salidas-referencia/pdf/` (read, not touched;
only applied to them `-colorspace Gray -alpha remove -flatten` the rest).

| document | v6 small **defect** | v6 small **+R6** | v5 mobile **defect** | v5 mobile **+R6** | PaddleOCR v6 medium |
|---|---:|---:|---:|---:|---:|
| `oro__patologico_escaneado_p1` (gs) | 0,00 / 0,00 | 0,00 / 0,00 | 1,27 / 1,27 | 1,27 / 1,27 | 0,00 / 0,00 |
| `oro__tipico_texto_p1` (gs `-r150` PNG) | 0,83 / 0,00 | 0,83 / 0,00 | 2,50 / 1,67 | **0,83** / 0,00 | 4,17 / 3,33 |
| `oro__tipico_texto_p1jpg` (gs `-r150` JPEG) | 0,83 / 0,00 | 0,83 / 0,00 | 3,33 / 2,50 | **0,83** / 0,00 | 2,50 / 1,67 |
| `oro__trivial_p1` | *note* | *note* | *note* | *note* | *note* |
| `escaneado_d1` (150) | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| `escaneado_d2` (100) | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 | 0,00 / 0,00 |
| `escaneado_d3` (100) | 75,95 / 75,95 | **3,80** / 3,80 | 77,22 / 77,22 | **54,43** / 54,43 | 2,53 / 2,53 |
| `patologico_escaneado` (200) | 0,00 / 0,00 | 0,00 / 0,00 | 1,27 / 1,27 | **0,00** / 0,00 | 0,00 / 0,00 |
| `tipico_texto` (150, own) | 0,83 / 0,00 | 0,83 / 0,00 | 0,83 / 0,00 | 0,83 / 0,00 | 4,17 / 3,33 |
| `escaneado_d4` | 36,91 / 36,24 | **18,62** / 17,62 | 41,78 / 38,59 | **42,62** / 39,43 | 19,30 / 18,46 |
| `escaneado_d4a` | 7,55 / 7,21 | 7,38 / 7,05 | 1,51 / 0,67 | **10,40** / 9,23 | 0,00 / 0,00 |
| `escaneado_d4b` | 0,34 / 0,00 | 0,34 / 0,00 | 2,18 / 0,34 | 2,18 / 0,34 | 0,17 / 0,00 |
| `escaneado_d4c` | 29,36 / 29,36 | **1,17** / 0,34 | 15,60 / 11,91 | **8,05** / 3,36 | 0,67 / 0,00 |
| `escaneado_d4e` | 88,76 / 88,59 | **77,52** / 76,85 | 92,45 / 92,11 | **93,12** / 92,95 | 70,97 / 70,47 |
| `escaneado_d4f` (240) | 23,15 / 22,99 | **7,05** / 6,88 | 6,04 / 2,18 | **14,43** / 10,91 | 0,67 / 0,00 |

> **Note on `oro__trivial_p1`.** The **five** engines return exactly
> `trivial`, that is all the text that you have `corpus/pdf/trivial.pdf`. The 94,94 % that comes out in the `.json` is of **the wrong reference** —the harness assigns to him the "legate" reference of 79 characters for not finding a better candidate—and he says nothing about the engine.
> It is left published as **control null**: five configurations, zero hallucinations, zero correction effect **known limitation of harness**, not a result.

**Balance of `PP-OCRv6 small`, with all the letters — MEASURE 15 documents, n=9:**

| effect R6 | cells | higher magnitude |
|---|---:|---|
| **improvement** | **6** | `d3` **−72,15** (75,95 → 3,80) |
| exact tie | **9** | — |
| **gets worse** | **0** | — |

**Balance of `PP-OCRv5 mobile`, the same experiment:**

| effect R6 | cells | higher magnitude |
|---|---:|---|
| improvement | 5 | `d3` −22,79 |
| tie | 6 | — |
| **gets worse** | **4** | `d4a` **+8,89**, `d4f` **+8,39**, `d4` +0,84, `d4e` +0,67 |

### 3.4 Where Emeritus — was searched, and found

The commission explicitly called for the search for the worst cases. **Three were found, in order of gravity:**

1. **`PP-OCRv4 mobile` on `tipico_texto` of the gold standard: 0,83 % → 43,33 %.**
   **+42,50 points** on a document **clean**, rasterized by Ghostscript to 150 dpi from a PDF with a text layer. It is the exact profile of what a change of 72 points could hide: the correction does not break the difficult cases, **it breaks one easy**. *(§3.5)*
2. **`PP-OCRv6 tiny`: `d3` 43,04 % → 59,49 % (+16,45) and `d4c` 4,19 % → 17,79 % (+13,60).** Two out of six documents, and in the opposite direction `small` and `medium`.
3. **`PP-OCRv5 mobile`: 4 of 15 worse cells** (n=9), up to **+8,89** in `d4a`.
   `corpus-d4.md` §7.4 he pointed out it as a beneficiary (“from 77,22 to 54,43 in d3”, which is reproduced exactly; that figure is true and **it wasn't all the story**.

**And where it never gets worse:** in `escaneado_d1`, `escaneado_d2`, `patologico_escaneado` and the two rasterizations of the gold standard of the pathological, **the seven configurations give the same number with and without correction**. Correction doesn't touch what already works; risk is concentrated on old models.

### 3.5 Is it PP-OCRv6, or everyone? — the screening of 7 detectors × 4 variants

**MEASURED**, n=1 per cell (**it's a cribe**, with the same criterion as `corpus-d4.md` §3; couples that matter were then validated with n=9 in §3.3). CER accents, 28 settings × 6 documents = **168 cells**, one process.

| detector · variant | `oro tipico` | `d2` | `d3` | `d4` | `d4c` | `patológico` |
|---|---:|---:|---:|---:|---:|---:|
| v6 medium · defect | 4,17 | 0,00 | 3,80 | 22,82 | 14,09 | 0,00 |
| v6 medium · **R6** | 1,67 | 0,00 | 2,53 | **23,15** | 9,56 | 0,00 |
| v6 medium · solo norm | 4,17 | 0,00 | 3,80 | 23,66 | 15,77 | 0,00 |
| v6 medium · solo post | 4,17 | 0,00 | 2,53 | 22,65 | **0,84** | 0,00 |
| v6 small · defect | 0,83 | 0,00 | 75,95 | 36,91 | 29,36 | 0,00 |
| v6 small · **R6** | 0,83 | 0,00 | **3,80** | **18,62** | **1,17** | 0,00 |
| v6 small · solo norm | 0,83 | 0,00 | 11,39 | 20,13 | 1,01 | 0,00 |
| v6 small · solo post | 0,83 | 0,00 | 75,95 | 36,58 | 32,21 | 0,00 |
| v6 tiny · defect | 2,50 | 0,00 | 43,04 | 39,60 | 4,19 | 0,00 |
| v6 tiny · **R6** | 1,67 | 0,00 | **59,49** | 35,74 | **17,79** | 0,00 |
| v6 tiny · only norm | 1,67 | 0,00 | 64,56 | 34,73 | 5,03 | 0,00 |
| v6 tiny · solo post | 2,50 | 0,00 | 37,97 | 40,44 | 3,36 | 0,00 |
| v5 mobile · defect | 2,50 | 0,00 | 77,22 | 41,78 | 15,60 | 1,27 |
| v5 mobile · **R6** | 0,83 | 0,00 | 54,43 | **42,62** | 8,05 | 0,00 |
| v5 mobile · solo norm | 0,83 | 0,00 | 51,90 | 42,28 | 8,89 | 0,00 |
| v5 mobile · solo post | 2,50 | 0,00 | 77,22 | 49,66 | 8,89 | 1,27 |
| v5 server · defect | 4,17 | 1,27 | 21,52 | 43,12 | 21,98 | 0,00 |
| v5 server · **R6** | 3,33 | 1,27 | 16,46 | 41,28 | **22,65** | 0,00 |
| v5 server · only norm | 3,33 | 1,27 | 21,52 | 43,29 | 31,38 | 1,27 |
| v5 server · solo post | 4,17 | 1,27 | 22,78 | 42,11 | 26,34 | 1,27 |
| v4 mobile · defect | **0,83** | 1,27 | 58,23 | 44,30 | 18,79 | 1,27 |
| v4 mobile · **R6** | **43,33** | **2,53** | **75,95** | **45,64** | 18,62 | 1,27 |
| v4 mobile · solo norm | 0,83 | 1,27 | 54,43 | **59,90** | 11,07 | 1,27 |
| v4 mobile · solo post | 0,83 | 0,00 | 43,04 | 44,46 | 11,41 | 1,27 |
| v4 server · defect | 6,67 | 0,00 | 44,30 | 40,27 | 17,95 | 7,59 |
| v4 server · **R6** | **7,50** | **1,27** | 36,71 | 40,27 | **22,65** | 1,27 |
| v4 server · only norm | 6,67 | 0,00 | 35,44 | 40,60 | 18,79 | 1,27 |
| v4 server · solo post | 5,00 | 1,27 | 39,24 | 40,60 | 18,96 | **11,39** |

**Delta R6 compared with the defect** (positive = **worse**):

| detector | `oro tipico` | `d2` | `d3` | `d4` | `d4c` | `patológico` | **balance** |
|---|---:|---:|---:|---:|---:|---:|---|
| v6 medium | −2,50 | 0,00 | −1,27 | **+0,33** | −4,53 | 0,00 | 3 best · 1 worse |
| **v6 small** | 0,00 | 0,00 | **−72,15** | **−18,29** | **−28,19** | 0,00 | **3 best · 0 worse** |
| v6 tiny | −0,83 | 0,00 | **+16,45** | −3,86 | **+13,60** | 0,00 | 2 best · **2 worse** |
| v5 mobile | −1,67 | 0,00 | −22,79 | **+0,84** | −7,55 | −1,27 | 4 best · 1 worse |
| v5 server | −0,84 | 0,00 | −5,06 | −1,84 | **+0,67** | 0,00 | 3 best · 1 worse |
| **v4 mobile** | **+42,50** | **+1,26** | **+17,72** | **+1,34** | −0,17 | 0,00 | 1 best · **4 worse** |
| v4 server | **+0,83** | **+1,27** | −7,59 | 0,00 | **+4,70** | −6,32 | 2 best · **3 worse** |

**Total: 18 improvements, 12 empathy, 12 worsenings over 42 cells.**

**What this says, and it's not what you expected:**

1. **Disadjustment is universal; harm is not.** The eight models declare ImageNet and RapidOCR apply 0,5 at eight, but **only `PP-OCRv6 small` he's sinking about it** (75,95 % in d3). The others tolerate the wrong normalization. The obvious hypothesis —"a model trained with ImageNet breaks if you give it 0,5»— **it's fake 7 of the 8**: robustness to normalization of entry varies by checkpoint and cannot be
   predicting configuration file.
2. **That is why “releasing the unjust” is not the same as “improve the engine».** In
   `PP-OCRv4 mobile` configuration *correct according to the manufacturer* gives **worse** result that the incorrect, in 4 of 6 back to the model what your
   `inference.yml` declares **it doesn't guarantee anything**: you have to measure it by checkpoint.
3. **The two halves of R6 they are not separable or monotonous.** On `v6 medium` the
   **post-process only** gives `d4c` = **0,84 %**, better than R6 complete (9,56 %) and that the flaw (14,09 %). On `v6 small`, the post-process only **it's worth nothing** (75,95 %) and normalization alone is worth 64,56 points. **The six-number recipe is the right one for `small` and it's not for `medium`.**

### 3.6 Docling: inherits the defect, and corrects from the outside

**MEASURED**, n=9, GPU, `docling` 2.120.3 + `RapidOCR backend="torch"`, `OcrOptions.scale` explicitly set to the native ppps of each document. The correction is passed by
**`RapidOcrOptions.rapidocr_params`** —the public extension point (`docling/datamodel/pipeline_options.py`, field `rapidocr_params`; applied in
`models/stages/ocr/rapid_ocr_model.py:445-448`, `params.update(user_params)`)—, **without patching the package**:

| document | used dpi | px to the engine | **defect** | **+R6** | delta | ms defect → +R6 |
|---|---:|---|---:|---:|---:|---|
| `patologico_escaneado` | 200 | 1 294×1 792 | 0,00 | 0,00 | 0,00 | 731 → 714 |
| `escaneado_d1` | 150 | 970×1 300 | 0,00 | 0,00 | 0,00 | 450 → 451 |
| `escaneado_d2` | 100 | 647×850 | 0,00 | 0,00 | 0,00 | 371 → 364 |
| `escaneado_d3` | 100 | 647×850 | 75,95 | **5,06** | **−70,89** | 350 → 370 |
| `escaneado_d4` | 200 | 1 294×1 716 | 36,91 | **19,63** | **−17,28** | 709 → 718 |
| `escaneado_d4c` | 200 | 1 294×1 734 | 22,99 | **8,39** | **−14,60** | 716 → 693 |
| `escaneado_d4f` | 240 | 1 552×2 080 | 22,15 | **0,67** | **−21,48** | 800 → 817 |

**7 of 7: four big improvements, three exact draws, zero worsenings.** And the cost in time is **null** (the median moves between −3,2 % and +5,8 %, inside the noise of the batch). The probe confirms that they arrive at the engine **exactly** the pixels expected in the seven rows.

**This reproduces and expands `corpus-d4.md` §7.5 point 2:** docling inherits the defect, and not only is correctable from the outside — **is correctable without cost and without regressions in the entire corpus**.

### 3.7 List for production?

**Not as a general change, yes, he's tied up to `PP-OCRv6 small` and `Docling + RapidOCR`.**

| production criterion | verdict | evidence |
|---|---|---|
| Improvement where you said? | **YES, UNCROID** | d3 75,95 → 3,80 with another harness and another weight directory (§3.2) |
| It is held outside the corpus d4? | **YES for v6 small** | 4 gold standard ration + `d1`/`d2`/`d3`/`patológico`/`tipico`: **0 regressions** (§3.3) |
| There are cases where it gets worse? | **YES, AND STRAIGHTS OUT OF V6 small** | +42,50 points in v4 mobile; +16,45 in v6 tiny; 4/15 cells in v5 mobile (§3.4) |
| It's worth the whole family? | **NO** | 12 of 42 worse cells (§3.5) |
| It's a little hard to apply? | **NO** | docling: 7 rows, delta time inside noise (§3.6) |
| Can be applied without patching packages? | **YES** | `params=` in RapidOCR; `rapidocr_params` in docling (§3.6) |
| There's the documented mechanism for upstream? | **YES** | file, line, declared and applied (§3.1) |

**The way you should enter FileX:**

```python
# R6 revised — NOT a global engine fit: it is a board by CHECKPOINT.
# Measurement: the normalization "correct according to the manufacturer"
# PP-OCRv4 mobile EMPEORA 42,50 points on a clean document.
NORMALIZACION_DETECTOR = {
    # (ocr_version, model_type): parameters, or None to "leave the defect"
    ("PP-OCRv6", "small"):  {                       # 0 regresiones en 15 documentos
        "Det.mean": [0.485, 0.456, 0.406],
        "Det.std":  [0.229, 0.224, 0.225],
        "Det.thresh": 0.2, "Det.box_thresh": 0.45,
        "Det.unclip_ratio": 1.4, "Det.max_candidates": 3000,
    },
    ("PP-OCRv6", "medium"): None,   # 3 mejor / 1 peor: no compensa el riesgo
    ("PP-OCRv6", "tiny"):   None,   # +16,45 en d3, +13,60 en d4c
    ("PP-OCRv5", "mobile"): None,   # 4 de 15 celdas peores
    ("PP-OCRv5", "server"): None,
    ("PP-OCRv4", "mobile"): None,   # +42,50 en tipico_texto del patron oro
    ("PP-OCRv4", "server"): None,
}
```

AND **the general rule that comes out of here**, which is more valuable than the table: *when the engine and model come from different projects, check the preprocessing defax is mandatory — but **correcting it is a hypothesis, not a solution**, and you have to measure it by checkpoint.* The version of `CLAUDE.md` pitfall 17 it stays short in the second half.

---

## 4. B11 — the proposed patch, NOT applied

`bench/scripts/ocr_motor.py` is shared harness and **it's not touched**. The exact patch and its measured justification are left here for implementation as a separate decision.

**What you do today** (`bench/scripts/ocr_motor.py`): fixed `LangRec.CH`, i.e. read Spanish with the Chinese recognizer, and do not fix the normalization of the detector.

**Measured justification of the language part** (`corpus-d4.md` §7.2, reproduced in your table; **I don't measure here**, is PENDING reverification in this harness):

| RapidOCR PP-OCRv5 mobile | d3 | d4c | d4 |
|---|---:|---:|---:|
| `Rec.lang_type = ch` (what FileX uses today) | 77,22 | 15,60 | 41,78 |
| `Rec.lang_type = latin` | 75,95 | **9,56** | **36,24** |

**Measured justification of the normalization part**: §3.3 and §3.5 of this report.
**Eye: the table §3.5 says about `PP-OCRv5 mobile` normalization is NOT recommended** (4 of 15 worse cells). That is, to say,, **the patch B11 should not be “addish R6 to `ocr_motor.py`»**: it must be *change the recognizer to `latin`* **and**
*change the checkpoint to `PP-OCRv6 small`, that is the only one with whom R6 it's safe*.

```diff
--- a/bench/scripts/ocr_motor.py
+++ b/bench/scripts/ocr_motor.py
-    "Det.ocr_version": OCRVersion("PP-OCRv5"),
-    "Rec.ocr_version": OCRVersion("PP-OCRv5"),
-    "Det.model_type":  ModelType("mobile"),
-    "Rec.model_type":  ModelType("mobile"),
-    "Rec.lang_type":   LangRec.CH,
+    # PP-OCRv6 small: unico checkpoint con 0 regresiones al corregir la
+    # normalizacion (bench/ppp-y-normalizacion.md §3.3, 15 documentos, n=9).
+    "Det.ocr_version": OCRVersion("PP-OCRv6"),
+    "Rec.ocr_version": OCRVersion("PP-OCRv6"),
+    "Det.model_type":  ModelType("small"),
+    "Rec.model_type":  ModelType("small"),
+    # En PP-OCRv6 el reconocedor es multilingue y `lang_type` no elige idioma;
+    # el `latin` de la tabla de arriba solo aplica si se vuelve a PP-OCRv5.
+    "Rec.lang_type":   LangRec.CH,
+    # R6 — bench/ppp-y-normalizacion.md §3.1: rapidocr/config.yaml:143-149 aplica
+    # 0,5/0,5/0,5 mientras el inference.yml del propio modelo declara ImageNet.
+    # SOLO para PP-OCRv6 small: sobre PP-OCRv4 mobile esto CUESTA 42,50 puntos.
+    "Det.mean": [0.485, 0.456, 0.406],
+    "Det.std":  [0.229, 0.224, 0.225],
+    "Det.thresh": 0.2,
+    "Det.box_thresh": 0.45,
+    "Det.unclip_ratio": 1.4,
+    "Det.max_candidates": 3000,
```

**What you buy the patch, §3.3** (v5 mobile defect → v6 small + R6):

| document | today (`v5 mobile`, `ch`) | with the patch (`v6 small` + R6) | delta |
|---|---:|---:|---:|
| `patologico_escaneado` | 1,27 | **0,00** | −1,27 |
| `escaneado_d1` | 0,00 | 0,00 | 0,00 |
| `escaneado_d2` | 0,00 | 0,00 | 0,00 |
| `escaneado_d3` | 77,22 | **3,80** | **−73,42** |
| `escaneado_d4` | 41,78 | **18,62** | **−23,16** |
| `escaneado_d4c` | 15,60 | **1,17** | **−14,43** |
| `escaneado_d4f` | 6,04 | **7,05** | +1,01 |
| `tipico_texto` (gold, PNG) | 2,50 | **0,83** | −1,67 |
| `tipico_texto` (gold, JPEG) | 3,33 | **0,83** | −2,50 |
| `escaneado_d4a` | 1,51 | **7,38** | **+5,87** |
| `escaneado_d4b` | 2,18 | 0,34 | −1,84 |

**Balance: 7 best, 2 equal, 2 worse.** The two regressions (`d4a` +5,87 and `d4f` +1,01) they're from the **change of checkpoint**, of R6, and you have to declare them when applying it: it is not a free improvement in all rows.

**And a check that the patch should carry**, because that's what was needed here to know that the correction came: to read from the already built object (`lector.text_det.mean` / `.std`) and compare with the order. **Without that check, “I have put ImageNet” is an intention, not a fact** — it's the same pattern as
`session.get_providers()` compared with `get_device()`.

---

## 5. What failed, with the exact error

1. **The first execution of the B-size was hung 12 minutes without processing an image.** Case identified by PID: another session of Claude, in `D:\Work\research\ASR`, running `t01_vram.py` and occupying **11 754 of 12 288 MiB**. **FileX GPU Lock is project, not machine.** He got aboard, waited for the VRAM to come down and he reinvented **once** (rule of the two attempts): the second one 12,6 compared with
   159,8 and completed. **Real Consequence: The times of the A and B tandas are not usable**; the CERs did, because they went deterministic and with the device fixed.
2. **The probe `det_efectivo` of the first version `ocr_lote_pn.py` back `"?"`** in the four A. Causes: `mean`/`std` in `preprocess_op`, that in
   `rapidocr` 3.9.2 **is `None` until the first call** (`ch_ppocr_det/main.py:35`, is built inside `__call__`). Values live in one's own `TextDetector` (`.mean`, `.std`). **Fixed** and verified in `probe_norm.py` and on the D-stages.
   The figures for the A-shot are not affected: the parameters ordered were recorded in the `modelos.pedido`.
3. **Deducting the PaddleOCR detector re-scaling by reading the code gave the wrong answer.** `paddlex/inference/models/text_detection/predictor.py:28-38` lists
   **eight** detectors in `_TEXT_DET_MAX_LIMIT_MODELS`, what would imply
   `limit_type='max'`, 960 px. **The probe says `limit_side_len=64, limit_type='min'`** for the route you use `paddleocr` 3.7.0. It is kept written because it is exactly the error that the rule "sounding in execution, not deducing" exists to avoid.
4. **`oro__trivial_p1` against a reference that is not in its.** The harness deduces the reference of the file name and `trivial.pdf` it doesn't fit in on either of us 94,94 % in the five columns §3.3 instead of inventing a new reference.
5. **`SOURCE_DATE_EPOCH` still unplayable ImageMagick PDF** (all three
   `d4_pg*.pdf` derivatives confirm it: JPEG itself inside, `sha256` (different) It was already documented in `MANIFIESTO-d4.md` §3; here it is only reconfirmed.

---

## 6. Rules of the order, completed

| rule | status |
|---|---|
| Write only in `bench/ppp-y-normalizacion.md` and `bench/salidas-ppp-norm/` | **Met.** Teachers, `analysis/`, `bench/scripts/`, `bench/salidas-corpus-d4/`, `bench/salidas-referencia/` and reports of other agents, without touching |
| No editing `bench/scripts/verificador.py` (take him P3) | **Met.** Not open for writing |
| No editing `ocr_eval.py`, `ocr_motor.py`, `gen_corpus_ocr.sh` | **Met.** The patch of B11 remains **proposed, unimplemented** (§4) |
| Use `ocr_eval_d4.py` and say what was used | **Met.** Copy byte a byte in `salidas-ppp-norm/ocr_eval_d4.py`; wrapping `ocr_eval_pn.py` that **it matters**. Declared in §1.1 |
| Report the two readings, with and without accents | **Met.** All CER tables carry `acentos / ascii` |
| GPU Lock on all the tandas | **Met.** `gpu_acquire`/`gpu_release` in the **five** GPU (A · B+C · D · F · E), six acquisitions with reinvent. **Free Lock at the end, verified.** **And documented that it's not enough**: §1.3 |
| Do not install `.venv-ai` nor `.venv-paddle` | **Met.** Nothing installed. RapidOCR weights went to `bench/salidas-ppp-norm/modelos/` via `Global.model_root_dir`; from PaddleX to `~/.paddlex/`. Both **outside the venv** |
| Verify `torch.cuda.is_available()` when it's over | **Met.** `.venv-ai`: `torch 2.6.0+cu124`, `cuda True`, `NVIDIA GeForce RTX 3060`, `onnxruntime 1.22.0`, `docling 2.120.3`. `.venv-paddle`: `paddle 3.2.0` with CUDA, 1 device, `paddleocr 3.7.0`. And `.venv-ai\...
apidocr\models\` retains its 10 files with **date of 19 August** |
| Mediums of n≥9 | **Met** to any measure of regression (tandas A, B, C, D2, D3, F). El **crib** of §3.5 it's n=1 and is declared as a maid, with the same criterion as `corpus-d4.md` §3 |
| The **two** noise witnesses | **Fulfied, and the second caught a batch that the first declared clean** (§1.2) |
| Fix the device in all regression | **Met.** **GPU (`cuda`, `gpu:0`) in the six tandas.** The two instrumentation probes run on CPU and do not produce CER |
| Explicit timeouts | **Met.** `timeout` explicit in the **25** engine invocations (3 600–5 400 (s) and in the 3 no process was left hanging |
| Two attempts at trouble | **Met.** §5 point 1 |
| Watch the VRAM and measure the peak | **Met.** §7 |
| Delete the big images, let `MANIFIESTO.md` | **Met.** See `bench/salidas-ppp-norm/MANIFIESTO.md` |

---

## 7. VRAM: the dpi roof is also a memory roof

**MEASURED**, past with sampling (100 (ms), n=3, on **the complete sweep of 17 rasterizations `escaneado_d4`** — i.e., the peak includes the point of 400 dpi (2 588×3 432 px). Noise witnesses of this batch: drift 0,97–1,08, level 0,93–1,26.
**Clean tank.**

| engine | base MiB | **miB** | **own cost MiB** | revented? |
|---|---:|---:|---:|---|
| **EasyOCR** | 2 007 | **12 037 of 12 288** | **+10 030** | no, for **251 MiB** |
| **PaddleOCR v6 medium** | 1 946 | **11 942 of 12 288** | **+9 996** | no, for **346 MiB** |
| RapidOCR v6 small + R6 (ONNX) | 991 | 4 439 | **+3 448** | no |

**Three readings, and one is a production notice:**

1. **PaddleOCR is as expensive as EasyOCR when the resolution is up.**
   `ocr-ppp-nativos.md` §7.2 he left it in +2 708 MiB to native dpi and in 12 025 MiB to 600 dpi; here he arrives **11 942 MiB with 400 dpi and one page**. The mental image of "EasyOCR is the expensive" is correct to native ppps and **as soon as it gets overshowed**.
2. **The two expensive engines ended up less than 350 MiB to exhaust the card, without making any mistakes.** With the desktop session occuping ~2 GB permanently, a document just larger — or a second work in parallel — throws them away §1.3 proves that second job **can come from outside the project**.
3. **Corrected RapidOCR costs a third (+3 448 MiB) and its curve is flat above 233 dpi per construction** (§2.5): is the only one of the three with a VRAM roof
   *tied by the engine itself*.

**That's why the dpi rule is not just of quality.** Apply `k(motor)` about the native, instead of lysterizing “in case” to 300 or 400 dpi, it's what he does **predictable** the VRAM budget of the sidecar. It is the same conclusion of `corpus-d4.md` §9.5, now with the other extreme measured: **the cost of not applying it are 10 GB.**

---

## 8. What's left of the PENDING

- **The `k` by motor is measured on UN document.** The seven optimal §2.7 they all come out of here `escaneado_d4`. The conclusion that *there are* a `k` by motor is supported by two more documents (`d3` separates PaddleOCR from RapidOCR+R6 by 43 points to ×1,4, and
  `d2` separates Tesseract from the rest according to P2), but **the specific value of each `k` is an estimate of a point**. Before you wield it in the adapter you have to sweep at least `d3`, `d4c` and `patologico` with the seven configurations. **It is the most valuable slope that opens this report.**
- **Tesseract's dpi curve hasn't been swept**, and it wasn't from this commission, the evidence of P2 it's n=1 and in two opposite directions (`d2` requests ×1,5, `d4` requests ×1,0).
  Match with the slope 6 of `bench/invocacion-aristas.md` §11.
- **The floor 100 dpi has not been measured with an original that needs it.** The whole corpus is between 100 and 240 native dpi; there is no document below 100 about the one to test the climb ×1,25 proposed comes out of the upload in documents that do not need it. **PENDING: a `escaneado_d5` of 60-80 native dpi.**
- **The entire dpi curve is measured on single-page geometry documents** (465,84 pt width, except the three derivatives §2.4 and `tipico_texto`). That the effect is pixels and not dpi is closed; that the pixel threshold depends on the **font size in pixels** is the hypothesis that the breakdown by block suggests and that **it's not isolated**: the same page would be required with a single letter body per document.
- **`escaneado_d3` it doesn't have a refinement between ×1,25 and ×1,4.** There's the RapidOCR cliff+R6 (2,53 → 46,84) and there are only two points. It is the same defect that this commission came to correct in `d4`, other document.
- **Number of B11 on `Rec.lang_type = latin` not reverified** in this harness:
  date of appointment `corpus-d4.md` §7.2. In PP-OCRv6 the variable does not exist, so it only matters if you decide to stay in PP-OCrv5.
- **The GPU lock has to be machine, not repository.** §1.3.
- **Pixel probe only covers RapidOCR and PaddleOCR.** EasyOCR and docling are not instrumented; for docling the inlet size probe is available, not the internal re-scaling probe.
- **`magick -deskew 40%` on the family d4** remains unmeasured (venue of
  `corpus-d4.md` §11 and it wasn't on this charge).

---

## Files

Everything in **`bench/salidas-ppp-norm/`**, with `MANIFIESTO.md`:

| file | description |
|---|---|
| `ocr_eval_d4.py`, `d4_texto.py` | **copies byte a byte** of `bench/salidas-corpus-d4/`. They don't change: they matter |
| `ocr_eval_pn.py` | wrapping 70 lines: imports the previous one and adds the reference `tipico` and the reference deduction by name |
| `preparar_pn.py` | rastered to dpi lists, with pixel width and factor on native |
| `ocr_lote_pn.py` | PaddleOCR / RapidOCR / EasyOCR bank, with R6, counting of boxes and **the two noise witnesses** |
| `docling_lote_pn.py` | docling with `scale` explicit, dpi list and R6 by `rapidocr_params` |
| `survey_norm.py` | screening 7 detectors × 4 variants in one process (§3.5) |
| `probe_norm.py` | **as compared to the application**, with file and line (§3.1) |
| `sonda_detector.py` | pixels that really reach the network, by link of the internal re-scalation (§2.5) |
| `tablas_pn.py` → `tablas.md` | all tables, including those that didn't fit here |
| `run_a_barrido.sh`, `run_b_docs.sh`, `run_d_b10.sh`, `run_e_easy_docling.sh`, `run_f_resto.sh` | the six tandas, with his `gpu_acquire`/`gpu_release` |
| `json/`, `texto/`, `logs/` | results, OCR outputs and complete records |
