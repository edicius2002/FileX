# 21 August · First review of project findings

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/consolidacion-21ago.md)

**Agent D1.** 21 August 2026, 03:30–04:30. **Without GPU, without new measurements: this report is not measured, reconcil.**

**Integrated sources** (the four reports that were unturned in any master document):

| Time | Report | What does it bring |
|---|---|---|
| 02:44 | `bench/verificador-fidelidad.md` | `min(alfa)` in process, 11 rules of fidelity, and separation in **three groups** |
| 02:48 | `bench/mcp-cabos-sueltos.md` | The five corporals of `RESULTADOS-MCP.md` §13, with your table **12 corrections** in §6 |
| 02:49 | `bench/saturacion-herramientas.md` | **540 runs**: the big catalog **no** the choice is denied |
| 03:07 | `bench/ocr-ppp-nativos.md` | **The canonical table of OCR**, dpi rule and VRAM by resolution |

**Rule that ruled the job:** every number moved to a teacher is not an invented figure **literally** in one of the four reports and is quoted with file and section, **the contradiction is written and the two sites are pointed out** (§4).

---

## 1. The Change Table

### 1.1 `HUECOS.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Head | Two revisions (19/08 and 21/08 00:32) | **Third revision (21/08, 03:30)**, with the summary of what each report closes | the four |
| **§1 · «What's next»** | *«`min(alfa)` … the calculation in process is without writing»*, **734,6 ms** with `magick`; *«rules that demand to compare pixels cost what conversion»* | **TWO.** `min(alfa)` in process: **66,0 ms** in the worst case (PNG 1920×1080 RGBA16 opaque) versus **376,3 ms** of `magick` remedied; **0,23 ms** in the best; **in 7 of 12 cases don't read a single pixel** (0,05–0,17 ms, up to ×13.569). It **preserves** the old figure like what was believed and it is marked that **376 ms is the current** | `verificador-fidelidad.md` §0.1, §0.2, §1.3 |
| §1 (new) | — | **Separation in three groups** with cost: A contract 0,37 ms / 0,032 %; B characterization of the entrance, cacheada por hash; C fidelity **×1.106 contract** and **38,5 % to convert → out of the hot road** | same as above §2.2, §3.1 |
| §1 (new) | — | The **two blind spots closed**: flat on black (I3, **25,9 ms**, a pixel) and GIF generic palette (V9, **0,18 ms in process**) | same as above §5.4 |
| §1 (new) | — | The threshold `txtwrite` **≥10** with your case: `alpha_png-to.pdf` returns `'FX'`; with `>0` to be declared “conserve text» **1 of 9 PDF (11 %)**. Cost 179,3 ms of median = **485× contract** | same as above §4 |
| §1 (new) | — | Revalidated prototype: **3.035 lines**, **5/5 bugs trapped**, **0 false positives in six configurations**, and **11 of 53 they go on to `ok_parcial`** without `min(alfa)` | same as above §5.1, §5.2 |
| §1 · PENDING (new list)) | — | TIFF compressed/GIF (120-180 lines), Adam7 (~40), V2 and V5, VP8L scale bad, Ghostscript OCR, the 7 `no_evaluable`. **And a new gap that's not pixels:** an entrance **poisoned in place** produces output consistent with `returncode 0` and **the contract approves** | same as above §7 + `mcp-cabos-sueltos.md` §5.6 |
| **§3 · «If 27 tools saturate the choice»** | Pending: *«analysis is structural, non-behavioral»* | **RESULT, and against the hypothesis.** 27 tools: **100 %/98 %** of permissive and **0 %/2 %** pitfall; 8 tools: **85 %/77 %** and **15 %/17 %**. p < 0,001 in the two models. **The objective of 4 is held SOLO for cost** | `saturacion-herramientas.md` §3.2, §6 |
| §3 (new) | — | **The catalogue is paid ×2,0–2,6 on request**: the ≤1.200 tokens are **≈2.400–3.100 actual** | same as above §3.6, §7.1 |
| §3 (new) | — | **New risk in the opposite direction:** a scuetool catalog produces **silent failures** (15–17 %) → **the reported coverage `convert` is a security requirement** | same as above §3.5, §7.2 |
| §3 · question 6 | «0,93 tokens by byte» as a single figure | **Precised:** 0,93 tok/B is the **base64 inside text**; the **`ImageContent` native costs per pixel** (**2.814 tok** measured for 1920×1080). The conclusion does not change | `mcp-cabos-sueltos.md` §1.3 |
| **§5 · CER table** | Three engines with d2 and d3 columns **tachada** | **Canonical table of four engines to native dpi**, with editing distance in characters. Acceleration and VRAM are separated in their own table | `ocr-ppp-nativos.md` §3 |
| §5 · the notice `gpu-fase2.md` | *«the four columns of d2 and d3 are not valid»* | **Matized in two measured senses:** (to) **in d2 the artifact is CERO** for PaddleOCR and EasyOCR and 1,3 pp for RapidOCR — **the figures of d2 were correct, and the 43,0 % EasyOCR is a real failure**; (b) **in d3 the device is of a single motor** — the **73,4 pp are all of PaddleOCR**, and for RapidOCR (**−11,4**) and Docling+RapidOCR torch (**−17,7**) the 200 dpi were **your best result** | same as above §4 |
| §5 · «RapidOCR best case 53,2 %» | 53,2 % | **65,8 % to 200 dpi**, without deskew 53,2 % of `ocrmypdf.md` including `magick -deskew 40%` | same as above §8 |
| §5 · «is model limit, v5 mobile versus medium» | Affirmed, with the note that v5/v6 was unconciliated | **Discrepancy CLOSED** (Paddle, run **PP-OCRv6 medium**: achitta `ocrmypdf.md`, you're wrong `gpu-fase2.md`) **and explanation REFUTED PARCIALMENTE**: docling+torch run **PP-OCRv6 small** and **also solves d3**. The three remaining candidates, PENDENTS | same as above §6 |
| §5 · the dpi rule | *«read the actual dpi and not oversample»* | **With your number:** `clamp(nativos, 100, nativos × 1,4)`. **Acantilate between ×1,4 and ×1,6: 72 CER points.** **Floor 100** because 75 dpi RapidOCR breaks in d2 (44,3 %) | same as above §9 R1 |
| §5 · VRAM warning | PaddleOCR 12 025 MiB to 600 dpi | **Expanded:** **EasyOCR 11 877 MiB alone 300 dpi**, to 411 MiB to exhaust the card, with a page **and by resolution**. **RapidOCR: +0 MiB** | same as above §7.2 |
| §5 · PENDING | «Repeat the phase 2 a dpi native» | **RESOLVED.** They enter their place: **build `escaneado_d4`**, **isolate PaddleOCR asymmetry**, **the corpus without tilds and the evaluator that normalizes them**, and **`-deskew` × ceiling ×1,4** | same as above §8, §10 |
| Evidence Index | 12 rows | **+4 rows**: the four new reports | — |

### 1.2 `PLAN-ORQUESTADOR.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Head | Date 19/08 | **Last revision 21/08 03:30**, with the list of sections touched | — |
| **§4.2** | Four points of contract and its cost (0,372 ms / 145×) | **+ «The contract is three groups, not two»**: A/B/C with its cost; `min(alfa)` **66,0 ms** worse case and **÷4,8** if he gets a cachea per entrance; **without group B the point 4 returns `ok_parcial`, not approve**; formats «no evaluation»; **74 lines (4,8 %) exceptions** | `verificador-fidelidad.md` §1-§3, §6 |
| §4.2 (new) | — | **A contract gap that does not close with a fifth point:** poisoned entry in place → consistent output + `returncode 0`. **The defense is to hashear the entrance to the staging** | `mcp-cabos-sueltos.md` §5.6 |
| **§4.4** | «Annotated with `readOnlyHint`/`destructiveHint`» | **+ what that buys today: nothing on the side of the model.** Just cross `description` and `inputSchema`; **they don't cross** annotations, `title`, `_meta`, `outputSchema` nor `icons`, **and do not change the permission** | same as above §1.2 |
| §4.4 (new) | Budget ≤1.200 tokens | **+ ×2,0–2,6 on request** (table of the two models), **+ each parameter with `description`** (0 of 193 references), **+ coverage as a security requirement** with its four consequences, **+ that there is no degradation by large catalog** | `saturacion-herramientas.md` §3.5, §3.6, §5.4, §7 |
| **§4.5** | VRAM budget by motor | **+ motor budget and by resolution** (table), **+ the dpi rule with roof and floor**, **+ `OcrOptions.scale` explicit** (defect 3,0 → **216 fixed dpi**), **+ extract without rasterizing**, **+ selection of motor per case (R3)** | `ocr-ppp-nativos.md` §7.2, §9 |
| **§4.6 · R7** | «Solve links in each call» | **+ `O_NOFOLLOW` + `dir_fd` on Linux**, and that **in Windows do not exist** — add-on, **never substitute for staging** | `mcp-cabos-sueltos.md` §5.5 |
| **§4.6 · R8** | «The window lasts minutes» (supposed) | **Ventana MEASURED: 99,6 % of conversion**; **the correct vector is to write EN SITE**, not replace; **price 0,1 %-19,6 %**; **staging immediately after validating** | same as above §5.1-§5.3 |
| **§4.6 · R8 (exception)** | No exceptions | **EXPLIT EXCEPTION FOR `inspect`**, with the table: above 122 MB the staging costs **1,32×** the operation; crossing point **~90-100 MB**. **The right output is to read metadata in process** | same as above §5.4 |
| **§4.6 · R13** | «Implementable; `Resolve(ListRoots)` abort» | **IMPLEMENTADA**: eight lines, 4 configurations + real client. **Cachear the roots by session is server work** | same as above §2 |
| **§5 (rules table)** | A row of dpi | **Three rows**: `clamp` with roof and floor · **fix `OcrOptions.scale` always** · **VRAM by motor and by resolution** | `ocr-ppp-nativos.md` §9 |
| **§5.1** | «Order matters» as a note | **Causal outcome A/B**: `stdin` inherited **2/5**, `stdin=DEVNULL` **0/5**, with `-y` everywhere and new routes. **The pipe that shoots it is the one from JSON-RPC.** Scope **6 of 26** + AST. **`taskkill /F /T` he doesn't reach the grandson** | `mcp-cabos-sueltos.md` §4.3, §4.4 |
| **§5.3** | «**PENDING:** measure `mcp 2.0.0` against real customers» | **MEASURED. Claude Code 2.1.238 negotiations `2025-11-25`, no `2026-07-28`**: `list_roots()` works, `Resolve` use the classic track and **the body DO NOT run twice**. Idempotence **remains necessary, no longer urgent**. **+ the `⏸ Pending approval` that a `filex init` it can't help** | same as above §1.1, §1.5, §1.6 |
| **§6 · pitfall 10** | «Rasterization to fixed dpi is a measurement error» | **+ nuance for not overdrawing:** the artifact **does not affect the same**; «a dpi natives is always better» **is false as a general rule**; what is always true is faster (×1,48–3,13) and cheaper in VRAM | `ocr-ppp-nativos.md` §4, §7.3 |
| **Milestone 6** | PaddleOCR VRAM Notice | **+ EasyOCR to 300 dpi**, **+ that the «editing policy 0» already fulfilled 3 of 4 documents** and what is not fulfilled is d3 | same as above §7.2, §3 |
| **§9 (references)** | 20 rows | **+4**: `ocr-ppp-nativos.md` as **the good reference of OCR**, `verificador-fidelidad.md`, `saturacion-herramientas.md`, `mcp-cabos-sueltos.md`. AND `00-mcp-patrones.md` becomes **«a day»** | — |

### 1.3 `RESULTADOS-MCP.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Head | «Phase 1 and 2 completed» | **+ «Phase 3 (integrated conduct and corporals»**, with what closes | — |
| **§2 · question 2** | «**RESPONDED TO MEDIA**. PENDING the effect on the choice» | **CLOSED**, with the table 540 executions, the contrast A/C, the pair “short” that came **30 of 30**, and **what the experiment does not prove** | `saturacion-herramientas.md` |
| **§2 · question 6** | 0,93 tok/B | **+ the cost of `ImageContent` native by pixel** (2.814 tok) and the PNG 1×1 that returned vision API error | `mcp-cabos-sueltos.md` §1.3 |
| **§4** | Catalogues in tokens | **+ the multiplier ×2,0–2,6** with your table, **+ the third uncomfortable data: 0 of 193 parameters `description`** | `saturacion-herramientas.md` §3.6, §5.4 |
| **§8.1** | «Reproduced end-to-end in **a**; the rest of the PENDING» | **6 of 26**, classification **by AST**, **554-695 ms compared with infinite**, and the new block **«`-y` necessary and NOT enough»** with A/B | `mcp-cabos-sueltos.md` §4 |
| **§9.1** | «Write down... real differential advantage» | **MATIZADA**, with pointer to the §9.4 new | same as above §1.2 |
| **§9.4 (new)** | — | **Table of what crosses and what not** to the model, denial of leave despite `readOnlyHint`, and that **`structuredContent` he doesn't buy anything** | same as above §1.2, §1.4 |
| **§10 · R7, R8, R13** | R13 «PENDING to verify `list_roots()`»; R8 without exception | **R13 CLOSED**; **R8 with window, mechanism, price and exception `inspect`**; **R7 with the POSIX primitives and their limit on Windows** | same as above §2, §5 |
| **§12.1 (new)** | — | **The 12 corrections `mcp-cabos-sueltos.md` §6, one to one, where each one was applied** | same as above §6 |
| §12 (note) | Open contradiction with `00-mcp-componentes.md` §3.5 | **It remains open** and it is added that the new count (7.886 / 2.306) to **1 %** of §4: **the discrepancy with components is of order of magnitude, not of tokenizer** | `saturacion-herramientas.md` §2.2 |
| **§13** | Table of **6 pending**, 5 of them already closed | **Rewritten in two parts: §13.1 the five closed** (with its result) **and §13.2 which remains open**, incorporating the own list of `mcp-cabos-sueltos.md` §7 and the `saturacion-herramientas.md` §8 | both |
| §14 (index) | `00-mcp-patrones.md` «**pending corrections §12**» | **«a day»**, and **+3 rows** with new reports and outputs | — |

### 1.4 `ANALISIS-COMPLETO.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| §1 · differencer table | Diff. 3: «⏳ the effect of a large catalog on the choice» | **«✅ resolute saturation (21/08) and REFUTED: 27 tools chose better than 8»** | `saturacion-herramientas.md` §6 |
| §1 · «What remains to be measured» | 11 rows, 4 of them already resolved | **Updated**: the saturation, the repetition of the phase 2 and `min(alfa)`; **come in** the risk of silent failures, the `d4`, the asymmetry of PaddleOCR and the fidelity open items `AGENTES-PRUEBAS-PENDIENTES.md` they go on to `ESTADO-Y-REPARTO.md` | the four |
| **§5.5 · OCR table** | Three engines with **the two columns of CER tachadas** | **Canonical table of four engines to native dpi**; acceleration and VRAM in separate table, with the notice that **the VRAM is no longer worth as a budget**. **+ note that the 57,0 % EasyOCR was his CPU reading and the 59,5 % the GPU** | `ocr-ppp-nativos.md` §3, §2 |
| §5.5 · correction | «Published figures measure a ×2 interpolation» | **+ the artifact board by motor** and the two nuances (d2 zero, d3 single motor), **+ «a native dpi is always better» is false as general rule** | same as above §4 |
| §5.5 · asymmetry | «RapidOCR best case 53,2 %, model limit v5 mobile» | **65,8 %**, and **partially refuted explanation** (there's a v6 on the missing side) | same as above §6, §8 |
| §5.5 · consequence | «Read dpi and not oversample» | **+ the `clamp` with ceiling ×1,4 and ground 100**, with the cliff 72 points | same as above §9 |
| §5.5 · VRAM | PaddleOCR 12 025 MiB to 600 dpi | **+ EasyOCR 11 877 MiB to 300 dpi** and **the budget by motor Y by resolution** (the +2 079 MiB underestimates almost 5×) | same as above §7.2 |
| §5.5 (new) | — | **Corpus no longer measures difficulty: measures motor selection.** You need a `d4`. **PENDING** | same as above §8 |

### 1.5 `analysis/00-mcp-patrones.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Head | «Corrections 4 and 5 of §12 are applied» | **«AL DAY»**, with the 12 of `mcp-cabos-sueltos.md` §6 (the nine that touch him: 1, 2, 3, 5, 6, 7, 9, 10 and 11) and **the two that change the most outstanding design** | `mcp-cabos-sueltos.md` §6 |
| **Rule 1** | «0,93 tokens/byte, threshold 1-2 KB» | **+ the `ImageContent` native costs per pixel** (2.814 tok, prediction `w×h/750` = 2.765). **×14 cheaper than the undercover and ×39-88 more expensive than the route** | same as above §1.3 |
| **Rule 2** | «Annotation ... is differential advantage» | **Corrected:** the annotations **they don't get to the model or change the permit**; table of what crosses; **the warning goes on `description` and defense in the core**. **+ `structuredContent` he doesn't buy anything** | same as above §1.2, §1.4 |
| **Rule 5** | «docling-mcp with more than 10 tools **starts saturating the selection**» | **Corrected and refuted with 540 runs:** 27 matched **100 %/98 %**, 8 matched **85 %/77 %**. **The rule survives with its changed justification: few tools for COST**, with multiplier ×2,0–2,6 | `saturacion-herramientas.md` §3, §6 |
| **Rule 6 (new)** | — | **`stdin=DEVNULL` in the construction of the process, and it is LA**: A/B **2/5 compared with 0/5** with `-y` everywhere. **+ process inventory, because `taskkill /F /T` he didn't reach the grandson** | `mcp-cabos-sueltos.md` §4.3, §4.4 |
| **Rule 7 (new)** | — | **The reported coverage is a security requirement**: silent failures 15–17 %, `list_targets` as a mechanism, `convert` that explicit failure, descriptions that declare limits, **`description` in each parameter** (0 of 193), and the **abstention** | `saturacion-herramientas.md` §3.5, §5.4, §7.2 |
| New Section | — | **«The covert antipattern is PROTECTED BY TESTS»**: 117 tests / 6,43 s / 0 failures, **75 of 117 (64 %) test the clouds and only 13 conversion**, the prefix `data:image/…;base64,`, the assertion criterion to copy (`sharp.test.ts:369-380`) and **the fault he doesn't even catch** (`fs.writeFileSync` mocked) | `mcp-cabos-sueltos.md` §3 |

### 1.6 `AGENTES-PRUEBAS-PENDIENTES.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Head | Current transfer document | **⛔ SUPERATE FOR `ESTADO-Y-REPARTO.md`**, with the three things to know, where is each piece in force, and **what of it remains useful** (the technical chips of each motor). **The rest is not rewritten** | `ocr-ppp-nativos.md` §3, §8 |
| §1 · justification | «d3 **the three engines failed**: 65,8 / 75,9 / 57,0 %» | **Tachado and FALSE Marking**, on the occasion (×2 of interpolation) and the data that replaces it (**PaddleOCR 2,5 %**) | same as above |

---

## 2. What this job closes, in figures

| | Before | Now |
|---|---|---|
| Pending `RESULTADOS-MCP.md` §13 | 6 open | **1 open of the originals** (symlinks in Linux) + 6 new ones that opened the reports |
| Pixel open items `HUECOS.md` §1 | 2 open | **0** (and 6 new, all tied and cost estimate) |
| Cross-cutting questions `RESULTADOS-MCP.md` §2 | 5 closed 6 | **6 of 6** |
| `analysis/00-mcp-patrones.md` | «pending corrections §12» **from the 20/08** | **a day**, with 2 new rules |
| Current OCR Table | `gpu-fase2.md` §5, with two columns tagged | **`ocr-ppp-nativos.md` §3**, 4 engines, 296 determinist cells |

**Three project thesis was refuted by these reports, and the three are already in the teachers:**

1. **«A catalogue of 27 tools saturate the choice»** → 27 chose to **best** that 8 (540 executions, two models).
2. **«`-y` prevents the FFmpeg deadlock»** → `stdin` inherited hang **2/5** with `-y` everywhere.
3. **«The TOCTOU vector is to replace the file»** → it doesn't work **in no one** of the two platforms; the one that works is **write on site**.

---

## 3. What was decided not to touch, and why

- **`bench/gpu-fase2.md`** — it's a report `bench/`, and its header warning is another lane. **The two-way matiz has been written in `HUECOS.md` §5 and `ANALISIS-COMPLETO.md` §5.5**, that are the documents that are read in deciding `gpu-fase2.md` **it's not incorrect**: is too wide in d2 and too little specific in d3, and so it is said in the teachers, with the pointer to `ocr-ppp-nativos.md` §4.
- **`analysis/00-mcp-componentes.md`** — his §3.5 he's still quoting ≈3.610 / ≈811 tokens compared with the 7.964 / 2.322 measured. **It is not a file of this order** and the contradiction was already declared `RESULTADOS-MCP.md` §12; it has been added that the new count confirms the magnitude of §4.
- **`bench/scripts/verificador.py`, `corpus/` and reports `bench/`** — of other agents in flight (V1, G1, E1). Read, not written.
- **The body of `AGENTES-PRUEBAS-PENDIENTES.md`** — the order asked to mark it, not rewrite it. Its engine chips remain useful and its intellectual history is more whole than corrected.

---

## 4. Contradictions detected: they are written, they are not solved

**None of the four have been resolved by choosing a side.** Two were already closed by the reports themselves and are collected as such; two are still open.

| # | What a hut | The two places | Status |
|---|---|---|---|
| 1 | **PaddleOCR: P-OCRv5 or PP-OCRv6?** | `bench/ocrmypdf.md` §3.4 says **v6 medium** · `bench/gpu-fase2.md` §5 tag **v5** | **CLOSED BY `ocr-ppp-nativos.md` §6**, inspection of `C:\Users\krato\.paddlex\official_models\` and the parameters of the hot object: **v6 medium**. `ocrmypdf.md` achitta, `gpu-fase2.md` you're wrong |
| 2 | **Docling with `backend="torch"`: PP-OCRv4 or PP-OCrv6 small?** | `bench/ocrmypdf.md` §3.4 says **falls to v4** · `bench/ocr-ppp-nativos.md` §6 measures **v6 small** | **CLOSED IN favor of `ocr-ppp-nativos.md`**, with the backend matrix × language: docling solves **first by language**; v4 only appears with `torch` **and** a language outside the v6. **It's noted that `ocrmypdf.md` §3.4 propagates a mistake** |
| 3 | **EasyOCR in d3: 57,0 % or 59,5 %?** | `bench/gpu-fase2.md` §3 (table) and their header notice quote **57,0 %** · `bench/ocr-ppp-nativos.md` §2 reproduces **59,5 %** and it marks ✔ | **It is not a shock: two different measures of the same box.** 57,0 % it's reading **CPU** and 59,5 % the **GPU** — `gpu-fase2.md` §3 already documents that **EasyOCR is not determinist between CPU and GPU on d3**. **Notated `ANALISIS-COMPLETO.md` §5.5**, because the teachers' boards carried the 57,0 % without saying where he came from |
| 4 | **Tokens catalogue: 7.964/2.322, 7.886/2.306, or ≈3.610/≈811?** | `RESULTADOS-MCP.md` §4 measures **7.964 / 2.322** · `saturacion-herramientas.md` §2.2 recount **7.886 / 2.306** · `analysis/00-mcp-componentes.md` §3.5 estimate **≈3.610 / ≈811** | **Partly closed.** The difference between the first two is **1 %, by serialization**, and the ratio is identical: **irrelevant**. The third is from **order of magnitude** and **it's still open**: measures something else or with another tokenizer. **The current figures are those of `RESULTADOS-MCP.md` §4.** The file is from another lane and has not been touched |

**And a tension that is not contradiction but it is worth not losing:** `ocr-ppp-nativos.md` §0.3 explicitly refutes a phrase that this project had begun to give for good —« to native ppps is always better»— **including the one on the own order that generated it** («a decision without counterparts”). The counterpart exists, is agreed, and its own report writes it: **the decision is correct; the argument "without counterparts" is not correct.** That's literally transferred to `PLAN-ORQUESTADOR.md` §6 (pitfall 10) and `HUECOS.md` §5.

---

## 5. The commit — prepared, **NO executed**

**It's not done `git add` nor `git commit`.** What follows is the list to execute it.

### 5.1 Previous notice: the tree has changed while running this agent

`git status` when I started, I declared 11 modified and modified 8 without versioning. **Now there's more, because G1, V1 and E1 they're working parallel.** The list below **includes only what is of this commission and what is finished**; the other agents are left out **intentionally**, so that each one closes his.

### 5.2 What INCLURE

**Teacher documents (the five that touches this agent, plus those that were already modified from the previous batch):**

```
ANALISIS-COMPLETO.md
HUECOS.md
PLAN-ORQUESTADOR.md
RESULTADOS-MCP.md
AGENTES-PRUEBAS-PENDIENTES.md
ESTADO-Y-REPARTO.md            (without versioning; it is the document that replaces the previous)
analysis/00-licencias.md
analysis/00-mcp-componentes.md
analysis/00-mcp-filesystem.md
analysis/00-mcp-patrones.md
analysis/OCRmyPDF.md
bench/gpu-fase2.md
```

**The four new and this reports:**

```
bench/verificador-fidelidad.md
bench/mcp-cabos-sueltos.md
bench/saturacion-herramientas.md
bench/ocr-ppp-nativos.md
bench/consolidacion-21ago.md
```

**The four output directories — whole 100 % text and weight 1,7 MB:**

| Directory | Files | Size | Composition |
|---|---:|---:|---|
| `bench/salidas-mcp-cabos/` | 75 | 191 KB | `.py`, `.json`, `.jsonl`, `.log`, `.txt`, `mcp.json.bak` |
| `bench/salidas-ocr-ppp/` | 341 | 334 KB | 296 `.txt` of OCR, 12 `.json`, 15 records, `tablas.md`, `MANIFIESTO.md` |
| `bench/salidas-saturacion/` | 26 | 1.038 KB | harness, catalogues, `grid_*.jsonl` (420 and 214 KB) and scores |
| `bench/salidas-verificacion-fidelidad/` | 13 | 143 KB | `medir_fid.py` and the 6 pairs `.json`/`.txt` which are the source of each section |

**Inventory by extension of the four together: 337 `.txt` · 45 `.json` · 31 `.py` · 19 `.log` · 8 `.md` · 6 `.jsonl` · 6 `.sh` · 2 `.err` · 1 `.bak`. Binary zero. Total 1,7 MB.**

> **Why everything comes in:** it's exactly what `CLAUDE.md` §6 send versioning —the `.md`, scripts, scripts `.json` of results and **logs**—. The two large files (`grid_haiku.jsonl` 420 KB and `grid_sonnet.jsonl` 214 KB) are **raw data of the 540 executions, a line for execution with its sequence of tools and arguments**: are the entire traceability of the report that refutes the saturation thesis, and are text.
>
> **And the four reports already made the cleaning they had**, each documented: `salidas-ocr-ppp` withdrew **41,0 MiB de PNG** and left his `MANIFIESTO.md`; `salidas-mcp-cabos` erased **515 MB** of directories of work and remained in 338 KB; the `node_modules` of `image-worker-mcp` (**177,3 MB**) stayed inside `repos/`, that's in `.gitignore`.

### 5.3 What an excLUSION

| What | Why |
|---|---|
| **`bench/.gpu.lock`** | State of execution, no evidence. **Never versiona**, and right now he may be taken by another agent. **Add it to `.gitignore`** |
| **`bench/salidas-corpus-d4/`, `corpus/pdf/escaneado_d4*.pdf`** (6 files, 85-149 KB) | **Ongoing work of the agent G1.** Plus, `corpus/**/*.pdf` go for it **Git LFS** (`.gitattributes`): you have to make sure that LFS takes them before commit, and that's what decides who generated them, with their `MANIFIESTO.md` |
| **`bench/salidas-verificador-gs/`** and changes `bench/scripts/verificador.py` | **Ongoing work of the agent V1**, that's the only one that touches that file. *(Note: `verificador.py` it's been modified from before, by the 1.542 lines `verificador-fidelidad.md`; if V1 it's not over, it's good to wait for you to close instead of starting your work on two commits.)* |
| **`bench/salidas-aristas/`** | **Ongoing work of the agent E1** |
| **`chunk-stream0-00001.m4s`, `chunk-stream1-00001.m4s`, `init-stream0.m4s`, `init-stream1.m4s`** (2-5 KB) | **Non-project garbage** in the repository root: DASH fragments, probably from a browser download. **No commit.** Delete or ignore |
| **`o0478_map.shtml`, `o0479_map.shtml`** (0 KB) | Idem: files 0 bytes other than repository, in the root |
| Any regenerable binary output | `CLAUDE.md` §6. The repository already paid once **986 MB of pack, 99,9 % binary** |

### 5.4 Proposed order

```bash
git add ANALISIS-COMPLETO.md HUECOS.md PLAN-ORQUESTADOR.md RESULTADOS-MCP.md \
        AGENTES-PRUEBAS-PENDIENTES.md ESTADO-Y-REPARTO.md \
        analysis/00-licencias.md analysis/00-mcp-componentes.md \
        analysis/00-mcp-filesystem.md analysis/00-mcp-patrones.md analysis/OCRmyPDF.md \
        bench/gpu-fase2.md \
        bench/verificador-fidelidad.md bench/mcp-cabos-sueltos.md \
        bench/saturacion-herramientas.md bench/ocr-ppp-nativos.md \
        bench/consolidacion-21ago.md \
        bench/salidas-mcp-cabos/ bench/salidas-ocr-ppp/ \
        bench/salidas-saturacion/ bench/salidas-verificacion-fidelidad/

git status --short          # comprobar que NO entra nada de los otros tres agentes
git diff --cached --stat    # comprobar que no entra ningún binario
```

### 5.5 Proposed message

```
Four new measurements and teacher consolidation

Integrate HUECOS.md, PLAN-ORQUESTADOR.md, RESULTADOS-MCP.md,
ANALISIS-COMPLETO.md and analysis/00-mcp-patrones.md the four reports
of the 21 three thesis of the project is reflux.

- Saturation of the catalogue (540 executions, two models): 27 tools
  right 100 %/98 % and 8 right 85 %/77 %. The great catalogue chosen
  The goal of 4 tools are supported only for cost, and the
  cost is worse than it was believed: the catalog is paid x2,0-2,6 by
  peticion. A new risk appears in the opposite direction: a catalogue
  scuetool produces silent failures (15-17 %), what makes it
  declared coverage of becoming security requirement.

- OCR to native dpi: Canonica table 4 engines, 296 determinist cells.
  Replaces the one gpu-fase2.md §5. The notice of that report is nuanced
  in two senses: in d2 the artifact is zero (the 43,0 % EasyOCR is
  and in d3 it is of a single motor (the 73,4 pp are all of PaddleOCR;
  for RapidOCR and docling+torch 200 dpi were his BEST result).
  Standardized: Clamp(natives), 100, native x 1,4), with a cliff
  72 CER points between x1,4 and x1,6. VRAM by motor and by resolution:
  EasyOCR passes from 5 026 to 11 877 MiB between the image extracted and 300 dpi.

- Verifier till fidelity: min(alpha) in process costs 66,0 ms in
  the worst case and 7 of 12 cases do not read a pixel. fidelity costs
  x1.106 the contract and the 38,5 % to convert: it goes out of the way
  hot. The contract is separated into three groups.

- MCP Caps: the readOnlyHint/destructiveHint annotations do not reach the
  model (only cross description and inputSchema). -and it is necessary and NO
  enough against the deadlock: stdin inherited hangs 2/5, stdin=DEVNULL
  0/5. The TOCTOU vector that works is not to replace the file but the
  on site, on Windows and on Linux. R8 wins an exception
  explicit for inspect, where staging costs 1,32x the operation.
  Claude Code negotiates 2025-11-25, no 2026-07-28.

RESULTADOS-MCP.md §13 changes from 6 pending 1 of the originals;
analysis/00-mcp-patrones.md ceases to be pending correction;
AGENTES-PRUEBAS-PENDIENTES.md is marked as surpassed by
ESTADO-Y-REPARTO.md, because their justification ("in d3 the three failed
engines") is false.

Salidas: 1,7 MB, 100 % texto, cero binarios. Los informes ya retiraron
41,0 MiB of PNG and 515 MB of work directories, with MANIFIESTO.
```

---

## 6. How to verify this report

**All above is text reconciliation, not measurement.** The way to check it is to open the two sides:

| To check | Open |
|---|---|
| That no number is invented | Each row §1 carries the exact section of the source report |
| That the canonical table is the one that says | `bench/ocr-ppp-nativos.md` §3 and `bench/salidas-ocr-ppp/tablas.md` |
| That the 540 executions | `bench/salidas-saturacion/grid_haiku.jsonl` and `grid_sonnet.jsonl`, a line for execution |
| That the A/B of the deadlock is causal | `bench/salidas-mcp-cabos/cabo4_stdin_ab.json` |
| That `min(alfa)` it costs what he says | `bench/salidas-verificacion-fidelidad/alfa.json` |
| That the 12 corrections are implemented | `RESULTADOS-MCP.md` §12.1, row |
