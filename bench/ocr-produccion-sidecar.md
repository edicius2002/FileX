# Worker recycling costs in the production OCR sidecar

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/ocr-produccion-sidecar.md)

**Agent G5 · 2026-08-28 · orders B26 and B11** Outputs and harnesses: `bench/salidas-ocr-produccion/` · Report: this file.

---

## 0. What to take

1. **MEASURED — the jam is reproduced in 2 of 3 engines, and the third is immune.** A folio of 4,35 Mpx leaves **EasyOCR** in +4 442 MiB on its basis and **PaddleOCR** in +3 048, **and there they stay**: five pages 1,25 Mpx later, with 20 s of waiting among them, the five readings fall within **±43 MiB**, that is the background noise measured (§3.1). **RapidOCR ONNX is not stuck**: changes from +945 to +1 457 and **he's not back
   grow up with a folio of 8,88 Mpx**.
2. **MEASURED — and the variable is not the one that said the slope. It is not the number of pages or the megapixels accumulated: it is the megapixel of the MAYOR document.** Twenty pages of 1,25 Mpx followed —24,97 Mpx accumulated— leave the VRAM **flat**: the three motors tour 20 cells are of **39, 41 and 42 MiB**, and the slope per page is **+0,05 to +0,43 MiB**. A count of accumulated pages or megapixels **no
   predicts nothing**.
3. **MEASURED, and this REFUTES one of the three outputs that proposed `k-por-motor.md` §6.3:
   «process in ascending order of size» is the PEOR order.** Getting to the same folio 8,88 Mpx on the stairs (0,55 → 1,25 → 2,22 → 4,35 → 8,88) EasyOCR Retains **9 646 MiB**;
   coming **direct**, **4 296**. **×2,25 and +5 350 MiB on the way, with the same major document.** PaddleOCR: 6 626 compared with 4 887, **×1,36**. RapidOCR: **×0,98**, I mean, nothing. **The sign is preserved in a second independent batch** (poison and control phases of the A-stage: +3 354 and +1 124 MiB), which is what the pitfall demands 36.
4. **MEASURED — Recycle the process costs 4,08 (RapidOCR)), 6,74 (EasyOCR) and 7,05 (PaddleOCR)**, n=9 with a repeat process and the first discarded 0,31 / 0,75 / 0,31 s per page, **recircify each 13, 9 and 23 pages fold the cost**; to stay in a +10 % each one needs to be recycled **131, 90 and 229 pages**.
5. **MEASURED — the recycling criterion has to be VRAM LIBRE, and a formula comes out of a line by motor.** The cost itself is linear in the megapixels of the document:
   **1 080 MiB/Mpx (EasyOCR, r2=0,957)**, **719 (PaddleOCR, r2=0,9995)** and **109 (RapidOCR, saturated)**. With the 6 000 Free MiB than the `GPU_GUARD` demands, that gives
   **4,50 Mpx for EasyOCR and 7,37 for PaddleOCR** — and **a A4 to 300 dpi are 8,70 Mpx**, so the limit is already dead in the normal case.
6. **MEASURED — the criterion of the milestone 6 It is NOT achievable as it is written, and not by number: by form.** «The VRAM peak does not exceed ~8,7 GB with two more NVENC resident models means that the peak is function of **which models are loaded**.
   The measure says it is the function of **document greater than that process has seen** and the
   **road**. With `large-v3` + RapidOCR + NVENC total outputs **10,0 GB**; with PaddleOCR on a folio 8,88 Mpx, **12,4 GB**, I mean the whole card. §6 proposes the rewriting, with the three straights in.
7. **MEASURED — B11 and balance is applied 14 best / 3 equal / 3 worse than 20 documents** (metric **`acentos`**, `bench/scripts/ocr_eval.py`). Reproduction of the two regressions `ppp-y-normalizacion.md` §4 declared (`d4a` +5,90 compared with his +5,87;
   `d4f` +1,00 compared with +1,01) **and finds a third, greater than both of you**:
   `realista_d5e` **+7,40**, on a document that his corpus did not include. **The previous track is still accessible with `RO_LEGADO=1`.**
8. **MEASURED — and B11 resolves B26 step by step.** The engine that the A/B chooses is the only one of the three that **never needs to be recycled by VRAM**. The sidecar stops needing a recycling policy when the engine has its own roof; it needs it, and face, when it doesn't have it.
9. **MEASURED — a field of traceability of two published reports is garbage.** The weight probe of `ocr_lote_pn.py` and `ocr_lote_km.py` returns
   `ch_PP-OCRv4_det_mobile.onnx` in **the 10 configurations `salidas-ppp-norm/json/` and in the 6 of `salidas-k-motor/json/`**, including PP-OCRv5 and PP-OCrv6, because it seeks for regular expression within `session.model_info`, that **is not the loaded model but the whole CATALOGUE** and starts with PP-OCRv4. The good, probe, is `session.session._model_path`. **Does not invalidate any CER** —model
   order was recorded—but the field that said which one was loaded **he never said the truth**.
10. **MEASURED — “draft in 3,7 instead of 18,4» it's no longer worth, and the difference has been shrinking.** Measured **paired, in the same batch**: RapidOCR v6 small + R6 start
    **4,085 s** and PaddleOCR in **7,048**. Are **×1,73**, no ×5. The 18,4 s do not reproduce.

**PENDING, AND THEY SAY AT THE beginning:** all VRAM is measured with **one base document** (`escaneado_d4`) in the back, in the **a** card and **a** version of each engine; and the MiB/Mpx linear model is adjusted over **five** points per motor.

---

## 1. How it was measured

### 1.1 GPU lock, which is the agent's responsibility and not the harness's

`CLAUDE.md` leaves it written **0 of 15 test harnesses `.py` take the lock**. That's not the job here, but it's not the order **not repeated**: the five harnesses `.py` of this report is invoked **always** from a `.sh` that makes `source bench/lib/harness.sh` and wraps the entire batch in `gpu_acquire … gpu_release`, with `trap` output.
`bench/lib/harness.sh` it's been a bit more than a half-haul **used and unpublished**.

