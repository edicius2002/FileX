# Underestimation in the RapidOCR VRAM model (N27)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/vram-rapidocr.md)

Report on **worker1** (GPU lane: `ENCARGO-N27.md`.

**No new GPU batch.** worker2 is in the round 6 (`C31`+`C32`+`C40`) running the suite several times; everything that follows comes out of data **already on disk** (`bench/ocr-produccion-sidecar.md`, `bench/hito6-sidecar.md`, `bench/ppp-y-normalizacion.md` and its `MANIFIESTO.md`) the only new "measure" of this report is arithmetic, not a process that touches the card — declared on each site.

---

## 0. The fault, as he left it `hito6-sidecar.md` §8.3

`ocr-produccion-sidecar.md` §5.1 adjusted `min(643 + 109·Mpx, 1526)` on **five** points (0,55 / 1,25 / 2,22 / 4,35 / 8,88 Mpx), with r2=0,7581, and read the bad r2 as *«it's not noise: it's saturation»* — true at the end, **false in the sense that is why it was no longer necessary to look at the residue**. `hito6-sidecar.md` he tapped the residue and found **−339 MiB to 4,352 Mpx**: the model asks 1 117 and the
measure 1 456. The margin of 500 MiB was covering it up for him 161, and the report itself made it written that the margin should be lowered 300 I'd leave that cell uncovered.

---

## 1. Why underestimate — the mechanism, not just the number

### 1.1 Two of the five points were already on the plateau, and you can say what pixels

`bench/ppp-y-normalizacion.md` §2.5 (**already MEASURED, with tube attached to the internal re-scalp of the engine, not deducted**) gives the full table of which array receives the network for each raster `escaneado_d4`:

| dpi | PNG input | **RapidOCR → network** |
|---:|---|---|
| 100 | 647×858 | 736×960 *(up — there is a floor, `Det.limit_side_len: 736`)* |
| 150 | 970×1 287 | 960×1 280 |
| 200 | 1 294×1 716 | 1 280×1 728 |
| 250 | 1 617×2 145 | **1 504×1 984** |
| 280 | 1 812×2 402 | **1 504×1 984** |
| 320 | 2 070×2 746 | **1 504×1 984** |
| 400 | 2 588×3 432 | **1 504×1 984** |

**The cut tied to the 233 dpi** (`Global.max_side_len: 2000`, `rapidocr/config.yaml:10`, applied `rapidocr/utils/process_img.py:113-114`): with the page `d4` to 617,76 pt (8,58 in) long side, 2 000 px of top are reached `2000/8.58 = 233,1 ppp`. **From there on the array you see the network is literally the same, 1 504×1 984 px = 2,984 Mpx**, whatever the input PNG size is.

The five points `§5.1` they were rastered to **100 / 150 / 200 / 280 / 400 dpi** (`escaneado_d2_r100`, `_d4_r150`, `_d4_r200`, `_d4_r280`, `_d4_r400`, `MANIFIESTO.md` of `bench/salidas-ocr-produccion/`). Crossing with the top board:

| point (Mpx) | dpi | array you see the network | cut? |
|---:|---:|---|---|
| 0,550 | 100 (`d2`, another doc) | — *(it's not on the board `d4`; d2 is smaller and does not reach the top)* | no |
| 1,248 | 150 | 960×1 280 | no |
| 2,221 | 200 | 1 280×1 728 | no |
| **4,352** | **280** | **1 504×1 984** | **YES** |
| **8,882** | **400** | **1 504×1 984** | **YES** |

**Points 4 and 5 the original grid is not part of the linear section: they are the SAME cell measured twice with two different input PNG.** Adjusting a straight over "three stitches growing + two identical stitches that don't grow" threads the slope down exactly in the transition stage — it's the same distortion that produces a linear adjustment over any saturated curve: the straight
"spread" the flattening between all points instead of recognizing that two of them do not belong to the same regime.

### 1.2 Where does the cut, in Mpx? — two numbers, not one, and the two with a source

- **The PNG Mpx *input* in which it begins to cut**: at some point between 200 dpi (2,221 Mpx, no cut-off) and 250 dpi (cut) with the formula of the report itself (`233,1 ppp`) and climbing by Mpx ¢ ppp2:
  `2,221 × (233,1/200)² ≈ 3,02 Mpx`. **Arithmetic on a measure already published, not a new measure** — declared as such.
- **The Mpx of the array that the network actually sees, once cut**: **2,984 Exactly Mpx** (1 504×1 984, of the table §1.1) — **this is a number measured directly**, not derived.

The two numbers match within the round (≈3,0 Mpx), which makes sense:
right on the threshold, trim or not trim gives almost the same array.

### 1.3 And here's a finding that wasn't asked for, and it's the most interesting of all three

**If the cost of VRAM was a linear array function that REALLY sees the network (not the input PNG), the plateau should cost what it costs ~2,984 Mpx on the straight of the three stitches without cutting — and it's not like that.**

Extrapolating the straight §2 (`428 + 235 × Mpx`) to 2,984 Mpx dan **1 129 MiB**. The plateau measures **1 456-1 533 MiB** (§3): **300-400 MiB plus** that what "the same array of always" would predict if the only factor was its final size.

**Conclusion, with the exception that it is an inference and not a direct measure of VRAM by phase:** the cost of VRAM does not depend only on the array that reaches the network — it also depends, to some extent, on the **Original PNG before trimming** (decode it, and the own `cv2.resize` or equivalent operation need their own transient buffers, and **the assignor does not return the memory** — pitfall 8,
already established for other mechanisms of this same project **no** you can close without instrumenting the process of RapidOCR phase to phase, which is new work and **PENDING** — but explains why to try to "arrange" the model by making the straight line reach exactly to top in Mpx=2,984 (the mechanical break) would be FALSE: the top is not "what costs that image cut," it is more expensive than that, for
a motif that is not in the clipped image.

---

## 2. The new straight — of which three points comes out, and why not five

**Don't get up until you're squared against the five points** (the order explicitly asks not to do). It fits on the **three confirmed points without cutting** — 0,550→556, 1,248→688, 2,221→944, of
`ocr-produccion-sidecar.md` §3.3 — and only those:

```
regresión OLS, 3 puntos:  pendiente = 234,15   ordenada = 415,65   r² = 0,9923
```

**r2=0,9923 against the 0,7581 of the five points: the form YES was wrong, not only the coefficients** — exactly what the commission asked to look first.

**Waste of the three points (myth convention) `modelo − medido` the rest of the report), and the minimum rounding that covers them:**

| Mpx | measured | OLS (3 pts) | (OLS - measured) |
|---:|---:|---:|---:|
| 0,550 | 556 | 544,4 | **−11,6** (underestimation) |
| 1,248 | 688 | 707,9 | +19,9 |
| 2,221 | 944 | 935,7 | **−8,3** (underestimation) |

The only adjustment applied is **raise the orderly to cover the worst of the three** (+11,57) and **round the two coefficients upward** the next integer—not for a fourth or fifth point (that would be "to cover up five points" with another costume), just so that the THREE points that justify the linear form are covered:

```
ordenada = 428     pendiente = 235     (r² contra los 3 puntos: 0,9853)
```

---

## 3. The cap — the maximum of three measures, not the first published

Three independent sessions measured the same `sha256` pixels (1 504×1 984, the image already cut, whatever the PNG from origin to 250 dpi or more):

| source | value | context |
|---|---:|---|
| `ocr-produccion-sidecar.md` §3.3 (`ascendente`, this is soda) | 1 456 | 4,352 and 8,882 Mpx, same number in both of us |
| originally published (before `ocr-produccion-sidecar.md`) | 1 526 | "the tip of its own", quoted in `§5.1` and in `sidecar.py` until this change |
| `hito6-sidecar.md` §3.3 (independent replica, another day, another harness) | 1 533 | +7 MiB on 1 526, "the strongest confirmation of that report" |

**Route: 77 MiB between the lowest (1 456) and the highest (1 533)** — wider than the noise of a single measurement (±43 MiB), which suggests that there is real variation of session to session in this area (maybe linked to the mechanism of §1.3: if the cost depends on transient buffers of the origin PNG, the previous state of the assignor between sessions could weigh more here than in the linear section). **Cannot be
investigates that variation today** — you don't need to take the card for what you ask for this assignment, which is to have a top quote, and **the top boot has to cover the MAYOR of the three, not the first published or the lowest**:

```
tope = 1533
```

Use 1 456 (the figure of the batch of this same report) would have been, literally, to publish a model that we already knew that another session refutes for 77 MiB — the same background error that motivates this entire assignment, only with a cap instead of with a slope.

---

## 4. The full model, against the five published points

```
coste_previsto(Mpx) = min(428 + 235 × Mpx, 1533)
```

**Table Convention, declared because the commission and this report are used equally: `residuo = modelo − medido`. Positive = the model asks MORE to measure it (overestimate, safe side for a budget). Negative = the model ask for LESS (underestimate, the side that breaks a budget).**

| Mpx | model VIEJO (643+109·Mpx, tope 1526) | old residue | NEW model (428+235·Mpx, tope 1533) | measured | new residue |
|---:|---:|---:|---:|---:|---:|
| 0,550 | 703 | +147 | 557 | 556 | **+1** |
| 1,248 | 779 | +91 | 721 | 688 | **+33** |
| 2,221 | 885 | −59 | 950 | 944 | **+6** |
| 4,352 | 1 117 | **−339** | 1 451 | 1 456 | **−5** |
| 8,882 | 1 526 | +70 | 1 533 | 1 456¹ | **+77** |

¹ *The cell 8,882 Mpx of this concrete batch measured 1 456; the model uses the maximum of three tandas (§3), so the great and positive residue here is correct and expected — the model is by ENCIMA of this measure in particular on purpose, because another tan 1 533 for the same pixel.*

**Table reading that matters: with the new model there is only one negative residue (subestimation) in the five rows, and it is of −5 MiB, a 4,352 Mpx** — right the point that the order pointed out −339. The other four are positive (the overestima model, which is the safe side), with the largest +77 at the point where the model deliberately uses the highest top of the three sessions
time of the measured in this.

**With number, the before and the after:**

- **Old model:** maximum actual underestimation, **339 MiB** (≈8× the noise of the instrument, ±43 MiB).
- **New model:** maximum actual underestimation, **5 MiB** (inside noise) — and it is the only row where the model is short of five.

---

## 5. The sampling gap — declared, not filled today

**Between 2,221 Mpx (confirmed without cutting) and 4,352 Mpx (confirmed already in the plateau) there is no measured point.** The mechanical threshold falls into that gap (≈2,98-3,02 Mpx, §1.2), so **the exact shape of the curve in that strip — does a single stretch follow and then step, or is the transition smooth? — can't be affirmed with the data of today.**

**You haven't taken the card to close this**, following the explicit instruction of the order. And we must say precisely how far the guarantee of the model comes §4, without inflating:

- **On the two confirmed ends of the gap (2,221 and 4,352 Mpx) the model covers with margin or stays only 5 MiB (§4).** That's solid.
- **In the INTERIOR of the gap (2,221 to 4,352 Mpx) the model uses the RECTA, not the top** —`recta(2,984)=428+235×2,984=1 129`, far below 1 533— 'Cause the straight doesn't cross the top until **4,70 Mpx**. That presupposes that the VRAM continues to rise in approximately in a straight line up there. **§1.3 gives a concrete reason to doubt it**: mechanical cut is a DURO threshold ≈3,0 Mpx (the array that sees the network stops growing there), and it's already measured that the
  cost is not only function of that array — so there is no guarantee that the actual cost "spere" up to 4,70 Mpx to get closer to the plateau. **If the actual VRAM rises faster than the straight right after the mechanical threshold (≈3,0 Mpx), the SUBESTIMARY model at some point in that strip, and today there is no data that confirms or discards it.**

**This is not a cosmetic nuance: it is the real limit of what this report can say without taking the card.** The model is the best top data that today's data allow to build without calibrating against the already cut points (which is just what produced the original error), but **"top quote in all the admitted range" is not shown between 2,221 and 4,352 Mpx — only on its two ends.**

**To close this with precision** I would have to **at least two new points between 2,221 and 4,352 Mpx** — the most informative, right after the mechanical threshold (e.g.. 240-250 dpi over `d4`, that the table §1.1 already places cut to 1 504×1 984): if ESE point is already measured near the plateau, the risk strip closes almost entirely of a single blow. **PENDING**, and it is exactly the type of measure that requires taking the lock with the machine
don't worry now.

---

## 6. The rank admitted — and a warning about the document's appearance

**The model (§4) confirmed in 0,550/1,248/2,221 Mpx (record) and 4,352/8,882 Mpx (tope), for the look of `escaneado_d4` (≈0,754). It is not confirmed between 2,221 and 4,352 Mpx (§5) — there's a extrapolation of the line, not a measure.** Two more limits, none covered by the five points:

1. **Mpx input above 8,882**: the mechanism (recut hard to 2 000 px long side) ensures that the array you see the network does not grow beyond 1 504×1 984 for SAME page ratio, so the cap should continue to hold — but it is a consequence of the mechanism, **not a measure** above 8,882 Mpx.
2. **Documents MORE THAN `d4`.** The cut acts only on the LARGO side. A document with a closer look 1 (more square) than to be cut to 2 000×2 000 px has **1,34× more pixels** that the 1 504×1 984 of `d4` (4,0 Mpx versus 2,984). If the cost of VRAM in the plateau depends on the size of the cut array — and §1.3 already shows that it depends on something MORE than just that array, which makes extrapolation even less secure—, **the top of 1 533 MiB
   might not apply to a square document**. There is no action on a different aspect document in the corpus of this report. **PENDING, and it is a real limitation of the model, not a detail**: `filex/sidecar.py` does not receive the aspect of the document as a parameter (only `mpx`), so today the sidecar can't even ask this question
   `coste_previsto` to get the look is an API change that crosses the caller (`nucleo.py`, not mine) and **not done on this order**: is written as the slope that is.

---

## 7. What was NOT done, for the reason

- **He didn't get the margin down 500 MiB.** The order explicitly prohibits it even if the new model would make it unnecessary at the point where the notice was motivated (4,352 Mpx: before 1 117+500=1 617 > 1 456 by 161; now 1 451+500=1 951 > 1 456 by 495). **It is measured and said, not applicable**: lowering the margin is a decision of another row (N26, round 8) and other budget (also, it also challenges EasyOCR and
  PaddleOCR, you don't touch here).
- **It didn't touch `N26`** (the margin of the sum, `filex/sidecar.py::Perfil`, is the profile: 1,2 % `distil`, 7,2 % `large-v3`) — it's not this order.
- **The sampling gap with the card was not measured** (§5) — explicit instruction of this round.
- **No investigation into the variation 77 MiB between sessions of the top** (§3) beyond taking the maximum — it would require the implementation of phase-by-phase VRAM within the RapidOCR process, new work.
- **The signature of the `coste_previsto`** to admit the document’s appearance (§6) — cross `filex/nucleo.py`, that's not mine.
- **It didn't touch `N30`** (`test_cerrojo.py::test_sin_el_cerrojo_de_maquina_los_dos_procesos_devuelven_ok`, intermittent). It did not come red in any of the cumshots of this report — declared in case, not investigated.

---

## 8. Code and test changes

### 8.1 `filex/sidecar.py`

- `Motor.__doc__`: explains why the RapidOCR line no longer leaves the five published points.
- `MOTORES["rapidocr"]`: `Motor("rapidocr", 643, 109, 1526, …, r2=0.7581)` →
  `Motor("rapidocr", 428, 235, 1533, …, r2=0.9853)`.
- `_F_RAPIDOCR`: new source, declaring the two origins (the three points of `ocr-produccion-sidecar.md`, the top and the adjustment of this report) — retains the subchain `"ocr-produccion-sidecar"` to not break
  `test_cada_recta_declara_su_fuente`, which remains true: the three base points still come from there.

### 8.2 `pruebas/test_hito6.py` — six tests touched, all by the change of constants

| test | changes |
|---|---|
| `test_rapidocr_satura_en_su_tope` | `1526` → `1533`, docstring explains why (maximum of 3 meetings) |
| `test_la_recta_de_rapidocr_subestima_en_el_tramo_de_en_medio` | **renamed** to `test_la_recta_de_rapidocr_ya_no_subestima_mas_alla_del_ruido`; no longer claims that he underestimates 339 MiB, he claims that the remaining residue (≤5 MiB) is within the noise of the instrument |
| `test_admite_cuando_cabe_con_margen` | `1526` → `1533` |
| `test_el_margen_de_500_decide_el_borde` | the edge moves from `2026/2025` to `2033/2032` (`1533+500` instead of `1526+500`) |
| `test_el_perfil_que_cumple_reproduce_los_7564` | **renamed** to `test_el_perfil_que_cumple_reproduce_los_7571`; `7564`→`7571` (+7, the same difference as `hito6-sidecar.md` §3.3 I was already) |
| `test_el_perfil_de_large_v3_no_cumple` | `10242` → `10249` |

No other module test changed: `test_los_mpx_admisibles_reproducen_la_tabla`,
`test_un_a4_a_300ppp_no_entra_en_dos_de_los_tres_motores` and those of `LaGeometria` they still go without touching them — the new top (1 533) still far below the threshold 5 500 MiB that makes them return `inf`, so qualitative behavior (RapidOCR "without practical limit" versus 6 000 MiB from
`GPU_GUARD`) it doesn't change.

**MEASURED, `pruebas/test_hito6.py` in isolation:**

```
D:\...\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/test_hito6.py -q
50 passed, 2 skipped, 3 subtests passed in 0.66s
```

The 2 jumped are the usual (lack the raster of `preparar_h6.py`;
`FILEX_PRUEBAS_SIDECAR=1` without fixing) — not related to this change.

---

## 9. Acceptance — all four statements

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q -rs
443 passed, 3 skipped, 2 warnings, 121 subtests passed in 193.65s (0:03:13)

D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe ci/integridad.py
(antes de crear este informe)  9/9 OK
(después de crear este informe) 8/9 -- MAL informes-registrados: 75 informes,
  vram-rapidocr.md sin citar en ESTADO-Y-REPARTO.md
```

**The ninth is expected, not a regression** — is the same mechanic as you've left
`bench/runner-autoalojado.md` in the previous round (`C44`): `ESTADO-Y-REPARTO.md` is a "master" file that **«nobody writes except the consolidation agent»**, so I don't edit it, and `ci/integridad.py` it correctly marks that this new report is not yet quoted. It closes the one who consolidates.

- **Interpreter:** Python 3.11.9, `sys.platform == "win32"`,
  `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`.
- **Environment:** Docker up (mismos tres containers de la proyecto, confirmed with `docker ps` before running). GPU without touching for this commission beyond the queries of `nvidia-smi` that already makes the normal suite (`test_hito2`/`test_gpu_lock`, without change from my part) — none of this report released a new measurement sludge.
- **What was left out and why:** the same 3 `skipped` of all time (`test_cerrojo.py` needs two different volumes; `test_hito6.py` needs the raster `preparar_h6.py` and `FILEX_PRUEBAS_SIDECAR=1`) — no new, none related to this change.
- **Machine state, and a fault that is NOT mine — declared by pitfall 101:** the first cumshot of the complete suite gave **1 failed**:
  `test_cancelacion_procesos.py::DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra`, with the CPU **76 %** before you start (measured with `wmic cpu get loadpercentage`, not with PID — pitfall 31 applied to CPU, not only to VRAM). `git diff --stat -- pruebas/test_cancelacion_procesos.py filex/nucleo.py filex/verificador.py filex/api.py` gives **empty**: my change can't have
  broken. Isolated, with the CPU already in 54 %, test **it happens in 1,91 s**. Repeated the complete suite with the CPU in 34 %: **443 passed, 0 failed**. It's the same way that `CLAUDE.md` already documents for this same test (`test_cancelacion_procesos` gives 2 failed with the CPU to 50 % and it passes clean with the quiet machine) — **no more research because it's not mine and already identified**, and declares instead of silent.

---

## 10. Delivery

Committed in `edicius2002/filex-gpu`. It didn't push, PR didn't open, no GPU measurement tube was launched.
