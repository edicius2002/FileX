# Engine-specific scale factors across four documents

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/k-por-motor.md)

> **⚠ COMPARABILITY STEPS — added the 23/08 by `bench/phys-multimotor.md` §6.** Figures **Tesseract** of **§2.1, §3, §4.1, §4.3, §5, §6.1 (rows `magick`) and §6.2** — all the Tesseract axis were measured on rasters `magick -density N`
> **without `-units PixelsPerInch`**, I mean with him `pHYs` to `unidad=0`. Tesseract then
> **the resolution was invented** and with it changes her machetation analysis: about `escaneado_d4` with `psm 3` that's good **33,22 points** (84,56 % without declaring against 51,34 % declaring the true one), and even **47,15** in the whole.
>
> **The INSIDE comparisons of this report are maintained** —all their cells share header, just like the criterion of `CLAUDE.md` §3 for the milliseconds—. **What is NOT worth is crossing them with PaddleOCR, RapidOCR or EasyOCR**, that they are **immune to `pHYs`** (0,00 points, 18 of 18 rows): would compare a bad engine with three well fed.
>
> **A `k` or a `--psm` from here it is not transferred without declaring the three: `(psm, k, pHYs)`.**

**Task B13 (M1).** `bench/ppp-y-normalizacion.md` §8 he left it written as *«the most valuable slope that opens this report»*: the dpi rule that is in today's
`CLAUDE.md` pitfall 8 and in `PLAN-ORQUESTADOR.md` §5 use a `k` **per engine**, and **the seven values of that `k` all come out of one document**, `escaneado_d4`. Before wiring it in the adapter of each engine, at least one should sweep `escaneado_d3`,
`escaneado_d4c` and `patologico_escaneado` with the seven configurations.

**Machine:** RTX 3060 12 288 MiB (driver) 572.61, CUDA 12.8), 12 yarns, Windows 10, Python 3.11.9. **Date:** 2026-08-22, 08:05–10:05.
**Test harness:** `bench/lib/harness.sh`, exclusive lock in the **seven** GPU acquisitions (A · B · D · E · C · G · H). The three Tesseract (F, I and probe) are CPU and do not take it.
**Outputs:** `bench/salidas-k-motor/` (+ `MANIFIESTO.md`).
**Device set in all regression: GPU (`cuda`, `gpu:0`)** except Tesseract,
**he doesn't have GPU** and goes in declared CPU. **396 cells, median n=9, the 396 determinists** (`det=si`: the text is identical in the nine repetitions).
**Assessor: `bench/salidas-corpus-d4/ocr_eval_d4.py`, copied byte a byte** to
`bench/salidas-k-motor/ocr_eval_d4.py`, with the wrapping `ocr_eval_km.py` (copy
`ocr_eval_pn.py` of P1). **`bench/scripts/ocr_eval.py` it's not touched**, and not used: it is blind to the tilds. All number goes in the two readings, `acentos / ascii`.

---

## 0. Verdict, first

The question of the order was one. This is the answer, with all the letters:

> **MEASURED — THE `k` optimal is a property of the PAR (motor, document), not the engine.** Distributing the variance `log2(k*)` among its three sources on the 27 discrimination against couples: **the engine explains 23,2 %, the document 0,1 % and the motor interaction × document the 76,7 %.** Interaction is just what the current rule assumes that it does not exist **nine** configurations, the optimal
> **it doesn't match the four documents, not once**: set the engine down the dispersion of the optimal **×3,46 to ×2,07** (geometric mean ranges), but
> **don't close it**. *(§2)*

And the second half, which is the one that decides what is done with the rule:

> **MEASURED — but that does not undermine the rule, it changes the foundation.** What's refuted is not *«there is a `k` per engine»*, is *«the `k` of `d4` is the `k` of the engine»*:
> **the `k` optimal `escaneado_d4` he's the best `k` on the four documents only on 3 of the 9 settings.** Instead, one `k` **adjusted on the four documents** leave a regret **0,34 to 2,81 CER points in the 9 of 9**.
> **The difference between a rule that works and one that doesn't, is not the engine: it's how many documents were used to fix the number.** *(§4)*

The nine results, in order to change:

1. **MEASURED, and it is the main result — interaction dominates.** Variance
   `log2(k*)`: engine **23,2 %**, document **0,1 %**, interaction **76,7 %**. *(§2.2)*
2. **MEASURED — the optimal does not match any of the nine configurations.** Not even in the two that FileX would send to production: PaddleOCR v6 medium falls into
   **×1,00** on `d3` and `d4c` and in **×1,25** on `d4`; RapidOCR v6 small + R6 falls **×1,25**, **×0,75** and **×1,00** on the same three. *(§2.1)*
3. **MEASURED — THE `k` of `d4` he's the best `k` fixed only on 3 of 9.** Survival in PaddleOCR (×1,25), RapidOCR v6 small + R6 (×1,00) and Docling+R6 (×0,875). Verdict at the other six. *(§4.1)*
4. **MEASURED, and is a direct correction to a current rule line.**
   `ppp-y-normalizacion.md` §2.8 round the ×0,88 of Docling+R6 to **×1,00** «'Cause it's in the noise». **It's not. That rounding costs 3,30 average and 7,72 points `escaneado_d4c`** (0,67 % → 8,39 %). *(§4.2)*
5. **MEASURED, and it is the worst case of all — the `k = 1,50` Tesseract is the worst possible value of eleven of the sweep.** With `--psm 11` his half-repent is of **176,31 points** compared with **2,51** the best `k` fixed (×0,75); with
   `--psm 3`, **4,99** compared with **0,34** (×0,875). The number came from **P2, n=1, other document (`escaneado_d2`) and another rasterizer**. *(§4.3)*
6. **MEASURED — and the `--psm` Tesseract weighs MORE than any `k`.** On the
   **pixels themselves** of `escaneado_d4`, `--psm 3` gives **84,56 %** and `--psm 11` gives
   **41,78 %**: **42,78 points by a parameter that neither the rule nor the inventory mention**, compared with the ~19 points that move the entire sweep of `k`. *(§6.1)*
