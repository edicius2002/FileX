# File conversion ecosystem analysis

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/ANALISIS-COMPLETO.md)

> ### Scope
>
> This study informed the design of [FileX](README.md). The team reviewed the source code of 22 file conversion projects and ran tests against challenging inputs. The findings help maintainers decide which components to adopt, build or rule out.

> **Convention:** the repository marks each statement **MEASURED** or **PENDING**. **This document is prior to the systematic application of this discipline**, so many of their numbers go unmarked; what supports them is the rule of the note below — nothing comes from a README or GitHub metadata—. **For the current and marked figures, with their `n` and his report of origin, go to [`BENCHMARKS.md`](BENCHMARKS.md).**
>
> **Two things this document names and are NOT in the published repository:**
> `repos/` (the 22 third-party clones, in `.gitignore`: retain their own licenses and do not redistribute) and virtual environments `.venv-*` of the reference machine.
>
> **Not updated with post-reporting measurements 21/08/2026.** Where a number of here and one of `bench/` don't match, **send the one `bench/`**.

**Date:** 19 August 2026
**Scope:** 22 cloned and audited repositories at code level, executed in the real machine
**Hardware:** RTX 3060 12 GB (compute capability 8.6, driver 572.61) · Windows 10 · 12 cores · Docker 29.4.3 + WSL2 · Python 3.11.9

> All figures come from cloned code or commands executed in this machine. **No origins from README or GitHub metadata.** Where both disagreed, it is explicitly stated.
>
> **Checked the 21 August 2026.** Five statements of this document were demented by subsequent measurements and **they're corrected in their place, saying what they believed and what they've been measured**: the multiplier of the graph (§1, §3.4), the brands of difficulty OCR 2 and 3 (§5.5), OCRmyPDF as a preprocessor (§2.2, §4.2), the license `modelcontextprotocol/servers` (§3.2, §4.3) and “the white list must be designed from scratch» (§6.3). **No original number has been deleted.**

---

## 1. Executive summary

The ecosystem is **matched in two halves that no one has joined**:

- The **conversion orchestrators** with traction (Stirling-PDF) 89,9k ¢, ConvertX 18,5k, VERT 15,4k) **do not use the GPU, do not expose MCP and do not chain conversions**.
- The **IA motors documentary** (Docling, MinerU, Surya, Marker, faster-whisper) **they are GPU-native but they do not convert MP4 or redimension of a PNG**.

### The five differentiators, re-evaluated after running

> The original list of four gaps was formed with **GitHub metadata and code reading**. The execution phase partially demined it: **two were weakened, one had to reformulate it, and the strongest one was not on the list**. The complete detail, with the separation between the measured and the slope, is in **`HUECOS.md`**.

| # | Difference | Evidence | Status |
|---:|---|---|---|
| **1** | **Mandatory verification of output** | **8 independent judgements 7 projects**: a `.avif` which is PNG delivered with "Done" status; silent loss of audio track in **both** competitors; degradation 16→8 uninformed bits; empty string `isError: false`; **and a perfect PNG without a single letter** (`resvg`) | ✅ **The strongest** · ⚠️ **with its border measure: the eighth is NOT caught by the four-point contract** (§5.5) · ✅ **the rule I9 yes, he catches it, 6/6** · ⚠️ **but `resvg` was a five-member family and one still discovered** (§5.5) |
| **2** | Graph with **cost per glass** | 0 of 7 orchestrators make a search for the road. ConvertX misc chooses the engine (`png→jpg` ends in FFmpeg having vips available) | ✅ Measured in its part of **selection** · ❌ **the multi-step, REFUTED when running it** (see below) · ✅ **the nominal edges rate, MEASURED: 50,5 % global, but 3,0 % in the PDF stratum** (§3.4) · ✅ **and shelter: the 18,8 % of that 50,5 % was invocation → 41,0 % real, with 3 226 automatic win edges** (§3.4) |
| **3** | MCP **multi-modal on one server** | The servers do not coexist (`mcp~=1.8.0` compared with `mcp>=2.0.0`). ~2 400× difference in tokens between patterns | ✅ Measured · ✅ **binary case solved (20/08)** · ✅ **saturation of the catalogue resolved (21/08) and REFUTED: 27 tools chose better than 8** |
| **4** | NVENC in video | No orchestrator uses it. **8,39× in HEVC**, n=9. But you pass a 8–11 % of the requested bitrate | ✅ Measured · ⏳ **performance in batch without testing** |
| **5** | OCR on GPU | They all do it on CPU. Solved with Docling + RapidOCR `backend="torch"`, **infrastructure cost zero** | ⚠️ **Degraded: no longer a pit** · 🔁 **reopened: d2/d3 marks were an artifact of the harness** (§5.5) |

**The three trial criteria:** is it cheap? Does the user notice it?? **Just not 1 meets the three of us.** The OCR is replicable in one afternoon, the MCP pattern already implements it well IBM, NVENC only matters in lot, and the graph expands scope without guaranteeing correction.

> **Correction to the differentiation 2 — MEASURED 21/08/2026 (`bench/fidelidad-caminos.md`, 69 roads executed).** It was given for “real, but reformulated». **Data refutes multi-step:**
>
> | Category | Multi-salt (n=47) | 1 jumping (n=22) |
> |---|---:|---:|
> | Complete | 10,6 % | 50,0 % |
> | Unavoidable loss | 21,3 % | 4,5 % |
> | DEGRADED | 38,3 % | 22,7 % |
> | **DESTROYED** | **17,0 %** | 9,1 % |
> | FAILURE | 12,8 % | 13,6 % |
>
> **Acceptable: 31,9 % in multi-high jumping 54,5 % in a step.** And the 2,93× undoing in four steps: **(1)** with the engines installed here falls to **1,93×**; **(2)** of the 128 426 new pairs only **610 (0,48 %)** are plausible → the honest gain is **+32,7 %, no +193 %**; **(3)** **820 of the 1 599 pairs “ordered” have PDF as the only intermediate** —the multi-judge here is “pass it for PDF»—; **(4)** `epub→png`, `epub→docx` and `tex→docx` **cannot be executed**. The stratum that best scores (document→image, 7/8) **approves only because fate is an image and losing the text is "inevitable" by definition**: works better where the least serves.
>
> **What is held is the correct selection at explicit cost**, which fixes by construction the dispatch bug of ConvertX and is charged in the first step. The multi-step was the tip; now we know that the tip is **small and risky**. *(`HUECOS.md` §2 I already suspected it without data — "the number is over" — the suspicion was correct and now it is measured.)*

**The FileX argument**, consequently, it is not *"makes things faster"* —and in part replicable—but rather:

> **It's the only one that guarantees that what you give is what you asked for.**

### What remains to be measured

| Pending | Affects | Specificated in |
|---|---|---|
| ~~Fraction of the 447 398 paths with acceptable fidelity~~ · **RESOLVED 21/08: 31,9 % in multi-step** | Diff. 2 | `bench/fidelidad-caminos.md` |
| ~~How many of the 138 501 graph edges are **nominal**~~ · **RESOLVED 21/08: the 50,5 % of verifiable**, IC 95 % [48,2–53,0]. **But the rate is not uniform (factory) 18) and the PDF stratum — the one using the multi-high — goes to the 3,0 %** | Diff. 2 | **`bench/aristas-nominales.md`** |
| **The 54,78 % of undetermined edges**: demands a corpus de 445 formats that no local motor writes (corpus FATE de FFmpeg). It is the only thing that converts the central stage (48,6 %) in a measured number | Diff. 2 | same as above §7, §11 |
| ~~**How much of that 50,5 % recovers with a better invocation**~~ · **RESOLVED 21/08 (14:00): the 18,8 %** [16,8–21,3]. **The rate is low to 41,0 % with the same engines and the same build**, and **3 226 edges (10,2 %) are automatic gain without asking the user**. What **no** can promise is the 81,2 % irrecoverable | Diff. 2 | **`bench/invocacion-aristas.md`** |
| ~~**The 140 Ghostscript and Gotenberg**~~ · **RESOLVED: 3,1 % nominal** [0,9–10,7], with **complete census** by Ghostscript (9/9 and Gotenberg/Chromium (25/25). **Match with the 3,0 % of the PDF stratum by an independent path** | Diff. 2 | same as above §8 |
| ~~**`qpdf` and `tesseract`, both `no_evaluable` that were left**~~ · **RESOLVED: 8 Dockerfile lines, 28,1 s, +50 MB.** qpdf 12.4.0 resolves 7 of 7 operations; Tesseract 5.5.0 **bring it in `spa`** | Diff. 1 | same as above §9 |
| **The depth of third-party crudes.** The measured are files that ImageMagick himself wrote to 16 bits; one of 8 bits **I'd give garbage with the same flag**. The “recoverable” category requires a parameter **four** data, not one | Diff. 2 | same as above §11 |
| ~~What returns a MCP after converting a **binary**~~ · **RESOLVED 20/08** | Diff. 3 | `RESULTADOS-MCP.md` §3 |
| ~~If 27 tools saturate the **election** model~~ · **RESOLVED 21/08, and AGAINST THE SYSTEM: 540 runs, 27 tools have been successful 100 %/98 % and 8 right 85 %/77 %.** The objective of 4 it is maintained **only for cost** | Diff. 3 | `bench/saturacion-herramientas.md` |
| **New risk, in the opposite direction: a scueto catalog produces silent failures (15–17 %)** — the reported coverage `convert` becomes a security requirement | Diff. 3 | same as above §3.5 and §7.2 |
| NVENC performance on a lot on a real folder | Diff. 4 | — |
| ~~**OCRmyPDF as a preprocessor**~~ · **RESOLVED 20/08: discarded, and uncovered an artifact from the harness** | Diff. 5 | `bench/ocrmypdf.md` |
| ~~**Repeat the phase 2 OCR rasterization Native Ppps**~~ · **RESOLVED 21/08: canonical table, 296 cells, 4 engines** | Diff. 5 | **`bench/ocr-ppp-nativos.md`** |
| ~~**Build a `escaneado_d4`**~~ · **RESOLVED 21/08: exists, meets the four criteria and the declared success before measuring** (19,30 / 36,91 / 41,78 / 61,41 %). AND **the lagoon of the tilds is measured**: 155 hidden error characters 28 cells | Diff. 5 | **`bench/corpus-d4.md`** |
| ~~**Isolate the Asymmetry of PaddleOCR**~~ · **RESOLVED 21/08, and it was none of the three candidates: it was that RapidOCR normalizes PP-OCRv6 with `mean=std=0,5` when the model declares ImageNet.** 72,2 CER points by six numbers | Diff. 5 | same as above §7 |
| ~~**Validate that correction outside the corpus `d4`**~~ · **RESOLVED 21/08 (14:00): 0 regressions in 15 documents `PP-OCRv6 small` — and 12 of 42 PEORES cells if applicable to the entire family**, with +42,50 points `PP-OCRv4 mobile` on a clean gold standard document. **It enters as a table by checkpoint, not as a global fit** | Diff. 5 | **`bench/ppp-y-normalizacion.md`** §3 |
| ~~**Sweep the dpi curve over `d4`**~~ · **RESOLVED 21/08 (14:00), and the absolute ceiling is REFUTED as the relative: there is NO GLOBAL dpi REGLA, there is one by motor.** The dpi **they're not the unit** (24 cells), and the election **down to the adapter of each motor** | Diff. 5 | same as above §2 |
| **Characterize the `k` of each engine on more than one document.** That *there's no* a `k` by motor is supported by three documents; **the VALUE of each `k` is an estimate of a point** (everybody comes out of here `escaneado_d4`) | Diff. 5 | same as above §8 |
| ~~**Validate the rule `P9`**~~ · **RESOLVED 21/08 (14:00) and REFUTED:** 8,3 % of sensitivity over 32 actual and actual OCR layers 36 % of false positives. **Memorandum substitute, 16/16: the agreement between two OCR passes with different languages** | Diff. 1 | **`bench/contrato-quinto-punto.md`** §6 |
| ~~**Implement the fifth point of the contract and the fidelity rule `resvg`**~~ · **RESULTS THE TWO.** Point 5: **+11,0 % contract with R18, ×8,6 without him, 0 false positives**. I9: **6/6**, with real cost **32–2 454 ms** instead of the 26 estimated | Diff. 1 | same as above §2, §4 |
| **The family member who is still discovered**: audio with a silenced channel to a destination **with loss**. Coverage depends on destination, not failure | Diff. 1 | same as above §5 |
| Surya Reintento by `llamacpp` or configurable VRAM | Diff. 5 | `ESTADO-Y-REPARTO.md` §3.B |
| MinerU with the extra `[vlm]` | Diff. 5 | `ESTADO-Y-REPARTO.md` §3.B |
| ~~Actual Cost of Implementing the Verification Contract~~ · **RESOLVED 21/08: 1.503 lines, 0,032 % of time to convert** | Diff. 1 | `bench/coste-verificacion.md` |
| ~~The minimum of the alpha channel in process~~ · **RESOLVED 21/08: 66,0 in the worst case, and in 7 of 12 cases don't read a pixel.** The **fidelity** costs ×1.100 the contract and goes **out of the hot road** | Diff. 1 | **`bench/verificador-fidelidad.md`** |
| ~~`min(alfa)` TIF compressed, GIF and PNG intertwined; rules V2 and V5~~ · **RESOLVED 21/08: covered, 36 of 36 against `magick`, 0 false positives.** Real stuff ×2,9 and ×3,6 estimated. **AND V2 it was not cheap: climb the suite of fidelity a +60,6 %** | Diff. 1 | **`bench/verificador-ghostscript.md`** |

**Scope of execution:** of the 9 IA cloned engines, **6 executed and 3 no** (surya does not start; marker and MinerU never tried). ~~Of the 6 MCP reference reposs, none were executed.~~ **Updated 20/08: the 6 implemented by the protocol** — 90 components catalogued with verdict and `fichero:línea` in `analysis/00-mcp-componentes.md`, results `RESULTADOS-MCP.md`.

**Decision of architecture:** asymmetrical hybrid. Own core (graph + record + **verification** + MCP) from scratch, reusing everything else. Python with separate sidecar from day 1.

---

## 2. Master table of the 22 repositories

### 2.1 Orchestrators — candidates

| Repo | ⭐ | License | Language | Lines | GPU | MCP | Multi-salt | Commits/30d | Verdict |
|---|---:|---|---|---:|---|---|---|---:|---|
| Stirling-PDF | 89 900 | MIT with 10 exclusions | Java | 570 828 | ❌ | 💰 payment | ❌ | 100+ | No (only PDF, Java) |
| ConvertX | 18 517 | AGPL-3.0 | TS | 5 960 | ❌ | ❌ | ❌ | 8 | No (AGPL + broken dispatch)) |
| VERT | 15 380 | AGPL-3.0 | Svelte | 10 614 | ❌ impossible | ❌ | ❌ | 1 | No (moothing)) |
| gotenberg | 12 886 | **MIT** | Go | 38 436 | ❌ | ❌ | ❌ | active | **Dependency**, non-base |
| SnapOtter | 2 226 | AGPL + commercial + CLA | TS | 522 719 | ✅ partial | ❌ | ❌ | 100+ | No (click + rhythm)) |
| transmute | 1 298 | **MIT** | Python | 50 682 | ❌ | ❌ | ❌ | 15 | ✅ **Unique viable base** |
| morphos | 1 300 | MIT | Go | 4 025 | ❌ | ❌ | ❌ | 0 | No (sweet + CER)) |