| batch | script | what it measures | lock |
|---|---|---|---|
| A | `run_a_veneno.sh` | the jam (phase `veneno`) and its positive control (phase `control`) | yes |
| B | `run_b_b11.sh` | A/B RapidOCR configuration, 21 documents, n=9 | yes |
| C | `run_c_frio.sh` | cold start, 8 configurations × n=10 processes | yes |
| D | `run_d_criterio.sh` | phases `repetido`, `ascendente` and `directo` | yes |
| E | `run_e_verif.sh` | verification of the instrument (CPU, without GPU) | not applicable |

**`timeout` explicit in the 5 engine invocation templates of the `.sh`**, that cover the **100 runs** of this round (98 of `sidecar_op.py` and 2 of
`ocr_motor.py`). No process was left hanging.

### 1.2 The two witnesses, with their own respect

Every cumshot measures **drift** (monohile loop) and **level** (median of 5 `ffprobe -version`) at the beginning and at the end, and label `limpia`/`SUCIA` threshold 1,30 the process witness is in the lead **own top of 20 s** and if it's exhausted, return the cap and the batch comes out `SUCIA`: a witness who can lay down the measurement is not a witness.

**Result: 7 of the 98 cumshots `sidecar_op.py` they're out `SUCIA`.** Six are loose cells of C-size —`C_easyocr_cpu_i2`, `C_paddleocr_cpu_i5`, `C_ro5mob_def_cpu_i4` and
`_i7`, `C_ro6small_R6_cpu_i2`, `C_ro6small_R6_cuda_i6`, with drift 1,18-1,40 or level 1,36-1,45— and **they are not discarded**: the C-sizes **medians 9**, that is precisely the defense against a noisy cell
**`D_paddleocr_ascendente`** (drift 1,42), and that is a published row: it is accepted because its VRAM series falls in the straight to **r2=0,9995** and the measured effect —6 626 MiB—is two orders of magnitude greater than the observed VRAM noise (41 MiB in 20 cells).
**Your times are not used at all.**

**And a defect of its own that must be declared: `ocr_motor.py` He's not wearing both witnesses**, and the B-size (A/B of B11) they have not been added because it is shared harness and enlarged your contract is a change apart. **Honest Consequences: the CERs §7.2 they are determinists and they do not depend on noise, but milliseconds of §7.3 are of a single count without witnesses and only count as a relative figure within it.** Remains **PENDING**.

### 1.3 The watch, before chronomerate

`time.get_clock_info` in each cumshot: `perf_counter` gives **1e-07 s** and `time` gives
**0,015625 s**. Everything that cronometra here uses `perf_counter`; the tic 15,625 ms
`time.time()` it would have been the 5 % of a RapidOCR page.

### 1.4 The CER metric, declared

**`bench/scripts/ocr_eval.py`, metric `acentos`** —the canonical from the 2026-08-28—,
**imported, not copied**. `evaluar()` returns `metrica` in each cell and the evaluator of this report spreads it to each row of the balance §7 they're wearing a haul **a decimal**, that's what it is `ocr_eval.py` public; tables `ppp-y-normalizacion.md` they're two because they're producing them `ocr_eval_d4.py`. **When comparing the two, the difference ±0,05 it's rounded.**

Two references, and are not interchangeable: the **legacy** of 79 characters (without a single diacritic, step 1,27 points by character) and **`d4_texto.BLOQUES`**, 610 characters with tildes, step 0,17. Each row publishes which one used.

### 1.5 The constants declared

- **Entrance route: RUTA** in the three engines, the pitfall 30 says it's worth it 12,58 points; here is a **constant** of the entire report, not a variable.
- **Rasterizer: Ghostscript 10.07**, `pnggray`, a single engine (ImageMagick delegates in it). **No declaration `pHYs`**, and omission is deliberate: the three engines of this report are immune (pitfall) 29).
- **Fixed** in each cumshot (pitfall 11). VRAM's tandas are all
  `cuda`; the C-sizes both and says it in the name.
- **native dpi** in the corpus de B11, from the `MANIFIESTO-d4.md` and `MANIFIESTO-d5.md`.
  **No rule applies R1 intentionally**: the variable of the A/B is the pair (checkpoint, normalization) and the dpi have to be constant between the two branches.

### 1.6 The desktop base of these tandas — important caveat

`CLAUDE.md` documents that the desk occupies **3 292–3 448 MiB**. **In these tandas I occupied 1 175–1 864 MiB** (read when starting each process). All the figures in this report are **`delta` on the basis of the process itself**, so the engine's own cost is comparable; **but the absolute margin is not, and that matters §6**: the most expensive cell of all (EasyOCR, 9 646 MiB of its own cost) **I wouldn't have** with base
documented — 3 448 + 9 646 = 13 094 MiB on a card 12 288.

---

## 2. B26 · The jam, reproduced and controlled

**Design (phase `veneno`):** 3 pages 1,25 Mpx → **1 folio of 4,35 Mpx** → 5 pages 1,25 Mpx **with 20 waiting among them** → 1 folio of 8,88 Mpx → 1 page 1,25 Mpx. The phase `control` is identical **without the folio 4,35**: without that positive control, a "does not return memory" means nothing (pitfall 36).

All cells returned text and **no mistake** — the error of each cell is recorded precisely because an empty output and a process that did not break out are similar (pitfall 25).

### 2.1 With the Big Folio — MEASURED, `delta` on the basis of the process

| step | Mpx | note | RapidOCR | PaddleOCR | EasyOCR |
|---:|---:|---|---:|---:|---:|
| 1-3 | 1,248 | before | 689 → **945** | 977 → **1 106** | 1 190 → **1 233** |
| 4 | **4,352** | the big folio | **1 457** | **3 048** | **4 442** |
| 5-9 | 1,248 | later, with 20 each | 1 457 · 1 516 · 1 480 · 1 480 · **1 454** | 3 048 · 3 048 · 3 089 · 3 091 · **3 048** | 4 442 · 4 442 · 4 485 · 4 442 · **4 442** |
| 10 | **8,882** | the major folio | **1 454** | **6 710** | **8 145** |
| 11 | 1,248 | after | 1 454 | 6 710 | 8 104 |