7. **MEASURED, and close the slope 7 of `bench/invocacion-aristas.md` §11.** The asymmetry between *«the external Tesseract returns 0 bytes en `d3`»* and *«the Tesseract embedded in Ghostscript hallucinates 165,8 %»* **has a sufficient cause of measurement: the page segmentation mode.** About the same PNG `d3`, `--psm 3` and `--psm 4` back **0 bytes** and `--psm 6` and `--psm 11` back **113,92 % and 188,61 %** of
   CER. Silence and hallucination are **the same engine with different `--psm`**. *(§6.1)*
8. **MEASURED, and it is a method warning for the whole project — the STERIZER is a hidden variable that is worth 33 points.** On `escaneado_d4` to 200 dpi, with
   **exactly the same geometry (1 294×1 716) and the same depth (8 bits, gray scale)**, Tesseract da **84,56 %** from ImageMagick and **51,34 %** from Ghostscript 51,34 % **reproduces the 51,15 % of P2 with 0,19 difference points**: the disagreement between my column and yours **it wasn't the engine, it was the rasterizer**. And about `d3` and `d4c` the two rasterizers give **figures
   identical**: the effect is also of the pair. *(§6.2)*
9. **MEASURED — the PaddleOCR and EasyOCR VRAM assignor does not return a single MiB.** A folio of 4,40 Mpx left PaddleOCR nailed to the **11 498 MiB** and EasyOCR in **11 327**, and **the next nine and four twenty-four readings gave the same number to the MiB**, blocking even images of 1,4 Mpx. **Restarting the process resolves the issue, waiting does not.** *(§6.3)*

And the control that makes comparable all the above:

> **MEASURED — THE 72 cells of `escaneado_d4` that P1 published 72, exact to the hundredth**, another day, another batch, seven other configurations rebuilt from zero and **without the `Global.model_root_dir` that he used P1** (`repro_p1.py`,
> `json/repro_p1.json`). Absolute numbers of different tandas are not comparable
> **in time**; in **CER, with the device fixed and `det=si`, yes, they are**, and this proves cell to cell.

---

## 1. How it was measured

### 1.1 The design, and why the grid is FACTORES

`ppp-y-normalizacion.md` §2.4 it's been measured **ppps are not the unit**: the same JPEG packaged in pages 100/200/400 dpi da CER 19,13 / 19,63 / 36,24 % **to the same dpi** and it matches **to the hundredth to the same pixels** in 24 that's why the sweep is done in **factors on native raster**, which is the unity in which the `k`, and the dpi and pixels are also recorded.

| | |
|---|---|
| documents | `escaneado_d3` (100 native dpi), `escaneado_d4c` (200), `patologico_escaneado` (200), **`escaneado_d4` (200, the anchor)** |
| factors | ×0,50 ×0,625 ×0,75 ×0,875 **×1,00** ×1,125 ×1,25 ×1,40 ×1,50 ×1,60 ×1,80 — **11** |
| settings | the **seven** of `ppp-y-normalizacion.md` §2.7 + **two of Tesseract** (`--psm 3` and `--psm 11`) |
| cells | **396**, median of **n=9**, **396 determinists** |

**`escaneado_d4` it was again measured whole** instead of quoting P1, so that the four columns come out of the same batch and the contrast does not depend on comparing between tandas.
The price is 44 cells of more; the return is the control of reproduction of §1.4.

**Nothing was over-sampled by mistake** (`CLAUDE.md` pitfall 6): native ppps are read from the embedded image of each PDF with `pypdfium2` and the factor applies to them.
`escaneado_d3` has **100** native dpi and its ×1,00 are **100 dpi**, no 200.

### 1.2 Arnes: copied, and what changed them

| original (intact) | cop used here | what changes |
|---|---|---|
| `bench/scripts/ocr_eval.py` | — **unused** | he's blind to the tilds |
| `bench/salidas-corpus-d4/ocr_eval_d4.py` | `salidas-k-motor/ocr_eval_d4.py` (**copy byte a byte**) | **is the file that produced the figures `d4` and of P1, and therefore the only one comparable to them** |
| `bench/salidas-corpus-d4/d4_texto.py` | idem, copy byte a byte | unique source of truth of the text |
| `bench/salidas-ppp-norm/ocr_eval_pn.py` | `ocr_eval_km.py` (copy byte a byte) | wrapping that matters the previous |
| `bench/salidas-ppp-norm/preparar_pn.py` | `preparar_km.py` | grilled grill **factors**, Mpx and **side tope in pixels** |
| `bench/salidas-ppp-norm/ocr_lote_pn.py` | `ocr_lote_km.py` | **witness with a tope** + **VRAM guard** |
| `bench/salidas-ppp-norm/docling_lote_pn.py` | `docling_lote_km.py` | mode + mode `f<factores>` |
| — | `tess_lote_km.py` | new: Tesseract native, CPU |

**What is the evaluator, with all the letters: `bench/salidas-corpus-d4/ocr_eval_d4.py`, copied without a single change** (`sha256` in the `MANIFIESTO.md`). Is the **first** of the two accented copies that existed and the only one whose figures are comparable to those of
`corpus-d4.md` and `ppp-y-normalizacion.md`. The other (`bench/salidas-verificador-gs/ocr_eval_tildes.py`) **not used**.

The two harness changes are in `parche_km.py`, that applies them on copies and leaves them written:

1. **Processing witness with TOPE from 20 s.** `CLAUDE.md` §3: *«a witness who can lay down the measurement is not a witness»*. The one P1 five `ffprobe` with
   `timeout=60` each, that is to say until **300 s by invocation** — that's exactly what happened to him P3 (×94,6). The one here carries a total budget 20 s, return the top and mark `testigo_topado`. **It didn't get out of here once.**
2. **VRAM Guard by image**, a cell consultation and not for repetition.
   He shot, and what he discovered is in §6.3.

### 1.3 The two noise witnesses

Each batch records both, at first and at the end: monohilo loop (**drift inside** of the batch) and median of five `ffprobe -version` (**level** machine loading, standby calibration of the project 26,65 ms).

