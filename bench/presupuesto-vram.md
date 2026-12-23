# Estimating the VRAM budget (N31, N26)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/presupuesto-vram.md)

worker1, lane GPU, round 11, `edicius2002/filex-gpu`. Rama a day with `main` (`7fd4bb8`), round 10 merged. **All MEASURED except where it is marked `INFERIDO` or `PENDIENTE`.** One single theme, two rows that are reinforced: N31 measures phase to phase of where the overrun of RapidOCR comes from; N26 decide how to add a VRAM budget with several resident models. Both converge in one
rule, at the end (§3).

- Raw data: `bench/salidas-presupuesto-vram/json/{n31_fases,n31_resumen}.json`
- Instruments: `n31_fases.py` (driver), `n31_fases_child.py` (process instrumented), reproducible — see `MANIFIESTO.md`
- Code: `filex/sidecar.py` (`Perfil.medido_mib`, new), `pruebas/test_hito6.py` (3 new test)

---

## 1 · N31 — phase-to-phase instrumentation: the candidate explanation is FALSE

### 1.1 The question, as he left it N27

`bench/vram-rapidocr.md` §1.3 (find not ordered): extrapolate the three-point straight without cutting (`428 + 235 × Mpx`) to the point where the cut (2,984 Mpx) predict **1 129 MiB**; the royal plateau measures **1 456-1 533**. Missing
**300-400 MiB** the size of the final array does not explain, **declared inference, not as a measure**: the original PNG before cutting —decoding it, and the own `cv2.resize` they ask for their own transient buffers, and the assignor does not return them.

### 1.2 The method: to hook up the real classes, not to deduce the code

Following the same technique as `bench/salidas-ppp-norm/sonda_detector.py` (hook up `DetPreProcess.resize`, not read the code and suppose), instrumented
**all the pipeline** of `rapidocr.RapidOCR.__call__` with `nvidia-smi` in eight stitches, monkeypatcheando las cursos reales del package (`LoadImage`,
`RapidOCR.preprocess_img`, `TextDetector`, `RapidOCR.crop_text_regions`,
`TextClassifier`, `TextRecognizer`):

```
P_muy_inicio → P_arranque_import → P0_modelo_cargado →
P1_antes_decode → P2_tras_decode → P3_tras_resize →
P4_tras_det → P5_tras_crop → P6_tras_cls → P7_tras_rec
```

**A fresh process by measure** (pitfalls 67/100: the assignor does not release memory, so reuse the process between images would contaminate the attribution by phase with what left the previous image
`bench/salidas-ocr-produccion/sidecar_op.py` (PP-OCRv6 small, CUDA, R6). n=3 by case, clean GPU, lock taken for the whole batch.

Three cases, the same rasters as N27 used (Ghostscript, determinists,
`sha256` verifiable in `MANIFIESTO.md`):

| case | dpi | Mpx del PNG | Mpx who sees the network | cut? |
|---|---:|---:|---:|---|
| `sin_recorte` | 200 | 2,221 | 2,211 (1280×1728) | no |
| `recortado_A` | 280 | 4,352 | **2,984** (1504×1984) | yes |
| `recortado_B` | 400 | 8,882 | **2,984** (1504×1984, SAME array) | yes |

### 1.3 The result, by phase — MEASURED, n=3, mid-size delta

| phase | `sin_recorte` (Δ MiB) | `recortado_A` (Δ MiB) | `recortado_B` (Δ MiB) |
|---|---:|---:|---:|
| startup → loaded model | +170 | +177 | +182 |
| **decode** (LoadImage) | **0** | **+4** (noise) | **0** |
| **resize/recorte** (preprocess_img) | **0** | **0** | **0** |
| **detection** (TextDetector) | **+558** | **+1 098** | **+1 102** |
| crop (CPU, `crop_text_regions`) | 0 | 0 | 0 |
| classification (TextClassifier)) | +16 | +16 | +16 |
| recognition (TextRecognizer) | +234 | +234 | +237 |
| **TOTAL** (P8 − P_muy_inicio) | **992** | **1 572** | **1 531** |

n_cajas detected: 12 (sin_recorte), 10 (the two cuts).

### 1.4 The candidate explanation is REFUTED — MEASURED

**Decode and resize do not move VRAM in any of the three cases**: 0 MiB in 8 of 9 cumshots, and +4 MiB in the ninth — below the noise of the instrument (±43 MiB, `ocr-produccion-sidecar.md`). **The hypothesis N27 —that the original PNG and the transient buffers of `cv2.resize` explain the overrun—is FALSE.** Nor decode the image of 8,882 Mpx or cut it to 2 000 px side cost a measurable MiB in this instrumentation.

**The whole overrun lives within the very step of DETECTION**, and it is **an array property that reaches the network**, not of the PNG of origin:

- `sin_recorte` (network = 2,211 Mpx): detection costs **558 MiB**.
- `recortado_A` (network = 2,984 Mpx, PNG of 4,352): detection costs **1 098**.
- `recortado_B` (network = 2,984 Mpx, SAME array, PNG 8,882 — double than
  `recortado_A`): detection costs **1 102** — **4 MiB difference on a PNG the DOBLE large**, inside the noise of the instrument.

**The two cut cases give the same detection cost with PNG input that differ ×2,04 in Mpx.** This is the positive confirmation that was missing N27: the cost depends on the array that sees the network, point, and **no** of the size of the source file. `recortado_A` and `recortado_B` are, for the assignor, the SAME operation.

### 1.5 So where does the 1 129 → 1 456-1 533? — MEASURED: The Detection Curve is NOT linear

If the cost depends linearly on the array-red with the SAME slope that predicts the straight line N27, `2,984/2,211 = 1,350×` more pixels should cost
`1,350×` more VRAM in detection: `558 × 1,350 ≈ 753 MiB`. **The real measure is 1 098-1 102 MiB — ×1,97, no ×1,35.** The ratio between the size of the array entering the detector and its cost of VRAM **it's not linear**: grows faster than pixels, somewhere between 2,211 and 2,984 Mpx that this report does not find more accurately (**PENDING**, I would require sweeping more array-red points, and the engine delivers only 2 discreet values — cut or not — except
to change `Global.max_side_len`, that is to touch the motor itself).

**This is what the three-point straight small (0,55 / 1,25 / 2,22 Mpx) couldn't see**: those three points are all in the part of the curve where YES growth is approximately linear (r2=0,9923 against them, N27 §2). The curvature appears later, near the maximum array the engine can produce — right where the extrapolation needed to be faithful and could not be,
because a linear setting has no way of knowing that there is a elbow beyond its own points.

### 1.6 Why "fixing the model by playing only the array" would not work — the question that closes the row

With the mechanism already located: **although reformulated `Motor.coste_previsto` to use the Mpx of the array-red (2,984 instead of the input PNG Mpx, a SECOND calibration point would still be needed near the cut-off**, because the relationship is not linear in the entire range — a model `ordenada + pendiente × Mpx_red` adjusted only with the three small points **I'd follow
underestimate** in the large array, for the same reason that I underestimated before:
the way, not the units, was the problem. **The correct answer was already in one's own N27: a TOPE measured directly (maximum of three measures, 1 533), not a straight one trying to reach that point by extrapolation.** This report confirms why that choice was the right one and not a prudence of leftover: **the curve has a elbow that no straight can follow without measuring it**.

---

## 2 · N26 — the budget: in sum (with nuance) and not by profile without measuring

### 2.1 What was already measured, without repeating it

`bench/hito6-sidecar.md` §3 and V7 they already measured, with the three living components at a time (Clausula C), which **add separate measured components always overestimate** (never the other way around, in the 3 measured profiles) but **by an amount that depends on the profile**:

| profile | sum of components | measured, alive at once | difference | overestimation |
|---|---:|---:|---:|---:|
| A · `distil-large-v3`, audio 11 s | 3 784 | **3 739** | −45 | **1,2 %** |
| C · `large-v3`, audio 308 s | 6 554 | **6 083** | −471 | **7,2 %** |

Factor **×6** between the two. `filex/sidecar.py`'s `Perfil.total_mib` added SIEMPRE components, and honestly declared it (`aditividad_supuesta: True` in each verdict) — but it had no way to use an existing joint measure when it had.

### 2.2 The decision, with number behind

**It is not about choosing "in sum" or "by profile" in abstract: the two coexist, and the rule is what is used when:**

- **A MIDDLE YA profile** (Regulation C: A/B/C `hito6-sidecar.md` §V7) **use the measure**, because the sum has never underestimated — preferring the measure does not pose a risk of accepting something that cannot, and **recovers until 7,2 % the sum throws the trash** in the profile where the most weights (`large-v3`).
- **A SIN profile measure together** still uses the sum, as **conservative upper** — knowing he'll overestimate you ~1 % and ~7 % according to the profile, **without publishing that percentage as a system property** (it's from the profile, pitfall 78 in another axis).
- **`MARGEN_MIB=500`** (the margin `decidir()`, for admission per page) remains global, and that **yes, it is correct**: covers the log-in RUIDO (±43-77 MiB, `vram-rapidocr.md` §3), that **no** varies by profile in the same way as the bias of the sum — are two different magnitudes and you must not confuse them. Lowering it or uploading it by profile has no evidence to ask.

### 2.3 Implemented — `Perfil.medido_mib`

Minimal change, additive, without touching the default behavior:

```python
Perfil(nombre, escritorio_mib, audio_mib, motor, mpx_max,
       nvenc_mib=0, techo_mib=8909, medido_mib=None)
```

- **Without `medido_mib`** (by default): `total_mib` remains the sum, just like before this round. Zero behavior change for the existing code.
- **With `medido_mib`** (the "measure of your own cost" of Clause C, without the desktop — the same convention you already use `suma_mib`): `total_mib = escritorio_mib + medido_mib`, and `evaluar()` declares `aditividad_supuesta:
  False`. `suma_mib` remains exposed in the verdict to compare the two figures side by side, never hidden.

