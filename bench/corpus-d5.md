# The d5 corpus, the 100 dpi threshold and rasterization

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/corpus-d5.md)

> **⚠ COMPARABILITY STEPS — added the 23/08 by `bench/phys-multimotor.md` §6.** Figures **Tesseract** of **§2.2-§2.4, §3.1-§3.3, §5.1, §6.1, §6.2 and column A of §4** (~266 cells) were measured on streaks `magick -density N`
> **without `-units PixelsPerInch`**, I mean with him `pHYs` to `unidad=0`. Tesseract then
> **the resolution was invented** and with it changes her machetation analysis: about `escaneado_d4` with `psm 3` that's good **33,22 points** (84,56 % without declaring against 51,34 % declaring the true one), and even **47,15** in the whole.
>
> **The INSIDE comparisons of this report are maintained** —all their cells share header, just like the criterion of `CLAUDE.md` §3 for the milliseconds—. **What is NOT worth is crossing them with PaddleOCR, RapidOCR or EasyOCR**, that they are **immune to `pHYs`** (0,00 points, 18 of 18 rows): would compare a bad engine with three well fed.
>
> **A `k` or a `--psm` from here it is not transferred without declaring the three: `(psm, k, pHYs)`.**

**Task G3.** Build the three corpuss that `bench/k-por-motor.md` §9 leaves as open items: **B19** (a substitute `patologico_escaneado`, non-discrimination),
**B15** (an original 60–80 native dpi, to test floor 100 and
**B12** (realistic degradation: binding shadow, curvature and transparency of paper).

**Machine:** Windows 10, 12 threads, Python 3.11.9, ImageMagick 7.1.2 Q16-HDRI, Ghostscript 10.07, Tesseract 5.5.0. **Date:** 2026-08-22, 10:45–12:40.
**GPU: It has not been used and the lock has not been taken.** All this report is CPU:
`magick` to generate and `tesseract` to validate.
**Outputs:** `bench/salidas-corpus-d5/` (+ `MANIFIESTO.md` and `tablas.md`).
**Corpus new:** `corpus/pdf/{escaneado,patologico,realista}_d5*.pdf`,
`corpus/pdf/MANIFIESTO-d5.md`, `corpus/pdf/REFERENCIA-d5.txt`.

**Assessor: `bench/salidas-corpus-d4/ocr_eval_d4.py`, copied byte a byte** to
`bench/salidas-corpus-d5/ocr_eval_d4.py` (`sha256`
`350354b261aef60b018b196204648c4c27effc0683f93a4fbcb5f2d551a30d82`, identical to the original), invoked with `rid="d4"`. **`bench/scripts/ocr_eval.py` it has not opened or touched**: all the numbers in this report are blind to the tilds **CER with accents**.

**Not a millisecond published**, so there are no witnesses of noise: what is measured is CER, which is deterministic and was checked reproducing cells between tandas (§7.1).

---

## 0. Verdict, first

1. **MEASURED — the three corpuss exist and discriminate. Twelve PDF, 610 reference characters, native dpi verified reading PDF.** In the **90 cells** of validation (15 documents × 3 `--psm` × 2 languages) **there's not one cell to go 0,00 %**. The absolute minimum of the new corpus is **0,17 %** and the three canons move between **10,07 and 59,56 %**. It's the opposite of it `patologico_escaneado`, that
   I was **88 cells of 99 to zero**. *(§6)*
2. **MEASURED, and it is the main result — the floor 100 dpi of the current rule is INALCANCY ARITMÉTICAMENTE below 80 native dpi, and that costs 16,78 CER points.** `ppp_ocr = min(max(n, 100), n × 1,25)` apply the floor **before** of the ceiling: `n ≤ 80` the ceiling `n × 1,25` it's below 100 and cancel it.
   On `escaneado_d5b` (60 dpi natives) the rule orders **75 dpi** → **25,50 %**, when rasterization the **100** from the ground **8,72 %**. *(§2.2)*
3. **MEASURED — and where the floor YES acts, it does not help.** The only regime in which the floor decides is `80 < n < 100`, and in him `escaneado_d5a` (90 native dpi) worsens:
   **1,17 % a native dpi versus 2,68 % to the 100 which imposes the floor**. The actual optimal of the four documents is in **125 dpi**, not in 100. *(§2.3)*
4. **MEASURED, and it is the most correct finding to another report — the "rasterizer effect" 33 points `bench/k-por-motor.md` §6.2 It's not rasterizer:
   it's from the `pHYs` of the PNG.** The two PNGs have the **same `sha256` of raw pixels**.
   Write to the PNG of ImageMagick `-units PixelsPerInch -density N` **without touching a single pixel** reproduces the number of Ghostscript **in the 16 cells, to the hundredth**.
   On `escaneado_d4` with `psm 3` are **33,22 points** (84,56 → 51,34). *(§4)*
5. **MEASURED — Non-uniform lighting is the most powerful pathology of the five (74,67 points) and is INSERVIBLE to build a corpus.** Barrida in 7 points give a **switch**, not a gradient: 5,20 → 5,03 → **72,82** in a step 4 gray points, and then **he's not monotonous** (79,36 / 82,21 / 78,36 / 54,87). *(§3.2)*
6. **MEASURED — the POLVO is gradual, and it is what holds the staircase B19**:
   5,20 / 4,70 / 16,28 / 25,00 / 32,05 / 56,04 as he climbs `-attenuate` of the noise of impulse 0,045 to 0,35. *(§3.3)*
7. **MEASURED — two layers of degradation are worth nothing and a VA TO THE REVÉS**, like in `d4`: remove the sensor strips move **1,34 points** and **lower the gaussian noise 2,52**. The second reproduces the contraintuitive finding of
   `bench/corpus-d4.md` §3 on another document and other degradation. *(§3.1)*
8. **MEASURED — the three "realistic" degradations B12 they're on the pixel, with zero control.** Coating Shadow: Left/right luminance quotient
   **0,87 / 0,82 / 0,79 / 0,78** compared with **0,99** of `escaneado_d4`. Cure:
   residue **1,9 / 3,2 / 6,0 / 7,3 px** after taking the turn, compared with **0,4 px** of the control generated with `onda = 0` and **everything else identical**. Transparency: the white area of the lower master 1,00 to **0,92 / 0,86 / 0,80 / 0,74**. *(§5)*
9. **MEASURED — the reference is the same as that of `escaneado_d4`, intentionally.** 610 characters, 35 accented, four blocks of font size. The twelve new documents are comparable **cell** with the 396 of `bench/k-por-motor.md` and the 28 of `bench/corpus-d4.md`. *(§1)*

---

## 1. The design, and the decision that matters most: **not change the text**

`bench/k-por-motor.md` §9 he says he `k` is adjusted on four documents, which share page geometry and three come out of the same generator. The temptation is to fix it by changing everything. **It would be a mistake**: if they change the text, model and degradation, no difference of CER is attributable.

What is missing in the corpus **it's not text**: is **resolution** (B15), **pathology** (B19) and **physical degradation** (B12). So the text is left fixed:

| inherited from `d4`, without changing | it changes |
|---|---|
| the reference chain: **610 characters**, 35 accentuated, `ñ`/`Ñ`, `ü`, `¿`, `¡` | the **native dpi** (60/72/80/90 in B15) |
| the **four blocks** font size | the **font sizes** of B15 (26/18/13/9 pt instead 24/13/11/7) |
| the master page to 600 dpi, 3882×5376 | the **degradation recipes** (three new) |
| the evaluator `ocr_eval_d4.py` with `rid="d4"` | — |

`bench/salidas-corpus-d5/d5_texto.py` **it matters** `BLOQUES` of `d4_texto.py` and only reassigns sources and positions, so the reference **he can't** divergir: is literally the same object. Verified: **610 characters, 35 accentuated**.

**Why B15 needs different font sizes.** In `escaneado_d4`, to 200 dpi, the four blocks measure from em **66,7 / 36,1 / 30,6 / 19,4 px**, and the measured gradient falls among the 30,6 px (CER) 1,6–14 %) and the 19,4 px (58,7–75,1 %). The breaking point of this corpus is, therefore, **between ~20 and ~31 px de em**. A 72 dpi, 1 pt = 1 px: with sizes `d4` the four blocks would measure 24/13/11/7 px, **the four below
of the breakpoint**, and the document would be a wall — the same defect
`patologico_escaneado` seen on the other side 26/18/13/9 pt miden 26/18/13/9 px:
one on top, one right at the point and two below. **That's a building gradient**, and leave room for her to climb to 90 dpi (what the rule produces) move something.