**The five readings of the passage 5 to the 9 are the find:** among them **80 seconds of waiting distributed**, and five of each engine fits **±43 MiB** — I mean, on a peak 3 048 and 4 442 MiB, **the assignor returns nothing distinguishable from the noise**.
Reproduces `k-por-motor.md` §6.3 with another harness and other corpus. *(That report was written as "not a single MiB in 24 samples”; with the background noise measured here, the defendable is “nothing above the top of the ±43 MiB» — §8.3.)*

**And what that report did not separate: RapidOCR does not get stuck.** Your +1 457 after the folio 4,35 Mpx **it's the same +1 454 after the 8,88** — it doesn't grow because **he doesn't see** the entire folio: `Global.max_side_len: 2000` cut it before the detector. Its roof is not a steel policy: it is a motor property.

### 2.2 Without the Big Folio — Positive Control

| step | Mpx | RapidOCR | PaddleOCR | EasyOCR |
|---:|---:|---:|---:|---:|
| 1-8 | 1,248 (eight in a row) | 680…**926** | 937…**1 110** | 1 185…**1 129** |
| 9 | **8,882** | **1 436** | **5 586** | **4 791** |

**Eight pages in a row leave the VRAM where it was** —EasyOCR even **drops** of 1 226 to 1 129—, so what moves it is not to process, it is to process **something big**.

And comparing the two tables appears the second finding, which §3.3 isola: the **same** folio of 8,88 Mpx lets **8 145 MiB** if it happened before, 4,35 and **4 791** otherwise.

---

## 3. B26 · How variable it grows — the four questions

### 3.1 With the number of pages? — **NO**

Phase `repetido`: the **same** page 1,248 Mpx, **20 times**, without waiting.

| engine | pages | Mpx accumulated | delta 1.ª | delta 20.ª | **route** | miB/page |
|---|---:|---:|---:|---:|---:|---:|
| EasyOCR | 20 | 24,968 | 1 187 | 1 187 | **42** | **+0,05** |
| PaddleOCR | 20 | 24,968 | 936 | 1 147 | **41** | **+0,43** |
| RapidOCR | 20 | 24,968 | 689 | 949 | **39** | **+0,27** |

*(The step of the 1.a la 2.a cell is the initial engine reserve; the stationary regime starts in 2.a and the slope is adjusted on it.)*

**A page counter does not serve as a recycling criterion**: at this rate would require more **twenty** pages for EasyOCR to retain what it holds with **a** folio of 4,35 Mpx.

### 3.2 With the megapixels accumulated? — **NO, AND IT'S THE SAME BOARD**

The same 20 steps accumulate **24,968 Mpx**, almost three times the folio of 8,88 that does move 4 000 MiB. The VRAM doesn't know. **The accumulated megapixels are not a magnitude of the assignor.**

### 3.3 With the MAYOR document megapixels? — **Yes, with linear scaling**

Phase `ascendente`, a process by motor: 0,550 → 1,248 → 2,221 → 4,352 → 8,882 Mpx.

| engine | series (Mpx → MiB) | **MiB/Mpx** | ordered | r2 |
|---|---|---:|---:|---:|
| EasyOCR | 0,55→682 · 1,25→1 636 · 2,22→3 298 · 4,35→6 571 · 8,88→**9 646** | **1 080** | 641 | 0,9571 |
| PaddleOCR | 0,55→608 · 1,25→1 118 · 2,22→1 830 · 4,35→3 236 · 8,88→**6 626** | **719** | 202 | 0,9995 |
| RapidOCR | 0,55→556 · 1,25→688 · 2,22→944 · 4,35→1 456 · 8,88→**1 456** | 109 | 643 | 0,7581 |

**PaddleOCR is linear to r2=0,9995 about five points and one factor 16 size.** The bad r2 of RapidOCR **it's not noise: it's saturation** — their first four points are linear (109 MiB/Mpx does not describe anything, the straight is a loose top of the top
**it's not moving**, because he cuts to the 2 000 px makes it 4,35 and 8,88 Mpx be the same array. **For RapidOCR the correct model is not a straight: it is `min(recta, 1 526)`.**

**And the operating notice:** in that EasyOCR cell **728 MiB free of 12 288** and
**returned text without making any mistakes**. It is exactly the fault mode that the project already had scored, this time with the margin measured.

### 3.4 And with the WMA? — **Yes, which refutes the open hypothesis**

Phase `directo`: the folio 8,88 Mpx **twice in a row**, without passing through the middle, it is the corner that was missing the factorial: without it cannot be attributed if the VRAM fixes the maximum seen or **also** the way.

| engine | in the staircase (MiB) | (MiB)) | difference | ratio |
|---|---:|---:|---:|---:|
| **EasyOCR** | **9 646** | **4 296** | **+5 350** | **×2,25** |
| **PaddleOCR** | **6 626** | **4 887** | **+1 739** | **×1,36** |
| RapidOCR | 1 456 | 1 487 | −31 | ×0,98 |

**Independent replica, required by the pitfall 36** (a difference between two totals needs the sign to be kept in another batch `veneno` and `control` of the A-shot measure the same with another path —8,88 Mpx **with** and **without** a 4,35 and they give:

| engine | after 4,35 (MiB) | without him | difference | same sign? |
|---|---:|---:|---:|---|
| EasyOCR | 8 145 | 4 791 | **+3 354** | **yes** |
| PaddleOCR | 6 710 | 5 586 | **+1 124** | **yes** |
| RapidOCR | 1 454 | 1 436 | +18 | irrelevant (ruido: 39-42 MiB) |

**Consequences, and it's a rebuttal:** `k-por-motor.md` §6.3 proposed three outputs —*«or processes in ascending order of size, or budgeted the VRAM by lot, or recycle the process»*—. **The first one is the worst of the three.** Processing in ascending order makes the assignor see all the intermediate sizes and not reuse any: it costs **+5 350 MiB in EasyOCR** compared with going straight to the elder, if you have to order the lot, the order that
it's out of this measure **descendant**, non-in ascendant — the big block first, and the rest fits in the already reserved.

---

## 4. B26 · How much it costs to recycle, and every page goes on

### 4.1 The cold start — 8 configurations, a process by repetition

n=10 processes by configuration, **the first one discarded** (Windows Defender inflates the first startup, pitfall 7), medians of the 9 other. Measure the cold start
**inside** of a long life process does not measure it: that is why it is a process for repetition.

| configuration | n | import s | construction s | **cold s** | 1.a page ms |
|---|---:|---:|---:|---:|---:|
| RapidOCR v6 small +R6 · **cpu** | 9 | 3,613 | 0,374 | **3,987** | 1 206,0 |
| RapidOCR v6 small +R6 · cuda | 9 | 3,575 | 0,537 | **4,085** | 1 038,5 |
| RapidOCR v5 mobile def. · cpu | 9 | 3,810 | 0,398 | **4,194** | 1 262,1 |
| RapidOCR v5 mobile def. · cuda | 9 | 3,657 | 0,715 | **4,308** | 961,6 |
| PaddleOCR · cpu | 9 | 3,681 | 2,018 | **5,646** | 4 723,5 |
| EasyOCR · cpu | 9 | 4,379 | 2,190 | **6,583** | 5 730,0 |
| EasyOCR · cuda | 9 | 4,363 | 2,354 | **6,743** | 1 061,2 |
| PaddleOCR · Cuda | 9 | 4,073 | 2,956 | **7,048** | 848,5 |

Three things that only see each other when they break down:

- **The `import` dominate: 3,6 to 4,4 of the 4 to 7 totals.** It is cost of Python and native libraries, not of the pesos. A sidecar that recicle **forkeando** a process already imported would save the long half of the cost; on Windows there is no `fork`, so **that's a slope with a name**, not a solution.
- **The model's construction separates the engines much more than the import:** 0,37-0,72 s in RapidOCR compared with 2,0-3,0 in PaddleOCR and EasyOCR. **×5,5.**
- **Recycle on CPU is cheaper than on GPU** for the three (no need to reserve context CUDA), but the first page costs **×4,5 to ×5,6** more. The CPU only compensates if the sidecar processes **a** page by process, which is the case of the CLI.

### 4.2 The amortization

Stationary regime taken from the phase `repetido` (20 cells, without the first):
RapidOCR **310,8 ms**, PaddleOCR **307,9 ms**, EasyOCR **750,4 ms** per page 1,25 Mpx on GPU.

| engine | cold s (GPU) | m/page | pages for **+10 %** | +25 % | +50 % | **+100 %** |
|---|---:|---:|---:|---:|---:|---:|
| RapidOCR | 4,08 | 310,8 | **131** | 53 | 26 | **13** |
| PaddleOCR | 7,05 | 307,9 | **229** | 92 | 46 | **23** |
| EasyOCR | 6,74 | 750,4 | **90** | 36 | 18 | **9** |

**How you read:** recircify each 13 pages fold the cost of RapidOCR; recycle each 131 he's a big fan 10 %. **And the number you decide is not this:** with PaddleOCR, **a** page 8,88 Mpx forces to recycle, and no "every N-page" policy would have seen it coming. The page counter is a bad criterion also around here.

---

## 5. B26 · When to Recycle — the three criteria, measured

| criterion | predicts the jam? | cost of measuring it | verdict |
|---|---|---|---|
| **number of pages** | **No.** 20 pages move 39-42 MiB; **a** big page moves 4 000 | 0 | **discarded** |
| **Mpx accumulated** | **No.** 24,97 Mpx accumulated < 1 folio of 8,88 | 0 | **discarded** |
| **Mpx of the document major seen** | **Yes**, and with straight (r2 0,957 / 0,9995) | 0 (is known before processing) | **serves for ADMITIR** |
| **Total free VRAM** | **Yes**, it's the real state | ~30-60 ms `nvidia-smi` | **serves to DECIDIR** |

**The last two do not compete: they combine, and each one makes a half.** The free VRAM says how much is left **now**; the linear model predicts the cost **the following page**, and that's known **before** to process it, which is the only thing that allows to avoid the jam instead of discovering it **by PID is not observable** in this machine (pitfall 31): the total is the only thing there is.

### 5.1 The rule, with its numbers

```
antes de cada página:
    coste_previsto = ordenada[motor] + pendiente[motor] * mpx_pagina     # MiB
    if coste_previsto + MARGEN > vram_libre_total():
        reciclar_proceso()          # 4,1-7,0 s, medido en 4.1
        # y si aun asi no cabe, el documento no cabe en esta maquina: se
        # rechaza o se baja de ppp. Reciclar dos veces seguidas no ayuda.
```

| engine | ordered by MiB | MiB/Mpx | tope of its own | Mpx admissible with 6 000 Free MiB | with 4 000 | with 2 000 |
|---|---:|---:|---:|---:|---:|---:|
| EasyOCR | 641 | **1 080** | none | **4,50** | 2,65 | 0,80 |
| PaddleOCR | 202 | **719** | none | **7,37** | 4,59 | 1,80 |
| RapidOCR | 643 | 109 | **1 526 MiB** | without practical limit | without limit | without limit |

*(security margin 500 MiB. The 6 000 MiB is not an invented number: it is the abortion threshold `GPU_GUARD`.)*

**And the reference size that is needed to read the table: a A4 rasterized to 150 dpi are 2,18 Mpx; a 200 dpi, 3,87; to 300 dpi, 8,70.** That is: **with EasyOCR and 6 000 Free MiB, a A4 to 300 dpi no longer enters**, and with 4 000 free doesn't come in 200 dpi. With RapidOCR any enters.

### 5.2 And the conclusion of architecture, corrected

The rule that `k-por-motor.md` left written without number:

> *«the OCR sidecar cannot be a long life process with arbitrary-size documents»*

**MEASURED, it is still true, and now you can say better: it is a rule FOR ENGINE, not of steel.** With RapidOCR ONNX + PP-OCRv6 small the process can live indefinitely — your VRAM roof is **1 526 MiB** for any document measured to 8,88 Mpx—and
**never needs to be recycled by memory**. With PaddleOCR or EasyOCR you need, it costs
**7,05 / 6,74 s** every time, and the decision has to be made **before** of each page.

---

## 6. B26 · What's wrong with the milestone 6

**The current approach** (`PLAN-ORQUESTADOR.md`, milestone 6):

> *«models are downloaded by inactivity and the peak of VRAM does not exceed the ~8,7 GB with two more NVENC resident models»*

### 6.1 Is it achievable? — depends on the engine, and with two of three NO

Budget with the published figures of the project (written **3 448 MiB** in its worst case measured; NVENC 4K **743**; whisper `large-v3` **4 525**, `distil-large-v3` **1 847**) and the cost of OCR measured here:

| stage | desk | model 1 | OCR | NVENC | **total** | ≤ 8,7 GB? |
|---|---:|---:|---:|---:|---:|---|
| distil + **RapidOCR** + NVENC | 3 448 | 1 847 | **1 526** | 743 | **7 564** | **yes** (7,4 GB) |
| `large-v3` + **RapidOCR** + NVENC | 3 448 | 4 525 | **1 526** | 743 | **10 242** | **no** (10,0 GB) |
| distil + **PaddleOCR** @8,88 Mpx + NVENC | 3 448 | 1 847 | **6 626** | 743 | **12 664** | **no: it doesn't fit on the card** |
| **EasyOCR** @8,88 Mpx on the stairs, **only** | 3 448 | — | **9 646** | — | **13 094** | **no: it doesn't fit on the card** |

**The last row is the one that closes the question.** With **a** model, **without** NVENC and
**without** second resident, EasyOCR on a folio a 300 dpi **it's no longer possible** with the documented desktop base. Here coupon per 728 MiB **'Cause that day the desk was occupied 1 742 MiB instead of 3 448**.

### 6.2 Why do you have to rewrite it, and not just lower the number

The criterion assumes that **VRAM peak is a property of the resident model set**. The four measures §3 they say it's not:

- **does not depend on how many pages the process takes** (§3.1: 39-42 MiB in 20 pages),
- **yes, it depends on the larger document that this process has seen** (§3.3: 719-1 080 MiB/Mpx),
- **and also the road** (§3.4: ×2,25 to get on the stairs),
- **and he doesn't recover waiting** (§2.1: five identical readings with 80 by means).

An acceptance criterion that does not name the size of the document or the engine **cannot be verified**: the same implementation fulfills it or does not fulfill it according to what PDF enters it. It is the form of the criterion that fails.

### 6.3 The proposed rewriting — with the three straights inside

> **Acceptance (son 6), proposed.** The models are downloaded by inactivity and on the VRAM, **three conditions instead of one**:
>
> 1. **Declared by motor.** Each OCR adapter declares its own cost as
>    `min(ordenada + pendiente × Mpx, tope)` with measured values in
>    `bench/ocr-produccion-sidecar.md` §5.1, and **the sidecar rejects or recycles before processing** a page with the most anticipated cost 500 MiB margin does not burn in the total free VRAM.
> 2. **Total peak does not exceed 8,7 GB in the declared profile**, and the profile is declared whole: *(desktop + audio model + OCR + NVENC motor)* **and the largest document admitted**. With `distil-large-v3` + RapidOCR ONNX/PP-OCRv6 small + NVENC 4K and documents up to 8,88 Mpx: **7 564 MiB, meet**. With `large-v3` **he's not**, and that's what I said `PLAN-ORQUESTADOR.md` §534 (*«no two
>    `large-v3`»*): now it's also known that **there's no one with OCR and NVENC**.
> 3. **Required recycling, with its declared cost**, for all motors without own tope:
>    **7,05 (PaddleOCR) and 6,74 (EasyOCR))**, compared with **0 (RapidOCR)**. A motor without a single top enters the sidecar **with** its recycling policy or does not enter.
>
> **And the precision criterion remains that of `escaneado_d4`**: no engine was down from the 18,62 %; configuration B11 leave it in **18,60 %** (§7), that is **the margin that the milestone 6 it's got to move it's still intact**. B11 does not move it: what moves are the others 19 rows.

---

## 7. B11 · Production configuration, applied

### 7.1 What changes, and why both things at once

`bench/scripts/ocr_motor.py` fixed `PP-OCRv5 mobile` with the standardization of the factory of RapidOCR. **Now, you're fixed `PP-OCRv6 small` + R6.** The change is of the two things together on purpose: about `PP-OCRv5 mobile`, R6 **gets worse 4 of 15 cells** (`ppp-y-normalizacion.md` §3.3), and the only checkpoint with 0 regressions is v6 small.
Apply R6 without changing checkpoints would be the pitfall 17 again.

**The previous path has not been erased: `RO_LEGADO=1` reproduces.** And the three pieces move separately (`RO_VER`, `RO_TIPO`, `RO_NORM`), because a CER published without its checkpoint and its normalization is not a number.

**IMPLEMENTATION, read from the already built object** (not of the order):

| | `mean` | `std` | thresh | box_thresh | aclip | max_cand | det/reces weights |
|---|---|---|---:|---:|---:|---:|---|
| `RO_LEGADO=1` | `[0.5, 0.5, 0.5]` | `[0.5, 0.5, 0.5]` | 0,3 | 0,50 | 1,6 | 1 000 | `ch_PP-OCRv5_det_mobile.onnx` / `ch_PP-OCRv5_rec_mobile.onnx` |
| **current** | `[0.485, 0.456, 0.406]` | `[0.229, 0.224, 0.225]` | 0,2 | 0,45 | 1,4 | 3 000 | **`PP-OCRv6_det_small.onnx`** / **`PP-OCRv6_rec_small.onnx`** |

`providers` = `['CUDAExecutionProvider', 'CPUExecutionProvider']` in the two, read with
`get_providers()` and never with `get_device()` (pitfall 13).

**And the `latin` that the proposal discarded, now probed in execution and not deduced:**
`Rec.lang_type='latin'` on PP-OCRv6 small **starts
`ValueError: Unsupported rec.lang_type='latin' for PP-OCRv6 small model.`** The proposed patch note was correct; now it is measured.

### 7.2 Balance — MEASURE, 21 documents to native dpi, n=9, GPU, metric `acentos`

| document | dpi | ref. | legacy | **current** | delta | verdict |
|---|---:|---|---:|---:|---:|---|
| `patologico_escaneado` | 200 | legacy | 0,00 | 0,00 | 0,00 | equal |
| `escaneado_d1` | 150 | legacy | 0,00 | 0,00 | 0,00 | equal |
| `escaneado_d2` | 100 | legacy | 0,00 | 0,00 | 0,00 | equal |
| `escaneado_d3` | 100 | legacy | 77,20 | **3,80** | **−73,40** | best |
| `escaneado_d4` | 200 | d4 | 41,80 | **18,60** | **−23,20** | best |
| `escaneado_d4a` | 200 | d4 | 1,50 | 7,40 | **+5,90** | **worse** |
| `escaneado_d4b` | 200 | d4 | 2,20 | 0,30 | −1,90 | best |
| `escaneado_d4c` | 200 | d4 | 15,60 | **1,20** | **−14,40** | best |
| `escaneado_d4e` | 200 | d4 | 92,40 | 77,50 | −14,90 | best |
| `escaneado_d4f` | 240 | d4 | 6,00 | 7,00 | **+1,00** | **worse** |
| `escaneado_d5` | 72 | d4 | 13,40 | **0,80** | **−12,60** | best |
| `escaneado_d5a` | 90 | d4 | 2,00 | 0,30 | −1,70 | best |
| `escaneado_d5b` | 60 | d4 | 17,10 | 9,70 | −7,40 | best |
| `escaneado_d5c` | 80 | d4 | 4,20 | 0,70 | −3,50 | best |
| `patologico_d5a` | 200 | d4 | 11,40 | **0,70** | **−10,70** | best |
| `patologico_d5b` | 200 | d4 | 23,30 | **2,30** | **−21,00** | best |
| `patologico_d5e` | 200 | d4 | 41,80 | **5,20** | **−36,60** | best |
| `realista_d5a` | 200 | d4 | 1,70 | 0,50 | −1,20 | best |
| `realista_d5b` | 200 | d4 | 4,00 | 0,70 | −3,30 | best |
| `realista_d5e` | 200 | d4 | 26,80 | 34,20 | **+7,40** | **worse** |
| `tipico_texto` | 150 | *(see §7.4)* | 1,70 | 0,00 | — | **balance** |

**SALDO: 14 best · 3 equal · 3 worse** (20 documents with reference; sum of deltas
**−209,0 points**). **It is published in full, with the three regressions.**

### 7.3 What this balance adds to what is published

`ppp-y-normalizacion.md` §4 declared **7 best / 2 equal / 2 worse** on 11 documents.
Here, with 20 and another harness:

- **The two regressions he declared reproduce almost accurate:** `d4a` **+5,90** compared with his +5,87 and `d4f` **+1,00** compared with +1,01. Independent reproduction, with another invocation rasterizer and another evaluator.
- **There's a THIRD regression coming up, and it's bigger than both of you:** `realista_d5e`
  **+7,40** (26,80 → 34,20). It's a family document `d5` that his corpus did not include. **One balance 11 documents did not cover the worst case.**
- **And the gain grows where no one had looked:** the four `patologico_d5*` and
  `realista_d5*` contribute **−10,70, −21,00, −36,60, −1,20, −3,30**; documents
  **under dpi** (60-90) contribute **−12,60, −7,40, −3,50, −1,70**. None of that was on the published balance.

**And change comes out free in time and memory** (same batch, paired):

| | of the 21 medium | VRAM peak | cost | cold start |
|---|---:|---:|---:|---:|
| legacy (v5 mobile) | 10 096 ms | 3 282 MiB | 1 538 MiB | 4,308 s |
| **in force (v6 small + R6)** | **7 672 ms** | 3 283 MiB | 1 541 MiB | **4,085 s** |

**−24 % total time, +1 MiB of VRAM and −0,22 s startup.** The three cells that get worse in time are `d4e` (×1,57) and `realista_d5e` (×1,49) —the two most degraded documents, where the detector with R6 find more boxes—and `d3` (×1,09).

### 7.4 A defect of the harness, found and declared

`tipico_texto.pdf` **does not contain the text of the legacy reference**. Your text layer says *«FileX - test document with selectable text / Second line: accents aeiou n ▪ and symbol % &amp; Table: Col A Col C Col / 1 2 3»*. A harness deducting the file name reference assigns the file name 79 characters and publishes **96,2 %** and
**98,7 %**, that they don't say anything about the engine, it's the same fault that
`ppp-y-normalizacion.md` §5 point 4 documented `oro__trivial_p1`, in another file.

**And the obvious reference is not worth:** `gs -sDEVICE=txtwrite` the extract **no tilds** (`aeiou n ˆ`), so I'd penalize a motor that reads them. **It is removed from the balance and published** —against its own layer of text, the current pathway 0,00 % and legacy 1,70 %— instead of inventing a reference.

### 7.5 What's expired

No published number is expired by this change, and the reason is that **the default label of the harness now carries the configuration inside** (`motor_rapidocr_cuda_PPOCRv6small_R6-1`), so the new outputs **don't step on** the old ones, what you do need to read carefully:

| report | what it says | status |
|---|---|---|
| `ocr-ppp-nativos.md` §273 | «RapidOCR isolated uses **PP-OCRv5 mobile**» | **expired as description of harness**; their CERs remain valid and reproducible with `RO_LEGADO=1` |
| `gpu-fase2.md`, `phys-multimotor.md` §175 | they use `ocr_motor.py` as configuration reference | **same note**: the configuration of which they speak is that of `RO_LEGADO=1` |
| `consolidacion-2-21ago.md` §236 | «`ocr_motor.py` fixed `LangRec.CH`» | **it's still true**, and §7.1 explains why it is not changed: in PP-OCRv6 `latin` does not exist |

---

## 8. What failed, and what I refuted

1. **My first weight probe lied, and he lied nice.** Copy of pattern
   `ocr_lote_pn.py`, back `ch_PP-OCRv4_det_mobile.onnx` for `det`, `cls` and `rec`
   **and in the two configurations of the A/B**, the cause, probe with
   `sonda_pesos.py`: the way `session.model_info` **is not the loaded model, it is the entire catalog of downloadable models**, and his first `*.onnx` is the PP-OCRv4. The real road is `session.session._model_path`. **And the defect is not mine: it is in two published arneses** —`bench/salidas-ppp-norm/json/*.json` (10 configurations) and
   `bench/salidas-k-motor/json/*.json` (6)— where that field says PP-OCRv4 in all.
   **Does not invalidate any CER**, because the requested model was recorded separately and the RapidOCR startup log name the actual file; it invalidates **the field that served to not have to trust the log**.
2. **REFUTED: «process in ascending order of size»** (`k-por-motor.md` §6.3). It is the worst of the three remedies he proposed: it costs **+5 350 MiB in EasyOCR** and **+1 739 in PaddleOCR** compared with going straight to the elder, with a sign replica in a second tan. §3.4.
3. **MATIZED: "The assignor does not return a single MiB».** It is accurate for PaddleOCR and EasyOCR on the peak **the MiB cannot be asserted**, because the background noise of the reading itself is of **39-42 MiB** (§3.1) and EasyOCR came down **97 MiB** —of 1 226 to 1 129— along the control phase, that is to say something above that noise. **The defendable is “does not return the memory of the PICO, and nothing above it
   ±43 MiB»**, not "not one MiB": a statement to the MiB needs to know the effective resolution of the instrument, and here is not the MiB.
4. **REFUTED: «draft in 3,7 instead of 18,4»** (`PLAN-ORQUESTADOR.md`, milestone 6).
   Measured paired in the same batch: **4,085 (RapidOCR) versus 7,048 (PaddleOCR)**,
   **×1,73**. The 18,4 s do not reproduce on this machine with these versions. **What is confirmed is the second half of that sentence**: RapidOCR works on CPU and its first page costs **1,21 s** compared with **4,72** of PaddleOCR and **5,73** of EasyOCR.
5. **My own corpus was hiding a document without a reliable reference** and was about to enter the balance with a CER 96-98 % he doesn't say anything. §7.4.
6. **Seven of the 98 cumshots came out `SUCIA`** (§1.2): six are loose cells of the C-size, which publishes medians 9 and therefore he absorbs them; the seventh (`D_paddleocr_ascendente`, drift 1,42) **is a published row**, is accepted with argument and **their times are not used**.
7. **And a flaw of harness that I have not fixed, by the way:** `ocr_motor.py` still without the two noise witnesses, so the B-size doesn't have them. Adding them would have been a second contract change on a harness shared in the same commit. **The milliseconds of §7.3 they are worth as relative figure within their batch and nothing else.**

---

## 9. What this report does not cover

- **A single base document for the entire VRAM part.** The five resolutions come out of
  `escaneado_d4`. If the cost depends on **contents** (number of detected boxes) and not just the size of the array, here would not be seen. **PENDING**, and is soundable: two documents of the same Mpx with very different text density.
- **Not one measure with two models at a time.** The budget §6.1
  **total number of different reports**, and the sum is a hypothesis: the assignors could share or sneeze. **PENDING**, and that's what's really missing to close the milestone 6.
- **Docling hasn't been measured.** The milestone 6 explicitly named (`Docling con RapidOCR en backend="torch"`) and here there is only the ONNX RapidOCR loose `torch` may have another assignor and **you can't suppose that he inherits the roof 1 526 MiB**.
- **Recycling has not been implemented, only measured.** No steel code in
  `filex/`: this report did not touch `filex/` at all.
- **`fork` does not exist in Windows**, so the observation of §4.1 about saving
  `import` it's an idea, not a measure.
- **The three straights of §5.1 adjusted over five points** and one card. The one from RapidOCR is explicitly a loose top, not a model.
- **B11 don't touch `Rec.lang_type`** because in PP-OCRv6 `latin` does not exist (§7.1). The table of `corpus-d4.md` §7.2 that justified it **it's still unreverified**, and now it is known that it would only be applicable to PP-OCRv5.

---

## 10. Rules of the order

| rule | status |
|---|---|
| Write only in `bench/ocr-produccion-sidecar.md`, `bench/salidas-ocr-produccion/` and `bench/scripts/ocr_motor.py` | **Met.** Nothing `filex/`, `analysis/`, teachers and other reports |
| Don't touch `ocr_eval.py`, `mcp_probe*.py`, `harness.sh`, `referencia.json` | **Met.** `ocr_eval.py` and `harness.sh` **imported/used**, not edited; `referencia.json` nor open |
| Suite in `266 passed, 6 skipped` | **Met.** `266 passed, 6 skipped in 167,02 s` after the change |
| Corpus LFS | `corpus/imagen/tipico.png` I was coming in **130 B**; `git lfs checkout` (266 MB, no network) before measuring |
| GPU Lock on all the things that the card uses | **Met.** The 4 GPU tandas take it from `.sh`; the 5.a es CPU |
| Mediums of n≥9 and two witnesses | **Met.** n=9 in B11 and in cold startup; n=20 in the phase `repetido`. The two witnesses in the 98 cumshots `sidecar_op.py`, with top of 20 s; **`ocr_motor.py` he doesn't take them and declares** (§1.2) |
| Marking MEASURE/PENDENT | **Met** |
| Device fixed (pitfall) 11) | **Met.** VRAM always `cuda`; the C-sizes both and says it in the name |
| Declared entrance path (pitfall) 30) | **Met.** `ruta` in the three engines, constant in the entire report |
| `pHYs` not used as variable (tramp) 29) | **Met**, and declared as deliberate omission |
| Reference 610 characters (tramp 9) | **Met.** 16 of the 21 documents use the `d4_texto`; others 5 declare their passage 1,27 |
| Metric declared in each table (pitfall) 55) | **Met.** `acentos`, with rounding declared in §1.4 |
| Explicit timeouts | **Met.** The 100 engine executions, all under `timeout` |
| Two attempts at trouble | **Met.** Weight probe: a failed attempt, a probe to find out the way, and arrangement |
| Disposable directory and census (R21) | **Met.** `git status` when it's over: `ocr_motor.py` modified and output directory. **Zero loose files** |
| Do not version regenerable binary | **Met.** 23 MB of PNG deleted, `sha256` in the `MANIFIESTO.md`; the **283 `.txt` from OCR** (239 of B26 + 44 of B11) (row N17) |
| Nothing installed in the venv | **Met.** `.venv-ai`: `torch 2.6.0+cu124`, `cuda True`, `onnxruntime 1.22.0`. `.venv-paddle`: `paddle 3.2.0` with CUDA |
| GPU free at end | **Met.** `gpu_release` in the 4 tandas; lock non-existent and **10 639 Free MiB** closing; zero live Python processes of OCR |