**Three new tests on `pruebas/test_hito6.py`** (53 pass, 0 broken):

1. `test_medido_mib_ausente_se_comporta_igual_que_antes` — default doesn't change.
2. `test_los_tres_perfiles_medidos_de_hito6_sidecar_V7` — the three exact verdicts of §V7 (7 187 meets the requirement / 8 917 he doesn't fulfill for 8 MiB / 9 531 not compliant), reproduced with `medido_mib` instead of the sum.
3. `test_la_suma_sobreestima_mas_para_large_v3_que_para_distil` — with the actual components of the F and H tandas, overestimation of `large-v3` it's bigger than that of `distil`, and the two are positive (the sum never infravalues)).

---

## 3 · Where the two rows converge

**They both say the same thing on two different scales.** N31: even A single well-measured component (RapidOCR, r2=0,9923 in its linear section) has a curve with a elbow that a simple model does not see without measuring near it. N26:
even with CADA component well measured separately, the SUMA of components is not the whole — the whole, measured together, is systematically lower, and by an amount that cannot be guessed without measuring it for ESE profile.

**The rule that converges:**

> **Always prefer the joint measure closer to the actual configuration to be deployed — the array that enters a motor, or the models that coexist in a process — and use an additive/linear model only as a declared top boot for what has not yet been measured like this. Never extrapolate a linear model beyond your own points without, at least, a measured top that cuts it up.**

It's literally what `Motor.coste_previsto` it's already (`min(recta, tope medido)`) and what `Perfil.medido_mib` now allows to also make the full profile level. **No new rule is required: the same rule is required in the second place where the project did not apply it.**

---

## 4 · State of the machine and the four statements

- **Interpreter**: `.venv-mcp-filex` (Windows, Python 3.11.9) for
  `filex.gpu`/`ci`/tests; `.venv-ai` (Windows, Python, torch 2.6.0+CUDA available, `torch.cuda.is_available()` (checked) for child processes N31 (`rapidocr`, `onnxruntime-gpu`).
- **Environment**: Clean GPU when you start (freelock, ~9 150 MiB free of 12 288, desk base line ~2 960-3 060 MiB). The lock was taken once for the entire sludge N31 (9 cumshot, ~1 and released upon completion — confirmed (`gpu.esta_libre()` → `True` after). worker2 in the round 11 CPU lane with the FATE corpus (CPU and disc, not GPU). Docker raised.
- **What was left out of it**: more accurately locate the exact point where the detection curve ceases to be linear, between 2,211 and 2,984 Mpx (§1.5, PENDING — I would require touching `Global.max_side_len` the engine itself); the INTERNO mechanism by which the detection is super-linear (ONNX Runtime/cuDNN, algorithm selection or size of the engine *workspace* — it was not investigated, it is archaeology of a library of others and does not change the conclusion
  operational).
- **It didn't touch** no worker2 file (`verificador.py`, `motores.py`,
  `api.py`, `nucleo.py`, `huella.py`, `sondeo.py`, `confinamiento.py`).

## 5 · Verification

- `ci/integridad.py`: **`Todo en orden`** (`.venv-mcp-filex`, Python 3.11.9).
  This report was recorded in `ESTADO-Y-REPARTO.md` (N31 and N26, 🔴→🟢 both) and the emoji count corrected: `6 ⚫ · 9 🔴 · 8 🟡 · 95 🟢` →
  `6 ⚫ · 7 🔴 · 8 🟡 · 97 🟢`.
- `pytest pruebas/ -q`: **459 passed, 3 skipped, 1 failed, 130 subtests** in 321,0 s (`.venv-mcp-filex`, Windows, Python 3.11.9). **CPU shared with the worker2 CPU lane (corpus FATE) during the entire race, 94-100 %.** The only fault is
  `test_cerrojo.py::DuenoMuerto::test_el_candado_se_recupera_solo_al_morir_su_dueno` — exactly the second of the two cases **N30** that the commission itself appoints in advance ("if either of you gets red, it is not yours and do not relax the assertion"). **It's not mine and it's not a roasting.** No fault related to `filex/sidecar.py` nor `pruebas/test_hito6.py` (53/53
  green, including 3 new N26).

## 6 · Files from this session

- `bench/salidas-presupuesto-vram/n31_fases.py`, `n31_fases_child.py` — phase-to-phase instrumentation, reproducible (`MANIFIESTO.md`).
- `bench/salidas-presupuesto-vram/json/{n31_fases,n31_resumen}.json` — raw data and aggregates.
- `filex/sidecar.py` — `Perfil.medido_mib` (additive, without breaking anything).
- `pruebas/test_hito6.py` — 3 new test.
- `bench/presupuesto-vram.md` — this report.

**Committed in `edicius2002/filex-gpu`. No PR has been pushed or opened.**