| batch | configuration | drift (monoilo) | level (processing) | verdict |
|---|---|---:|---:|---|
| A | PaddleOCR v6 medium | 1,07 | ×1,26 | idle |
| A | RapidOCR v6 small + R6 | 0,96 | **×2,02** | **dudosa** |
| A | RapidOCR v6 small def. | 0,96 | ×1,37 | idle |
| A | RapidOCR v5 mobile def. | 1,07 | ×1,19 | idle |
| B+H | EasyOCR | 1,24 | ×1,21 | idle |
| C | Docling defect | 1,28 | **×2,40** | **dudosa** |
| C | Docling + R6 | 0,89 | ×1,26 | idle |
| F | Tesseract `--psm 3` | 0,91 | ×1,31 | idle |
| I | Tesseract `--psm 11` | 0,79 | ×1,13 | idle |

**Two tandas are dubious by the trial witness (×2,02 and ×2,40) with the monohile saying 0,96 and 1,28.** It's the same pattern that they've already documented `verificador-ghostscript.md` §4 and `ppp-y-normalizacion.md` §1.2, reproduced here without seeking: **the monohile does not see multi-core containment.** There are three more agents writing code in this repository right now, and that's CPU load.

**Consequences, separated and honest:** the **CERs are not affected** —determinists came out in the 396 cells and the device is fixed; a loaded machine changes time, not the result of a convolution—and **the times of the A and C tandas are not used for any conclusion of this report.** There was no need for any of them here:
**the object of measure is the CER**.

All the tandas are labeled `SUCIA` by the criteria of use of harness GPU (such as 36 to the 50 % with the active remote session **structural**, as he says
`CLAUDE.md` §3.

**And the lock:** free at the start and at the end, checked. Before the first round the PIDs looked at (`CLAUDE.md` §1): **2 728 Base mib, all of them desktop** —
`explorer.exe`, Steam, Epic, iCUE, NVIDIA Overlay—, **none `python.exe` of another project**. This time there was no meeting of others.

### 1.4 The control of reproduction: 72 of 72

`repro_p1.py` compare my cells `escaneado_d4` with which P1 published
`ppp-y-normalizacion.md` §2.1 and §2.1b, for seven configurations:

| configuration | cells checked | identical |
|---|---:|---:|
| PaddleOCR v6 medium | 11 | **11** |
| RapidOCR v5 mobile (defecto) | 11 | **11** |
| RapidOCR v6 small (defect)) | 11 | **11** |
| RapidOCR v6 small + R6 | 11 | **11** |
| Docling+RapidOCR torch (defect)) | 9 | **9** |
| Docling+RapidOCR torch + R6 | 9 | **9** |
| EasyOCR | 10 | **10** |
| **total** | **72** | **72** |

**Zero differences, to the hundredth.** And with a difference of environment that reinforces control: P1 put the weights of RapidOCR in `bench/salidas-ppp-norm/modelos/` via
`Global.model_root_dir`; that directory **there is no longer** and here were used the ones in `.venv-ai/Lib/site-packages/rapidocr/models/` (date of 19 August), which are the same as the one he used `corpus-d4.md`. **Nothing was installed in any venv**; RapidOCR registered `File exists and is valid` for the four models and none downloaded.

---

## 2. The answer: the `k` it's the pair

### 2.1 Where the optimal configuration falls in each document

**MEASURED**, n=9. Between parentheses, the best CER accents of that sweep.
**‡** = the optimal is not informative because the engine does not read the document (better CER ≥ 50 %: choose the minimum between 74,68 and 75,95 it's a choice of noise).
**†** = flat curve or on the ground (≥5 factors tied).

| configuration | `d3` | `d4c` | `patológico` | `d4` | match? |
|---|---|---|---|---|---|
| PaddleOCR v6 medium | **×1,00** (2,53) | **×1,00** (0,67) | all of you (0,00)† | **×1,25** (13,09) | **NO** |
| RapidOCR v6 small + R6 | **×1,25** (2,53) | ×0,75/×1,125/×1,50 (0,84) | all of you (0,00)† | **×1,00** (18,62) | **NO** |
| RapidOCR v6 small (defect)) | ×1,80 (49,37) | ×1,25 (24,33) | all of you (0,00)† | ×1,25 (32,72) | **NO** |
| RapidOCR v5 mobile (defecto) | ×1,40 (74,68)‡ | ×1,50 (6,21) | ×1,125/×1,25 (0,00) | ×0,50 (40,44) | **NO** |
| EasyOCR (CRAFT) + latin_g2) | ×0,875 (49,37) | ×1,00 (15,10) | all of you (0,00)† | ×1,80 (58,39)‡ | **NO** |
| Docling+RapidOCR torch (defect)) | ×1,80 (40,51) | ×0,50 (18,62) | all of you (0,00)† | ×1,125/×1,50/×1,80 (32,72) | **NO** |
| Docling+RapidOCR torch + R6 | ×0,50/×0,625 (1,27) | ×0,75 (0,50) | all of you (0,00)† | ×0,875 (18,12) | **NO** |
| Tesseract 5.5.0 `--psm 3` | all of you (100,00)‡† | ×1,40 (1,68) | all of you (0,00)† | ×0,875 (72,48)‡ | **NO** |
| Tesseract 5.5.0 `--psm 11` | ×0,75 (68,35)‡ | ×1,60 (2,18) | all of you (0,00)† | ×1,00 (41,78) | **NO** |

**Zero nine.** And it's not an artifact of the broken configurations: **the two that FileX would send to production also don't match.** PaddleOCR asks ×1,00 in two documents and ×1,25 in the third; RapidOCR+R6 requests ×1,25, ×0,75 and ×1,00 in three separate documents.

**Optimal dispersion, by axis** (excluded `patológico`, non-discrimination):

| shaft | observed ranges | **geometric average** |
|---|---|---:|
| **fixing the engine**, between documents | ×1,25 to ×3,60 | **×2,07** |
| **by setting the document**, between motors | ×3,20 to ×3,60 | **×3,46** |

**Fixing the engine reduces the dispersion ×3,46 to ×2,07. Don't close it.** There's a factor left 2 of indetermination within the same engine, which is exactly what the current rule gives by non-existent.

### 2.2 The number that answers the question

