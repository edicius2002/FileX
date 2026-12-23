# OCR results at native resolution

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/ocr-ppp-nativos.md)

**Task G1.** Redo the OCR's hardcore marks 2 and 3 without the rasterization device of the phase harness 2.

**Machine:** RTX 3060 12 288 MiB (driver) 572.61, CUDA 12.8), 12 yarns, Windows 10, Python 3.11.9. **Date:** 2026-08-21, 02:03–03:05.
**Test harness:** `bench/lib/harness.sh` (exclusive lock, acquired and released in each batch).
**Metric:** `bench/scripts/ocr_eval.py` without modifying — CER = standardized Levenshtein distance against reference 79 characters, and the raw distance in characters.
**Outputs:** `bench/salidas-ocr-ppp/` (13 scripts, 296 `.txt`, 12 `.json`, 15 records,
`tablas.md`, `MANIFIESTO.md`).

All time measurement is **median n=9** and it's tagged `limpia` or `SUCIA` according to the threshold of harness (the use of GPUs) ≥10 % during 5 s previous). The remote desktop session was active all the time: much of it leaves `SUCIA` and **structural**, not a carelessness.

---

## 0. Verdict, first

1. **MEASURED — the phase measurement chain 2 is faithful: 12 of 12 exactly reproduced marks.** The bias was alone in the choice of dpi. *(§2)*
2. **MEASURED — warning `gpu-fase2.md` is correct for d3 and too wide for d2.** In d2 the artifact is worth **0,0 points** for PaddleOCR and EasyOCR and **1,3** for RapidOCR:
   d2 figures were, in practice, good. The actual artifact is in d3 and in a single motor. *(§3)*
3. **MEASURED — "native dpi is always better" is FALSE as a general rule.** Applies to PaddleOCR (+73,4 points in d3). For RapidOCR isolated is **backwards** (−11,4 points: its best result in d3 is just the old number of 200 dpi) and for Docling+RapidOCR torch the curve is **inverted**: monotonously improves over-sampling, 75,9 % to 48,1 % to 300 dpi. *(§4)*
4. **MEASURED — there is knee, and it is abrupt.** PaddleOCR in d3 is maintained ≤5,1 % CER between 75 and **140 dpi** and **160 dpi** falls to the 75,9 %, its faulty floor. It is not gradual degradation: it is a cliff between ×1,4 and ×1,6 native. *(§5)*
5. **MEASURED — the PP-OCRv5/v6 discrepancy is resolved, and the two reports were half-reasonable.** PaddleOCR Runs **PP-OCRv6 medium** (`ocrmypdf.md` achitta, `gpu-fase2.md` wrong to label it v5); isolated RapidOCR runs **PP-OCRv5 mobile** (both are corrected; and Docling with `backend="torch"` and `lang="english"` run **PP-OCRv6 small**,
   **no** PP-OCRv4. *(§6)*
6. **MEASURED — not oversample is faster and cheaper in VRAM, always; and more accurately only with the engine that solves the case.** Up to **3,13×** faster and even faster **6 851 MiB** less than VRAM. The counterpart exists and is located: the engines that *no* solve d3 remove a few points of oversampling, without getting to solve it. *(§7)*
7. **MEASURED — the gap 5 remains open, and the corpus has no hard case of truth.** d3 **no** is trivial to native dpi — three of the four engines still fail — but the one that solves it solves it with 2,5 % and **2 error characters on 79**. As test no longer discriminates against difficulty: discrimination *engine*. It takes a d4 to build. *(§8)*
8. **The rule for FileX, with its number: rasterize the declared native ppps, with roof ×1,4, and remove without rasterization when the page takes one image to full page.** *(§9)*

---

## 1. The fact that it all starts: the real geometry of the corpus

**MEASURED** with `pypdfium2` about the image objects of the page, without rendering (`00_geometria.py` → `geometria.json`).

| document | page (pt) | image embedded (px)) | dpi declared | **native dpi** | to 200 dpi would be | factor |
|---|---|---|---:|---:|---|---:|
| `patologico_escaneado` | 465,84 × 645,12 | 1294 × 1792, 24 bpp | 200,0 | **200** | 1294 × 1792 | **×1,00** |
| `escaneado_d1` | 465,60 × 624,00 | 970 × 1300, 8 bpp | 150,0 | **150** | 1293 × 1733 | ×1,33 |
| `escaneado_d2` | 465,84 × 612,00 | 647 × 850, 8 bpp | 100,0 | **100** | 1294 × 1700 | **×2,00** |
| `escaneado_d3` | 465,84 × 612,00 | 647 × 850, 8 bpp | 100,0 | **100** | 1294 × 1700 | **×2,00** |

