# Severe degradation and page curvature (B7, B20)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/severidad-y-curvatura.md)

worker1, lane GPU, round 10, `edicius2002/filex-gpu`. Rama a day with `main` (`8ec82ed`), round 8 merged. **All MEASURED except where it is marked `INFERIDO` or
`PENDIENTE`.**

- Raw data: `bench/salidas-severidad-y-curvatura/json/*.json`
- Instruments: `b7_heuristica.py`, `b7_tiempo.py`, `b8_psm_sweep_deskew.py`,
  `repro_abl_r5_sinonda.py`, `b20_psm_sweep.py` (all reproducible, see
  `MANIFIESTO.md`)

---

## 1 · B7 — the heuristic of severe degradation

### 1.1 The dataset: nothing new, two sources already combined measures

No cell repeats. `b7_heuristica.py` blend:

- **72 cells** of `bench/psm-y-rasterizador.md` §2.1 (n=9, determinists): 12
  `--psm` of Tesseract × 6 documents (`d2`, `d3`, `d4`, `d4c`, `d4e`, `d4f`), with CER and bytes of each cell already published **already contains**, with
  `rc=0` in the three, the three pathologies of the pitfall 25: silence (0 B), atomic account (2-25 B) and hallucination (up to 2 377 B).
- **40 cells of their own** of the round 8 (`b8_tesseract.json` + `b8_rapidocr.json`):
  the family `d4` (200/280 dpi, base/deskew) with **two engines** on **the same 20 rasters** — the motor variable that this order asks.

112 total cells, reference known for document (79 characters
`d2`/`d3`, 610 for the family `d4`, pitfall 9).

### 1.2 The candidate signal

```
razon = bytes_salida / bytes_referencia
```

It does not use anything internal of the engine: it serves as well for Tesseract (con `--psm` and for RapidOCR (which does not have `--psm`). It is calibrated here against the reference **well known** — the same practice that already used this project R1, R6 and `k` before turning them into adapter rule (to cover with known truth, and to solve the truthless proxy known as a separate problem, see §1.5).

### 1.3 Is there a threshold? — MEASURED: Yes, and are DOS, with a clean gap

Before choosing a value, it is tabulated that separates each cut (pitfall 51). With the 112 cells ordered by `razon`:

| class | n | range `razon` |
|---|---:|---|
| **SILENCIO** (0 B) | 19 | `0,000` |
| **ATOMIC** (2-25 B, CER≥90) | 25 | `0,003 – 0,041` |
| — **clean room** — | 0 | `0,041 – 0,118` (width 0,077) |
| **NORMAL/DEGRADADO** | 60 | `0,118 – 1,152` |
| — **clean room** — | 0 | `1,152 – 1,683` (width 0,531) |
| **ALUCINATION** | 8 | `1,683 – 3,897` |

**The two gaps YES exist** and none of the 112 points fall within either of them: you don't need to choose a "generous" value, any cut within `[0,041 ; 0,118]` and inside `[1,152 ; 1,683]` separates the exact same cells. Example of rule: `razon < 0,08` or `razon > 1,4` → mark for re-entry with another engine.

### 1.4 What the signal does NOT separate — MEASURE, and it is the honest half

Inside the band "NORMAL/DEGRADADO» (0,118 to 1,152) the CER is **0,00 % to 91,60 %**. The signal is built on output QUALITY, not on its CORRECTION, and that is exactly what you can expect from a byte count: `d4` with `psm 1/3/4` gives 107 B (17,5 % of reference) with 84,56 % CER — a bad but "plausible" read, indistinguishable by this sign of an excellent reading 610 B. **The signal closes two of the
three pathologies of R3 original (inanition and hallucination) and is blind to the third (incorrect content of plausible length)).**

### 1.5 Variation of the ENGINE breaks the finding — MEASURED (pitfall 78, again)