Distributing the variance `log2(k*)` of the **27 discrimination against couples** (9 settings × 3 between the effect of the engine (medium per row), the effect of the document (meaning by column) and the residue:

| source | sum of squares | **% of the variance** |
|---|---:|---:|
| **engine** | 1,969 | **23,2 %** |
| **document** | 0,010 | **0,1 %** |
| **interaction (motor × document)** | 6,517 | **76,7 %** |
| total | 8,496 | 100 % |

**Three readings, and all three matter:**

1. **Interaction dominates: 76,7 %.** The `k` optimal **it is not the engine or the document: it is the pair.** And interaction is precisely the term that
   `ppp_ocr = nativos × k(motor)` is it null.
2. **The engine explains 23,2 %, that's not zero.** *«There is a `k` per engine»* **remains in standing as a weak claim**: fixing the engine explains almost a quarter of the variance and lowers the scatter by half. What can’t be determined by the value.
3. **The document, on its own, explains the 0,1 %.** This refutes the comfortable replacement hypothesis: *«difficult documents ask for more pixels»*. **There is no
   `k` also by document.** There is no breakdown of a factor.

### 2.3 Why I had to go out like this—the mechanism, already measured

It is not a surprising result as soon as you get together with what is already measured.
`ppp-y-normalizacion.md` §2.3 left written that *«dpi roof is not a property of the resolution: it is the remaining margin to the engine»*, and §2.5 sounded that each engine carries its own wiring internal re-scaling (RapidOCR) `min 736 / max 2000`; PaddleOCR
`min 64 / sin tope`). **The two things at once produce exactly an interaction:** the internal re-scaling is from the **engine**, and the margin is **pair**. A `k` is the product of both of us.

It is seen in tables without statistical need. `patologico_escaneado` gives **0,00 % in the 11 cells of eight of nine configurations**: where the engine has margin, the `k` **does not exist** —any value of ×0,50 to ×1,80 it does the same thing
`escaneado_d3`, where RapidOCR+R6 it's right on the edge, the same engine goes by
**2,53 % to ×1,25** to **46,84 % to ×1,40** and **75,95 % to ×1,60**. **The `k` it only has value where the pair is near to fail, and that's where the document sends.**

---

## 3. The sweep, in the four columns that matter

The nine full tables are in `bench/salidas-k-motor/tablas.md` §1. Here, the two configurations that FileX would send to production and the one that is most quoted, in CER accents.

**PaddleOCR v6 medium** (`c` = rennuffs returned by the detector)

| factor | `d3` (3 linens) | `d4c` (12) | `patológico` (3) | `d4` (12) |
|---:|---:|---:|---:|---:|
| ×0,50 | 10,13 · c3 | 0,84 · c12 | **0,00** | 19,13 · c12 |
| ×0,625 | 10,13 · c3 | 1,17 · c12 | **0,00** | **16,95** · c12 |
| ×0,75 | 11,39 · c3 | 1,34 · c12 | **0,00** | 17,11 · c12 |
| ×0,875 | 3,80 · c3 | 0,84 · c12 | **0,00** | 21,64 · c13 |
| **×1,00** | **2,53** · c3 | **0,67** · c12 | **0,00** | 19,30 · c12 |
| ×1,125 | 7,59 · c3 | 1,01 · c12 | **0,00** | 20,97 · c12 |
| **×1,25** | 5,06 · c3 | 0,84 · c12 | **0,00** | **13,09** · c12 |
| ×1,40 | 3,80 · c3 | 1,17 · c12 | **0,00** | **36,24** · c8 |
| ×1,50 | 31,65 · c2 | 0,84 · c12 | **0,00** | 25,17 · c11 |
| ×1,60 | **75,95** · c1 | 1,01 · c12 | **0,00** | 36,24 · c8 |
| ×1,80 | 75,95 · c1 | 1,01 · c12 | **0,00** | 36,41 · c8 |

**RapidOCR v6 small + R6**

| factor | `d3` | `d4c` | `patológico` | `d4` |
|---:|---:|---:|---:|---:|
| ×0,50 | 35,44 · c3 | 10,07 · c11 | **0,00** | 30,70 · c9 |
| ×0,625 | 13,92 · c3 | 10,57 · c11 | **0,00** | 26,68 · c11 |
| ×0,75 | 22,78 · c3 | **0,84** · c12 | **0,00** | 18,96 · c11 |
| ×0,875 | 11,39 · c3 | 1,01 · c12 | **0,00** | 21,31 · c12 |
| **×1,00** | 3,80 · c3 | 1,17 · c12 | **0,00** | **18,62** · c12 |
| ×1,125 | **40,51** · c2 | **0,84** · c12 | **0,00** | 23,32 · c11 |
| ×1,25 | **2,53** · c3 | 1,01 · c12 | **0,00** | 24,50 · c10 |
| ×1,40 | **46,84** · c3 | 9,56 · c11 | **0,00** | 28,86 · c10 |
| ×1,50 | 35,44 · c2 | **0,84** · c12 | **0,00** | 30,20 · c9 |
| ×1,60 | 75,95 · c1 | 9,23 · c11 | **0,00** | 23,83 · c12 |
| ×1,80 | 45,57 · c2 | 9,56 · c11 | **0,00** | 29,19 · c10 |

**Tesseract 5.5.0 (`--psm 3`, the defect, and `--psm 11`)** — the only new column of the project, and the one that was most quoted with less evidence.

| factor | `d3` psm3 | `d3` psm11 | `d4c` psm3 | `d4c` psm11 | `d4` psm3 | `d4` psm11 |
|---:|---:|---:|---:|---:|---:|---:|
| ×0,50 | 100,00 | 73,42 | 23,99 | 15,60 | 79,03 | 47,48 |
| ×0,625 | 100,00 | 69,62 | 4,53 | 8,39 | 85,40 | 56,38 |
| ×0,75 | 100,00 | **68,35** | 3,36 | 4,36 | 87,25 | 49,66 |
| ×0,875 | 100,00 | 93,67 | 3,02 | 3,86 | **72,48** | 46,48 |
| ×1,00 | 100,00 | 188,61 | 1,85 | 2,68 | 84,56 | **41,78** |
| ×1,125 | 100,00 | 303,80 | 2,35 | 3,02 | 89,09 | 49,33 |
| ×1,25 | 100,00 | 210,13 | 2,18 | 5,03 | 85,57 | 45,30 |
| ×1,40 | 100,00 | 541,77 | **1,68** | 7,72 | 89,26 | 47,82 |
| **×1,50** | 100,00 | **756,96** | 2,35 | 8,72 | **91,78** | 51,85 |
| ×1,60 | 100,00 | 882,28 | 3,02 | **2,18** | 86,58 | 47,82 |
| ×1,80 | 100,00 | 1 194,94 | 2,85 | 5,54 | 88,93 | 56,88 |

