# FileX architecture and implementation plan

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/PLAN-ORQUESTADOR.md)

This design document records the implementation decisions and evidence available on 19 August 2026. **Review of the 03:30 of the 21/08** — integrated `bench/verificador-fidelidad.md`, `bench/mcp-cabos-sueltos.md`, `bench/saturacion-herramientas.md` and `bench/ocr-ppp-nativos.md` in §4.2, §4.4, §4.5, §4.6, §5.1, §5.3, §6 and the milestone 6 (`bench/consolidacion-21ago.md`).

> **Review of the 10:00 of the 21/08** — integrated `bench/verificador-ghostscript.md`, `bench/aristas-nominales.md` and `bench/corpus-d4.md` in §4.1, §4.2, §4.5, §4.6, §5, §6, §7 (milestones 1 and 6), §8 and §9. Details in `bench/consolidacion-2-21ago.md`. **Three things change the design and not just the documentation:**
>
> 1. **The contract wins a fifth point** —«did the engine write out of what was declared?"—and the confinement became **a disposable work directory**, not just a valid route (§4.2, §4.6 R18).
> 2. ~~**The roof of the dpi rule passes from relative (×1,4) a ABSOLUTE (200)**~~ — **Refuted at 14:00. See below.**
> 3. **The standardization of the RapidOCR detector is set by hand** (six numbers): worth **72,2 CER points** and with her **a single motor covers the entire corpus and works on CPU** (§4.5, milestone 6). **Killed at the 14:00: it's just safe about `PP-OCRv6 small`.**

> **Last revision: 21 August 2026, 14:00** — integrated `bench/ppp-y-normalizacion.md`, `bench/invocacion-aristas.md` and `bench/contrato-quinto-punto.md` in §4.1, §4.2, §4.5, §4.6, §5, §6, §7 (milestones 1, 3 and 6) and §9. Details in `bench/consolidacion-3-21ago.md`. **Four things change the design, and the first CORRIGE to the previous review:**
>
> 1. **There is no GLOBAL dpi RULE: there is one by motor, and therefore the choice BLOWS TO THE ENGINE DAC ADAPTER** (§4.5). The dpi **they're not the unit** —24 cells show it—and **the two previous versions of this rule, the relative and the absolute, are refute**. Today is written on the wrong design site.
> 2. **R18 stops being hygiene and becomes COST REQUIREMENT** (§4.6): point 5 costs **+11,0 % of the contract** with disposable and **×8,6 the entire contract** without him.
> 3. **Point 5 is the first contract that is NOT verifiable after** (§4.2): without census, **49 of the 53 gold standard outputs drop to `ok_parcial`**. **Verification has to live within the conversion.**
> 4. **«Verifying in process always wins” has two regimes** (§4.2, §5): true to **headers** (145×) and **fake for pixels** — `magick` win **×20,5** to 1,8 Mpx, with the crossroads ~0,1 Mpx.
>
> **And a product consequence that can now be written:** **FileX can offer a 10,2 % more than ConvertX with exactly the same engines and without asking the user for anything** (§4.1).

> If you come from zero, read the sections 1, 2 and 3, and start with the milestone 1 section 7. The rest is a reference you will consult on the march.

---

## 1. What is FileX and what it was decided

**FileX** is a universal file converter, local-first, which is delivered as **MCP + CLI + folder watcher + local HTTP API**, about Windows with Docker/WSL2, taking advantage of a **RTX 3060 of 12 GB**.

Covers 12 categories: of↔PDF, markup, PDF operations, ebooks, normal and special images, video, audio, document→text for LLM, OCR, tabular data, and audio/video→text.

They've been audited 22 code level repositories and were executed on the real machine. The conclusion that governs all this plan:

> **Transmute code, dropenberg container, SnapOtter patterns, ConvertX engine table. No repository serves integer — that's why the kernel is written from zero.**

The core itself is exactly what **no one in the ecosystem has**: a conversion graph with road search, a MCP layer designed for agents, real use of the GPU, and mandatory check-out.

### Differencers

> ⚠️ **This list was re-evaluated twice.** After the execution phase, two gaps were weakened, one had to reformulate it, and **one came stronger than he was not here: mandatory check of the output**. After the second measurements (21/08/2026) **the multi-step was refuted as a holder** and the OCR **reopened**. The current version, with the separation between the measured and the pending, is in **`HUECOS.md`**. The following table is preserved because **order of construction of the §7 it doesn't change** — the milestone 3 was the verification contract, and now there are more reasons for it to be so.

| # | Hueco | Measured evidence | Cost |
|---|---|---|---|
| 1 | ~~Multi-salt graph~~ → **correct selection with explicit cost** | 0 of 7 orchestrators make search of the way. ~~**2,93×** coverage~~ **REFUTED when executed:** with the engines installed the multiplier is **1,93×**, honest gain **+32,7 %** (610 plausible pairs) and only the **31,9 %** of the multi-highway gives an acceptable output compared with the 54,5 % of a leap. `bench/fidelidad-caminos.md` | Low |
| 2 | NVENC in video | No orchestrator uses it. **8,4×** in HEVC, 2,7–3,0× in H.264 | Very low |
| 3 | MCP for agents | The roof of the sector in unrevocable conversion are **84 ⭐** (`video-audio-mcp`), that returns prose without metadata and with `isError:false` always. **~2 400×** difference in tokens between patterns | Media |
| 4 | OCR on GPU | All do on CPU. Solved: Docling + RapidOCR `backend="torch"`, **infrastructure cost zero** | Low |

---

## 2. State of the environment (verified, not assuming)

**Hardware:** RTX 3060 12 288 MiB, **compute capability 8.6**, driver 572.61 · 12 cores · Windows 10.

**Natively installed:** `ffmpeg` N-121159 (with `--enable-gpl --enable-libx264 --enable-libx265 --enable-cuda-llvm`), `magick` (ImageMagick 7.1.2 Q16-HDRI), `gswin64c` (Ghostscript 10.07), Node 22.23.2, Go 1.22.5, CUDA toolkit 11.2, Docker 29.4.3, WSL2 (Ubuntu), Python 3.11.9.

**NO installed:** vips, LibreOffice, Pandoc, Tesseract, qpdf, Calibre, Inkscape, DuckDB, uv, bun, cargo. **And there's no pack manager** (neither winget, no scoop, nor scoop) — so what is missing goes in container, not hand-installed.

**Tesseract Precision — MEASURED (21/08/2026).** The line above is **imprecise in the letter and correct in the effect**, and it is appropriate to know the three things separately:

