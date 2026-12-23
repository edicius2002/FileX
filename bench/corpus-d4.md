# The escaneado_d4 OCR sample and PaddleOCR asymmetry

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/corpus-d4.md)

**Task G1.** Build an OCR document that sets up configurations within the same engine, with Spanish and real tilds; isolate why PaddleOCR was the only one that solved `escaneado_d3`; and close the CPU/GPU measure `bench/ocr-ppp-nativos.md` §10 left it on.

**Machine:** RTX 3060 12 288 MiB (driver) 572.61, CUDA 12.8), 12 yarns, Windows 10, Python 3.11.9. **Date:** 2026-08-21, 07:20–09:10.
**Test harness:** `bench/lib/harness.sh`, exclusive lock acquired and released in the **nine** tandas. **Outputs:** `bench/salidas-corpus-d4/`. **Corpus new:**
`corpus/pdf/escaneado_d4*.pdf` + `corpus/pdf/MANIFIESTO-d4.md`.

All time measurement is **median n=9**, with two separate passages (one with VRAM sampler, another without it) because the sampling inflates the medians 30-60 %.
The remote desktop session was active all the time: almost everything comes out `SUCIA` and
**structural**.

---

## 0. Verdict, first

1. **MEASURED — THE `escaneado_d4` meets the four criteria of the commission, and the success declared before measuring.** Four engines **19,30 / 36,91 / 41,78 / 61,41 %** CER on the same document: three of the four fall into the band 15-60 %, there's **17,6 points** between the first and the second. *(§5)*
2. **MEASURED — the old metric is blind to the tilds and can be quantified how:
   on 28 cells hide 155 error characters, up to 23 in one cell.** RapidOCR recovers **0 of 35** accented characters `d4` and `ocr_eval.py` he keeps giving it to him 38,59 % instead of 41,78 %. *(§1, §6)*
3. **MEASURED, and it is the main result — PaddleOCR asymmetry is NOT one of three causes that `ocr-ppp-nativos.md` §6 left as candidates.** It's not the size of the model, it's not the language of the recognizer and it's not a language of the detector.
   **It's that RapidOCR normalizes PP-OCRv6 with `mean=std=0,5` when the model was trained with ImageNet statistics.** Run it down the d3 CER
   **75,95 % to 3,80 %** with the same checkpoint: **72,2 points by three numbers in a configuration file.** *(§7)*
4. **MEASURED — THE `lang` PaddleOCR is an empty label on PP-OCRv6.** `lang="es"` and
   `lang="en"` solve the **same pair of checkpoints** and give identical output character to character in the three documents. All the canonical table that says "PaddleOCR (PP-OCRv6 medium, **is**)» I could say `en` without changing a number. *(§7.2)*
5. **MEASURED — the ceiling ×1,4 of the rule R1 It is not safe out of the document where it was measured.** On `d4` (200 native dpi), go up to 280 dpi — exactly ×1,4— worsens PaddleOCR **19,30 % to 36,24 %**. The plateau was measured in an original 100 dpi and not transferred. *(§8)*
6. **MEASURED — the CPU/GPU hypothesis is fulfilled only in half of the corpus.** «RapidOCR on CPU to native dpi ≈ RapidOCR on GPU to 200 dpi» is true in d3 (×1,05) and almost d2 (×1,37), and **false in d1 (×2,26)**. But the result that matters is another: on CPU, RapidOCR to native ppps takes **0,22-1,19 s per page**, which is usable.
   *(§9)*
7. **MEASURED — "CPU and GPU give identical character out" is REFUTED** with the new corpus: **5 of 21 cells** differ, and the CPU is better in two and worse in three. *(§9.3)*
8. **MEASURED, and it is the practical consequence — with the correction of the point 3, a single motor covers the entire corpus and works on CPU.** RapidOCR ONNX with PP-OCRv6 small and the correct standardization da **0,00 / 0,00 / 0,00 / 3,80 / 18,62 %** on pathological, d1, d2, d3 and d4, **is faster than PaddleOCR in four out of five**, start **3,7 s** instead of 18,4 and on CPU it costs **0,32-1,18 s per page**.
   **That's what changes the milestone 6** — not the dpi hypothesis, which is met at a half. *(§9.2, §10)*

---

## 1. The evaluator's pitfall, solved before measuring anything

`bench/scripts/ocr_eval.py` normalizes like this:

```python
s = unicodedata.normalize("NFKD", s)
s = "".join(c for c in s if not unicodedata.combining(c))
s = s.lower()
s = re.sub(r"[^a-z0-9 ]+", " ", s)
```

`á` decomposes `a` + combination accent and accent is discarded; `ñ` becomes `n`; `ü` in `u`. **`razon` and `razón` distan 0.** Adding a accented document without touching this does not measure anything.

`bench/scripts/` is a shared harness, so the new evaluator is **he's got a drink** to
`bench/salidas-corpus-d4/ocr_eval_d4.py`. The original **it's not touched**. The new report **both** readings on the same output:

| metric | normalization | for what |
|---|---|---|
| `cer_ascii` | **identical** to `ocr_eval.py` | comparability to 296 cells already measures |
| `cer_acentos` | NFC, tiny, conserves `[a-z0-9áéíóúüñ ]` | measure Spanish for real |

Add the **breakdown by letter-size block** (title / subtitle / body / small letter), which is what allows to distinguish a detection failure from one of recognition, and the counting of **accentuated characters recovered**.

---

## 2. The design of the `d4`, and why each decision

`bench/scripts/gen_corpus_ocr.sh` is also shared harness — regenerate d1/d2/d3, which are the basis of 296 cells—so he copied and adapted to
`bench/salidas-corpus-d4/gen_corpus_d4.py`. The original **it's not touched**.