**And you have to say what you see:** the figures of more than 100 % **they're not a board error**. They're hallucinations `--psm 11` on a `d3` overseased, Tesseract returns **more wrong characters than characters have the reference**, up to
**1 194,94 %** to ×1,80. **The curve of `k` of Tesseract `d3` it doesn't have an optimal one: it has a ramp to hallucination**, and the `k = 1,50` cabling today is halfway down the ramp.

---

## 4. What's hard to make mistakes for `k`

The optimal table can be read twisted: that two optimal ones do not match does not say how much the mistake is. The measure that says it is the **repentance**:

```
regret(motor, k) = media_documentos[ CER(motor, doc, k) - min_f CER(motor, doc, f) ]
```

That is, **how many CER points are lost by using a `k` fixed instead of closing the best `k` of each document**.

### 4.1 The central commission board

**MEASURED**, n=9, four documents. `k*` of `d4` it's what he measured P1 (the argmin on
`escaneado_d4`); `k` of the rule is what `ppp-y-normalizacion.md` §2.8 and `CLAUDE.md` pitfall 8 **really wired**, that's not always the same.

| configuration | best `k` fixed | regrets | regret max | `k*` of `d4` | his regret | `k` of the rule | his regret | regret ×1,00 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PaddleOCR v6 medium | **×1,25** | **0,67** | 2,53 | ×1,25 | **0,67** ✅ | ×1,25 | **0,67** ✅ | 1,55 |
| RapidOCR v6 small + R6 | **×1,00** | **0,40** | 1,27 | ×1,00 | **0,40** ✅ | ×1,00 | **0,40** ✅ | 0,40 |
| Docling+RapidOCR torch + R6 | **×0,875** | **0,36** | 1,26 | ×0,875 | **0,36** ✅ | ×1,00 | **3,30** ❌ | 3,30 |
| Tesseract `--psm 3` | **×0,875** | **0,34** | 1,34 | ×1,50 | **4,99** ❌ | ×1,50 | **4,99** ❌ | 3,06 |
| RapidOCR v5 mobile (defecto) | **×1,50** | **0,93** | 1,27 | ×0,50 | **3,40** ❌ | — | — | 3,63 |
| Docling+RapidOCR torch (defect)) | **×1,80** | **1,17** | 4,70 | ×1,60 | **3,46** ❌ | — | — | 11,00 |
| EasyOCR | **×1,00** | **2,02** | 5,06 | ×1,80 | **3,18** ❌ | ×1,00 | **2,02** ✅ | 2,02 |
| Tesseract `--psm 11` | **×0,75** | **2,51** | 7,88 | ×1,50 | **176,31** ❌ | ×1,50 | **176,31** ❌ | 30,19 |
| RapidOCR v6 small (defect)) | **×1,80** | **2,81** | 7,05 | ×1,25 | **6,65** ❌ | — | — | 8,95 |

**Four conclusions, in order of consequences:**

1. **The `k` of `d4` he's the best `k` fixed 3 of 9.** PaddleOCR, RapidOCR v6 small + R6 and Docling+R6 survive; the other six are not. **The current rule is in one third of the cases that it covers itself.**
2. **But a `k` fixed on the four documents works on the 9 of 9**, with regrets of **0,34 to 2,81 points**. Excluding `patológico`, which provides 0,00 to everything, the rank goes up to **0,45 – 3,75** — still small.
3. **Therefore: the refuted is not the form of the rule, is the quality of the adjustment.**
   `ppp_ocr = nativos × k(motor)` **remains a reasonable operational approach**; what is not defendable is to fix `k` with a document. **And the same P1 he wrote it as a slope: this is the report that gives him reason.**
4. **And there's a warning hidden in the last column.** `k = 1,00` for all engines — that is to say, **not having a rule**— gives repentance from 0,40 to 30,19. **For PaddleOCR and RapidOCR+R6 the rule buys 0,88 and 0,00 points**; for Docling by default purchase **9,83** and for Tesseract `--psm 11`, **27,68**. **The `k` is irrelevant in the engines that already work and decisive in which it is not** — which is
   exactly what you predict §2.3.

### 4.2 The specific correction to a line of the current rule

`ppp-y-normalizacion.md` §2.8 writes, in the code block that defines the rule:

```
#     Docling+RapidOCR torch + R6 .... k = 1,00   (the 0,88 measured in the noise)
```

**MEASURED: Not inside the noise.**

| document | `k = 0,875` (measured results) | `k = 1,00` (the wiring) | cost of rounding |
|---|---:|---:|---:|
| `escaneado_d3` | 2,53 | 5,06 | **+2,53** |
| `escaneado_d4c` | **0,67** | **8,39** | **+7,72** |
| `patologico_escaneado` | 0,00 | 0,00 | 0,00 |
| `escaneado_d4` | 18,12 | 19,63 | +1,51 |
| **average** | | | **+3,30** |

**Rounding ×0,875 to ×1,00 multiply 12,5 the CER `escaneado_d4c`.** It is not a difference of noise: it is the difference between reading the document and not reading it.

### 4.3 Tesseract: the `k` the worst supported of the project was also the worst value

`CLAUDE.md` pitfall 8 says **«×1,50 Tesseract (n=1, P2)»**. That's him ×1,50 comes out
`bench/invocacion-aristas.md` §9: **a point, about `escaneado_d2`, with Tesseract in container and rasterization with Ghostscript**. Barrido on four documents and eleven factors:

| `--psm` | best `k` fixed | his regret | `k = 1,50` | his regret | where it hurts |
|---|---:|---:|---:|---:|---|
| `3` (defect) | **×0,875** | **0,34** | ×1,50 | **4,99** | `d4`: 72,48 → **91,78** (+19,30) |
| `11` | **×0,75** | **2,51** | ×1,50 | **176,31** | `d3`: 68,35 → **756,96** (+688,61) |

**With `--psm 11`, ×1,50 is literally the worst of eleven sweeping factors.** And with `--psm 3` it's also among the worst.