---

## 11. Proposed pitfalls for `CLAUDE.md` — **NOT APPLIED**

Rank 66-69, closed. **They have not been written in `CLAUDE.md`.**

> **66. A probe that seeks for regular expression within an object may be reading CATALOGUE instead of the element, and always returns the first — MEASURED** (`bench/ocr-produccion-sidecar.md` §8.1). The field `text_det`/`text_cls`/`text_rec` of
> `bench/salidas-ppp-norm/json/*.json` (10 configurations) and
> `bench/salidas-k-motor/json/*.json` (6) says **`ch_PP-OCRv4_det_mobile.onnx` in all**, including PP-OCRv5 and PP-OCrv6, because `session.model_info` RapidOCR is the catalogue of everything downloadable and starts with PP-OCRv4. The real road is
> `session.session._model_path`. **No CER invalidated** —the model ordered was recorded separately—but for two reports the field of traceability **was identical in different configurations and no one looked at it**. This is pitfall 48 in its cheapest way of detecting: **if a probe returns the SAME value for two configurations that you know are different, the probe is broken, and that check costs a line.**

> **67. The VRAM that an OCR engine does not return does not grow with the pages or with the megapixels accumulated: it grows with the MAYOR document and with the WAY until it — MEASURED** (same as above §3). Twenty pages of 1,25 Mpx (24,97 Mpx accumulated) move **39-42 MiB** in the three engines; **a** folio of 4,35 Mpx moves **3 209** in EasyOCR and does not return it **get to the same folio 8,88 Mpx on the stairs ×2,25 more VRAM than
> go straight** (9 646 compared with 4 296 MiB), which **refute** the first of the three outputs he proposed `k-por-motor.md` §6.3 (*«processing in ascending order of size»*):
> the good order is **descendant**. The own cost is linear in Mpx —**1 080 MiB/Mpx (EasyOCR)), 719 (PaddleOCR, r2=0,9995)**— and **RapidOCR is immune because it cuts to 2 000 px**: saturates at **1 526 MiB**. **A page counter cannot be the recycling criterion; the formula is `ordenada + pendiente × Mpx` against the free VRAM, evaluated BEFORE each page.**

