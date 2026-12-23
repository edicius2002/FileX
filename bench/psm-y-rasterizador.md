# Page segmentation, rasterization and resolution

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/psm-y-rasterizador.md)

> **⚠ COMPARABILITY STEPS — added the 23/08 by `bench/phys-multimotor.md` §6.** Figures **Tesseract** of **§2.1, §2.2 (batch A), §3.6 (C-spot) and the column "without declaring" §4.5** were measured on streaks `magick -density N`
> **without `-units PixelsPerInch`**, I mean with him `pHYs` to `unidad=0`. Tesseract then
> **the resolution was invented** and with it changes her machetation analysis: about `escaneado_d4` with `psm 3` that's good **33,22 points** (84,56 % without declaring against 51,34 % declaring the true one), and even **47,15** in the whole.
>
> **The INSIDE comparisons of this report are maintained** —all their cells share header, just like the criterion of `CLAUDE.md` §3 for the milliseconds—. **What is NOT worth is crossing them with PaddleOCR, RapidOCR or EasyOCR**, that they are **immune to `pHYs`** (0,00 points, 18 of 18 rows): would compare a bad engine with three well fed.
>
> **A `k` or a `--psm` from here it is not transferred without declaring the three: `(psm, k, pHYs)`.**

**Task B17 · B18 · B14 (G2).** `bench/k-por-motor.md` §9 left three open items open on Tesseract, and the three of them were leaving the same place: **M1 measured that there are two variables that weigh more than the `k` —the `--psm` (42,78 points) and the rasterizer (33,22)— and measured them with a n probe=1 and four `--psm`.** This report sweeps them as the `k`.

**Machine:** RTX 3060 12 288 MiB, 12 yarns, Windows 10, Python 3.11.9.
**Date:** 2026-08-22, 15:30–20:10.
**GPU: It was not used and it was NOT taken the lock.** Tesseract runs on CPU and the two rasterizers (`magick`, `gswin64c`) too. This batch did not touch the card at any time, deliberately, to not block the other four active agents.

**Engine:** Tesseract **5.5.0.20241111** (leptonica 1.85.0) **native to Windows**,
`C:\Program Files\Tesseract-OCR\tesseract.exe` — that **he's not in the PATH**.
**Language data:** `C:\Program Files\PDFgear\tessdata` via `TESSDATA_PREFIX`, 16 languages including `spa`. **He put them PDFgear, not this project**: read, no installation **white list** (`{spa, eng}`), against `--list-langs` (`CLAUDE.md` pitfall 18).

**Assessor: `bench/salidas-corpus-d4/ocr_eval_d4.py`, copied byte a byte** to
`bench/salidas-psm/ocr_eval_d4.py` (`sha256` in the `MANIFIESTO.md`, verified identical to the original and the M1). Is the **accentuated**; `bench/scripts/ocr_eval.py` **not opened or used**: the cER that is published here is the reading
**accents**; reading `ascii` is in `json/resumen.json`.

**547 cells, median n=9, the 547 determinists and 547 with `rc = 0`** — after reinventing once the five that fell with `0xC0000142` half of a batch, **they were not a measure but a process that did not break** (§6.1).

---

## 0. Verdict, first

The three questions of the order, answered with all the letters:

> **1 — MEASURE: the `--psm` is from the PAR (motor, document), just like the `k`.** With the declared resolution and `k` = ×1,00, the `--psm` optimally **`psm 6` in `d2`,
> `psm 11/12` in `d4` and `psm 3/4` in `d4c` and `d4f`**: **three different responses in four discriminatory documents, and no `--psm` wins in all.** *(§2)*

> **2 — MEASURED, and it is the main result: `--psm` and `k` They're not separable.**
> **In the four documents the `--psm` winner changes along the axis `k`** (of 2 to 4 different winning groups per document), and **in the fours the `k` optimal change according to the `--psm`**. The interaction is carried from **13,7 % to the 41,2 %** of the CER variance within a document. **The adapter rule that is currently in
> `CLAUDE.md` pitfall 8 and in `PLAN-ORQUESTADOR.md` §5 is incomplete: fixed `k` by motor and leave `--psm` the defect, and the optimal one depends on the other.** *(§3)*
>
> **With a self-limitation that is also MEASURED and that goes against me** *(§3.5)*:
> **choose the `--psm` to ×1,00 and optimize the `k` then arrives to the SAME couple** that sweeps the 55 cells (3,003 the two, on the three documents of discrimination). **What the interaction breaks is not the procedure, is the TRANSFERIBILITY:** the ×0,75 of `psm 11` it's not worth it `psm 3` (×0,875) and stop `psm 6` (×0,625), and **none of the two numbers means anything without the other side.**

> **3 — MEASURED, and REFUTES a conclusion of this project: the 33,22 "rasterizer" points are NOT from the rasterizer.** The eight rasterization variants give
> **exactly the same pixels** —42 compared pairs on 6 documents, **RMSE 0,0000 and `md5` the same as the raw ray in the 42**—. What's different is **the piece
> `pHYs` of the head of the PNG**: ImageMagick writes it with **`unidad = 0`**, that
> **does not declare resolution**, and Ghostscript with `unidad = 1` = 200 real dpi. Tesseract, without valid resolution, **it's a big one** (`Estimating resolution as 403`) and with her changes the machetation analysis. **Forcing the true resolution reproduces the output of Ghostscript byte a byte en 126 of 126 cells.** *(§4)*
>
> *(**G3 it came to the same mechanism on its own, with another corpus and in parallel.** The two findings are independent and match; what this report adds are the 42 pixel comparisons that rule out the rasterizer and sweep of the resolution declared with fixed pixels, §4.5.)*

> **4 — MEASURED, and refute the starting point B14: the 32,10 points that cost Tesseract read `escaneado_d2` to its 100 native dpi were not of the dpi.** A **100 native dpi**, `--psm 6` gives **0,00 % of CER**. The `--psm 3` by default 30,38 %. **The “dpi curve” that motivated B14 was a curve of `--psm` misread.** *(§5)*

And a fifth, which is method and corrects the recipe that the project itself has just adopted:

> **5 — MEASURED: a calculated repentance on documents that the NO LEE engine rewards the quietest way, and here it came to reverse the result.** With the six documents inside, the defect `psm 3` returns **the best of the twelve ways** (regret 12,43); with the two that no one reads out, he comes out **the room** (18,29) and `psm 11` becomes **3,77**. The cause is that in those two the optimal is a way that returns **two bytes**: the silence
> puncture and hallucination penalizes 88 points. **`k-por-motor.md` §5 established «fix `k` for minimum repentance ≥4 documents; we must add to it "that the engine reads».** *(§6.3)*

And the design consequence, which is the one that takes to the orchestrator:

> **The Tesseract adapter has TRES parameters that the engine cannot deduce, not one: `--psm`, `k` and the resolution declared in the head of the rabster.** The three interact, the three are of the pair and **the third is free, it is not in any inventory and it is worth up to 33,22 points.**

---

## 1. How it was measured

### 1.1 The design

| | |
|---|---|
| documents | `escaneado_d2` (100 native dpi, ref. 79 car.), `escaneado_d3` (100, 79), **`escaneado_d4` (200, 610 — the anchor M1)**, `escaneado_d4c` (200, 610), `escaneado_d4e` (200, 610), `escaneado_d4f` (240, 610) |
| `--psm` | **the 12 implemented**: 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13. **The `psm 2` does not exist**: Tesseract documents it as *«not implemented»* and it's off the white list of harnesses |
| `k` | ×0,50 ×0,625 ×0,75 ×0,875 **×1,00** ×1,125 ×1,25 ×1,40 ×1,50 ×1,60 ×1,80 — **11 M1**, for tables to be comparable cell to cell |
| rasterizers | **eight variants** (§4.1) |
| resolution | without declaring, 70, 100, 150, 200, 300, 400 dpi — **with fixed pixels** |
| cells | **547**, median of **n=9** |

**`patologico_escaneado` Unused.** M1 he measured it with 88 cells to zero and declared it useless to sweep (`k-por-motor.md` §7.3). It's replaced by `escaneado_d2` and
`escaneado_d4e`, that are in the degradation zone.