1. **There's a `C:\Program Files\Tesseract-OCR\tesseract.exe`** (86 152 B, installation outside this project) **but he's not in the PATH** (`where.exe tesseract` he doesn't find it) and his `tessdata` he's got only one `eng` and `osd`. **It is not invocable: for FileX purposes, it is not.**
2. **Ghostscript 10.07 wears Tesseract and Leptonica compiled inside `gsdll64.dll`** — 122 appearances `tesseract` and 9 of `leptonica` in the binary, with compilation routes `ghostpdl-10.07.0\tesseract\src\…`. That's why `gswin64c` offers `-sDEVICE=ocr`, `hocr` and `pdfocr8/24/32` **without invoking any external binary**.
3. **But he doesn't have the language data:** zero `.traineddata` bass `C:\Program Files\gs`, and the device **failure `TESSDATA_PREFIX`** with `Tesseract couldn't load any languages!`. The operation of this machine today is an accident: two other programs (Tesseract-OCR and PDFgear) left `.traineddata` on the disk.

> **FileX gets the free OCR engine within a binary that you already use, but it must distribute `eng.traineddata`** (Apache-2.0; ~4 MB `tessdata_fast`) **and `spa` if you want Spanish, and set `TESSDATA_PREFIX` from the orchestrator himself.** It is not cost zero, but it is much less than requiring Tesseract installed, and fits with the rule of not installing handheld engines on Windows.
>
> **Two notices:** the language is chosen with `-sOCRLanguage=` (with `-d` flaw), and **OCRmyPDF can't take advantage of the embeby** — needs the binary `tesseract` I'm telling you, I'm telling the truth: `bench/fidelidad-caminos.md` §0.1.

**Virtual Environments of the project:**

| Path | Contents |
|---|---|
| `.venv-ai/` | torch **2.6.0+cu124** (CUDA: True), docling 2.120.3, faster-whisper 1.2.1, rapidocr 3.9.2, easyocr 1.7.2, onnxruntime-gpu **1.22.0** |
| `.venv-paddle/` | PaddleOCR with its own runtime CUDA (3,73 GB, isolated on purpose) |
| `.venv-mcp-md/` | markitdown-mcp (slated: `mcp~=1.8.0` is incompatible with `mcp>=2.0.0` of docling) |

**Containers lifted:**

| Service | Puerto | Credentials |
|---|---|---|
| SnapOtter | 1349 | `admin` / **`<CONTRASENA-REDACTADA>`** (changed: back `403 MUST_CHANGE_PASSWORD` all over the API) |
| ConvertX | 3100 | without login |
| Gotenberg 8.36 | 3200 | without auth |

**Important Restriction:** Docker's VM has **2 vCPU and 1,9 GiB de RAM**, by deliberate decision of the user in his `.wslconfig` (documented with comments). **Don't change it.** Consequences: The times measured within Docker are only worth comparing containers to each other, never against natives.

**GPU shared:** there is an active remote desktop session (Chrome Remote Desktop + AnyDesk). The 3D engine never lowers from the 10 % and it reaches peaks 50 %. **NVENC and NVDEC are free.** VRAM really available: **~8,7 GB of 12**.

---

## 3. The four-source rule, developed

### 3.1 Code → **transmute** (`repos/orchestrators/transmute/`, MIT)

Is the **unique orchestrator with permissive license and healthy architecture**. Here comes the log skeleton.

#### What to copy literally

| File | Lines | What does it bring |
|---|---:|---|
| `backend/registry/registry.py` | 303 | Self-discovery by reflection on subclasses, with `can_register()` |
| `backend/converters/converter_interface.py` | 113 | The base contract of all converters |
| `backend/compressors/compressor_interface.py` | 107 | Compressing is not converting: keeping the separation |
| `backend/core/media_types.py` | — | Standardization and aliases of MIME types |

The pattern of discovery, which is the heart:

```python
for _name, obj in inspect.getmembers(converters, inspect.isclass):
    if issubclass(obj, ConverterInterface) and obj is not ConverterInterface:
        if skip_unregisterable and not obj.can_register():
            continue          # el binario no está instalado: no se registra
        self.register_converter(obj)
```

**Why `can_register()` is not optional on this machine:** there's only one 4 of the ~12 installed ecosystem engines. Without self-exclusion, FileX does not start; with it, it starts with reduced capabilities and says it.

The interface to adopt (`converter_interface.py:15-113`):

```python
class ConverterInterface:
    supported_input_formats: set = set()
    supported_output_formats: set = set()

    def __init__(self, input_file, output_dir, input_type, output_type): ...
    def can_convert(self) -> bool: ...
    @classmethod
    def can_register(cls) -> bool: ...          # ¿está el binario disponible?
    @classmethod
    def get_formats_compatible_with(cls, format_type) -> set: ...
    @classmethod
    def get_quality_options(cls) -> set: ...
    def convert(self, overwrite=True, quality=None) -> list[str]: ...
```

#### What to adapt

- **`_get_preferred_converter()`** (`registry.py:209`) solves the preference between overlapping motors with an explicit list. **Replace it for the cost of arista of the graph** (section 4.1): the engine chooses it Dijkstra, not a table of preferences by hand.
- The record returns *a converter*; FileX needs you to return *a road*. It's the main structural change.

#### What to wear later (snitchen niche that no one else has)

In `backend/converters/`, and they're the reason transmute opens **category** but only the contribution +0,95 % pairs:

| File | Exclusive Category |
|---|---|
| `fonttools_convert.py` | Type fonts, full matrix 4×4 (ttf/otf/woff/woff2) |
| `pysubs2_convert.py` | Subtitles, 6×6, with MicroDVD FPS management |
| `pandas_convert.py` | Tabulars, 23→17 with `parquet`/`feather`/`orc`/`sqlite`/`dta`/`sav`/`xpt` |
| `email_convert.py` | Mail: `eml`/`msg` → 10 outputs |
| `ezdxf_convert.py`, `pkcs7_convert.py`, `tgs_convert.py`, `drawio_convert.py`, `archive_convert.py`, `cbz_convert.py` | Miscellaneous niches |

#### What do you do

Its frontend, its k8s layer and its web-oriented tail model. FileX is local-first.

---

### 3.2 Container → **gotenberg** (MIT, already up in `localhost:3200`)

**No ophthalmatic reimplementation→PDF.** Gotenberg solves it better and saves you to install LibreOffice on Windows without package manager.

- **132 extensions of LibreOffice** declared in `repos/orchestrators/gotenberg/pkg/modules/libreoffice/api/api.go`, compared with the 41 convertX. 55 are exclusive (StarOffice, Lotus, Visio, iWork, OpenDocument templates).
- **Keeps LibreOffice resident** instead of booting it on request — that is just what the cold startup measurements recommend.
- Verified with the corpus: CSV with BOM → PDF and HTML → PDF, both correct.

**Verified listings:**

- Declares **8 PDF/A profiles but only 4 are producible**; `pdfcpu`, `qpdf`, `pdftk` and `exiftool` they're wearing a haul `// Convert is not available in this implementation`. Do not trust your catalog: Sondea.
- Your extension list carries a `// FIXME: don't care` of their own authors and a mistake of years (`.fopd` next to `.fodp`, `api.go:839,842`). When I import it, **filter**.
- **No default authentication** about an endpoint that evaluates arbitrary JavaScript and makes of SSRF proxy. In localhost it is a assumeable; do not expose it.
- Slow start WSL2: the `--libreoffice-start-timeout` by default 20 s stays short (tarda 21,5 (s). Use **90 s** and `--libreoffice-auto-start=true`. It's already like that `docker/`.

**Also, copy three security patterns** (are the best of the whole):

1. **Renamed UUID**: the user's filename **never comes to `argv`**. This kills the whole class of injection bugs from root.
2. **Death by process group** with `Setpgid`: a hanging motor doesn't leave orphans.
3. **Pool with light and lined**, not stumbled by bats.

---

### 3.3 Patterns → **SnapOtter** (`repos/orchestrators/SnapOtter/`, AGPL + CLA — **do not copy code**)

SnapOtter already built the core hybrid + sidecar Python to which this plan comes on its own. It is the strongest independent validation of the design. **Copy patterns reading, never lines**: its AGPL contaminates and its CLA grants rights to a competing company.

#### Patterns to adopt

| Pattern | Where to read it |
|---|---|
| **Sidecar Python Persistent** with live process, not start by invocation | `packages/ai/src/bridge.ts:280` (`PythonDispatcher`) |
| **Back to the ephemeral process** if the dispatcher dies | `bridge.ts:648` (`runPerRequest`), logic `896-919` |
| **IPC by NDJSON in stdin/stdout, with the outgoing binaries of the pipe** — only travel routes | `ocr-runtime-dispatcher.ts:87` (hard limit 64 KB on request) |
| **Rotation without cutting requests on flight**: `beginDrain()` closes stdin only with empty tail, and the new candidate passes a real smoke test before the old drene | `ocr-runtime-dispatcher.ts` |
| **Isolate the IA process** because torch/CUDA reserve huge virtual space | comment `apps/api/src/lib/env.ts:70` |
| **Circuit cut**: 5 falls in 60 s → permanently deactivate | `bridge.ts` |
| **`-dSAFER` universal** in Ghostscript | — |

#### Your resignations, which are your advantage

- **OCR blocked on CPU by design**: `ocr-runtime-dispatcher.ts:1028-1040`, `validateReadinessResult()` **raises an exception** if `result.device !== "cpu"`.
- **He doesn't manage the VRAM at all**: zero proactive GPU memory queries throughout the repo. The five matches are *OOM detection regimen*. `nvidia-smi` only to read the name of the card.
- **Reload the weights in each call**: `packages/ai/python/dispatcher.py:290` run `exec(code, module_globals)` I just survive the import cache.
- Its memory caps are of RAM of the cgroup and **deactivated in hosts with GPU** (`hq-memory-gate.ts:32`).
- Your runtime from OCR **don't restart** after fault, no backoff or counter. **Don't replenish this by default.**

→ **FileX needs what SnapOtter doesn't have: a LRU record of models that are tied by VRAM bytes and with TTL inactivity.** With ~8,7 Real GB shared with the desk, is not a luxury.

---

### 3.4 Engines table → **ConvertX** (`repos/orchestrators/ConvertX/src/converters/`, AGPL — **only data, no code**)

Your formatting tables are **knowledge accumulated, no code**: which binary covers which family. That is reusable.

**The 20 sector consensus engines:**
`inkscape`, `libjxl`, `resvg`, `vips`, `libheif`, `xelatex`, `calibre`, `dasel`, `libreoffice`, `pandoc`, `msgconvert`, `dvisvgm`, `imagemagick`, `graphicsmagick`, `assimp`, `ffmpeg`, `potrace`, `vtracer`, `vcf`, `markitdown`.

**How to extract them:** parsear `export const properties = {...}` each `src/converters/*.ts`. **No length limit on the identifier** — a first extraction with `{1,12}` lose 7 long dialects of Pandoc (`markdown_strict`, `jats_articleauthoring`…). Canonical figures: **896 input formats, 503 output.**

| Engine | Inputs | Outputs | Exclusive | Without him he loses himself |
|---|---:|---:|---:|---|
| ffmpeg | 473 | 202 | **422** | all the audio and video |
| imagemagick | 245 | 183 | 78 | inherited image |
| graphicsmagick | 167 | 130 | 29 | TIF metadata and variants |
| vips | 45 | 23 | 17 | scientific image |
| libreoffice | 41 | 22 | 29 | of which he inherits |
| pandoc | 40 | 58 | 31 | academic markup |
| calibre | 26 | 20 | 16 | ebooks and comics |

**FFmpeg + ImageMagick cover the 75 % of the inputs.** That's why the milestone 1 starts with those two.

**Correct your table when importing it** — you're wrong in both directions:

- **Promise what you don't fulfill**: his `png→avif` with ImageMagick delivers a **PNG renamed** with "Done" status (magic bells `89 50 4E 47`). Your `dasel` is broken (sintaxis v1 against binary v2): **all** their data conversions are unreachable despite being declared.
- **Hide what you do know**: does not declare `xlsx`/`xls`/`ods`/`ppt`/`odp` because `libreoffice.ts` only records the family `text:` (lines 6 and 51), but forced by API uses `calc_pdf_Export` and produces a correct PDF.

**And don't copy your dispatch.** `main.ts:213-229`: the `break` it breaks only the inner loop, so it wins the **last** the converter that matches, not the first one `png→jpg` wins FFmpeg over vips and ImageMagick. It is the bug that the graph eliminates by construction.

---

## 4. Architecture of the core

### 4.1 Conversion Graph — the central part

- **Nodes** = formats. **Edges** = `(motor, coste)`.
- **Cost** = combination of estimated time, loss of fidelity, and if you preserve text/alpha/pists. **Not just connectivity.**
- **Dijkstra** choose the path.

Solve three things at once: the multi-high, the correct priority between overlapped engines (the ConvertX bug), and an explanatory message of "why can't you" — valuable when the questioner is an agent.

**Calibrate cost with real data** of `bench/salidas-referencia/referencia.json`: 46 rules of regression and **17 losses catalogued**, that distinguish *unavoidable loss* (the alpha when passing to JPEG *engine failure*. That distinction **is** cost function.

> **Except to respect, now MEASURED:** the 447 398 achievable pairs are a higher limit, not a promise of fidelity. A path of 3 steps that rasterize and destroy the text should score worse than "you can't".
>
> **The figures to be taken to implement** (`bench/fidelidad-caminos.md`, 69 runways): with the engines installed here the multiplier is **1,93×**, no 2,93×; of the 128 426 new pairs only **610 (0,48 %)** are plausible; **820 of the 1 599 pairs “ordered” have PDF as the only intermediate**; and **just the 31,9 % of the multi-high paths gives an acceptable output**, compared with the 54,5 % of a leap. **The value of the graph is charged in the first step — choosing the engine well — not in the chain.**
>
> **Derived rule:** the multi-step is offered, but **with the explicit cost and the reason for the rejection**; and the **repair edges** (OCR on the already rasterized) are worth more than most new paths. *(The «99,0 % of the recovered text» **non-reproduction**: reexecuted da **94,7 %** with standardized spaces **97,1 %** ignoring them. **It is not declared refuted, but NOT REPRODUCED**, because `fidelidad-caminos.md` does not publish its dpi, its OCR language or its similarity formula — `bench/verificador-ghostscript.md` §5.7. The correct order of magnitude is **94-97 %**, and most of the loss are **spaces, not letters**.)*

> ### The nominal edges rate, MEASURED — and what makes the graph (`bench/aristas-nominales.md`, 21/08/2026)
>
> **The 50,5 % of the declared edges that have been able to verify**, IC 95 % [48,2–53,0] on **62 487 edges (45,1 % of the population)**. About the entire population: **lower 22,8 %, central 48,6 %, superior 77,5 %**. **And the 50,5 % is explicitly a lower cot**, by three declared biases.
>
> **But the rate is NOT uniform — factor 18— and this is what needs to be brought to implementation:**
>
> | Group | Nominal | Read |
> |---|---:|---|
> | `ffmpeg` crossing families | **76,9 %** | declare `473 × 202` is to declare that a `.aptx` becomes `.gif` |
> | `ffmpeg` same family | 28,8 % | |
> | `imagemagick` same family | **4,2 %** | image against image: **the table is almost true** |
> | **edges playing PDF** (the intermission of the multi-step) | **3,0 %** [1,0–8,5] | **the stratum that the graphus actually uses is the most solid** |
>
> **The two facts go together or the number is pitfall.** `fidelidad-caminos.md` §1.3 measured that 820 of the 1 599 pairs “ordered” have PDF as the only intermediate; **if a ridge to PDF was nominal, half the thesis would fall, and they're not**. The «Pasalo por PDF» **is the only piece of the graph whose edges are held when they are executed**.
>
> **Three direct consequences for the graph:**
>
> 1. **Sound the map of abilities when booting, not reading tables.** The census **1 104 semi-edge** costs **9 min 35 s cold** and **decide the 45 % of the population of the**, because the edges are quadratic and the linear semiarists. **With that census, the term disappears «+50 by a nominal edge” `fidelidad-caminos.md` §5.2 proposed**: for the semi-edges no longer have to guess **∞ for the refuted** and a penalty only for the composition residue.
> 2. **The node can't be the format and the edge can't be a pair.** The minimum viable edge is **`(origen, destino, motor, parametrización, build)`** — see pitfall 14 of §6.
> 3. **`imagen → pdf` needs explicit density, always.** Eleven of the twelve degradations of the PDF stratum are the same rule of the gold standard: `P7 · 1 px → 1 pt: página absurda (1920 × 1080 pt = 677 × 381 mm)`. **It's not a rare case: it's the default behavior of that whole family of edges.**
>
> **And the 20 raw formats without header** (`rgb`, `rgba`, `yuv`, `cmyk`, `gray`, `bayer`…) it's the one **16,2 % of what ImageMagick declares to read and does not read** — flaws with `must specify image size` because the geometry **it's not in the file** and ConvertX invokes without `-size`. **O FileX saves geometry outside the file and passes it, or those 20 formats are deleted from declared catalog.** Declaring them and not being able to fulfill them is exactly the **silent failure** of `saturacion-herramientas.md` §8, and that is why the reported coverage is a security requirement (§4.4).

> ### The 50,5 % it's got a cotta: **the 18,8 % is invocation, not capacity** — MEASURED (`bench/invocacion-aristas.md`, 21/08 14:00)
>
> They reinvented **the 34 + 37 dead semi-edges and 118 nominal edges** of the sample —**census of judgements**, does not show new—with a declared invocation policy **before** of measurement and **with the same judge**, not to measure the judge instead of the invocation.
>
> **With the same engines, the same build and the same corpus, the low nominal rate 50,5 % to 41,0 %:** 5 930 edges of 31 533 yes, they exist and what failed was the order 95 % [16,8 – 21,3].
>
> | Category | Edges | % of the 50,5 % | What it means for the product |
> |---|---:|---:|---|
> | **With flag** | **3 226** | **10,2 %** | **automatic gain: you must not ask the user for anything** |
> | With user parameter | 2 704 | 8,6 % | demands a metadata channel |
> | Irrecoverable | 25 603 | **81,2 %** | no compatible track, or the encoder is not compiled |
>
> **What needs to be carried to implementation, in order of performance:**
>
> 1. **`-frames:v 1 -update 1` when fate is a unique image and the input has several frames.** Recover **13 of the 27** the edges of the residue `Error opening output files: Invalid argument` had **two cases** that the previous instrumentation did not separate.
> 2. **`imagen → pdf` needs density AJUSTED TO THE PAGE, not a fixed density.** `-density 150` removes the mark P7 and **continues to produce a A3 and a half** (325,1 × 182,9 mm). **Calculating density so that the image fits on the target page: 210,0 × 118,1 mm and 7 of 7 INTEGORY 6 of 6 degradations P7 they disappear.**
> 3. **The 20 raw data require AACTER data, not one:** geometry, **depth**, channels and intertwined. **17 of 20 revive**, but *(pitfall 23 of `CLAUDE.md`)* releer with `-depth 8` a crude Q16-HDRI **delivers the correct geometry and rubbish pixels, and passes the four points of contract**. **The three possible outputs remain: to ask the user, to save them in a sidecar when the FileX himself wrote the file, or to delete them from the catalog.**
> 4. **The roof of the 256 px of ICO:** `-resize 256x256> -define icon:auto-resize=…` recovers 7 edges. **ConvertX already has the special case in `ffmpeg.ts:702` and not in `imagemagick.ts`.**
>
> **And three probing rules that come out of errors from the report itself, each with its correction:**
>
> - **All capacity probing has to match SCRITOR and READY of the same engine.** `ffmpeg -i x m.rgb` use the muxer `rawvideo`, that **ignores the extension and blows the `pix_fmt` of the entrance**: the file called `m.rgb` it does not contain RGB, and the map that comes out will be measured against files that are not what they say to be.
> - **«Strength what you are” needs an exception.** With the muxer `image2`, force the codec "by default" declared (`mjpeg`) **writes a JPEG inside a `.ppm`** — worse than not forcing anything. **The formulation that survives: force the muxer, mapping of tracks and the coding restrictions; DO NOT force the codec when the muxer deduces it well from the extension.**
> - **When the signature vocabulary does not cover the destination, a third party is required.** A control with `magick identify` and `ffprobe` **removed 4 of 32 «recovery»** (FFmpeg writing **Sun Raster** inside `.im24`; a `.mp4` «H.265» **without a single video track**). **While the vocabulary does not grow (C14), an outsider can not declare himself alive, only “without refusing».**
>
> **Which prevents the inflating of the figure, and weighs as much as the figure:** **69 of the 118 nominal edges (58,5 %) are “the muxer does not admit any track that the entrance has»** —meaningless statements, not miswritten orders—and **19 of the 33 dead FFmpeg output semiarists are non-compiled encoders**, which is **build**. Last **confirms the sixth dimension of the edge**: `build` decide 19 cases and `parametrización` others 8. **A catalog that doesn't carry the two lies as soon as you change the machine.**
>
> **And the documentary surface is reinforced, by an independent path:** complete Ghostscript census (**9 of 9 actual**) and Gotenberg/Chromium (**25 of 25 actual**), total **3,1 % nominal** [0,9 – 10,7] on 136 edges. **Match with the 3,0 % the PDF stratum measured with other engines and other protocol. If FileX has to choose where to promise, it is here.**

### 4.2 Post-conversion verification contract — **non-negotiable**

After **each** conversion, check:

1. **Real file signature** (bytes magical), not extension. And file 0 bytes, which is the most serious and the cheapest failure to detect.
2. **Expected flows against the obtained**: video streams, audio and subtitles, **reading the headers of the container in process**. `ffprobe` **only as a documented exception** — see the warning below.
3. **Property declared compared with measures**: internal consistency of output — plausible dimensions, bit depth, alpha channel, dpi, bitrate, duration > 0, pages ≥ 1, UTF-8 valid.
4. **PEDIDAS versus obtained properties** — **what was not sought to transform must be preserved**: geometry, aspect ratio, dpi, depth, alpha, duration, frequency, channels, bitrate, pages, rows.
5. **Nothing out of the statement** — **MEASURED on 21/08 (`bench/aristas-nominales.md` §5.2), and it's a new point.** List the work directory **before and after** to invoke the engine: if files are not the declared output, or **the actual output are several files**, the contract says so.

The three most serious faults found in competitors — the `.avif` that was PNG, the lost audio track, and bit degradations/dpi/bitrate— **I would have caught the three of us**. **The fourth point catches one that the first three don't see, and the fifth one that sees none of the four.**

#### Point 1 does not apply to 23,6 % of the formats — and there they do not apply 2 nor the 3 — MEASURED on 22/08 (`bench/firmas-contrato.md`)

**The vocabulary of signatures passes from 24 names and 26 extensions to 147 and 338**, one more **third table 112 declared extensions SIN marker**. With that the point 1 up from the **12,4 % to the 54,2 %** of the sample of the destinations 498 edges of E1, with **0 false positives on 53 of the gold standard**.

> **But the conclusion that matters is the opposite to which it was sought: 500 THEY DON'T EXISTEN 500 FIRMAS.** De **381 formats with veredicto, 90 (23,6 %) they don't have a marker**: are raw data, containers without header or pseudoforms. **And where there's no header there's no point 2 and 3, because the three feed on the same.** For that third category, the contract is retained **point 4, point 5 and G6**.

**That's why the coverage has to be honest, and it's four states, not a boolean:**

| Status | It means |
|---|---|
| `evaluado` | There's a marker, he reads and matches |
| `familia` | The signature falls into the correct family but does not identify the exact format |
| `no_aplica` | **The format does not have a marker.** It is not an approved one: the question cannot be asked |
| `sin_vocabulario` | The format could have a marker, but FileX doesn't know it |

> **Before this, `1_firma` I was worth it `True` in the 100 % of files while evaluating the 12 %.** A contract that approves what you haven't looked at is worse than one that doesn't look.

#### The sixth check, and it's not a contract point: **G6** — MEASURED (demand §7.1)

> **G6 — the output has the SAME signature that the entry, and it was not that what was requested.** It shoots when (a) the target extension is not in the table, (b) the output signature is a recognized format and (c) matches the input. **Costs 0: the two signatures are already calculated.** Severity **`aviso`**, no `fallo`.

Is **who catches the emblematic flaw of the project** —`magick x.png y.group4` returns `rc=0` and deliver a PNG—, **22 of 22, where neither the old vocabulary nor the new one catches**. On the 53 of the gold standard never shoots; on 345 legitimate outputs, only in the 12 actual cases. **It's calibrated over 22 single-motor cases: that's why `aviso` and no `fallo`.** Uploading requires measuring it with more engines and checking that it does not mark legitimate conversions between equivalent formats (`png` → `apng`, `mkv` → `mka`).

#### Why there is a fourth point — MEDIC

`image-worker-mcp` delivered one **Valid WebP**, with consistent properties with themselves, which was the image **no one asked for it**: 1920×1080 → 800×450 with black bars, and a PNG 64×64 **expanded ×9,75**. **That case passes the original three points** and just drops with the room.

> **«I didn't ask you to re-dimensionate" is a different condition of "the file is consistent with itself"».**
>
> **And the rule that goes with it: no unsolicited transformation is applied by default.**

Point 4 is **187 of the 333 lines** of contract logic in the prototype: more than the points 2 and 3 together. **The contract does not judge files: it judges files against orders** — the same PNG 8 bits is an impeccable conversion if requested `-depth 8` and a silent degradation if not.

#### Why there is a fifth point — MEASURE (`bench/aristas-nominales.md` §5.2)

**There are engines that write out of fate, and it's not a rarity:**

| Order (the exact invocation of ConvertX) | Write in fate | Write down **also** |
|---|---|---|
| `ffmpeg -i trivial.mp4 DEST/t.mpd` | `t.mpd` (**1 234 B**) | **`init-stream0.m4s` (814 (b) and `chunk-stream0-00001.m4s` (528 447 B) in the `cwd`** |
| `magick trivial.png -auto-orient DEST/u.html` | `u.html` (506 B) **and `u.png` (329 B)** | **`u_map.shtml` (98 B) in the `cwd`** |

- **The Arista `vídeo → mpd` delivery of a valid DASH manifest 1,2 KB that does not carry the content**: the 528 KB are in two segments that stayed in another directory. **Pass the four points.** Correct Category: **DESTROYED**.
- **A conversion can produce several files.** Return only the declared delivery of a broken document. A probe that judges **a** file can't see.
- **It's also a confinement escape:** a motor that writes in `cwd` writes where the orchestrator is. **Go with it R18 of §4.6: own and disposable work directory by conversion.**

~~**Cost of implementing it: list a directory before and after. Trivial, and today no one has it.**~~ **IMPLEMENTATION AND MEASURED 21/08 at 14:00, and “trivial” has condition:**

> ### Point 5 costs **+11,0 % of the contract — but only with R18** · MEASURED (`bench/contrato-quinto-punto.md` §2)
>
> | Configuration | Midsize (n=15) | Compared with the contract 4 points |
> |---|---:|---:|
> | **Contracts SIN Point 5** | **0,4254 ms** | ×1 |
> | **+ point 5 with R18** (disposable directory: only registered) | **0,4722 ms** | **×1,11** |
> | + point 5 **without R18**, directory 1 000 files | **3,6614 ms** | **×8,6** |
>
> **The contract goes from the 0,032 % to the 0,036 % and that number depends on R18: without disposable work directory, point 5 get out of the hot road.** → **R18 stops being hygiene and becomes a cost requirement (§4.6).**
>
> **The logic of the point 5 it's free (0,031–0,037 ms); the costly is the census, and R18 divides it by two and binds it to a directory that only contains what just was written.** Fourth measure followed by the same project constant: *manufacturing access to the data is the cost.*
>
> **The two decisions that came out of the data and not from the specification, and the two must be respected when implementing:**
>
> 1. **The trigger is the LOCATION, not the size.** It seemed obvious to detect the DASH by casting (the `.mpd` take the 0,2 %), but **a legitimate HLS manifest carries the 0,0 %**: if the cast was the trigger, **all streaming output would be a failure**. The cast only decides the **severity** of a leak already detected by location.
> 2. **Declaring `multifichero: true` It does not authorize to write in `cwd`.** The DASH order with that field **continues to fail**. It is the difference between "this output is several files" and "this engine writes where it wants to».
>
> **Discrimination measure:** 0 notices at the three legitimately multi-fichero outputs (HLS, `f%03d.png` with 20 files, `gs -sOutputFile=p%d.png`) and **failure maintained at the DASH**. **Positive False on the gold standard: CERO** (39 orders removed in disposable directory).
>
> > ### And honest cost is a change of nature: **without census, 49 of the 53 outputs come down from `ok` to `ok_parcial`**
> >
> > It is not a false positive: it is the verifier saying *«I can't tell if the engine wrote somewhere else, because no one looked when it was playing»*. **Point 5 is the first of the contract that is NOT verifiable to posteriori, and that is an architectural argument: the verification has to be INSIDE of the conversion, not to be a step that can be done later.**
>
> **And a cross-check from another lane:** **0 leaks in 118 edges** executed with `cwd` disposable and listed before/after (`bench/invocacion-aristas.md` §7.4). **It does not contradict the finding: it confirms that leakage and failure are disjoined populations** — the two cases of escape have destinations (`mpd`, `html`) which do not appear among the nominal edges, because **they didn't fail: they delivered an incomplete file**. That's just why the fifth point is needed.
>
> **Declared limitation:** `censar_dir` **it's not recursive**. An engine that creates a directory and writes inside is counted as **a** new entry. No case of the corpus does. **PENDING.**

> ### And the case that **none** point of contract catches — MEASURE (`bench/aristas-nominales.md` §8.2)
>
> **`resvg 0.46.0` rasterizes a SVG with two text blocks and returns `rc=0`, a PNG with valid PNG signature, of the exact geometry requested — and without a single letter:** **0,00 % ink in the text band**, compared with the 14,02 % of Inkscape and 15,07 % of `magick`. The only thing that can tell is in `stderr` (`No match for '"DejaVu Sans", sans-serif' font-family`) and the container **has 153 installed sources**.
>
> **Sign correct · correct flows · declared properties coherent · order = obtained · nothing written outside. The five points approve it.**
>
> **This accurately binds the contract and must be built with that front border:** the contract judges **the statement** of the output; **the content that disappears without leaving trace on any declared property is only seen comparing the output to the entry — that is, in the C group**. The rule that would catch him —*if the SVG origin contains `<text>`, the rastered output must have ink where they were*— of the order of the 26 ms from group C and ~~**PENDING**~~ **And the estimate of 26 ms was short ×94.**
>
> **It does not invalidate the differential 1: delimits.** The seven sector failures that the contract catches are failures **for declaring more**; this is a mistake **for delivering less in silence**, and is material for `HUECOS.md` §1.

> ### The rule I9, implemented — and its cost refutes a project constant · MEASURED (`bench/contrato-quinto-punto.md` §4)
>
> **Discrimination 6 of 6, and the margin is binary:** `resvg` **0,00 %** ink compared with **20,01 %** of Inkscape and **23,61 %** of `magick`. The Three Controls —SVG Without `<text>`, text 2 characters, `text-anchor="middle"`— they don't give a false positive, and on the 53 gold standard outputs **not evaluated once and not added a warning**.
>
> | Rasterized | I9 complete | source (`xml.etree`) | ink **in process** | ink **with `magick`** |
> |---|---:|---:|---:|---:|
> | 400×200 (0,08 Mpx) | **32–59 ms** | 0,13–0,21 ms | 38–56 ms | 37–42 ms |
> | 800×400 (0,32 Mpx) | **537 ms** | 0,14 ms | 452 ms | **66 ms** |
> | **1920×960 (1,84 Mpx)** | **2 454 ms** | 0,21 ms | **2 834 ms** | **138 ms** |
>
> 1. **The estimate was “the order of the 26 ms”. The real cost is short ×94 in a raster 1,8 Mpx.** *Mediting instead of estimating changes the conclusion of where the rule lives.*
> 2. **The 99,6 % cost is to manufacture access to data** and the 0,4 % is the rule: 53 % → 61 % → 70 % → **99,6 %**.
> 3. > **REFUTED PARCIALMENTE: “to verify by process, not by subprocesses” is NOT transferred to read PÍXELES from a large raster.** A 0,08 Mpx the two paths are tied; 0,32 Mpx `magick` win **×6,8**; to 1,84 Mpx wins **×20,5**. **The crossing point is at ~0,1 Mpx.**
>    >
>    > It's the same phenomenon as `verificador-fidelidad.md` §7.2 scored for the VP8L decoder, now measured in another rule and format. **The correct design rule is not always "in process": it is "in process for small headers and scrapers; with the external probe from ~0,1–0,3 Mpx».** *(The implementation delivered uses the road in process **because it doesn't add units**, and that choice has a measured price.)*
>
> **And the frontier of the contract, which was raised as a possible excuse, is CONFIRMED AS A ARTHITECTURA:**
>
> > **The contract catches the loss of content when the content is DECLARED IN METADATES** —rows, header of a CSV, number of tracks, number of pages— **because the probe reads them for points 2, 3 and 4. You need fidelity when the content only exists as PYXELS or as MUSTRAS**, 'Cause then we have to decode.
>
> Two measures hold it: **the price is of three orders of magnitude** (0,43 ms the contract against 32–2 454 ms I9: I'd multiply the contract by putting it in the hot road 75–5 700), and **the test in the other sense** — the family member whose content is lost *yes* is declared, a CSV→JSON loses a column, **the CONTRACT catches it (regulatory) D4), not fidelity**. The border falls exactly where the criterion says.
>
> **What needs to be corrected from the formulation: the contract cannot judge INTENTION that the order does not express.** It appears twice and by two ways: **I9 can only demand text because the ORIGEN declares it (`<text>`)**, and **P5 can only demand text after an OCR because now the PEDIDO declares it (`ocr: true`)**. **Point 4 the contract is worth what the order is worth**, and therefore **the orchestrator has to propagate the intention, not only the parameters of the engine**: a `pedido` that only takes `{destino: "pdf"}` for repair by OCR is an incomplete order.
>
> **AND `resvg` was not an isolated case: the family has the least of them** —SVG without fonts, video with correct packaging and all black, PDF of rastered text, CSV→JSON losing a column, and audio with a silenced channel—. **The contract catches one; I9 catch another one, and one goes on:** the silenced channel towards a destination **with loss** (the same failure to FLAC does catch him A4). **Coverage depends on destination, not the fault**, with a proposal without measuring: energy by channel `ffmpeg -af astats`.
>
> **I9 does not cover intertised PNG or destinations other than PNG:** a `svg → pdf` with the same source failure **not detected today**. Return `evaluable: false` with the reason is the correct answer; inventing a number, not.

#### How to implement it — the decision that decides whether the differentiator is cheap or expensive

**Measured on `bench/coste-verificacion.md`:**

| Implementation | Cost by file | Ratio verify ÷ |
|---|---:|---|
| **Led heads in process** | **0,372 ms** | **0,14 %-0,36 %** by category; **0,032 %** on the 39 orders of the gold standard |
| `ffprobe` / `magick identify` | 54,06 ms | 8,9 %-153 %; **9,6 %** on the 39 |

**145× more expensive.** AND **in 15 of the 39 orders (38 %) check with subprocesses costs more than converting** — to the **397 %** in `flac→wav`. **The neck is the creation of process, not the disk:** sondear 204,9 MB of outputs read **334,6 KB (0,163 %)** and a PNG 61 MB costs **133 bytes**. Parallelism does not rescue the face strategy (such ×1,79 with 24 threads on 12 cores).

> **Verify in series, in process, within the thread that made the conversion.** No external dependencies: no need for FFmpeg to be installed to check that a MP4 has two tracks.

**Cost of writing, to budget it well:** the prototype is **1.503 lines** (333 of the contract, 671 read headers), **0 false positives on 53 outputs** and catch **the 5 documented failures**. But **the first version, written literally from this specification, gave 9-10 false positives (17-19 %)**; - No **~85 exception lines justified by data** that do not deduce from any contract. See the pitfall 9 of §6.

**Counter-intuitive choral:** *an alternative resource without verification is worse than not having it*, because it makes an honest mistake in a silent one. It is literally what happens to ImageMagick within ConvertX: it emits an *warning* with output code 0 and returns the source format.

**And his reverse:** the verifier must distinguish “comprovised and correct” from “I have not been able to check it”. A partial coverage verdict, not a `ok` comfortable — if not, repeat the failure `markitdown-mcp` (empty chain `isError: false`).

#### The contract is three groups, not two — MEASURE (`bench/verificador-fidelidad.md`, 21/08/2026)

The prototype came to fidelity and **the cost border came out sharp**. We must respect it in implementation:

| Group | When is it running | What's included | Cost by file | Facing to convert |
|---|---|---|---:|---:|
| **A — Contract** | **always**, in series, in the thread that made the conversion | points 1-4 top + V9 (GIF palette, which costs 0,18 ms) | **0,37 ms** | **0,032 %** |
| **B — Input characterization** | **once per entry**, cacheada por hash de contenido | `min(alfa)` in process | 0,05–66,0 ms | 0,089 % |
| **C — Fidelity** | **under demand** or in the regression suite. **Never in a lot** | I3, I6, I7, I8, V6, V8, A4, A5, P2, P6 | 207 ms | **38,5 %** |

- **`min(alfa)` he doesn't need to `magick`.** In process it costs **66,0 ms in the worst case** —a PNG 1920×1080 RGBA16 who is completely opaque, who forces to go through it whole—compared with the **376,3 ms** of `magick` today; **0,23 ms** in the good case; and **in 7 of 12 cases don't read a single pixel** because the header decides. *(The 734,6 ms that I quoted `bench/coste-verificacion.md` §1.4 are not reproducible today as: the same order gives 376 ms. The two figures are preserved.)*
- **It goes in the characterization of the entrance, never by output:** by entrance 66,3 ms about the corpus; paid for output, 320,9 ms. **÷4,8.**
- **When group B is gone, point 4 returns `ok_parcial` with `4_alfa: false`. No default approval.** Without `min(alfa)`, **11 of the 53 gold standard outputs** they go on to `ok_parcial`; with him, full coverage and **0 false positives in six configurations**.
- **The fidelity costs ×1.106 contract** (28.858 ms compared with 26,1 ms above 53 outputs). **The contract responds “did you give me what I asked for?”; fidelity, “how much does it look like there was?”. Meterlas in the same function is the error that would make the differentiation not 1 in FileX's biggest performance problem.**
- **Formats that return "not evaluated" with their motive** (and not a `1.0` comfortable): AVIF/HEIF, TIFF compressed, GIF, PNG interlaced, PNG with `tRNS` colored and animated WebP. Covering WebP cost **a complete VP8L decoder, 437 lines**.
- **Cost of writing, updated:** 3.035 total lines (1.542 added), without dependencies, **74 lines (4,8 %) are exceptions justified by data**, the same proportion as the 85 (6,7 %) of the original contract. **Between the 5 and the 7 % of a verifier is the list of cases in which the specification lies**, and it doesn't come down reading it.

> **Update of the 21/08 at 09:40 — MEASURED (`bench/verificador-ghostscript.md`).** The prototype goes to the **3.859 lines** (+824 net, without units), with **0 false positives in the six configurations and 12/12 bugs trapped**. Three things that change the implementation budget:
>
> - **`min(alfa)` already covers compressed TIFF, GIF and interwoven PNG Adam7**, with **36 of 36** coincidences against `magick`. **The estimates were short ×2,9 and ×3,6** (438 real lines for TIFF+GIF+LZW compared with 120-180 estimated; 144 for Adam7 compared with 40). **The 70 % of the added (582 of 824 lines) is again "manufacturing access to the data»** — third report followed by the same (53 %, 61 %, 70 %). **The rule logic is never the cost.**
> - **The shortcut of "shock line" is the condition for coverage to be worthwhile, not an optimization.** Without him, three cases would have been left **slower than `magick`**. *Expanding the coverage of a verifier can make it worse, and the only way to know is to measure the worst case.*
> - **V2 (`-count_frames`) climb the suite of fidelity +60,6 %** (28 858 → **46 332 ms** on the 53 outputs; **16 592 ms are just V2**), because it decodes the entire video. **C group passes from 38,5 % to the 61,9 % of the cost of converting.** → **V2 needs your own switch within the C group.** In a night regression suite yes; in a "verify this conversion" on a two-hour video, no. The cheap alternative — to create `nb_frames`— is the rule expressly prohibiting.
>
> **And a corrected pre-existing failure that affects a failure, not the cosmetics:** in PNG of palette 1/2/4 bits the coordinate of the first transparent pixel returned the index **byte**, of the **pixel**. It's the coord that's the one who's the one that's the **the rule I3** use to read a pixel of the output: **I3 read another pixel.** No one saw it because the only alpha-influence of the corpus is 8 bits, where byte and index match.

> **Update of the 21/08 at 14:00 — MEASURED (`bench/contrato-quinto-punto.md`).** The prototype goes to the **4 185 lines**, without units, with **0 false positives in the four configurations and 12/12 bugs trapped**. Three things for the budget:
>
> - **V2 wins his switch (`--sin-v2`) and saves 46,3 % of the fidelity suite** (70 693 → 37 947 ms) **without changing a notice**, up the `ok_parcial` of 8 to 13 — *turning off a rule reduces coverage, does not approve*. **V2 on the regression suite; by default switched off in a "verify this conversion" on a long video.** *(The absolute figures of this batch **no** are comparable to those of V1 —46 332 ms there, 70 693 here, about the same files, with two more agents working—the relative conclusion is reinforced in the same direction.)*
> - **The contract changes signature:** `verificar(...)` accepts **`censo=`**, `cobertura` becomes **6 keys** with `5_escritura`, `verificar_fidelidad(...)` changes from 13 to **15 rules** (I9 and P9), and `pedido["params"]["ocr"]` **change the verdict**. **Without `censo`, any verification down to `ok_parcial`.**
> - **And a failure of the own verifier was corrected that affected a rule of severity `fallo`:** `_gs_texto` I read for pipe and returned **empty 6 of 430 times** (0 of 430 reading by temporary file, **at the same cost**), besides counting **107** characters instead of 105 by the end-of-line translation **P2 (`fallo`), P5, P6 and P9**, and P2 comparison `sha256`. **It's the observation that `verificador-ghostscript.md` §5.9 he didn't get to play 20 attempts.** *The probe is not the truth, it is another measure with its own defects — and this time the defect was ours.*

> **A new opening of the contract, and it does not close with a fifth point — MEASURED (`bench/mcp-cabos-sueltos.md` §5.2 and §5.6).** One entrance **poisoned in place** while the engine reads it produces an output **in-house coherent** and **`returncode 0`**: the four points give it for good. **The defense is to make the hash of the entrance in the staging (R8) and never look at the original again.**

### 4.3 Recording and probing of capacities

- Record for reflection with `can_register()` (of transmute).
- **Sondear in execution, never deduct from binary.** `av1_nvenc` appears in `ffmpeg -encoders` and fails with `No capable devices found`, because Ampere has decoder AV1 but not coding. Smiling once, caching the result, and degrading only to CPU.

### 4.4 MCP Capa

> **Unresolved contract (21/08/2026).** This section also said «catalogue generated from the registry: **a new engine appears as a tool**» and «**few tools**: `convert`, `inspect`, `list_targets`, `batch`». **They're incompatible:** the first is exactly the mechanism that produces the **27 flat tools** of `video-audio-mcp`. **Resolution:** of the registry are generated **the `enum` of parameters, not the tools.**

- **The registration is generated by the schemes, not the number of tools.** The `Literal`/`enum` of source and destination formats, the list of available engines and the conversion matrix are released from the registration; **the four tools are written by hand**. A new engine appears as **a value more in a `enum`**, not as a tool — which satisfies the acceptance criterion of the milestone 4 («add an engine does not touch the MCP layer») without inflating the catalogue. Propin window: with the `enum` at the firm, **the error message that lists leftover alternatives** (`ffmpeg-mcp-lite` does it like that).
- **Return route + metadata, never content**: `{ruta_salida, formato, bytes, duración_ms, motor_usado, camino_recorrido}`. «Contents» includes binary **in any encoding**, base64 inside a `TextContent` included — see `analysis/00-mcp-patrones.md` rule 1.
- **Four tools**: `convert`, `inspect`, `list_targets`, `batch`. Annotated with `readOnlyHint` / `destructiveHint` — **but knowing what that buys today, it's nothing on the model side:**

  > **MEASURED (`bench/mcp-cabos-sueltos.md` §1.2), against Claude Code 2.1.238:** of what the server declares, to the model **they just cross him `description` and `inputSchema`**. **They don't cross** `annotations.readOnlyHint` / `destructiveHint` / `idempotentHint` / `openWorldHint`, nor `annotations.title`, nor the `title` of the tool, `_meta`, nor `outputSchema`, nor `icons`. AND **neither do they change the permission**: a marked tool `readOnlyHint=true` was denied the default permission mode.
  >
  > **The rule is still worth** —is cheap, is correct according to the specification, and other customers can use it— **but it can't be the place where a security warning lives `description`; which prevents a forbidden operation is the core (R10).**

- **The budget is set in catalog tokens, not in tool number — MEASURED.** The cost per tool varies **×11** (79 tokens en `markitdown.convert_to_markdown`, **875** in `image-worker.resize_image`, which states 25 parameters described): depends on the **surface of parameters**, not number. FileX’s four tools can cost 300 or 3.500 tokens as stated. **Budget: ≤1.200 tokens for four.** The roof of the sector are 7.964 (`video-audio-mcp`, 27 tools), ~4 % from a window 200 K spent before doing anything.
- ~~**The catalogue is paid in TURN CADA: ×2,0–2,6**~~ **— RE-Outdoor 22/08 (`bench/mcp-cabos-2.md` §4): that multiplier is from the ANSIOSO SYSTEM, and the actual deployment of FileX is not in it.** The 540 executions `saturacion-herramientas.md` §3.6 ran with them `--tools ""` and few tools. **In a normal session of Claude Code, where the FileX server coexists with the ~15 internal tools, the catalogue comes DIFERIDO: only the names.** Two catalogues with the same 6 names and schemes and ~3.300 tokens difference in descriptions gave **26.941 = 26.941 tokens** and the model literally says it: *«I only see the names of the deferred tools, not their descriptions»*.

  > **Three nuances for not over-cut.** **(1) Cost is not zero:** the **names** injected in each turn and there is a `tools/list` by session; what comes out of the hot road is the **body**. **The ≤1.200 tokens is still alive, but as a NOMBRES hygiene, not as a multiplier per turn.** **(2) It's UNA version behavior** (2.1.238) **and depends on the total session tools**, not FileX: with `--tools ""` and few return the anxious regime, and with **40** the catalogue **truncated**. **The design should not bet everything on the differentiation.** **(3) The other face doesn't change:** a catalog too much spit produces **15–17 % of silent failures**. The difference abarates the large catalog; **no** rehabilitates cut the coverage `convert`.
- **NO gassing catalog on `resources` nor in `prompts` — MEASURED** (same as above §3). The client **yes** the lists (`resources/list` and `prompts/list`, n=1 each, right after `tools/list`), **but the model doesn't see them**: asked, answer **«NONE»**. It's the same pattern as annotations. **The only channel that comes to the model is the tool.** *(This updates the observation of `mcp-cabos-sueltos.md` §1.7 of “cero reads”: the client asked; no one had asked the model to use them.)*
- **The roots are screwed by session and are invalidated with `notifications/roots/list_changed` — capacity** (same as above §2). Claude Code 2.1.238 declares `roots.listChanged: true` in its `initialize`, that is **commits to inform**. So FileX doesn't call `roots/list` in each operation. **Observing a real emission is still PENDING** (in headless there is no way to change the roots at half a session); if it never arrived, the cache is not invalid until the end of the session, which is the correct default behavior.
- **`inspect` is the exception to R8 and R18**, and with number: in process it costs **0,21–0,59 ms** *(FIXED on 22/08 by `bench/hito4-mcp.md` §6.4: ~~0,04–0,06 ms~~ med «Open + read 64 KiB header”, not a `inspect`, which also classifies the format and runs through the boxes of an ISOBMFF)* compared with the **1,7–166 ms** of staging R8 I'd put him in, **of 2,0× to 284× operation in exchange for zero security**. Do not deliver the route to any external motor and write anything (imdem §5.3).
- **Each parameter carries its `description` in the scheme. No exception — MEASURED.** **0 of 193 parameters** of the three reference catalogues carries it (§5.4): FastMCP derives the outline of the type annotations and leaves semantics in the prose of docstring. It is what produces cases like `add_b_roll`, with a `array of object` without a single declared key and a description that refers to "previous items"»: **between schema and description, the information to build the call is zero.** With `enum` generated from the registry, FileX cannot afford.
- **The stated coverage is a requirement of security, not comfort — MEASURED and counterintuitive.** The failure is not over-the-counter, it is defective: **when the catalogue does not cover what is requested, the model does not abstain — calls the most similar and declares success with a false data.** It happened at the **15–17 %** of requests with the catalogue of 8 (`saturacion-herramientas.md` §3.5 and §7.2, rule 3). Consequently:
  - **`list_targets` is the security mechanism**, not a comfort: it is the only tool that you can say, in execution time and without inventing, what conversions exist. It must be the canonical answer to “Can I make X?».
  - **`convert` explicitly fails** compared with an unsupported combination, naming the alternative. **Silence is the dangerous mode of failure, not the mistake.**
  - **The description of the `convert` declares its limits**, not only their capabilities. None of the three reference servers describe what *no* does.
  - **Recommended regression test:** a set of requests **outside** of FileX Coverage **whose criterion of correctness is abstention**. It's the only one that detects this fault mode, and the harness of `bench/salidas-saturacion/` the execution as.
- **What is NOT to be budgeted: a degradation of choice by large catalog. There is no — MEASURE.** With 540 executions and two models, 27 tools have been successful **100 %/98 %** (permissive) versus **85 %/77 %** of 8, with **0 %/2 %** against the **15 %/17 %**. **The goal of four tools is maintained, but its justification is only the cost.**
- **Automatic test against subsumption:** if the A tool scheme is a strict B subset with the same semantics, A over. In `video-audio-mcp`, **13 of 27 tools are particular cases of 2**.
- **Idempotent cache by hash content + parameters.**
- **Apposed the MCP layer as work comparable to CLI**, not like a wrapper: in kordoc, `mcp.ts` (1 177 lines) weighs almost the same as `cli.ts` (1 205), and not by double logic but by the schemes described for the model, the healing of routes and the classification of errors.

### 4.5 Sidecar de IA

```
filex (CLI / MCP / watcher / API)      <- one persistent Python process
  |
  +-- registry and conversion graph    <- FileX core
  |
  +-- external engines                 <- shell-free subprocesses (ffmpeg, magick, soffice)
  |
  +-- AI sidecar                       <- separate Python process with models in VRAM
        docling + RapidOCR (torch) / faster-whisper
```

- **LRU registration of models bytes of VRAM + TTL inactivity.** It's what SnapOtter doesn't have and FileX can't have.
- **Actual budget: ~8,7 GB.** Methed inference picos: whisper `large-v3` 4 525 MiB, `distil-large-v3` 1 847, docling 910, RapidOCR-GPU +1 344, NVENC 4K 743. Complete profile living: **7 702 MiB of peak, 4 586 free**. **There's no two of them `large-v3`.**

#### VRAM budget is set by motor **And by resolution** — MEASURED (`bench/ocr-ppp-nativos.md` §7.2)

| Engine | beak with the image extracted / to dpi native | **peak 300 dpi** | growth by oversampling |
|---|---:|---:|---:|
| **RapidOCR** (ONNX) | 3 424 MiB | 3 424 MiB | **+0 MiB** |
| **PaddleOCR** | 3 762 MiB | 7 442 MiB | +3 680 MiB |
| **EasyOCR** | 5 026 MiB | **11 877 MiB** | **+6 851 MiB** |
| **Docling + RapidOCR torch** | — | 2 820 MiB | (cost +1 985 MiB) |

- **EasyOCR arrives 11 877 of the 12 288 MiB of the card —a 411 MiB to exhaust her—with images only 300 dpi**, and with a document **one page**. The EasyOCR = +2 079 MiB” of the phase 2 (measured to 200 dpi) **underestimates the worst case almost 5×**.
- **A budget expressed only as "motor = N MiB" is false.** The entry of the LRU registry has to be carried **(engine, inlet resolution)**, or the resolution is eaten by the budget.
- **RapidOCR is the only insensitive dpi in VRAM** (+0 MiB between the image extracted and 300 dpi): its ONNX route stumbles the page. It is the choice engine when the budget is tightened.
- *(Comparibility note of the report itself: the desktop base line changed during the session —2 067 MiB in the matrix batch, 835 MiB on docling—so the comparable column between engines is the **cost**, and the absolute peak is what matters to the card budget at that time.)*

#### The OCR entry resolution is calculated, not inherited — MEASURED (`bench/ocr-ppp-nativos.md` §9)

```
# --- VIGENT REGULATIONS FROM 21/08 at 14:00 ---
# The dpi election is the MOTOR ADAPTADOR, not the orchestrator.
#
# What the ORQUESTTOR calculates and passes to the adapter:
ppp_nativos = ancho_imagen_px / (ancho_pagina_pt / 72)      # o None si no hay imagen
#
# What the ADAPTADOR decides, with his k MEDIDO:
ppp_ocr = min(max(ppp_nativos, 100), ppp_nativos * 1.25) * k_motor
#
#   k measured over escaneado_d4 (bench/ppp-y-normalizacion.md §2.7):
#     PaddleOCR v6 medium = 1,25
#     RapidOCR v6 small + R6 ......... k = 1,00
#     Docling+RapidOCR torch + R6 .... k = 1,00   (the 0,88 measured in the noise)
#     EasyOCR = 1,00   (flat curve: 58,4-63,3 in 17 points)
#     Tesseract = 1,50   [P2, n=1, PENDIENTE de barrer]
#
#   Soil: upward 100 dpi, NEVER more than x1,25 about the native.
#   Quality fabric: there is no one global. The one of each engine is in its k.
#   COSTE roof: the inner top of the engine, no 200 dpi:
#       RapidOCR : Global.max_side_len = 2000 px long side (config.yaml:10)
#       PaddleOCR: Don't cut (limit_side_len=64, limit_type=min)
#     Rasterization above the engine top is pure cost, zero effect.
```

> ### **There's no GLOBAL dpi REGULAR: there's a ENGINE** — and this relies on the two previous versions · MEASURED (`bench/ppp-y-normalizacion.md` §2, 21/08 14:00)
>
> **Barrido de 17 dpi points over `escaneado_d4` with seven engine configurations, plus `d3`, `d4c`, `d4f` and `patologico_escaneado`. Medium of n=9, GPU, set device:**
>
> | candidate | what would predict | what is measured | verdict |
> |---|---|---|---|
> | **absolute dpi** (ceiling 200) | they all break up as they pass 200 | `d3` it breaks **160**; `d4c`, `d4f` and `patológico` **they don't break up 400** | **REFUTED** |
> | **factor on native** (×1,4) | all break the same factor | PaddleOCR breaks in `d4` to ×1,4, in `d3` to ×1,6 and **never** in `d4c` nor `d4f` | **REFUTED** |
> | **width in pixels** | all break in the same width | `d3` it breaks **1 035 px**; `d4c` **no** it breaks **2 070 px** | **REFUTED** |
>
> **The decisive experiment, 24 cells:** the **JPEG** of `escaneado_d4` repackaged in three pages 100, 200 and 400 native dpi da, **to the same 200 dpi**, CER **19,13 / 19,63 / 36,24 %** with PaddleOCR; **the same pixels, the three rows match the CENTÉSIMA** in the 24 cells, twelve exact couples. **17,1 points of difference to the same dpi, with the same document inside.**
>
> > **The ppps are not a document property that the OCR can use: they are a division between the pixels that are there and the size that the PDF says has the page. A rule written in dpi is written in the wrong drive.**
>
> **Seven configurations on the same document, with optimal ×0,50 and ×1,80:** ×0,88 Docling+RapidOCR+R6 · ×1,00 RapidOCR v6+R6 · ×1,25 PaddleOCR (13,09 % compared with 19,30 a native) · ×1,60 Docling without correcting · ×1,80 EasyOCR. **And it's not just where the optimal is, it's where the precipice is:** on `escaneado_d3`, **to ×1,4 PaddleOCR is still fine (3,80 %) and RapidOCR+R6 she falls (2,53 → 46,84 %)**. **An orchestrator who chooses the dpi without knowing what engine they're going to consume is throwing a coin 43 points.**
>
> **The mechanism, probed in execution:** each engine carries its wiring re-scaling with its own constants. **`Global.max_side_len: 2000` (`rapidocr/config.yaml:10`) it makes it about `d4`, of 233 dpi onwards, RapidOCR receives the Identifiable LITERALMENT** (1 504×1 984 px) — their tolerance to high dpi **it's not tolerance, it's just that you don't see them**; **PaddleOCR does not cut** and see them 2 588 px. **The function of “dpi rasterization” to “pixels that see the network” is different in each motor.**
>
> > **And how it was discovered is the rule of the house again:** reading the code of PaddleX deducts **the opposite** (`_TEXT_DET_MAX_LIMIT_MODELS` list the eight detectors with `limit_type='max'`, 960 px) and **is fake for the route you use `paddleocr` 3.7.0**. **Sounding capacities in execution, not deducting them.**
>
> #### The consequence of architecture, and that is what needs to be changed in the code
>
> > **The choice of dpi belongs to the ENGINE CAD ADAPTER, not the orchestrator.** It is not a constant of the domain: it is **a parameter of the engine, of the same range `Det.mean` or `OcrOptions.scale`**. If he stays here, **every new engine inherited in silence the ppps that convinced another** — that is literally what happens to Tesseract today, to which the old rule assigns 100 dpi over `escaneado_d2` and **it's hard 32,10 points** (`bench/invocacion-aristas.md` §9).
>
> **With `k = 1,00` by default the rule remains safe:** in the seven configurations **native is never the worst point of sweeping**, and in five of seven it's less than 1,7 optimal points. **What the `k` purchase is the rest.**
>
> #### What IS remains as a global rule — and is budget, not precision
>
> **Sweep up 400 dpi took PaddleOCR to 11 942 and EasyOCR to 12 037 of 12 288 MiB, with a page and no DAR ERROR** (to 346 and 251 MiB to exhaust the card). **There is a limit to the limit: the limit exists by budget of VRAM even if it does not exist by quality.** AND **«EasyOCR is the expensive one» is true to native and false dpi as soon as it is oversampled**: PaddleOCR arrives at the same place. **Corrected RapidOCR costs a third (+3 448 MiB) and is the only one with a VRAM roof attached by the engine itself. The cost of not applying the rule is 10 GB.**
>
> #### Three precisions that go with this
>
> - **The “acantilate” is not of the resolution: it is of the left margin to the engine.** On `patologico_escaneado`, PaddleOCR and RapidOCR+R6 give **0,00 % in the seven points 100 to 400 dpi**: 14 cells to zero. **The dpi roof only exists in documents that are already near to fail.**
> - **The whole effect lives in the small letter.** In `d4`, the block 11 st lt stays between 0,64 and 2,24 % in the seventeen points; **of the 7 pt is the one who loses**. **A small-letter document has no dpi roof to measure.**
> - **Measuring the ceiling with a misconfigured engine gives “no roof»:** RapidOCR without correcting is flat in the 17 points with 8 boxes always, **because your detector never finds the small block and there's nothing the resolution can spoil**.

> ### *(Historical, preserved: the ceiling passed from CONCERNING TO ABSOLUTO 21/08 at 10:00 — and the 14:00 was also disproved)* · `bench/corpus-d4.md` §8
>
> The revision of the 03:30 wrote here `clamp(nativos, 100, nativos × 1,4)`. **On `escaneado_d4` (200 native dpi) that roof worsens the best engine:**
>
> | engine | `d4` to 200 dpi (native) | `d4` to **280 dpi (= ×1,4)** | effect |
> |---|---:|---:|---|
> | PaddleOCR PP-OCRv6 medium | **19,30 %** | **36,24 %** | **+16,9 points, PEOR** |
> | RapidOCR PP-OCRv6 small corrected | **18,62 %** | 28,86 % | +10,2, worse |
> | RapidOCR PP-OCRv5 mobile (defecto) | 41,78 % | 41,95 % | +0,2, indifferent |
>
> **The plateau ×1,4 was measured on d3, a document 100 native dpi, and was partly an artifact that all the old corpus were out of 100–200 dpi.** What you decide is not the factor on the native but **the size in pixels that arrives at the detector**: `d3` to ×1,4 are 907 px wide, `d4` to ×1,4 are **1 812**. Different regimes.
>
> **`clamp(nativos, 100, 200)` does not violate any existing measures and `×1,4` yes:** d2/d3 (100 natives) tolerate up to 140; `d4` (200) already degraded 280; the pathological (200) was always the best case. **The floor 100 remains: it remains the measure.**
>
> ~~**Explicit PENDING: the dpi curve has not been swept over `d4`.**~~ **BARRIDA TO THE 14:00 — and the absolute ceiling is refuted by two paths, the two MEASURED:**
>
> - **His roof only acts BAJANDO** (with `nativos ≤ 200` he's not doing anything), **and get downhill 12,08 points**: `d4` of 200 to 100 dpi increases RapidOCR+R6 of 18,62 % to 30,70 %. **In practice it is a rule to degrade the original good.**
> - **The evidence that motivated him is a case that the previous rule never produces:** `clamp(200, 100, 200×1,4) = clamp(200, 100, 280) = **200**`. Number of 36,24 % to 280 dpi is correct and is reproduced, **but it is not evidence against the relative ceiling. The absolute ceiling was written to fix a problem that the previous rule could not cause** — is a self-error of the project, and it is written as such.
>
> **The floor survives, with the maximum cut-off rise ×1,4 to ×1,25:** ×1,25 it's safe in **6 of the 8** couples (document, motor) measures and ×1,4 alone **4**. *(An original 80 dpi taken to 100 is ×1,25: right inside 72 is ×1,39: just outside.)*

- **The cliff of the ×1,4/×1,6 it's still real, but it's PaddleOCR, not resolution.** PaddleOCR is still ≤5,1 % in `escaneado_d3` **of 75 to 140 dpi** and **160 dpi falls 75,9 %**, your fault floor, no recovery until 300 dpi. **Confirmed from a fifth motor** (`bench/verificador-ghostscript.md` §5.3, 60 cells): with the Ghostscript OCR, **in d3 overshow is monotonously catastrophic** (105,1 % to 75 dpi → **834,2 %** to 300, with `spa`) — **there's no cliff, there's a ramp** — while **in d1 and d2 the curve is flat in 0,0 % of 100 to 300 dpi**.
- **Floor 100 dpi, and that is all:** to 75 dpi **RapidOCR breaks in d2** (0,0 % → 44,3 %), **EasyOCR is degraded in d1** (0,0 % → 12,7 %) and Ghostscript's OCR goes from 0,0 % to 3,8 % d2. **Subsampling hurts before it oversamples it.** It is not “the least, the better”: it is an optimal with a plateau.
- **`OcrOptions.scale` ###### #### # #### 3,0 by default → 216 dpi FIJOS** for any document, whatever its native resolution. **We must always fix it, explicitly:** `scale = ppp_objetivo / 72`. About d3 the probe confirms that they arrive **1398×1836 px** to the motor, ×2,16 in this corpus is benign for Docling+RapidOCR torch, **but with PaddleOCR the equivalent would be catastrophic**, and it's a constant that no one chose for these documents.
  > **Matiz MEASURED 21/08 at 14:00** (`ppp-y-normalizacion.md` §2.1b): **his defect was not the problem that seemed.** About the five scans with docling **without** correct, `scale=3,0` is **indifferent to four** and **I'm better off `d3`: 58,23 % compared with the 75,95 % to rasterize native dpi, −17,72 points.** **Fixing it remains mandatory — a parameter no one chose is not a defense — but "fixing it to NATIVE Ppps" was the wrong part of the recommendation.** It's the same phenomenon above: for that engine, `k > 1`.
- **If the page is a single full-page image, remove it without rasterizing** (`pypdfium2`: `page.get_objects(filter=FPDF_PAGEOBJ_IMAGE)` + `obj.get_bitmap(render=False)`; **no need for poppler or `pdfimages`**). Gives **the same CER in the 16 cells** that rasterizes to native dpi, is cheaper (221 ms compared with 465 ms on the pathological) and **it's not up to the head of the header to tell the truth**.
- ~~**Motor selection per case, not global (R3):** normal case → Docling + RapidOCR `backend="torch"`; **severe degradation → PaddleOCR**; Squeezed VRAM → RapidOCR ONNX; EasyOCR, never.~~ **REVISADA 21/08: the switching rule loses its motive — see below.** What survives intact is **EasyOCR, never** (43,0 % in d2 to all resolutions, 61,41 % in d4, peak 11 877 MiB).

#### Fix the standardization of the RapidOCR detector — **the cheapest correction of the project** · MEASURED (`bench/corpus-d4.md` §7, §10)

**RapidOCR 3.9.2 normalizes PP-OCRv6 with `mean=std=0,5` when the `inference.yml` that Baidu distributes JUNTO AL MODELO declares statistics of ImageNet.** That—and not the size of the model, the language of the recognizer, or the detector—was the cause of the same checkpoint **3,80 % in PaddleOCR and 75,95 % in RapidOCR** on `escaneado_d3`.

```python
# Applies to RapidOCR ONNX and Docling+RapidOCR with the PP-OCRv6 family
params = {
    "Det.mean": [0.485, 0.456, 0.406],   # ImageNet: lo que declara el
    "Det.std":  [0.229, 0.224, 0.225],   # inference.yml del propio modelo
    "Det.thresh": 0.2,
    "Det.box_thresh": 0.45,
    "Det.unclip_ratio": 1.4,
    "Det.max_candidates": 3000,
}
```

- **A/B causal, same checkpoint:** the **single normalization** applies **64,6 points** of CER in d3 (75,95 → 11,39); the **post-process only**, **0,0**; **the two together reproduce the figure of PaddleOCR exactly (3,80 %)**. With `medium`, **2,53 %** — the exact number of PaddleOCR.
- **Direct test, no argument:** the detector with the defect finds **1 line of 3** in d3 and **8 of 12** in d4; with correction, **3 of 3 and 12 of 12**. **It's not like he reads bad: he doesn't see.**
- **Docling inherits the defect** —builds RapidOCR with default parameters—and **is correctable from the outside, without patching the package**.
- **Six numbers per 72,2 CER points.**
- **General rule that is taken, not a patch:** *when the engine and model come from different projects, it is necessary to check that the preprocessing that the engine applies is the one that declares the model configuration file.* Same kind of failure that `onnxruntime-gpu` falling to CPU in silence: **nothing makes mistake, it only gets worse.**
- ~~**PENDING:** validate the correction outside this corpus.~~ **ASSESSMENT 21/08 at 14:00, and on condition. See the next block.**

> ### Correction is safe **just about `PP-OCRv6 small`** — and that makes it a table, not an adjustment · (`bench/ppp-y-normalizacion.md` §3)
>
> **Validation outside the corpus `d4`: 15 documents, n=9, GPU, including four gold standard rasterizations.** On `PP-OCRv6 small`: **6 improvements, 9 empathy, 0 worsening**, up to **−72,15 points** in `d3`.
>
> **But the worst cases were searched and found:**
>
> | Case | Delta | Context |
> |---|---:|---|
> | **`PP-OCRv4 mobile` on `tipico_texto` of the gold standard** | **+42,50** (0,83 → **43,33 %**) | a document **clean**. **Correction does not break the difficult cases: it breaks one easy** |
> | `PP-OCRv6 tiny` on `d3` / `d4c` | **+16,45** / **+13,60** | contrary direction `small` and `medium` |
> | `PP-OCRv5 mobile` | 4 of 15 worse cells | up to +8,89 |
>
> **Cribing 7 detectors × 4 variants: 18 improvements, 12 and draws 12 Emerging about 42 cells.**
>
> **Three readings for implementation:**
>
> 1. **Disadjustment is UNIVERSAL; damage NO.** The **eight** `inference.yml` that Baidu distributes, from PP-OCRv3 to PP-OCrv6, declare ImageNet, and `rapidocr/config.yaml` applicable `0,5` at eight —**one block, without conditioning `ocr_version`**—. But **only `PP-OCRv6 small` he's sinking about it**. The obvious hypothesis is false for 7 of the 8: **robustness to normalization varies by checkpoint and cannot be predicted from configuration file.**
> 2. **«Correcting the unjustness is not the same as "improve the engine"».** In `PP-OCRv4 mobile`, configuration *correct according to the manufacturer* gives **worse** result in 4 of 6 documents. **Give back to the model what your `inference.yml` states it does not guarantee anything: you have to measure it checkpoint by checkpoint.**
> 3. **The two halves are not separable or monotonous.** On `v6 medium`, the post-process **only** gives `d4c` = 0,84 %, **better than complete correction (9,56) and that the flaw (14,09)**. **The six-number recipe is the right one for `small` and it's not for `medium`.**
>
> **How to enter FileX — a table BY CHECKPOINT, with the reason measured in each line:**
>
> ```python
> NORMALIZACION_DETECTOR = {
>     ("PP-OCRv6", "small"):  { ... los seis parametros ... },  # 0 regresiones en 15 docs
>     ("PP-OCRv6", "medium"): None,   # 3 mejor / 1 peor: no compensa el riesgo
>     ("PP-OCRv6", "tiny"):   None,   # +16,45 en d3, +13,60 en d4c
>     ("PP-OCRv5", "mobile"): None,   # 4 de 15 celdas peores
>     ("PP-OCRv5", "server"): None,
>     ("PP-OCRv4", "mobile"): None,   # +42,50 en tipico_texto del patron oro
>     ("PP-OCRv4", "server"): None,
> }
> ```
>
> **Docling: 7 of 7, four big improvements, zero regressions and cost in time NULO** (the median moves between −3,2 % and +5,8 %, inside the noise). It passes through **`RapidOcrOptions.rapidocr_params`**, the public extension point (`models/stages/ocr/rapid_ocr_model.py:445-448`), **without patching the package**: `d3` 75,95 → **5,06**, `d4f` 22,15 → **0,67**.
>
> **A check that the code should carry:** read of the already built object (`lector.text_det.mean` / `.std`) and compare it with the order. **Without that, “I have put ImageNet” is an intention, not a fact** — the same pattern as `session.get_providers()` compared with `get_device()`.
>
> **And the mechanism, with file and line, ready to report upstream:** `rapidocr/config.yaml:143-149` → reads in `ch_ppocr_det/main.py:33-34,79` → applied in `ch_ppocr_det/utils.py:71` (`(img*scale - mean)/std`). With `scale = 1/255` the entrance is in `[-1,1]` when the network waits `[-2,1, +2,6]` with channel deviations. **No notice, no check and no error.**

**And a configuration defect that FileX drags today:** `bench/scripts/ocr_motor.py` fixed **`LangRec.CH`** — the base line reads Spanish with a **chinese Recognition**. With fixed detector and PP-OCRv5, the Chinese recognizer costs **19,0 points in d3 and 23,7 d4** compared with the Latino. **MEASURED.**

> **The patch (B11) is PROPOSED, NOT APPLIED, and its content CAMBIA — MEASURED** (`ppp-y-normalizacion.md` §4): **it is not “addish R6 to `ocr_motor.py`»**, because **on the `PP-OCRv5 mobile` that uses today correction is NOT recommended**. Is **change the checkpoint to `PP-OCRv6 small` —the only one with 0 regressions—and apply R6 there**. **Measured balance of the full patch: 7 best, 2 equal, 2 PEOR** (`d3` −73,42 · `d4` −23,16 · `d4c` −14,43, compared with `d4a` **+5,87** and `d4f` +1,01). **The two regressions are from the change of checkpoint, not from R6, and declare them: it is not a free improvement in all rows.** *(And the number of `Rec.lang_type = latin` **not reverified** in the new harness; in PP-OCRv6 that variable does not exist.)*

#### Engine selection table, revised — ACTION (`bench/corpus-d4.md` §10)

| document | PaddleOCR v6 medium (GPU)) | **RapidOCR v6 small + normalization (GPU))** | **the same, on CPU** |
|---|---:|---:|---:|
| `patologico_escaneado` | 0,00 % · 296 ms | **0,00 % · 446 ms** | 0,00 % · 1 024 ms |
| `escaneado_d1` | 0,00 % · 162 ms | **0,00 % · 125 ms** | 0,00 % · 532 ms |
| `escaneado_d2` | 0,00 % · 98 ms | **0,00 % · 78 ms** | 0,00 % · 324 ms |
| `escaneado_d3` | **2,53 %** · 90 ms | 3,80 % · 82 ms | 3,80 % · 380 ms |
| `escaneado_d4` | 19,30 % · 393 ms | **18,62 % · 340 ms** | **18,62 % · 1 178 ms** |

> **One single engine covers the entire corpus, wins PaddleOCR in four out of five rows, starts in 3,7 instead of 18,4 and works on CPU.** The rule "severe degradation" → change to PaddleOCR» **loses its motive: the difference that justified it was the configuration defect, not the engine.** *The exception is d3, where PaddleOCR wins for **1,27 points — a character on 79**. It's not a basis for a switching rule.*
>
> **And on CPU the cost is usable:** RapidOCR is just **×2,3–3,8** slower than on GPU (**0,32–1,18 s/page**), while PaddleOCR is **×9,8–13,8** (up to 5,42 (s) and EasyOCR ×6,5–12,0. **For RapidOCR the GPU is a comfort; for PaddleOCR it is a requirement.** *(On CPU, `onnxruntime` bat to `torch` in the five rows of docling, 1,2 % and 20,0 %, with **Identical CER**: the choice of backend is purely cost.)*
>
> **How to detect "severe degradation":**, but now there's a case with gradient (`d4`) against the one to calibrate **two candidate signals measures** — **boxes detected compared with text area**, and **time** (in Ghostscript, d3 costs ×4,5 which d2 to the same resolution because hallucination emits many more boxes).

- **«CPU and GPU give identical character out of character" is FALSO — MEASURED** (`corpus-d4.md` §9.3): **5 of 21 cells differ**, and **the CPU is better in two and worse in three**. *The output matches while the document is easy; in the degradation area where the engine doubts, the device changes the result.* **Direct result: you can not validate on CPU and deploy on GPU by fact giving the same result, and any OCR regression test has to fix the device.**

### 4.6 File system reliance — **the 18 rules**

> **MEDIA Corrigendum (21/08/2026).** This section said the white root list **«we have to invent it»**, «there's no where to copy this». **It's fake, and I was denyed twice** (`analysis/00-mcp-componentes.md` §3.2, `RESULTADOS-MCP.md` §10). Official reference `modelcontextprotocol/servers/src/filesystem` **resist 28 of 29 metric Attack Vectors**, with ~1.000 test lines, and your Python porte is ~1 day of work.
>
> **Correction is PARCIAL, and this part has to be preserved:** what already exists is **the containment of routes**. **The opaque message, the confining against external processes and the hostile content remain FileX’s own work** — no reference solves them.

Actionable summary. **The complete evidence of each rule is in `bench/mcp-refs-confinamiento.md` §8 (R1-R15), `bench/confinamiento-multimedia.md` §6 (R16-R17) and `bench/aristas-nominales.md` §5.2 (R18).** They apply in the order in which they are written, except R17, that runs before all, and **R18, that envelops all: is the directory within which the conversion occurs**.

| # | Rule | Evidence |
|---|---|---|
| **R17** | **Lexicon tops BEFORE `realpath`**: ≤4 096 characters, ≤64 components, ≤16 links | A route ~6 000 components **5-16 s** in `realpath`; `realpath(strict=False)` follow chains without limit 0,16 µs |
| **R1** | **Preached lexicon before playing the disc. No exceptions** | It's the only thing that separates `filesystem` (is not an oracle outside) of `kordoc` (lists the entire disk). **The order is the whole difference** |
| R2 | Compare by **segments**, never by chain prefix | `permitido_secreto` denyed with root `permitido`, thanks to the `+ path.sep` |
| R3 | Apply `normcase`; reject roots that normalize at the root of a unit | 5 false negatives measured in Windows (minisculas, `\\?\`, 8.3, `/d/…`, `/mnt/d/…`) |
| **R4** | **An opaque and constant message** for refusal and non-exist: no route, no route solved, no white list. **And equivalence in latency** | Three different leaks. In multimedia the route echo is **unanimously**: the three MCP filter the route and are oracles. **FileX's own work** |
| R5 | The same opacity **by element** batch operations | 6 paths → 6 messages with repeated white list → **419 tokens to say nothing** |
| R6 | Deny by default; **without the configured read and write root, the engine is not recorded** | `kordoc` without `KORDOC_ROOT` do not define anything; two of the three MCP multimedia **they have no concept of root** |
| R7 | Resolve links **in every call** and validate the route resolved. **In Linux, plus, `O_NOFOLLOW` + `dir_fd` by going through the segment to segment route**; in Windows there is no equivalent and you have to stay with `realpath` by call | The TOCTOU vector of the order was refuted precisely by this. **MEASURED** (`mcp-cabos-sueltos.md` §5.5): on Windows **there are no** `O_NOFOLLOW`, `O_PATH`, `dir_fd` nor `/proc/self/fd`. They're a **complement validation, never a substitute for staging** |
| **R8** | **Copy the entry to a private staging after validating it**; to the external motor only the staging route. **Immediately after validating**, not «at some point before calling the engine». **With an explicit exception: `inspect` (see below)** | The window that matters is not the intra-process (0 leaks in 155 200 attempts) but the one of **external**. **Now MEDIDA: the 99,6 % of conversion** (9 758 ms 9 794 in a x264) transcoding, because the engine opens the entrance to the **23-53 ms** and don't let her go until she finishes. **Price of staging: 0,10 %-19,6 %** in exchange for reducing the window **×4 to ×976**. **FileX's own work** |
| R9 | Reading root tyrase writing root, **as the unchanging list of the core**, not as a tool parameter; do not overwrite in silence | `ffmpeg-mcp-lite` confine `convert` and leave `merge`/`subtitles` with `output_path` free, in the same code base |
| **R10** | **Validation lives in the core, not on the surface** | The Kordoc CLI ignores `KORDOC_ROOT` and read out of the root with `exit=0`. **FileX has four surfaces** |
| R11 | The real guy decides by **contents**, not by extension | In a converter the extension **choose the engine**. And the ADS eludes it on the other side: `entrada.png:oculto` he got to the engine on the three MCP |
| R12 | Normalize the output name; ban ADS, reserved names, end points and spaces | **A given vector 29 was an ADS.** Renamed opaque in the staging also closes the injection of options |
| R13 | The *roots* of the client **intersect** with the server list, they don't replace it; **without customer roots is degraded to the unchanging list, it is not fault** | `index.ts:181` replace. **IMPLEMENTED, not only implementable — MEASURED** (`mcp-cabos-sueltos.md` §2): the conditional pattern is **eight lines** (`bench/salidas-mcp-cabos/cabo2_roots.py`) and is proven in **the four configurations** (2 were × client with and without roots) **and against the real customer**. The key is that **the solution decides if you ask**: return the marker `ListRoots()` shoot the `-32021`; return a `ListRootsResult` hand-built it and **never abort**. **Cachear the roots by session is server work**: the solution runs once **by tool that asks**, not one per session |
| R14 | The mistake name the **capability** that is missing, never the **command** that installs | kordoc responds with its own CLI; docling with `pip install openai-whisper` |
| R15 | Describe `path` like the model didn't know anything | The 14 reference tools declare `"path": {"type":"string"}` without description |
| **R16** | **The argument of SALIDA is as dangerous as the entry point**: validate the target against the writing root **before** to build the command line; write to a staging output and move only after validating | The three multimedia MCP write off the root, including `C:\Windows\Temp`. **Arbitrary writing does not come from FileX, comete FFmpeg or sharp** |
| **R18** | **A self-employment and DESECHABLE work directory for conversion, with the `cwd` the child process within it. It is not enough to validate the route of output.** When finished: list the directory, compare with what is declared (point 5 of the contract, §4.2), collect files that are part of the output, and delete it whole. **⚠ A measured cost requirement, verified on 21/08 at 14:00.** With R18, point 5 costs **+11,0 %** of the contract (0,4254 → 0,4722 (ms) and **enters the hot road**; **without R18, about a real directory 1 000 files, costs 3,66 ms — ×8,6 the whole contract—and it gets him out of it** (`bench/contrato-quinto-punto.md` §2.2). **This raises your priority: R18 is what makes the fifth point viable, not a companion of his** | **MEASURED** (`bench/aristas-nominales.md` §5.2). **There are engines that write out of fate and in `cwd` of the process:** `ffmpeg -i x out.mpd` leaves the DASH segments (`init-stream0.m4s`, `chunk-stream0-00001.m4s`, **528 KB**) in the work directory and delivers a `.mpd` of **1,2 KB useless**; `magick … out.html` produces **two** files in the destination and a third party (`u_map.shtml`) in the `cwd`. They showed up like **33 files not ordered in the root of the repository**. **R8 and R16 assume the engine writes where it is said: these two do not** |

> **The exception of R8, and it's the only one that gets measured — `inspect` (`bench/mcp-cabos-sueltos.md` §5.4).**
>
> | File | Bytes | `ffprobe` | Copy | **Copy / `inspect`** |
> |---|---:|---:|---:|---:|
> | `trivial.png` | 316 | 36,1 ms | 1,0 ms | 0,03 |
> | `tipico.mp4` | 16.246.490 | 44,6 ms | 10,0 ms | 0,22 |
> | `patologico_16bit.tif` | 72.001.016 | 70,2 ms | 45,6 ms | 0,65 |
> | **`fuente_4k.mp4`** | **127.932.819** | **57,8 ms** | **76,1 ms** | **1,32** |
>
> **R8 applies to any operation that delivers the route to an external engine that will read the content.** For `inspect`, where the engine only reads headers and the window is tens of ms, **the staging costs 1,32× the operation itself** about a file 122 MB (cross point) ~90-100 MB on this machine, and depends on the disk): `ffprobe` it's late 36-70 ms **almost regardless of size**, while copying grows linearly.
>
> **The right way out is not to "supply R8 in `inspect`», it's just getting out `inspect` of the external process:** read the metadata **in process**, that `bench/coste-verificacion.md` already **145× cheaper**. So the external motor, window and need for staging disappear at the same time. **Converge with the correction already applied §4.2 —remove «(`ffprobe`)» of the contract—but for security instead of for cost.**

> **And the mechanism with which it was written R8 was the wrong one — MEASURE** (`mcp-cabos-sueltos.md` §5.2). The justification read: “to replace the entrance for something else while the engine reads». **That vector doesn't work on either of the two platforms**, and for reasons **opposite**: in Windows the mandatory block **deniega** replace, delete and move; in POSIX the three are allowed, but **the open descriptor keeps pointing to the original inodo and the engine reads the same**. **The only vector that works in both is to write EN SITE about the same inodo**: the route remains valid, `realpath` it keeps giving the same thing, and the bytes are other. **No validation of routes detects it, because there is nothing to detect on the route.** And FFmpeg turned the poisoned file into **`returncode 0`**.
>
> *(The classic vector **yes** works on the **23-53 ms** between the process starts and opens the file. It is short, and R8 closes it the same — so the staging goes immediately after validating.)*

**What remains FileX's own work, and does not cover any reference:**

- **The message opaque (R4)** and its equivalence of latency. None of the five probed servers do so.
- **Confinement against external processes (R8, R16).** All references validate for *read them*; FileX validates for **other process** lea and type, with a window of minutes.
- **Hostile content.** **`policy.xml` own of ImageMagick** — none of the six orchestrators distribute it and two of them distribute it *weaken* by `sed`. It's the classic vector.
- **Limits that don't cost zero.** The dominant failure of the sector is not "faltan limits" but "the limits exist with default 0». Timeout per conversion, memory cap, input and output size, page number or frame.
- **Never return `stderr` raw to model.** Watched live: docling-mcp responded `pip install openai-whisper` to the agent; `video-audio-mcp` reenvia 872-1.228 compilation banner tokens, **which is also an oracle of buried existence**.

---

## 5. Non-negotiable rules, with their evidence

| Rule | Why |
|---|---|
| Invoking engines like **process separated, without shell**, with arguments in array | No GPL contamination and no injection. morphos uses `bash -c` + `fmt.Sprintf` and has CER |
| **Check the output always** | The `.avif` that was PNG |
| **Sounding abilities, not deducing them** | `av1_nvenc` list and non-functional |
| **`torch.cuda.is_available()` in every startup of the sidecar** | `pip install surya-ocr` degraded torch to `+cpu` **without a single mistake** |
| **`session.get_providers()`, no `get_device()`** | onnxruntime return `'GPU'` while running on CPU |
| **`-map 0` explicit in FFmpeg** | By default, you discard the second audio track, in silence |
| **Filter by `language_probability`** | Whisper freaked out `Thanks for watching!` on a pure tone (0,35 compared with 0,91–0,97 in real voice) |
| **`distil-large-v3` ≤30 s, `large-v3` above** | impata distille (WER) 0,00 %) in short clips, but it gives 4,4–4,6 % of WER in 308 s for the seams of the windows 30 s |
| **HEVC is where the GPU is paid** | 8,4× compared with 2,7× in H.264 |
| **Account the NVENC bitrate deviation** | Deliver a 8–11 % more bits of orders, compared with the +1 % of x264 |
| **Do not use the full GPU pipe** | `-hwaccel cuda -hwaccel_output_format cuda` gives −13 % to +3 %, and **−34 % with climbing** |
| **The OCR resolution is chosen by the ENGINE ADAPTER: `ppp_ocr = max(min(nativos×1,25, techo), 100) × k(motor)`** *(the order `min` and `max` corrected 22/08: the ceiling overturned the floor to `n ≤ 80` and ordered 75 dpi on an original 60 — **16,78 points**, `bench/corpus-d5.md` §2)* | **There is no GLOBAL dpi REGULATION — ACTION 21/08 at 14:00** (`bench/ppp-y-normalizacion.md` §2). The two previous versions are refuted: ~~×1,4 relative~~ and ~~200 absolute~~. **Ppps are not the unit** (the same bit map in three pages gives 19,13 / 19,63 / 36,24 % **to the same dpi** and it matches **to the hundredth** to the same pixels, 24 cells), **and neither are they a fixed factor nor a fixed width**. **Seven configurations on the same document give optimal between ×0,50 and ×1,80**, and ×1,4 on `d3` the same file is **safe for PaddleOCR (3,80 %) and catastrophic for RapidOCR+R6 (46,84 %)**. **Floor 100, with maximum climb ×1,25** (×1,4 it's just safe in 4 of 8 couples). **⚠ And the 22/08 change HOW it is fixed `k`, not where he lives** (`bench/k-por-motor.md`, 396 cells): **the `k` optimal is the PAR (motor, document)** —engine 23,2 % of variance, document 0,1 %, **interaction 76,7 %**, that is just the term that the formula assumes null, and **the argmin `escaneado_d4` he's the best `k` fixed only on 3 of 9 settings**. It is fixed by **minimum repentance on several documents** (0,34–2,81 points 9 of 9) and **repentance is published, not the CER of the document where the**. Corrected: **Docling+RapidOCR+R6 ×1,00 → ×0,875** (rounding costs 7,72 points `d4c`) and **Tesseract ×1,50 → ×0,875 `psm 3` / ×0,75 `psm 11`** (the ×1,50 was the EFTER of eleven factors: repentance 176,31 compared with 2,51). **And two variables weigh more than the `k`: the `--psm` (42,78 points) and the RASTERIZER (33 points) — no `k` is comparable between reports without declaring the two.** **Cost: the internal top of the engine** (RapidOCR cuts to 2 000 px; above 233 dpi receives the identical array. Detail in §4.5 |
| **Putting ALGÚN dpi limit even if there is no quality roof: it is VRAM budget** | Sweep up 400 dpi with **one page** took PaddleOCR to **11 942** and EasyOCR to **12 037 of 12 288 MiB**, **without making mistake** (`ppp-y-normalizacion.md` §7). **The cost of not applying the rule is 10 GB** |
| **Fix the standardization of the RapidOCR detector: `mean/std` of ImageNet — but ONLY in `PP-OCRv6 small`** | **72,2 CER points by six numbers** on that checkpoint, with **0 regressions in 15 documents**. **But blindly applying it to the family gets worse 12 of 42 cells, with +42,50 points `PP-OCRv4 mobile` on a LIMPIO document of the gold standard** (`ppp-y-normalizacion.md` §3.4). **The unjustness is universal — the eight `inference.yml` declare ImageNet and RapidOCR apply 0,5 at eight – and the damage is not.** It's like **table by checkpoint**, not as a global fit. Docling inherits the defect and corrects from the outside, at no cost. §4.5 |
| **The language of the OCR departs from a LISTA BLANCA, never from the user's entry** | **`-sOCRLanguage=osd` revitalize Ghostscript with `0xC0000005`** (violation of access) **without returning an error code**. Same family `av1_nvenc`, with the price up: here is no mistake to capture. **And choosing the language badly costs 13,6 real CER points and does not cost a millisecond** (`bench/verificador-ghostscript.md` §5.1, §5.5) |
| **G6: if the output has the SAME signature that the entry and that was not what was requested, it is suspicious** | **Atrapa 22 of 22** the emblematic flaw (`magick x.png y.group4` → rc=0 and a PNG), **where the signature vocabulary catches 0**, old or new. **Costs 0** (the two signatures are already calculated) and **0 false positives** on the 53 of the gold standard `aviso`: is calibrated over **one single motor** (`bench/firmas-contrato.md` §7.1) |
| **Point 1 of the contract does not apply to the 23,6 % of the formats, and there they do not apply the 2 nor the 3** | De 381 formats with veredicto, **90 they don't have a marker**. **No verification 500 signatures because there are no 500 signatures**: or the verification of those that exist and are declared `no_aplica` in which no, or less formats are declared. Coverage goes in **four states**, not in a boolean — before `1_firma` I was worth it `True` in the 100 % of files evaluating the **12,4 %** (same as above §2.1, §3) |
| **Check that the engine didn't write out what it was declared** | `ffmpeg -i x out.mpd` let go **528 DS segment KB in the `cwd`** and delivery 1,2 KB useless; `magick … out.html` produces **two** files in the destination 5 of the contract (§4.2) and rule **R18** (§4.6) |
| **Do not presume that CPU and GPU give the same output** | **5 of 21 cells differ**, and the CPU is better in two and worse in three. All OCR regression test **fix the device** (`bench/corpus-d4.md` §9.3) |
| **Fijar `OcrOptions.scale` always, explicitly** | Its defect is **3,0 → 216 fixed dpi** for any document. `scale = ppp_objetivo / 72` |
| **VRAM budget is set by motor and by resolution** | EasyOCR: **5 026 MiB** with the image extracted → **11 877 MiB to 300 dpi**, to 411 MiB to exhaust the card «+2 079 MiB” of the phase 2 underestimate **5×** |
| **Verify CABECERAS in process, not with `ffprobe` — but PYXELES with external probe** | 0,372 ms compared with 54,06 ms: **145×** for heads, and in 15 of 39 orders the subprocess cost more than converting. **REFUTADO PARCIALMENTE 21/08 at 14:00 for the other regime:** `magick` measures the same ink in **138 ms** where the reader is in process **2 834** on 1920×960 (**×20,5**), and **the crossing point is at ~0,1 Mpx** (`bench/contrato-quinto-punto.md` §4.3). **It's two regimes, not a single rule** |
| **Strength what the engine cannot deduce; do not force what already deduces well** | To force the codec "by default" of the muxer `image2` **writes a JPEG inside a `.ppm`**: worse than not forcing anything. **A declared value "by default" is not a sound capacity.** Force the muxer, track mapping and coding restrictions (`bench/invocacion-aristas.md` §7.2) |
| **`-frames:v 1 -update 1` when fate is a unique image** | Recover **13 of the 27** edges of the residue: it is the flag with better ratio of cost/benefit measured (edem §5.2) |
| **`imagen → pdf` with density SHOWED TO THE PAGE, not fixed** | `-density 150` removes the mark P7 and keep giving **a A3 and a half**; calculating the density to fit: **A4 accurate and 7 of 7 Complete**, with the **6 of 6 degradations P7 disappeared** (same as above §6) |
| **All sounding of the same engine's ESCRITOR and LECTOR pairing capabilities** | `ffmpeg -i x m.rgb` use the muxer `rawvideo`, **ignores the extension and blows the `pix_fmt` of the entrance**: the file called `.rgb` does not contain RGB (imdem §7.1) |
| **`stdin=DEVNULL` in all subprocess** | See below |
| **All long operation returns a `job_id` when you start** | See below |
| **`mcp>=2.0.0` on FileX server** | See below |

### 5.1 `stdin=DEVNULL` in all subprocess — **MEASURED**

All subprocess runs with **`stdin=DEVNULL`**, with the **non-interactive flags** (`-y`, `-nostdin`), with **timeout on the server side** and **killing the process tree**, not just the father.

**Order matters: `stdin=DEVNULL` first, the flags later.**

**Evidence:** `video-audio-mcp` **the entire MCP session hangs** in the most common conversion that exists — FFmpeg inherits the JSON-RPC pipe as `stdin` and he's waiting for someone to answer `Overwrite? [y/N]`. **1,4 s with `-y`. Infinite without him.**

And the detail that makes this a rule of construction and not a discipline: **the same file passes `-y` in its 7 invocations for `subprocess` and in none of his 32 by `ffmpeg-python`**. It is not that his authors ignored the problem: they solved it in one way and forgot it in the other.

> **A discipline to be remembered at each point of invocation is not a defense.** We have to close it in the **process construction**, where no way can step.

#### `-y` is NECESSARY and **NO SUFFECTIVE** — A/B as a result of the (`bench/mcp-cabos-sueltos.md` §4.3)

This is no longer a command note and becomes the whole reason for the rule. A minimum MCP server with **two identical tools except in one line**, running the same sequence **with `-y` everywhere** and on **new output routes**:

| Tool | Difference | Hanging |
|---|---|---:|
| `conv_heredado` | `stdin` **don't touch** → inherits the JSON-RPC pipe | **2/5** |
| `conv_devnull` | **`stdin=subprocess.DEVNULL`** | **0/5** |

**And the variable that shoots it is narrower than it seemed: it is not “a pipe”, it is the pipe that the MCP server is reading at once.** With mute pipes outside MCP, 0 of 15 sequences hung; with the live JSON-RPC pipe, 2 of 5. **The child and the server reading loop compete for the same descriptor.**

> **A review that conforms to “Does it go `-y`?» it's good for a code that hangs the session 40 % of the times.** AND `-nostdin` it's not enough for itself, either `-y` in the controls, but **is another flag more than to remember to put at each point of invocation**. Only `stdin=DEVNULL` in the process builder can not be forgotten, **because there are no points of invocation: there is one.**

**Scope of the failure, extended — MEASURED:** of 1 tool reproduced end-to-end is passed to **6 of the 26 that play FFmpeg**, with classification of the 27 made **by AST** (reproducible, not manual counting): **zero `overwrite_output()` and zero `stdin=` in the entire file**. The contrast is of three orders of magnitude: **554-695 ms if the route of output is new, infinite if already exists.** The 20 remaining covered by the classification, **not for implementation**: that's still **PENDING**.

**And killing the tree doesn't always reach the grandson —:** a `ffmpeg.exe` survived a `taskkill /F /T` on the server. **FileX needs explicit inventory of the processes it launches** (job object in Windows, process group in POSIX), not trust in the parent-child relationship.

*(`ffmpeg-mcp-lite`, for his part, he left processes `ffmpeg` orphans alive **13 minutes** after his server died, that's where he killed the tree.)*

### 5.2 All long operation returns a `job_id` when you start — **MEASURED**

**Never conditioned on a boolean, never bifurcating between "fast block" and "lenty returns asa": a signature, a behavior.**

**Evidence:** `ffmpeg_convert(… "webm")` on a clip **5 seconds** he overtakes the **900 s** the model received `TimeoutError` **and conversion was completed well**: on disk, a WebM was left VP9 valid 559 046 B with the exact duration and geometry. **The job was done and the model couldn't know**; an agent would reinvent and repeat computing already performed.

It's the fault mode that the handle pattern solves — **but only if the handle is delivered when it starts, not when it's finished**. With a `convert()` blocker, FileX inherits this fault as well. And fork is not worth: **you can't know in advance**, as it shows that a clip of 5 s superase the 900 s.

### 5.3 SDK version restriction: **`mcp>=2.0.0`** — **MEASURED**

- ~~**Tasks (SEP-1686) was ELIMINATE OF THE Specification**~~ — **HECHO is held and the CAUSA is cut; corrected 04/09/2026** (`bench/tasks-protocolo.md`, C48). **Tasks cannot be used today, and for two stronger reasons than "they removed it from the specification." (a) The SDK does not bring the mechanism:** in `mcp 2.0.0` there are no `mcp/{client,server,shared}/experimental`, `grep -rn "enable_tasks\|TaskStore"` gives **0 lines** and `dir(Server)` he doesn't have a single attribute `task`. **((b) The client does not declare the capacity:** Claude Code **2.1.260** announces `roots` and `elicitation`, and **`tasks` it's not** — a `Task` native would be code dead. **What does still exist are the cable TIPOS, and only the era `2025-11-25`:** 18 types of task in `_v2025_11_25` and **0** in `_v2026_07_28`. `mcp.types` reexport the module **aggregate** of the two eras, so `hasattr(types, 'CreateTaskResult')` gives `True` and **it means nothing**: is the union, not the current era. **So the `job_id` you have to build it whole:** `job_status` / `job_result` / `job_cancel`, with the SEP state vocabulary-1686 (`working`/`completed`/`failed`/`cancelled`; the fifth, `input_required`, does not apply while FileX does not choose), a probe interval suggested by the server (~1.000 ms for conversions) and a TTL. **And it's not a preventable re-implementation:** the mechanism **can be** hand-to-hand remake — the four `tasks/*` are recorded with `add_request_handler` and **respond from tip to tip, `rc=0`**—, but the SDK **no, no** capacity and customer **she doesn't ask**; and half face — to persist on disk, to kill the process tree, TTL — you have to write it the same way, because the CLI, the watcher and the API **they don't speak MCP**. **Cost measured from the three outputs:** withdrew `job` save **153 tokens catalogue (9,27 %)**; to stand the two costs **+22 (+1,33 %)**; keep it up 0 and it's recommended. **Check when a client declares `tasks`** — the check is an execution ~7 and is written in `bench/salidas-tasks-protocolo/`.
- **The state of work persists on disk**, not in memory of the session. The source failure is that **the work survived the one who expected it**: if the `job_id` only lives in the process of the MCP server, a fall or a reconnection reproduces exactly the fault that was wanted to be fixed. A JSON for work in the state directory also serves the CLI, the watcher and the API: **the four fronts see the same work.**
- **`job_cancel` kills the process tree**, not only marks the state.
- **`mcp 2.0.0` negotiates the protocol `2026-07-28`** — there are **three** you were at stake (2024-11-05, 2025-11-25, 2026-07-28), no two. **Incompatibility is asymmetric:** a server 2.0.0 talk to customers 1.8.1 and 1.29.0; **a server 1.8.x dies before a client 2.0.0** (process failure, no protocol error).
- **The three prices to set `>=2.0.0`, to hold:** `mimeType`→`mime_type`, `isError`→`is_error`, `inputSchema`→`input_schema` (mechanical but total migration); `ctx.meta` no, no `progressToken` and **the old pattern fails in silence**; and the body of a tool that asks for roots **run twice** by call, so you have to write them down to that line.
- ~~**PENDING:** measure `mcp 2.0.0` against real customers.~~ **MEASURED on 21/08/2026 (`bench/mcp-cabos-sueltos.md` §1). The restriction is maintained, and the result is removed by half section:**

#### What the real customer negotiates, and why he changes priorities — MEASURE

A server on `mcp 2.0.0` spoke **without friction** with **Claude Code 2.1.238** (zero mistakes, zero warnings of deprecation). But what was negotiated **it's not the modern era**:

```json
{"protocolo_negociado": "2025-11-25",
 "client_capabilities": {"elicitation": {}, "roots": {"list_changed": true}},
 "client_params": {"client_info": {"name": "claude-code", "version": "2.1.238"}}}
```

- **Claude Code negotiates `2025-11-25`, no `2026-07-28`** — go **one was behind** of the `LATEST_PROTOCOL_VERSION` of Python SDK.
- **Consequence 1: `session.list_roots()` works.** The `NoBackChannelError` of `bench/sdk-mcp-capacidades.md` §2.3 it's real, but **today you don't shoot with this client**.
- **Consequence 2: `Resolve(ListRoots)` use the classic track**, no `InputRequiredResult`. **The body of the tool is NOT executed twice with this client.** The rule of idempotence **remains necessary** —the customer will be updated— **but it's not urgent**.
- **The client declares `roots` with `listChanged: true` and `elicitation: {}`** (no `sampling`), **send a root** —the project directory—and **- No `progress_token` in every call**, more an extension of its own `claudecode/toolUseId`. The progress channel is available without asking for it.

> **The recommendation is reinforced, not weakened: to build on `mcp>=2.0.0` it's the right thing to do right because it negotiates down.** FileX is written once and works in the three eras. **What needs to be removed from the plan is urgency**: the code `Resolve(ListRoots)` you have to write it, but the way that you exercise today is the classic.

**A operational detail of distribution, MEA and with human cost:** by adding a server to the `.mcp.json` of the project, `claude mcp list` returns `⏸ Pending approval (run 'claude' to approve)`. **Any change in the `.mcp.json` back to leave the server pending, and the approval is interactive.** A `filex init` that writes the `.mcp.json` **does not leave the connected server**: a human step is needed, and it is appropriate to say it in the installation documentation instead of the user discovering it.

Complete detail in `bench/sdk-mcp-capacidades.md` §3.6 and §5.2, and **the actual customer test `bench/mcp-cabos-sueltos.md` §1**.

---

## 6. Known pitfalls (he already fell on them; not repeating)

1. **Measuring with noise is not measuring.** A NVENC batch that coincided with a median discharge 14 513 compared with the 1 973 actual: **error 7,4×**. Uses `bench/lib/harness.sh`, which takes medium n≥9, registers the GPU status before and after, and labels each measurement as `limpia` or `SUCIA`.
2. **Windows Defender inflates the first startup** of a newly compiled binary (41 → 110 (ms). Heat before measuring.
3. **Surya 0.22.1 it's no use**: it's no longer a model in process, it throws a container `vllm/vllm-openai:v0.20.1` that reserves the 85 % of the VRAM (10,4 GB of 9,7 and hang without exception. **Marker inherits the block.**
4. **`onnxruntime-gpu` 1.29.0 demands CUDA 13** and falls to CPU in silence while affirming the opposite. Use **1.22.0**.
5. **docling 2.120.3 it's got a bug**: filled in `EngineConfig.paddle.use_cuda` and `.torch.use_cuda` but **forget it `.onnxruntime.use_cuda`**, which is the default backend. Another reason to use `backend="torch"`.
6. **The two reference MCP servers do not fit in a venv** (`mcp~=1.8.0` compared with `mcp>=2.0.0`). That's why there are three separate environments.
7. **`magick compare -metric SSIM` returns 0 for identical images** in this build: it behaves as a dissimilarity. Use PSNR and RMSE.
8. **Clonar in Windows needs `git -c core.longpaths=true`** for some repos (gotenberg failed by a test file in Swedish).
9. **A verifier written literally from the specification gives a 17 % of false positives.** The first version of the prototype gave **9-10 false positives on 53 correct outputs**: tolerance ±10 ms impossible for plot codecs (a plot of MP3 hard 26,1 ms), AVIF with ceiling 12 bits counted as degradation, `magick identify %x` back **pixels per centimeter** for PNG, the bitrate treated as a contract instead of as a request, the defaction of a row between CSV and JSON… **The ~85 lines of exceptions are not a further refinement: they are part of the contract**, and none of them deduces §4.2. *(And a pearl: `"aac".lstrip("a_")` returns `"c"` — `lstrip` operates on a set of characters.)*
10. **Rasterization a PDF to fixed dpi is a measurement error, not a comfortable parameter.** The harness of the phase 2 from OCR, I was rasterization everything 200 dpi; `escaneado_d2/d3.pdf` they carry images of **100 native dpi**. That's him ×2 interpolation **produced three figures of CER that seemed to be a limit of the engines and were not** (PaddleOCR in d3: 75,9 % to 200 dpi, **2,5 % to 100**). Any stage that rasters should read the ppps from the source. See `bench/gpu-fase2.md` (header warning) and `bench/ocrmypdf.md` §3.4.
    **Matiz MEASURED 21/08 (`bench/ocr-ppp-nativos.md` §4), and it's important not to overrun:** the artifact **does not affect the four engines alike**. In **d2 worth zero** for PaddleOCR and EasyOCR (the 43,0 % EasyOCR is a real fault), and **d3 is single motor**: the **+73,4 points are all from PaddleOCR**, while for RapidOCR (**−11,4**) and Docling+RapidOCR torch (**−17,7**) the old figure 200 dpi was **your best result**. **«Native dpi is always better» is false as general rule**; what's true is that it's always **faster** (×1,48 to ×3,13) and **cheaper in VRAM** (up to 6 851 Less MiB), and more precise **with the engine that solves the case**.
11. **`realpath` is a DoS vector.** A route ~6 000 components **5-16 s**, and `realpath(strict=False)` follow routes of boundless links. Lexicon tops **before** to resolve: rule R17 of §4.6.
12. **A subprocess inherits your `stdin`.** FFmpeg without `-y` on the JSON-RPC pipe hangs the entire MCP session, forever §5.1.
13. **A single-hylo noise witness is blind to multi-nucleus containment.** The Project Witness—a Python Determinist Loop Before and After Each Tanda— **tag `limpia` a batch that came out ×6,8 on the same control of the previous report** (V6 `framemd5`: **879 ms compared with 129 ms**). With 12 cores, a monohilo loop **fits into a free core and doesn't find out**, while external probe go several times slower. **Two witnesses are required: the monohile measures the DERIVA inside the batch; one process release measures the LEVEL of loading the machine.** See `CLAUDE.md` §3 and `bench/verificador-ghostscript.md` §4. *(Calibration at rest that goes free: `ffprobe -version` 26,5–26,8 ms; **`gswin64c --version` 121,7 ms** — Ghostscript's late 122 ms to load your 27,7 MB of DLL before looking at the file, and that number is the one that makes the comparison with GPU engines just.)*
14. **A catalogue of edges without the `build` as a dimension lies in some machine.** `svg→png` with `magick` is **real in Windows and nominal (rc=1) in the Debian container**; `epub→pdf` is **with Calibre and nominal with LibreOffice**; `png→ico` is **real by FFmpeg and nominal by ImageMagick**. **The minimum viable edge is `(origen, destino, motor, parametrización, build)`** (`bench/aristas-nominales.md` §9.2). **Confirmed from another lane 21/08: the `build` decide 19 of the 33 dead departing semiarists of FFmpeg** —non-compiled encoders— **and the `parametrización` other 8** (`bench/invocacion-aristas.md` §3.2).
15. **The GPU lock of the project is not machine.** `gpu_acquire`/`gpu_release` use a file **inside `bench/`**: excludes other agents from FileX and **he doesn't see another session on the same machine**. A test of VRAM in `D:\Work\research\ASR` occupying **11 754 of 12 288 MiB** left a batch **12 minutes without processing a single image** (`bench/ppp-y-normalizacion.md` §1.3). **If the GPU goes slow and the lock is free, look at the PIDs.** That it's a machine thing **PENDING**.
16. **The noise witness needs his own tope.** With two agents in parallel, `ffprobe -version` he came to **×94,6** of the rest and **exhaust a timeout 60 s**, lying a whole lot. **A witness who can lay down the measurement is not a witness:** cap 20 s, returning the cap and marking `SUCIA` (`bench/contrato-quinto-punto.md` §9). **And the absolute numbers of different tandas are not comparable:** the same fidelity suite on the same files gave 46 332 ms in a session and **70 693 ms** in another.
17. **This ImageMagick is Q16-HDRI and write the crudes to 16 bits/channel.** # Releer a `.rgb` with `-depth 8` **no fault**: consumes half of the file, deliveries **the exact geometry requested** and **pixels rubbish**, and **pass the four points of the contract** (`bench/invocacion-aristas.md` §4.1). Defuses the depth of **bytes ÷ pixels** and choose for **RMSE**. AND **compared against the IDEAL reference DEGRADADA, not against the original in color**: `gray`, `graya` and `mono` yield RMSE 0,35–0,42 against the original and **exactly 0** against its correct reference.

---

## 7. Construction plan

### Milestone 1 — Registration, graph and CLI — **COMPLETED on 22/08/2026**

> **State, criterion by criterion. Three out of four are shown against the real engines; the fourth one can NOT be demonstrated on this machine and is said to be.**
>
> | Criterion | Status |
> |---|---|
> | Converts a file **each category** of the corpus | ✅ `alpha.png→webp`, `patologico_2pistas.mkv→mp4`, `tipico.flac→mp3`, `tipico_texto.pdf→png`. The four with a contract, three of them **6/6** |
> | A motor whose binary is missing **self-excludes and reports** | ✅ `filex motores` list the present with their version **performance** and those absent by their capacity |
> | When **there is no way, explains why** | ✅ three different reasons: no one reads the origin, no one writes the destination, or the destination is only written from unreachable formats — **appointing them** |
> | Resolves 2 steps **and explains why he rejects a path that rashes** | ✅ **CLOSED on 22/08 with the documentary motor** (`bench/hito5-documental.md`). `filex plan a.docx b.pdf` choose `docx→pdf` for LibreOffice and **discards `docx→png→pdf` saying why**: *«rasteriza en `docx→png` and `pdf` supports text: the result would have the correct geometry and not a selectable letter»*. Is the **binary** in the two branches —`--convert-to pdf` gives 456 characters, `--convert-to png` gives 0—, so it doesn't compare motors but paths. **And we had to fix the core so we could say it:** `TOPE_CANDIDATOS = 8` I kept the cheapest eight and a path that rasterizes costs +1000, so as soon as there were eight good alternatives — with only LibreOffice there were seven— **the rejection stopped explaining without any test noticeing**. Now it has reserved space: it is explained, not chosen |
>
> **What is demonstrated today against a competitor:** `patologico_2pistas.mkv` has **two audio tracks** and the output has **two**. ConvertX and SnapOtter Deliver **a** and declare success `-map 0` explicit, and it's the reason that he's in the rules.
>
> **And a self-correction of the milestone itself, found when testing:** the penalty for loss was **in the edge** («origin with loss and destination with loss”) and made the graph prefer `mkv→flac→mp3` on `mkv→mp3` — one more step, one huge intermediate and **exactly the same code with loss at the end**. It's going for **road**: are counting the steps that are SCRIBEN with loss and the first one is forgiven. With regression test.
>
> **Debt declared:** (1) ~~`bench/scripts/verificador.py` it **it matters** from `bench/` instead of living in `filex/` — moving it now would break the dates `file:line` of twelve reports and of the gold standard~~ **CLOSED on 22/08, and the motive that held it was FALSO: `git grep` especially the tree gives CERO quotes `verificador.py:NNN`** (`bench/hito3-mudanza.md`). They never existed; I gave it by fact without checking it. The only reference with number there is—a traceback in `firmas-contrato.md`— **I was already expired before I moved anything**, because the file grew 405 lines after that report: **traceability broke normal growth, not transfer**. The verifier lives now in `filex/verificador.py`, byte a byte, with the retained line numbers, and `bench/scripts/verificador.py` it's a wrapper that allys in `sys.modules` for the 19 harnesses of `bench/` keep watching **one object-modulum**; (2) the edges `sin_sondear` are 132 of 156: the real sound of abilities by arista is **pending**, and until then they cost +2,0 never to advance to a measure; (3) `Ghostscript.orden` write **a single file** and a PDF of several pages needs `%d`, which is a multi-ficher output and **the gold standard has not even a** (C22).

**What:** portar the transmute record, build the graph led by arista, and a CLI `filex entrada.x salida.y` with self-detection of road: **FFmpeg e ImageMagick** (75 % of the coverage of formats).

**Acceptance:**
- Converts at least one file in each category of corpus.
- **Resolves `docx→webp` in 2 steps** —the only of the three original examples that is achievable in this machine— **and explains why he rejects a path that rashes** the second is what really proves the thesis: to reach is easy, to choose good not.
- A motor whose missing binary is self-excludes and the CLI informs it, instead of failing.
- When there is no way, he explains **why**.

> **Why this criterion was changed — MEASURE (`bench/fidelidad-caminos.md` §1.4).** It demanded “at least one conversion 2 steps: `epub→png`, `docx→webp` or `tex→docx`». **Two of the three are unreachable here, and that's useful information, not a failure:**
> - **`epub→png` and `epub→docx` die in the edge `epub→pdf`**: Gotenberg declares `.epub` between their extensions **but LibreOffice does not have EPUB import filter** — only exports it 500 with **three** Different EPUBs, including those of transmute and docling corpus.
> - **`tex→docx` is unattainable without Pandoc or XeLaTeX**, and none is installed.
>
> **Of the three criteria one met.** They were also the star examples with which `HUECOS.md` §2 and `analysis/00-matriz-formatos.md` they justified the graph: the lesson is that **a motif declared by a motor's catalog is not a motif** (see also `txt→png`, `pdf→txt` and `mp4→pdf`, refuted by execution).

> ### And that criterion must be revised again — 21/08 (`bench/aristas-nominales.md` §8.1)
>
> **`epub→pdf` It is NOT a dead edge of the graph: it is a motor selection failure.**
>
> | Via | Result |
> |---|---|
> | **LibreOffice** inside `filex-convertx` (`soffice --headless --convert-to pdf`) | **`rc=1`, no output** — the failure is reproduced with **another build and other operating system**, so it wasn't from Gotenberg |
> | **Calibre** inside `filex-convertx` (`ebook-convert entrada.epub c_epub.pdf`) | **`rc=0`, PDF of 26 817 B, 565 characters, sentinel `FILEXSENTINELA7743` and table `AX-1` intact**, 7 045 ms |
>
> **LibreOffice exportes EPUB and doesn't matter. Calibre yes, and ConvertX has Calibre adapter** (`calibre.ts`, 26 inputs / 20 outputs). **Then `epub→png` and `epub→docx` in two steps SON achievable**, and what fails is the choice of engine — the known bug of `main.ts:213-229`, which is precisely what the grafo with cost per arista arranges by construction.
>
> **Revised acceptance of the milestone 1, as a result:**
> - **Resolves `docx→webp` in 2 steps** *(remains)* **and explains why he rejects a path that rashes** when the destination admits text *(it remains: it is what thesis shows)*.
> - **New, and it is the one who really discriminates: solves `epub→pdf` choosing Calibre and NO LibreOffice, and saying why.** It is the case where the edge exists, an engine declares it and does not comply with it, and another is. **Requires the container `filex-convertx` up**, and therefore it is fulfilled as soon as the milestone exists 5 or a Calibre adapter.
> - `tex→docx` **it's still unchangeable** in Windows without Pandoc or XeLaTeX; **inside the container** (Pandoc + xelatex are: `md→docx`, `docx→md`, `html→docx`, `docx→pdf` they're **8/8 `rc=0`**).

**Objective best, and you no longer need to wait for the OCR sidecar — MEASURED (`bench/verificador-ghostscript.md` §5.6):** *resolves `pdf escaneado → docx` keeping the text*. **Alcanzable today, without GPU, in 3 of the 4 documents of the corpus, with 0,0 % CER and 438–1 255 ms.**

| Document | 1 step: `docxwrite` direct | 2 steps: `pdfocr8` → `docxwrite` | CER |
|---|---:|---:|---:|
| `patologico_escaneado` | **2 characters — DESTRUCTED** | **99 characters** | **0,0 %** |
| `escaneado_d1` | **2 — DESTRUIDO** | 102 | **0,0 %** |
| `escaneado_d2` | **2 — DESTRUIDO** | 102 | **0,0 %** |
| `escaneado_d3` | **2 — DESTRUIDO** | 173 | **119,0 % (noise)** |

**With three precisions that change how the answer is used:**

1. **The edge of a step doesn't exist.** `docxwrite` direct delivery **2 characters of garbage**, below the threshold P6 — that is exactly the case for which it was warmed. **What exists is the one of TOS steps.** The criterion is met **if and only if the graph can insert the OCR step**, that's just what it is `bench/fidelidad-caminos.md` §6 proposed to demonstrate.
2. **`escaneado_d3` is not resolved by this way.** The repair edge on CPU covers the normal case, not the degraded.
3. ~~**And today the verifier can't distinguish one case from the other**~~ — **updated 21/08 at 14:00, and mid-:** **`ocr: true` in the `pedido` it's all over**, so P5 already invests the demand P9 rises from `aviso` to `fallo`. **But `P9` REFUTED was validated** —8,3 % of sensitivity over 32 actual OCR layers—and **is left in the code marked as unreliable**. **The measured substitute is the agreement between two OCR passes with different languages: 16/16 without mistake, empty band 0,19 points 0,700 and 0,887.** Your price is **a second pass of OCR** (240–1 100 ms), which puts it in the **C** and only for the repair edge. **With that, the edge becomes verifiable — but at a cost the hot road does not pay.** See §4.2 and `HUECOS.md` §5.

**Distribution Cost that goes with this:** **Ghostscript brings the OCR engine but not the language data.** For the road **native** Windows, FileX would have to distribute **2–4 MB per language** (`tessdata`/`tessdata_fast`, Apache-2.0) and fix `TESSDATA_PREFIX` **in the environment of the child process**. *(The `spa.traineddata` this machine exists by chance: it installed PDFgear.)* **For the CONTENTION path that no longer needs — MEASURED** (`bench/invocacion-aristas.md` §9): **8 lines of Dockerfile, 28,1 s and +50 MB (+0,9 %)** add `qpdf 12.4.0` and `Tesseract 5.5.0` **with `spa` included**, and with it **`qpdf` resolves 7 of 7 operations** and the last two cases are closed `no_evaluable` of `referencia.json`. **The actual integration cost of the seven was two engines, 50 MB and 28 seconds.**

> **And a contrast that needs to be known before choosing the OCR engine of this edge — MEASURED:** **the Tesseract 5.5.0 external failure `escaneado_d3` returning a file 0 BYTES, while the Ghostscript's embeby fails in the same document ALUCINANDING 165,8 %.** Mismo motor nominal, **two opposite modes of failure according to the wrapping**; the difference has to be in the preprocessing of each. **It is direct material for severe degradation heuristics: a return engine 0 bytes and another that returns more text than the reference are the same signal seen from two sides** to isolate the cause. *(AND `escaneado_d2` refutes the dpi rule for Tesseract with n=1: **0,00 % to 150 dpi versus 32,10 % to its 100 natives** — to this engine overshow is mandatory, not tolerable. It is the external evidence that sustains the `k` by motor §4.5.)*

### Milestone 2 — NVENC with probing and degradation — **COMPLETED on 28/08/2026**

> **Delivered by the agent H2** (`bench/hito2-nvenc.md`), with `filex/gpu.py`, `filex/motores.py` and `pruebas/test_hito2.py`. **The first two criteria are met point-by-point `FileX.convertir`, n=9:** `hevc_nvenc` defects in HEVC's destination, and `av1_nvenc` it's sounding, fault and **degraded to `libsvtav1` without intervention** — the AV1 he comes out with his two tracks and he's written inside `filex.degradado_de=av1_nvenc rc=-542398533`.
>
> **The third criterion is reformulated, and it is said why.** *«The bitrate deviation is recorded in the metadata»* **is not implemented in a past**: the deviation does not exist when the `argv`. The file is in **I asked**, and the obtained is derived from himself **it's not a constant**: **+9,82 % to 8 Mbps and +24,59 % to 1 Mbps**.
>
> **Two false negatives that would have left the hit "made" and broken** (pitfalls 74 and 75): with `testsrc=size=64x64` the encoders that **yes** they're back `rc=-22` —is the **geometry**, minimum 129×33 and 145×49—; and degrade the codec **do not degrade your flags**: `libsvtav1` with `-maxrate` gives 0 bytes.
>
> **And the premise of B6 REFUTED** (pitfall 76): `HUECOS.md` §4 declared the lot *«the only stage where the 8,39× decides something»* and **the lot DILUYE** —×4,10 on 8 clips compared with **×7,68** about a long, loose conversion—. Gain grows with **duration**, not with file number, and FileX only adds 27,2 ms (+3,6 %) on the `ffmpeg` raw.
>
> **Debt declared:** the contract gives `ok` to the de-bitrate because `verificador.py` **just compare bitrate against AUDIO tracks** — there's no video rule (N24). And the GPU lock around *encoded* needs a line on `nucleo.py` which was of another distribution: the patch and its cost (1 403,6 µs, 0,19 %) they're in §6.5 of the report (N25).


**Acceptance:** `hevc_nvenc` is used by default when the destination is HEVC; `av1_nvenc` it's probe, fault, and degrade to `libsvtav1` **without intervention**. The bitrate deviation is recorded in the output metadata.

### Milestone 3 — Verification contract — **COMPLETED on 22/08/2026**

> **Marker puts the 23/08 by H7 (milestone 7).** The milestone was made and unmarked: the only one who carried it was the 1. Evidence: `filex/verificador.py` (5.241 lines, standard library, five-point contract, 15 fidelity rules, G6 and four coverage states), `filex/contrato.py` as a political frontier, `bench/hito3-mudanza.md` (agent K2) and the tests of the nucleus in green. **With a debt already declared and still open:** the gold standard is a loose test for the point 5 because it does not contain a multi-ficher output (point 2 of the box below).

**What:** post-conversion signature verification, flows and properties. **Before MCP**: without this, all the above can lie.

**Acceptance:** reproduce the three competitors' faults against FileX and that **all three are detected**: deliver a PNG extension `.avif`, lose an audio track, and degrade 16 bits to 8. **Two more than the prototype already catches and the original criterion did not ask:** a **unsolicited re-examined** (point 4 and one **file for 0 bytes delivered as success**. AND **zero false positives on 53 gold standard outputs** — that's the face part (§4.2, pitfall 9 of §6).

> **Three added to the criterion, MEASURED 21/08 at 14:00 (`bench/contrato-quinto-punto.md`):**
>
> 1. **Point 5 it has to run INSIDE of conversion, and the criterion must demand it.** He's the first one **it's not verifiable to posteriori**: without census, **49 of the 53 outputs come down from `ok` to `ok_parcial`**. A verifier that is executed "after" cannot approve this point, and **it's good not to approve**.
> 2. **The gold standard is a FLOJO test for the point 5, because it doesn't contain a multi-ficher output.** The «0 false positives” is supported in four cases manufactured on purpose (HLS, two sequences `%d`, and the DASH that should fail). **Enlarge `referencia.json` with a HLS output and a sequence `%d` I'd close the gap.**
> 3. **And the criterion should include the case `resvg`, that now it does catch:** I9 discrimination **6 of 6** with binary margin (0,00 % ink compared with 18–24 %). **But it's group C, not contract** —costs 32 ms in the best case and **2 454 ms over 1,8 Mpx**—, so **enters the regression suite, never on the hot road**.

### Milestone 4 — MCP Capa — **COMPLETED on 22/08/2026, with a criterion unfulfilled and measured**

> **Marker puts the 23/08 by H7.** Evidence: `filex/mcp.py` (five handwritten tools, `enum` generated from the registry, `Servicio` without a protocol line, `Trabajos` persisted on disk), `pruebas/test_hito4.py` and `bench/hito4-mcp.md` (agent K3).
>
> **The catalogue criterion is NOT met, and is measured instead of dissemination:** the current catalogue **1.503 tokens** compared with the ≤1.200 orders, and **the four tools of the plan also don't fit: 1.350**. What breaks it is the two rules of coverage — the `description` of each parameter costs **460 tokens (30,6 %)** and the `enum` registration **235 (15,6 %)**—, and remove them down to **728**, which is exactly the FastMCP style catalog with which one **15–17 % of silent failures**. **The criterion is poorly calibrated, not the code.**
>
> **And there's a second criterion that this milestone 7 it just measured and it's not fulfilled:** *«a route outside the white list is rejected with the same message **and the same latency** that one does not exist»*. The message is; **latency: ×20,6 in the core (9,4 μs versus 193,3 μs) and ×1,37 by HTTP**, because the lexicon preaching R1 short before `realpath`. **R1 and R4 they're in tension** — `bench/hito7-superficies.md` §7.2.

**Acceptance:** **add an engine does not touch the MCP layer** —appears as a value more in the `enum` generated from the registry, **not as a new tool** (§4.4)—; the catalogue of the four tools **fits ≤1.200 tokens**, measured with `tiktoken`; the answers return route and metadata and **fits in ≤200 tokens saved `inspect`**; a long conversion returns **`job_id` when you start** (§5.2); a motor error arrives to the model as a driveable message **lists valid alternatives**, never `stderr` raw; and a route outside the white list is rejected **with the same message and the same latency** that one does not exist.

### Milestone 5 — Gotenberg for Ophthalm — **COMPLETED on 22/08/2026, by another way than the title**

> **Marker puts the 23/08 by H7.** Evidence: `filex/motor_contenedor.py` (LibreOffice, Calibre and Pandoc in container, with the top **inside** of the container), `pruebas/test_hito5.py` (25 tests, integrations step on their own without Docker) and `bench/hito5-documental.md` (agent K1).
>
> **And the title of the milestone was demented by his own report:** the path is not Gotenberg, but **`filex-c13`** —convertX image with `qpdf` and `tesseract` added—and **`filex-convertx` It's not an image but a CONTENDE**. That's also what closes the yellow criterion of the milestone 1: **`epub→pdf` electing Calibre and not LibreOffice, saying why**.

**Acceptance:** `docx/xlsx/pptx/odt → pdf` container, with the 132 imported and filtered extensions. Degraded with a clear message if the container is not lifted.

### Milestone 6 — Sidecar de IA — **COMPLETED on 28/08/2026, with the criteria REESCRITO and verified**

> **Delivered by the agent S6** (`bench/hito6-sidecar.md`, `filex/sidecar.py`, 52 stdlib tests, **zero new units**: TTL, LRU by VRAM, admission by the straight `min(ordenada + pendiente × Mpx, tope)` **before each page**, recycling killing and relaunching, **a worker by (motor, device)**.
>
> **The old criterion was not unverifiable only by the number: its premise MATABA THE PROCESS.** With `faster-whisper` loaded before RapidOCR, **10 of 10** die with `rc=0xC0000409` **without exception to capture** — two `cudnn64_9.dll` in different `.venv-ai`, and decide the first one, investing the order, 0 of 10 (pitfall 82). **«Two resident models” had to say how many PROCESSES**, and the safe answer — one by motor — costs +98 MiB.
>
> **And a variable that no version of the criterion named: the DURATION of the audio moves the VRAM** (+1 054 MiB of 11 s a 308 s). It is the pitfall 68 in the audio model.
>
> **Measured profiles against ceiling 8 909 MiB:** `distil` + RapidOCR + NVENC to **8,882 Mpx** → **7 187, COMPLIANT**; with `large-v3` and audio 11 s → 8 917, **unfulfilled by 8 MiB**; with audio 308 s → 9 531. Precision: **distance of edition 0 in the three documents**, metric `acentos`, with the steel. **`d3` and `escaneado_d4` are left out of the criterion and not promised.**
>
> **Against what is expected: the lot order is from the ENGINE.** Descending wins 5 350 MiB in EasyOCR and **loses 77 in RapidOCR** (5 of 5 with the same sign); it is fixed by **minimum repentance**, as the `k`.


**What:** Python process persistent with LRU registration by VRAM and TTL. faster-whisper (`distil` ≤30 s, `large-v3` above) and Docling with RapidOCR in `backend="torch"`.

**Acceptance:** models are downloaded by inactivity and the peak of VRAM does not exceed the ~8,7 GB with two more NVENC resident models. The PDF OCR scanned from the corpus recovers with editing distance 0.

> **Measured VRAM Notice:** **PaddleOCR picted 12 025 of 12 288 MiB** with images to 600 dpi — a 263 MiB to exhaust the card. **And EasyOCR arrives 11 877 MiB with images on its own 300 dpi, half resolution, on a one-page document** (`bench/ocr-ppp-nativos.md` §7.2). **Overshowing consumes the VRAM that the steel company budget does not have**, in addition to worsening the accuracy (dpi rule in §5, motor budget **and by resolution** in §4.5, pitfall 10 in §6).
>
> **And the acceptance criterion of this milestone must be read with the canon table in front:** «the PDF OCR scanned from the corpus recovers with editing distance 0» **it's already done today** in `patologico_escaneado`, `d1` and `d2` with Docling+RapidOCR torch (0,0 % of the CER in the eight resolutions). **What is not fulfilled is d3**, and only PaddleOCR solves it (2,5 %, **2 characters 79**). The corpus, said by its own report, **no longer measures difficulty: measures engine selection** — see `HUECOS.md` §5.

> ### What this milestone changes after 21/08 — I'm saying, and it's three things
>
> 1. **The GPU ceases to be a requirement for the OCR.** With the standardization of the corrected detector (§4.5), **RapidOCR ONNX with PP-OCRv6 small covers the entire corpus**: `0,00 / 0,00 / 0,00 / 3,80 / 18,62 %` on pathological, d1, d2, d3 and `escaneado_d4`. **Win PaddleOCR in four of the five rows, start at 3,7 instead of 18,4 and on CPU it costs 0,32–1,18 s per page.** *(And that, not the dpi hypothesis, is what changes the milestone: the hypothesis “CPU to natives ≈ GPU to 200 dpi» is only fulfilled in d3 (×1,05) and almost d2 (×1,37); **flaw in d1 (×2,26)**.)*
> 2. **There's a second track without a card, and it's the cheapest of all for the normal case:** the **Tesseract Embezzled in Ghostscript** gives **0,0 % of CER in pathological, d1 and d2 to native dpi `spa`**, with **VRAM 0** and **cold load 122 ms compared with 3,4–17,3 s** GPU engines. **Failure to hallucinate d3 (165,8 %)** — a different fault mode from the GPU engines, which return little text. **For a CLI that converts a file and ends, the load in cold ES the cost**, and there the difference is **28× to 142×** in favor of the CPU.
> 3. **Acceptance criteria need a new case**, 'Cause the old man is already up to it: **`escaneado_d4` exists** (200 native dpi, accented Spanish, four font sizes) and no low engine **18,62 %**. **That's the margin of improvement that the milestone 6 has to move**, and it's the first time the project has a figure that's not 0,0 % not a switch.
>
> ### And what changes to the 14:00, affecting the budget of this milestone
>
> 1. **VRAM's budget has to carry the `k` the engine inside, not only the resolution.** With **one page**, sweep up to 400 dpi took **PaddleOCR to 11 942** and **EasyOCR to 12 037 of 12 288 MiB, without making mistake** — to 346 and 251 MiB to exhaust the card. **RapidOCR corrected stays in 4 439 MiB and its curve is flat above 233 dpi per construction** (cut to 2 000 px). **It's the only one of the three with a VRAM roof attached by the engine itself, and that's their second real advantage.**
> 2. **The recommended route wins a condition:** RapidOCR ONNX with PP-OCRv6 small **and corrected normalization** remains the election — **with 0 regressions over 15 documents, including four gold standard rasterizations** —, **but the correction cannot be applied to the rest of the family**: gets worse 12 of 42 cells of the screening. **It goes as a board by checkpoint** (§4.5).
> 3. **LRU registry has to carry `k` by motor in addition to the resolution**, because the resolution that each engine asks for the same document **it's not the same anymore**.

> **VRAM budget on the d4, to native dpi family (200-240) — MEASURED:** Docling+RapidOCR torch **+1 484 MiB** · RapidOCR ONNX **+2 565** · PaddleOCR **+2 708** · EasyOCR **+4 430**, with absolute peak 7 337 MiB. **Nothing comes near the worst case of 11 877 MiB, and the reason is exactly the one R1 predicts: here is nothing oversampled. Applying the dpi rule is what makes the budget predictable.** *(Notice of comparability of the report itself: 7 images of 200-240 dpi versus 40 of 75-300 dpi `ocr-ppp-nativos.md`; only the column “self-cost” is comparable between motors.)*

### Milestone 7 — Local HTTP Watcher and API — **COMPLETED on 23/08/2026**

At those heights are thin surfaces on the same core.

> **Delivered (agent) H7, `bench/hito7-superficies.md`):** `filex/watcher.py`, `filex/api.py` (`http.server`, standard library, **zero new units**), `pruebas/test_hito7.py` with 41 tests. Suite: from **88** to **128**, the 88 previous intact.
>
> **And the phrase "slim surfaces" turned out to be the criterion, not a comment: with four surfaces R10 ceases to be an affirmation and becomes a PRUEBA.** The same six vectors for the four — outside the white list, inside but non-existent, reserved name of output, alternative flow, legitimate conversion and `stderr` of the engine—they **24 of 24 identical cells**, and a structural test reads the four files and checks that no one names `realpath`, `nombre_seguro`, `subprocess` nor `ejecutar`. **The HTTP API does not reimulate anything: it matters `Servicio` of the MCP layer**, that the milestone 4 had separated from the protocol "to be able to prove it" and it turns out that it served for this.
>
> **⚠ And the milestone found a contract hole that only looks with concurrence — MEASURED.** Three simultaneous requests with three different entries and **the same route of output** back **all three `ok`**, with approved contract, declaring **13 516 / 14 402 / 647 580 B** — and on the record it was left **a single file**. **The contract can't see it:** judges the output within the disposable directory R18, which is private of each conversion, and the atropello occurs in the `move` to destination. **Point 5 look at the disposable; fate was not looked at by anyone.** Closed with a set of current destinations `filex/nucleo.py` (**3,2 µs**, the 0,0013 % of a conversion), **and the arrangement goes in the core and not in the API: it is R10 working** — the CLA, MCP and the watcher had the same hole. **Declared scope: is a PROCESS lock; two processes `filex` they're still stepping on and that's a big deal.**
>
> **The measured of the watcher:** *«if I can open it, it's complete»* is **false** —`open(p,'rb')` works even if another process has it open by writing—and *«with stability `stat` sufficient»* also: with a writer who stands more than the probe interval, the watcher turned the **55 %** the defense is **two** things: stability of `(tamaño, mtime_ns)` **more** `os.replace(p, p)` (WinError 32 while there is a writer). A file that appears twice is solved with `(ruta, tamaño, mtime_ns)`: the renamed is a new file **and it must be**, and rewriting and `touch` stop them R9 (`el destino ya existe`). Do hash instead `stat` I'd like to cost **×21** on 42 KB and **×23 311** on 72 MB.
>
> **Measuring the API:** 8 simultaneous conversions → 8 ass in **69,6 ms**, 8 files, **0 leftovers** (R18 hold the concurrence without touching anything); 4 parallel **×3,24** faster than 4 in sequence; the handle costs **121 B** for a file 13 516 (**×111**). Listen in **`127.0.0.1`** —from the LAN, `ConnectionRefused`; in `0.0.0.0`, `200`— and getting out of loopback demands `--permitir-red` because **this API doesn't authenticate anyone**. Four protocol defences (`Host` of loopback against DNS rebinding, `Origin` prohibited, `application/json` body cap, body cap) and **zero CORS headers**. **None of the four look at the album: they're not R10, are HTTP.**
>
> **Auto-Correcting the milestone itself:** in its first two versions the anti-lock-*rebinding* and `--permitir-red` **they were canceled each other** — with `--host 0.0.0.0`, `Host: malo.example` answered `200`. **Two defenses that are canceled between themselves are not two defenses**, and it was only seen when they were measured together.

> **The milestones 1 and 2 already exceeded in coverage and speed at all analyses**, except in OCR and Ophthalm.

---

## 8. How to verify

**Corpus:** `corpus/` — 20 files in 5 categories, with pathological cases separating implementations:

| File | What test |
|---|---|
| `video/patologico_2pistas.mkv` | 2 audio tracks with different content (md5 of different PCM) |
| `imagen/patologico_16bit.tif` | 4000×3000 to 16 bits, 72 MB. Deep color and memory |
| `datos/patologico_bom.csv` | BOM UTF-8, field comas, eslayerd quotes, jumping |
| `pdf/patologico_escaneado.pdf` | No text layer, tilted 1,7°, with noise. Pure oCR |
| `pdf/escaneado_d1/d2/d3.pdf` | Progressive degradation (150→100 dpi, 3-5°, JPEG q60→q25). **d2 and d3 are 100 native dpi: rasterization them more destroys them** (pitfall 10) |
| **`pdf/escaneado_d4.pdf`** (canonical) **+ `d4a`, `d4b`, `d4c`, `d4e`, `d4f`** | **Addeds el 21/08 — `bench/corpus-d4.md`, with `corpus/pdf/MANIFIESTO-d4.md`.** **200 native dpi** (240 in `d4f`), **spanish with tildes**, **four font sizes on the same page** (24 / 13 / 11 / **7 pt**) and **610 reference characters**. It's the only document of the corpus that **measure margin of improvement** instead of motor selection |
| `pdf/tipico_texto.pdf` | With text layer: contrast to decide OCR against extraction |

**The family `d4`, and what each variant serves — MEASURE:**

| File | dpi | PaddleOCR | Docling+Rapid | RapidOCR | EasyOCR | What for |
|---|---:|---:|---:|---:|---:|---|
| `escaneado_d4c` | 200 | 0,67 | 22,99 | 15,60 | 15,10 | the previous step; intermediate case |
| **`escaneado_d4`** | **200** | **19,30** | **36,91** | **41,78** | **61,41** | **the canonical.** Three engines in the band 15–60 % and 17,6 points between 1.and the 2.º |
| `escaneado_d4e` | 200 | 70,97 | 88,59 | 92,45 | 73,32 | **upper**: the four fail. It serves to check that a heuristic of “several degradation” shoots |
| `escaneado_d4f` | 240 | 0,67 | 22,15 | 6,04 | 17,95 | same degradation parameters with **40 % more resolution**: only buys advantage to small engines |

**Two things design `d4` that we must know before generating another corpus:**

- **The reference 610 characters quantifies the CER to 0,16 points by character, compared with the 1,27 of the 79 d1-d3 characters.** **With 79 characters may not have gradient even if the document has** — part of the d3 'interruptor' was a scale artifact.
- **The fixed generator `magick -seed 20260821`** (without her `+noise Gaussian` is random and the corpus is not reproducible, and yet it is **the `sha256` of the PDF changes between executions**: ImageMagick prints a `/CreationDate` and **no honor `SOURCE_DATE_EPOCH`**. The Intermediate JPEG **yes** is reproduced bit to bit `MANIFIESTO-d4.md` §3.

**And a new pitfall of the corpus, measure:** **remove noise Emerging the result.** With gaussian noise 0,35 instead of 0,65, PaddleOCR passes from 19,30 % to **36,24 %**, and the file weighs half: **the noise acts as a shatter and forces the JPEG to q=24 to keep in detail that if it does not collapse in flat blocks.**

**Gold standard:** `bench/salidas-referencia/referencia.json` — 53 characterized outputs, **46 rules of regression**, 39 exact reproducible orders, 17 catalogued losses. Use it as a regression suite.

**Six test design pitfalls, already identified:**

1. **The "trivial alpha""**: `tipico.png` declares alpha channel but is entirely opaque. The rule should only require conservation if `min(alfa) < 1,0`.
2. **Less size oriented better conversion**: GIF with generic palette weighs a 35 % *less* that's good.
3. **Opus force 48 kHz** and convert 8,000 s in 8,0065 s: all tolerance below ±10 ms gives false faults.
4. **`txtwrite` emit 1–3 characters of garbage** in PDF without text: the "conserve text" threshold must be ≥10, no >0.
5. **And that threshold does not protect against an OCR hallucination — MEASURED** (`bench/verificador-ghostscript.md` §5.8). **75 pure noise characters over it seven times** and the verifier declares `OK`. Are **two separate judgements** and the project was only measured the first. ~~The signal that separates them — average length of token ≥3,0 and less than 50 % of tokens of a letter—is calibrated on 5 points.~~ **ASSESSMENT AND REFUTATE 21/08 at 14:00** (`bench/contrato-quinto-punto.md` §6): **8,3 % of sensitivity over 32 actual and actual OCR layers 36 % of false positives on 14 legitimate layers.** **The 5 calibration points were the only place where it worked.** Fails because it assumes that hallucination produces **short noise**, and high resolutions Ghostscript hallucin **long and plausible words** —average length 4,4 to 5,6, above the lawful text of the corpus—and sometimes **7 130 characters of invention**. **Memorandum substitute, 16/16 without mistake: the agreement between two OCR passes with different languages** (good ≥0,887, noise ≤0,700, threshold 0,80). Costs **a second pass of OCR**: it's group C.
6. **A rule can be correct and your SONDA will be broken, and that's not seen by anyone.** `_gs_texto` I returned empty **6 of 430 times by pipe and 0 of 430 by temporary file, at the same cost** — and count 107 characters instead of 105 by the end-of-line translation **P2 (severity `fallo`, comparison `sha256`), P5, P6 and P9**. **It is the third time this project measures that the probe is not the truth; the novelty is that the defect was the verifier itself.**

**Measurement harness:** `bench/lib/harness.sh` — `gpu_acquire` / `gpu_release` (exclusive lock), `measure` (median with clean label/SUCIA), `peak_vram`. **And from the 21/08, TWO ONE RINGINGING WITNESS**: the monohilo measures the **drift** inside the batch, the process launch measures the **level** of the machine. **The first is only blind to multi-nucleus containment** — pitfall 13 of §6, `CLAUDE.md` §3.

---

## 9. Reference documents

| Path | When to check it out |
|---|---|
| `ANALISIS-COMPLETO.md` | The whole analysis: 22 reposses, 21 comparative tables |
| `informe-filex.html` | Report navigable version |
| `analysis/transmute.md` | Before you carry the registration |
| `analysis/00-sidecar-protocolo.md` | Before building the sidecar (425 detail lines) |
| `analysis/00-hueco-multisalto.md` | Before implementing the graph |
| **`RESULTADOS-MCP.md`** | **Before the MCP layer (hythm 4).** Measured results of the 6 reposses `mcp-refs/`: the binary case, the actual cost of the catalogs, and the origin of the rules of confinement §4.6 |
| **`bench/coste-verificacion.md`** | **Before the milestone 3.** The cost measured of the contract, the fourth point, and the ~85 lines of exceptions that avoid the 17 % of false positives |
| **`bench/fidelidad-caminos.md`** | **Before implementing the graph.** 69 roads executed, the real fidelity of the multi-salt and the proposed cost function |
| **`bench/ocr-ppp-nativos.md`** | **The Canonical Table of CER** (replaces `gpu-fase2.md` §5), `OcrOptions.scale`, and the VRAM by motor **and by resolution**. ⚠️ **Your dpi rule (§9, R1) she's SUPERED BY `bench/ppp-y-normalizacion.md`**: the ceiling ×1,4 which he proposes was refuted, just like the absolute that replaced him |
| **`bench/ocrmypdf.md`** | Dpi artifact, OCRmyPDF discard and dpi matrix × deskew. *(Your §3.4 says docling with `backend="torch"` falls to PP-OCRv4: is inaccurate, runs PP-OCrv6 small — `ocr-ppp-nativos.md` §6.)* |
| **`bench/verificador-fidelidad.md`** | **Before the milestone 3, along with `coste-verificacion.md`.** `min(alfa)` in process, 11 fidelity rules, and separation in three groups at their cost |
| **`bench/saturacion-herramientas.md`** | **Before the milestone 4.** 540 executions: the large catalogue does not degrade the choice, the catalogue is paid ×2,0–2,6 on request, and **lack of coverage does produce silent failures** |
| **`bench/mcp-cabos-sueltos.md`** | **Before the milestone 4 and touch the confining.** What the real customer really sees, the conditional pattern of roots, the A/B of the deadlock and the TOCTOU window measured |
| **`bench/sdk-mcp-capacidades.md`** | **Before the unit is established `mcp`.** Roots, the disappearance of Tasks and the form of `job_id` |
| **`bench/aristas-nominales.md`** | **Before the graph is populated (son 1) and touch the confining.** The **50,5 %** of nominal edges with its method and its IC, the rate per stratum (factor 18) and the **3,0 % of the PDF stratum**; the case `resvg` that **no point in the contract catches**; the engines that write **out of destination**; and the 5 of 7 `no_evaluable` closed inside the container |
| **`bench/corpus-d4.md`** | **Before playing the OCR, along with `ocr-ppp-nativos.md`.** The corpus `d4`; the **actual cause of the asymmetry of PaddleOCR** (the standardization of the RapidOCR detector: 72,2 points by six numbers); the **absolute dpi roof**; and the two CPU/GPU refurbishments |
| **`bench/verificador-ghostscript.md`** | **Before the milestone 3 and the milestone 1.** `min(alfa)` of TIFF/GIF/Adam7, V2 and its cost (+60,6 %), the **OCR without GPU** Ghostscript, the **two-leap repair edge**, `P9` against hallucination *(refuted after)*, and the **second noise witness** |
| **`bench/ppp-y-normalizacion.md`** | **Before playing the OCR — replaces `ocr-ppp-nativos.md` §9 and `corpus-d4.md` §8 in everything that is the dpi rule.** The sweep of 17 points, **the rebuttal of the three candidate units**, the **`k` per engine** and where he lives, the internal top of each detector probed in execution, the **validation of normalization by checkpoint** (with its 12 worsenings) and the **patch B11 proposed, unimplemented** |
| **`bench/invocacion-aristas.md`** | **Before the graph is populated (son 1) and before promiseing coverage.** The **18,8 % of the 50,5 % that is invocation**, with its three categories; the crude and its **four** external data; `imagen → pdf` with density adjusted to page; **complete census of Ghostscript and Gotenberg 3,1 %**; and the **cost of integration `qpdf` and `tesseract`: 8 lines, 28,1 s, +50 MB** |
| **`bench/contrato-quinto-punto.md`** | **Before the milestone 3, and it's the most direct of all three.** The **fifth implemented and measured** (+11,0 % with R18, ×8,6 without him), the **rule I9** with its real cost, **the family of five members and the one who continues to discover**, **`P9` refuted with its substitute**, the **switch V2** and **the failure of the probe itself `_gs_texto`** |
| `bench/mcp-refs-confinamiento.md` §8 · `bench/confinamiento-multimedia.md` §6 · `bench/aristas-nominales.md` §5.2 | The evidence of each of the **18** rules §4.6 |
| `analysis/00-mcp-componentes.md` | When choosing which piece by: 90 components → verdict, with `file:line` |
| `analysis/00-mcp-patrones.md` | Before the MCP layer — **daily 21/08/2026 (03:30): rules 1, 2, 4 and 5 corrected and two new rules (6 and 7)** |
| `analysis/00-seguridad.md` | Before I expose anything (911 lines) |
| `analysis/00-matriz-formatos.md` and `-ampliada.md` | To populate the graph |
| `bench/referencia-nativa.md` | By defining the verification contract |
| `bench/gpu-fase1.md` and `gpu-fase2.md` | When setting up GPU and sidecar |
| `bench/mcp-ergonomia.md` | 16 MCP rules with your number measured |
| `bench/competidores.md` | What's wrong with the competition and why |

---

## 10. What do you do

- **No SnapOtter.** AGPL + irrevocable CLA + 100 commits/month. A solo fork is unsustainable, and contribute upstream feeds the commercial assets of a company.
- **Do not copy a ConvertX or VERT line.** AGPL. Your formatting tables are yes, because they are data.
- **Do not use morphos as a reference of nothing.** Abandoned from 2024-11 and with command injection in `docx.go:126-130`.
- **Do not install native handheld engines on Windows.** There is no packet manager; what is missing goes in container.
- **Don't touch the `.wslconfig`.** The 2 vCPU and 1,9 GiB is deliberate decision of the user, with its reasons written in comments.
- **Not competing with SnapOtter on your ground.** It's UI-first and it's moving on 100 commits/month. FileX is **agent-first**: MCP, CLI and watcher. Do not share user.