> **68. An acceptance criterion that does not name the size of the entry cannot be verified: the same implementation does or does not according to which file it enters — MEASURED** (same as above §6). The milestone 6 requests *«VRAM's peak doesn't exceed the ~8,7 GB with two more NVENC resident models»*, and that means the beak is owned by **which models are loaded**. With EasyOCR and **one** model, without NVENC and without second resident, a A4
> to 300 dpi (8,88 Mpx) asks **9 646 MiB** own cost: **13 094 with the documented desktop base, on a card 12 288**. Here's coupon for **728 MiB** just because that day the desk was occupied 1 742 instead of 3 448. **A resource budget carries the maximum input size admitted, or is not a budget.**

> **69. Replaying a balance other than with MORE documents can confirm it and find a case worse than yours, and the two things have to be published — MEASURED** (same as above §7.3). The A/B of B11 on 20 reproduces documents **almost to the hundredth** the two regressions that
> `ppp-y-normalizacion.md` §4 declared (`d4a` +5,90 compared with +5,87; `d4f` +1,00 compared with +1,01) **and finds a third greater than both**, `realista_d5e` **+7,40**, in a family of documents that his corpus de 11 not included. **A balance «7 best / 2 equal / 2 worse" is not false for that: it is the balance of your CORPUS.** When you publish a balance, publish the corpus with it; and when you inherit one, **the way to check it is not to repeat
> their rows: it is to add rows that did not have.**