The **20 RapidOCR cells fall 20 in the NORMAL/DEGRADATE band** (`razon` 0,120 to 1,056), **with CER 0,2 % to 88,6 %**. That is: **signal never shoots for RapidOCR on this dataset**, not even in his worst case (`escaneado_d4e`, 49,7-88,6 % of CER) — because RapidOCR, unlike Tesseract, **never produces silence or atomic account or hallucination in this family**: when reading bad, it produces a text of length similar to that of
correct but wrong. **The heuristic calibrated on Tesseract pathologies is blind to the entire RapidOCR failure mode.** It's the same way that the finding of `-deskew` in the round 8: a single motor calibrated signal describes that engine.

**Consequences of design:** this signal serves as **security net cheap** (catches starvation and hallucination in any engine that produces them, at the cost of a subtraction and a division) but **no substitute** to a quality of content signal — the R3 original (“How to detect severe degradation to shoot the second engine”) continues without a response covering the case of RapidOCR, and
go on **PENDING**.

### 1.6 The unrecognized proxy — PENDING, declared and not faked

`bytes_referencia` here it is known because the corpus is calibration. In production there is no reference. The family of proxys that already has precedent in the project is "detected boxes» (`corpus-d4.md` §7.6, `cajas-rapidocr.md`):
number/area of boxes returning the detector itself, stable in ~12 boxes and ~20 % page area in the readable documents of this family. **It hasn't been tested here** if substitute `bytes_referencia` by a function of the detected boxes preserves the two gaps of §1.3 — is the half of engineering that is missing before taking this to an adapter, and it is declared that instead of assuming it.

### 1.7 Time as a candidate sign — MEASURED: does not hold on to this track

Tesseract's time was measured (`--psm 3`) on the 20 family rasters `d4` of the round 8, in a single batch (n=5 by cell, two noise witnesses: drift ×1,00, level ×1,45 on the reference threshold — tagged
`limpia`, although the CPU was around 75-83 % by the CPU lane in parallel).

**The sign is not the expectable, and it is inconsistent.** Of the 4 catastrophic cells of the round 8 (silence with `-deskew`), **3 of 4 they're MORE RAPID than their par without desking**, not slower:

| document | dpi | base (ms, median n=5) | deskew=silencio (ms, median n=5) | reason deskew/base |
|---|---:|---:|---:|---:|
| `escaneado_d4` | 200 | 466,0 | 304,6 | **0,65** |
| `escaneado_d4` | 280 | 587,4 | 628,9 | 1,07 |
| `escaneado_d4c` | 200 | 534,8 | 327,4 | **0,61** |
| `escaneado_d4c` | 280 | 1173,8 | 834,7 | **0,71** |
| `escaneado_d4e` | 200 | 880,8 (silence) | 287,3 (silence) | **0,33** |
| `escaneado_d4e` | 280 | 1665,2 (silence) | 579,0 (silence) | **0,35** |

**Tesseract does not take long to fail: it takes MENOS** — seems to be surrendered before when machetation analysis finds nothing to segment, the opposite effect to `d3`/`d2` ×4,5 quoted in the order. **That's Ghostscript (`-sDEVICE=ocr`), a different code path** (motor compiled inside `gsdll64.dll`, without the same page analyzer as the binary `tesseract.exe`): not refuted, **not transferred**. And there's a
second problem, more fundamental: the variation of the same cell reaches the ×2,3 (`escaneado_d4b`@280 base: 656-1517 ms in 5 repetitions) with the shared CPU — **time, on this machine and right now, does not have the noise floor necessary to be a reliable signal**, not even as a reason inside the batch. **Time is discarded as a sign of severity for this adapter.**

### 1.8 Proposed rule B7

```
razon = bytes_salida / bytes_esperados   (bytes_esperados: PENDIENTE de definir
                                           sin verdad conocida, ver §1.6)
severo_por_cantidad = razon < 0.08 or razon > 1.4
```

**This is necessary but not enough**: catches starvation and hallucination in any engine (§1.3), is blind to incorrect content of plausible length and in particular to the entire RapidOCR fault mode (§1.5), and depends on a proxy `bytes_esperados` that is not resolved (§1.6). Time doesn't bring anything here (§1.7).