| condition of the commission | how to meet | verification |
|---|---|---|
| **((a) native dpi ≥ 200** | page master **600 dpi** (3882×5376) instead of 300, for a variant to 200 dpi remains a **reduction ×3** and not an expansion | `preparar_img.py` recalculates dpi with the formula R1: **200,0** in five variants, **240,0** in `d4f` |
| **((b) Attacking the recognizer** | **four font sizes on the same page**: 24 pt (title), 13 pt (subtitle), 11 pt (body, 6 lines), **7 pt (small letra, 4 lines)**. A 200 dpi the small block measures 19,3 px of body | §5.2, with count of detected boxes |
| **(c) tilds and real Castilian** | 610 characters `á é í ó ú`, `ñ`/`Ñ`, `ü`, `¿`, `¡`, figures and scores. **35 accentuated characters** | `d4_texto.py` is a unique source of truth: the generator matters **and** the evaluator, so the page and the reference can't diverge |
| **((d) Intermediate CER** | two mechanisms: the four font sizes produce fault **graduate**, and the reference **610** characters quantifies the CER to **0,16 points** by character instead of **1,27** of the 79 d1-d3 characters | §4 |

**With 79 characters may not have gradient even if the document has.** That is a limit of the old corpus that no choice of degradation fixes: each character was worth 1,27 CER points, and with that «0 % or 76 %» is not a document switch, it is partly a scale device.

**Fixed seed.** The generator passes `magick -seed 20260821`. Without her `+noise Gaussian` is random and the corpus is not reproducible. **Tested — MEASURED:** two consecutive executions give **JPEG's same sha256** and **different sha256 from PDF**, because ImageMagick is a `/CreationDate` and **no honor `SOURCE_DATE_EPOCH`** (tested with two PDFs generated with the same variable of environment: different hashes
in `corpus/pdf/MANIFIESTO-d4.md` §3.

---

## 3. The screening: six candidates and five ablations

**MEASURED**, n=1 by cell (to choose from do not require mediums; the validation of the chosen one is n=9 and reproduced these figures **exactly**). CER with accents.

| candidate | dpi | ang | noise | `+level` | blur | q | PaddleOCR | Docling+Rapid | RapidOCR | EasyOCR |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `d4_limpio` (control) | 200 | 0 | — | — | — | 95 | 0,00 | 0,00 | 1,17 | 0,50 |
| `d4a` | 200 | 2 | 0,20 | `12%,90%` | 0,4 | 60 | 0,00 | 7,05 | 1,51 | 0,34 |
| `d4b` | 200 | −3 | 0,35 | `20%,84%` | 0,8 | 45 | 0,17 | 18,46 | 2,18 | 27,68 |
| `d4c` | 200 | 3 | 0,50 | `28%,78%` | 1,2 | 32 | 0,67 | 22,99 | 15,60 | 15,10 |
| **`d4` (was `d4d`)** | **200** | **−4** | **0,65** | **`34%,72%`** | **1,6** | **24** | **19,30** | **36,91** | **41,78** | **61,41** |
| `d4e` | 200 | 4 | 0,80 | `40%,68%` | 2,0 | 18 | 70,97 | 88,59 | 92,45 | 73,32 |
| `d4f` | 240 | 3 | 0,55 | `30%,76%` | 1,4 | 28 | 0,67 | 22,15 | 6,04 | 17,95 |

**Why the other five are discarded as a canonical document:**

- **`d4a`** and **`d4b`**: PaddleOCR ≤0,17 %. They reproduce the d1/d2 problem—the best engine solves it effortlessly—and they don't measure any room for it.
- **`d4c`**: PaddleOCR 0,67 %. Good document *intermediate* (RapidOCR 15,60 and Docling 22,99 they're in the band, but the best engine still doesn't have a margin.
  **It is preserved in the corpus**: it's the previous step and uses it 3.
- **`d4e`**: the four above 70 %. It is the flat wall that already had d3: it does not discriminate. **Preserved** as a top-tight: it serves to check that a heuristic of "several degradation" shoots.
- **`d4f`** (240 dpi): PaddleOCR 0,67 %, RapidOCR 6,04 %. Interesting for something else — it has the same degradation parameters as a midpoint but **40 % more resolution**, and that only buys advantage from small engines—but as a difficult case it doesn't work. **Preserved** by comparison.

**The ablation of a factor every time** (from the beginning of `d4`, in `tmp/`, they don't go to the corpus) says **which degradation edge breaks the OCR — MEASURED**:

| variant | what changes compared with `d4` | PaddleOCR | RapidOCR | Docling+Rapid | EasyOCR |
|---|---|---:|---:|---:|---:|
| `d4` | — | 19,30 | 41,78 | 36,91 | 61,41 |
| `abl_blur12` | blur 1,6 → **1,2** | **2,68** | **19,30** | 30,37 | 55,37 |
| `abl_jq45` | JPEG 24 → **45** | 24,66 | 41,95 | 34,40 | 60,07 |
| `abl_niv20` | cross-check `34%,72%` → **`20%,84%`** | 3,69 | 31,38 | 35,40 | 56,54 |
| `abl_rui35` | noise 0,65 → **0,35** | **36,24** | 35,91 | 35,07 | 56,54 |
| `abl_ang0` | rotation −4° → **0°** | 8,05 | 40,60 | 36,24 | 39,77 |

**Two readings that were not obvious:**

1. **The blur is the dominant edge.** Get him down 1,6 to 1,2 divides the CER from PaddleOCR by 7 (19,30 → 2,68) and the RapidOCR for 2,2. No one else does that.
2. **Remove noise Emerging the result — MEASURED.** Noise 0,35 instead of 0,65, PaddleOCR passes from 19,30 to **36,24 %**. The file also weighs half (42 847 vs 103 369 bytes), which is the track: **the gaussian noise acts as a shattered and forces the JPEG to q=24 to keep in detail that if it does not collapse in flat blocks**. It's contraintuitive and it's exactly the kind of thing that just pops up running.

---

## 4. The canonical table of `escaneado_d4`

**MEASURED**, median n=9, GPU, a **native dpi** (rule R1), the **28 determinist cells** (identical text 9 sometimes). Format: **CER with accents / CER ascii**.

| document | PaddleOCR (v6 medium) | Docling+RapidOCR torch (v6 small) | RapidOCR (v5 mobile) | EasyOCR |
|---|---:|---:|---:|---:|
| `d4_limpio` (control) | **0,00** / 0,00 | 0,00 / 0,00 | 1,17 / 0,50 | 0,50 / 0,50 |
| `escaneado_d4a` | 0,00 / 0,00 | 7,05 / 6,71 | 1,51 / 0,67 | 0,34 / 0,34 |
| `escaneado_d4b` | 0,17 / 0,00 | 18,46 / 18,12 | 2,18 / 0,34 | 27,68 / 27,18 |
| `escaneado_d4c` | 0,67 / 0,00 | 22,99 / 22,48 | 15,60 / 11,91 | 15,10 / 13,76 |
| **`escaneado_d4`** | **19,30** / 18,46 | **36,91** / 36,24 | **41,78** / 38,59 | **61,41** / 59,56 |
| `escaneado_d4e` | 70,97 / 70,47 | 88,59 / 88,42 | 92,45 / 92,11 | 73,32 / 72,32 |
| `escaneado_d4f` (240 dpi) | 0,67 / 0,00 | 22,15 / 21,98 | 6,04 / 2,18 | 17,95 / 16,11 |

**Control matters.** `d4_limpio` comes to 0,00-1,17 %: the typography, the size of the letter and the chosen text **no** all that is measured above comes from degradation, not from the design of the page. Without that control, a 61 % of EasyOCR would be ambiguous.

---

## 5. Meets the requirement `escaneado_d4` the four criteria? With all the letters

**The success criterion was declared before measuring:** *at least one engine between 15 % and 60 % of CER, and at least two separate engines by more than 10 points.*

### 5.1 The success criterion: **Yes, with room to spare**

| demand | result | verdict |
|---|---|---|
| ≥1 motor in the band 15-60 % | **three**: PaddleOCR 19,30, Docling+Rapid 36,91, RapidOCR 41,78 | **COMPLIANT** |
| ≥2 engines separated by >10 points | Paddle↔Docling **17,6**; Paddle↔Rapid **22,5**; Docling↔Easy **24,5** | **COMPLIANT** |

### 5.2 The four criteria `ocr-ppp-nativos.md` §8, one by one

| # | criterion | verdict | evidence |
|---|---|---|---|
| **to** | **native dpi ≥ 200** | **COMPLIANT** | 200,0 dpi calculated from the geometry of the page (1294 px / (465,84 pt / 72)); 240,0 in `d4f`. You can't "arrange" by lowering the resolution: it's already on your floor |
| **b** | **attack the recognizer, not the detector** | **Meets the measured requirement** | see below |
| **c** | **real Spanish and Spanish** | **COMPLIANT** | 35 accentuated characters, `ñ`/`Ñ`, `ü`, `¿`, `¡`. And the metric you see exists |
| **d** | **Intermediate CER, not a switch** | **COMPLIANT** | the family runs through 0,00 → 0,17 → 0,67 → **19,30** → 70,97 for PaddleOCR and 0,00 → 7,05 → 18,46 → 22,99 → **36,91** → 88,59 for Docling+RapidOCR. They are scales, not switches |

**The criterion (b), measured and unconstrued.** The page has **12 linens**. Breakdown by block over `escaneado_d4` says where each engine fails:

| engine | title | subtitle | body (11 pt) | **small letter (7 pt)** |
|---|---:|---:|---:|---:|
| PaddleOCR v6 medium | 0,00 | 0,00 | **1,60** | **58,69** |
| Docling+RapidOCR torch | 0,00 | 0,00 | 6,09 | **75,12** |
| RapidOCR v5 mobile | 4,00 | 11,63 | 14,42 | **74,65** |
| EasyOCR | 0,00 | 53,49 | 59,94 | **75,12** |

And the raw output teaches it without ambiguity `escaneado_d4`:

```
INFORME DE DIGITALIZACIÓN Expediente núm. 4.827/2026 - Archivo Histórico El dia 14 de
marzo se recibió la solicitud de análisis técnico sobre veintiún volúmenes encuadenados
en piel. La comisión determinó que la reproducción fotográfica debia realizarse con
iluminación difusa y sin contacto, segùn la norma UNE 15-402, para evitar daños añadidos
en los pliegos más frágiles del año 1893 62=06 3k0020 98 940aρ10m7 1μ9ma20 bm5mm 5m2a10
sue ba mvsian amagaafca akmgvaca da| kegajo as reaponsabdidad del area de consarvalión
prevanaiva .4mmvkm2b06 050g06.7 8. 94ky 12.K 9μm0an amva0d19
```

**The four lines of the 7 pt are DETECTED and transcribed as garbage.** That is a failure of the recognizer, not the detector: it is exactly what the criterion (b), and it is the opposite of d3, where the failed engines recovered the holder and **they didn't emit anything** of the body.

RapidOCR on the same file:

```
INFORME DE DIGITALIZACION Expediente num, 4.827/2026-Archivo Histonco El dia 14 de marzo
se recbio la soicitud de analisis tecnico sobre veintian voumenes encuadernados en piel.
La comision determind gue la reproduccion fotografca debiarealizarse con lumnacon dfusay
sin contacto, segun la norma UNE 15-402, para evitar danos anaddos en los pliegos mas
fragiles del ano 1893.
```

Here the small block disappears — detection failure— **and besides, there's no tilde**: `DIGITALIZACION`, `Histonco`, `analisis`, `tecnico`, `comision`, `danos`,
`anaddos`, `ano`. **0 of 35 accentuated characters.** With the old metric that costs 38,59 %; with the new, 41,78 %.

### 5.3 What `escaneado_d4` **no** resolves

- **EasyOCR is still a wall**: 61,41 % in d4 and 73,32 % in d4e, without useful intermediate states. For EasyOCR the corpus continues to measure motor selection.
- **`d4e` it's a new d3**: the four above 70 %. It is preserved on purpose, but it is not the useful case.
- **It's a synthetic document.** It measures synthetic degradation (rotate, defocus, lower contrast, noise, JPEG). A real scan adds a shadow of binding, curvature and transparency of the paper, which are not here. **PENDING.**

---

## 6. How much the blind metric hides from the tilds

**MEASURED** on the 28 validation cells. `ocultos` = characters of error
`ocr_eval.py` **don't count**.

| engine | document | dt. with accents | dist. ascii | **hidden** | recovered accents |
|---|---|---:|---:|---:|---:|
| PaddleOCR | `escaneado_d4` | 115 | 110 | **5** | 19/35 |
| PaddleOCR | `escaneado_d4c` | 4 | 0 | **4** | 31/35 |
| PaddleOCR | `escaneado_d4f` | 4 | 0 | **4** | 31/35 |
| RapidOCR | `escaneado_d4` | 249 | 230 | **19** | **0/35** |
| RapidOCR | `escaneado_d4c` | 93 | 71 | **22** | 6/35 |
| RapidOCR | `escaneado_d4f` | 36 | 13 | **23** | 10/35 |
| RapidOCR | `escaneado_d4b` | 13 | 2 | **11** | 23/35 |
| EasyOCR | `escaneado_d4` | 366 | 355 | **11** | 4/35 |
| Docling+Rapid | `escaneado_d4` | 220 | 216 | **4** | 17/35 |

*(The complete table of the 28 cells are in `bench/salidas-corpus-d4/tablas.md` T3.)*

**Totals — MEASURED: 155 hidden error characters 28 cells, half 5,54, maximum 23.** The worst cases are not the most difficult documents: they are the **intermediate**, where the engine closes the letters and fails the accents `escaneado_d4c` with RapidOCR the old metric da 11,91 % and the real one is 15,60 % — **a 31 % relative error down**. And in the document *clean*, RapidOCR passes from 0,50 % (ascii) a 1,17 %
(accents): the blind metric infravalrous **×2,3** right where more precision is required.

**Consequences for FileX — honest statement:** the 296 cells of
`ocr-ppp-nativos.md` **remain valid for what they measure**, because his reference doesn't have a tilde: there `cer_ascii == cer_acentos` what can't be extrapolated to Spanish. **Any OCR quality figure in Spanish that FileX publishes has to get out of the metric with accents.**

---

## 7. PaddleOCR asymmetry: three refuted hypothesis and the cause found

`bench/ocr-ppp-nativos.md` §6 left three candidates, in order of weight: **(1) model size**, **(2) the language of the acknowledgment**, **(3) the language of the detector**.
All three of them crossed over **d3** (100 native dpi, reference without tilds) and
**d4** and **d4c** (200 dpi, accentuated reference), with two instruments:

- **PaddleOCR forcing model names.** Same engine, same preprocessed, same image: the only thing that changes is the checkpoint
  `C:\Users\krato\.paddlex\official_models`, **outside the venv**.
- **RapidOCR ONNX with `Global.model_root_dir`** pointing to a directory of the agent, **to not write inside `.venv-ai`**. Verified at the end: the directory `.venv-ai\Lib\site-packages\rapidocr\models\` preserves its 10 files with date of **19 August**, without touching.

### 7.1 Hypothesis 1 — model size: **REFUTED as a cause**

**MEASURED.** CER with accents. The three sizes of PP-OCRv6, in the two engines:

| PP-OCRv6 size | **PaddleOCR** d3 | **RapidOCR** d3 | PaddleOCR d4 | RapidOCR d4 |
|---|---:|---:|---:|---:|
| **medium** | **2,53** | **3,80** | 19,30 | 22,82 |
| **small** | **3,80** | **75,95** | 19,80 | 36,91 |
| **tiny** | 43,04 | 43,04 | 31,88 | 39,60 |

**The same nominal checkpoint (PP-OCRv6 small) da 3,80 % in PaddleOCR and 75,95 % in RapidOCR on d3: 72,2 points of difference with the same weights.** The size cannot be the cause of a difference that appears with fixed size.

There's a second sign that the variable was misproposed: **he's not monotonous**. In RapidOCR, `tiny` (43,04) is **best** that `small` (75,95) about d3. A smaller model cannot be better by capacity.

**Cruise detector × recognition** (PaddleOCR, PP-OCRv6) — **MEASURED**:

| detector | acknowledgment | d3 | d4c | d4 |
|---|---|---:|---:|---:|
| medium | medium | **2,53** | 0,67 | 19,30 |
| medium | small | 8,86 | 1,01 | **17,45** |
| small | medium | 3,80 | 1,01 | 22,99 |
| small | small | 3,80 | 1,01 | 19,80 |

Inside PaddleOCR the size moves little: between 2,53 and 8,86 in d3, 17,45 and 22,99 d4. **Compared with the 72 difference points between engines, it's noise.**

### 7.2 Hypothesis 2 — the language of the acknowledgment: **PP-OCRv6, real PP-OCrv5**

**MEANING FOR THE PROVISION OF THE CODE AND REVED BY EXECUTION.** In PaddleOCR 3.7.0 (`_pipelines/ocr.py:318`), `_get_ocr_model_names` do, stop **any** language of the whole `_PPOCRV6_LANGS` (including `ch`, `en`, `japan` and all `LATIN_LANGS` safe `pi`):

```python
if ppocr_version == "PP-OCRv6":
    if lang in _PPOCRV6_LANGS:
        return "PP-OCRv6_medium_det", "PP-OCRv6_medium_rec"
```

That is: **`lang="es"` and `lang="en"` back exactly the same pair of checkpoints.** In RapidOCR the same goes through another way: PP-OCRv6 files are called `multi_PP-OCRv6_det_*` and `multi_PP-OCRv6_rec_*` — **there is a single multilingual model and there is no language variable**.

**Checked out — MEASURED:**

| configuration | d3 | d4c | d4 |
|---|---:|---:|---:|
| PaddleOCR `lang="es"` | 2,53 | 0,67 | 19,30 |
| PaddleOCR `lang="en"` | **2,53** | **0,67** | **19,30** |

Identic in the three cells, and the outputs coincide character to character.
**The label "PaddleOCR (PP-OCRv6 medium, `es`)» of the canonical table
`ocr-ppp-nativos.md` §3 is correct but misleading: the `es` he's not doing anything.**

In **PP-OCRv5** the language is a real variable, because there is a recognition by writing system **fixed detector** (`PP-OCRv5_server_det`) — **MEASURED**:

| PP-OCRv5 | d3 | d4c | d4 |
|---|---:|---:|---:|
| `latin_PP-OCRv5_mobile_rec` | **6,33** | **1,51** | **17,28** |
| `en_PP-OCRv5_mobile_rec` | 7,59 | 3,86 | 30,37 |
| `PP-OCRv5_server_rec` (chinese) | **25,32** | **20,64** | **40,94** |

**The Chinese Recognitionist costs 19,0 points in d3 and 23,7 compared with the Latino.** And that matters to FileX directly, because **`bench/scripts/ocr_motor.py` fixed
`LangRec.CH`**: the RapidOCR configuration that the project uses as a Spanish base line with a Chinese recognizer. Also confirmed within RapidOCR:

| RapidOCR PP-OCRv5 mobile | d3 | d4c | d4 |
|---|---:|---:|---:|
| `Rec.lang_type = ch` (what FileX uses today) | 77,22 | 15,60 | 41,78 |
| `Rec.lang_type = latin` | 75,95 | **9,56** | **36,24** |

**But it doesn't explain asymmetry**: in d3 the difference is 1,3 points and the failure follows 76 %.

### 7.3 Hypothesis 3 — the language of the detector: **VACY in v5/v6, measurable only in v4**

In PP-OCRv6 the detector is `multi`, in PP-OCRv5 the RapidOCR catalogue only brings `ch_PP-OCRv5_det_mobile/server`: **there is no detector in another language**. The variable only exists in PP-OCRv4 — **MEASURED**:

| RapidOCR PP-OCRv4 mobile, `Rec = ch` | d3 | d4c | d4 |
|---|---:|---:|---:|
| `Det = ch` | 58,23 | 18,79 | 44,30 |
| `Det = en` (`en_PP-OCRv3_det_mobile`) | 75,95 | 10,74 | 44,63 |
| `Det = multi` (`multi_PP-OCRv3_det_mobile`) | 46,84 | 15,27 | **61,07** |

Change a lot, yes, but **without direction**: `multi` is the best in d3 and the worst in d4. And none approach PaddleOCR. **It's not the cause.**

### 7.4 What is: the NORMALIZATION of the detector

Discarded all three, the pipe was left. The first suspicion—which RapidOCR discards lines with `Global.text_score < 0,5` while PaddleOCR brings the threshold to 0—
**it was refuted as clean as possible: it does not move a tenth.**

**MEASURED**, RapidOCR PP-OCRv6 small:

| change over the flaw | d3 | d4c | d4 |
|---|---:|---:|---:|
| — (defect) | 75,95 | 29,36 | 36,91 |
| `Global.text_score = 0,0` | **75,95** | **29,36** | **36,91** |
| `Global.text_score = 0,1` | 75,95 | 29,36 | 36,91 |
| `Global.use_cls = false` | 75,95 | 29,36 | 36,91 |
| `Det.unclip_ratio = 2,0` | 75,95 | 29,53 | 37,25 |
| `Det.box_thresh = 0,3` | 75,95 | **7,05** | 30,54 |
| `Det.limit_side_len = 1200` | **49,37** | 29,36 | 36,91 |

Two knobs move something (`box_thresh` d4c, `limit_side_len` in d3) and no one explains the step **A/B in both directions** on the internal re-scaling of the detector —RapidOCR uses `limit_side_len=736` with `limit_type=min`, PaddleOCR uses `64`, so on d3 (647×850) RapidOCR **wide** the page and PaddleOCR not—and
**also was refuted**: RapidOCR with `64` continues in 75,95 and PaddleOCR with `736` continues in 3,80.

The answer was to compare the **two configuration files of the same model**:

| | PaddleX (`~/.paddlex/official_models/PP-OCRv6_small_det/inference.yml`) | RapidOCR (`rapidocr/config.yaml`) |
|---|---|---|
| `mean` | **`[0,485, 0,456, 0,406]`** (ImageNet) | **`[0,5, 0,5, 0,5]`** |
| `std` | **`[0,229, 0,224, 0,225]`** (ImageNet) | **`[0,5, 0,5, 0,5]`** |
| `thresh` | 0,2 | 0,3 |
| `box_thresh` | 0,45 | 0,5 |
| `unclip_ratio` | 1,4 | 1,6 |
| `max_candidates` | 3000 | 1000 |

**The same weights with different input normalization.** The `inference.yml` which Baidu distributes **next to the model** declares statistics of ImageNet; RapidOCR applies 0,5/0,5 to all versions alike.

**A/B — MEA.** RapidOCR ONNX, PP-OCRv6 **small**, same checkpoint in the five rows:

| configuration | d3 | d4c | d4 |
|---|---:|---:|---:|
| defect of RapidOCR | **75,95** | 29,36 | 36,91 |
| only post-process of PaddleX (`thresh`/`box_thresh`/`unclip`/`max_cand`) | 75,95 | 32,21 | 36,58 |
| **only `mean`/`std` imageNet (ordinary RGB)** | **11,39** | 1,01 | 20,13 |
| **only `mean`/`std` of ImageNet (BGR order))** | **8,86** | 1,01 | 18,79 |
| **standardization + post-process of PaddleX** | **3,80** | **1,17** | **18,62** |
| *(reference: PaddleOCR with the same PP-OCRv6 small)* | *3,80* | *1,01* | *19,80* |

**With all the letters: normalization only is worth 64,6 CER points in d3 (75,95 → 11,39); the post-process is worth nothing (0,0 points); and the two together reproduce the figure of PaddleOCR exactly: 3,80 %.**

It works the same with `medium`: RapidOCR PP-OCRv6 medium with the standardization of PaddleX da **2,53 %** in d3 — the exact number of PaddleOCR.

And also improves the old configuration: RapidOCR **PP-OCRv5 mobile** with those values passes from **77,22 % to 54,43 %** d3 and 15,60 % to **8,05 %** d4c.

### 7.5 What this means to FileX

1. **Asymmetry was not model: it was a defect in RapidOCR configuration 3.9.2 with the PP-OCRv6 family.** The conclusion of `HUECOS.md` («is model limit — PP-OCRv5 mobile versus Paddle's medium» and partial correction of
   `ocr-ppp-nativos.md` §6 («is not the generation of the backbone; perhaps the size»)
   **two more over**: it's neither generation, nor size, nor language.
2. **Docling inherits the defect.** `Docling + RapidOCR backend="torch"` is the route that the FileX plan gives for good and builds RapidOCR with default parameters: that's why it gives 75,9 % d3 en `ocr-ppp-nativos.md` §3. **It's correctable from the outside**, without patching the package, passing the parameters of the detector.
3. **It is the cheapest correction measured in this project**: six numbers in a dictionary by **72,2 CER points**.
4. **And leave a general rule, not a patch:** *when the engine and model come from different projects, it is necessary to check that the preprocessing that the engine applies is the one that declares the model configuration file.* It's the same kind of failure that
   `onnxruntime-gpu` falling to CPU in silence: nothing makes mistake, it only gets worse.

### 7.6 The test that closes the argument: count boxes

**MEASURED.** The page `d4` has **12 linens**; of the `d3`, **3**. Text box count back the detector:

| configuration | d3 (3 linens) | d4c (12) | **d4 (12)** |
|---|---:|---:|---:|
| PaddleOCR PP-OCRv6 medium | **3/3** | 12/12 | **12/12** |
| PaddleOCR PP-OCRv6 small | **3/3** | 12/12 | 11/12 |
| RapidOCR PP-OCRv6 small, **defect** | **1/3** | 10/12 | **8/12** |
| RapidOCR PP-OCRv5 mobile, defect | **1/3** | 11/12 | 8/12 |
| **RapidOCR PP-OCRv6 small + standardization of PaddleX** | **3/3** | **12/12** | **12/12** |

This makes the argument to measure and closes the two questions at once:

- **The RapidOCR failure in d3 is from the DETECTOR: finds 1 line of 3.** It's not that he reads wrong; he doesn't see **normalization fixes it: it goes to 3 of 3.**
- **PaddleOCR about `d4` you are 12 of 12 and yet come 19,30 % of CER.** All that mistake is about **acknowledgment**. It is the direct check of the criterion (b).

---

## 8. The rule R1 revised: ceiling ×1,4 not transferred

`ocr-ppp-nativos.md` §9 set `ppp_ocr = clamp(ppp_nativos, 100, ppp_nativos × 1,4)`, with the ceiling justified by a meseta measured **on d3, a document 100 native dpi**. With `escaneado_d4` (200 native dpi) that roof can be tested for the first time at another starting point — **MEASURED**:

| engine | `d4` to 200 dpi (native) | `d4` to **280 dpi (= ×1,4)** | ceiling effect |
|---|---:|---:|---|
| PaddleOCR PP-OCRv6 medium | **19,30** | **36,24** | **+16,9 points, worse** |
| RapidOCR PP-OCRv6 small **fixed** | **18,62** | 28,86 | **+10,2 points, worse** |
| RapidOCR PP-OCRv5 mobile (defecto) | 41,78 | 41,95 | +0,2, indifferent |

**With all the letters: apply the ceiling ×1,4 about an original 200 dpi gets worse at the best engine in 16,9 CER points.** The plateau `ocr-ppp-nativos.md` §5 is a property of the pair (document, motor), not a constant.

**The right reading, and it fits with §7.6:** what you decide is not the factor on the native but **the size in pixels that arrives at the detector**. `d3` to ×1,4 are 907 px wide; `d4` to ×1,4 are **1 812**. They are different regimes and there is no reason for them to share a multiplier.

**Proposal R1 corrected — PENDING de validar fuera de este corpus:**

```
ppp_ocr = clamp(ppp_nativos, 100, 200)      # techo ABSOLUTO, no relativo
```

It supports what is measured here and on `ocr-ppp-nativos.md` §5: d2 and d3 (100 natives) tolerate up to 140 dpi; `d4` (200 natives) is already degraded to 280; and the pathological, which is 200 native, it was always the best case. **An absolute roof 200 dpi does not violate either of the measures and the relative ceiling ×1,4 yes.** The floor 100 it remains unchanged:
remains the measured.

---

## 9. The CPU/GPU measure

`ocr-ppp-nativos.md` §10 was cheap and the design of the sidecar changed, so it was made. **Hypothesis declared before measuring:**

> *RapidOCR on CPU to native dpi ≈ RapidOCR on GPU to 200 dpi. If confirmed, the GPU ceases to be necessary for the FileX OCR and that changes the milestone 6.*

### 9.1 The direct contrast of the hypothesis

**MEASURED.** Medium of n=9, without VRAM sampling, RapidOCR PP-OCRv5 mobile ONNX.

| document | native dpi | **CPU to natives** | **GPU to 200 dpi** | quotient | is fulfilled? |
|---|---:|---:|---:|---:|---|
| `escaneado_d3` | 100 | **219,9 ms** | **208,8 ms** | **×1,05** | **yes** |
| `escaneado_d2` | 100 | 262,6 ms | 192,3 ms | ×1,37 | almost |
| `escaneado_d1` | 150 | 460,6 ms | 203,8 ms | **×2,26** | **no** |
| `patologico_escaneado` | 200 | 995,1 ms | 433,5 ms | ×2,30 | does not apply (he is already a 200) |
| `escaneado_d4` | 200 | 1 192,0 ms | 454,3 ms | ×2,62 | not applicable |

**Verdict: The hypothesis is fulfilled exactly where the pixel savings are maximum and falls as soon as it is not.** It is sustained in d3 (×1,05), almost in d2 (×1,37) and **flaw in d1 (×2,26)**, whose avoided factor is only ×1,33. And for the documents that are already in 200 native dpi — pathological and all `d4`— **comparison does not exist**: there is no interpolation to avoid, so the GPU competes against the CPU on equality and wins
×2,3-2,6.

### 9.2 CPU against GPU to the same resolution — the fact that it does decide

**MEASURED.** CPU/GPU ratio with **same** input image:

| engine | CPU/GPU ratio range | time on CPU to native dpi |
|---|---:|---|
| **RapidOCR** (ONNX, v5 mobile) | **×2,30 – ×3,75** | **0,22 – 1,19 s/page** |
| **RapidOCR corrected** (v6 small + norm. PaddleX) | ×2,30 – ×4,63 | **0,32 – 1,18 s/page** |
| **PaddleOCR** (v6 medium) | **×9,78 – ×13,78** | **0,88 – 5,42 s/page** |
| **EasyOCR** | ×6,54 – ×12,04 | 1,91 – 7,68 s/page |
| **Docling + RapidOCR** (complete pipe) | ×2,84 – ×3,29 | 1,06 – 1,96 s/page (`onnxruntime`) |

**What this means to the milestone 6, with all the letters:**

1. **For RapidOCR the GPU is not necessary: it is a comfort of ×2,3-3,8.** On CPU a page costs less than 1,2 even to 200 dpi. **And the corrected version of §7.4 gives 18,62 % of CER in d4 and 3,80 % in d3 running on CPU** — better than PaddleOCR with GPU (19,30 % and 2,53 %) in the first and equivalent in the second.
2. **For PaddleOCR the GPU is necessary: ×10-14.** 5,4 s per page on CPU is not an option for a service.
3. **Combining 1 and 2 with §7.4: FileX can make PaddleOCR quality OCR without GPU**, using RapidOCR ONNX with PP-OCRv6 small and the correct standardization. That’s what changes the milestone 6 — **not the dpi hypothesis, which is only met in half.**
4. **RapidOCR also wins in cold load**: 3,4-3,7 compared with 18,4 s (PaddleOCR on GPU) and **62,9 s** (PaddleOCR on CPU). For a sidecar that starts on demand, that weighs as much as time per page.

### 9.3 «CPU and GPU give identical output character to character»: **REFUTED**

`gpu-fase2.md` §2 measured it on three RapidOCR and two EasyOCR configurations and concluded that the GPU **not buy precision, only speed**. With the new corpus and the 21 comparable cells — **MEASURED**:

| engine | compared cells | **cells with different output** | increased discrepancy |
|---|---:|---:|---|
| RapidOCR | 9 | **1** | `d3` to 200 dpi: **65,82 % (GPU) vs 70,89 % (CPU)** |
| PaddleOCR | 9 | **1** | `d4`: 19,30 % (GPU) vs 19,63 % (CPU) |
| EasyOCR | 3 | **3** | `d3` to 200 dpi: 59,49 % (GPU) vs 56,96 % (CPU) |

**5 of 21 cells differ.** The nuanced conclusion, which is the useful: *the output matches while the document is easy; in the degradation area where the engine doubts, the device changes the result, and can change it in any direction* —the CPU is better in two cells and worse in three—. **For FileX means that you can not validate on CPU and deploy on GPU by doing the same result**, and that a test
OCR regression has to fix the device.

*Honest Matiz:* EasyOCR differs in the output `d3` to 100 dpi although the CER coincides (54,43 % in the two). It is a permutation of the text, not a change of quality.

### 9.4 Backend by device in docling: confirmed

**MEASURED.** Medium of n=9, complete docling pipe (includes maquetation), to native dpi.

| document | **CUDA `torch`** | **CPU `torch`** | **CPU `onnxruntime`** |
|---|---:|---:|---:|
| `patologico_escaneado` (200) | 736,0 | 2 167,9 | **1 735,3** |
| `escaneado_d1` (150) | 474,7 | 1 468,7 | **1 258,5** |
| `escaneado_d2` (100) | 399,3 | 1 135,8 | **1 056,7** |
| `escaneado_d3` (100) | 370,6 | 1 075,7 | **1 063,2** |
| `escaneado_d4` (200) | 680,9 | 2 237,9 | **1 962,1** |

**On CPU, `onnxruntime` it's faster than it is `torch` in the five rows**, between a 1,2 % and a 20,0 % (average 11,0 %). Confirm the rule that was already measured —*on CPU `onnxruntime`, in CUDA `torch`*— and puts him in this corpus. **The CER is identical in the three columns**, so the choice of backend is purely cost.

### 9.5 VRAM and cold load on the family d4

**MEASURED**, past with sampling (100 (ms), on 7 family images to native dpi (200-240).

| engine | base MiB | after loading MiB | **miB** | **own cost MiB** | cold load |
|---|---:|---:|---:|---:|---:|
| Docling+RapidOCR torch | 2 897 | — | 4 381 | **+1 484** | ~20 (processing)) |
| RapidOCR ONNX | 2 906 | 3 076 | 5 471 | **+2 565** | **3,9 s** |
| PaddleOCR | 2 878 | 3 157 | 5 586 | **+2 708** | 5,5 s |
| EasyOCR | 2 907 | 3 145 | **7 337** | **+4 430** | 7,0 s |

Nothing comes near the worst case of `ocr-ppp-nativos.md` §7.2 (EasyOCR to 11 877 MiB), and the reason is exactly the one that rule predicts: **nothing's overshowing here.** A 200 dpi native EasyOCR costs 4 430 MiB; a 300 dpi coasted 9 811. **Apply R1 is what makes VRAM budget predictable**, and with `d4` see you again.

*Comparability notice:* these figures are **7 images** of 200-240 dpi; those of
`ocr-ppp-nativos.md` §7.2 they wore 40 images of 75 to 300 dpi. These are different tantrum peaks and only the column "own cost" is comparable between motors.

---

## 10. FileX rules that come out of this report

### R6 (new) — Fix the standardization of the RapidOCR detector

**The cheapest of the project: six numbers per 72,2 CER points.**

```python
params = {
    "Det.mean": [0.485, 0.456, 0.406],   # ImageNet: lo que declara el
    "Det.std":  [0.229, 0.224, 0.225],   # inference.yml del propio modelo
    "Det.thresh": 0.2,
    "Det.box_thresh": 0.45,
    "Det.unclip_ratio": 1.4,
    "Det.max_candidates": 3000,
}
```

Apply to **RapidOCR ONNX and Docling+RapidOCR** with the family **PP-OCRv6**. Without it, the detector finds 1 line of 3 in `d3` and 8 of 12 in `d4`.

### R3 revised — Engine Selection Table Changes

**MEASURED.** With R6 applied, the choice of motor `ocr-ppp-nativos.md` §9 R3 it's no longer held up:

| document | PaddleOCR v6 medium (GPU)) | **RapidOCR v6 small + R6 (GPU)** | **RapidOCR v6 small + R6 (CPU)** |
|---|---:|---:|---:|
| `patologico_escaneado` | 0,00 % · 296 ms | **0,00 % · 446 ms** | 0,00 % · 1 024 ms |
| `escaneado_d1` | 0,00 % · 162 ms | **0,00 % · 125 ms** | 0,00 % · 532 ms |
| `escaneado_d2` | 0,00 % · 98 ms | **0,00 % · 78 ms** | 0,00 % · 324 ms |
| `escaneado_d3` | **2,53 %** · 90 ms | 3,80 % · 82 ms | 3,80 % · 380 ms |
| `escaneado_d4` | 19,30 % · 393 ms | **18,62 % · 340 ms** | **18,62 % · 1 178 ms** |

**One single motor covers the entire corpus**, is faster than PaddleOCR in four of the five rows, start in 3,7 instead of 18,4, and **works on CPU**. The rule "severe degradation" → changing to PaddleOCR" loses its motive: the difference that justified it was the configuration defect, not the engine.

*The exception remains `d3`, where PaddleOCR wins 1,27 points — a character on 79. It's not a basis for a switching rule.*

### R4 confirmed and expanded

`OcrOptions.scale` explicit, always. Here it was fixed by document from native ppps (`scale = ppp/72`) and the probe confirms that they arrive at the engine **exactly** the expected pixels: 1294×1716 for `d4`, 647×850 for `d3`, 1552×2080 for `d4f`. With the defect (`scale=3,0` → 216 dpi) `d4` I would have entered ×1,08 —benign—but `d3` to ×2,16, that's where it breaks.

### R7 ((new) — All OCR quality in Spanish, with accented metric

Measured: 155 hidden error characters 28 cells, up to 23 and there's a case—RapidOCR about `d4`— where the engine **he doesn't get one of the 35 accentuated characters** and the old metric gives 38,59 % instead of 41,78 %.

---

## 11. What's left of the

- **Validate R6 outside of this corpus.** Correction is measured on 5 documents and documents 1 page each. Before you enter FileX you have to pass it through the gold standard.
- **The roof of the R1.** The proposal `clamp(nativos, 100, 200)` of §8 fits with everything measured, but **he hasn't swept away** the dpi curve over `d4` as it was done on `d3`.
  The points are missing between 200 and 280 and above 280.
- **`magick -deskew 40%` on the family d4.** Its interaction with the roof remains unmeasured, now with broken documents −4° to +4°.
- **The heuristic of severe degradation** (`ocr-ppp-nativos.md` §9 R3): with `d4` there's already a gradient case against which to calibrate it, and with the counting of boxes of §7.6 there's a candidate sign: **boxes detected compared with text area**. **PENDING.**
- **Realistic degradation.** `d4` is synthetic. Binding shadows, page curvature and paper show-through are absent.
- **EasyOCR remains unused**: 61,41 % in `d4`, 73,32 % in `d4e`, without scale.
- **The CPU load probe failed and CPU tandas do not carry base line.** See §12.

---

## 12. Rules of the order, fulfilled — and what failed

| rule | status |
|---|---|
| Write only in `bench/corpus-d4.md`, `bench/salidas-corpus-d4/` and `corpus/pdf/escaneado_d4*` | **Met.** Teachers, `analysis/`, `repos/`, `bench/scripts/`, `bench/salidas-ocr-ppp/` and reports of other agents, without touching |
| Don't touch `d1`, `d2`, `d3`, `patologico_escaneado` | **Met.** Just reading; his `.pdf` date of the 20 August |
| Copy the shared harnesses instead of modifying them | **Met.** `ocr_eval.py` → `ocr_eval_d4.py`; `gen_corpus_ocr.sh` → `gen_corpus_d4.py`; `20_ocr_lote.py` → `ocr_lote_d4.py`; `21_docling_lote.py` → `docling_lote_d4.py`. The four originals intact |
| GPU Lock on all the tandas | **Met.** `gpu_acquire`/`gpu_release` in the **nine** tandas (written, phase 2, 3, 3b, 3c, 3d, 3e, 4 lock free when finished |
| Do not install `.venv-ai` nor `.venv-paddle` | **Met.** Nothing installed. RapidOCR’s new weights went to `bench/salidas-corpus-d4/modelos/` via `Global.model_root_dir`, and the PaddleXs to `~/.paddlex/`, both **outside the venv**. Verified: `.venv-ai\...\rapidocr\models\` preserves its 10 files with date of 19 August |
| Verify `torch.cuda.is_available()` when it's over | **Met.** `.venv-ai`: `torch 2.6.0+cu124`, `cuda True`, `NVIDIA GeForce RTX 3060`, `onnxruntime 1.22.0`. `.venv-paddle`: `paddle 3.2.0` compiled with CUDA, 1 device, `paddleocr 3.7.0` |
| Mediums of n≥9 with label | **Met.** n=9 in all measurements (the screening, which only chooses candidate, is n=1 and his choice was reproduced **exactly** with n=9). **The 28 validation cells were deterministic.** All the tandas came out `SUCIA` (peaks of the 22 to the 61 %): it's structural, the remote session was active |
| Two passes by sampling conflict/times | **Met.** Pass `_vram` with sampling and past `_t` without him |
| Explicit timeouts | **Met.** `timeout` in the 72 engine invocations (1 800–5 400 s). No process hanging |
| Two trouble attempts, then document | **Met.** See below |
| Delete big outputs, leave `MANIFIESTO` | **Met.** `corpus/pdf/MANIFIESTO-d4.md` with `sha256`, size and exact order 217 MB of discharged weights were removed; the `.txt`, the `.json` and records |

### What failed, with the exact error

1. **CPU load probe returned `-1` in the 11 phase tandas 4.** Cause:
   launched from Git Bash, the son process inherits a `PATH` in unix format (`/c/Windows/System32`) that Windows does not solve, and `subprocess` up
   `FileNotFoundError: [WinError 2] El sistema no puede encontrar el archivo especificado`. **Real implications:** CPU medians §9 **they don't have a base line of occupation**, and at this meeting **two other agents measuring in parallel CPU**. CPU/GPU ratios are therefore a **upper** CPU cost: in a idle machine they would be equal or better. **Corrected in the script**
   (absolute route to `powershell.exe`, verified: return `17`), but **measures were not repeated** for not taking the lock again.
2. **`SOURCE_DATE_EPOCH` ImageMagick's PDF is not reproducible.** Two executions with the same variable give `sha256` the different; the `/CreationDate` change the same.
   Documented at the MANIFIESTO instead of insisting.
3. **`rapidocr` no exposes `__version__`** (`AttributeError`) and its `model_info` is an annoying dictionary that you can't get the name of the checkpoint by attribute;
   I had to look for it by regular expression on the `repr`. Anecdotal, but explains why the checkpoint column of the `.json` from the screening goes out with trash.

---

## Files

Everything in **`bench/salidas-corpus-d4/`**:

| file | description |
|---|---|
| `d4_texto.py` | **unique source of truth** the text and the model |
| `gen_corpus_d4.py` | female candidates (adjusted copy of the `bench/scripts/gen_corpus_ocr.sh`) |
| `ocr_eval_d4.py` | 2 metrics (adapted copy of the `bench/scripts/ocr_eval.py`) |
| `preparar_img.py` | geometry + rasterized to native dpi |
| `ocr_lote_d4.py` | PaddleOCR / RapidOCR / EasyOCR bench with configurable model and pipe |
| `docling_lote_d4.py` | docling with `scale` explicit and probe of real pixels |
| `sondar_modelos.py`, `sondar_paddle.py` | actual model catalog of each engine |
| `sonda_cajas.py` | count of detected boxes (§7.6) |
| `tablas_d4.py` → `tablas.md` | all tables, including those that didn't fit here |
| `run_cribado.sh`, `run_fase2.sh`, `run_fase3{,b,c,d,e}.sh`, `run_fase4.sh` | nine tandas, with her `gpu_acquire`/`gpu_release` |
| `json/`, `texto/`, `logs/` | 60 results files, OCR outputs and complete records |

And in **`corpus/pdf/`**: `escaneado_d4.pdf` (canonical) + `escaneado_d4{a,b,c,e,f}.pdf` +
**`MANIFIESTO-d4.md`**.