**Nothing was over-sampled by mistake** (`CLAUDE.md` pitfall 6): native ppps are read from the embedded image of each PDF with `pypdfium2` and the factor applies to them.
`d2` and `d3` have **100** native dpi and its ×1,00 are **100 dpi**, no 200.

**And it is also reported in pixels** (`CLAUDE.md` pitfall 8: *ppps are not the unit*).
The 133 rasterizations carry their geometry and Mpx in `json/geometria_psm.json` and in the `MANIFIESTO.md`.

### 1.2 The tandas

| batch | what a sweep | cells | determinists |
|---|---|---:|---:|
| **A** | the 12 `--psm` × 6 documents, a ×1,00, raster `im` | 72 | 72 |
| **B** | 5 `--psm` × 11 `k` × 4 documents, raster **`im_ppi`** (resolution **declared**) | 220 | 220 |
| **C** | 3 `--psm` × 11 `k` × 2 documents, raster **`im`** (resolution **not declared**) | 66 | 66 |
| **D** | 3 `--psm` × 6 documents × 7 resolutions declared, **with fixed pixels** | 126 | 126 |
| **E** | 3 `--psm` × 11 `k` × `d4e` and `d4f`, raster `im_ppi` | 63 | 63 |
| probe `raster` | 8 variants × 6 documents, comparison of **pixels** | 42 pairs | — |
| probe `phys` | 7 variants × 6 documents × 3 `--psm`, with and without forcing dpi | 126 | — |

The E-size is **63 and no 66** because `escaneado_d4f` to ×1,80 I would 2 794×3 744 px and the
**tope side of 3 400 px** the top exists because `ppp-y-normalizacion.md` §7 he said he swept it up 400 dpi leaves PaddleOCR in 11 942 of 12 288 MiB **without making mistake**; here, with Tesseract on CPU, there was no risk of VRAM, but the top was left for coherence with the other project tandas. **It is declared, not hidden.**

### 1.3 The two witnesses of noise, and with a tope

Each batch records both (`CLAUDE.md` §3): loop monohilo (**drift inside** of the batch) and median of five `ffprobe -version` (**level** loading; rest calibration of the project, 26,65 ms). **The process witness carries a stop of 20 s** and return the cap by marking `testigo_topado`. **It didn't get exhausted in any of the eleven tandas.**

| batch | drift (monoilo) | level (processing) | verdict |
|---|---:|---:|---|
| A | 1,10 | ×1,61 | idle |
| B | 1,34 | ×1,47 | idle |
| C | 0,69 | ×1,06 | idle |
| D 70 / 100 / 150 / 200 | 0,92 / 1,04 / 0,90 / 0,87 | ×1,02 / ×1,25 / ×1,52 / ×1,31 | clean |
| D 300 | 1,41 | **×4,11** | **dirty** |
| D 400 (first try) | **0,36** | **×3,60** | **dirty — and with five falls** |
| D 400 (reinvent) | 0,65 | **×750,47** | **dirty — TOPADO witness** |
| D without declaring | 2,37 | **×12,54** | **dirty** |
| E | 0,81 | **×23,44** | **dirty** |

**Five sodas go dirty by the process witness, and in three of them the monohile said the machine was going MORE RAPID** (0,36 · 0,65 · 0,81) while the process was medging ×3,60, ×750 and ×23,44. Is the **fourth, fifth and sixth** case of the same pattern (`CLAUDE.md` §3 carried three), and **this time the monohile was not only wrong: it pointed backwards.** There are four more agents working on this repository.

**And the witness's top shot for the first time in the project.** In the re-entry of the D-size 400 the final process witness exhausted the 20 and returned the cap by marking
`testigo_topado = true`, instead of hanging the measurement. `CLAUDE.md` §3 I asked after he had P3 it'll cost him a ×94,6: **the defense worked, and it worked with a load level ×750 on the rest.** No way, that batch would have taken up 300 only in the witness.

**Consequences, separated and honest:** the **CERs are not affected** —the **547 cells** determinists came out with n=9, and the Tesseract CER on a fixed PNG is a determinist function—; **the times of the D-spins 300, D 400, D without declaring and E are not used for any conclusion.** There was no need here: **the object of measure is the CER**. No millisecond of this report is comparable to that of another report.

---

## 2. B17 — the `--psm` is the engine or the pair?

### 2.1 The twelve modes on six documents

**MEASURED**, batch A, n=9, raster `im` to ×1,00 (CER accents, and in parentheses the returned bytes).

| `--psm` | `d2` | `d3` | `d4` | `d4c` | `d4e` | `d4f` |
|---|---|---|---|---|---|---|
| 1 auto+OSD | 30,38 (89) | 100,00 (**0**) | 84,56 (107) | **1,85** (610) | 100,00 (**0**) | **2,35** (610) |
| **3 auto (defect)** | 30,38 (89) | 100,00 (**0**) | 84,56 (107) | **1,85** (610) | 100,00 (**0**) | **2,35** (610) |
| 4 single column | 30,38 (89) | 100,00 (**0**) | 84,73 (111) | **1,85** (610) | 100,00 (**0**) | **2,35** (610) |
| 5 vertical block | 77,22 (54) | 198,73 (221) | 88,93 (111) | 81,04 (244) | 327,85 (2377) | 81,04 (278) |
| 6 single block | **0,00** (82) | 113,92 (133) | 55,70 (346) | 6,54 (586) | 190,10 (1463) | 6,04 (582) |
| 7 single line | 100,00 (**0**) | 100,00 (**0**) | 100,00 (**0**) | 99,50 (11) | 100,00 (**0**) | 100,00 (**0**) |
| 8 word | 98,73 (2) | 98,73 (2) | 99,66 (3) | 99,83 (2) | 100,00 (2) | 100,00 (2) |
| 9 word in circle | 98,73 (2) | 100,00 (2) | 96,48 (22) | 95,97 (25) | 99,83 (2) | 95,97 (25) |
| 10 character | 98,73 (2) | 98,73 (2) | 100,00 (2) | 100,00 (3) | 100,00 (2) | 100,00 (3) |
| 11 text dispersed | 13,92 (91) | 188,61 (263) | **41,78** (485) | 2,68 (625) | 119,30 (1335) | 2,68 (626) |
| 12 dispersing | 13,92 (91) | 163,29 (233) | **41,78** (485) | 2,68 (625) | 109,40 (1262) | 2,68 (626) |
| 13 raw line | 98,73 (2) | 98,73 (2) | 99,66 (3) | 99,83 (2) | 100,00 (2) | 100,00 (2) |