### 2.2 IA motors

| Repo | ⭐ | License | Lines | CUDA Fichers | VRAM measure | Rol in FileX |
|---|---:|---|---:|---:|---:|---|
| markitdown | 174 667 | MIT | 12 807 | 0 | — | Quick route doc→Markdown |
| MinerU | 77 989 | Apache + terms | 71 556 | 15 | without trying | Postpone to v2 |
| docling | 65 198 | **MIT** | 121 131 | 37 | **910 MiB** | ✅ **Motor documentary** |
| marker | 38 861 | Apache-2.0 | 16 467 | 7 | without trying | ⏳ **the blockade was misdiagnosis**: your backend is a public parameter |
| OCRmyPDF | 34 500 | MPL-2.0 | 41 102 | 0 | — | ❌ **Discarded as a preprocessor (MEASURED)**; maybe as a PDF/A packager |
| faster-whisper | 24 992 | **MIT** | 4 027 | 5 | **4 525 MiB** (large-v3) | ✅ **Adopt such a** |
| southya | 21 294 | Apache-2.0 | 13 541 | 15 | ❌ no data | ⏳ only proved its default backend; **has 4** |
| docling-serve | 1 745 | MIT | 11 032 | 0 | — | Steel pattern |
| docling-mcp | 709 | MIT | 6 976 | 2 | — | ✅ MCP reference |

### 2.3 MCP references

| Repo | ⭐ | Lines | Tools | GPU | ASSPORT |
|---|---:|---:|---:|---|---|
| servers (official) | 89 685 | 14 957 | — | ❌ | **Confinement of routes ready to carry** (28/29 vectors denied). No converter between them. License: **MIT/Apache-2.0 transition**, see §3.2 |
| kordoc | 1 748 | 65 463 | 16 | ❌ | ✅ **CLI + MCP in a binary** |
| markitdown_mcp_server | 86 | 162 | **0** | ❌ | ⚠️ **It's not a tool server**: solo exposes 2 prompts. `tools/list` returns `-32601 Method not found` |
| video-audio-mcp | 84 | 2 494 | — | ❌ | FFmpeg via MCP |
| ffmpeg-mcp-lite | 26 | 1 204 | — | ❌ | Convert, compress, cut |
| image-worker-mcp | 18 | 3 400 | — | ❌ | sharp |

**MCP sector roof in unrevocable conversion: 84 stars** (`video-audio-mcp`), compared with the 174 667 by MarkItDown.

> **Empirically validated correction.** `markitdown_mcp_server` (86 ⭐) was previously the "most popular conversion MCP in the world" with 1 tool. Running it by the protocol, declares only the capacity `prompts` and **`tools/list` returns `-32601 Method not found`**: is not comparable with tool servers. It is also identified as `"example" v0.1.0` (the real name never comes to the customer) and launches `os.system("notify-send ...")` when booting, it fails in Windows.

---

## 3. Cross-cutting comparisons

### 3.1 GPU: who speeds up and who doesn't

| Repo | CUDA/NVENC lighters | Accelerating real? |
|---|---:|---|
| Stirling-PDF | 0 | ❌ 571k Java lines without a call |
| ConvertX, transmute, gotenberg, morphos | 0 | ❌ |
| VERT | 0 | ❌ impossible for design (WASM) |
| markitdown | 0 | ❌ he doesn't need it |
| OCRmyPDF | 0 | ❌ Tesseract is CPU |
| SnapOtter | 46 | ⚠️ yes, **except OCR, blocked on CPU adrede** |
| docling | 37 | ✅ macheting and boarding (your OCR came on CPU) |
| MinerU / south | 15 / 15 | ✅ (unusable assortment in practice) |
| marker | 7 | ✅ (blocked) |
| faster-whisper | 5 | ✅ |

### 3.2 Licenses: what can be reused

| Repo | License | Copy your code? |
|---|---|---|
| transmute, gotenberg, morphos, markitdown, docling (+mcp/serve), faster-whisper, kordoc | MIT | ✅ No restrictions |
| **modelcontextprotocol/servers** | **MIT/Apache-2.0 (transition)** | ✅ No substantive restrictions · ⚠️ **apache obligations-2.0** — note |
| marker, surya | Apache-2.0 | ✅ Attribution. ⚠️ The *weights* are licensed separately |
| MinerU | Apache + terms | ✅ Umbrales of 100 M users / 20 M USD irrelevant; attribute if it is online service |
| OCRmyPDF | MPL-2.0 | ⚠️ Copyleft by file |
| ConvertX, VERT | AGPL-3.0 | ❌ Contamine even offering it by network |
| SnapOtter | AGPL + `packages/enterprise` owner + irrevocable CLA | ❌ And feed a commercial competitor |
| Stirling-PDF | MIT with 10 directories excluded | ⚠️ The core is; **your MCP requires subscription** |

> **MEDIA Corrigendum (21/08/2026): `modelcontextprotocol/servers` It's not MIT.** The whole project gave it for MIT, and it is the repo of which more pieces are proposed to copy (the complete confinement of `src/filesystem`). Your `LICENSE` start: *«The MCP project is undergoing a licensing transition from the MIT License to the Apache License, Version 2.0»* — the new code is Apache-2.0 and **contributions not consented to by the author remain under MIT**. Yours `package.json` they say `"license": "SEE LICENSE IN LICENSE"`.
>
> **Does not invalidate any reuse verdict.** But **Apache-2.0 oblige to preserve the notices, mark the modified files and attach the `NOTICE`**, MIT does not require the same. As the actual license per file is ambiguous, **I'm sure it's all about it `servers/` like Apache-2.0**, whose obligations are a superset of MIT. Details in `analysis/00-licencias.md` and `analysis/00-mcp-componentes.md` §3.1.

**Principle that sustains architecture:** invoke a binary as a separate process **contaminated**; linking a GPL library yes. That’s why all serious converters are process orchestrators, and that’s why FileX should be: it preserves all business options without technical cost.

External motors: FFmpeg-GPL, Pandoc and Calibre are GPL, without effect as a separate process. **Ghostscript (AGPL) is the most aggressive: safe as a process, but it is not appropriate to redistribute it.**

### 3.3 Format matrix, extracted from the code

| Engine | Inputs | Outputs | Exclusive | Without him he loses himself |
|---|---:|---:|---:|---|
| ffmpeg | 473 | 202 | **422** | all the audio and video |
| imagemagick | 245 | 183 | 78 | image formats inherited |
| graphicsmagick | 167 | 130 | 29 | TIF metadata and variants |
| vips | 45 | 23 | 17 | scientific image and microscopy |
| libreoffice | 41 | 22 | 29 | inherited ophthalm (doc, abw, cwk) |
| pandoc | 40 | 58 | 31 | academic markup and bibliographies |
| calibre | 26 | 20 | 16 | ebooks and comics (azw4, cbr, djvu) |

**Canonical totals: 896 input formats, 503 output.**
**FFmpeg + ImageMagick cover 675 of 896 inputs: the 75 %.** The "1000+ formats" of marketing are, in essence, two binary.

Expanding to the four sources (ConvertX, transmute, SnapOtter, gotenberg): **1 002 inputs, 528 outputs, 1 118 different formats**.

> **Methodological note.** A first extraction gave 893/496 because the regular expression limited the identifiers to 12 characters and discarded 7 long dialects of Pandoc (`markdown_strict`, `jats_articleauthoring`…). The figures in this document are those of the unlimited extraction, confirmed by a second independent extraction via AST.

> **And these figures already have their discount factor (21/08/2026, `bench/aristas-nominales.md`).** Are **reported coverage**, when running it: **the 16,3 % of the outputs that FFmpeg declares to write** (33 of 202) and **the 2,2 % of the ImageMagick** (4 of 183); **the 16,2 % of the formats that ImageMagick declares to read** (26 of 160 materializable) **and are files that just typed it out** — self-inconsistency of the same binary, in the same session and the same directory. **Of the 473 input formats declared by FFmpeg, 17 the binary neither recognizes them by name, and ten of those seventeen are Linux capture devices** (`alsa`, `pulse`, `x11grab`, `v4l2`…): ConvertX declares them as "input formattings" because it copied the output `ffmpeg -formats` without filtering. **Details and the global figure §3.4.**

### 3.4 The calculation that justifies the graph

| Strategy | Achievable pairs |
|---|---:|
| **A step** — ConvertX, transmute, SnapOtter, all | 152 584 |
| **Targeted graph, up to 3 steps** | **447 398** |
| **New conversions that cannot be made today** | **294 814** |

**Multiplicator: 2,93× with exactly the same engines.**

| Conversion | Today | With graph | **Executed (21/08)** |
|---|---|---|---|
| `epub → png` | ❌ impossible | ✅ 2 steps | ⚠️ **with LibreOffice not** (HTTP 500 with three EPUB) · **with the YES (21/08, 10:00)**: `ebook-convert epub → pdf` gives `rc=0`, 26 817 B, sentinel and board intact. **It's not a dead edge: it's a motor selection failure** |
| `docx → webp` | ❌ impossible | ✅ 2 steps | ✅ **works** |
| `tex → docx` | ❌ impossible | ✅ 2 steps | ❌ **untouchable in Windows**: there's no Pandoc or XeLaTeX. **Inside the container yes**: Pandoc gave 8/8 `rc=0` |
| `cbz → pdf` | ✅ already direct | equal | — |