---

## 2 · B20 — the residue of B12: the ablation with a third `--psm`, and the limit of the instrument

### 2.1 The ablation, with `psm 6` added — MEASURED, bit-to-bit reproduction

`corpus-d5.md` §5.1 measures `realista_d5` (wave=20) against `abl_r5_sinonda` (same parameters, wave=0) only with `psm 3` and `psm 11`. Reproduced here
`abl_r5_sinonda` importing `gen_corpus_d5.py` without touching it (intermediate JPEG
**identical bit**, `sha256` `64b3a792…`, the PDF differs only by
`/CreationDate` that's what I'm saying `magick`, pitfall 22) and added `psm 6` — the third real class of Tesseract behavior (`k-oem-acantilados.md` §B24: auto-layout≡3, single block=6, dispersed≡11):

| `--psm` | `realista_d5` (wave 20) | `abl_r5_sinonda` (wave 0) | Δ (look the wave) |
|---|---:|---:|---:|
| 3 (auto-layout) | 31,71 | 89,77 | **+58,06** (gets worse) |
| **6 (unique block, new)** | 30,03 | 43,96 | **+13,93** (gets worse) |
| 11 (dispersed) | 27,01 | 21,14 | **−5,87** (improvement) |

The values of `psm 3` and `psm 11` **reproduce exact** published (31,71/89,77 and 27,01/21,14): the batch is reliable.

