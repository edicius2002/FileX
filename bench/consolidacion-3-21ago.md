# 21 August · Third review of project findings

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/consolidacion-3-21ago.md)

**Agent D3.** 21 August 2026, 14:00. **Without GPU, without new measurements: this report is not measured, reconcil.** Go on where they left him `bench/consolidacion-21ago.md` (D1) and `bench/consolidacion-2-21ago.md` (D2), **and correct the second in three places**.

**Integrated sources** — the three reports of the afternoon, none dumped in any teacher:

| Time | Report | What does it bring |
|---|---|---|
| 13:00 | `bench/contrato-quinto-punto.md` (P3) | **The fifth point implemented and measured**, the **rule I9**, the **family of five members**, **`P9` refuted** with substitute, switch V2 and **a failure of the own verifier** |
| 13:20 | `bench/invocacion-aristas.md` (P2) | **The 18,8 % of the 50,5 % that was invocation**, the census of Ghostscript and Gotenberg, and the cost of `qpdf` + `tesseract` |
| 13:40 | `bench/ppp-y-normalizacion.md` (P1) | **The refutation of the existing DOS dpi rules** and the validation by checkpoint of the standardization of RapidOCR |

**Rule that ruled the job, the same of the previous two pasts:** every number moved to a teacher is not an invented figure **literally** in one of the three reports and is quoted with file and section, **the contradiction is written and the two sites are pointed out** (§4).

---

## 0. What you have to read if only ten lines are read

1. **This past CORRIGE to the previous one, does not extend it.** Three of the scriptures of D2 they were refuted by measurement. They were not their mistakes—I couldn’t know—and **are explicitly corrected, saying where each correction comes from**.
2. **The dpi rule was wrong in its TWO versions.** Nor `clamp(nativos, 100, nativos×1,4)` nor `clamp(nativos, 100, 200)`. **Ppps are not the unit**, neither the factor, nor the width in pixels: **the rule is by ENGINE**, with optimal ×0,50 and ×1,80 on the same document.
3. **And that moves the site rule in the design:** if it's a motor, **the choice of dpi belongs to the adapter of each motor, not the orchestrator**. Today is written in the wrong place.
4. **`P9` —that D2 wrote a few hours ago as an unvalidated proposal—it was validated and threw:** 8,3 % sensitivity, 36 % of false positives. **There's a measured substitute, 16/16.**
5. **The fifth point of the contract is implemented: +11,0 % but only with the contract R18** — without disposable directory cost **×8,6 the entire contract**. **R18 stops being hygiene and becomes a cost requirement.**
6. **And the point 5 is the first contract that is not verifiable at a later time:** without census, **49 of the 53 gold standard outputs drop from `ok` to `ok_parcial`**. **Verification has to live within the conversion.**
7. **The 50,5 % of nominal edges wins their boot: the 18,8 % was invocation.** The rate is low to **41,0 %** with the same engines, and **3 226 edges (10,2 %) are automatic gain** — the first product statement of this project that can be written with number.
8. **«Verifying in process always wins» is false for pixels.** True for headers (145×), as soon as you have to go through them (×20,5 a favor `magick`).

---

## 1. The Change Table