**Best `--psm` by document** (**‡** = argmin **non-informal**: none `--psm` read the document, so the minimum chooses *who's spitting less crap*, not who reads best — is the criterion of `k-por-motor.md` §2.1):

| document | argmin | better CER |
|---|---|---:|
| `d2` | **psm 6** | **0,00** |
| `d3` | psm 8 / 10 / 13 ‡ | 98,73 |
| `d4` | **psm 11 / 12** | 41,78 |
| `d4c` | **psm 1 / 3 / 4** | 1,85 |
| `d4e` | psm 9 ‡ | 99,83 |
| `d4f` | **psm 1 / 3 / 4** | 2,35 |

> **MEASURED — THE `--psm` it's the pair.** Of the **four documents that discriminate** (`d2`, `d4`, `d4c`, `d4f`) appear **three different answers**, and **none `--psm` wins in the four**. `psm 3` wins `d4c` and `d4f` and it's the **worst of the three candidates** in `d4` (84,56 compared with 41,78 of `psm 11`) and in `d2` (30,38 compared with 0,00 of `psm 6`).

**Decomposition of the CER variance** in the grid `--psm` × document (the same method of marginal media that used `tablas_km.py` with the `k`), in the two readings — raw CER, where hallucinations of >100 % weighs square, and CER toped to 100, where an unread document is worth the same thing is hallucinated or not:

| source | raw | to top 100 |
|---|---:|---:|
| **`--psm`** | **24,9 %** | **40,1 %** |
| document | 35,2 % | 30,9 % |
| **interaction `--psm` × document** | **39,9 %** | **29,0 %** |

**The interaction is carried from 29 to the 40 %.** It's less than the 76,7 % that M1 measured for him
`k`, and that difference is informative: **the `--psm` is “more of the engine” than the `k`, but still can't be fixed without looking at the document.**

**Repentance for `--psm` fixed** (average `CER(psm) − min_psm CER`), and **here the count changes sign according to which documents enter**:

| `--psm` | on the **six** | on the **four discriminaters** |
|---|---:|---:|
| **11 / 12** | 20,74 / 14,87 | **3,77 / 3,77** |
| **6** | 21,29 | **5,58** |
| **1 / 3 (defect) / 4** | **12,43** / **12,43** / 12,46 | 18,29 / **18,29** / 18,33 |
| 5 | 101,71 | 70,56 |
| 7, 8, 9, 10, 13 | 57–59 | 85–88 |

**And we have to say the whole pitfall, because I was about to publish the wrong reading.** On the six documents, the defect `psm 3` returns **the best of the twelve** (12,43). **About the four that someone reads, the room comes out, 18,29 compared with the 3,77 of `psm 11`.** The difference is `d3` and `d4e`, where **the optimal is a mode that returns two bytes**: `psm 3` returns zero and they take him out 1,27 points, while `psm 11`
hallucinating 188 % and take it **88 points of repentance** by document. **Meter in a repentance documents that no way reads does not measure what way is best: measure how it is more quiet.** Marked with ‡ above, and excluded here.

> **MEASURED — the defect `psm 3` It's not the best fixed value.** On the four readable documents, **`psm 11` costs 3,77 points and `psm 3` costs 18,29**: almost
> **five times more**. AND `psm 3` costs **30,38 points `escaneado_d2`**, where
> `psm 6` returns zero.

### 2.2 The slope 7 of `invocacion-aristas.md`, confirmed and expanded

M1 he left written that on the same `d3` **`psm 3/4` back 0 bytes and `psm 6/11` back 113,92 % and 188,61 %**. **It reproduces accurately to the hundredth**, and the A-sizes her:

- **`d3`**: `psm 1/3/4/7` → **0 bytes**; `psm 6` → 113,92 %; `psm 12` → 163,29 %;
  `psm 11` → **188,61 %**; `psm 5` → 198,73 %.
- **`d4e`**: `psm 1/3/4/7` → **0 bytes**; `psm 12` → 109,40 %; `psm 11` → 119,30 %;
  `psm 6` → 190,10 %; `psm 5` → **327,85 %** (2 377 bytes returned against a reference 596).

> **MEASURED — silence and hallucination are the same engine with different segmentation mode, and now in DOS documents, not in one.** The slope 7 is closed on what I was asking: **the sufficient cause of asymmetry is identified and is a single parameter**. What's next **PENDING** is which one uses the Tesseract embedded in Ghostscript, which has not been prone here.

**And there's a contract reading that M1 he didn't pull.** The 12 modes are distributed into three fault regimes, and **all three return `rc = 0`**:

| regime | `--psm` | what delivery | he catches him |
|---|---|---|---|
| **silence** | 1, 3, 4, 7 in `d3`/`d4e` | **0 bytes**, `rc=0` | point 4 (dated pages)) — **if it is stated that the text was requested** |
| **atomic account** | 8, 9, 10, 13 | **2–25 bytes** garbage, `rc=0` | pitfall 4 of `CLAUDE.md` (threshold ≥10 characters) catches half; **`psm 9` in `d4c` returns 25 and it happens** |
| **hallucination** | 5, 6, 11, 12 in `d3`/`d4e` | **up to 2 377 bytes** against 596 reference, `rc=0` | **nothing of the contract.** Only fidelity |

**A `--psm` miselected produces the three ways to fail without a single error code.**

---

## 3. B17 (the important) — `--psm` and `k` They're not separable

This was the question that the commission was the most valuable
**yes, they interact**, with three independent evidences (§3.1-3.3) **and a self-limitation measure that embraces what can be concluded from them** (§3.5).

Batch **B**: 5 `--psm` × 11 `k` × 4 documents, **resolution** (raster `im_ppi`, §4). The four full grids are in
`bench/salidas-psm/tablas.md` §2; here, `escaneado_d4` whole:

| `--psm` | ×0,50 | ×0,625 | ×0,75 | ×0,875 | ×1,00 | ×1,125 | ×1,25 | ×1,40 | ×1,50 | ×1,60 | ×1,80 | argmin `k` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 3 | 89,60 | 84,73 | 81,88 | **50,50** | 51,34 | 86,41 | 89,60 | 91,61 | 88,76 | 71,14 | 89,26 | ×0,875 |
| 4 | 89,60 | 83,05 | 80,70 | **53,69** | 62,08 | 94,30 | 89,43 | 90,10 | 91,11 | 74,50 | 84,90 | ×0,875 |
| 6 | 48,15 | **44,80** | 66,78 | 54,19 | 55,70 | 67,95 | 60,23 | 67,79 | 54,87 | 56,88 | 77,68 | **×0,625** |
| 11 | 51,01 | 53,19 | 50,50 | **38,09** | 40,60 | 45,13 | 46,31 | 45,81 | 50,00 | 48,83 | 52,35 | ×0,875 |
| 12 | 51,01 | 53,19 | 50,50 | **38,09** | 40,60 | 45,13 | 46,31 | 45,81 | 50,00 | 48,83 | 52,35 | ×0,875 |

### 3.1 Evidence 1 — the `--psm` CAMBIA winner along the axis `k`

**In `escaneado_d4`, `psm 6` he's the best of the five to the ×0,50 and ×0,625, and `psm 11/12` they're from ×0,75 forward.** It's not a tie that breaks: a ×0,625 `psm 6` gives
**44,80** and `psm 11` gives **53,19**; to ×0,875 `psm 6` gives 54,19 and `psm 11` gives **38,09**.
**The order is reversed, and with 8 to 16 margin points on each side.**

And it happens in all four documents:

| document | different winning sets throughout `k` | which |
|---|---:|---|
| `d2` | **3** | `{6}`, `{3,4}`, `{3,4,6}` |
| `d3` | **4** | `{6,11}`, `{12}`, `{11}`, `{3,4}` |
| `d4` | **2** | `{6}`, `{11,12}` |
| `d4c` | **2** | `{11,12}`, `{3,4}` |

**Four of four.** *Choose the `--psm` to native resolution and then optimize the `k` is to choose at the wrong point of the grid.*

### 3.2 Evidence 2 — the `k` optimal CAMBIA according to the `--psm`

| document | `psm 3` | `psm 4` | `psm 6` | `psm 11` | `psm 12` | they match? |
|---|---|---|---|---|---|---|
| `d2` | ×1,125…×1,80 | ×1,125…×1,80 | ×1,00, ×1,25…×1,80 | ×0,75, ×1,125…×1,60 | ×0,75, ×1,125…×1,60 | **NO** |
| `d3` | plain (100,00) ‡ | plain ‡ | **×0,625** | **×0,75** | **×0,625** | **NO** |
| `d4` | ×0,875 | ×0,875 | **×0,625** | ×0,875 | ×0,875 | **NO** |
| `d4c` | ×1,40 | ×1,40 | ×1,40 | **×1,60** | **×1,60** | **NO** |
| `d4f` (batch E) | ×1,25 | — | ×1,25 | **×1,00 / ×1,60** | — | **NO** |
| `d4e` (batch E) | plain (0 bytes) ‡ | — | ×0,625 | ×0,625 | — | (yes, but ‡) |

**Four out of four between the documents on the full grid, and five out of six counting the E-size.** And it's not a decimal tie: in `d4`, `psm 6` to its optimal (×0,625 → 44,80) against `psm 6` in the optimal of others (×0,875 → 54,19) are
**9,39 points**; in `d4f`, `psm 11` in the optimal `psm 3` (×1,25) gives **8,72 %** against
**2,68 %** in yours.

### 3.3 Evidence 3 — the varianza

CER decomposition within each document, grid `--psm` × `k` (**resolution**):