> **Honestly saving:** 447 398 is a higher limit *attainability*, not a promise of fidelity. Chain degraded: passing through a rasterized format destroys the selectable text, and some declared pairs are nominal. That's why the graph needs **cost per glass** (speed, loss of quality, if you save text), not only connectivity.
>
> **The caveat was short — IMMEDIATELY 21/08/2026** (`bench/fidelidad-caminos.md`). The figure of this section is **correct and reproducible** (recalculate: 152 478 → 446 006, deviation −0,3 %), but when you run it, you fall for three places: **with the engines installed here the multiplier is 1,93×**; of the 128 426 new pairs only **610 (0,48 %)** are plausible (**+32,7 %, no +193 %**); and **just the 31,9 % of the multi-high roads executed gives an acceptable output**. Plus, **four declared edges were refuted by execution**: `epub→pdf`, `txt→png`, `pdf→txt` (152 MB of pixels listed from a PDF 3 KB) and `mp4→pdf` (it didn't end in 240 and left a son `ffmpeg` hanging the supervisor). **A motif declared by a motor's catalog is not a motif.**
>
> ### And that phrase already has its number — 21/08/2026 (`bench/aristas-nominales.md`)
>
> **The 50,5 % of the declared edges that have been able to verify**, IC 95 % **[48,2 % – 53,0 %]**, on the **62 487 edges (45,1 % of the population 138 501)** with execution verdict. **Explicitly declared as a lower cot**, for three biases his own report writes about the entire population: **lower 22,8 %, central 48,6 %, superior 77,5 %**.
>
> **No need to sound the 138 501, and that's the methodological result:** the edges are quadratic (`entradas × salidas`) and the **semi-edge** linear (`entradas + salidas`). **The census 1 104 semi-edges costs 9 min 35 and decide 45 % of the population** — **22 235 edges (16,05 %) are reflux without executing one of them.**
>
> **But the rate is not uniform, and the two facts must be quoted together or the figure deceives them:**
>
> | Group | Nominal | IC 95 % |
> |---|---:|---|
> | `ffmpeg` **crossing** families | **76,9 %** | [67,3 – 84,4] |
> | `ffmpeg` same family | 28,8 % | [21,2 – 37,9] |
> | `imagemagick` different family | 5,1 % | [1,7 – 13,9] |
> | `imagemagick` **same** family | **4,2 %** | [2,3 – 7,6] |
> | **edges playing PDF** (n=100) | **3,0 %** | **[1,0 – 8,5]** |
>
> **Factor 18 between the worst stratum and the best**, and **it's not that FFmpeg is worse**: is that your cartesian product crosses modalities and that of ImageMagick no `473 × 202` is to declare that a `.aptx` becomes `.gif`.
>
> **And the priority stratum —PDF as an intermediate, the one holding the multi-high — goes to the 3,0 %.** `bench/fidelidad-caminos.md` measured that 820 of the 1 599 pairs “ordered” have PDF as the only intermediate: **if a ridge to PDF was nominal, half the thesis would fall, and they're not.** **The edges that the multi-step really uses do exist** — that **reinforcement** that report instead of contradicting it.
>
> **Three lateral findings that change the unit of the graph:** `epub→pdf` is **with Calibre and nominal with LibreOffice**; `png→ico` is **real by FFmpeg and nominal by ImageMagick**; `svg→png` is **real in Windows and nominal in Debian**. **The minimum viable edge is `(origen, destino, motor, parametrización, build)`.** AND **20 of the 26 formats that ImageMagick declares to read and does not read are raw without header** (`rgb`, `yuv`, `cmyk`…): geometry **it's not in the file** and ConvertX invokes without `-size`. **Either the geometry is saved outside the file, or those 20 deleted from declared catalogue.**

> ### And the 50,5 % now has his boots up: **the 18,8 % was invocation, not capacity** — MEASURED on 21/08 at 14:00 (`bench/invocacion-aristas.md`)
>
> They reinvented **the 34 + 37 dead semi-edges and 118 nominal edges** of the sample — one **census of judgements**, not a new sample—with a declared invocation policy **before** of measurement and **with the same judge**, not to measure the judge instead of the invocation.
>
> **With the same engines, the same build and the same corpus, the low nominal rate 50,5 % to 41,0 %.** IC 95 % [16,8 – 21,3].
>
> | Category | Edges | % of the 50,5 % |
> |---|---:|---:|
> | **Recoverable with flag — automatic win** | **3 226** | **10,2 %** |
> | Recoverable with a user parameter | 2 704 | 8,6 % |
> | **Irrecoverable** | **25 603** | **81,2 %** |
>
> > **The product statement that comes out of here, with its glued binding: FileX can offer a 10,2 % more than ConvertX with exactly the same engines and without asking for anything from the user. What you can’t promise is the other 81,2 %.**
>
> **And what prevents inflation is as much as the figure:** **69 of the 118 nominal edges (58,5 %) are “the muxer does not admit any track that the entrance has»** —meaningless statements, not miswritten orders—and **19 of the 33 dead FFmpeg output semiarists are non-compiled encoders**, which is **build**. That's the last one **confirms the fifth dimension of the edge from another side**: the `build` decide 19 cases and `parametrización` others 8.
>
> **The gradient is invested with the nominal rate, and is informative:** where ConvertX failed **little** I was wrong **by invocation** (ImageMagick same family: **80,0 % recoverable**) and where he failed **a lot** I was wrong **capacity** (FFmpeg crossing families: **17,1 %**). **Read bad is a problem of invocation; writing what the binary does not know how to encode is a build problem.**
>
> **What gives up the most:** `-frames:v 1 -update 1` recovers **13 of the 27** edges of residue; **17 of the 20 raw revives** —but they demand **four** external data, not one; and **`imagen → pdf` with the density adjusted to the page makes the 6 of 6 degradations P7**, delivering a A4 exact instead of the 677 × 381 mm ConvertX.
>
> **And the documentary surface is reinforced by an independent path: Ghostscript's COMPLETE Census (9 of 9 and Gotenberg/Chromium (25 of 25 with real 3,1 % nominal [0,9 – 10,7] on 136 edges — which matches the 3,0 % the PDF stratum measured with other engines and other protocol. Two independent measures that give the same. If FileX has to choose where to promise, it is here.**

---

## 4. Findings by Repository

## 4.1 Orchestrators

### ConvertX · 18,5k ¢ · AGPL-3.0 · TypeScript/Bun

**Defect of confirmed dispatch** (`src/converters/main.ts:213-229`):

```js
for (converterName in properties) {          // bucle EXTERNO
  for (const key in converterObj.properties.from) {
    if (from.includes(fileType) && to.includes(convertTo)) {
      converterFunc = converterObj.converter;
      break;                                  // rompe SOLO el interno
    }
  }
}                                             // el externo nunca se corta
```

- Win the **last** the same converter, not the first. The comment "Prioritize Inkscape for EMF files" of the code itself is inoperable: the registration order acts as **reverse priority**.
- Measured consequence: to `png→jpg` match vips (#4), ImageMagick (#13), GraphicsMagick (#14) and FFmpeg (#16) — **wins FFmpeg**, the worst of the four for fixed image.
- `converterName` is the variable of `for...in`: when it's over, it's worth the last key to the record. **The log reports almost always `markitDown`**, whatever the real engine is.
- **No chaining**: searches of `chain|graph|bfs|intermediate` zero actual results.

**Execution (96 actual invocations):**

- **Delivers false files with state "Done".** `png→avif` produces a `.avif` whose magical bytes are `89 50 4E 47` — **it's a PNG**, 42 855 B versus the 3 137 B of the actual AVIF. The error of ImageMagick (`no encode delegate for AVIF`) is a *warning* with output code 0 and the engine falls to the source format `vips` yes, it does.
- **`dasel` it's broken**: is invoked with v1 syntax (`--file`) against a v2 binary. **All** their data conversions are unreachable. Declared adapter, counted in the matrix, dead in execution.
- **Silent degradation**: PDF→image **72 fixed dpi**, audio to **64 kbps** when asked 192, GIF without fps control or width, image→PDF with page 1920×1080 pt (68 cm).
- Lose an audio track of the MKV, in silence.
- **Your best result**: preserves the 16 TIFF bits, where SnapOtter degrades to 8.
- **Calculation sheets**: does not declare `xlsx`/`xls`/`ods`/`ppt`/`odp` — zero appearances in their 20 adapters; `libreoffice.ts` only records the family `text:` (lines 6 and 51). **But the engine does know**: forced by API uses `calc_pdf_Export` and produces a PDF with correct selectable text. **The catalogue hides an existing function**, and its web interface never offers it.
- Coverage: **15/19**.

**The profitable:** the map of 20 engines (inkscape, libjxl, resvg, vips, libheif, xelatex, calibre, dasel, LibreOffice, Pandoc, msgconvert, dvisvgm, ImageMagick, graphicsmagick, assimp, FFmpeg, potrace, vtracer, vcf, markitdown), their matrices `from`/`to`, and pattern `execFile` without shell.

---

### SnapOtter · 2,2k ¢ · AGPL + CLA + Commercial · TypeScript

The real direct competitor: created the 2026-03-29, 100+ commits/months, 200+ tools in 5 modalities, CUDA, REST and pipelines.

**Architecture — the valuable part.** It already uses the core-TS + sidecar-Python hybrid that was proposed for FileX. It is the strongest independent design validation.

- **Correction to a previous analysis:** `bridge.ts:280` define `PythonDispatcher`, that **persistent**. The `spawn` on request `runPerRequest` (`bridge.ts:648`) and it's the route **back** — the code says so: *"Try persistent dispatcher first"* and *"Fall back to per-request spawning"* (`bridge.ts:896-919`). Four run routes, three persistent.
- The real asymmetry is **venv mutable shared compared with unchanging runtime signed**, and explains `venv-lock.ts`: pip rewrite a `.so` while a job has it open, the sidecar is scrambled.
- **IPC**: NDJSON by stdin/stdout. **The binaries never pass through the pipe** — are exchanged by disk and protocol only carries routes. Hard limit 64 KB on request (`ocr-runtime-dispatcher.ts:87`) that makes it structurally impossible.
- `GenerationLease` not arbitrate process or GPU, but **generation of runtime on disk**, so that the installer does not delete a tree that a living process uses. It is kernel flock plus file-lated each 5 s.
- Flight requests during rotation: `beginDrain()` closes stdin only with empty tail, and the new candidate passes a real smoke test before the old drene.

**He doesn't manage the VRAM at all:**

- Zero proactive GPU memory queries. The five matches are **bug detection regimenex** (`/out of memory|cudaerrormemoryallocation|bad_alloc/i` in `bridge.ts:99` and `background-removal.ts:33`). `nvidia-smi` only used to read the name of the card (`gpu.py:18`).
- `dispatcher.py:290` executes each request with `exec(code, module_globals)` about a space of names **new**: just survive the import cache, **weights are recharged in each call**.
- Its memory gates are of RAM of the cgroup and **deactivated in hosts with GPU** (`hq-memory-gate.ts:32`).

**Deliberate resignations:**

- **OCR blocked on CPU by design**: `validateReadinessResult` (`ocr-runtime-dispatcher.ts:1028-1040`) **raises an exception** if `result.device !== "cpu"`.
- Transcription with faster-whisper (`cuda`+`float16` / `cpu`+`int8`), but **only package `faster-whisper-small`** to not inflate the Docker image.
- Your runtime from OCR **don't restart** after fault — no backoff or crash accountant, unlike `bridge.ts` (5 crashes in 60 s → permanently disabled).

**Coverage:** contribution **~0 new**. Only 5 new posts compared with ConvertX+transmute (`fit`, `gpr`, `m2ts`, `mts`, `ptx`) and **zero new outputs**. Yours "23 RAW" are 21 that FFmpeg and ImageMagick already declare. `media-engine` and `doc-engine` they don't declare any table.

**Execution:**

- `403 MUST_CHANGE_PASSWORD` I was blocking **all** your API — the reason that an earlier attempt could not convert anything.
- Coverage **18/19**. Pathological CSV **impeccable**: conserves field coma, eslayerd quotation marks, UTF-8 and jumping, and **consumes the BOM** (key `id`, no `\ufeffid`), that's what's missing the most.
- **Degrade the TIFF 16→8 uninformed bits** and without parameter to avoid it.
- Lose an MKV audio track, just like ConvertX.
- PDF→image 150 dpi (4,3× more pixels than ConvertX). Respects the 192 kbps orders.
- Startup: `initdb` interrupted left the created role but not the database, and **the `pg_isready` that recommends your own documentation does not detect it** — `depends_on: service_healthy` gave green light to an unspeakable BD.
- **No, no `torch` installed**: without CUDA for much that you pass `--gpus all`. There is no separate GPU image; one self-detach image.

**License:** AGPL-3.0 safe `packages/enterprise/` (commercial), with **Unrevocable CLA** which grants the company the right to redistribute the contribution *"under any license, including the commercial license we sell"*.

---

### Stirling-PDF · 89,9k ¢ · MIT with 10 exclusions · Java

- **Correction to the metadata of GitHub**, reported `NOASSERTION` and no sign of MCP. Both things are misleading.
- The `LICENSE` root is MIT followed by *"Portions of this software are licensed as follows"*, with **10 directories excluded**. `app/proprietary/LICENSE` is the "Stirling PDF User License"": *"Production use is only permitted with a valid Stirling PDF User License."*
- **Yes, it has full MCP server**, and lives in `app/proprietary/` → **payment**: `McpToolCatalog`, `McpOperationExecutor`, `DescribeOperationTool`, `McpApiKeyAuthFilter`, `McpConfigValidator`, `McpSecurityConfig`.
- **The idea that deserves to be copied:** `McpToolCatalog` does not declare hand tools — scans beans `RequestMappingHandlerMapping` spring and convert the REST endpoints into MCP tools. Only POST/PUT; GET and DELETE excluded `mcp.tools.write` and lists of allowed/blocked.
- **The market leader already monetizes the MCP angle.** It's not like nobody thought about it, it's just that whoever thought it was selling it.
- **Zero GPU in 571k lines of Java.**
- Security: CORS Comodin with credentials and CSRF deactivated by default `ProcessExecutor.applicationProperties` is a **empty initialized static field without any setters throughout the tree** → the whole setup of lights and timeouts `settings.yml` it is ignored in silence.

---

### transmute · 1,3k ¢ · MIT · Python

**The only viable base: permissive license and healthy architecture.**

- **Registration by self-discovery** (`registry/registry.py`), no matters hardcoded:

```python
for _name, obj in inspect.getmembers(converters, inspect.isclass):
    if issubclass(obj, ConverterInterface) and obj is not ConverterInterface:
        if skip_unregisterable and not obj.can_register():
            continue          # el binario no está instalado: no se registra
        self.register_converter(obj)
```

- **`can_register()`**: a converter whose binary is missing self-excludes. Elegant degradation instead of failing in execution 4 of the ~12 engines present in this machine, is not a detail: it is a requirement.
- **`_get_preferred_converter()`** (`registry.py:209`): resolution **explicit** preferably when several engines cover the same pair — exactly what ConvertX solves by accident and wrong.
- **One step**, just like everyone: `get_converter_for_conversion(input, output)` returns a converter or nothing.
- **The only indication of chaining the entire ecosystem**: `converters/libreoffice_convert.py:333` — `# Image output via PDF intermediary`. Hand-wraped inside a adapter, never generalized.
- **24 converters with niches that no one else has**: `fonttools` (sources, full matrix 4×4 ttf/otf/woff/woff2), `pysubs2` (subtitles, 6×6 with MicroDVD FPS management), `pandas` (tabulars, 23→17 with `parquet`/`feather`/`orc`/`sqlite`/`dta`/`sav`/`xpt`), `email` (eml/msg → 10 outputs), `ezdxf`, `pkcs7`, `tgs`, `drawio`, `archive`, `cbz`.
- It's only a port **+0,95 % new pairs**, but open it **category** — that in a graph they are worth more than 40 000 pairs more than FFmpeg.
- Security: `validate_safe_path` (canon resolution + allowed roots + hexadecimal name) is the best pattern of confining the set.
- Without GPU, without MCP, without CLI, without watcher.

---

### gotenberg · 12,9k ¢ · MIT · Go

- Independent modules `pkg/modules/`: `api`, `chromium`, `exiftool`, `libreoffice`, `pdfcpu`, `pdfengines`, `pdftk`, `prometheus`, `qpdf`, `webhook`. Metrics and asynchrony are first class citizens, not added.
- **Keeps LibreOffice resident** instead of ripping it off on request.
- **The best source for LibreOffice: 132 front of the extensions 41 convertX**, with 55 (StarOffice, Lotus, Visio, iWork, UOF, OpenDocument templates) Your list has a `// FIXME: don't care` of their authors and a mistake of years: `.fopd` next to `.fodp`.
- **Declares 8 PDF/A profiles but only 4 are producible**; `pdfcpu`, `qpdf`, `pdftk` and `exiftool` take the four `// Convert is not available in this implementation.`
- **Security — the best of the whole**: renamed UUID (**the user's name never comes to `argv`**, what kills the whole class of morphos bugs), death by group of processes with `Setpgid`, and pool with light and lined.
- **Critic**: without default authentication on an endpoint that evaluates arbitrary JavaScript and makes SSRF proxy with controlled headers.
- Real Incidences: Cloning with `--depth 1` failed by the limit of Windows routes (sweet file in Swedish); and returned 503 on the LibreOffice route `--libreoffice-start-timeout` of 20 s, what WSL2 supera in cold (21,5 s).
- Verified with the corpus: CSV with BOM → PDF and HTML → PDF, both correct.

---

### VERT · 15,4k ¢ · AGPL-3.0 · Svelte

- Convier **in the browser** with `@ffmpeg/ffmpeg` (ffmpeg.wasm), `@imagemagick/magick-wasm` and `vert-wasm`.
- **GPU impossible for design**: WASM does not access NVENC or CUDA.
- Without LibreOffice or Calibre: Ofimatic and ebooks out of WASM's reach.
- 1 commit 30 days: effectively stopped.
- **Lesson**: local-first does not require the browser. A native binary gives the same privacy without giving up the GPU.

---

### morphos · 1,3k ¢ · MIT · Go

**Critical command injection**, verified in `pkg/files/documents/docx.go:126-130` and `pdf.go:324-328`:

```go
cmdStr := "libreoffice --headless --convert-to pdf:writer_pdf_Export --outdir %s %q"
cmd := exec.Command("bash", "-c", fmt.Sprintf(cmdStr, "/tmp", docxFilename))
```

- Complete chain: `r.FormFile()` → `fileHeader.Filename` (he's got it) → `filepath.Base()` → `bash -c`.
- The **`%q` go Eslayer `"` and `\` but let it pass `$` and the inverted quotes**, and bash expands them into double quotes. `filepath.Base` removes directories but does not touch those characters.
- The directory crossing is blocked, but **by the stdlib de Go, not by project code** — accidental defense that covers half problem.
- **Abandoned from 2024-11: there's no maintainer to report.**

---

## 4.2 IA motors

### markitdown · 174,7k ¢ · MIT

- The most misunderstood and the most misunderstopen of the ecosystem: **just convert *to* Markdown, in a single sense**. It does not produce PDF, DOCX or images. 12,8k lines: it is a thin layer, not a motor.
- **Without GPU**: extracts text already present. compared with a scanned PDF it is not useful.
- Your `markitdown-mcp` (microsoft Officer) exposes **one tool**:

```python
@mcp.tool()
async def convert_to_markdown(uri: str) -> str:
    return MarkItDown(...).convert_uri(uri).markdown
```

- **Measured**: returns **85 259–96 419 tokens** for a PDF 60 pages (the fork is by tokenizer) = **42,6 % from a window 200 K**. A 1 421 tokens/page, **a PDF 200 pages can't fit in any window 200 K**.
- `annotations: {}` **empty** in a tool that reads any disk file and opens HTTP arbitrary.
- **Before a scanned PDF returns empty string `isError: false`** → the agent concludes that the document is empty, the worst kind of fault: silent and credible.
- **No route confinement**: back `C:\Windows\win.ini` by crossing `../../../../` and by absolute route. Try any http (SSRF) URLs: `convert_uri(uri)` without a single validation.
- Cold opening 2,3 s → 55 ms in hot. 875 issues open.

---

### docling · 65,2k ¢ · MIT · IBM

- **Cleaner device abstraction from the whole** (`datamodel/accelerator_options.py`): enum `AcceleratorDevice` with `AUTO`, `CPU`, `CUDA`, `cuda:N`, `MPS`, `XPU`, more `cuda_use_flash_attention2` and control `num_threads`. **Copy this model in FileX.**
- **Measured**: 910 VRAM MiB. Recovered the scanned PDF of the corpus — no text layer, tilted 1,7°, with noise—with **3 of 3 exact sentences and editing distance 0**.
- **His OCR was coming on CPU** (onnxruntime without CUDA provider); only machining and boards went to GPU.
- **Bug 2.120.3**: filled in `EngineConfig.paddle.use_cuda` and `EngineConfig.torch.use_cuda` but **forget it `EngineConfig.onnxruntime.use_cuda`**, which is just the default backend. Even with the functional EP CUDA, it continued to make OCR on CPU.
- **The solution to the gap 4**: with RapidOCR and `backend="torch"` does **OCR on GPU reusing the torch already installed** — without `onnxruntime-gpu`, without `paddlepaddle-gpu`, without runtime CUDA wheels. 3,1× compared with all-CPU, +1 555 MiB, identical output character to character.
- GPU in machining: **5,6–6,4× warm**. Measuring it cold led to the contrary conclusion.
- Complete ecosystem under MIT, rare thing: `docling-serve` (1,7k, engine as service), `docling-mcp` (709), `docling-core`, `docling-parse`, `docling-eval`, and `docling.rs` (port to Rust, 39 ⭐, immature but revealing).

---

### docling-mcp · 709 ⭐ · MIT

**The best MCP reference in the sector**, and also the source of three serious findings.

- Returns **cache key, not content**, with `cleanup_memory()` after conversion and `ToolAnnotations(readOnlyHint/destructiveHint)` correct (6 of 19 just reading, 2 destructive).
- **The central figure: 36 tokens of asa compared with 85 259 of the markitdown dump = ~2 400×.**
- **Honesty required**: in small document the handle **loses** (32 tokens compared with 56). The handle has fixed cost. The correct rule is not "always asa" but "above a threshold" 2 347 tokens, search directed 556, an item 20, cut 871.
- **Returns the same load in `content` *and* `structured_content`** (85 473 + 85 469 tokens): a customer who sends both pays the double.
- **19 tools and tools 5 280 fixed-ground tokens** by default, with eleven names finished in `…_docling_document`. Limiting it to the group `conversion`: **880 tokens and 3 tools (−83 %)**, and the low start 6,0 to 1,8 s.
- **An invalid cache key returns the complete list of live keys to the process** — and with these keys, any document of another task is turned. **There is active maintainer (IBM): reportable.**
- **Before a `.mkv` responds to the model `pip install openai-whisper`**: the `stderr` of the engine literally converted into the next action of the agent.
- Trial `LocalDocumentConverter()` **in every call** (~2 s of rebuilding the pipeline) and its `cleanup_memory()` it's just `gc.collect()`: does not release VRAM or keep the engine warm. The worst of both worlds.
- It doesn't work in newly installed local: `conversion_mode=remote`, `fallback_to_local=false`.
- **`mcp>=2.0.0` compared with the `mcp~=1.8.0` of markitdown: the two servers do not fit in the same virtual environment**, and negotiate versions other than the protocol (2025-11-25 compared with 2024-11-05).
- Paths: **conventions exactly opposite to markitdown** — the only thing that markitdown accepts (`file://`) is the only thing that docling rejects. Docling does block URLs https.

---

### southya · 21,3k ¢ · Apache-2.0

- **It's no longer a PyTorch model in process.** `surya/inference/backends/vllm.py:1`: *"vllm backend: spawns the vllm/vllm-openai docker image with MTP=2"*. `settings.py:96`: `VLLM_DOCKER_IMAGE = "vllm/vllm-openai:v0.20.1"`. `settings.py:104`: `VLLM_GPU_MEMORY_UTILIZATION = 0.85` → **10 445 MiB reserved for ~9 700 free**.
- It hangs without exception or trace. **VRAM: No data.**
- **`pip install surya-ocr` degraded torch `2.6.0+cu124` to `2.13.0+cpu` without a single mistake.** Everything would have run on CPU in silence.
- Your `VLLM_DTYPE = "bfloat16"` requires compute capability ≥ 8.0 (`settings.py:100-102`); the 3060 is 8.6 and I would do if I started.

### marker · 38,9k ¢ · Apache-2.0

- Hereda the block: fixed southya 0.22.x and `torch>=2.7.0`. Discarded after reading his metadata, without installing it.

---

### faster-whisper · 25k ¢ · MIT

- 4k lines: thin wrapper and well done on CTranslate2.
- **VRAM measure**: `large-v3` **4 525 MiB of inference peak** (not the 3 082 loaded — you have to budget for the peak); `distil-large-v3` 1 847 MiB.
- **`distil-large-v3` inexpensive with `large-v3` (WER 0,00 %)** in clips of 11 s, even with white noise added and in telephone band 8 kHz.
- **But in 308 produces 4,4–4,6 % of WER**: duplicates and steps fragments in the seams of windows 30 S, back 29 phrase boots where there were 28. `large-v3` clava 28/28 both conditions.
- **Rule for FileX: `distil-large-v3` up to 30 s, `large-v3` above.** Save 2 678 MiB in the short case without losing anything.
- **Aluminum on voiceless audio**: back `Thanks for watching!` on a pure tone `language_probability`: **0,35–0,37 in audio not spoken compared with 0,91–0,97 in real voice**. Without that filter, FileX would generate invented subtitles.
- Transcribed real voice without a single mistake.

---

### MinerU · 78k ¢ · Apache-2.0 with additional terms

- The `NOASSERTION` GitHub resolved by reading `LICENSE.md`: Apache-2.0 more three terms — mandatory business license only above **100 millions of active monthly or 20 millions of USD of monthly income** (irrelevant), **mandatory** if an online service is offered, and automatic termination if not.
- **Discarded legal risk. The real inconvenience is the weight**: 71,6k lines and a stack of heavy models against Docling (modular, with `docling-serve` ready) or Marker (16,5k lines).
- **Recommendation: not to include it in the first version.** Reserve it as a top quality engine for scientific documents.

---

### OCRmyPDF · 34,5k ¢ · MPL-2.0

- **Zero CUDA in 41k lines**: delega en Tesseract, CPU pure.
- ~~Its value is not the OCR but the **everything around him**: automatic rotation, tilt correction, noise removal…~~ **REFUTED when executed (20/08/2026, `bench/ocrmypdf.md`).** That preprocessed, in the version 16.13.0, **it doesn't exist or does nothing**:
  - `--remove-background` starts **`NotImplementedError`** (rc=15). The flag is still announced `--help`.
  - `--deskew` is **inert**: delegates to `tesseract --psm 2`, which returns `Deskew angle: 0.0000` **even on a page turned 5° exact**.
  - `--clean-final` run with the deactivated useful filters; activate them **destroys** the page (d2 passes from 30,4 % to 100 % of CER).
  - `--rotate-pages` it's correct but only multiples of 90°, and **triple time** to decide “no change».
  - Verified **pixel to pixel**: the output `--deskew`, `--clean-final` and `--rotate-pages` is **bit identical** not to use them.
- **And get through it degraded:** RapidOCR on `escaneado_d2` changes from **1,3 % to 44,3 % of CER** only by the cycle rasterize→JPEG q95→Ghostscript→PDF/A. **His past is not neutral.**
- **As a motor: CER 100 % in difficulty 3** (empty steelcar), as expected.
- **What does good and nobody else does:** PDF → **PDF/A-2b with a snug text layer**, with `--skip-text` and steel `.txt`. If FileX needs to issue PDF *removable* —not just text extracted—it's the tool: **502 MB of unit closure**, WSL or container, **~434 ms of start per document** (has no server mode) and a Ghostscript permanent warning on `stderr` that you have to filter. **In that paper, it doesn't touch the gap 5.**
- **You can't take advantage of the Tesseract embedded in Ghostscript**: needs the binary `tesseract` I really do.
- MPL-2.0 it's copyleft *by file*: combine with proprietary code by publishing only the modified MPL files.

> **Traceability notice:** `analysis/OCRmyPDF.md` he keeps saying that *«your preprocessed image is the reference to imitate»* and that's *«default route for PDF scan»*. **This sheet is pre-execution and replaced by the above and by `bench/ocrmypdf.md`.**

---

## 4.3 MCP references

### kordoc · 1,7k ¢ · MIT

- **The exact shape of FileX**: `src/cli.ts` (1 205 lines) and `src/mcp.ts` (1 177) in the same code base, both importing the shared core from `./index.js`.
- **The MCP layer does not duplicate logic.** Its volume is three things that the CLI does not need: 87 zod schema statements (every parameter described in natural language, because who reads is a model), healed of paths (`realpathSync`, `isAbsolute`) and error classification (`sanitizeError`, `classifyError`, `KordocError`).
- **Estimate FileX: budget the MCP layer as work comparable to that of the CLI**, not like an afternoon wrapper.

### The four existing conversion MCP

| Repo | ⭐ | Lines | What it does |
|---|---:|---:|---|
| `KorigamiK/markitdown_mcp_server` | 86 | 162 | ⚠️ Server **prompts**, no tools |
| `misbahsy/video-audio-mcp` | 84 | 2 494 | FFmpeg via MCP, without GPU |
| `kevinwatt/ffmpeg-mcp-lite` | 26 | 1 204 | Convert, compress, crop, subtitles |
| `BoomLinkAi/image-worker-mcp` | 18 | 3 400 | Redimension and optimizing with sharp |

**None of them use GPU 3 400 lines.** Share with the 174 667 ⭐ by MarkItDown: the demand for conversion is huge and the supply via MCP is testimonial.

### modelcontextprotocol/servers · 89,7k ⭐ · **MIT/Apache-2.0 (transition)**

Official implementation of reference. **There is no file conversion server between them.**

- **Corrected license (MEASURED):** it's not MIT dry `LICENSE` declares the transition MIT→Apache-2.0 and non-relicted contributions remain under MIT; `package.json` send to the file. **Treat everything copied as Apache-2.0** (preserve notices, mark modifications, attach `NOTICE`). See §3.2.
- **Your `src/filesystem` is the most valuable piece of the MCP lane:** **28 of 29 denied attack vectors**, with ~1.000 test lines. The only one granted was an alternative data flow (ADS). Its virtue is a detail of order — the lexicon preacher runs **before** to play the album—which is copied on a line. It is what replaces the “white list must be invented” from `PLAN-ORQUESTADOR.md` §4.6.

---

## 5. Measurements in the real machine

### 5.1 NVENC — medians of 9 executions in a quiet environment

| Case | CPU | GPU | Acceleration |
|---|---:|---:|---:|
| **1080p HEVC** `medium` vs `p4` | 16 598 ms | 1 978 ms | **8,39×** |
| 1080p H.264, real video transcode+audio | 5 248 ms | 1 762 ms | 2,98× |
| 1080p H.264 `medium` vs `p4` | 5 407 ms | 1 973 ms | 2,74× |
| 4K H.264 `medium` vs `p4` | 11 427 ms | 4 286 ms | 2,67× |
| 720p pathological, 2 audio tracks | 1 358 ms | 628 ms | 2,16× |

- **`av1_nvenc` flaws with `No capable devices found`** despite appearing in `ffmpeg -encoders`: Ampere has decoder AV1 (`av1_cuvid`) but **non-coding**. → **Sounding capabilities in execution, never deducting them from binary.**
- **HEVC is where the GPU is paid alone**: `hevc_nvenc` it costs the same thing `h264_nvenc`, while `libx265` is 3× slower than `libx264`.
- **The complete GPU pipe is not used**: `-hwaccel cuda -hwaccel_output_format cuda` between −13 % and +3 % (inside the noise), and **with climbing is a 34 % worse**.

### 5.2 The cost that almost no one measures: NVENC does not respect bitrate

| Codifier | Objective | Real bitrate | Disengagement | VMAF |
|---|---:|---:|---:|---:|
| libx264 medium | 2M | 2 026 | +1,3 % | 89,70 |
| h264_nvenc p4 | 2M | 2 214 | **+10,7 %** | 88,71 |
| h264_nvenc p7 | 2M | 2 161 | +8,0 % | 89,22 |
| libx264 medium | 10M | 10 023 | +0,2 % | 98,87 |
| h264_nvenc p4 | 10M | 10 785 | **+7,9 %** | 98,55 |

The loss of quality is minimal (<1 point of VMAF), but **the file comes out 8–11 % larger than the order**. If the user says "compresses 2 Mbps," that matters: **the graph must count it as a cost of edge**.

### 5.3 Cold opening — 25 executions after warming

| Process | Time | On the ground |
|---|---:|---:|
| `cmd /c exit` (Windows floor) | 49 ms | — |
| Go, compiled binary | **41 ms** | ~0 |
| Python, naked interpreter | 60 ms | +19 ms |
| Node.js | 74 ms | +33 ms |
| Python + stdlib | 85 ms | +44 ms |
| `ffmpeg -version` (just start) | 61 ms | +20 ms |
| `magick` with a PNG 64×64 | 73 ms | +32 ms |

**Interpretation that corrects the usual intuition:**

1. In Windows, creating a process costs **~49 I'll do what I do**. It's the ground, independent of language.
2. Choosing Go instead of Python saves **~44 ms** by invocation. Real, but modest.
3. **Any conversion also starts an external motor**: FFmpeg costs 61 ms only in existence.
4. **For the MCP server cold start is irrelevant**: the process starts once and remains alive.

→ The language of the core controls ~40 ms of an invocation 100–160 ms, **and only in the CLI**. The Rust argument for booting is very weakened.

*(Methodological Note: Without Warm, Windows Defender Inflated the newly compiled binary Go 41 to 110 and a first NVENC batch matching a download gave a median 14 513 compared with the 1 973 actual: **error 7,4×**. Measuring with noise is not measuring.)*

### 5.4 VRAM Budget — RTX 3060, 12 288 MiB

| Component | Inference particle |
|---|---:|
| faster-whisper `large-v3` (fp16) | 4 525 MiB |
| faster-whisper `distil-large-v3` | 1 847 MiB |
| docling (make-up and boards) | 910 MiB |
| RapidOCR on GPU | +1 344 MiB |
| NVENC 4K | 743 MiB |
| NVENC 1080p | 209 MiB |

- **Available for FileX: ~8,7 GB** (the desk occupies ~2,5 GB permanently).
- Complete profile living (whisper `large-v3` + docling with OCR-GPU + NVENC): **peak 7 702 MiB, 4 586 free**, non-degradation of the RCU.
- **There's no two of them `large-v3`** (9,1 GB). Concurrent inference, whisper low 2,8× to 2,3× real time: degraded, does not fail.

### 5.5 OCR on GPU — the three candidates

**The canonical table of CER, MEASURED to native ppps** — `bench/ocr-ppp-nativos.md` §3 (21/08/2026, 296 cells, all determinists). **Replaces the one `bench/gpu-fase2.md` §5.** Between parentheses, editing distance in characters over 79.

| Motor (Real backbone)) | `patologico` (200 dpi) | `d1` (150) | `d2` (100) | `d3` (100) |
|---|---:|---:|---:|---:|
| **PaddleOCR** (PP-OCRv6 **medium**, `es`) | 0,0 % (0) | 0,0 % (0) | 0,0 % (0) | **2,5 % (2)** |
| **Docling + RapidOCR `backend="torch"`** (PP-OCRv6 **small**) | 0,0 % (0) | 0,0 % (0) | 0,0 % (0) | 75,9 % (60) |
| **RapidOCR** isolated (PP-OCRv5 **mobile**, ONNX) | 1,3 % (1) | 0,0 % (0) | 0,0 % (0) | 77,2 % (61) |
| **EasyOCR** (CRAFT + `latin_g2`) | 0,0 % (0) | 0,0 % (0) | **43,0 % (34)** | 54,4 % (43) |

Acceleration and phase VRAM 2, **which are still worth as acceleration but NOT as a budget** (see the VRAM notice at the end of this section):

| Engine | GPU Acceleration | VRAM (phase 2, measured at 200 dpi) |
|---|---:|---:|
| **RapidOCR `backend=torch`** | 3,5–4,2× | +1 344 MiB |
| PaddleOCR | 8,9–11,7× | +1 486 MiB |
| EasyOCR | 12,4–17,0× | +2 079 MiB |

*(The figures of CER that this table had tagged —1,3 % / 65,8 % / 0,0 % / 75,9 % / 43,0 % / 57,0 %— were of `bench/gpu-fase2.md`, measures rasterization everything 200 dpi 57,0 % of EasyOCR in d3 was his reading **CPU**; his GPU reading was 59,5 %, and `ocr-ppp-nativos.md` §2 reproduces exactly: **EasyOCR is not deterministic between CPU and GPU** about d3, as I already wrote `gpu-fase2.md` §3.)*

> **And that note stops being a rarity of a cell — I'm taking the 21/08 (`bench/corpus-d4.md` §9.3).** The phrase `gpu-fase2.md` §2 —**«CPU and GPU give identical output character to character»**, quoted in this project to say that the GPU does not change the result— **REFUTED**: on **21 comparable cells, 5 differ**, and **the CPU is better in two and worse in three**.
>
> | engine | cells | **different** | increased discrepancy |
> |---|---:|---:|---|
> | RapidOCR | 9 | **1** | `d3` to 200 dpi: **65,82 % (GPU) vs 70,89 % (CPU)** |
> | PaddleOCR | 9 | **1** | `d4`: 19,30 % (GPU) vs 19,63 % (CPU) |
> | EasyOCR | 3 | **3** | `d3` to 200 dpi: 59,49 % (GPU) vs **56,96 % (CPU)** |
>
> **The nuanced conclusion, which is the useful:** *the output matches while the document is easy; in the degradation area where the engine doubts, the device changes the result, and can change it in any direction.* **For FileX: you can't validate on CPU and deploy on GPU by actually giving the same result, and any OCR regression test has to fix the device.** *(Honest Matiz of your report: EasyOCR differs in output `d3` to 100 dpi even if the CER agrees — it is a permutation of the text, not a change in quality.)*

- **The big multiples cheat.** RapidOCR "only" wins 3,5× because **your CPU route is already the fastest** (763 compared with the 6 660 ms of EasyOCR). Best-CPU against better-GPU, real gain is **3,9×, no 17×**.
- **Choice: RapidOCR with `backend="torch"`** — infrastructure cost GPU **zero** and output identical to that of CPU. PaddleOCR is as optional route of maximum precision (3,73 GB, venv isolated, 24,8 s load). **Discarded EasyOCR**: worse precision and **non-determinist between CPU and GPU** in degraded entries.
- ~~**In difficulty 3 the three of us fail** (57–76 % of CER).~~ **False. Corrected on 21/08/2026.**

#### Correction: the difficulty marks 2 and 3 they're a harness artifact — **MEASURED**

**What was it:** that d3 broke the three engines and that the OCR accelerated *«solves degraded, undestroyed documents»*.

**What was measured** (`bench/ocrmypdf.md` §3.4, confirmed three times independently): `corpus/pdf/escaneado_d2.pdf` and `escaneado_d3.pdf` they carry a image embedded in **647×850 px on a page 465,84×612 pt = 100 native dpi**; `patologico_escaneado.pdf` is of **200 native dpi** (1294×1792 on 465,84×645,12 pt). **The harness of the phase 2 I was just rasterization everything 200 dpi.** For the pathological one was correct; **for d2 and d3 is interpolar ×2**, and that ×2 converts the JPEG q25 grain into smudging spots.

> **The published figures do not measure the engines: measure a ×2 interpolation.** Native dpi, **PaddleOCR solves the difficulty 3 with 2,5 % of CER** — two mistakes of a character on 79. With the embedded image extracted without sterling, the same.

The measurement chain was **faithful**: control `ctrlppp200` reproduces old marks **exactly, 4 of 4** — and `ocr-ppp-nativos.md` §2 reconfirm it with **12 of 12** the bias was located in the choice of dpi, not in the instrument. **Figures `bench/gpu-fase2.md` are kept as, with a warning** that mark them as invalid to measure engine capacity.

#### The warning must be nuanced in two ways, the two MEASURED (`bench/ocr-ppp-nativos.md` §4)

**Artefact = CER to 200 dpi − CER to native dpi.** Positive = old figure overreacted the error.

| Engine | d2 (native 100) | **d3 (native 100)** | d1 (150) | pathological (200) |
|---|---:|---:|---:|---:|
| **PaddleOCR** | **0,0 pp** | **+73,4 pp** | 0,0 pp | 0,0 pp |
| **RapidOCR** | +1,3 pp | **−11,4 pp** | 0,0 pp | 0,0 pp |
| **EasyOCR** | **0,0 pp** | +5,1 pp | 0,0 pp | 0,0 pp |
| **Docling+RapidOCR torch** | 0,0 pp | **−17,7 pp** | 0,0 pp | 0,0 pp |

1. **In d2 there was nothing to correct.** The artifact is **zero** for PaddleOCR and EasyOCR and 1,3 points — a character— for RapidOCR. **The figures of d2 published were correct, and the 43,0 % EasyOCR is a real engine failure**, not harness: it is still there to native dpi and with the image extracted.
2. **In d3 the device is from A SOLO motor.** The 73,4 points are **all of PaddleOCR**. For **RapidOCR** and **Docling+RapidOCR torch**, the old figure 200 dpi was **their best result, not the worst**. That's why **«a native dpi is always better» is false as general rule**: what's true is always that it's **faster** (×1,48 to ×3,13) and **cheaper in VRAM** (up to 6 851 MiB less).

**An asymmetry that is real, with its corrected number:** **RapidOCR does not resolve d3 to any resolution**, but his best case is **65,8 % to 200 dpi**, no 53,2 % — the 53,2 % of `bench/ocrmypdf.md` including `magick -deskew 40%`, that the new sweep does not apply in any cell. **And the explanation "PP-OCRv5 *mobile* compared with the *medium* of Paddle” is partially refuted:** Docling+RapidOCR torch runs **PP-OCRv6 *small*** —the same generation as PaddleOCR— **and it doesn't solve d3 either**. There's a v6 on the missing side (2,5 % compared with 39–77 %), but **it's not the generation of the backbone**; the remaining candidates — model size, recognizer language, detector language — are **PENDING** of isola.

**Consequences of design, and not the one that anticipated:** is not "to add a preprocessed stage" but rather **read the ppps of the embedded image and not oversample**, with the measured rule `ppp_ocr = clamp(ppp_nativos, 100, ppp_nativos × 1,4)` — **ceiling ×1,4 'Cause I'm in ×1,4 and ×1,6 they lose 72 CER points**, and **floor 100 because 75 dpi RapidOCR breaks in d2** (44,3 %). Is **a decision, not a stage**, and it costs *less* CPU and VRAM. `magick -deskew 40%` enters as a security net, not as a source of profit. **The gap 5 re-open** — see `HUECOS.md` §5.

**VRAM Collateral Notice, Expanded — MEASURED** (`ocr-ppp-nativos.md` §7.2): **PaddleOCR picted 12 025 of 12 288 MiB** with images to 600 dpi, and **EasyOCR to 11 877 MiB with images on its own 300 dpi**, to 411 MiB to exhaust the card, on a document **a page**. **The steel budget must be fixed by motor and by entry resolution**: the «+2 079 MiB” of the phase 2 underestimates the worst case of EasyOCR almost **5×**. **RapidOCR is the only insensitive to ppps** (+0 MiB between the image extracted and 300 dpi).

**And the corpus stopped measuring what was believed—MEDIATE** (`ocr-ppp-nativos.md` §8): had **three documents that all solve 0,0 %** and one that for PaddleOCR was **A switch** (2,5 % or 75,9 %, almost without intermediate states) and for the other three a flat wall. **No difficulty was no longer in meddle engine selection.** ~~We need to build a `escaneado_d4`.~~ **RESOLVED on 21/08 — see below.**

#### `escaneado_d4`: the corpus that does measure margin — MEASURED (`bench/corpus-d4.md`, 21/08/2026)

**Success Criterion declared BEFORE Measure:** *at least one engine between 15 % and 60 % of CER, and at least two separated by more than 10 points.* **Medium of n=9, native dpi, 28 deterministic cells. Format: CER with accents / CER ascii.**

| document | PaddleOCR (v6 medium) | Docling+RapidOCR torch (v6 small) | RapidOCR (v5 mobile) | EasyOCR |
|---|---:|---:|---:|---:|
| `d4_limpio` (**control**) | **0,00** / 0,00 | 0,00 / 0,00 | 1,17 / 0,50 | 0,50 / 0,50 |
| `escaneado_d4c` | 0,67 / 0,00 | 22,99 / 22,48 | 15,60 / 11,91 | 15,10 / 13,76 |
| **`escaneado_d4`** | **19,30** / 18,46 | **36,91** / 36,24 | **41,78** / 38,59 | **61,41** / 59,56 |
| `escaneado_d4e` | 70,97 / 70,47 | 88,59 / 88,42 | 92,45 / 92,11 | 73,32 / 72,32 |

**Completion: three engines in the band 15–60 % and 17,6 between the first and the second.** **And control matters** —`d4_limpio` comes to 0,00–1,17 %—: **all that is measured comes from degradation, not from the design of the page.**

**Two reusable design decisions, and the second part explains the d3 'interruptor':**

1. **Four font sizes on the same page** — 24 / 13 / 11 / **7 pt** (19,3 px of body to 200 dpi) — to produce failure **graduate**.
2. **A reference of 610 characters, which quantifies the CER to 0,16 points by character compared with 1,27 of the 79 d1-d3.** **With 79 characters may not have gradient even if the document has.**

**And the criterion "attack the acknowledgment, not the detector" is MEASURED with cash count: PaddleOCR detects 12 of 12 linens `escaneado_d4` and yet come 19,30 % of CER.** The four lines of the 7 pt are **detected and transcribed as garbage** (58,69 % of CER in that block compared with the 1,60 % the opposite of d3, where the failed engines recovered the headline and **they didn't emit anything** of the body.

**The old metric is blind to the tilds, and now you know how: 155 hidden error characters 28 cells, half 5,54, maximum 23.** RapidOCR **he doesn't get one of the 35 accentuated characters** of `d4` and `ocr_eval.py` gives it to him 38,59 % instead of 41,78 %. **The 296 cells of `ocr-ppp-nativos.md` remain valid for what they measure** —his reference doesn't have a single tilde—, **but can't be extrapolated to Spanish.**

#### PaddleOCR asymmetry, RESUELTA — and was none of the three candidates

**MEASURED** (`bench/corpus-d4.md` §7). Refuted one to one: **(1) model size** —the **same** PP-OCRv6 small da **3,80 % in PaddleOCR and 75,95 % in RapidOCR** on d3—; **(2) the language of the acknowledgment** —in v6, `lang="es"` and `lang="en"` solve the **same pair of checkpoints** and give identical output character to character—; **(3) the language of the detector** —in v6 there **one single detector, `multi`**—.

> **The cause: RapidOCR normalizes PP-OCRv6 with `mean=std=0,5` when the `inference.yml` that Baidu distributes with the model declares the statistics of ImageNet** (`[0,485, 0,456, 0,406]` / `[0,229, 0,224, 0,225]`).
>
> **A/B causal, same checkpoint: normalization only is valid 64,6 CER points in d3 (75,95 → 11,39); the post-process only, 0,0; the two together reproduce the figure of PaddleOCR exactly (3,80 %).** With cash count, the detector passes from finding **1 line of 3 to 3 of 3**.

**Four consequences:** the explanation “is model limit, v5 mobile versus the medium» **it's overwhelmed**; **Docling inherits the defect** and is corrected from the outside; **is the cheapest correction measured in the project — six numbers per 72,2 CER points—**; and leave one **general rule**: *when the engine and model come from different projects, it is necessary to check that the preprocessing that the engine applies is the one that declares the model configuration file.* Same kind of failure that `onnxruntime-gpu` falling to CPU in silence: **nothing makes mistake, it only gets worse.**

**And with that correction, the choice of engine changes: a single motor covers the entire corpus.** RapidOCR ONNX with PP-OCRv6 small da **0,00 / 0,00 / 0,00 / 3,80 / 18,62 %** on pathological, d1, d2, d3 and d4, **wins PaddleOCR in four of the five rows, starts in 3,7 instead of 18,4 and works on CPU** (0,32–1,18 s/page, ×2,3–3,8 about the GPU; PaddleOCR is ×9,8–13,8, up to 5,42 s). *The exception is d3, where PaddleOCR wins for **1,27 points — a character on 79**. It's not a basis for a switching rule.*

#### The roof of the dpi rule passes from relative to absolute — MEASURED (`corpus-d4.md` §8)

On `escaneado_d4` (**200 native dpi**), go up **280 dpi (= ×1,4)** **worsens PaddleOCR 19,30 % to 36,24 %** and RapidOCR corrected 18,62 % to 28,86 %. **The plateau ×1,4 was measured over d3, 100 native dpi, and was partly an artifact that all the old corpus were out of 100–200 dpi.** What you decide is not the factor but the **the size in pixels that arrives at the detector**. Proposal: `clamp(nativos, 100, 200)` — **ceiling absolute**, that **does not violate any existing and relative measurements yes `d4`.**

#### And when the curve was sweeping, the absolute ceiling also fell: **There's no GLOBAL dpi REGULAR** — MEASURED (`bench/ppp-y-normalizacion.md` §2, 21/08 14:00)

**17 dpi points over `escaneado_d4` with seven engine configurations, plus `d3`, `d4c`, `d4f` and `patologico_escaneado`. Medium of n=9, GPU, set device. The three candidate units fall one to one:** the **absolute dpi** (`d3` it breaks 160; `d4c`, `d4f` and the pathological do not break 400), the **factor on native** (PaddleOCR breaks in `d4` to ×1,4, in `d3` to ×1,6 and **never** in `d4c` nor `d4f`) and the **width in pixels** (`d3` it breaks 1 035 px; `d4c` it doesn't break 2 070).

**The experiment that decides, 24 cells:** the **JPEG** of `escaneado_d4` repackaged in three pages 100, 200 and 400 native dpi da, **to the same 200 dpi**, CER **19,13 / 19,63 / 36,24 %**; **the same pixels match the hundredth**, 12 exact couples.

> **The ppps are not a document property that the OCR can use: they are a division between the pixels that are there and the size that the PDF says has the page. A rule written in dpi is written in the wrong drive.**

**The answer is the fourth candidate: the rule is.** Seven configurations on the same document give optimal between **×0,50 and ×1,80** (×0,88 Docling+R6 · ×1,00 RapidOCR+R6 · ×1,25 PaddleOCR · ×1,60 Docling without correcting · ×1,80 EasyOCR). **And about `escaneado_d3`, to ×1,4, the same file is safe for PaddleOCR (3,80 %) and catastrophic for RapidOCR+R6 (2,53 → 46,84 %).** The mechanism is probe in implementation: **`Global.max_side_len: 2000` makes it above 233 dpi RapidOCR receives the identical array; PaddleOCR does not crop.** *(Deducting it from the PaddleX code did not do the opposite, and his report published it as his own mistake: it is "to sound in execution, not to deduce" again.)*

> **The consequence of architecture: the choice of dpi belongs to the ENGINE DAC ADAPTER, not the orchestrator.** It's a parameter of the engine, of the same range as `Det.mean`. **If you stay in the orchestrator, each new engine inherits in silence the ppps that convinced another** — what happens to Tesseract today, to which the old rule assigns 100 dpi over `escaneado_d2` and **it's hard 32,10 points**.

**What remains as a global rule is VRAM, not precision:** sweep up to 400 dpi with **one page** took him **PaddleOCR to 11 942** and **EasyOCR to 12 037 of 12 288 MiB, without making mistake**. **The cost of not putting limit is 10 GB.**

#### The normalization of RapidOCR, validated — and with a bad side — MEASURED (`bench/ppp-y-normalizacion.md` §3)

**On `PP-OCRv6 small`, 15 documents and=9 —including four gold standard rasterizations—: 6 improvements, 9 empathy, 0 worsening**, up to −72,15 points. **Docling: 7 of 7, four big improvements, zero regressions and zero time cost**, corrected from the outside `RapidOcrOptions.rapidocr_params`.

**But the worst cases were searched and found: 12 of 42 cells of the ECEORAN screening**, with **+42,50 points `PP-OCRv4 mobile` on `tipico_texto` gold standard — a clean document—**, +16,45 and +13,60 in `PP-OCRv6 tiny`, and 4 of 15 worse cells in `PP-OCRv5 mobile`.

> **Disadjustment is universal; harm is not.** The **eight** `inference.yml` which Baidu distributes, from PP-OCRv3 to PP-OCrv6, **declare ImageNet**, and `rapidocr/config.yaml` applicable `0,5` at eight. **But only `PP-OCRv6 small` it sinks for it: the obvious hypothesis is false 7 of the 8.** **Return to the model what your own configuration file declares is a hypothesis, not a solution — you have to measure it by checkpoint**, and that's why he enters FileX **as a table by checkpoint, not as a global engine adjustment**.

#### And there is quality CCR without card — ACTION (`bench/verificador-ghostscript.md` §5)

The **Tesseract Embezzled in Ghostscript 10.07** gives **0,0 % of CER in pathological, d1 and d2 to native dpi `spa`** —like the GPU route—with **VRAM 0** and **cold load 122 ms compared with 3,4–17,3 s**. **In d3 he fails to hallucinate (165,8 % of CER):** a mode of failure **qualitatively different** of the GPU engines, which return little text. **For a CLI that converts a file and ends, the load in cold ES the cost**, and there the difference is **28× to 142×** in favor of the CPU. *(Royal Distribution Cost: Ghostscript brings the engine but **not language data** — 2-4 MB per language.)*

#### The eighth verification fault, and is the first that the contract does not catch — MEASURED

**`resvg 0.46.0` rasterizes a SVG with two text blocks and returns `rc=0`, a valid signature PNG and the exact geometry requested, and without a single letter** (`bench/aristas-nominales.md` §8.2):

| Rasterizer | Bytes | Geometry | **Ink in the text band** | Total ink | rc |
|---|---:|---|---:|---:|---:|
| Inkscape (container)) | 13 456 | 400×200 | **14,02 %** | 13,38 % | 0 |
| **resvg 0.46.0** | 8 973 | 400×200 | **0,00 %** | 8,78 % | **0** |
| `magick` 7.1.2 (Windows) | 8 628 | 400×200 | **15,07 %** | 13,39 % | 0 |
| `magick` (debian container) | — | — | — | — | **1** |

**Sign correct · correct flows · declared properties coherent · order = obtained. The four points of the contract approve it.** The only thing that can tell is in `stderr` (`No match for '"DejaVu Sans", sans-serif' font-family`) — and the container **has 153 installed sources**: it's not a source problem, it's that build doesn't solve families.

> **This binds the differentiation not 1 with precision and does not invalidate it.** The contract judges **the statement** of the output; the **content that disappears without leaving any trace on any property declared** it just looks **comparing the output to the entrance**, I mean, in fidelity. ~~**PENDING** the rule that would catch him~~ — **IMPLEMENTED 21/08 at 14:00, and with two surprises.**

##### The rule I9 and the family of `resvg` — MEASURED (`bench/contrato-quinto-punto.md` §4, §5)

**I9 discrimination 6 of 6 with binary margin:** `resvg` **0,00 %** ink in the text band compared with **20,01 %** (Inkscape) and **23,61 %** (`magick`), without a false positive in three controls and without adding a warning 53 gold standard outputs.

**First surprise: it costs 32–59 ms to 400×200 and 2 454 ms to 1920×960. The estimate of "the order of 26 ms” is short ×94.** And that's where it comes from **a refutation of a project design constant**: *«to verify in process, not with subprocesses»* **it is not transferred to read** — `magick` makes the same measure **138 ms** where the reader is in process **2 834**, and **the crossing point is at ~0,1 Mpx**. It's still true for headers, where the factor is **145× in favour of the process**. **It's two regimes.**

**Second surprise: `resvg` it wasn't an isolated case, it's a family of at least five members** —SVG without fonts, video with correct packaging and all black (**5,39 dB**, and alone `aviso`), PDF of rastered text, CSV→JSON losing a column, and audio with a silenced channel—. **The contract catches one, I9 another, and one still doesn't cover:** the silenced channel towards a destination **with loss** (the same failure to FLAC does catch him A4). **Coverage depends on destination, not failure.**

> **And the binding that the project had written—the contract judges the declaration; the content that disappears needs fidelity—is CONFIRMED, with precise formulation:** *the contract catches the loss when the lost content is **declared in metadata** —rows, head of a CSV, tracks, pages—because the probe reads them for points 2, 3 and 4; needs fidelity when the content **only exists as pixels or as samples**.* **The question was raised as a possible excuse and the measurement confirmed it as architecture:** the price is **three orders of magnitude**, and **the member whose content is declared — the CSV — is caught by the contract and not fidelity**.

**And there's a sixth candidate, found by another agent and another way** (`bench/invocacion-aristas.md` §4.1): this ImageMagick is **Q16-HDRI and write the crudes to 16 bits/channel**; rereading a `.rgb` with `-depth 8` **no fault**, delivery **the exact geometry requested** and **pixels rubbish**, and **pass the four points of the contract**. **Two independent tracks reaching the same pattern** is what makes him anecdote in kind of failure.

##### And the fifth point is implemented, with a cost that reorders a priority — MEASURED (imdem §2, §3)

**Costs 0,047 ms, the +11,0 % of the contract, and enters the hot road — but only with R18:** without disposable work directory, about a directory of **1 000 files**, costs **3,66 ms, ×8,6 the entire contract**. **R18 stops being hygiene and becomes a cost requirement.** **Positive False on the gold standard: Zero**, with the 39 orders removed.

> **And its honest cost is a change of nature: without census, 49 of the 53 outputs come down from `ok` to `ok_parcial`.** It's not a false positive: **point 5 is the first contract that is not verifiable at a later time.** **Verification has to live within conversion, not to be a later step.**

**And a note of portability that goes with the table:** `magick svg → png` **works on the ImageMagick of Windows and fails (rc=1) debian container**. The same edge, the same engine, the same version: **real in one machine and nominal in another.**

### 5.6 MCP — Cost in Context

| Metric | markitdown-mcp | docling-mcp |
|---|---:|---:|
| Tokens returned (PDF of 60 pages) | **85 259** | **36** |
| Percentage of a window 200 K | 42,6 % | 0,02 % |
| Small paper | 56 | 32 |
| Explanatory tools | 1 (79 tokens) | 19 (5 280 tokens) |
| Tools with the group `conversion` | — | 3 (880 tokens) |
| Cold opening → warm | 2,3 s → 55 ms | 13,3 s → 2,0 s |
| Annotations `readOnly`/`destructive` | ❌ empty | ✅ 6 and 2 |
| Confine routes | ❌ back `win.ini` | ⚠️ only by format |
| Lock URLs http | ❌ SSRF | ✅ |

### 5.7 Face to face: SnapOtter compared with ConvertX (96 real conversions)

| Test | SnapOtter | ConvertX |
|---|---|---|
| Coverage of the matrix | **18/19** | 15/19 |
| `png→avif` | ✅ Actual AVIF, 3 137 B | ❌ **PNG renamed, 42 855 B** |
| MKV with 2 audio tracks | ❌ loses one, in silence | ❌ loses one, in silence |
| TIFF 16 bits, 72 MB | ❌ degraded to 8 uninformed bits | ✅ **preserves the 16 bits** |
| CSV with BOM and quotation marks | ✅ impeccable, consumes the BOM | ❌ impossible: `dasel` broken |
| Calculation sheets | ✅ yes | ⚠️ it works, but it doesn't offer it |
| PDF→image | ✅ 150 dpi | ⚠️ 72 fixed dpi |
| Audio to 192 kbps | ✅ respect the order | ❌ delivery 64 kbps |
| OOM with 72 MB | ✅ held | ✅ held |

> **Warning about the times:** Docker's VM has **2 vCPU and 1,9 GiB** (deliberate decision of the user in his `.wslconfig`). The times **only worth comparing one competitor to the other**, never against the natives **9,2×** in the same conversion and cold start dominates **53×**, so any less difference of ~2× it's noise.

### 5.8 Native reference — the gold standard

39 conversions with native FFmpeg, ImageMagick and Ghostscript, with **46 rules of regression** and **17 losses catalogued** in `bench/salidas-referencia/referencia.json`.

- **`ffmpeg -i entrada.mkv salida.mp4` discards the second audio track in silence.** With `-map 0` both of them go out, with `-map 0 -c copy`, identical bit to bit. **MP4 supports several tracks: it is usage failure, not format.** The two competitors fall exactly into it.
- **The TIFF 16 bits DO NOT lose depth as you pass to PNG**: ImageMagick keeps the 16 bits, MRI 0, the 11 935 622 unique colors intact. A competitor who delivers 8 bits commits a quantifiable failure (PSNR 59,0 dB, 9,8 millions of tones discarded).
- **AVIF with loss of degrades alpha channel** (46,0 dB) and convert an alpha 100 % opaque in 0,9939–0,9998; **WebP with loss leaves it accurate**.
- **ImageMagick flatters transparency on black**, not on white. That JPEG loses the alpha is inevitable; that the bottom goes black is not.
- Ghostscript `pdfwrite` retains the text with identical sha256; rasterize destroys it (180 → 0 characters).

**Four test design pitfalls, as valuable as the results:**

1. **The "trivial alpha" falsees the test.** `tipico.png` declares alpha channel but is entirely opaque. The correct rule only requires conservation if `min(alfa) < 1,0`.
2. **Less size oriented better conversion.** The GIF with generic palette weighs a 35 % **less** that's good.
3. **Opus force 48 kHz** and convert 8,000 s in 8,0065 s: all tolerance below ±10 ms marks as failure a correct conversion.
4. **`txtwrite` emits garbage 1–3 characters** in PDF without real text: the threshold must be ≥10 characters, no >0.

*(Notice of instrumentation: `magick compare -metric SSIM` returns **0 for identical images** in this build — behaves as a dissimilarity. All the figures are supported by PSNR and RMSE.)*

---

## 6. Security audit

### 6.1 Comparison by dimension

| Repo | No shell | Sanitation of routes | Resource limits | Isolation | `policy.xml` own | Auth by default |
|---|---|---|---|---|---|---|
| gotenberg | ✅ | ✅ **UUID** | ✅ pool + queue | ✅ `Setpgid` | ❌ | ❌ **critical** |
| transmute | ✅ | ✅ `validate_safe_path` | ⚠️ | ⚠️ | ❌ | ⚠️ |
| ConvertX | ✅ `execFile` | ⚠️ | ⚠️ batches, default 0 | ❌ | ❌ | ⚠️ |
| SnapOtter | ✅ | ⚠️ | ⚠️ 6 topes with default 0 | ✅ `-dSAFER` | ❌ **it weakens** | ✅ |
| Stirling-PDF | ✅ | ⚠️ | ❌ **config ignored** | ⚠️ | ❌ **it weakens** | ❌ **critical** |
| morphos | ❌ **`bash -c`** | ⚠️ accidental | ❌ | ❌ | ❌ | ❌ |

### 6.2 The three systemic patterns

1. **The shellless invocation is resolved; the ImageMagick configuration is not approved by anyone.** Five out of six use an array of arguments, but **none distributes `policy.xml` own**, and two (Stirling-PDF and SnapOtter) **they weaken it by `sed`** reopening PDF/PS/EPS to the Ghostscript delegate, without adding limits in return.
2. **The failure failure is not "faltan limits" but "the limits exist and are worth zero"".** SnapOtter: six default caps `0`. ConvertX: `MAX_CONVERT_PROCESS=0` documented as "limited". Stirling-PDF: static field without setter → the whole configuration is ignored in silence. **A limit that seems set and is not worse than not having it.**
3. **What they've already solved is worth more than their faults.** 16 patterns to copy, led by the renamed UUID of dripenberg.

### 6.3 What FileX has to invent

**None of the six receives a file system path**: all receive an HTTP upload and write them the file. **FileX will receive arbitrary routes from a LLM.**

> **MEDIA Corrigendum (21/08/2026).** Here it was said that the white root list "we need to design it from scratch». **It is true for the six orchestrators and false for the MCP ecosystem:** `modelcontextprotocol/servers/src/filesystem` resist **28 of 29 measured vectors** and his porte to Python is ~1 day. **Correction is partial:** what already exists is the **containment of routes**; they're still FileX's own work **the message opaque** (no reference does), **the confinement against external processes** —that is the real window, of minutes, because who reads and writes is FFmpeg—and **content hostile**. The **18** rules, with your evidence, in `PLAN-ORQUESTADOR.md` §4.6 — **the 18.a, measured 21/08: a disposable work directory per conversion, because there are engines that write in `cwd` of the process.**

**Three findings change gravity with a nonhuman caller:**

- That the caller chooses engine passes from rarity to **direct vector**.
- Overwrite ceases to be trivial: **an agent that reinstates is the normal case**.
- The stack traces stop being just leaking information: **the `stderr` raw enters the context of the agent and can direct its next action**. Watched live: docling-mcp responded `pip install openai-whisper` to model.

---

## 7. Decision of architecture

### 7.1 From zero or on a basis

**Asymmetric hybrid: own core, all other reused.**

| Candidate | Why not as a base |
|---|---|
| SnapOtter | AGPL + CLA + `packages/enterprise` owner. 100+ commits/month make unsustainable a solo fork. It is UI-first; FileX is agent-first |
| ConvertX | AGPL. And your dispatch is just what needs to be done |
| Stirling-PDF | Just PDF, Java, MCP payment |
| VERT / morphos | Parados or abandoned |
| gotenberg | It is not a universal converter: it is an excellent dependency |
| **transmute** | **The only viable (MIT), but it is a CLI-free web API, without MCP, without watcher and without GPU** |

From transmute you take your **conceptual core**, tested and permissive: the record for reflection with `can_register()`, the `ConverterInterface`, and niche adapters. What to write about zero is precisely what **nobody has**.

### 7.2 Language: Python first, with the sidecar from the day 1

```
filex (CLI / MCP / watcher / API)      <- Python, proceso único y persistente
  |
  +-- registro + grafo de conversión   <- el núcleo propio
  |
  +-- motores externos                 <- execFile: ffmpeg, magick, soffice, pandoc...
  |
  +-- sidecar IA                       <- proceso Python aparte, modelos en VRAM
        docling + RapidOCR(torch) / faster-whisper
```

1. **The ecosystem that matters is Python**: Docling, RapidOCR, faster-whisper, PyMuPDF, Pillow, DuckDB. All the hollow 4 he lives there.
2. **The reusable base (transmute) is already Python** and it's MIT.
3. **Separate sidecar is not optional in any language**: SnapOtter isolates it because *"torch/CUDA reserve huge virtual space"*.
4. **Debt is tied up**: if the CLI startup is disturbed, the dispatcher — a few hundred lines — is rewrite in Go, leaving the sidecar intact and adapters.

*Of the seven orchestrators analyzed, **none** is Rust (two Go, two TypeScript, one Python, one Java, one Svelte): reuse code and choose Rust throw in opposite directions.*

### 7.3 Design rules derived from evidence

| Rule | Evidence |
|---|---|
| **Graph directed at cost per arista** and Dijkstra | Solve the priority bug of ConvertX. ~~2,93× coverage~~: **1,93× with the engines installed, and only the 31,9 % of the multi-high paths gives acceptable output.** The value is to choose the first step |
| **Compulsive verification contract after each conversion, with FOUR Points** | He would have caught the `.avif`-that-was-PNG, lost track and bit degradations/dpi/bitrate. **The fourth point — ordered compared with the obtained — also catches the unsolicited re-dimensionate, which the other three do not see** |
| **Verify by reading headers in process, not with `ffprobe`** | 0,372 ms compared with 54,06 ms: **145×**. With subprocesses, in 15 of 39 warrants verify costs more than converting |
| **Read the dpi of the source before rasterizing; do not oversample** | A ×2 of interpolation led PaddleOCR to 2,5 % to 75,9 % of CER, and 12 025 MiB de VRAM |
| **`stdin=DEVNULL` + non-interactive flags in all subprocess** | FFmpeg without `-y` inherited the JSON-RPC pipe and hung the entire MCP session: 1,4 s with `-y`, infinite without him |
| **All long operation returns a `job_id` when you start** | A clip from 5 he's overwhelmed 900 s timeout **with the conversion already finished well on disk** |
| **An alternative resource without verification is worse than not having it** | Converts an honest failure into a silent one: literally what happens to ImageMagick within ConvertX |
| **Record for reflection with `can_register()`** | Only 4 of ~12 engines present in this machine |
| **Sounding capacities in execution, not deducting them** | `av1_nvenc` listed and not working |
| **Verify `torch.cuda.is_available()` on each startup** | `pip install surya-ocr` twist CUDA without a single mistake |
| **Check `session.get_providers()`, no `get_device()`** | onnxruntime says `'GPU'` while running on CPU |
| **From the registration the `enum` parameters, NOT the tools** | «A new engine = a tool» is the mechanism that produces the **27 flat tools** of `video-audio-mcp` (7.964 catalog tokens). The four tools are written by hand |
| **MCP returns route and metadata, never contained — in any encoding** | ~2 400× and the binary actually appears as **base64 inside a `TextContent`**: 71 → 6.218 tokens with a booleano |
| **Catalog budget in TOKENS, not in tool number** | The cost per tool varies **×11** (79 → 875) according to its parameters surface: **≤1.200 tokens** for the four |
| **LRU registration of models arranged by VRAM + TTL** | SnapOtter doesn't manage VRAM at all |
| **Filter by `language_probability`** | Whisper hallucinating `Thanks for watching!` on a pure tone |
| **White root list, deny by default** | None of the six solves it; markitdown returned `win.ini` |
| **Distinguish inevitable loss of engine failure** | 17 losses listed in the native reference |

### 7.4 Construction order

1. **Registration, graph and CLI** with FFmpeg and ImageMagick — **75 % of the coverage of formats with two engines**.
2. **NVENC** with capacity-building and degradation to CPU. 8,4× in HEVC, almost zero cost.
3. **Post-conversion verification contract.** Without him, all the above can lie.
4. **MCP layer of four handwritten tools, with the `enum` generated from the registry**, backing route and metadata.
5. **Gotenberg in Docker** for the→PDF, avoiding installing LibreOffice on Windows.
6. **AI sidecar**: faster-whisper (`distil` ≤30 s, `large-v3` above) and Docling with RapidOCR in `backend="torch"`.
7. **Local HTTP Watcher and API**, thin surfaces on the same core.

The steps 1 and 2 they already exceed in coverage and speed at all analysed except in OCR and ophthalmatic.

---

## 8. Backup material

| Path | Contents |
|---|---|
| `informe-filex.html` | Navigable report (published as Artifact) |
| **`RESULTADOS-MCP.md`** | **Results of the 6 reposses `mcp-refs/`**: the binary case, the measured catalogs, the 15 rules of confinement (**extended to 18** in `PLAN-ORQUESTADOR.md` §4.6), and **7 corrections to this document and to this document `PLAN-ORQUESTADOR.md`** (status of implementation in your §12) |
| **`bench/coste-verificacion.md`** | The price of the differentiation 1: cost measured, the 4th point of contract and the 17 % of false positives of the first version |
| **`bench/fidelidad-caminos.md`** | 69 multi-high roads executed and classified; proposed cost function |
| **`bench/ocrmypdf.md`** | OCRmyPDF discarded as preprocessor, and dpi device that invalidates the d2/d3 OCR marks |
| **`bench/sdk-mcp-capacidades.md`** | Roots, the disappearance of Tasks and the restriction `mcp>=2.0.0` |
| **`bench/confinamiento-multimedia.md`** | The MCP attacked multimedia: origin of the rules R16 and R17 |
| **`bench/aristas-nominales.md`** | **The 50,5 % of nominal edges** with its method (semi-edge census + stratified sample), the PDF stratum to 3,0 %, the **fifth contract point**, the case `resvg` and the 5 of 7 `no_evaluable` closed in container |
| **`bench/corpus-d4.md`** | **`escaneado_d4`**, the real cause of PaddleOCR asymmetry, the absolute dpi roof and the two CPU/GPU refutations |
| **`bench/verificador-ghostscript.md`** | **Ghostscript's GPUless OCR**, `min(alfa)` of TIFF/GIF/Adam7, V2 and its cost, `P9` against hallucination *(refuted after)*, and the second noise witness |
| **`bench/ppp-y-normalizacion.md`** | **The barren dpi curve (17 points) and refutation of the three candidate units**; the **`k` per engine** and why the choice goes down to the adapter; the internal top of each detector is probed in execution; and **validation of normalization by checkpoint**, with its 12 worsening |
| **`bench/invocacion-aristas.md`** | **The 18,8 % of the 50,5 % that was invocation** and its three categories; raw and four external data; `imagen → pdf` with density adjusted to page; **complete census of Ghostscript and Gotenberg 3,1 %**; and the **cost of integrating `qpdf` and `tesseract`: 8 lines, 28,1 s, +50 MB** |
| **`bench/contrato-quinto-punto.md`** | **The fifth point implemented and measured** (+11,0 % with R18, ×8,6 without him, and **non-verifiable to posteriori**); **the rule I9** and its real cost; **the family of five members**; **`P9` refuted with your measured substitute**; the switch V2; and **the failure of the probe itself `_gs_texto`** |
| `analysis/00-mcp-componentes.md` | 90 MCP components → verdict, with `fichero:línea` |
| `bench/mcp-refs-multimedia.md` | The binary case executed: what returns a MCP after converting |
| `bench/mcp-refs-confinamiento.md` | Road Attacks, orac of existence, TOCTOU, and rules R1-R15 (R16 and R17 in `bench/confinamiento-multimedia.md` §6; **R18 in `bench/aristas-nominales.md` §5.2**; the **18** together, in `PLAN-ORQUESTADOR.md` §4.6) |
| `analysis/` | 24 documents: one by repository plus 6 cross-cutting |
| `analysis/00-seguridad.md` | Audit of the 6 orchestrators (911 lines) |
| `analysis/00-sidecar-protocolo.md` | SnapOtter sidecar dissection (425 lines) |
| `analysis/00-matriz-formatos.md` and `-ampliada.md` | Matrices extracted from the code |
| `analysis/00-hueco-multisalto.md` | The Graph Calculation |
| `analysis/00-mcp-patrones.md`, `00-gpu.md`, `00-licencias.md`, `00-decision-filex.md` | Transversal |
| `bench/results.md` | Cold start and first measurements |
| `bench/gpu-fase1.md` | NVENC, VRAM, whisper, docling |
| `bench/gpu-fase2.md` | The three OCR engines and the whisper threshold |
| `bench/competidores.md` | Face to face, 96 conversions |
| `bench/referencia-nativa.md` | Gold standard and 46 rules of regression |
| `bench/mcp-ergonomia.md` | Cost in context and 16 MCP rules |
| `bench/docker.md` | Entourage of competitors |
| `bench/lib/harness.sh` | Measurement harness with GPU lock and clean labeling/SUCIA |
| `repos/` | 22 cloned repositories (2,2 GB) |
| `corpus/` | Test files in 5 categories: 3 hard variants of OCR (`d1`-`d3`) **more the family `escaneado_d4{,a,b,c,e,f}`, six PDFs 200-240 native dpi with accented Spanish**, with `corpus/pdf/MANIFIESTO-d4.md` |
| `.venv-ai/`, `.venv-paddle/`, `.venv-mcp-md/` | Functional CUDA environments |
| `docker/` | Compose of SnapOtter (CPU and GPU), ConvertX and Gotenberg |
| `.mcp.json` | MCP configuration **project** (non-global) |

---

## 9. Changes in the machine

- **Changed SnapOtter Password** of `admin` to `<CONTRASENA-REDACTADA>`. It was mandatory: return `403 MUST_CHANGE_PASSWORD` all your APIs.
- Five Docker containers lifted: SnapOtter (1349), ConvertX (3100), Gotenberg (3200), more Postgres and SnapOtter Redis.
- Three virtual environments created in the project. No global installation.
- `.mcp.json` of project created. **Claude Code's global configuration was not touched** (0 mentions).
- Consumption of disk: ~2,2 GB of reposses, ~20,6 GB of Docker images (in **C:**, not in D:), ~10 GB of environments and models.