**Correction to the commission — MEASURED:** the commission was «100 d1-d3». **d1 is 150 native dpi**, no 100. Match the Corpus Generation Table `gpu-fase2.md` §1 («`escaneado_d1.pdf` … 150 dpi”), so the error is in the statement of the order, not in the corpus 200 dpi interpolated d1 only ×1,33, and that's why d1 never gave trouble.

Pixel sizes that produce rasterized to 200 dpi of this report —1293×1733, 1294×1700, 1294×1792— **matching exactly** with the `bench/salidas-fase2/img/`. The same order of ImageMagick, the same result.

---

## 2. The measuring chain is faithful — 12 of 12

Before replacing any number, it must be shown that the instrument has not changed «200 dpi» of this report uses the same order of ImageMagick, the same engine configuration (`bench/scripts/ocr_motor.py`, without touching) and the same metric as the phase 2.

**MEASURED** (`tablas.md` T2; ✔ = reproduces to the tenth):

| Engine | pathological (d0) | d1 | d2 | d3 |
|---|---:|---:|---:|---:|
| RapidOCR | 1,3 % vs 0,0 % ⚠ | 0,0 % ✔ | 1,3 % ✔ | 65,8 % ✔ |
| PaddleOCR | 0,0 % ✔ | 0,0 % ✔ | 0,0 % ✔ | 75,9 % ✔ |
| EasyOCR | 0,0 % ✔ | 0,0 % ✔ | 43,0 % ✔ | 59,5 % ✔ |

**11 of 12 the first. The cell that failed was explained and closed — MEASURED.** The phase 2 rastered `patologico_escaneado` in **sRGB** (your PNG is sRGB of 5,3 MB) while this sweep does it on gray scale, like the rest. The cost of that conversion for RapidOCR is exactly 1,3 % (a character). Checked out two independent forms:

- the path extracted in color da 0,0 % and the same image in grey da 1,3 %;
- `42_control_fase2.sh` RapidOCR pass by **original PNG `bench/salidas-fase2/img/`** (only reading) and gets `0,0 / 0,0 / 1,3 / 65,8` — **12 of 12, exact**.

**Conclusion: the instrument has no bias. What changed was an entry parameter.** Plus, **all** the readings of all engines were determinists: 9 repetitions, identical text 9 sometimes, in the **296 cells measures**. There's no motor noise explaining anything.

---

## 3. The Canonical Table — the Three Ways Faced

**MEASURED.** CER % versus `DOCUMENTO ESCANEADO / Texto que solo existe como pixeles. / Debe recuperarse con OCR.` Between parentheses, editing distance in characters over 79.

**Via A — native dpi:** raster the PDF to the dpi that the embedded image already has.
**Via B — image taken:** the decoding JPEG such as, without rasterization (`pypdfium2`; there is no `pdfimages` on this Windows). In gray scale, so that the only difference with A is dpi.
**Via C — 200 dpi:** control that reproduces the phase 2.

| Engine | Document | **A · native dpi** | **B · extracted** | **C · 200 dpi (old)** |
|---|---|---:|---:|---:|
| **RapidOCR** (PP-OCRv5 mobile, ONNX) | pathological (200) | **1,3 %** (1) | 1,3 % (1) | 1,3 % (1) |
| | d1 (150) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d2 (100) | **0,0 %** (0) | 0,0 % (0) | 1,3 % (1) |
| | d3 (100) | **77,2 %** (61) | 77,2 % (61) | **65,8 %** (52) |
| **PaddleOCR** (PP-OCRv6 medium, is) | pathological (200) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d1 (150) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d2 (100) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d3 (100) | **2,5 %** (2) | **2,5 %** (2) | 75,9 % (60) |
| **EasyOCR** (CRAFT + latin_g2) | pathological (200) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d1 (150) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d2 (100) | **43,0 %** (34) | 43,0 % (34) | 43,0 % (34) |
| | d3 (100) | **54,4 %** (43) | 54,4 % (43) | 59,5 % (47) |
| **Docling + RapidOCR `backend="torch"`** (PP-OCRv6 small) | pathological (200) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d1 (150) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d2 (100) | **0,0 %** (0) | 0,0 % (0) | 0,0 % (0) |
| | d3 (100) | **75,9 %** (60) | 75,9 % (60) | **58,2 %** (46) |

**The A and B tracks match the 16 cells.** Rasterize native ppps and extract the embedded image give, for OCR purposes, **the same result**. That matters for design: track B is more conceptually clean but **does not buy precision**, so it is chosen for other reasons (cost, and not depend on the fact that the declared ppps are true).

**Checking that track B is what it says to be —.** For docling, the probe
`22_docling_img.py` registers the array that actually reaches the engine: **8 of 8 pixel to pixel match with PNG** (`647×850` enters `647×850`). No stalling hidden.