---

## 12. Files

| path | description |
|---|---|
| `bench/scripts/ocr_motor.py` | **modified** — current configuration, `RO_LEGADO=1`, corrected weight probe, `IMG`/`OUT`/`DOCS` environment |
| `bench/salidas-ocr-produccion/sidecar_op.py` | harnesses of B26: phases `veneno`, `control`, `ascendente`, `directo`, `repetido`, `frio` |
| `bench/salidas-ocr-produccion/preparar_op.py`, `preparar_b11.py` | with Ghostscript, with px/Mpx index/`sha256` |
| `bench/salidas-ocr-produccion/evaluar_b11.py` | balance B11 with `ocr_eval.py` imported |
| `bench/salidas-ocr-produccion/analisis_op.py`, `tablas_op.py` | tables of §3, §4 and §5 |
| `bench/salidas-ocr-produccion/sonda_pesos.py` | the probe that uncovered §8.1 |
| `bench/salidas-ocr-produccion/run_{a,b,c,d,e}_*.sh` | the five tandas, with `gpu_acquire`/`gpu_release` |
| `bench/salidas-ocr-produccion/{json,logs,texto,ab}/` | raw results, traces and **283 OCR outputs** |
| `bench/salidas-ocr-produccion/MANIFIESTO.md` | how everything is reproduced and `sha256` of the erased |