**Mandatory matrix, and not minor:** my Tesseract is the **native to Windows** (`C:\Program Files\Tesseract-OCR`, v5.5.0.20241111, leptonica 1.85.0) with language data `C:\Program Files\PDFgear\tessdata`, and **rasterizo with ImageMagick**; P2 used the one of a Debian container `tesseract-ocr-spa` and **rastered with Ghostscript**.
§6.2 I mean, that second difference is worth **33 points** in `d4`. **Even so, the result is sustained**: comparison `k` is **I'm in my batch**, with the same binary, the same language data and the same images in the 44 cells.

---

## 5. The proposed rule, and where he lives

**What does NOT change** (and it's best to say first, because it's most of the):

- **The unit remains a FACTOR on the native raster, never a dpi number.** None of this sweep touches that conclusion; on the contrary, it uses it.
- **The election continues to live in the ENGINE ADAPTER, not in the orchestrator.** The engine explains 23,2 % the orchestrator does not explain anything that the adapter cannot see.
- **The floor 100 dpi and the cost ceiling for the internal engine top** they're still the way he left them P1. This commission didn't measure them.

**What changes:**

```
# R1 revised B13 — the dpi election remains the ADAPTADOR OF THE MOTOR.
#
# What the ORQUESTTOR calculates and passes to the adapter:
ppp_nativos = ancho_imagen_px / (ancho_pagina_pt / 72)    # o None si no hay imagen
#
# What the ADAPTADOR decides:
ppp_ocr = min(max(ppp_nativos, 100), ppp_nativos * 1.25) * k_motor
#
#   k AJUSTADO ON ANY DOCUMENTS (bench/k-por-motor.md §4.1), with its
#   half-declared repentance `k` It is NOT the optimist of any document:
#   the four documents are the least wrong
#   escaneado_d3, escaneado_d4c, patologico_escaneado and escaneado_d4.
K_MOTOR = {
    "paddleocr_v6_medium":   (1.25,  0.67),   # antes 1,25 — SIN CAMBIO
    "rapidocr_v6_small_R6":  (1.00,  0.40),   # antes 1,00 — SIN CAMBIO
    "docling_rapidocr_R6":   (0.875, 0.36),   # before 1,00 — CAMBIA: rounding
                                              #   coast 7,72 points in d4c
    "easyocr":               (1.00,  2.02),   # antes 1,00 — SIN CAMBIO
                                              #   (the x1,80 of the argmin of d4 is PEOR)
    "tesseract_psm3":        (0.875, 0.34),   # antes 1,50 — CAMBIA, y mucho
    "tesseract_psm11":       (0.75,  2.51),   # antes 1,50 — CAMBIA, y mucho
}
#
#   RULE NEW, and it's the one that comes out of this order:
#   a `k` measured on A document is NOT wired. Log2(k) variance*) is
#   76,7 % of INTERACCION motor x document: the optimisation of a document does not predict
#   one of another `k` new demands >= 4 documents, and is published with your
#   average and maximal repentance, not with the CER of the document where it is measured.
#
#   And the `k` It is NOT the dominant parameter of an adapter. In Tesseract, the `--psm`
#   move 42,78 points on the same pixels and the RASTERIZER moves 33,22:
#   both weigh more than the whole sweep of `k` (19,30). A fixed adapter
#   `k` and leave `--psm` and random rasterizer is optimizing the small.
```

| | current rule (P1) | proposed rule | support |
|---|---|---|---|
| shape | `nativos × k(motor)` | **equal** | §2.2: the engine explains 23,2 %, no |
| where he lives | motor adapter | **equal** | same as above |
| how it looks `k` | **argmin about 1 document** | **minimum repentance ≥4** | §4.1: the argmin `d4` right in 3 of 9 |
| what is published with `k` | the CER `d4` | **the average and maximum repentance** | §4.1 |
| `k` of Docling+R6 | 1,00 | **0,875** | §4.2: +7,72 points `d4c` |
| `k` of Tesseract | 1,50 (n=1) | **0,875 (`psm 3`) / 0,75 (`psm 11`)** | §4.3: ×1,50 it's the worst of eleven |
| what the adapter fixes in addition to `k` | — | **`--psm` and the rasterizer, explicit** | §6.1, §6.2 |

**And the phrase that summarizes the change of foundation:** *the `k` is not a constant of the engine that is discovered by measuring a document; it is a commitment to a population of documents, and it must be published with the error that it makes, just like any other adjustment.*

---

## 6. Three collateral findings worth more than the `k`

### 6.1 The `--psm` of Tesseract weighs more than the `k`, and explains an open asymmetry