### Differences compared with the replacement table

`gpu-fase2.md` §5 doling+RapidOCR torch was not measured in the isolated bank (it had it in table A, with the complete pipe). Here it is in the same table as the others, with the same metric and the same entries, which is what the order requested. Its column A is the route that the plan of FileX gives for good.

---

## 4. How many old figures were artifact, motor by motor

**MEASURED.** «Artefacts» = CER to 200 dpi − CER to native dpi. Positive = old figure overreacted the error.

| Engine | d2 (native 100) | d3 (native 100) | d1 (native 150) | pathological (native 200) |
|---|---:|---:|---:|---:|
| **PaddleOCR** | **0,0 pp** | **+73,4 pp** | 0,0 pp | 0,0 pp |
| **RapidOCR** | +1,3 pp | **−11,4 pp** | 0,0 pp | 0,0 pp |
| **EasyOCR** | **0,0 pp** | +5,1 pp | 0,0 pp | 0,0 pp |
| **Docling+RapidOCR torch** | 0,0 pp | **−17,7 pp** | 0,0 pp | 0,0 pp |

**Reading, correcting the notice `gpu-fase2.md` in two ways:**

- **The notice is too wide in d2.** He says that "the four columns of CER of d2 and d3 are not valid." Measured: in d2 the device is **zero** for PaddleOCR (0,0 % on the two tracks) and **zero** for EasyOCR (43,0 % in the two), and 1,3 points — a character— for RapidOCR. **The figures of d2 published were correct.** In particular, **the 43,0 % of EasyOCR in d2 is real**: the harness didn't cause it, and it's still there to native dpi and with the image extracted.
- **The notice is short when saying “the engines”: in d3 the device is from A motor.** The 73,4 points are all from PaddleOCR. For RapidOCR and for Docling+RapidOCR torch the old number of 200 dpi was **your best result**, not the worst: correct dpi **gets worse** 11,4 and 17,7 points respectively. And for EasyOCR the artifact are 5,1 points on a failure 54 %, I mean, irrelevant.

**The correct sentence is:** *d3 brands do not measure the engines' ability to a degraded document because one of them — PaddleOCR — is dominated by a ×2 the other three were a mistake that was real and still is.*

---

## 5. The dpi curve: the last, monotony or knee?