---

## 2. B15 — the floor 100 dpi, first tested

### 2.1 The four points are not arbitrary: they are the four regimes of the rule

The current rule (`CLAUDE.md` pitfall 8) is
`ppp_ocr = min(max(n, 100), n × 1,25) × k(motor)`. Before measuring anything, **the arithmetic already says something that no one had written**:

| `n` (native dpi) | `max(n,100)` | `n × 1,25` | `min(...)` | who's the boss? |
|---:|---:|---:|---:|---|
| **60** | 100 | **75** | **75** | the ceiling ×1,25. **The ground doesn't act** |
| **72** | 100 | **90** | **90** | the ceiling ×1,25. **The ground doesn't act** |
| **80** | 100 | 100 | **100** | **empatan** |
| **90** | 100 | 112,5 | **100** | the ground. **Only regime in which he decides** |

> **The floor 100 dpi can only act in the strip `80 < n < 100`.** Below 80 the ceiling ×1,25 it is below the ground and it is overturned, because the `min` applied after `max`. **It is a consequence of the operators' COMMAND, not a decision.**

The four documents B15 fall one in each regime. **native dpi verified reading PDF with `pypdfium2`** (px wide of the embedded image ÷ page width in inches), not hand-declared: **60,0 / 72,0 / 80,0 / 90,0**.

### 2.2 The sweep: 64 cells, and how much the order of the operators costs

**MEASURED.** Tesseract, `spa`, ImageMagick Rasterizer, CER with accents.
The column **bold** is the one that produces the current rule.

**`--psm 3`**

| document | dpi nat | 60 | 72 | **75** | 80 | **90** | **100** | 125 | 150 | 200 | 300 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `escaneado_d5b` | 60 | 28,69 | — | **25,50** | — | 12,75 | 8,72 | **6,88** | 7,89 | 9,90 | 9,56 |
| `escaneado_d5` | 72 | — | 10,07 | 7,55 | — | **2,35** | 3,02 | 2,35 | **2,18** | 2,68 | 2,52 |
| `escaneado_d5c` | 80 | — | — | 12,92 | 2,52 | 2,01 | **1,34** | **0,84** | **0,84** | **0,84** | 1,51 |
| `escaneado_d5a` | 90 | — | — | 25,00 | — | 1,17 | **2,68** | **0,50** | 0,67 | 0,67 | 0,67 |