**MEASURED** (`sonda_tess.py`, n=1, CPU, diagnosis **the same PNG**, a dpi native:

| document | rasterizer | `--psm 3` | `--psm 4` | `--psm 6` | `--psm 11` |
|---|---|---:|---:|---:|---:|
| `escaneado_d4` | magick | 84,56 (107 B) | 84,73 | 55,70 | **41,78** |
| `escaneado_d4` | Ghostscript | **51,34** (359 B) | 62,08 | 55,70 | **40,60** |
| `escaneado_d3` | magick | **100,00 (0 B)** | **100,00 (0 B)** | **113,92** | **188,61** |
| `escaneado_d3` | Ghostscript | **100,00 (0 B)** | **100,00 (0 B)** | **113,92** | **183,54** |
| `escaneado_d4c` | magick | 1,85 | 1,85 | 6,54 | 2,68 |
| `escaneado_d4c` | Ghostscript | 1,85 | 1,85 | 6,54 | 2,68 |

**Two things, and the second closes a foreign slope:**

1. **On `d4`, `--psm` move 42,78 points** (84,56 → 41,78) **with the same pixels**. The entire sweep of `k` on that same document moves **19,30** (91,78 → 72,48). **The small parameter was tuning.**
2. **`bench/invocacion-aristas.md` §11 pending 7 ask why the external Tesseract returns 0 bytes en `d3` while the infestscript's haunted hallucinates (165,8 %, `verificador-ghostscript.md`).** Here it is **a sufficient cause, measure**: on the same file, `--psm 3`/`4` give **0 bytes** and `--psm 6`/`11` give
   **113,92 % and 188,61 %**. **Silence and hallucination are the same engine with different page segmentation mode.** It's not test Ghostscript uses `psm 6` —that's it **PENDING**—, but it ceases to be a mystery: the parameter that produces the two behaviors is identified and is one.

**And the design consequence:** `--psm` **it can't stay to the defect**. It's the same argument that `OcrOptions.scale` (`ppp-y-normalizacion.md` §2.8): *a parameter no one chose is not a defense*. With the measured tape that is already known: **`--psm 11` it's better `d4` and catastrophic in `d3`** — I mean,, **it's also the pair**.

### 6.2 Rasterizer is a hidden variable that is worth 33 points

Misma board `escaneado_d4` to 200 dpi, with **`magick identify` back
`1294x1716 8 Grayscale` for the two files**:

| rasterizer | `--psm 3` | bytes returned |
|---|---:|---:|
| ImageMagick (`-colorspace Gray -alpha remove -flatten`) | **84,56 %** | 107 |
| Ghostscript (`-sDEVICE=pnggray -r200`) | **51,34 %** | 359 |

**33,22 points of difference with the same geometry, the same depth and the same color space.** And the 51,34 % **reproduces the 51,15 % that P2 published** with 0,19 points of difference — that is to say, **the disagreement between my column of Tesseract and the P2 it wasn't the engine: it was the rasterizer**, and is explained.

**But the effect is also of the pair**: on `escaneado_d3` and `escaneado_d4c` the two rasterizers give **identical figures in the four `--psm`**. **Eight identical cells and four with 33 difference points.**

**Consequence:** the rasterizer **is part of the contract of the OCR adapter**, it's not a detail of implementation `k` measured with a rasterizer **it's not transferable** to an adapter using another. **This invalidates transfer of any `k` between reports without declaring the rasterizer** — including ×1,50 from Tesseract, which came from a measure with Ghostscript.

### 6.3 The VRAM assignor does not return anything, and a large folio poisons the lot

The VRAM guard that was added to the harness (§1.2) fired, and what you recorded is a production notice:

| engine | where it was planned | subsequent readings | locked cells |
|---|---:|---|---:|
| PaddleOCR v6 medium | **11 498 MiB** behind a folio 4,40 Mpx (×1,40) | **9 readings, readings 9 with the same number to the MiB** | 9 |
| EasyOCR | **11 327 MiB** behind a folio 1,77 Mpx (×0,875) | **24 readings, readings 24 with the same number to the MiB** | 24 |

**Not a single MiB returned 24 samples distributed over minutes.** Among the blocked cells were images of **1,4 Mpx**, 15 times.

**The measured solution: restart the process.** The D, E and H tandas repeated the 33 cells **with a process per factor** and they went out **all without one omission** and with the VRAM back ~2 800 MiB between processes.

**Rule that came out of here, and was not in the plan:** **the OCR sidecar cannot be a long life process that receives documents of arbitrary size.** Or processes in ascending order of size, or budgeted the VRAM by lot, or **recycle the process**. With the desktop base of this machine (2 728–2 924 MiB), **a folio of 4,4 Mpx leaves the process unsuitable for everything that comes behind**. It's the operating complement of the
notice `ppp-y-normalizacion.md` §7 (*«they're done unless 350 MiB to exhaust the card, without making any mistakes»*): **it's not just that it's almost upside down, it's not recovering**.

---

## 7. What failed, with the exact error

1. **VRAM's guard blocked 33 cells of 396** (9 of PaddleOCR, 24 of EasyOCR).
   Correct error: `OMITIDO por VRAM: 11498 > 11300 MiB` and `11327 > 11300`. **It wasn't a harness failure, but a finding** (§6.3). **It was reinvented once** with a process per factor and the top 11 900 —the margin P1 measured without error—and **they got in 33**. Rule of the two attempts: consumed one.
2. **I fell into the pitfall 19 of `CLAUDE.md`** («the shell heredocs eat the backslashes” `python - <<'PY'` I was patching `tablas_km.py` converted `\n` in real line steps and left the file with
   `SyntaxError: unterminated string literal (detected at line 345)`. Fixed editing the file directly. **The pitfall is written and still stands: the notice should also say "do not generate Python CODE with heredocs", not only JSON.**
3. **`patologico_escaneado` is not good to characterize the `k`, and it was one of the three documents that requested the commission.** Gives **0,00 % in the eleven cells of eight of the nine configurations**: 88 cells to zero. As a null control is useful — it states that where the engine has margin `k` it doesn't exist—but it doesn't **does not contribute a bit to the value of `k`**, and it was to be excluded from it §2.2 and of §5 of `tablas.md` for the stockings
   don't get diluted. **Choosing Measuring Documents `k` demands that they be in the degradation zone.**
4. **`escaneado_d3` and `patologico_escaneado` quantize to 1,27 points by character** (reference «legated», 79 characters; `CLAUDE.md` pitfall 9). `escaneado_d4` and
   `escaneado_d4c` quantize to **0,17** (596 characters). **In `d3` you can't distinguish the fine optimal between the empathed values**; the big steps (2,53 → 46,84 → 75,95) they are real. It is declared in each table and in `tablas.md` §4.
5. **The times of the A and C tandas are not usable** (witness of process to ×2,02 and ×2,40 with the monohile saying "no derivative"). They are not used: the object of measure is the CER, which was deterministic in the 396 cells.
6. **The VRAM was not measured with sampling.** The nine tandas were with
   `SIN_MUESTREO=1` because the sampler inflates the medians 30-60 %; the peaks reported in §6.3 it's the guards, not the ones with a sampling 100 ms. **Absolute peaks per engine are still the ones of `ppp-y-normalizacion.md` §7.**

---

## 8. Rules of the order, completed

| rule | status |
|---|---|
| Write **only** in `bench/k-por-motor.md` and `bench/salidas-k-motor/**` | **Met.** Nor `filex/`, nor `bench/scripts/verificador.py`, no `.md` teacher, or directories of other agents |
| Don't do it `git add` nor `git commit` | **Met.** Nothing versioned |
| Shared, copied and unmodified harnesses | **Met.** `mcp_probe_bin.py` and `mcp_probe.py` and open; `ocr_eval.py`, `ocr_motor.py` and everything `bench/salidas-corpus-d4/` and `bench/salidas-ppp-norm/`, intact |
| `bench/salidas-referencia/referencia.json` read only | **Met.** No open |
| Say **what a accentuated evaluator** is used | **Met.** `bench/salidas-corpus-d4/ocr_eval_d4.py`, copy byte a byte, `sha256` in the `MANIFIESTO.md`. §1.2 |
| Report the two readings, with and without accents | **Met.** `tablas.md` §1 take the 396 cells in `acentos / ascii` |
| **Fix the device** | **Met.** GPU (`cuda`, `gpu:0`) in the seven neuronal configurations, declared; Tesseract is CPU and has no other |
| GPU Lock on all batch using the card | **Met.** Seven acquisitions (A · B · D · E · C · G · H), **lock free at the end, verified**. The three of Tesseract are CPU and **no** they take it, not to block others |
| Look at the PIDs before blaming the harness | **Met.** §1.3: 2 728 Base mib, all on desk, no `python.exe` amateur |
| **The two witnesses**, and with **take the witness** | **Met.** Top of the 20 implemented in `parche_km.py` and in `tess_lote_km.py`; `testigo_topado=false` in the nine tandas. **And the process guy caught two sodas again that the monohile declared clean** |
| Mediums of n≥9 | **Met** in the 396 cells. The only measure of n=1 is the **diagnostic probe** of §6.1-6.2, declared as probe |
| Don't overshow | **Met.** native dpi read from PDF with `pypdfium2`; `d3` sweep from **50 dpi**, not since 100 |
| Also inform in pixels | **Met.** `tablas.md` §0: the 44 pixel and Mpx ration |
| VRAM top | **Met.** `TOPE_LADO_PX=3400` to rasterize and `VRAM_TOPE` per cell. **He shot, and that was the find §6.3** |
| Sondear in execution, not deducting | **Met.** The behaviour of the assignor and the `--psm` **measured**; none of the code was deducted |
| Tell about what checkpoints are applied R6 | **Met.** **`PP-OCRv6 small`, and just there** (ONNX in RapidOCR, `torch` in docling via `rapidocr_params`). The two "defect" columns are control |
| Do not install on the venv | **Met.** Nothing installed. `RapidOCR` registered `File exists and is valid` for the four models. `torch 2.6.0+cu124`, `torch.cuda.is_available() = True`, verified in the head of each EasyOCR tande |
| Explicit timeouts | **Met.** `timeout 3600`–`5400` in the **27** engine invocations, `timeout=600` in every call to `tesseract`, `magick` and `gs`, `stdin=DEVNULL` no process was left hanging |
| Two attempts at trouble | **Met.** §7 points 1 and 2 |
| Delete the binaries, let `MANIFIESTO.md` | **Met.** 78,7 MB deleted; `sha256`, size and exact order of the 44 rasterizations in Peru `bench/salidas-k-motor/MANIFIESTO.md` |

---

## 9. What's left of the PENDING

- **The `k` remains adjusted to FOUR documents, and one of them does not discriminate.** In practice they are **three**. It's four times more evidence than there was, and it's still little for a production constant. **What this report sets is not the definitive value of `k`: is the method to fix it and the requirement of ≥4 documents.**
- **The four documents share page geometry** (465,84 wide st) **and three of the four come out of the same synthetic generator.** `patologico_escaneado` is the only one who doesn't, and it's just the one who doesn'T discriminate. **B12 (realistic degradation) remains the slope that would further expand this measure.**
- **`escaneado_d3` still unrefined ×1,25 and ×1,40** (B16). Here is confirmed the cliff of RapidOCR+R6 (2,53 → 46,84) and **adds a new one, from PaddleOCR between ×1,40 and ×1,60** (3,80 → 75,95), which also has no intermediate points.
- **The curve of Tesseract is sweeping (B14 closed to the essentials), but with UN rasterizer and DOS `--psm`.** §6.2 measures the rasterizer is worth 33 points: **the table `k` de Tesseract would have to remake it with Ghostscript** to be comparable to the container path, which is the one FileX would use.
- **The other eight `--psm` of Tesseract have not been swept**, and what the Tesseract is embedded in Ghostscript is not probe — which would completely close the slope 7 of `invocacion-aristas.md`.
- **The effect of the rasterizer is only measured with Tesseract.** If applicable 33 points there, you have to check if anything is worth in PaddleOCR and RapidOCR, **and the entire corpus of this project is rastered with ImageMagick.**
- **The recycling of the process of the sidecar (§6.3) is not measured at cost.** How much it costs to restart PaddleOCR (cold charge) compared with what it saves in VRAM is a decision of architecture without number.
- **`k` from EasyOCR and the two "defect" configurations of RapidOCR are published but not recommended**: they're engines that FileX wouldn't send.
- **The floor 100 dpi is still untested with an original that needs it** (B15).

---

## 10. Files

Everything in **`bench/salidas-k-motor/`**, with `MANIFIESTO.md`:

| file | description |
|---|---|
| `ocr_eval_d4.py`, `d4_texto.py` | **copies byte a byte** of `bench/salidas-corpus-d4/`. They matter, they don't change |
| `ocr_eval_km.py` | copy byte a byte `ocr_eval_pn.py` (P1): adds the reference `tipico` and deduction by name |
| `preparar_km.py` | rasterized by **factors**, with pixels, Mpx and side top |
| `parche_km.py` | the **three** changes applied to the copies of the arns P1, written and justified |
| `ocr_lote_km.py`, `docling_lote_km.py` | the patched harnesses (test with top + VRAM guard) |
| `tess_lote_km.py` | Native Tesseract, CPU, with white language list (`CLAUDE.md` pitfall 18) |
| `sonda_tess.py` | the probe of `--psm` × rasterizer §6.1-6.2 |
| `repro_p1.py` → `json/repro_p1.json` | the control of reproduction: **72 of 72** |
| `tablas_km.py` → `tablas.md` | the nine tables, the optimal, the repentance and the breakdown of variance |
| `manifiesto_km.py` | generates `MANIFIESTO.md` and **erased** the 78,7 MB of rasterizations |
| `geom.py` | native dpi reading of the five PDFs, prior to design |
| `run_a_png.sh` … `run_i_tess_psm.sh` | the **nine** with her `gpu_acquire`/`gpu_release` where to play |
| `json/`, `texto/`, `logs/` | cell results, the literal output of OCR from each cell (397 files: `k1800__patologico_escaneado` was measured twice, in the E and H tandas and the complete record |