**MEASURED.** CER % `escaneado_d3` (native 100 dpi 75 to 300 dpi plus a refined 4 stitches around the knee.

| dpi | vs native factor | **PaddleOCR** | RapidOCR | EasyOCR | Docling+Rapid torch |
|---:|---:|---:|---:|---:|---:|
| 75 | ×0,75 | 11,4 % | 75,9 % | 58,2 % | 75,9 % |
| **100 (native)** | ×1,00 | **2,5 %** | 77,2 % | 54,4 % | 75,9 % |
| 110 | ×1,10 | 3,8 % | 75,9 % | — | — |
| 125 | ×1,25 | 5,1 % | 75,9 % | 50,6 % | 75,9 % |
| 130 | ×1,30 | **2,5 %** | 75,9 % | — | — |
| **140** | **×1,40** | **3,8 %** | 74,7 % | — | — |
| **160** | **×1,60** | **75,9 %** ⛰ | 75,9 % | — | — |
| 150 | ×1,50 | 31,6 % | 75,9 % | 54,4 % | 65,8 % |
| 175 | ×1,75 | 75,9 % | 75,9 % | 54,4 % | **39,2 %** |
| 200 | ×2,00 | 75,9 % | **65,8 %** | 59,5 % | 58,2 % |
| 216 (docling by default) | ×2,16 | — | — | — | 58,2 % |
| 250 | ×2,50 | 75,9 % | 70,9 % | 51,9 % | 51,9 % |
| 300 | ×3,00 | 75,9 % | 77,2 % | 53,2 % | **48,1 %** |
| image extracted | ×1,00 | **2,5 %** | 77,2 % | 54,4 % | 75,9 % |

*(The rows 140/160 they're out of order on purpose to get the knee to stand together.)*

**Answer to the question that decides the rule: there is knee, not monotony. And the knee is a cliff.**

- **PaddleOCR maintains a plateau ≤5,1 % from 75 up to 140 dpi** and **160 dpi falls 75,9 %**, which is its fault floor (only the holder recovers) ×1,4 and ×1,6 native loses **72 CER points**. The 150 intermediate dpi (31,6 %) are the only transition point that is seen; from 160 there's no recovery in the rest of the sweep.
- **There is also a limit below**: 75 dpi gives 11,4 %, worse than the native. It is not “how much less, better”: it is an optimal with plateau.
- **The knee is NOT the same for all engines. Docling+RapidOCR torch has the reverse curve** and improves monotonously to overshow (75,9 → 65,8 → 39,2 → 48,1 %). Never solves the document, but its best point is in **175 dpi**, to ×1,75 native.
- **RapidOCR is isolated and bad** between 74,7 % and 77,2 % all over the sweep except one single point, 200 dpi (65,8 %), that is precisely the published figure. Neither the resolution nor the extraction moves.
- **EasyOCR is flat and bad** between 50,6 % and 59,5 %, with its best point in 125 dpi.
- **In d1, d2 and pathological, the curve is flat on 0,0 % for PaddleOCR and for Docling+RapidOCR torch in the eight resolutions.** The only visible effect there is by
  **down**: to 75 dpi RapidOCR breaks in d2 (44,3 %) and EasyOCR is degraded in d1 (12,7 %).
  Subsampling hurts before it oversamples it.

**Consequences of design — MEASURED:** the default value of docling, `OcrOptions.scale = 3.0` («the page is rendered at 72 DPI times this factor, so the default 3 yields 216 DPI, according to its own documentation, is **×2,16 about an original 100 dpi**. The probe confirms that they arrive **1398×1836 px** to the engine. For the route that the plan of FileX gives good that it turns out to be benign — even favorable — but it is an inherited decision that no one made, and to stop
PaddleOCR would be catastrophic.

---

## 6. The PP-OCRv5 / PP-OCrv6, resolved discrepancy

**MEASURED for inspection of the installed packages and the code that chooses the checkpoint** (`50_modelos.py` → `modelos_ai.json`, `modelos_paddle.json`), confirmed by the startup logs of each round.

### What's on disk

`C:\Users\krato\.paddlex\official_models\` — what **PaddleOCR 3.7.0** with `lang="es"` downloaded and used:

```
PP-OCRv6_medium_det        PP-OCRv6_medium_rec        PP-LCNet_x1_0_textline_ori
```

And its own effective parameters, read from the object `PaddleOCR` warm:
`text_detection_model_name = PP-OCRv6_medium_det`,
`text_recognition_model_name = PP-OCRv6_medium_rec`.

`.venv-ai\Lib\site-packages\rapidocr\models\` — what brings **rapidocr 3.9.2**:

```
ch_PP-OCRv5_det_mobile.onnx   ch_PP-OCRv5_rec_mobile.onnx   (16,6 MB)
PP-OCRv6_det_small.onnx/.pth  PP-OCRv6_rec_small.onnx/.pth
ch_ppocr_mobile_v2.0_cls_mobile.onnx/.pth
```

### What loads each configuration

| configuration | backbone that really runs | evidence |
|---|---|---|
| **PaddleOCR** `lang="es"` | **PP-OCRv6 *medium*** | paddleX + params cache of object |
| **RapidOCR isolated** (`bench/scripts/ocr_motor.py`) | **PP-OCRv5 *mobile*** | strength `OCRVersion.PPOCRV5` + `ModelType.MOBILE`; log startup says `Using … ch_PP-OCRv5_det_mobile.onnx` and `ch_PP-OCRv5_rec_mobile.onnx` |
| **Docling + RapidOCR `backend="torch"`, `lang=["english"]`** | **PP-OCRv6 *small*** | log: `Using … PP-OCRv6_rec_small.pth`; and `_resolve_rapidocr("english","torch")` → `PP-OCRv6 small` |

### The verdict

**`bench/ocrmypdf.md` §3.4 and correct `bench/gpu-fase2.md` §5 is wrong — MEA.** PaddleOCR Runs **PP-OCRv6 medium**, not PP-OCRv5. The label "PaddleOCR (PP-OCRv5, es)" of the master table of the phase 2 about RapidOCR, both of you get to the right place: **PP-OCRv5 mobile** in the isolated bank.

**But `ocrmypdf.md` §3.4 also contains an imprecision of its own** that it is appropriate not to propagate:
he says he `backend="torch"` de docling falls to PP-OCRv4. Medido, **no**: resolution in docling 2.120.3 is *first by language and only after by backend*. For any language of the PP-OCRv6 ensemble (including `en`, `ch` and `es`) resolves **PP-OCRv6 small in the four backends**. The PP-OCRv4 only appears with `backend="torch"` **and** a writing family language outside that set:

| backend | `english` | `es` | `latin` |
|---|---|---|---|
| onnxruntime | PP-OCRv6 small | PP-OCRv6 small | PP-OCRv5 mobile |
| **torch** | **PP-OCRv6 small** | PP-OCRv6 small | **PP-OCRv4 mobile** |
| paddle | PP-OCRv6 small | PP-OCRv6 small | PP-OCRv5 mobile |
| openvino | PP-OCRv6 small | PP-OCRv6 small | PP-OCRv5 mobile |

**And this reopens the explanation of asymmetry.** `ocrmypdf.md` §3.4 attributes to the backbone difference (v5 mobile versus v6 medium) that RapidOCR does not solve d3. **Measure, that explanation is insufficient:** Docling+RapidOCR torch runs **PP-OCRv6 small**, I mean the same generation backbone as PaddleOCR, and **also solves d3** (75,9 % a dpi native, 39,2 % at its best point). The three remaining candidates, in order of weight:

1. **The size of the model, not its generation:** *medium* compared with *small* and *mobile*. It's the variable that separates the only one that solves the rest. **PENDING** isolate: PP-OCRv6 would need to run *small* and *medium* with the same engine and the same inputs.
2. **The language of the recognizer:** PaddleOCR Runs `es`; RapidOCR isolated run `ch` (`LangRec.CH`, that's what you set `ocr_motor.py`) and docling run `en`. The reference is Spanish. **PENDING.**
3. **The detector:** docling fixes the detector on `ch` (`_RAPIDOCR_DET_MODEL_LANG = "ch"`) regardless of the language of recognition. **PENDING.**

**What is established for the selection of FileX engine — MEASURED:** the asymmetry between PaddleOCR and all other in severe degradation is **real, big (2,5 % compared with 39–77 %) and it's not resolution**, because it persists after correcting the dpi **is not "v5 vs v6"»**, 'Cause there's a v6 on the missing side.

---

## 7. Cost: time and VRAM

### 7.1 Time

Two passes, because one cannot give the two things: the thread that shows `nvidia-smi` each 100 ms for the peak of VRAM **inflates the medians between a 30 and a 60 %** (each sample launches a process (`41_run_tiempos.sh`, `SIN_MUESTREO=1`) the two games are in `json/`.

**MEASURED** — median n=9, ms, GPU, no sampler:

| Engine | Document | native dpi | extracted | 200 dpi | **native vs 200** |
|---|---|---:|---:|---:|---:|
| RapidOCR | pathological (200) | 465,3 | 221,4 | 465,3 | ×1,00 (it's the same) |
| | d1 (150) | 149,3 | 132,5 | 221,3 | **×1,48** |
| | d2 (100) | 82,1 | 80,5 | 214,9 | **×2,62** |
| | d3 (100) | 69,1 | 68,6 | 216,5 | **×3,13** |
| PaddleOCR | pathological (200) | 270,6 | 227,9 | 270,6 | ×1,00 |
| | d1 (150) | 151,3 | 147,0 | 226,2 | **×1,50** |
| | d2 (100) | 90,7 | 87,3 | 216,7 | **×2,39** |
| | d3 (100) | 82,6 | 82,9 | 197,2 | **×2,39** |
| EasyOCR | pathological (200) | 537,4 | 450,6 | 537,4 | ×1,00 |
| | d1 (150) | 276,6 | 281,7 | 426,2 | **×1,54** |
| | d2 (100) | 183,8 | 180,1 | 459,7 | **×2,50** |
| | d3 (100) | 309,2 | 309,4 | 530,2 | ×1,71 |

Tags: RapidOCR `SUCIA(pico 12 %)`, PaddleOCR `limpia`, EasyOCR `limpia`.

**Savings follow the avoided interpolation factor**, as it can be expected of a cost that scales with the number of pixels: ×1,33 avoided in d1 → ~×1,5 savings; ×2 avoided in d2/d3 → ×2,4–3,1. For the pathological, which was already in their native dpi, the savings is **zero by construction**: the A and the C track are literally the same image. That is a good sign that the measure measures what it says.

**The track extracted is marginally faster than via A** (avoids rasterization, although this is not accounted for within the RCU) and, in the pathological, notably: 221 ms compared with 465 ms for RapidOCR, because the embedded JPEG decodes cheaper than the page.

Docling's not got any past clean (**PENDING**); their times, with sampling and **with the machining stage included**, van 417 ms (d3 to 100 (dpi) a 1 176 ms (pathological a 200 dpi). The builder of the `DocumentConverter` costs 0,1 s; the cold load of the complete process, some 20 s.

**Cold cargo** (midsole of the tandas, `limpia` except for indication): RapidOCR **3,4–4,5 s**, PaddleOCR **6,4–17,3 s**, EasyOCR **6,3–13,8 s**.

### 7.2 VRAM — here is the most blunt result

**MEASURED.** VRAM Pico **total card** each 100 ms during the complete sweep (40 inputs, 75→300 dpi), and the exact point at which it climbs.

| Engine | desk base | beak with extracted / native | **peak 300 dpi** | own cost max. | margin remaining |
|---|---:|---:|---:|---:|---:|
| **RapidOCR** | 2 067 MiB | 3 424 MiB | **3 424 MiB** | +1 357 MiB | 8 864 MiB |
| **PaddleOCR** | 2 071 MiB | 3 762 MiB | **7 442 MiB** | +5 371 MiB | 4 846 MiB |
| **EasyOCR** | 2 066 MiB | 5 026 MiB | **11 877 MiB** | +9 811 MiB | **411 MiB** |
| **Docling+RapidOCR torch** | 835 MiB | — | 2 820 MiB | +1 985 MiB | 9 468 MiB |

**Trace of growth — MEASURED:**

| Engine | beak after the images extracted | after 250 dpi | after 300 dpi | **growth by oversampling** |
|---|---:|---:|---:|---:|
| RapidOCR | 3 424 MiB | 3 424 MiB | 3 424 MiB | **+0 MiB** |
| PaddleOCR | 3 762 MiB | 5 406 MiB | 7 442 MiB | **+3 680 MiB** |
| EasyOCR | 5 026 MiB | 10 382 MiB | 11 877 MiB | **+6 851 MiB** |

**The notice of the order is confirmed and extended.** The commission warned that *PaddleOCR* he's picted 12 025 MiB with images to **600 dpi**. Measured here: **EasyOCR arrives 11 877 of 12 288 MiB —a 411 MiB to exhaust the card—with images only 300 dpi**, half resolution, and it comes there with a single page document. VRAM’s budget of the sidecar (son 6) cannot be fixed by motor: it must be fixed **by motor and by entry resolution**, or the
resolution eats it.

**RapidOCR is the only insensitive dpi in VRAM** (+0 MiB between the image extracted and 300 dpi): its ONNX route hits the page and does not grow with it. It is its real advantage, and does not appear in any previous table.

*Comparibility note:* the desktop base line changed during the session (2 067 MiB in the matrix batch, 835 MiB on docling). That's why the comparable column between engines is **cost**, not the absolute peak; the absolute peak is the one that matters for the card budget at that particular time.

### 7.3 The custom hypothesis, contrasted

> *«not to overshow is faster and cheaper in VRAM And more accurate — if so, it is a decision without counterparts»*

**MEASURED — two out of three without exception, the third with the exception of the localized:**

| | is fulfilled? | evidence |
|---|---|---|
| **faster** | **Yes, always** | ×1,48 to ×3,13; never worse (the worst case is ×1,00, when I was already in native) |
| **cheaper in VRAM** | **Yes, always** | 0 to 6 851 Less MiB; never again |
| **more precise** | **Not always** | +73,4 pp with PaddleOCR; but **−11,4** with RapidOCR and **−17,7** with Docling+RapidOCR torch in d3 |

**Honest conclusion: it is not a decision without counterparts, it is a decision with a counterpart that can be agreed upon.** The counterpart appears only (a) in the most degraded document of the corpus, (b) with the engines that **they don't solve it anyway**, and (c) moves them between a failure of 77 % and a failure 39 %, I mean, between unreadable and unreadable —2,5 % from CER with the engine that does solve it, plus time and VRAM—it is from
other order. **The decision is correct; the argument "without counterparts" is not correct.**

---

## 8. Verdict on the gap 5 of `HUECOS.md`

### There's still a case that no engine solves?

**No — MEASURED. But d3 is not trivial either, and to say that it is would be as false as saying that no one solves it.**

The facts, without adornment:

- **A four-engineer solves it, and well**: PaddleOCR (PP-OCRv6 medium) to native dpi or with the image extracted, **2,5 % of CER, 2 error characters on 79**, two substitutions of a character (`solo`→`sola`, `pixeles`→`pikeles`). The full sentence is coming out
  **fourth independent confirmation** the discovery of the previous agent, and the first with the entire matrix faced.
- **Three four engines continue to fail in d3 to any resolution**, including native dpi and image extracted: RapidOCR (best 65,8 %), Docling+RapidOCR torch (best 39,2 %), EasyOCR (better 50,6 %). **In the three, the failure was not of the harness.**
- **In d2 there was nothing to correct**: PaddleOCR 0,0 %, RapidOCR 0,0–1,3 %, Docling 0,0 %.
  The 43,0 % EasyOCR is a real EasyOCR fault.

### **If d3 is trivial to native dpi, it should be said with all the letters**

**It's not trivial: it's *asymmetrical*, and that's worse for the corpus.** A difficult case is the one that separates configurations *inside* of the same engine — resolution, preprocessing, parameters. d3 does not do that: for PaddleOCR is a switch (2,5 % or 75,9 %, almost without intermediate states) and for the other three is a flat wall that does not move with anything.

**With all the letters: FileX's OCR Corpus does not have a case that measures improvement margin.** It has three documents that everyone solves 0,0 % (pathological, d1, d2 except EasyOCR) and one that works as a motor selection test. **The gap 5 it's still open and we have to build a d4** — **PENDING**. With what was measured here, a useful d4 would have to:

- **from native dpi higher** (200+), so that the resolution cannot be “arranged” and the degradation of the paper, not in the sampling, is not in the;
- **attack the recognizer, not the detector**: in d3 the three failed engines detect the headline and lose the body. Smaller text, more variety of characters, tildes;
- **wearing tildes and Spanish really** — the current reference has not one. All measured in this project is text without accentuation, and that is a lagoon that is dragging;
- **produce intermediate CER in the plateau**, not a switch 0 % or 76 % and nothing in the middle, the document does not measure a scale.

### What changes in the gap 5

The claim `HUECOS.md` **«RapidOCR does not resolve d3 to any resolution (better case 53,2 %)»** confirmed in the sense and **corrected in number — MEASURED**: without deskew, in a sweep of 12 resolutions plus the two extraction pathways, the best case of RapidOCR is
**65,8 % to 200 dpi**. The 53,2 % of `ocrmypdf.md` including `magick -deskew 40%`, that this report does not apply in any cell.

The statement **«is model limit —PP-OCRv5 mobile versus Paddle's medium—»** remains
**partially refuted** by §6: the limit exists, but it is not the generation of the backbone.
There is a PP-OCRv6 (small, in docling+torch) on the missing side.

And the central recommendation of the gap —**«FileX should read the actual ppps of the embedded image and by default NOT oversample, or remove it without rasterizing»**— **it stands, with a measured tape**: it is correct, but not for “the least, the better”. There is optimal with plateau and there is a limit below (75 dpi breaks RapidOCR in d2 with 44,3 % and Earn EasyOCR in d1 with 12,7 %). The rule needs floor plus roof §9.

---

## 9. The rule for FileX, with its number

**All MEASURED except where indicated.**

### R1 — Read the native ppps, do not suppose them ×1,4.

```
ppp_nativos = ancho_imagen_px / (ancho_pagina_pt / 72)
ppp_ocr     = clamp(ppp_nativos, 100, ppp_nativos * 1.4)
```

- **I'm done ×1,4.** The PaddleOCR Plateau arrives to 140 dpi on an original 100 (≤5,1 % CER) and 160 dpi falls 75,9 %. **×1,4 is the last point measured within the plateau; ×1,6 it's already out.** Between ×1,4 and ×1,6 there are 72 CER points.
- **Floor 100 dpi.** A 75 dpi RapidOCR breaks in d2 (0,0 % → 44,3 %) and EasyOCR is degraded in d1 (0,0 % → 12,7 %). Subsample is not free.
- **Not to use the `dpi` declared the image object without checking**: here it coincided with the calculated in the four documents, but the calculation from the geometry of the page does not depend on the fact that the producer of the PDF has written the header well.
- **Cases that this rule does not cover — PENDING:** pages with several images, images that do not occupy the entire page, PDF with vector text mixed with scan, and PDF without any embedded image (where there is no native dpi) and another criterion is needed).

### R2 — Extract without rasterizing when the page is a single image to full page

Tracks A and B **they match the ones 16 cells of the canonical table**: extract not buy precision. It is chosen for two other reasons, the two measures:

- **It's cheaper**: 221 ms compared with 465 ms on the pathological with RapidOCR; equal or better in the rest. The entire rasterizer is skipped.
- **It does not depend on whether the declared ppps are true.** If the header lies, R1 chooses wrong;
  R2 he can't choose bad because he doesn't choose.

**Status of implementation:** one image, covering the page. Out of that case you have to raster and apply R1. In this corpus, the four documents were fulfilled.

**Implementation:** `pypdfium2` (it's already in `.venv-ai` and in `.venv-paddle`) makes the extraction with `page.get_objects(filter=FPDF_PAGEOBJ_IMAGE)` +
`obj.get_bitmap(render=False)`. **No need to poppler or `pdfimages`**, that do not exist in this Windows.

### R3 — Choosing engine per case, not globally

| situation | engine | why |
|---|---|---|
| **normal case** (clean or ungraded scan) | **Docling + RapidOCR `backend="torch"`** | 0,0 % in the pathological, d1 and d2, in the eight resolutions +1 985 MiB. It's the plan route and there's no reason to change it |
| **severe degradation** (JPEG very compressed, low contrast, noise) | **PaddleOCR** (PP-OCRv6 medium) | the only one that solves d3: 2,5 % compared with 39–77 % of the other three |
| **tight VRAM budget** | **RapidOCR** ONNX | **+0 MiB** between the image extracted and 300 dpi; the only insensitive to resolution |
| **never** | **EasyOCR** | 43,0 % d2 **to all resolutions and also with the image extracted** — it wasn't the harness, and it's stinging 11 877 MiB to 300 dpi |

**How to detect "severe degradation" to shoot the second engine:.** The fact that there is that in d3 the engines fail **detect the headline and lose the body** (`frases_exactas` 0–1 of 3 with a output of less than 30 characters). A heuristic of "poc characters recovered compared with detected text area" is plausible but **not measured**.

### R4 — Fijar `OcrOptions.scale` explicitly in docling. Never leave it by default.

The default value is **3,0 → 216 dpi**, whatever the document is. **MEASURED** by probe:
about d3 arrive **1398×1836 px** to the motor, ×2,16 in this corpus it is benign for Docling+RapidOCR torch, but:

- is a constant that no one chose for these documents;
- with PaddleOCR the equivalent would be catastrophic (75,9 % of CER);
- it costs VRAM and time that is not necessary.

Conversion is `scale = ppp_objetivo / 72`. For R1 about an original 100 dpi:
`scale = 100/72 = 1,389`.

### R5 — The VRAM budget of the sidecar is fixed by motor **and by resolution**

**MEASURED.** The same EasyOCR costs 5 026 MiB with the image extracted and **11 877 MiB** to 300 dpi. A budget expressed only as "EasyOCR = +2 079 MiB (phase) 2, measured to 200 dpi) underestimates the worst case in **more than 4×**. Apply R1 is not just a precision improvement: it is what makes the VRAM budget predictable.

---

## 10. What's left of the

- **Isolate the real cause of PaddleOCR asymmetry** (§6): model size, language of the recognizer, or language of the detector. It is the engine selection question that remains open.
- **Build a `escaneado_d4`** that measures margin and not selection of motor (§8).
- **Corpus with real tilds and Spanish.** No measure of OCR of this project has them.
- **Past clean times for docling** (§7.1) and a CPU/GPU measure of the three tracks.
- **The rule R1 about PDFs that are not “a full page image»** (§9, R2).
- **The Heuristics of Degradation Detection** that would shoot the engine change (§9, R3).
- **`magick -deskew 40%` as a security net**: `ocrmypdf.md` measure it as a stabilizer of the curve **does not apply it in any cell**, so your interaction with the roof rule ×1,4 it's unmeasured.

---

## 11. Rules of the order, completed

| rule | status |
|---|---|
| Write only in `bench/ocr-ppp-nativos.md` and `bench/salidas-ocr-ppp/` | **Met.** `gpu-fase2.md`, `ocrmypdf.md`, `HUECOS.md`, `analysis/`, `corpus/`, `repos/` and `bench/scripts/` without touching. `bench/salidas-fase2/img/` read, not written |
| GPU Lock on all the tandas | **Met.** `gpu_acquire`/`gpu_release` in the 5 tandas; `70_cierre.sh` confirms the free lock at the end |
| Do not install on existing venvs | **Met.** Nothing installed or updated. `pypdfium2 5.13.0` I was already in the two of us |
| Mediums of n≥9, clean label/SUCIA | **Met.** n=9 in the 296 cells; labels in each header `json/`. The 296 they went out of the determinists |
| Delete big outputs, leave `.txt` and `.json` | **Met.** 41,0 MiB of retired PNG; 392 KB of `.txt` and 168 KB of `.json` preserved. `bench/salidas-ocr-ppp/MANIFIESTO.md` |
| Two trouble attempts, then document | **Met.** A bug: `mu.join()` on an unbooted thread killed the serialization of the past (`RuntimeError: cannot join thread before it is started`, `logs/tiempos_*.log`). Corrected and repeated `41_run_tiempos.sh` |
| Explicit timeouts | **Met.** `timeout` in the 14 engine invocations (900–5 400 s). No process hanging |
| Verify `torch.cuda.is_available()` in `.venv-ai` when it's over | **Met.** `torch 2.6.0+cu124`, `cuda disponible True`, `NVIDIA GeForce RTX 3060`. `rapidocr 3.9.2`, `easyocr 1.7.2`, `docling 2.120.3`, `onnxruntime-gpu 1.22.0` intact. `.venv-paddle`: `paddle 3.2.0` with CUDA, `paddleocr 3.7.0` |

**Registered environment warning — MEASURED:** PaddlePaddle 3.2.0 warns every startup that is *compiled with cuDNN 9.9 and the machine has cuDNN 9.5* (`gpu_resources.cc:243 … may cause serious incompatible bug`). All his readings were deterministic and his figures reproduce those of the phase 2, so it doesn't seem to have affected anything, but it's noted.

---

## Files

Everything in `bench/salidas-ocr-ppp/`. Order of implementation, inventory and withdrawal:
**`bench/salidas-ocr-ppp/MANIFIESTO.md`**. Complete tables, including those that did not fit here: **`bench/salidas-ocr-ppp/tablas.md`** (generated by `60_tablas.py`).