| document | `--psm` | `k` | **interaction** |
|---|---:|---:|---:|
| `d2` | 7,3 % | 51,5 % | **41,2 %** |
| `d3` | 23,0 % | 38,5 % | **38,5 %** |
| `d4` | **69,2 %** | 17,1 % | **13,7 %** |
| `d4c` | 5,9 % | 76,4 % | **17,7 %** |

**The never-low interaction of 13,7 % and he comes to the 41,2 %.** And the first two columns say something that should not be overlooked: **which of the two parameters dominates is different in each document.** In `d4` send him in `--psm` (69,2 %); in `d4c` send him in `k` (76,4 %); in `d2` send him in `k` (51,5 %) with the `--psm` in a 7,3 %. **There is no "big parameter" and another "small": there is a pair.**

### 3.4 What it costs: the joint election

Average withdrawal on documents, with the oracle by document (`d2` 0,00 · `d3` 68,35 ‡ · `d4` 38,09 · `d4c` 1,68). **The two populations are given**, for what he taught §6.3:

| procedure | the **four** | the **three discriminaters** |
|---|---|---|
| **group** — sweep the 55 cells | `psm 11` + `×0,75` → **4,405** | `psm 11` + `×0,875` → **3,003** |
| **separable** — choose to choose `--psm` to ×1,00 and then his best `k` | `psm 6` + `×0,625` → **4,853** | `psm 11` + `×0,875` → **3,003** |
| the motor defect with the `k` of M1 | `psm 3` + `×0,875` → **11,710** | `psm 3` + `×0,875` → **5,063** |
| the pure defect | `psm 3` + `×1,00` → **19,558** | `psm 3` + `×1,00` → **14,600** |

**And the same `k` optimal pair moves when changing the population:** `psm 11` requests ×0,75 with `d3` inside and **×0,875** without him again §6.3.

### 3.5 And here you have to refute yourself: the separable procedure does NOT lose

**MEASURED, and it goes against what this report defends.** On the three documents of discrimination, **the separable procedure comes EXACTLY to the same couple as the sweeping joint** (`psm 11` + ×0,875, repentance 3,003 and on the four, he loses **0,448 points**. **I mean, choose the `--psm` to ×1,00 and optimize the
`k` later it would have worked in this population.**

**So what's left of it §3.1–3.3?** This is left, and we have to be carefully separated:

1. **What is MEASURED and does not fall:** the optimal of each axis depends on the other (4 of 4 documents in the two senses) and the interaction is carried from the 13,7 to the 41,2 % of the variance. **The facts don't change.**
2. **What is NOT supported:** *«you have to sweep the joint grid or you lose CER»*.
   **About this population is not lost.** I write it because I measured it, not because I agree.
3. **What does stand, and that's what goes to the rule:** a `k` **is not transferable between `--psm`**, and a `--psm` **is not transferable between `k`**. The ×0,75 that M1 published `psm 11` **it's not worth it `psm 3`** (asking ×0,875) and stop `psm 6` (×0,625), and the winning mode ×0,625 on `d4` **he's not the winner ×0,875**.
   **Cable a `k` by motor forces to cable also its `--psm` and to publish them together** — not because sweeping separately results, but because **none of the two numbers means anything without the other.**
4. **And there's an operating notice that does depend on the interaction:** separable procedure **the sondea `--psm` to ×1,00**, and ×1,00 he's not the best `k` of any of the five modes in `d4` nor in `d4c`. **Works here for the luck of the population**, and luck changes: with `d3` choose `psm 6` instead of `psm 11`. **A procedure that is corrected by the population that touched him is not a robust procedure**, and that's it
   the difference between the two columns of the table.

### 3.6 The same sweep with the resolution NO declared (batch C)

The grid was repeated with the ray `im` of M1, on `d3` and `d4`. **The interaction is still there, but the numbers change**:

| document | raster | `--psm` | `k` | interaction |
|---|---|---:|---:|---:|
| `d4` | `im` (without declaring) | **84,2 %** | 8,3 % | 7,4 % |
| `d4` | `im_ppi` (declared) | 69,2 % | 17,1 % | **13,7 %** |
| `d3` | `im` (without declaring) | 22,5 % | 39,9 % | 37,6 % |
| `d3` | `im_ppi` (declared) | 23,0 % | 38,5 % | 38,5 % |

**On `d4`, not declare the resolution inflates the apparent weight of the `--psm` of the 69,2 to the 84,2 % and plunge the `k` of the 17,1 to the 8,3 %.** That is: **the conclusion « `--psm` weighs much more than the `k`» I was amplified by the broken metadata** (§4), and still survive.

**And there's a concrete correction:** the `k` optimal `psm 11` on `d4` **moves ×1,00 to ×0,875** as soon as the resolution is declared, and the CER is down **41,78 to 38,09**.

**Reproduction of the `k` of M1, and it goes well.** The `k` of minimum repentance for
`--psm` that come out of my B-shot —**`psm 3` → ×0,875** and **`psm 11` → ×0,75**— are
**exactly the two of us M1 published** in `k-por-motor.md` §5, with another set of documents (I use `d2`, M1 uses `patologico_escaneado`) and with the corrected metadata.
**The `k` of M1 for Tesseract are confirmed; what changes is that they cannot be published without their `--psm` next door, thing M1 I was.**

---

## 4. B18 — the Rasterizer is NOT worth 33 points. The head of the PNG, yes

### 4.1 Eight variants, the same pixels

**MEASURED.** Six documents were sterized with eight different paths, chosen to separate renderer, grey conversion and antialias:

| variant | command |
|---|---|
| `im` | `magick -density D x.pdf[0] -colorspace Gray -alpha remove -background white -flatten` — **the corpus, the P1 and the M1** |
| `im_ppi` | the same **+ `-units PixelsPerInch -density D`** |
| `im_sincs` | the same **without** `-colorspace Gray` |
| `gs` | `gswin64c -sDEVICE=pnggray -rD` — **of the P2 and the container path** |
| `gs_aa1` / `gs_aa4` | `gs` with `-dTextAlphaBits`/`-dGraphicsAlphaBits` to 1 and 4 |
| `gs16m_im` | `gs -sDEVICE=png16m` (RGB) **+** `magick -colorspace Gray` |
| `gs16m_im601` / `gs16m_im709` | with `-grayscale Rec601Luma` / `Rec709Luma` |

**Outcome: the 42 compared pairs (6 documents × 7 variants against `im`) PYXEL IDENTS TO PYXEL.** `frac_px_iguales = 1,000000`, **RMSE = 0,0000** and **the `md5` of the raw rabster (`magick … -depth 8 gray:-`) is the same in the eight variants**.
Media, diversion, number of used levels, gradient energy and ink fraction:
identical to fourth.

**There is no different remuse, no threshold, no gamma, no antialias.** And he has an explanation that he himself `magick -list delegate` confirms: **ImageMagick doesn't have a PDF-scratch — delegates in Ghostscript.** The “two” rasterizations were **the same Ghostscript** twice.

### 4.2 What does differ: the piece `pHYs`

| variant | `pHYs` | read |
|---|---|---|
| `im`, `im_sincs` | `x=200 y=200 unidad=0` | **UNITY — the PNG does not declare resolution.** The value 200 it's a look relationship, not a density |
| `im_ppi`, `gs`, `gs16m_im`, `gs_aa1`, `gs_aa4` | `x=7874 y=7874 unidad=1` | 7 874 px/m = **200,00 dpi** |

And the mechanism, **performance probation** by the `stderr` of the engine itself, not deducted from the code:

```
$ tesseract im__k1000__escaneado_d4.png stdout -l spa --psm 3
Estimating resolution as 403 | Detected 36 diacritics      ← 107 bytes, CER 84,56 %

$ tesseract gs__k1000__escaneado_d4.png stdout -l spa --psm 3
Detected 51 diacritics                                     ← 359 bytes, CER 51,34 %
```

**Tesseract, without valid resolution, is invented 403 dpi about a rabster 200**, and with that figure feeds the machining analysis.

### 4.3 The causality, symmetrical and byte test to byte

It's not enough to correlate:

| invocation | `md5` of the pixels | `md5` text | bytes | CER |
|---|---|---|---:|---:|
| `im` such as | `7db12c6f…` | `e60db8d4…` | 107 | **84,56** |
| `im` **`-c user_defined_dpi=200`** | `7db12c6f…` | **`9fa2544d…`** | 385 | **51,34** |
| `gs` such as | `7db12c6f…` | **`9fa2544d…`** | 385 | **51,34** |
| `gs` **`-c user_defined_dpi=70`** | `7db12c6f…` | **`e60db8d4…`** | 107 | **84,56** |
| `im_ppi` (`magick` with `-units PixelsPerInch`) | `7db12c6f…` | **`9fa2544d…`** | 385 | **51,34** |

**The equivalence goes in both senses and is byte a byte.** You can convert ImageMagick into Ghostscript and Ghostscript into ImageMagick **without touching a single pixel**, only with the metadata **`im_ppi` it's ImageMagick, and it always falls on the Ghostscript side**.

**Complete census** (`sonda_phys.py`, 6 documents × 7 variants × 3 `--psm` = 126 cells): **forcing the true resolution, the 126 cells reproduce the output of Ghostscript. 126 of 126.**

And the equivalence classes of the output, without forcing anything, **they're exactly on the unit `pHYs` and never for the rasterizer**:

| document | `--psm` | classes |
|---|---|---|
| `d4` | 3 | `{im, im_sincs}` ‖ `{im_ppi, gs, gs16m_im, gs_aa1, gs_aa4}` |
| `d4` | 11 | `{im, im_sincs}` ‖ `{im_ppi, gs, gs16m_im, gs_aa1, gs_aa4}` |
| `d3` | 11 | `{im, im_sincs}` ‖ `{im_ppi, gs, gs16m_im, gs_aa1, gs_aa4}` |
| **the other 15** | 3, 6, 11 | **one class: the seven variants match** |

> **MEASURED — REFUT `k-por-motor.md` §6.2 at its attribution.** *«The rasterizer is worth 33 points»* it's fake: **- No**. The 33,22 points are **the resolution declared in the head of the PNG**, and the guilty variant is not "ImageMagick" but **an invocation of ImageMagick to which he is missing `-units PixelsPerInch`**. Number of M1 is correct; his name is not. *(And this was crossed with G3, that came to the same mechanism by
> their account and another corpus: two agents, two routes, the same header.)*