**The "sale on the contrary" is NOT exclusive `psm 3`: shared by 2 of the 3 real class.** `psm 6`, a different kind of behavior (always worse than the other two, `k-oem-acantilados.md`), **also worsening** by removing the curvature, even less (+13,93 compared with +58,06). Only `psm 11` (text dispersed) improvement. **The correct formulation is not “it’s a matter of `psm 3`»: is «in 2 of the 3 real classes, removing the curvature makes reading worse, and only
the kind of text scattered is beneficial»** — more nuanced than both extreme readings ('it's from the document' or 'it's just from a `--psm`»).

### 2.2 The limit of the instrument — MEASURED by derivation, not by appointment

`corpus-d5.md` §5 says the curvature probe "satura above ~3,5° with the dust and the spin ≥0,35», and that is from INSTRUMENT, not the object — correct, and here the mechanism is verified with the exact parameters of the code itself rather than repeating the approximate number.

`sonda_degradacion.py` search for the displacement between vertical stripes with
`for lag in range(-60, 61)`: a search window **±60 px**, on separate strips `xs = [120 … 1020]`, a horizontal path **900 px**.
The code's own comment was already "a −4° and 900 px of travel are 63 px» linear scrolling by the spin — above the window. The exact angle in which the scroll by GIRO (not by curvature) equals the search window is:

```
θ_saturación = arctan(60 / 900) ≈ 3,81°
```

**This is not a measure of the object: it is the point where the search window of the instrument stops containing the answer**, derived from its own parameters (`±60`, route `900`). Affine the «~3,5°» already published (which was an approximate quote) to an exact value and explains why that is the limit, not only what it is. The dust limit (≥0,35, «correlation is attached to lighting, not to the line") is a failure of robustness compared with noise
the same probe, qualitative, and not reminiscent here — remains as it was, labeled as the limit of the instrument.

### 2.3 What is the object and what is of the instrument, declared cell to cell

| document | column «curvature (residue)» | description |
|---|---|---|
| `realista_d5{,a,b,e}` | 1,9 – 7,3 px | **object** — inside the window (drawns of −0,52° to −2,14°, ≪ 3,81°) |
| `abl_r5_sinonda` (control) | 0,4 px | **object** — confirms that no wave is no false curvature |
| `patologico_d5` (dust 0,35) | — | **of the instrument** — the correlation is attached to the noise, not the line |
| `escaneado_d4` (±4°) | — | **of the instrument** — 4° > 3,81°, the spin alone exceeds the search window |

**No row of `patologico_*` nor `escaneado_d4` in that column is measured**, as already declared `corpus-d5.md` — here, too **why**, not only that it is.

---

## 3 · If you spared time — half of it B8: sweep of `--psm`

**Closed.** The 4 catastrophic cells of the round 8 (`escaneado_d4`/`d4c` × 200/280 dpi, `-deskew`, silence with `psm 3`) they repeated with `psm 6` and
`psm 11` about the same rasters: **the 12 cells (4 documents × 3 `--psm`) give 0 bytes, `rc=0`.** It's not "thing of the `psm 3`»: **is Tesseract in general about these unscrewed sterlings**, in the three real behavior classes `PENDIENTE` of the round 8 without ambiguity.

**Not addressed — declared, not faked:** to build corpus for the three cases R1 without representative (various images, partial image, mixed text+ scan). Follow exactly as was left in the round 8: **21 of 23 PDF are “one image to a full page», 0 represent the other three.** It's new and non-payful corpus work in this round.

---

## 4 · State of the machine and the four statements

- **Interpreter**: `.venv-mcp-filex` (Windows, Python 3.11.9) for what it's up to `filex`/evaluation; `.venv-ai` (Windows, Python, pypdfium2, torch 2.6.0+cu124) for `geometria()` (pypdfium2) and to regenerate
  `abl_r5_sinonda`. No part of this round touched the GPU: `B7` and `B20` are CPU pure (Tesseract, ImageMagick, Ghostscript via `gen_corpus_d5.py`) —
  **he didn't take the GPU lock**, I didn't need to.
- **Environment**: worker2 ran in parallel the CPU lane of the round 10 (`N9`/`C5`/`C35`/`C36`); the CPU waved 62-96 % during this session. It is declared with each measure of time (§1.7); does not affect `razon` not the sweep of `--psm` (determinists, not sensitive to the clock. Docker did not use this round (no block needs it).
  Nor `filex/verificador.py`, `filex/motores.py`, `filex/api.py`,
  `filex/nucleo.py`, `filex/huella.py`, `filex/sondeo.py` (de worker2) were touched.
- **What was left out of it**: the proxy `bytes_esperados` without a known truth (§1.6, PENDING); a sign of severity that covers the RapidOCR failure mode (§1.5, PENDING — remains the original question of R3); the dust limit of the curvature probe was not re-verified by derivation (§2.2, remains as it was; build corpus for the three cases R1 without representative (§3, declared, not tried).
- **No one was generated `bench/salidas-*` without `MANIFIESTO.md`** and without
  `git add`; regenerable rays (`img/`, `tmp/` from this session) go to
  `.gitignore` with the comment that says what reproduces them.

## 5 · Verification

- `ci/integridad.py`: **`Todo en orden`** (`.venv-mcp-filex`, Python 3.11.9).
  This report was recorded and the emoji count was corrected
  `ESTADO-Y-REPARTO.md` after moving `B20` (🔴→🟢): `6 ⚫ · 10 🔴 · 10 🟡 · 91 🟢` →
  `6 ⚫ · 9 🔴 · 10 🟡 · 92 🟢` (`B7` stays in 🟡, without color change).
- `pytest pruebas/ -q`: **454 passed, 3 skipped, 0 failed, 127 subtests** in 241,3 s (`.venv-mcp-filex`, Windows, Python 3.11.9). **CPU shared with the worker2 CPU lane during the entire cumshot (75-100 %, up to 28 Python processes simultaneously)** — unlike the round 8, this time **0 detention** (pitfall 101: containment slows the batch, 241 compared with the ~160 s of a quiet machine, but it does not always produce
  failures — only makes them more likely).

## 6 · Files from this session

Everything in `bench/salidas-severidad-y-curvatura/`, with `MANIFIESTO.md`:
`repro_abl_r5_sinonda.py`, `b20_psm_sweep.py`, `b7_heuristica.py`,
`b7_tiempo.py`, `b8_psm_sweep_deskew.py`, `json/*.json`, `texto/*.txt`.

**Committed in `edicius2002/filex-gpu`. No PR has been pushed or opened.**