### 1.1 `CLAUDE.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| **§1** | «An output file by agent» | **+ «GPU Lock does not protect you from the machine, only from the project»**, with the case: another session of Claude in `D:\Work\research\ASR` occupying **11 754 of 12 288 MiB** left a batch **12 minutes without processing an image**. **If the GPU goes slow and the lock is free, look at the PIDs** | `ppp-y-normalizacion.md` §1.3 |
| §2 | «FileX would have to distribute 2–4 MB per language» | **Tachado for container path:** **8 Dockerfile lines, 28,1 s, +50 MB (+0,9 %)** add `qpdf 12.4.0` and `Tesseract 5.5.0`, **with `spa` included**. It's just still necessary for the Ghostscript **native** Windows | `invocacion-aristas.md` §9 |
| **§3** | «Two Noise Witnesses» with **a** case | **Three cases in one day** (V1 ×6,8 · P1 ×7,18 with drift 0,83 · P3 **×94,6** with `ffprobe -version` I'm just running out of it 60 s), **+ «put your witness to his own»**, **+ that the absolute numbers of different tandas are not comparable** (46 332 ms compared with 70 693 about the same files) | `ppp-y-normalizacion.md` §1.2 · `contrato-quinto-punto.md` §9 |
| **§4 · pitfall 8** | *«Rule of law: `clamp(nativos, 100, 200)` — ceiling absolute»* | **ENTERA REESCRITA: the previous two versions are reflux.** With the three candidates fallen one to one, the experiment of the 24 cells, the defect of the absolute ceiling (only down, and downhill 12,08 points; and his evidence was a point that the previous rule did not produce), **the rule by motor with your `k`**, the global limit that does remain (**VRAM**) and the mechanism probe (`max_side_len: 2000`) | `ppp-y-normalizacion.md` §2 |
| §4 · pitfall 17 | «Checks that the preprocessing that the engine applies is the one that declares the model» | **+ the second half, missing: the OCHO `inference.yml` declare ImageNet and RapidOCR apply 0,5 at eight — disadjustment is universal, damage is not.** Run it! **is a hypothesis, not a solution**: 12 of 42 cells get worse, with **+42,50 points** in `PP-OCRv4 mobile` on a clean document | same as above §3.4, §3.5 |
| §4 (new) | 22 pitfalls | **24.** **23** · Q16-HDRI: reread a crude with `-depth 8` delivery correct geometry and **pixels rubbish**, and **pass the four points**. **24** · compare gray against color reference measures the loss of format, not the invocation | `invocacion-aristas.md` §4.1, §4.2 |
| **§5** | «The content that disappears needs fidelity · «Verify in Process» · «Sounding Capabilities» | **+ the precise formulation of the border** (the contract catches him **declared in metadata**) · **+ point 5 it's not verifiable to posteriori** · **+ the two “in process” regimes»** · **+ «force what the engine cannot deduce»** · **+ the OCR resolution chooses the engine adapter** | all three |

### 1.2 `HUECOS.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Head | Four revisions | **Fifth revision (21/08, 14:00)**, written **as correction in three sites, not as expansion**, with the two outstanding self-refutations | all three |
| Summary of reordering | Diff. 1 «does not catch the eighth failure» · Difer. 2 «50,5 %» | **+ «I9 yes, he catches it (6/6), but the family has five members and one still uncovers»** · **+ «the 18,8 % was invocation → 41,0 %, and 3 226 edges are automatic gain»** | `contrato-quinto-punto.md` §4, §5 · `invocacion-aristas.md` §0 |
| **§1 · the case `resvg`** | «The rule that would catch him… **Implementation pending**» | **IMPLEMENTADA**, with own block: how it works (box **deliberately narrow** to avoid false negatives), **6/6 with binary margin**, **your real cost 32–2 454 ms (the estimate failed ×94)**, and what it does not cover | `contrato-quinto-punto.md` §4 |
| **§1 (new block)** | — | **FAMILY `resvg`: five members in five modalities**, who catches each one, **the one that remains uncovered**, **confirmation of the binding D2 as architecture**, **the sixth candidate found by P2 independent**, the note of severity V8 (5,39 dB) and the discarded hypothesis `gs pdfwrite` | same as above §5 |
| **§1 · fifth point** | «It is implemented by listing the directory before and after — **trivial**» | **MEASURED: +0,047 ms = +11,0 %… and ×8,6 without R18.** With the cost table, the five rules N5-N9, **the two decisions that came out of the data** (location and non-size; `multifichero: true` does not authorize `cwd`), discrimination on cases manufactured, **the 0 false positives** and **the 49 of 53 that go down to `ok_parcial`** | same as above §2, §3 |
| §1 · prototype | 3.859 lines | **4 185 lines**, with breakdown by block, **the changes of signature**, **the switch V2 (−46,3 %)** and **the traceability note**: the 3 859 published **have not been able to reproduce** (imply ~3 530 line item) | same as above §1, §7 |
| **§1 (new block)** | «A `txtwrite` that returned 0 characters once, **not reproduced in 20 attempts**» | **REPRODUCED, LOCALIZED AND CORREGED: it was the pipe, not Ghostscript.** 6 vacuums 430 compared with 0 of 430, at the same cost, plus the ±2 end line. **That probe hangs P2 (`fallo`), P5, P6 and P9** | same as above §8 |
| §1 · PENDING | 8 open from the past | **Five closed** (fifth point, I9, V2, `P9`, `ocr: true`, `txtwrite`) **+ 9 new** with its cost | same as above §10 |
| **§2 (new block)** | «**How much is recovered with a better invocation** … the slope of more value» | **CLOSE: the 18,8 %** [16,8–21,3], with the table of three categories, **the assertion of product with its binding**, **which prevents inflating** (58,5 % they're meaningless statements; 19 of 33 are build), the gradient invested, which yields most, and **the three self-criticisms of his author** | `invocacion-aristas.md` §0, §3-§7 |
| **§2 (new block)** | «**The 140 Ghostscript and Gotenberg** without sampling» | **CLOSED: 3,1 %** [0,9–10,7], with **complete census** of gs (9/9) and Gotenberg/Chromium (25/25), **the match with the 3,0 % of the PDF stratum by an independent path**, and the declared bias (72 of 102 without seed) | same as above §8 |
| **§2 (new block)** | — | **`qpdf` and `tesseract` they stop being slope**, with the cost measured and **the contrast of the two opposite modes of fault of the same engine** (0 bytes compared with hallucination to 165,8 %), more **`escaneado_d2` refuting the dpi rule for Tesseract** | same as above §9 |
| §2 · PENDING | 4 open | **Two closed**, **+7 new** (third party crude, `bayer`, the 4 which resisted, the cost of the careful invocation…). **And the 54,78 % it's gotten a little worse:** 2 868 edges pass from "dead" to "no verdict"» | same as above §11 |
| **§5 · the dpi rule** | *«`clamp(nativos, 100, 200)` — absolute ceiling, PENDING de sweeping the curve»* | **BARRIDA, AND THE TECHO ABSOLUTE REFUTED ALWAY.** New Block with: the three candidates down, **the experiment of the 24 cells**, **the two defects of the absolute ceiling**, **the table of seven optimal**, the precipice of ×1,4 in `d3`, **the sound mechanism and the mistake of deducting it**, **the rule in force in code**, **the consequence of architecture**, **the limit of VRAM** and three minor clarifications | `ppp-y-normalizacion.md` §2 |
| **§5 · normalization** | «**PENDING:** validate outside this corpus» | **ASSESSMENT, WITH YOUR BADY PARTY**: 0 regressions over `PP-OCRv6 small` (15 documents, n=9) **and 12 of 42 worse cells in the family**, with the three worst cases. **+ the mechanism with file and line to report upstream**, **+ that the defect is of the eight models**, **+ docling 7/7 cost**, **+ the proof that the correction came** | same as above §3 |
| **§5 (new block)** | — | **B11 changes content: it is not “add R6», is “changing `PP-OCRv6 small` And add R6»**, balance reported **7 best, 2 equal, 2 worse** and the note that the two regressions are from the change of checkpoint | same as above §4 |
| **§5 · `P9`** | «Calibrated proposal on 5 points, PENDING validate» | **ASSESSMENT AND REFUTED**, with the matrix of confusion, **why it fails** (hallucinating produces long and plausible words, not short noise), false named positives, the corrected royal margin (41,4 % instead of 33,3 %), and **the substitute with your table 16/16 and its price** | `contrato-quinto-punto.md` §6 |
| §5 · PENDING | 13 open | **Two closed (B9, B10)**, **+8 new**, among them **the `k` by motor on more than one document, indicated as the most valuable** | `ppp-y-normalizacion.md` §8 |
| Evidence Index | 19 rows | **+3**: the three reports with their outputs | — |

### 1.3 `PLAN-ORQUESTADOR.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Head | «Last revision 10:00», with **three** things that change the design | **The one with the 10:00 passes to historical with its point 2 tachado**, and come in **«Last revision 14:00» with FOUR**, the first of which corrects the previous. **+ the statement of the product of 10,2 %** | all three |
| **§4.1 (new block)** | The 50,5 % and its three consequences | **+ «the 50,5 % has a quote: 18,8 % it's invocation»**, with the category table, **the four things that need to be carried to implementation in order of performance**, **the three probing rules that come out of their own mistakes**, which prevents him from inflating, and **the documentary surface 3,1 %** | `invocacion-aristas.md` §0, §3-§10 |
| **§4.2 · fifth point** | «Cost: list a directory before and after. **Trivial**» | **Tachado and measured**, with the table of the four configurations, **R18 as a cost requirement**, the two decisions of the data, discrimination, **the 49 of 53 to `ok_parcial`**, **the cross-check of the 0 leaks in 118 edges** and **the limitation of subdirectories** | `contrato-quinto-punto.md` §2, §3 |
| **§4.2 · case `resvg`** | «The rule that would catch him is about the order 26 ms and it's **PENDING**» | **IMPLEMENTADA**, with cost table per size and three readings — the third is **the refutation of “checking in process” for pixels**, with the crossing point. **+ the border confirmed as architecture with its two tests**, **+ that the contract cannot judge intention that the order does not express**, **+ the family of five members** | same as above §4, §5 |
| §4.2 · prototype | 3.859 lines | **4 185**, with the switch V2 and its comparability, the signature changes, and **the failure `_gs_texto` fixed** | same as above §1, §7, §8 |
| **§4.5 · dpi rule** | `clamp(nativos, 100, 200)` in code block | **Code block REESCRITO** with the rule by motor and its board `k`, plus a new bloc of refutation: the three candidates, the decisive experiment, the seven optimal, the precipice, **the mechanism probed in execution and the error of deducting it**, **the consequence of architecture**, **the limit of VRAM** and three clarifications. **The block of the absolute ceiling is kept marked as historical** | `ppp-y-normalizacion.md` §2 |
| §4.5 · `OcrOptions.scale` | «Always fix it, explicitly **to native ppps**» | **+ measured tapestry: its defect is indifferent 4 of 5 scans and BEST in `d3` (−17,72 points).** Fixing it remains mandatory; **«to native ppps” was the wrong part** | same as above §2.1b |
| **§4.5 · normalization** | «**PENDING:** validate outside this corpus» | **ASSESSMENT WITH Condition**, with the table of the three worst cases, **the three readings**, **table `NORMALIZACION_DETECTOR` by checkpoint**, docling 7/7, the check that came, and the mechanism with file and line | same as above §3 |
| §4.5 · B11 | «A configuration defect that FileX drags today» | **+ the patch with its NEW content and its declared balance (7/2/2)**, marking **proposed, unimplemented** | same as above §4 |
| **§4.6 · R18** | Disposable directory, declared | **+ «⚠ It's not HIGIENE: It's COST REQUISIDER»**, with the two figures. **R18 is what makes the fifth point viable, not a companion of his** | `contrato-quinto-punto.md` §2.2 |
| **§5 (rules table)** | Dpi flange with absolute ceiling · standardization row | **The dpi rewrite by motor** · **the normalization of the `PP-OCRv6 small`** · **the “reverification in process” set out in two regimes** · **+5 new rows**: dpi limit by VRAM · force which the engine does not deduce · `-frames:v 1 -update 1` · density adjusted to page · pairing writer and reader | all three |
| **§6 (pitfalls)** | 14 | **17.** **15** · GPU lock is project, not machine. **16** · the noise witness needs his own cap, and the absolute numbers of different tandas are not comparable. **17** · Q16-HDRI and the ideal reference degraded. *(And the 14 wins confirmation from another lane: `build` decide 19 cases and parameterization 8.)* | all three |
| §7 · milestone 1 | «Today the edge is usable but **not verifiable**» | **Updated at a half:** `ocr: true` implemented, **but `P9` refuted**; **the substitute makes it verifiable with a cost that the hot road does not pay**. **+ `qpdf` and `tesseract` with its cost**, **+ the contrast of the two fault modes of the same engine**, **+ `escaneado_d2` refute R1 for Tesseract** | `contrato-quinto-punto.md` §6 · `invocacion-aristas.md` §9 |
| **§7 · milestone 3** | Criterion of acceptance of five judgements | **+3 added:** point 5 you have to run **inside** of conversion · **the gold standard is a loose test for him** and to expand · **the case `resvg` enters the regression suite, never on the hot road** | same as above §3.3, §4 |
| §7 · milestone 6 | VRAM Budget and the three things of the 21/08 | **+3 more**: the budget has to carry `k` within · the recommended route gains its condition by checkpoint · **LRU registration needs `k` per engine**, because the resolution that each motor asks for **it's not the same anymore** | `ppp-y-normalizacion.md` §7, §3 |
| §8 · test pitfalls | 5 | **6.** The 5 passes from “calibration proposal 5 points» to **REFUTED with its substitute**; the **6 it's new**: *a rule can be correct and your SONDA will be broken* | `contrato-quinto-punto.md` §6, §8 |
| §9 (references) | 27 rows | **+3**, and **`ocr-ppp-nativos.md` loses the “is the good reference»**: his §9 (R1) it is marked as **SUPERADA** | — |

### 1.4 `RESULTADOS-MCP.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| **§7** | The fifth point, declared | **Implemented and measured**, with and without cost R18, discrimination, **the location trigger and not by casting bytes**, **the 49 of 53 to `ok_parcial`**, and **the cross-check of the 0 leaks in 118 edges** with his reading (**escape and failure are disjoined populations**) | `contrato-quinto-punto.md` §2, §3 · `invocacion-aristas.md` §7.4 |
| §7 · case `resvg` | «The first one that the contract does not catch» | **+ I9 he catches him 6/6, with its real cost** · **+ the family of five members and the one who continues to discover** · **+ the binding confirmed with its precise formulation** · **+ the sixth candidate of the crude Q16-HDRI** | same as above §4, §5 · `invocacion-aristas.md` §4.1 |
| **§10 · R18** | Disposable directory | **+ «⚠ It's not HIGIENE: It's COST REQUISIDER»**, with the two figures | `contrato-quinto-punto.md` §2.2 |
| §12 · contradiction of tokens | «It remains open" (revision of the 10:00) | **It's still open, and it's explicitly said that none of the three reports of this past touches it** — dpi, invocation and contract. **Current figures remain those of §4** | §4 · `00-mcp-componentes.md` §3.5 |
| **§13.2** | 11 pending | **Three closed** (fifth point + R18, the rule of `resvg`, `qpdf`+`tesseract`) **and +5 new**: the discovered member, validate the substitute `P9` scale, extend the gold standard with a multi-ficher output, and the cross point for pixels | `contrato-quinto-punto.md` §10 · `invocacion-aristas.md` §9 |
| §14 (index) | 15 rows | **+3**: the two new reports that touch you and your outputs | — |

### 1.5 `ANALISIS-COMPLETO.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| §1 · diff. 1 | «The eighth one does not catch the contract» | **+ «I9 yes, he catches it, 6/6» + «but it was a five-member FAMILY and one still discovered»** | `contrato-quinto-punto.md` §4, §5 |
| §1 · diff. 2 | «50,5 % global, 3,0 % in the PDF stratum» | **+ «the 18,8 % was invocation → 41,0 % real, with 3 226 automatic win edges»** | `invocacion-aristas.md` §0 |
| §1 · pending | 7 open from OCR and contract | **Seven closed** (invocation, gs+Gotenberg, `qpdf`+`tesseract`, normalization, dpi curve, `P9`, the fifth point + I9) **and three new open** (the `k` by motor, the depth of third party crudes, the discovered member) | all three |
| **§3.4 (new block)** | The 50,5 % with its method and table by stratum | **+ «the 50,5 % now has his boots up»**, with the three categories, **the statement of product**, which prevents it from inflating, the gradient invested, which yields most, and **the documentary census that coincides with the 3,0 % on an independent road** | `invocacion-aristas.md` §0, §3-§8 |
| **§5.5 · dpi** | «Proposal `clamp(nativos, 100, 200)`, PENDING de barrer» | **+ new block: when the curve was sweeped, the absolute ceiling also fell.** The three candidates, the decisive experiment, the seven optimal, the mechanism probed, **the consequence of architecture** and the limit of VRAM | `ppp-y-normalizacion.md` §2 |
| **§5.5 (new block)** | — | **The normalization validated with its bad side**, with the worst case table and the reading that **the misadjustment is universal and the damage is not** | same as above §3 |
| **§5.5 · `resvg`** | «PENDING the rule that would catch him» | **+ two new blocks**: **I9 with his two surprises** (the cost ×94 and the family), with the refutation of "in process always wins" inside; **and the fifth implemented point**, with the 49 of 53 to `ok_parcial` | `contrato-quinto-punto.md` §2-§5 |
| §8 (back) | 27 rows | **+3**: the three reports with what each one brings | — |

### 1.6 `analysis/00-matriz-formatos.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Reading notice | «The discount measured: 50,5 %» | **+ «the discount has in turn its own recovery»**, with the instruction **cite the three numbers together** (50,5 declared · 41,0 invocation · 3,0-3,1 in the documentary stratum) **or anyone cheats** | `invocacion-aristas.md` §0 |
| **§6 (new section)** | — | **«And the discount has its own recovery»**: the three categories; **what exactly happens to the four rows of your own board §2** (21 of 33 semi-edges of output **they are not invocation at all**, and three of the ImageMagick **are not conversion destinations but property extractors**); **the 20 raw with your FOUR data** and **the bias that the seeds were written by the ImageMagick himself to 16 bits**; and **`imagen → pdf` with density adjusted to page** | same as above §3-§7 |
| **§6.1 (new)** | — | **The complete census of Ghostscript and Gotenberg 3,1 %**, with the independent match with his own §3, `epub → pdf` reproduced for the third time, and the bias of the 72 without seed | same as above §8 |
| **§6.2 (new)** | — | **What this changes in how the document is quoted**: the two numbers of "a declared table is not a capacity», **the concrete promise of 3 226 edges**, the sixth confirmed dimension, and **the condition of the probing method** (pairing writer and reader) | same as above §7.1, §10 |

### 1.7 `ESTADO-Y-REPARTO.md`

| Section | Previous claim | Current finding | Source |
|---|---|---|---|
| Head | «Four agents have closed down» (10:00) | **+ block «three more agents have closed, and CORRIGEN to the previous» (14:00)**, with the **four things to know before you launch anything**, starting with **⚠️ the dpi block of §5 is rewritten** | all three |
| §1 · reports | 15 rows | **+4** with the three reports of the afternoon and this consolidation | — |
| §2.2 · I refuted it | 11 rows | **18.** **+7**: the absolute roof of dpi, `P9`, «in process always wins” for pixels, the GPU lock, «`resvg` is an isolated case, “cut normalization improves the engine” (account) and “the 50,5 % is the sector” (accounted) | all three |
| §2.3 · point 1 | `clamp(…, 200)`, ceiling absolute | **The rule by motor, with your `k`, the cost ceiling, the VRAM limit and the matiz of the `OcrOptions.scale`** | `ppp-y-normalizacion.md` §2 |
| **§3 · inventory** | A5/A7 · B3-B12 · C4-C18 | **Closed: A8 (new), B9, B10, C9, C10, C11, C12, C13, C15, C17.** **B11 REDEFINIDO.** **New: B13-B16 and C19-C26.** Each with its closing number or its motive | all three |
| **§4 · cast** | Oleada 3 «to do» | **Oleada 3 EXECUTED AND CLOSED** (with the note that the trial witness noted the three in parallel) and **Oleada 4 new**, with B13 in the head and **A5 within the high priority** | — |
| **§5 · shared context** | Dpi block with absolute ceiling · conditionless normalization · two witnesses | **Dpi block REESCRITO ENTERO** (the two refutations, the experiment, the rule by motor, the internal topes probe, the limit of VRAM) · **normalization with its condition by checkpoint** · **+ the GPU lock that is of project** · **+ the three cases of witness and the tope** · **+ the status of the verifier to the 14:00** · **+ the two “in process” regimes»** | all three |
| §9 | «The three things that change design» | **There are four other ones, with one of the three previous ones refuted.** **+ the pattern with four cases: what the design has most moved was not on the list of what was to be measured.** **+ the commit with its updated number (seven agents, 44 inputs)** | — |
| §10 · references | 18 rows | **+4**, with **two overcoming warnings**: the dpi rule of `ocr-ppp-nativos.md` and the absolute ceiling `corpus-d4.md` §8 | — |

---

## 2. What this batch changes in FileX's DESIGN, not in its documentation

*(The rest of this consolidation is text reconciliation. These four are code that you have to write differently.)*

### 2.1 The low dpi rule of the orchestrator to the adapter of each motor

**What was believed, in two successive versions and the two written in good faith:** that there was a global dpi rule, first relative (`clamp(nativos, 100, nativos×1,4)`, D1) and then absolute (`clamp(nativos, 100, 200)`, D2).

**What was measured** (`bench/ppp-y-normalizacion.md` §2, 17 dpi points × 7 configurations, median n=9, GPU, device set):

| candidate | what would predict | what is measured | verdict |
|---|---|---|---|
| **absolute dpi** (ceiling 200) | they all break up as they pass 200 | `d3` it breaks **160**; `d4c`, `d4f` and `patológico` **they don't break up 400** | **REFUTED** |
| **factor on native** (×1,4) | all break the same factor | PaddleOCR breaks in `d4` to ×1,4, in `d3` to ×1,6 and **never** in `d4c` (×1,6) nor `d4f` (×1,67) | **REFUTED** |
| **width in pixels** | all break in the same width | `d3` it breaks **1 035 px**; `d4c` **no** it breaks **2 070 px** | **REFUTED** |

**The experiment that decides, and they are 24 cells:** the **JPEG** of `escaneado_d4` repackaged in three pages 100, 200 and 400 native dpi—with the same order of the corpus generator— da, **to the same 200 dpi**, CER **19,13 / 19,63 / 36,24 %** with PaddleOCR and **30,70 / 18,62 / 30,70 %** with RapidOCR; **the same pixels, the three rows match the hundredth**, 12 exact couples. **17,1 points of difference to the same dpi, with the same document inside.**

> **The ppps are not a document property that the OCR can use: they are a division between the pixels that are there and the size that the PDF says has the page. A rule written in dpi is written in the wrong drive.**

**And the answer is the fourth candidate: the rule is FOR ENGINE.** Seven configurations on the same document with optimal settings **×0,50 and ×1,80**. And it's not just the best, **is the precipice**: on `escaneado_d3`, **to ×1,4 the same file is safe for PaddleOCR (3,80 %) and catastrophic for RapidOCR+R6 (2,53 → 46,84 %)**.

**The mechanism, probed in execution and not deducted:** each engine carries its wiring re-scaling with its own constants. `Global.max_side_len: 2000` (`rapidocr/config.yaml:10`) makes **above 233 dpi RapidOCR receives the literally identical array**; PaddleOCR does not cut. **Deducting it from the PaddleX code was the opposite** —the eight detectors appear with `limit_type='max'`, 960 px— **and his own report publishes it as a mistake**. It's the house rule *«to sound capacities in execution, not to deduce them»* confirmed once again, and this time the error is kept written.

> ### **What to build differently: the choice of dpi belongs to the ENGINE DAC ADAPTER, not the orchestrator.** The orchestrator calculates `ppp_nativos` and it happens; each adapter applies its `k`. **Today `clamp(...)` is written as a global rule in `CLAUDE.md` and in `PLAN-ORQUESTADOR.md` §4.5: is on the wrong design site.** It's not a rule constant, it's **a parameter of the engine, of the same range `Det.mean` or `OcrOptions.scale`**. **If you stay in the orchestrator, each new engine inherits in silence the ppps that convinced another** — which is literally what happens to Tesseract today, to which R1 he assigns to him 100 dpi over `escaneado_d2` and **it's hard 32,10 points**.

**And the defect of the absolute ceiling, which is the detail that remakes it:** his roof **just act down**, and get downhill **12,08 points** (`d4` of 200 to 100 dpi: RapidOCR+R6 of 18,62 % to 30,70 %). **Besides, the evidence that motivated him —`d4` to 280 dpi—is a case that the relative rule never produces**, because `clamp(200, 100, 280)` returns 200. **The absolute ceiling was written to fix a problem that the previous rule could not cause**, and that is written as a self-error of the project.

**What does remain as a global rule, and is budget and not precision:** you have to put it on **some** limit, because sweeping 400 dpi **with one page** took him **PaddleOCR to 11 942** and **EasyOCR to 12 037 of 12 288 MiB, without making mistake**. **The limit exists by VRAM even if it does not exist by quality.**

**Converging external evidence, from outside the four neuronal engines:** `bench/invocacion-aristas.md` §9 measured that **`escaneado_d2` refute R1 for Tesseract** — **0,00 % to 150 dpi versus 32,10 % to its 100 natives**: a Tesseract overshowar **it is not tolerable, it is obligatory**. *(It's n=1, with another harness, and it is cited as convergent, not as reproduction.)*

### 2.2 R18 stops being hygiene and becomes a cost requirement

**What was it:** that the disposable work directory was good practice of confinement and that the fifth point cost « to list a directory twice, trivial».

**What was measured** (`bench/contrato-quinto-punto.md` §2.2, median=15):

| Configuration | Median | Compared with the contract 4 points |
|---|---:|---:|
| **Contracts SIN Point 5** | **0,4254 ms** | ×1 |
| **+ point 5 CON R18** (it's only after) | **0,4722 ms** | **×1,11** |
| + point 5 **without R18**, 2 files | 0,5138 ms | ×1,21 |
| + point 5 **without R18**, **1 000 files** | **3,6614 ms** | **×8,6** |

**The logic of the point 5 it's free (0,031–0,037 ms). The cost is the census, and R18 divides it by two and binds it to a directory that only contains what just was written.** It is the fourth step followed by the same project constant: *manufacturing access to the data is the cost, not the rule*.

> **What to build differently: R18 it passes from "the hygiene of the confinement" to "the condition that keeps the fifth point on the hot road". That reordens its priority in `PLAN-ORQUESTADOR.md` §4.6: it's not a dot accompaniment 5, it's what makes it viable.**

### 2.3 Point 5 is not verifiable to posteriori — and that decides where the verification lives

**Positive False that adds on the gold standard: CERO**, re-executing the 39 orders in disposable directory. **AND 0 notices on the three legitimately multi-fichero outputs** (HLS, two sequences `%d`), with the **failure maintained in the DASH even declaring `multifichero: true`**, because he writes in `cwd`.

**But its honest cost is a change of nature, not of price:**

> **No census, 49 of the 53 gold standard outputs drop from `ok` to `ok_parcial`.** It is not a false positive: it is the verifier saying *«I can't tell if the engine wrote somewhere else, because no one looked when it was playing»*. **Point 5 is the first contract that can not be evaluated later: you have to be looking when the engine writes.**
>
> **What to build different: verification must be INSIDE of conversion, not be a later step that can be done later.** A `verificar(ruta)` to be called later **he can't approve this point, and he's doing well not to approve it**.

**And two decisions that came out of the data and not the specification**, both of you have to respect them: **the trigger is the BICATION, not the casting of bytes** (a legitimate HLS manifest carries the 0,0 % of the bytes as well as the `.mpd` broken: a detector by size would mark all streaming output as a fault), and **declare `multifichero: true` does not authorize to write in `cwd`**.

### 2.4 «Verifying in process always wins” has two regimes

**What was it:** a constant design of the project, written in `CLAUDE.md` §5 and `PLAN-ORQUESTADOR.md` §4.2 from `bench/coste-verificacion.md`, and supported in a 145×.

**What was measured** (`bench/contrato-quinto-punto.md` §4.3, median=9), when implementing I9:

| Rasterized | ink **in process** | ink **with `magick`** | |
|---|---:|---:|---|
| 400×200 (0,08 Mpx) | 38–56 ms | 37–42 ms | empatan |
| 800×400 (0,32 Mpx) | 452 ms | **66 ms** | ×6,8 |
| **1920×960 (1,84 Mpx)** | **2 834 ms** | **138 ms** | **×20,5** |

> **It remains true for headers—where it is 145×— and it's FALSE as soon as you have to go pixels ~0,1 Mpx.**
>
> **It goes with matiz, not as a total correction: the correct rule is not "always in process", it is "in process for small headers and rasters; with the external probe from ~0,1–0,3 Mpx».**

**It's the same phenomenon as `verificador-fidelidad.md` §7.2 I had already scored for the VP8L decoder** («below ~0,3 Mpx wins `magick`; above loses”), now **measured in another rule and in another format**: it stops being a rarity of a decoder and becomes a border. *(The implementation delivered uses the road in process **because it doesn't add units**, and that choice has a measured price.)*

---

## 3. What has refuted itself the project in one day

**This is not a list of errors: it is the material that this repository presumes.** `CLAUDE.md` §3 says *refusing a conclusion of its own is the most valuable result that can be brought*, and the 21 August did **six times, about his own writings of the previous hours**.

| # | What the project had written | Who wrote it | Who's refusing it | With what |
|---|---|---|---|---|
| 1 | **Dpi-related roof: `clamp(nativos, 100, nativos×1,4)`** | D1, 04:30, correctly from `ocr-ppp-nativos.md` §9 | **G1, 09:10** | On `d4` (200 native dpi) the ×1,4 **worsens PaddleOCR 16,9 points** |
| 2 | **The ABSOLUTE roof replaced it: `clamp(nativos, 100, 200)`** | D2, 10:00, from `corpus-d4.md` §8 | **P1, 13:40** | **Ppps are not the unit** (24 cells). And its roof **just low**, what it costs 12,08 points; **and the evidence that motivated him was a point that the previous rule did not produce** |
| 3 | **`P9`: average token length ≥3,0 and <50 % of tokens of a letter** | V1, 09:40, marked as a proposal; **D2 he took her to the teachers 10:00** | **P3, 13:00** | **8,3 % sensitivity** on 32 actual and actual OCR layers **36 % of false positives** on 14 legitimate. **Alucinar does not produce short noise: it produces long and plausible words** |
| 4 | **«Verify reading in process, not with subprocesses»** — constant design from `coste-verificacion.md` | The project, from the 20/08 | **P3, 13:00** | **`magick` measure the same in 138 ms where the reader is in process 2 834.** A door for headers, **fake for pixels** |
| 5 | **«CPU and GPU give the same output, character to character»** | `gpu-fase2.md` §2 | G1, 09:10 | **5 of 21 cells differ**, and the CPU is better in two and worse in three |
| 6 | **«The GPU lock protects the measurement»** | The harness, forever | **P1, 13:40** | It's a lock **project**: another session of Claude **other repository of the same machine** occupied 11 754 of 12 288 MiB and left a batch **12 minutes stop** |

**And there are three more, of the same day, who gather instead of refusing:**

- **«The four points of the contract catch the sector failures»** → **acquitted**: the eighth not. *(And to the 14:00 the acotation is attached: `resvg` **it wasn't an isolated case**, was **a family of five members**; I9 catch one more and **one still discovered**.)*
- **«The 50,5 % of declared edges does not exist»** → **acquitted**: **the 18,8 % was invocation**, capacity.
- **«Correcting the normalization of the detector improves the engine»** → **acquitted**: **the misadjustment is universal, the damage is not.** Apply it blindly **gets worse 12 of 42 cells**.

**Four observations that come out of the list, and none is cosmetic:**

1. **Refutations 1 and 2 are consecutive on the same rule, on the same day.** The project wrote a rule, refuted it with a new document, wrote its substitute, and **she also refused the replacement nine hours later**. **The version that survives is not the third constant: it is the recognition that there is no constant** — and that's a result of another class, because **moves the site rule in the architecture**.
2. **The refutation 3 produced it the own project on a rule that he himself acababa to propose.** `P9` it was written **marked as unvalidated**, validated **with the explicit order to look for the faults**, and he threw. **The system worked exactly as it was designed.**
3. **The refutation 4 is the most uncomfortable, because it played a constant design and not a measure.** «In process he always wins" held decisions from three documents. **It doesn't fall whole: it falls its reach**, and what remains is more useful than what was — a border with its crossing point— than what was, which was a slogan.
4. **The refutation 6 is not about the object of study: it is about the instrument.** And it comes with the **third** appearance on a day of the blind spot of the noise witness, and **a failure of the own verifier** (`_gs_texto` returning empty 6 of 430 times by pipe). **Three of the findings of the day are about measuring tools, not about what is measured.** *The probe is not the truth, it is another measure with its own defects* — and this time **two of the flaws were ours**.

> **And the pattern that can already be affirmed with four cases:** *what most moved FileX's design was not on the list of what was to be measured.* The normalization of the detector came out of a corpus order; the fifth point, of a campaign that was going to **count on** edges; the failure of `_gs_texto`, of a contract order; and **the refutation of "in process always wins", to measure the cost of a rule of fidelity**. **It is not a planning failure: it is the argument to execute.**

---

## 4. Contradictions: they are written, they are not solved

### 4.1 The three that remained open from the previous past

| # | What a hut | The two places | State after this past |
|---|---|---|---|
| 1 | **EasyOCR in d3: 57,0 % or 59,5 %?** | `bench/gpu-fase2.md` §3 says **57,0 %** · `bench/ocr-ppp-nativos.md` §2 reproduces **59,5 %** | **FOLLOW US: are the reading of CPU and GPU of the same box**, and from `corpus-d4.md` §9.3 you know that **that's not a rarity of a cell** (5 of 21 differ). **None of the three reports of this past touches.** The three set the device, which is just the consequence that the contradiction left written |
| 2 | **Tokens catalogue: 7.964/2.322, 7.886/2.306, or ≈3.610/≈811?** | `RESULTADOS-MCP.md` §4 · `saturacion-herramientas.md` §2.2 · `analysis/00-mcp-componentes.md` §3.5 | **I'm still ABIERTA, and none of the three reports of this past is on it** — dpi, engine invocation and verification contract. **The factor 2,2 against components remains unexplained.** **The current figures are those of `RESULTADOS-MCP.md` §4.** Note there; the component file is from another lane |
| 3 | **The 99,0 % of similarity I1** | `bench/fidelidad-caminos.md` §3 says **99,0 %** · `bench/verificador-ghostscript.md` §5.7 get **94,7–97,1 %** | **I'm not refusing, not refusing**, and **this past is not touching**. The prudence is maintained: `fidelidad-caminos.md` **does not publish its dpi, its language of OCR, nor its formula of similarity**. The MIND remains that the correct order of magnitude is **94-97 %** and that the loss is **spaces, not letters**. It's the slope C18 |

### 4.2 Corrections from this past to the previous — sequence, no contradiction

| What | Who wrote it | Who corrects it | I could've known? |
|---|---|---|---|
| `clamp(nativos, 100, 200)` as an absolute ceiling, in five places | **D2**, at 10:00, correctly from `corpus-d4.md` §8 | **P1**, at 13:40, with a sweep of 17 points that did not exist | **No.** And his own report marked it **PENDING de sweeping the curve** in the five places: **the correction comes where D2 said it would come** |
| `P9` to teachers as calibrated proposal on 5 points | **D2**, at 10:00, from `verificador-ghostscript.md` §5.8 | **P3**, at 13:00 | **No.** V1 she marked it like *«proposal, NOT a validated rule»* and D2 kept that mark literally in the four places where she wrote it |
| «The rule of `resvg` of the order of the 26 ms of the C group» | **D2**, from `aristas-nominales.md` §8.2 | **P3**: **32–2 454 ms, ×94 on the estimate** | **No.** It was an estimate declared as such |
| «The cost of integration of the 7 `no_evaluable` it's two engines» | **D2**, from `aristas-nominales.md` §8 | **P2**, quantifying it: **50 MB and 28 seconds** | Is a **confirmation with number**, not a correction |
| The prototype of the verifier «3.859 lines» in three teachers | **D2**, from `verificador-ghostscript.md` §6 | **P3**, that leaves him in **4 185** — and **he can't play the game 3 859** (imply ~3 530 line item) | **The discrepancy is noted in `HUECOS.md` §1 like what it is: it does not affect any conclusion, but it breaks the traceability of the count between reports.** **And it goes by double heading: when consolidating, the file has 4 567 lines, because there is OTRO agent editing it** (§6.1). **The 4 185 are cited as the measure of P3 about the file he left** |

**None of these five is a mistake D2**, like none of the five of the past was D1. **They are documented here to make the trace complete**, and each teacher **the old figure is slashed or in parentheses, not erased**.

### 4.3 And a new tension that should not be lost

**`bench/invocacion-aristas.md` §7.4 measures 0 leaks in 118 edges**, while `bench/aristas-nominales.md` §5.2 found two leaks that motivated the fifth whole point. **It's not a contradiction, and his own report solves it well:** the two cases of escape have destinations —`mpd`, `html`— that **do not appear among the 118 nominal edges**, because **these two edges didn't fail: they delivered an incomplete file**. **Fugue and failure are disjoined populations**, and that **reinforcement** the fifth point instead of weakening it: neither the four points nor the judge of nominal edges see them.

---

## 5. What this job closes, in figures

| | Before this past | Now |
|---|---|---|
| Dpi rules in force in teachers | 1 global (`clamp(…, 200)`) | **1 by motor, in the adapter**, with `k` measured for five engines |
| Known members of the family of `resvg` | 1 | **5** (+1 candidate for another), **of those who the contract catches 1, I9 catch 1 and 1 it's discovered** |
| Contract Points Implemented and Measured | 4 | **5** |
| Lines of the prototype `verificador.py` | 3 859 | **4 185** |
| Rules of fidelity | 13 | **15** (I9 and P9) |
| Rationale rate | 50,5 % | **41,0 % invocation**, and **3,0-3,1 % in the documentary stratum** |
| Cases `no_evaluable` of `referencia.json` | 2 (`qpdf`, `tesseract`) | **0** — with its measured cost |
| Pitfalls of `CLAUDE.md` §4 | 22 | **24** |
| Pitfalls of `PLAN-ORQUESTADOR.md` §6 | 14 | **17** |
| Non-negotiable rules of `PLAN-ORQUESTADOR.md` §5 | 22 rows | **27** |
| Project thesis refuted **by the project itself** the 21/08 | 6 | **12** *(6 reflux + 3 accompanied in the morning, +3 refuted in the afternoon)* |

---

## 6. The commit — prepared, **NO executed**

**It's not done `git add` nor `git commit`.** This **replace** to `bench/consolidacion-2-21ago.md` §5.

### 6.1 Real State of the Tree (`git status --short`, 21/08 14:10)

**14 modified · 32 without versioning = 46 inputs** (counting on this report, which was not yet available on the). **Van SIETE agents without commit.**

> ### ⚠️ Notice: the order said “there is no other agent running”, and **the tree says yes**
>
> The inventor appeared **two directories that are not of any of the seven closed reports, with writings of minutes ago**:
>
> | Directory | Files | Size | Last writing | Report `.md` |
> |---|---:|---:|---|---|
> | `bench/salidas-firmas/` | 14 | 846 KB | **14:05:51** | **does not exist** |
> | `bench/salidas-mcp-cabos-2/` | 91 | 250 KB | **14:05:05** | **does not exist** (would be the one M1, «without launching») |
>
> **Both of them are EXCLUTED from the commit**, by the same rule with D1 and D2 excluded the work on the flight of other agents: **they have no report that explains them and their author has not closed.** *(Content of `salidas-firmas/` suggests a format signature census —C14—, and the `salidas-mcp-cabos-2/` the corporals of M1 —C4/C5—, but **that's inference of me reading file names, not a data**, and that is why it is not versioned or documented as closed.)*
>
> **And there's a second sign, harder than dates: `bench/scripts/verificador.py` he's got HOY 4 567 lines, and P3 he left it in 4 185.** Someone has edited it after P3 close — what fits with `salidas-firmas/`, because **enlarge the vocabulary of signatures (C14) it's just over there**. **The 4 185 are quoted in teachers as what they are: the measure of P3 about the file he left.**
>
> **Operational consequence, and two:** **(1)** check `git status --short` right before `git add`; if those two directories have won their `.md`, come in, and if not, they stay out and commit themselves to their report. **(2) `bench/scripts/verificador.py` is being edited right now: commitearlo would depart the work of that agent in two.** **It's time to wait for the closing**, exactly as D1 decided to wait V1.

### 6.2 What INCLURE

**Teachers and analysis (14 files):**

```
ANALISIS-COMPLETO.md   CLAUDE.md   HUECOS.md   PLAN-ORQUESTADOR.md   RESULTADOS-MCP.md
AGENTES-PRUEBAS-PENDIENTES.md      ESTADO-Y-REPARTO.md
analysis/00-licencias.md           analysis/00-matriz-formatos.md
analysis/00-mcp-componentes.md     analysis/00-mcp-filesystem.md
analysis/00-mcp-patrones.md        analysis/OCRmyPDF.md
bench/gpu-fase2.md
```

**Ten reports and three consolidations:**

```
bench/verificador-fidelidad.md     bench/mcp-cabos-sueltos.md
bench/saturacion-herramientas.md   bench/ocr-ppp-nativos.md
bench/corpus-d4.md                 bench/aristas-nominales.md
bench/verificador-ghostscript.md
bench/ppp-y-normalizacion.md       bench/invocacion-aristas.md
bench/contrato-quinto-punto.md
bench/consolidacion-21ago.md       bench/consolidacion-2-21ago.md
bench/consolidacion-3-21ago.md
```

**The code:** `bench/scripts/verificador.py` (3 035 → 3 859 → **4 185 lines** when P3 closed, no new units). **⚠️ But today he has 4 567 and it keeps growing: there is another agent inside. If you have not closed when the commit is executed, remove it from the list and enter with your report.**

**The new corpus — by Git LFS** (`git check-attr filter` returns **`filter: lfs`**, verified):

```
corpus/pdf/escaneado_d4.pdf   escaneado_d4a.pdf   escaneado_d4b.pdf
corpus/pdf/escaneado_d4c.pdf  escaneado_d4e.pdf   escaneado_d4f.pdf
corpus/pdf/MANIFIESTO-d4.md
```

**The Ten Output Directory — Your Part of TEXT:**

| Directory | Files | Size | Note |
|---|---:|---:|---|
| `bench/salidas-mcp-cabos/` | 75 | 191 KB | already listed by D1 |
| `bench/salidas-ocr-ppp/` | 341 | 334 KB | same as above |
| `bench/salidas-saturacion/` | 26 | 1 038 KB | same as above |
| `bench/salidas-verificacion-fidelidad/` | 13 | 143 KB | same as above |
| `bench/salidas-corpus-d4/` | 504 | 1 109 KB | already listed by D2 |
| `bench/salidas-verificador-gs/` | 47 | 316 KB | same as above |
| `bench/salidas-aristas/` | 98 | 1 217 KB | same as above — **text save 32 binary, see §6.3** |
| **`bench/salidas-ppp-norm/`** | **414** | **1 144 KB** | 100 % text: `.py`, `.json`, `.txt`, `.sh`, `MANIFIESTO.md`. Includes **296+ OCR outputs** of the sweep |
| **`bench/salidas-invocacion/`** | **112** | **1 064 KB** | 100 % text after rot. **His author erased 380 Regenerable MB** (`pool/` with 225 MB of seeds, `aristas.json` of 5,8 MB, binaries of `c13/`) and left `MANIFIESTO.md` with `sha256` and exact order |
| **`bench/salidas-quinto-punto/`** | **53** | **355 KB** | 100 % text. **The two big PNGs already erased**, with its `sha256` and its reproduction order |

> **Why the three new integers come in:** it's exactly what `CLAUDE.md` §6 send versioning —the `.md`, scripts, scripts `.json` of results and **logs**—, **and the three made their cleanliness, each documented**. In particular, `salidas-quinto-punto/texto/*.txt` contains **the text of the 32 OCR layers** of validation `P9`, that's what it allows **re-enact them without re-passing the OCR**: is cheap traceability of a refutation.

### 6.3 What an excLUSION

| What | Why |
|---|---|
| **`bench/salidas-firmas/` and `bench/salidas-mcp-cabos-2/`** (14 + 91 files, 1,1 MB) | **I work on a flight from another agent, written minutes ago and I'm not reporting to explain.** See the notice §6.1. **That each agent closes his** |
| **The 32 binary `bench/salidas-aristas/`** (~440 KB in `c8/in/`, `c8/out/**` and `fuga/`) | `CLAUDE.md` §6: **regenerable binary outputs are not versioned.** `bench/salidas-aristas/MANIFIESTO.md` covers them all by name, `sha256`, size and exact order. **The `.html` and `.shtml` of `fuga/` They enter: they are text and are the literal test of the leak.** Add them to `.gitignore` with the pattern that the file already uses for `salidas-fase1/2/fidelidad` (exclude the directory, re-include `MANIFIESTO.md`, `.json`, `.py`, `.sh`, `.md` and logs) |
| **`bench/.gpu.lock`** | State of execution, no evidence. **Never versiona.** Add it to `.gitignore`. *(It doesn't appear today `git status`, but it may appear.)* |
| Any regenerable binary output | `CLAUDE.md` §6. The repository already paid once **986 MB of pack, 99,9 % binary** |

### 6.4 Proposed order

```bash
# 0) Check that LFS will take the PDFs of the corpus. If this does not say "lfs",.
git check-attr filter -- corpus/pdf/escaneado_d4.pdf     # -> filter: lfs  (comprobado)

# 1) Check if you output-firm/ and outputs-mcp-coats-2/ have won their report.md.
#    If they don't have it, they stay out (see §6.1).
git status --short

# 2) .gitignore: the lock and the binary outputs-edges, with their negations.

git add ANALISIS-COMPLETO.md CLAUDE.md HUECOS.md PLAN-ORQUESTADOR.md RESULTADOS-MCP.md \
        AGENTES-PRUEBAS-PENDIENTES.md ESTADO-Y-REPARTO.md .gitignore \
        analysis/00-licencias.md analysis/00-matriz-formatos.md \
        analysis/00-mcp-componentes.md analysis/00-mcp-filesystem.md \
        analysis/00-mcp-patrones.md analysis/OCRmyPDF.md \
        bench/gpu-fase2.md bench/scripts/verificador.py \
        bench/verificador-fidelidad.md bench/mcp-cabos-sueltos.md \
        bench/saturacion-herramientas.md bench/ocr-ppp-nativos.md \
        bench/corpus-d4.md bench/aristas-nominales.md \
        bench/verificador-ghostscript.md \
        bench/ppp-y-normalizacion.md bench/invocacion-aristas.md \
        bench/contrato-quinto-punto.md \
        bench/consolidacion-21ago.md bench/consolidacion-2-21ago.md \
        bench/consolidacion-3-21ago.md \
        bench/salidas-mcp-cabos/ bench/salidas-ocr-ppp/ \
        bench/salidas-saturacion/ bench/salidas-verificacion-fidelidad/ \
        bench/salidas-corpus-d4/ bench/salidas-verificador-gs/ bench/salidas-aristas/ \
        bench/salidas-ppp-norm/ bench/salidas-invocacion/ bench/salidas-quinto-punto/ \
        corpus/pdf/escaneado_d4.pdf corpus/pdf/escaneado_d4a.pdf \
        corpus/pdf/escaneado_d4b.pdf corpus/pdf/escaneado_d4c.pdf \
        corpus/pdf/escaneado_d4e.pdf corpus/pdf/escaneado_d4f.pdf \
        corpus/pdf/MANIFIESTO-d4.md

git status --short          # que NO entre salidas-firmas/ ni salidas-mcp-cabos-2/
git diff --cached --stat    # que no entre ningun binario fuera de LFS
git lfs status              # que los 6 PDF salgan como LFS objects
```

### 6.5 Proposed message

```
Ten measurements and the full consolidation of teachers

Integrate HUECOS.md, PLAN-ORQUESTADOR.md, RESULTADOS-MCP.md,
ANALISIS-COMPLETO.md, CLAUDE.md, ESTADO-Y-REPARTO.md and analysis/the ten
reports 21 the project is refuted six times, and
four results change the design and not just the documentation.

Design changes

- There is no GLOBAL dpi REGULATION: there is one for MOTOR, and therefore the election
  dpi lowers the ADAPTADOR of each engine. Ppps are not the unit: the same
  JPEG replaced pages 100/200/400 dpi gives 19,13 / 19,63 / 36,24 %
  TO THE SAME dpi and match the CENTESIMA to the same pixels (24 cells).
  Nor are they worth a fixed factor or a fixed width: seven configurations
  on the same document give opts between x0,50 and x1,80, and x1,4 on d3
  the same file is safe for PaddleOCR (3,80 %) and catastrophic for
  RapidOCR corrected (46,84 %). There is a global limit, but it is VRAM:
  to 400 dpi with ONE page, PaddleOCR arrived 11 942 and EasyOCR to 12 037 of
  12 288 MiB without making mistake.

- R18 (disposable work directory) stops being hygiene and becomes
  COSTE REQUIREMENT: The fifth point of the contract costs +11,0 % with him and
  x8,6 the entire contract without it, on a directory 1 000 files.

- Point 5 is the first contract that is NOT verifiable after:
  without census, 49 of the 53 outputs from the gold standard come down from ok to ok_parcial.
  The verification has to live DENTRO of conversion.

- "Verify in process always wins" has DOS REGIMENES: true for
  headers (145x) and fake for pixels (magick x20,5 to 1,8 Mpx). The point of
  cross this one ~0,1 Mpx.

REFUTATIONS OF THE DRAFT ON

- The relative roof of dpi (x1,4) and the absolute ceiling (200) I'll replace it:
  the two refurbished, the second nine hours after writing
  just act down (12,08 cost points) and the evidence that the motive was
  un punto que la regla anterior no producia: clamp(200,100,280) = 200.

- P9, the sign against the hallucination of OCR: 8,3 % of sensitivity over 32
  actual and actual OCR layers 36 % of false positives on 14 alucinar no
  produces short noise: produces long and plausible words, even 7 130
  character invention, 16/16 without mistake: the agreement between
  two OCR passes with different languages (good >=0,887, noise <=0,700).

- The GPU lock is not machine, it is project: another session in another
  repository of the same machine leave a tanda 12 minutes stop with 11 754 of
  12 288 MiB occupied.

- And a fault of the own verifier, reproduced: _gs_texto leia per tuberia and
  back empty 6 of 430 times (0 of 430 by file, at the same cost), plus
  counting 107 characters instead of 105. That probe hangs P2 (severity
  failure), P5, P6 and P9. It's the observation that verificador-ghostscript.md no
  I got to play in 20 attempts.

MEDICIONES

- The 18,8 % of the 50,5 % of nominal edges was INVOCATION, not capacity
  [IC 95 %: 16,8-21,3]. Con los mismos motores y el mismo build la tasa baja a
  41,0 %. FileX can offer 3 226 edges more than ConvertX (10,2 %) without
  ask the user for nothing, and 5 930 with a metadata channel, which I don't know
  can promise is the 81,2 % the remaining: 58,5 % of the nominal edges are
  meaningless statements (the muxer admits no track that the entrance
  (b) and 19 of the 33 dead FFmpeg output semiarists are
  non-compiled encoders, which is build and non-invocation.

- Ghostscript COMPLETE Census (9/9 and Gotenberg/Chromium (25/25):
  3,1 % of nominal edges, which coincides with the 3,0 % of the PDF stratum by
  independent path. The documentary surface is where the graph is held.

- qpdf and Tesseract stop being a slope: 8 Dockerfile lines, 28,1 s and
  +50 MB (+0,9 %). qpdf 12.4.0 resolves 7 of 7 operations and Tesseract-ocr-spa
  brings the Spanish 7 cases no_evaluable of referencia.json they're left to 0.

- The rule I9 catches resvg 6 of 6 (0,00 % ink compared with 20,01 % of
  Inkscape), but it costs 32-59 ms to 400x200 and 2 454 ms to 1920x960: the
  estimate 26 ms was short x94 and resvg was not an isolated case:
  the family has five members and one still does not cover (audio with a channel
  silenced towards a lost destination).

- The standardization of the RapidOCR detector is validated ONLY on
  PP-OCRv6 small (0 regressions in 15 documents, including 4 rasterization
  the gold standard is applied to the family 12 of 42 cells, with +42,50
  PP-OCRv4 mobile points on a LIMPIO document. The eight inference.yml
  declare ImageNet and fastocr apply 0,5 at eight: the misadjustment is
  universal, the Dano no. Enter as a board by checkpoint.

- The verifier passes from 3 859 to 4 185 lines, with contract of CINCO points and
  15 rules of fidelity, and follow with 0 false positives and 12/12 failures
  the switch --sin-v2 saves the 46,3 % of the suite without changing
  not a warning.

Corpus: corpus/pdf/escaneado_d4{,a,b,c,e,f}.pdf by Git LFS, with
MANIFIESTO-d4.md. Outputs: text, with the regenerable binaries excluded and
covered by their MANIFIESTO.md. The three new reports withdrew 380 MB
seeds and two large PNGs before closing.
```

---

## 7. How to verify this report

**All above is text reconciliation, not measurement.** Checks open the two sides:

| To check | Open |
|---|---|
| That no number is invented | Each row §1 carries the exact section of the source report |
| That ppps are not the unit | `bench/ppp-y-normalizacion.md` §2.4 and the `.json` of `bench/salidas-ppp-norm/json/` — 24 cells, three geometries |
| That the seven optimals fall between ×0,50 and ×1,80 | same as above §2.7 and `bench/salidas-ppp-norm/tablas.md` |
| That RapidOCR receives the same array above 233 dpi | same as above §2.5 and `bench/salidas-ppp-norm/sonda_detector.py` |
| That normalization correction gets worse 12 of 42 cells | same as above §3.5 and `bench/salidas-ppp-norm/survey_norm.py` |
| That the point 5 it costs what he says | `bench/salidas-quinto-punto/coste_p5.json` (n=15, 22 settings) |
| That I9 discrimination 6/6 and how much it costs | `bench/salidas-quinto-punto/i9.json` |
| That the family has five members | `bench/salidas-quinto-punto/familia.json` (10 members and controls) |
| That `P9` fails | `bench/salidas-quinto-punto/p9.json` + `texto/*.txt` — **the text of the 32 layers are saved, so you can re-open without relaying the OCR** |
| That `_gs_texto` I returned empty | `bench/salidas-quinto-punto/txtvacio.json` and `txtvacio2.json` — 180 + 750 runs |
| That the 18,8 % has method | `bench/salidas-invocacion/inventario_e1.json`, `resid_p2.json` and `final_p2.json` |
| That positive antifalse control eliminated 4 of 32 | `bench/salidas-invocacion/validacion_p2.json` |
| That `qpdf` and Tesseract fit in 8 lines | `bench/salidas-invocacion/Dockerfile.c13` and `c13/res.tsv` |
| Changes D1, what D2 and what D3 | `bench/consolidacion-21ago.md` §1 · `bench/consolidacion-2-21ago.md` §1 · §1 of this document |