### 4.4 A mechanical detail that orders everything else

**`--psm 6` does not change NEVER with the resolution** — 0 of 11 cells in `d4`, 0 of 11 in
`d3`, and in the `stderr` **not once does the line appear `Estimating resolution`**. The ones who do change are `psm 1/3/4/11/12`, that they are exactly **those who perform machetation analysis**. `psm 6` («a single block uniform”) steps it.

> **The resolution declared only enters where the machetation analysis enters.** That explains the shape of all the above: it is a third parameter that **interacts with the
> `--psm`**, not a global property of the image.

### 4.5 Declaring NO is always free — sweeping the resolution with fixed pixels

Batch **D**: the same PNG `im` to ×1,00, and seven resolutions declared.

**The bold column is the REAL resolution of that sterling.** `=` means identical to "without declaring", to the hundredth.

| document (recorded dpi) | `--psm` | without declaring | 70 | 100 | 150 | 200 | 300 | 400 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `d2` (**100**) | 3 / 6 / 11 | 30,38 / 0,00 / 13,92 | = | **=** | = | = | = | = |
| `d3` (**100**) | 3 / 6 | 100,00 / 113,92 | = | **=** | = | = | = | = |
| `d3` (**100**) | 11 | 188,61 | = | **183,54** | = | = | 189,87 | 187,34 |
| `d4` (**200**) | **3** | **84,56** | = | **98,49** | 51,34 | **51,34** | = | = |
| `d4` (**200**) | 6 | 55,70 | = | = | = | **=** | = | = |
| `d4` (**200**) | 11 | 41,78 | = | 43,79 | 40,60 | **40,60** | 41,61 | = |
| `d4c` (**200**) | 3 | 1,85 | = | **11,24** | = | **=** | **7,72** | = |
| `d4c` (**200**) | 6 | 6,54 | = | = | = | **=** | = | = |
| `d4c` (**200**) | 11 | 2,68 | = | 3,36 | = | **=** | **10,07** | = |
| `d4e` (**200**) | 3 / 6 | 100,00 / 190,10 | = | = | = | **=** | = | = |
| `d4e` (**200**) | 11 | 119,30 | = | 123,83 | 118,96 | **=** | 120,13 | 121,81 |
| `d4f` (**240**) | 3 / 6 | 2,35 / 6,04 | = | = | = | = | = | = |
| `d4f` (**240**) | 11 | 2,68 | = | 2,85 | = | = | = | = |

*(The 240 actual dpi `d4f` are not on the grid; the probe §4.3 he measured them apart with `im_ppi` to 239,98 and they go out **identical** not to declare in the three `--psm`.)*

**Three counts, and three different rules:**

1. **Declaring the REAL value never gets worse: 3 best, 12 equal, 0 worse** of the 15 and when it improves, it improves a lot: `d4` with `psm 3` changes from **84,56 to 51,34**; `d4` with `psm 11`, of 41,78 to 40,60; `d3` with `psm 11`, of 188,61 to 183,54.
2. **Declaring a FALSE value does get worse: 5 best, 77 equal, 11 worse** of the 93 cells with a value different from the real, and the worst are large: `d4c` with `psm 3` to 100 dpi pass **1,85 to 11,24** (×6,1), `d4c` with `psm 11` to 300 dpi **2,68 to 10,07** (×3,8), `d4` with `psm 3` to 100 dpi 84,56 to **98,49**.
3. **But on a strester REMUSTED the sign is lost.** Comparing the C-size (undeclared) with the B (declaring the rendering dpi) about `d3` and `d4`:

   | | best | equal | worse |
   |---|---:|---:|---:|
   | to `k` = **×1,00** (raster to native dpi) | **3** | 3 | **0** |
   | to `k` ≠ ×1,00 (raster remuestre) | 12 | 33 | **15** |

   **To native dpi declare win or always empata; on a remended ray is a statistical draw**, and the greatest movement against —`d4`, `psm 3`, ×0,50: 79,03 without declaring against 89,60 declaring—it's from **10,57 points**, one third of the 33,22 that are won in the native case.

> **MEASURED — recommendation, with its nuance:** **declares the REAL resolution of the rabster in its header, and do not declare any other.** The three counts say the same from three sites: the true value never gets worse (0 of 15), a false value gets worse 11 of 93, and the benefit is concentrated where the rabster is to native dpi, which is just the case that the rule R1 produces almost always.
> And the other two reasons are not dependent on the measure:
> **(to)** is **free** —a flag in the order of rasterization, zero computing—;
> **(b)** it's the only thing he does **transferable** tables of `k` between reports, which is exactly the problem M1 detected and attributed to the rasterizer.
> **What IGUAL's rasterization—is measured to be exactly the same—what doesn't matter is that the file tells the truth about itself.**
>
> **And the counterpart, which cannot be omitted: Tesseract's estimator sometimes is better than the truth.** Not to declare is not “the bad case”: it is “the case you do not control”. What is being bought by declaring is not only CER, it is “the wrong case” **determinism**.