**`--psm 11`**

| document | dpi nat | 60 | 72 | **75** | 80 | **90** | **100** | 125 | 150 | 200 | 300 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `escaneado_d5b` | 60 | 25,34 | — | **17,79** | — | 13,76 | 8,56 | 8,56 | **6,21** | 9,40 | 8,72 |
| `escaneado_d5` | 72 | — | 10,23 | 7,21 | — | **2,35** | 1,85 | **1,85** | 2,52 | 2,85 | 2,35 |
| `escaneado_d5c` | 80 | — | — | 12,08 | 2,01 | 2,35 | **1,34** | **0,84** | 1,01 | 1,34 | 1,17 |
| `escaneado_d5a` | 90 | — | — | 11,58 | — | 1,17 | **1,51** | **0,50** | 0,67 | 0,84 | 0,67 |

**With all the letters:**

- **About an original 60 dpi the current rule leaves 16,78 CER points on the table** (`psm 3`: 25,50 % to the 75 dpi that orders, 8,72 % to the 100 with the floor
  `psm 11`, 9,23 points. **And it is not that the ground is poorly laid: it is that the formula prevents him from acting.**
- **Reordering the operators fixes it and it costs almost nothing.** With
  `ppp_ocr = max(min(n × 1,25, techo), 100)` —the last one—the four documents would go to the 100/100/100/100 dpi:

  | document | current rule | reordered | gain `psm 3` | gain `psm 11` |
  |---|---|---|---:|---:|
  | `escaneado_d5b` (60) | 75 dpi → 25,50 | **100 dpi → 8,72** | **+16,78** | **+9,23** |
  | `escaneado_d5` (72) | 90 dpi → 2,35 | 100 dpi → 3,02 | −0,67 | +0,50 |
  | `escaneado_d5c` (80) | 100 dpi → 1,34 | 100 dpi → 1,34 | 0,00 | 0,00 |
  | `escaneado_d5a` (90) | 100 dpi → 2,68 | 100 dpi → 2,68 | 0,00 | 0,00 |

  **Win until 16,78 points and loses at a lot 0,67.** *(PENDING to check with the other eight engines: here is only Tesseract, and the `--psm` it moves more than many `k`.)*
- **Get down is still costing, and here it costs more than in `d4`.** `escaneado_d5a` of 90 to 75 dpi: **1,17 → 25,00 %** (`psm 3`), **23,83 points**. `escaneado_d5c` of 80 to 75: **2,52 → 12,92 %**. In `d4` get down 200 to 100 coast 12,08; to these resolutions **the same relative reduction costs double**. It is consistent: a 60–90 dpi each pixel that is removed leaves from a `x` that already measures 5–7 px.

### 2.3 The floor, where it does decide, **it's not helping**

`escaneado_d5a` is the only document of the project in the regime `80 < n < 100`, that's the only one on the floor to decide something:

| `escaneado_d5a` (90 native dpi) | `psm 3` | `psm 11` |
|---|---:|---:|
| to **native dpi** (90) | **1,17** | **1,17** |
| to **100 dpi** (what imposes the floor) | 2,68 | 1,51 |
| to 125 dpi | **0,50** | **0,50** |

**The floor gets worse 1,51 points with `psm 3` and 0,34 with `psm 11` compared with nothing**, and the actual optimal is in 125. Honest reading is double and both parties matter:

> **The floor 100 can't act where he would have paid (n ≤ 80) and where he acts he doesn't pay (80 < n < 100).** Number of documents **is not 100: is ~125**, that on these four is the best or the best 6 of the 8 columns.
> **PENDING**: 125 it comes out of a single engine and four documents that share generator. It is not a constant for production; it is the following hypothesis to sweep.

### 2.4 Control says this is resolution, no noise

`d5_limpio` is the same page to 72 dpi **without any degradation** (without turning, without blur, without blur, `+level`, no noise, JPEG 95). **MEASURED: 6,21 % of CER** (`psm 3`,
`spa`), with blocks 0,00 / 0,00 / 0,00 / **30,99**.

Of the 10,07 % what do you give `escaneado_d5`, **6,21 are of the resolution alone** and 3,86 of degradation. **Without this control, the whole §2 it would be ambiguous.**

---

## 3. B19 — a pathological one that does discriminate, and two knobs that do not serve

`patologico_escaneado` gives **0,00 % in 88 of 99 cells** (`bench/k-por-motor.md`). A document that all engines solve perfectly does not measure anything. What follows is the complete process, including the two attempts that failed.

### 3.1 Abbredation: which of the five scan pathologies breaks the OCR

Starting from the first candidate who came out of the wall (92,62 % with `psm 3`), a pathology is extinguished every time. **MEASURED**, `spa`, ImageMagick, CER with accents:

| variant | what changes | `psm 3` | `psm 11` | Δ `psm 11` |
|---|---|---:|---:|---:|
| *(base)* | — | 92,62 | 86,41 | — |
| `abl_p5b_ilum` | lighting 58/68 → **85/90** | **17,28** | **11,74** | **−74,67** |
| `abl_p5b_imp02` | dust 0,10 → **0,02** | 42,45 | 35,40 | **−51,01** |
| `abl_p5b_niv12` | cross-check `24%,80%` → `12%,90%` | 82,89 | 66,28 | −20,13 |
| `abl_p5b_blur06` | desenfoque 1,0 → 0,6 | 66,61 | 71,31 | −15,10 |
| `abl_p5b_jq60` | JPEG 40 → 60 | 100,00 | 77,85 | −8,56 |
| `abl_p5b_sinray` | **without** sensor strips | 92,62 | 87,75 | **+1,34** |
| `abl_p5b_rui10` | gaussian noise 0,25 → 0,10 | 100,00 | 88,93 | **+2,52** |

**Three readings:**

1. **Non-uniformal illumination is dominant pathology: 74,67 points.** No one else comes near him.
2. **Sensor stripes are worth nothing: 1,34 points.** It is the pathology that most «sees» in a miniature and the least measured. **They are preserved in the recipe** because they cost zero and make the document more credible, but **they're not a variable**.
3. **Remove Gaussian noise Emerging: +2,52 points**, and the encoge file 174 KB a 156 KB. It's exactly the mechanism that `bench/corpus-d4.md` §3 measured on another document and other degradation: **noise acts as a shatter and forces JPEG to keep detail that if it does not collapse in flat blocks.** Second independent confirmation.

### 3.2 First step: the lighting. **FALLÓ, and that failure is the finding**

If the lighting is worth 74,67 points, it looks like the obvious edge to build a staircase 7 points with fixed powder in 0,045. **MEASURED:**

| vignette/light | `psm 3` | `psm 11` |
|---|---:|---:|
| 78/85 | 5,20 | 3,69 |
| 74/81 | 5,03 | 4,36 |
| **70/78** | **72,82** | **60,07** |
| 66/74 | 79,36 | 46,48 |
| 62/71 | 82,21 | 37,25 |
| 56/66 | 78,36 | 64,43 |
| 50/61 | 54,87 | 38,93 |

> **Lighting does not produce a gradient: it produces an INTERRUPTOR.** De 5,03 % to 72,82 % in a step **4 grey dots**, and then **he's not monotonous**: darker becomes better (54,87 % with 50/61 compared with 82,21 % with 62/71).

**That's what's expected, and that's why it's worth as a rule and not anecdote:** with global threshold type Otsu, illumination does not degrade the stroke, **moves the whole histogram** until binarization collapses. **The most powerful pathology is the worst one to build corpus**, and both have the same cause.

*(And it explains by the way why uneven lighting is the pathology that is most mentioned in the scan literature and the one that is worst studied with medium CER: on an entire document is binary.)*

### 3.3 Second attempt: the dust. **This is yes**

Lighting **fixed** in 78/85 —the good side of the cliff, where it remains a visible pathology but not a switch—and dust as the only variable. **MEASURED:**

| `-attenuate` of the impulse | `psm 3` | `psm 11` | goes to the corpus as |
|---|---:|---:|---|
| 0,045 | 5,20 | 3,69 | — |
| 0,080 | 4,70 | 5,87 | — |
| **0,120** | **16,28** | **10,74** | `patologico_d5a` |
| 0,180 | 25,00 | 18,12 | — |
| **0,250** | **32,05** | **14,60** | `patologico_d5b` |
| **0,350** | **56,04** | **31,88** | **`patologico_d5`** (canonical) |
| **0,500** | 49,33 | 53,02 | `patologico_d5e` (upper) |

Monotona in `psm 3` of 0,08 to 0,35 and with **51 tour points**. The dust wipes out a probabilistic way, which is just what a gradient needs.

**The canonical is `patologico_d5` (dust 0,35).** Complies with the success criterion `d4` stated before measuring, translated into the configurations here:

| demand | result | verdict |
|---|---|---|
| ≥1 configuration in the band 15–60 % | **6 out of 6**: 56,04 / 36,74 / 31,88 / 59,56 / 43,12 / 38,42 | **COMPLIANT** |
| ≥2 configurations separated by >10 points | `psm 3 eng` ↔ `psm 11 spa`: **27,68** | **COMPLIANT** |
| no configuration to 0,00 % | minimum **31,88 %** | **COMPLIANT** |

**`patologico_d5e` (dust 0,50) It's NOT harder than canonical with `psm 3`** (49,33 compared with 56,04) and it is with `psm 11` (53,02 compared with 31,88). It is preserved as a declared upper cot, but **the order of difficulty depends on `--psm`**: again the pair.

---

## 4. The "rasterizer effect", dismantled

This wasn't on the order, it came out of a routine check and **corrects a published figure**, so it goes whole.

`bench/k-por-motor.md` §6.2 I'm afraid that **the rasterizer is worth 33 CER points** in Tesseract: *«same geometry (1294×1716) and the same depth: Tesseract da 84,56 % from ImageMagick and 51,34 % from Ghostscript»*. By playing it, **the two figures went exactly the same** — 84,56 and 51,34, to the hundredth, with another harness and another agent.

But when comparing the two PNGs, something didn't fit:

```
magick_ppp200__escaneado_d4.png   sha256 de los píxeles crudos: 94cfdbda…
gs_ppp200__escaneado_d4.png       sha256 de los píxeles crudos: 94cfdbda…
```

**Pixels are identical bit to bit.** If pixels are identical, the difference can't be in them. What does differ is the header:

| | density declared | units |
|---|---|---|
| ImageMagick | 200 | **`Undefined`** |
| Ghostscript | 78,74 | **`PixelsPerCentimeter`** (= 200 dpi) |

**The minimum A/B — MEA.** `A` = the PNG of ImageMagick as. `B` = **the same PNG** with `-units PixelsPerInch -density N`, without touching a pixel. `C` = the Ghostscript.

| document | psm | A ImageMagick | **B ImageMagick + dpi** | C Ghostscript | B = C? | identical pixels? | A - C |
|---|---:|---:|---:|---:|---|---|---:|
| `escaneado_d4` | 3 | 84,56 | **51,34** | 51,34 | **yes** | **yes** | **+33,22** |
| `escaneado_d4` | 11 | 41,78 | 40,60 | 40,60 | **yes** | **yes** | +1,18 |
| `realista_d5b` | 3 | 37,92 | 23,66 | 23,66 | **yes** | **yes** | +14,26 |
| `realista_d5e` | 3 | 74,83 | 90,27 | 90,27 | **yes** | **yes** | **−15,44** |
| `realista_d5` | 11 | 27,01 | 18,29 | 18,29 | **yes** | **yes** | +8,72 |
| `realista_d5` | 3 | 31,71 | 25,17 | 25,17 | **yes** | **yes** | +6,54 |
| `patologico_d5` | 3 | 56,04 | 54,53 | 54,53 | **yes** | **yes** | +1,51 |
| `patologico_d5` | 11 | 31,88 | 32,55 | 32,55 | **yes** | **yes** | −0,67 |
| `patologico_d5b` | 3 | 32,05 | 31,04 | 31,04 | **yes** | **yes** | +1,01 |
| `patologico_d5b` | 11 | 14,60 | 12,75 | 12,75 | **yes** | **yes** | +1,85 |
| `escaneado_d5` | 3 and 11 | 10,07 / 10,23 | 10,07 / 10,23 | 10,07 / 10,23 | **yes** | **yes** | **0,00** |
| `escaneado_d5b` | 3 and 11 | 28,69 / 25,34 | 28,69 / 25,34 | 28,69 / 25,34 | **yes** | **yes** | **0,00** |

**16 of 16 cells: `B = C` exactly, and the identical pixels in the three columns.**

**And the mechanism, probed in execution and not deducted.** The `stderr` of Tesseract on the same raster 200 dpi:

```
A (unidades Undefined):        Estimating resolution as 403
                               Detected 36 diacritics
C (PixelsPerCentimeter):       Detected 51 diacritics
```

**Tesseract finds no valid resolution in the `pHYs`, the estimate 403 dpi about a raster 200, and with that it changes your machining analysis.** Diacritics detected pass from 36 to 51.

### 4.1 What's corrected and what's left standing

1. **Number of `k-por-motor.md` §6.2 is correct; your ATRIBUTION is not correct.** They're not 33 “Rasterizer” points: 33 points **writing or not writing the resolution on the head of the raster**. Ghostscript always writes it; ImageMagick, only if asked.
2. **And that makes a comparative problem a rule of a line.** It's free: `-units PixelsPerInch -density N` in the raster. **It goes in the engine adapter, next to the `k`.**
3. **But it is not “declaring always wins».** In `realista_d5e` with `psm 3`, declare density **gets worse 15,44 points** (74,83 → 90,27). As the `k` and like the device: **is of the pair (document, configuration)**. What does not allow discussion is the other: **not to declare it let Tesseract invent 403 dpi**, and an invented number is not a base line.
4. **The effect is null (0,00 in 8 of 8 cells) in the four documents under dpi.** Not because the rasterizer gives the same thing—the same in the twelve, the pixels are identical—but because of the 60–90 dpi the estimated resolution and the real one are close.

> **FileX candidate rule (R8):** *the adapter that delivers a raster to an OCR engine writes in inches in it. And no CER number is published without saying if it was carried.* **Means about Tesseract; PENDING in PaddleOCR, RapidOCR, EasyOCR and docling**, that receive arrays and not files and are probably immune —
> **which is the most important half of the check**, because it would mean that the Tesseract tables of the project are not comparable to those of others.

---

## 5. B12 — realistic degradation, measured in pixels

`bench/corpus-d4.md` §5.3 he left it written: *«A real scan adds a binding shadow, curvature and transparency of the paper, which are not here.»*

The recipe `realista` adds the three, **in the physical order**: the reverse is transparent on the master (sheet), then rotates and reduces, then comba (`-wave`, which moves vertically depending on `x`, which is like a linen is eaten near the loin, then the shadow of the inner chant is multiplied, and at the end noise and JPEG.

**Declaring a pathology without measuring it is the mistake that makes it useless
`patologico_escaneado`**, so all three of them check on the pixel (`sonda_degradacion.py`). **MEASURED:**

| document | shadow (lum. izq/der) | measured turn | **curvature (residuo))** | white area of the master |
|---|---:|---:|---:|---:|
| `realista_d5a` (wave 6) | 0,8707 | −0,52° | **1,9 px** | 0,9205 |
| `realista_d5b` (wave 12) | 0,8225 | −1,07° | **3,2 px** | 0,8603 |
| **`realista_d5` (wave 20)** | **0,7877** | +1,36° | **6,0 px** | **0,7991** |
| `realista_d5e` (wave 28) | 0,7790 | −2,14° | **7,3 px** | 0,7378 |
| **`abl_r5_sinonda`** (control, wave **0**) | 0,7877 | +1,51° | **0,4 px** | 0,7991 |
| `escaneado_d4` (none of the three) | **0,9879** | — | — | 0,7201 |

- **Shadow of binding: present and monotonous** (0,87 → 0,78) compared with **0,99** of
  `escaneado_d4`, that he doesn't have it.
- **Curvature: present and monotonous** (1,9 → 7,3 px) **and control closes it**: the same document with `onda = 0` and **everything else identical** (same shadow 0,7877, same white area 0,7991, same `sha256` configuration except the wave) da **0,4 px**.
- **Transparency: present and monotonous** (0,92 → 0,74) in an area that in the master is pure white.

**Two honest warnings about the probe, and the two are failures that must be declared:**

1. **The first version of the curvature probe did not meddle.** He looked for the darkest row by stripes and gave **200 px of false positive on `escaneado_d4`**, which is not checked, replaced by cross-linking of the ink profile.
2. **The second one, not at all: the spin also shifts the linearly with
   `x`** (to −4° and 900 px of travel, 63 px). The valid version is the third: **the residue after removing the straight**. AND **he's still saturating** on `patologico_d5` (dust 0,35: the correlation is attached to the illumination, not the line) and on
   `escaneado_d4` (−4° is departing from the search range ±60 px). **The rows of
   `patologico_*` and `escaneado_d4` of that column are NOT measured** and that's why they're not on the board.

### 5.1 The bending ablation, which goes backwards

`abl_r5_sinonda` compared with `realista_d5`, parameters except the wave. **MEASURED:**

| | `psm 3` | `psm 11` |
|---|---:|---:|
| `realista_d5` (wave 20) | **31,71** | 27,01 |
| `abl_r5_sinonda` (wave 0) | **89,77** | **21,14** |

**Taking the curvature down worse `psm 3` in 58,06 points and improvement `psm 11` in 5,87.** The
`psm 3` from Tesseract, he behaves like he's a member of the `k-por-motor.md` §6.1: is unstable on degraded documents, and its number cannot be read as "defication of the document». **The curvature, alone, is not the dominant edge of this recipe**;
shadow and transparency do move the result in a monotonous way.

---

## 6. Do you serve the three corpus criteria, one by one?

### 6.1 «It's not 0,00 % CER in all settings»

**MEASURED.** 15 documents × 3 `--psm` (3, 6, 11) × 2 languages (`spa`, `eng`), native dpi, ImageMagick. **90 cells.**

| document | dpi nat | min. of the 6 | max. of the 6 | route |
|---|---:|---:|---:|---:|
| `escaneado_d5b` | 60 | **25,34** | 38,09 | 12,75 |
| **`escaneado_d5`** | **72** | **10,07** | 25,17 | 15,10 |
| `escaneado_d5c` | 80 | **2,01** | 19,13 | 17,12 |
| `escaneado_d5a` | 90 | **1,17** | 12,58 | 11,41 |
| `patologico_d5a` | 200 | **10,74** | 42,95 | 32,21 |
| `patologico_d5b` | 200 | **14,60** | 44,63 | 30,03 |
| **`patologico_d5`** | **200** | **31,88** | 59,56 | 27,68 |
| `patologico_d5e` | 200 | **42,79** | 56,21 | 13,42 |
| `realista_d5a` | 200 | **0,17** | 11,24 | 11,07 |
| `realista_d5b` | 200 | **9,40** | 41,95 | 32,55 |
| **`realista_d5`** | **200** | **27,01** | 35,23 | 8,22 |
| `realista_d5e` | 200 | **36,07** | 76,85 | 40,78 |
| *(control)* `d5_limpio` | 72 | 6,21 | 22,48 | 16,27 |
| *(reference)* `escaneado_d4` | 200 | 41,78 | 84,56 | 42,78 |
| *(reference)* `escaneado_d4c` | 200 | 1,85 | 14,93 | 13,08 |

> **Zero cells to 0,00 % in the 90.** The minimum of the new corpus is **0,17 %** (`realista_d5a`, that is the easy step of your family and is for that).
> `patologico_escaneado` I was **88 cells of 99 to zero**. **COMPLIANT.**

### 6.2 «Produces a gradient: that the four font sizes give different figures»

**MEASURED**, breakdown by block, `psm 11`, `spa`, native dpi:

| document | title (24/26 pt) | subtitle (13/18) | body (11/13) | small letter (7/9) | monotonous? | config. de 6 with the 4 different |
|---|---:|---:|---:|---:|---|---:|
| `escaneado_d5b` | 0,00 | 0,00 | 5,77 | **74,65** | **yes** | 3/6 |
| **`escaneado_d5`** | 0,00 | 0,00 | 0,64 | **45,54** | **yes** | 4/6 |
| `escaneado_d5c` | 0,00 | 0,00 | 0,32 | **10,33** | **yes** | 4/6 |
| `escaneado_d5a` | 0,00 | 0,00 | 0,00 | **5,16** | **yes** | 4/6 |
| `patologico_d5a` | 8,00 | 41,86 | 5,45 | 20,19 | no | **6/6** |
| `patologico_d5b` | 24,00 | 9,30 | 9,94 | 27,23 | no | **6/6** |
| **`patologico_d5`** | 32,00 | 32,56 | 15,38 | **69,01** | no | **6/6** |
| `patologico_d5e` | 4,00 | 58,14 | 32,05 | **74,65** | no | **6/6** |
| `realista_d5b` | 8,00 | 4,65 | 7,69 | **37,56** | no | **6/6** |
| **`realista_d5`** | 24,00 | 16,28 | 24,04 | **65,73** | no | **6/6** |
| `realista_d5e` | 32,00 | 18,60 | 36,54 | **70,89** | no | **6/6** |

**Two different families, and we have to say so:**

- **B15 gives a gradient MONOTONO in the font size** —that is what it was asked for—but with only **three** different values `spa`: the title and the subtitle go out both 0,00. **With `eng` all four distinct results appear** (e.g.. `escaneado_d5`, `psm 3`,
  `eng`: 4,00 / 4,65 / 7,69 / 61,03), and that's why the column says 4/6. **COMPLIANT with matiz**: the gradient is real and monotonous, but to see it with four figures you have to use a configuration that already fails a bit in the big blocks.
- **B19 and B12 give the four different figures in the 6 of 6 settings**, but
  **no monotonous**: the subtitle (one line of 46 characters, 2,17 CER points by character) is noisy, and in `patologico_*` the vineyard is punished by position and not by size. **COMPLIANT**, and the nuance matters: in these two families the gradient is
  **space** in addition to the typographical.

### 6.3 «He's got his native dpi where you said he's got them»

**MEASURED** reading each PDF with `pypdfium2` (not hand-held):

| document | native dpi read | px of the embedded image | page width |
|---|---:|---|---:|
| `escaneado_d5b` | **60,0** | 388×531 | 465,60 pt |
| `escaneado_d5` | **72,0** | 465×636 | 465,00 pt |
| `escaneado_d5c` | **80,0** | 517×708 | 465,30 pt |
| `escaneado_d5a` | **90,0** | 582×801 | 465,60 pt |
| eight of the `patologico_d5*` and `realista_d5*` | **200,0** | 1294×1734–1782 | 465,84 pt |

**COMPLIANT.** (The four of them B15 have the page a few tenths of narrow point because the width in pixels is integer to a low dpi; it is a round effect of ±0,84 pt on 465,84 and does not change the calculated dpi.)

---

## 7. Reproducibility

### 7.1 Determinism, proven among tandas — MEASURED

There is no `n≥9` because it's not published for a while **the same entrance gives the same output in different tandas**, that's what it takes to get the figures above worth:

| control | result |
|---|---|
| **5 regenerated files** with the same parameters in different tandas | **same `sha256` of the `.jpg`** in the 5 (`patologico_d5a/b/·`, `realista_d5/e`) |
| `escaneado_d5` measured on **4 tandas** different | 10,07 / 10,23 four times |
| `escaneado_d4`, `psm 3`, `spa`, ImageMagick | 84,56 in two tandas — **and reproduces 84,56 of `k-por-motor.md` §6.2** |
| `escaneado_d4`, `psm 3`, `spa`, Ghostscript | 51,34 — **reproduces the 51,34 of `k-por-motor.md` §6.2 to the hundredth** |
| `escaneado_d4`, `psm 11`, `spa` | 41,78 — **reproduces the 41,78 of `k-por-motor.md`** |

**Three figures from another agent reproduced exactly with another harness.**

### 7.2 And an enlargement of the pitfall 22 — MEASURED

`CLAUDE.md` pitfall 22 he says he **PDF** ImageMagick is not reproducible and
**JPEG** yes, it is confirmed, and a third level is added: **the PNG Master is not either**.
Your `sha256` changed in **the eight executions** of the generator (six observed values:
(`d7419ae9…`, `749e8859…`, `8dee94a7…`, `61c1590f…`, `0f1cce69…`, `65ac94fc…`) while the derivatives were released **identical**. That is: **the difference is in the PNG metadata, not in the pixels**.

> **The checkable column of a `MANIFIESTO` of ImageMagick is the `sha256` the middle JPEG. The teacher PNG and the PDF are used to detect corruption, not to verify a regeneration.**

---

## 8. What does not solve, and what remains PENDING

- **All this report is Tesseract.** Nine OCR configurations sweep these twelve documents in the following order; until then, **any conclusions of the §2 on the ground 100 can be given for good for PaddleOCR, RapidOCR, EasyOCR or docling**. AND `k-por-motor.md` he's already measured that he `--psm` from Tesseract move 42,78 points:
  **the engine that validates this corpus is the most noisy.** **PENDING.**
- **The ~125 dpi §2.3 it's a hypothesis, not a number.** It comes from four documents that share generator and one engine. **PENDING**: sweep 100–150 with the nine.
- **The rule R8 candidate §4.1 is measured only where the engine reads a FICHERO.** PaddleOCR, RapidOCR and EasyOCR receive numpy arrays and should not see the `pHYs`.
  **If they are immune, the consequence is great: the Tesseract tables of the project are not comparable to those of the other engines unless the density is declared.**
  **PENDING, and it's the first thing to check.**
- **B19 does not cover unseven lighting as a graduable variable**, because §3.2 shows that it is not. Coverage is recorded as **present and fixed pathology** (78/85 in the four).
  A corpus that wants to measure robustness to lighting needs **local binarization** as variable, not the illumination as step. **PENDING.**
- **The curvature is not the dominant edge of the B12** (§5.1) and his ablation goes backwards with `psm 3`. Three realistic degradations should be separated into three clean ablations, as was done with the five pathological ones. **PENDING.**
- **`patologico_escaneado` It has not been touched or proposed to delete.** `patologico_d5*` it occupies its functional space; what to do with the old is another's decision.
- **The satura curvature probe** above ~3,5° with the dust and the spin ≥0,35 (§5). It's not good to audit `escaneado_d4` nor `patologico_d5`.

---

## 9. Rules of the order, fulfilled — and what failed

| rule | status |
|---|---|
| Write **only** in `corpus/pdf/{escaneado,patologico,realista}_d5*`, `corpus/pdf/MANIFIESTO-d5.md`, `corpus/pdf/REFERENCIA-d5.txt`, `bench/corpus-d5.md` and `bench/salidas-corpus-d5/**` | **Met.** Nor `filex/`, nor `bench/scripts/`, no `.md` teacher, or directories of other agents, or the ten PDFs that already existed |
| Don't do it `git add` nor `git commit` | **Met.** Nothing versioned |
| **DO NOT touch the GPU or take the lock** | **Met.** `magick` and `tesseract` are CPU; the lock file was not opened |
| Shared, copied and unmodified harnesses | **Met.** `ocr_eval_d4.py` and `d4_texto.py` copied **byte a byte** (`sha256` identical, verified); `gen_corpus_ocr.sh`, `gen_corpus_d4.py`, `ocr_eval.py`, `mcp_probe*.py` and `referencia.json` **neither open nor modified** |
| Say **what a accentuated evaluator** is used | **Met.** `bench/salidas-corpus-d4/ocr_eval_d4.py`, `rid="d4"`, `sha256` in the head of this report and in the `MANIFIESTO` |
| `-seed` fixed in all `+noise` | **Met.** `magick -seed 20260822` in the 4 recipes. Checked with 5 regenerated files: same `sha256` of `.jpg` |
| Disposable work directory, list before and after | **Met.** `cwd=TMP` in **all** the invocations of `magick`, `gs` and `tesseract`; the census of the root of the repository says **«new files NOT ordered: none»** in the **eight** generator executions |
| `stdin=DEVNULL` and explicit timeouts | **Met.** The two of you in the 100 % of the invocations (300 S for `magick`, 600 S for `tesseract` and `gs`). No process hanging |
| OCR language by **white list** (pitfall 18) | **Met.** `IDIOMAS = ("spa", "eng")` and `SystemExit` outside of her. `TESSDATA_PREFIX` to `C:\Program Files\PDFgear\tessdata` |
| Check that you `.pdf` they're going for LFS | **Met.** `git check-attr filter` says `lfs` in the **12** |
| Two trouble attempts, then document | **Met.** See below |
| Delete the large intermediates, let `MANIFIESTO` | **Met.** **157,3 MB** deleted (`img/` and `tmp/`); the preserves of the `.json`, the **220 OCR outputs** in `texto/` and records |
| Do not version regenerable binary outputs | **Met.** In the corpus van 12 PDF, **1,69 MB total**, which are the product ordered |

### What failed, with the exact error

1. **`gray210` is not a valid color in this build by ImageMagick.**
   `magick.exe: no decode delegate for this image format 'gray210' @ error/constitute.c/ReadImage/753`. Names `grayNN` are **percentages (0–100)**, non-value 0–255. Corrected to `gray84/88/92`. Cust: a regeneration.
2. **First step-by-step attempt B19: cliff.** Move light and dust at once gave 5,87 % → 91,78 % in a step. **Documented as a measure (§3.2) instead of insisting**, and solved with one single edge to the second attempt.
3. **The curvature probe failed twice before measuring something.** First by bad statistician (argmin of the darkest row: 200 px of false positive on a paper without curve; then to confuse twist with curvature. The third version —resid after removing the straight— **yes, I am**, and validated with a purpose-generated control (`onda = 0` → 0,4 px). **It's still saturating** in two cases, declared in §5.
4. **The family B15 does not give the four figures of gradient in `spa`**, only three (title and subtitle tie to 0,00). It is a real limitation of design: a 72 dpi with 26 title st, the big block is easy. It is declared in §6.2 instead of making her up.

---

## 10. Files

Everything in **`bench/salidas-corpus-d5/`**, with `MANIFIESTO.md`:

| file | description |
|---|---|
| `d4_texto.py`, `ocr_eval_d4.py` | **copies byte a byte** of `bench/salidas-corpus-d4/`. They matter, they don't change |
| `d5_texto.py` | the two models (`m200` inherited from `d4`, `m72` for low dpi `BLOQUES` of `d4_texto` |
| `gen_corpus_d5.py` | generator: 3 recipes, 12 candidates for the corpus, 7 ablations, 13 sweeping points |
| `tess_lote_d5.py` | Tesseract bank: rasteriza (ImageMagick or Ghostscript), OCR with white language list, evaluates |
| `sonda_densidad.py` | A/B of §4: PNG itself with and without declared density |
| `sonda_degradacion.py` | §5: shadow, curvature (residue) and transparency, measurements on the pixel |
| `manifiesto_d5.py` | read the native ppps of the PDF, calculate `sha256` and write `corpus/pdf/REFERENCIA-d5.txt` |
| `tablas_d5.py` → `tablas.md` | the **seven** complete tables, including those not included here |
| `json/` | 13 results files: **266 cells of OCR** in nine tandas, but the candidates and the two probes |
| `texto/` | the **220** verbatim outputs of OCR |
| `logs/` | records of generational shelves |

And in **`corpus/pdf/`**: `escaneado_d5{,a,b,c}.pdf`, `patologico_d5{,a,b,e}.pdf`,
`realista_d5{,a,b,e}.pdf`, **`MANIFIESTO-d5.md`** and **`REFERENCIA-d5.txt`**.