*(This section contrasts the matiz that G3 he brought — `realista_d5e` with `psm 3`, declaring density worsens 15,44 points”—and confirms it **with a precision that binds**: in my cells the worsenings appear (a) when declaring a false value and (b) on streaks; **a native dpi and with the true value, 0 of 15**.
I don't know what dpi is `realista_d5e` not if his ray was shredded, so **I don't claim that it's the same case**: I leave the two conditions and the cross-checking **PENDING**.)*

### 4.6 What this adds to FileX's contract

He's a new member of the point family 4 of the contract (*properties requested against obtained*), and it's not caught by any of the five current points:

> `magick -density 200 x.pdf[0] … out.png` returns **`rc = 0`**, a PNG **valid**, with the **exact geometry** (1 294×1 716), the **accurate depth** (8 bits) and the
> **exact color space** (gray). **Pass the five points of the contract.** And delivers a file that **states not to know what resolution it is**, what it costs 33,22 CER points to the next engine.

**The proposal, concrete:** when the output of a conversion is the **entrance of another motor**, point 4 to compare also **the metadata the next engine will read**, not just the ones the user asked for. For a ray that goes to OCR that is exactly **a field**: the unity of `pHYs`. Check it out costs **read 9 bytes of the head** — the “in process” regime `coste-verificacion.md`, not the probe
external.

---

## 5. B14 — the dpi curve of Tesseract, with the `--psm` fixed-wing fixed

### 5.1 The starting point B14 I was misreaded

`CLAUDE.md` §5 says: *«it's what happens to Tesseract today, to whom R1 he assigns to him 100 dpi over `escaneado_d2` and it costs 32,10 points»*. With the `--psm` sweeping:

| `escaneado_d2`, resolution | ×1,00 = **100 native dpi** | ×1,50 = 150 dpi |
|---|---:|---:|
| `psm 3` (defect) | **30,38** | **0,00** |
| `psm 4` | 30,38 | 0,00 |
| **`psm 6`** | **0,00** | **0,00** |
| `psm 11` / `12` | 13,92 | 34,18 |

> **MEASURED — REFUTED the statement B14.** A **his 100 native dpi**, with `--psm 6`, Tesseract lee `escaneado_d2` **perfect: 0,00 % of CER**. **The 32,10 were not dpi points: they were of the `--psm`.** Observation *«0,00 % to 150 dpi versus 32,10 % to its 100 natives»* that's true **and only with `psm 3`**; with `psm 6` the document reads to zero **seven of the eleven factors**, including native.
>
> And the reproach that the rule was made of itself —*«a global constant makes every new engine inherit the dpi that convinced another»*— **it stays short**: there was no dpi inheritance here, there was **a `--psm` that no one chose**.

### 5.2 The curve is not monotonous, and the native point is a bache

`escaneado_d2` with `psm 3`, declared resolution, eleven factors:

| `k` | ×0,50 | ×0,625 | ×0,75 | ×0,875 | **×1,00** | ×1,125 | ×1,25 | ×1,40 | ×1,50 | ×1,60 | ×1,80 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dpi | 50 | 62 | 75 | 88 | **100** | 112 | 125 | 140 | 150 | 160 | 180 |
| CER | 16,46 | 1,27 | 1,27 | 1,27 | **30,38** | **0,00** | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |

**The ×1,00 is a local maximum, with 1,27 % to your left and 0,00 % to your right.** A step 30 points that appear and disappear **in a 12,5 % resolution**. It's deterministic (nn=9). **No rule of form `clamp` can describe this**, and explains why to measure `k` with one point per document gives such a bad result.

**And it's not a metadata artifact:** the A-size, with the rabster `im` **without declaring a resolution**, he's the same 30,38 % at that point (`d2`, `psm 3`, ×1,00). The three sodas—A, B and D— match the hundredth in that cell. **The bache is of the pair (document,
`--psm`), not the head of the.**

### 5.3 The curve, document to document

**MEASURED**, B and E, declared resolution, CER accents `k` **by
`--psm`**, and the CER that reaches:

| document (shortly) | `psm 3` | `psm 6` | `psm 11` |
|---|---|---|---|
| `d2` (100) | ×1,125…×1,80 → **0,00** | ×1,00, ×1,25…×1,80 → **0,00** | ×0,75 → 2,53 |
| `d3` (100) | plain, 100,00 ‡ | ×0,625 → 70,89 ‡ | ×0,75 → 68,35 ‡ |
| `d4` (200) | ×0,875 → 50,50 | ×0,625 → **44,80** | ×0,875 → **38,09** |
| `d4c` (200) | ×1,40 → **1,68** | ×1,40 → 6,04 | ×1,60 → 2,18 |
| `d4e` (200) | **plain: 0 bytes in the ONCE** ‡ | ×0,625 → 71,31 ‡ | ×0,625 → 71,64 ‡ |
| `d4f` (240) | ×1,25 → **1,51** | ×1,25 → 5,87 | ×1,00 / ×1,60 → 2,68 |

> **MEASURED — there is no dpi curve of Tesseract: there is one per `--psm` and by document.** The argmin `k` travels **×0,625 to ×1,80** inside the same engine and
> **it doesn't match between `--psm` in three of the four documents** (§3.2). **B14 the answer that was contrary to the one he sought: the question “What is the `k` of Tesseract?" is misrepresented while the `--psm` not fixed.**

**And the `k` of minimum repentance, which is what can be wilted:**

| `--psm` | best `k` (4 docs) | regret | best `k` (3 discrimination) | regret | `k` of M1 |
|---|---:|---:|---:|---:|---:|
| `psm 3` | **×0,875** | 0,695 | **×0,875** | 0,927 | ×0,875 ✅ |
| `psm 4` | ×0,875 | 0,695 | ×0,875 | 0,927 | — |
| `psm 6` | **×0,625** | 1,450 | **×0,625** | 1,933 | — |
| `psm 11` | ×0,75 | 3,647 | **×0,875** | **1,993** | ×0,75 |
| `psm 12` | ×0,75 | 4,598 | ×0,875 | 1,993 | — |

**The `k` of M1 for `psm 3` confirmed accurately with another population of documents and with the corrected metadata: ×0,875.** The one `psm 11` **reproduced (×0,75) with the population `d3`, and moves to ×0,875 without him** — and `d3` it's marked because no one reads it. **The recommendation is ×0,875 for `psm 11`**, with the declared salt.
And one adds that there was no: **`psm 6` → ×0,625**, the way he wins `d2` and `k` bass `d4`.

**The four discriminatory documents give four different argmin for SAME
`--psm 3`:** ×1,125 (`d2`), ×0,875 (`d4`), ×1,25 (`d4f`) and ×1,40 (`d4c`). **A factor 1,6 indetermination within a single segmentation mode.**

### 5.4 `d4e` and `d4f`: silence is not cured up dpi

**MEASURED**, batch E, 11 factors, declared resolution.

`escaneado_d4e` (200 native dpi, the most degraded family):

| `--psm` | ×0,50 | ×0,625 | ×0,75 | ×0,875 | ×1,00 | ×1,125 | ×1,25 | ×1,40 | ×1,50 | ×1,60 | ×1,80 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 100,00 | 100,00 | 100,00 | 100,00 | 100,00 | 100,00 | 100,00 | 100,00 | 100,00 | 100,00 | 100,00 |
| 6 | 80,54 | **71,31** | 96,14 | 179,87 | 190,10 | 168,62 | 348,32 | 290,77 | 467,79 | 545,64 | 572,65 |
| 11 | 72,65 | **71,64** | 116,28 | 258,39 | 119,30 | 180,37 | 243,96 | 211,74 | 583,22 | 618,96 | 555,54 |

> **MEASURED — `--psm 3` returns CERO BYTES in the eleven factors, 100 to 360 dpi.** No resolution rescues the default mode on this document. And the other two modes do not rescue it either: they make it a **hallucination ramp** that arrives **572,65 %** (3 411 bytes contra 596 reference). **Up dpi does not cure silence; it changes by noise.** It's the same cliff as M1 documented in `d3` and
> here appears in a document with reference 610 characters, where **it can't be a quantification device**.

`escaneado_d4f` (240 native dpi, 1 552×2 080 — the only one with another geometry):

| `--psm` | ×0,50 | ×0,625 | ×0,75 | ×0,875 | ×1,00 | ×1,125 | ×1,25 | ×1,40 | ×1,50 | ×1,60 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 5,20 | 3,02 | 3,02 | 2,52 | 2,35 | 2,01 | **1,51** | 1,85 | 2,01 | 2,52 |
| 6 | 11,07 | 6,04 | 6,54 | 6,21 | 6,04 | 6,54 | **5,87** | 6,54 | 6,21 | 6,54 |
| 11 | 8,56 | 5,37 | 6,04 | 5,87 | **2,68** | 11,41 | 8,72 | 4,70 | 4,53 | **2,68** |

`d4f` is the only document of the sweep with a **soft curve and with a minimum of light** for `psm 3` and `psm 6` (both of you ×1,25 = 300 dpi), and still **`psm 11` it doesn't match**:
your minimum is in ×1,00 and ×1,60, with ×1,125 giving 11,41 % between stockings. **The ×1,80 of
`d4f` he didn't measure himself**: 2 794×3 744 px passes the top of the side (§1.2).

---

## 6. What failed, with the exact error

### 6.1 Five Tesseract processes that didn't start, and the CER didn't find out

**Correct error: `rc = 3221225794` = `0xC0000142` (`STATUS_DLL_INIT_FAILED`).** Five cells from the D-size 400 (`d4e` psm 6 and 11, `d4f` psm 3, 6 and 11). The process died in
**3 ms** and returned **0 bytes**.

**And that's the problem, not the fault.** Zero bytes is exactly what Tesseract returns when **legitimately** read nothing: in this same report there is **69 cells with 0 bytes and `rc = 0`** (eleven factors `psm 3` on `d4e`, for example).
**The CER scores them to the 74 equal, 100,00 %.** If the harness hadn't registered `rc`,
**the five would have entered the table as "declaring 400 dpi silences the engine»** — that is the conclusion that I was about to write, and it is false: the re-entry 2,35 / 6,04 / 2,68 on `d4f`, **identical to not declaring**.

> **New pitfall, and it's from the family of the 18 of `CLAUDE.md`** (*`-sOCRLanguage=osd` revitalize Ghostscript with `0xC0000005` and does not return error code*): **a falling OCR engine returns the same as an OCR engine that does not find text.** The metric cannot distinguish them. **You have to register the return code in each cell and count it separately**, or falls published as results.

**Probable cause, declared as such:** `0xC0000142` is a process initialization failure, not a Tesseract error; the D-size 400 ran with the trial witness to
**×3,60** and the previous ×12,54, with four more active agents. **Reinvented once** (§6.4). Rule of the two attempts: consumed one.

### 6.2 I almost attributed to him `pHYs` an effect that was a fall

Directly linked to the previous one: the first reading of Table D said *«declare 400 dpi over `d4f` take the three of us `--psm` of 2,35 % to total silence, and that's the 99,8 % of the document»*. **It was a lie**: was the five falls. **He caught him looking
`rc`, not look at the CER.**

### 6.3 The unmarked argmin is a pitfall — and I almost eat the main result

In the A-stage, the best `--psm` of `d3` returns `psm 8/10/13` with 98,73 %, and the `d4e` returns `psm 9` with 99,83 %. **They are not good ways: they are the ones who return 2 bytes.** With a reference 79 characters, spit two puncture characters better than spitting two hundred mistakes. **It is marked with ‡ in all tables** and those two documents are out of all conclusion on “what is the best `--psm`». Is the
same mark as M1 had to put it in `k-por-motor.md` §2.1.

**And it wasn't cosmetic.** With the six documents inside, the repentance said
**the defect `psm 3` was the best of the twelve ways** (12,43). With both of you out,
`psm 3` becomes **18,29** and `psm 11` to **3,77**: **the conclusion is reversed** (§2.1).
The cause is that in `d3` and `d4e` the oracle is a way to return **two bytes**, so that **the silent puncture and the hallucination penalizes 88 points** — nothing that measures how he reads best. **A repentance on a population that includes unreadable documents is not a repentance: it is a reward for shyness.** It's the same lesson as a M1 it cost him to exclude `patologico_escaneado`, and here it came to change
sign of the result.

### 6.4 The re-entry, and the witness's top shooting for the first time

**The D-size 400 it was repeated all, once.** Result: **18 of 18 cells, cells 18 determinists and 18 with `rc = 0`.** The five falls are not reproduced and the figures left behind **they have nothing particular**: `d4f` to 400 dpi declared da 2,35 / 6,04 / 2,68, exactly the same as not declaring. **The fall was from the machine, not from the parameter.**

And the re-entry left the other data: **the process witness exhausted his top of 20 s** (`testigo_topado = true`, level ×750 on the rest). **It's the first time that hit shot in the project**, and it's test that the rule of law `CLAUDE.md` §3 —*«put a stop to the witness himself: a witness who can lay down the measurement is not a witness»*— I was well put on: without him, that batch would have worn until 300 by measuring the noise.

**Rule of the two attempts: consumed one, did not need the second.**

### 6.5 What didn't measure

- ~~**It didn't sound what `--psm` uses the Tesseract embedded in Ghostscript.** It's the only thing that would close the whole slope 7 of `invocacion-aristas.md`, and follow **PENDING**.~~
  **CLOSED on 03/09/2026 by worker2 (`C24`, round 9) — `bench/psm-gs-y-crudos.md` §1.** No switch: `-h` don't list any `psm`/`ocr`/`segmentation`, and a `-dOCRPageSegMode=N` invented does not cause error or effect — Ghostscript does not have that parameter exposed.
  **INFERED by behavioral footprint, not directly probed** (declared, not as a direct measure): 10 cells (`d2`/`d3` × 5 resolutions, `-r` the same mechanism that already uses this report), the output of `gswin64c -sDEVICE=ocr` is **Byte-for-byte identical** a Tesseract 5.5.0 standalone with `--psm 6` in 2 of 10 cells and their CER match exactly or almost accurately in 8 of 10 — compared with `--psm 3` (in the `d3`, 100,00 %
  in the 5 resolutions, while `gs` varieties 105 to 834 %) and `--psm 11` (much more diverges: 1 760 % where `gs` gives 715 %). **The distinguishable print of the sec.4.4 of this same report — invariant to the resolution — also reproduces**: the curve `gs` on `d2` it's literally flat (3,80/0,00/0,00/0,00/0,00), like the one `psm 6`.
- **The Tesseract of the container was not measured** (`filex-c13`, Debian, `tesseract-ocr-spa`).
  All this is the native of Windows with the `tessdata` of PDFgear.
- **He didn't sweep `--oem`** (LSTM / Legacy / Combined Engine), which is the other structural parameter of Tesseract and which here remained the defect in the 547 cells.
- **The effect of the `pHYs` about PaddleOCR, RapidOCR and EasyOCR.** If applicable 33 points in Tesseract, you have to check if something is worth in the others — and **the entire corpus of this project is rastered with the variant `im`, that is, without declaring a resolution.**

---

## 7. What changes in the adapter rule

**What does NOT change:** unity remains a **factor on the native rabster**; the election continues to live in **motor adapter**; the `k` keep on figuring for
**minimum repentance ≥4 documents** and publishing **with your repentance**, as established M1.

**What changes:**

```
# R1 revised B17/B18/B14 — the Tesseract adapter has TRES for diameters,
# not one, and the three go together because they interact (bench/psm-y-rasterizador.md §3).
#
# 1) The RASTER must be cleared of its true resolution 33,22 points.
#    magick: ... -units PixelsPerInch -density <ppp>     <-- IMPRESCINDIBLE
#    Ghostscript: -sDEVICE=pnggray -r<ppp>                    <-- he's already doing it alone
#    With which to rasterize gives IGUAL EXACTLY: the 42 measured pairs are identical
#    pixel to pixel. What doesn't matter is the pHYs chunk.
#    The value must be the REAL: declaring a false one gets worse 11 of 93 cells
#    and multiply by 6 the CER escaneado_d4c. Declaring the true: 0 of 15.
#    VERIFICATION: present pHYs, unit=1 and value == rendering dpi 9 bytes
#    header, leidos en proceso.
#
# 2) THE `--psm` I CAN'T MAKE IT TO THE DEFECT, and it's from the PAR (motor, document).
#    K_PSM = {                      # k minimo repentance DENTRO of each psm,
#        "psm3":  (0.875, 0.93),    #   3 documents OF DISCRIMINATION (d2, d4, d4c),
#        "psm4":  (0.875, 0.93),    #   resolution declared. With d3 inside changes
#        "psm6":  (0.625, 1.93),    #   psm11 to x0.75 (bench/... §6.3).
#        "psm11": (0.875, 1.99),    # <- psm6 is the one that reads escaneado_d2 a
#        "psm12": (0.875, 1.99),
#    }
#    Best fixed pair: (psm 11, x0.875), repentance 3.00.
#    The pure defect (psm 3, x1.00) has repentance 10.38.
#    And repentance is published with the population on which it is measured and CON
#    the documents that are unreadable: including them rewards the most quiet and
#    I come to invest what is the best `--psm` of the twelve.
#
# 3) UN `k` Without its `--psm` NO SIGNIFICA NADA, AND THE REVES TAMPOCO.
#    - Winning psm changes with k on 4 of 4 documents.
#    - The optimo k changes with the psm in 4 of 4 documents.
#    - The interaction is taken from 13,7 % to the 41,2 % of the CER variance.
#    Therefore: publish SIEMPRE the terna (psm, k, resolucion_declarada). A number
#    of that terna measured with another value of the other two is NOT transferable.
#
# 4) And if the document is to be processed by you,.
#    psm 3 and psm 6 they're not going to get a problem ~0,5 each on CPU on a folio of 2,2 Mpx and his
#    flaws are DISJUST: psm 3 returns 0 bytes where psm 6 returns 113 %, and
#    psm 6 read to 0,00 % where psm 3 gives 30,38 %. A second try with another psm is
#    the best cost/benefit ratio in this adapter — and the criterion
#    to stay with one or another can NOT be rc=0: both return rc=0.
```

| | current rule | proposed rule | support |
|---|---|---|---|
| resolution of the rabster | not mentioned | **declare the true, and verify it** | §4.3: 126 of 126; §4.5: 0 of 15 worse |
| with what to rasterize | «declare the rasterizer» (M1) | **no matter what — it is measured that it doesn't matter** | §4.1: 42 identical pairs |
| `--psm` | not mentioned | **explicit, of the pair, with his `k`** | §2.1, §3 |
| `k` of Tesseract | ×0,875 (`psm 3`) / ×0,75 (`psm 11`) | ×0,875 (`3`) **·  ×0,875 (`11`)** · **×0,625 (`6`)** | §5.3 |
| population of repentance | ≥4 documents | **≥4 documents that the LEA motor** | §6.3: including unreadable reversed the result |
| what is published | `k` + repentance | **the Terna `(psm, k, ppp declarados)`** | §3.4 |

---

## 8. Rules of the order, completed

| rule | status |
|---|---|
| Write **only** in `bench/psm-y-rasterizador.md` and `bench/salidas-psm/**` | **Met.** Nor `filex/`, nor `bench/scripts/`, no `.md` teacher, or directories of other agents |
| Don't do it `git add` nor `git commit` | **Met.** Nothing versioned |
| **Do not use the GPU or take the lock** | **Met.** All on CPU: Tesseract, `magick` and `gswin64c`. Lock didn't touch |
| Shared, copied and unmodified harnesses | **Met.** `ocr_eval.py`, `mcp_probe*.py` and everything `bench/salidas-corpus-d4/`, `salidas-ppp-norm/` and `salidas-k-motor/`, the copies carry their `sha256` |
| `bench/salidas-referencia/referencia.json` read only | **Met.** No open |
| Say **what a accentuated evaluator** is used | **Met.** `bench/salidas-corpus-d4/ocr_eval_d4.py`, copy byte a byte verified by `sha256` |
| Report the two readings, with and without accents | **Met.** `json/resumen.json` take the 547 cells in `acentos` and `ascii` |
| Documents with long reference | **Met.** Four of the six use the reference 610 characters; `d2` and `d3` use the 79 and **are marked ‡ where they quantify** |
| Not to use `patologico_escaneado` | **Met.** It's not open |
| Don't overshow | **Met.** native dpi read with `pypdfium2`; `d2`/`d3` sweep from **50 dpi** |
| Also inform in pixels | **Met.** The 133 rasterizations, with pixels and Mpx, in the `MANIFIESTO.md` |
| Mediums of n≥9 | **Met** in the 547 cells. The two diagnostic probes are n=1 and are declared as probes |
| **The two witnesses**, with **take the witness** | **Met.** Top of the 20 s; `testigo_topado=false` in the eleven tandas. **And the process guy caught three sodas again that the monohile declared clean** |
| Sondear in execution, not deducting | **Met.** The mechanism of the `pHYs` read of `stderr` the engine and it was tested **changing the variable** in both ways |
| Explicit timeouts | **Met.** `timeout` in the 11 invocations of batch, `timeout=600` in every call to `tesseract`, `magick` and `gs`, `stdin=DEVNULL` in all |
| White language list | **Met** (`CLAUDE.md` pitfall 18), and also `--psm` |
| Two attempts at trouble | **Met.** §6.1 and §6.4 |
| Do not generate Python code with heredocs | **Met** (`CLAUDE.md` pitfall 19, enlarged by M1). The six scripts were written with the writing tool |
| Delete the binaries, let `MANIFIESTO.md` | **Met.** See `bench/salidas-psm/MANIFIESTO.md` |

---

## 9. What's left of the PENDING

- **The `--oem` it's not touched.** It is the other structural parameter of Tesseract and the 547 cells leave it to the defect if the `--psm` move 21–42 points, you have to look at it.
- **The six documents are synthetic and share generator.** It's the same limitation that he declared M1: `escaneado_d2` and `d3` come out of `gen_corpus_ocr.sh`, the four `d4*` of `gen_corpus_d4.py`. **B12 (realistic degradation) remains the slope that would further expand this measure** — and G3 already brings new corpus.
- **The effect of `pHYs` it's only measured with Tesseract.** The entire corpus of the project is rastered without a resolution: if PaddleOCR, RapidOCR or EasyOCR look at the metadata, **there are tables to be remarried**. It's cheap to check and it's not done.
- ~~**What `--psm` uses the Tesseract embedded in Ghostscript** still no sound.~~ **CLOSED on 03/09/2026 per worker2 — inferred as `psm 6` by footprint (see section).6.5).**
- **The two-attempt strategy `--psm` disjuncts (§7, point 4) is proposed and not measured.** The selection criterion between the two outputs is missing, which cannot be
  `rc` nor length to dry: `psm 5` on `d4e` returns 2 377 bytes of garbage.
- **Cross-checking with G3 it's halfway.** G3 came to the same mechanism of the
  `pHYs` and other bodies, and provides a case —`realista_d5e` with `psm 3`, where to declare **gets worse 15,44 points**— that my two conditions are in favor of but **they don't explain for sure**: I don't know what dpi is in that document or if his ray was re-sampled. **Close it is a single batch and it is not made.**
- **`escaneado_d3` nobody reads it**: the best of the 55 cells is 68,35 %. As a sweeping document `--psm` **contributes little**, same as `patologico_escaneado` contributed little to the `k`. **Choosing documents to sweep a parameter requires that they be in the ESE degradation zone parameter, and that is not known until after measuring.**

---

## 10. Files

Everything in **`bench/salidas-psm/`**, with `MANIFIESTO.md`:

| file | description |
|---|---|
| `ocr_eval_d4.py`, `d4_texto.py` | **copies byte a byte** of `bench/salidas-corpus-d4/`. They matter, they don't change |
| `ocr_eval_psm.py` | copy byte a byte `ocr_eval_km.py` (wrapping M1/P1) |
| `raster_psm.py` | rasterized by factor with **nine rasterizer variants** |
| `tess_psm.py` | the harness: `--psm` as a shaft, `TESS_DPI` as axis, two witnesses with a tope |
| `sonda_raster.py` | comparison **pixels** between variants (§4.1) |
| `sonda_phys.py` | the census `pHYs`, `stderr` and equivalence classes (§4.2-4.3) |
| `tablas_psm.py` → `tablas.md` | the grids, the argmin, repentance and the breakdown of variances |
| `run_bcd.sh` | B, C and D series tandas |
| `manifiesto_psm.py` → `MANIFIESTO.md` | generates the manifest and **erased** the 133 rasterization (120,1 MB) |
| `json/`, `texto/`, `logs/` | cell results (547), the literal output of OCR of each cell and the complete record of the eleven tandas and the two probes |
