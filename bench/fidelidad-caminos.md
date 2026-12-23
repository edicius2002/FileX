# Fidelity across multi-step conversions

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/fidelidad-caminos.md)

**What is this document answering.** `HUECOS.md` §2 and `ANALISIS-COMPLETO.md` §1 leave open the only gap that the project reproachs itself:

> «**What a fraction of the 447 398 paths produces an acceptable output. Never measured.** The 2,93× is attainability, not fidelity.»

Here it is measured **engines that exist in this machine**, executed **69 real roads** on the corpus, each output is classified against the rules of regression and the 17 catalogued losses of `bench/salidas-referencia/referencia.json`, and proposed a cost function calibrated with these measures.

All statements are marked **[MEASURED]** or **[PENDING]**.

- Raw data: `bench/salidas-fidelidad/clasificado.json` (69 paths, each step with exact order, rc, ms and complete characterization of the output)
- Instruments: `bench/salidas-fidelidad/_grafo.py`, `_entradas.py`, `_sonda.py`, `_caminos.py`, `_clasifica.py` (reproducible)
- Conserved outputs: `bench/salidas-fidelidad/salidas/` (2,6 MB after rotting; see §7)

---

## 0. Corrections of the environment found by the way

Two things changed with respect to the statement **change of real state that I provoked** (relaunch Docker); the other is one **technical matiz** I first misinterpreted and I let the binary check in hand. They document because they change what is achievable.

| Statement of departure | What was there | Consequence |
|---|---|---|
| «Containers up: Gotenberg 8.36 in `localhost:3200`…» | **Docker Desktop was standing** when you start. `docker ps` I failed with `npipe:////./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified` and `localhost:3200` I rejected the connection | **STATE CHANGE I PROVOTED:** relaunched Docker Desktop (`Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"`). The five containers (`filex-gotenberg8`, `filex-convertx`, `filex-snapotter`, `-pg`, `-redis`) they returned alone and Gotenberg answered `{"status":"up"}` with chromium and LibreOffice above. **They're up.** I didn't close anything. **[MEASURED]** |
| «**NO installed:** … Tesseract …» | **`PLAN-ORQUESTADOR.md:40` it is correct and you must not touch it: there is no Tesseract invocable.** The OCR engine I used comes **compiled into Ghostscript**. See §0.1 | Devices `ocr`, `hocr` and `pdfocr24` by Ghostscript 10.07 they're working **without external binary**, even if they need language data, this opens *repair edges* that the graph did not contemplate. **[MEASURED]** |
| Ghostscript understood as «PDF → PDF/imagin» | Ghostscript 10.07 further states **`docxwrite`** (PDF → DOCX), `xpswrite`, `psdrgb`, `pclm` and the three of OCRs | There's a motif `pdf → docx` native, without LibreOffice or Pandoc. **[MEASURED]** |

### 0.1 Where the OCR comes from: it's inside Ghostscript, not in the system

When I measured I wrote that "Tesseract is installed». **It was a inference from a directory, not a check, and it was misproposed.** Verified now with the binary ahead:

| Check | Result |
|---|---|
| `where.exe tesseract` | **he doesn't find him**: Tesseract **he's not in the PATH** and therefore **it's not unrevocable** |
| `$env:TESSDATA_PREFIX`, and variants `Machine` and `User` | **empty**: variable **is not defined** system |
| `strings gsdll64.dll` (27,7 MB, Ghostscript 10.07) | **122 appearances `tesseract`, 9 of `leptonica`**, with compilation routes `ghostpdl-10.07.0\tesseract\src\api\baseapi.cpp`, `hocrrenderer.cpp`, `ccmain\control.cpp` |
| `find "C:\Program Files\gs" -iname "*traineddata*"` | **zero results**: Ghostscript brings the engine, **not language data** |
| `gswin64c -sDEVICE=ocr` **without** `TESSDATA_PREFIX` | **fails**: `Error opening data file ./eng.traineddata` → `Tesseract couldn't load any languages!` |
| `.traineddata` present in the machine | `C:\Program Files\Tesseract-OCR\tessdata` (`eng`, `osd`) and `C:\Program Files\PDFgear\tessdata` (16 (n) None of the two of them put this project on |

**What really happens]** Ghostscript 10.x **Tesseract and Leptonica package as compiled libraries within `gsdll64.dll`**. That's why `gswin64c -h` list `ocr`, `hocr`, `pdfocr8/24/32`, and that's why my repair edges work: **they don't invoke any binary `tesseract`**, a Ghostscript output device `tesseract.exe` on the disk (`C:\Program Files\Tesseract-OCR\tesseract.exe`, 86 152 B, installation outside this project), but **it's not in the PATH and it's not involved in anything I've ever done**.

**Consequences, in order of importance:**

1. **`PLAN-ORQUESTADOR.md:40` no need for correction.** «NOT installed: ... Tesseract ...» is true in the only sense that matters: there is no invocable binary. **Writing the opposite would mislead anyone who tries to use it from another tool** — in particular **OCRmyPDF, which needs binary `tesseract` and can't take advantage of the one Ghostscript has compiled inside**. My previous writing contradicted that assumption and it was wrong.
2. **The well-represented finding is stronger than the one I wrote:** FileX has an OCR track **without installing any more native motor**, because it comes within a binary that the project already uses. It fits with the restriction of not installing manual motors on Windows.
3. **But it is not "OCR for free and without anything", and it is convenient not to sell it like this.** The engine is coming; **language data not**. In a clean machine, `-sDEVICE=ocr` I would fail just like he failed here without `TESSDATA_PREFIX`. That it works on this machine is **an accident**: two other programs (Tesseract-OCR and PDFgear) left `.traineddata` to use FileX in a reproducible way, you have to use it in the disk **distribution `eng.traineddata`** (Apache-2.0; ~4 MB `tessdata_fast`, ~15 MB `tessdata_best`) and **fix `TESSDATA_PREFIX` from the orchestrator himself**, that is exactly what my executioner does (`_caminos.py`: `ENV_GS = dict(os.environ, TESSDATA_PREFIX=...)`).

**Limitations of the embedded OCR, measures. [MEASURED]**

- The language is chosen with **`-sOCRLanguage=`**, not with `-dOCRLanguage=` (this last one returns `Invalid value for option …, use -sNAME= to define string constants`).
- **The available language is completely dependent on `tessdata` outside the one you bet, not Ghostscript.** With the `tessdata` of Tesseract-OCR (only `eng` and `osd`), `-sOCRLanguage=deu` flaws with `Error opening data file … deu.traineddata`. Pointing to the PDFgear (16 languages), `-sOCRLanguage=spa` works and returns 82 correct bytes of the PDF scanned.
- **Everything that this report measures from OCR is done in `eng`**, about a test scan whose Spanish text does not have tildes. **[PENDING]** the quality of the OCR embebido in Spanish with tildes, its behavior on the three degraded scans (`escaneado_d1/d2/d3.pdf`), and yes `tessdata_fast` compared with `tessdata_best` moves the similarity of the 99,0 % measured on I1.

---

---

## 1. The real graph of this machine

### 1.1 Reproduction of the published figure

First the original calculation was reproduced to compare it `properties.from` / `properties.to` of the 20 convertX adapters and made BFS by layers.

| | Published in `00-matriz-formatos.md` | Reproduced here | Disengagement |
|---|---:|---:|---:|
| Stops to 1 step | 152 584 | **152 478** | −0,07 % |
| Stops to ≤3 steps | 447 398 | **446 006** | −0,31 % |
| Multiplicator | 2,93× | **2,93×** | — |

**[MEASURED]** The project figure is correct and reproducible. The deviation is explained by the loops `formato → mismo formato`: counting them all come out 152 849 edges, not counting them 152 478, and the published figure (152 584) it's not a material mistake.

### 1.2 The same graph, only with the installed engines

**What's in the PATH, checked with `Get-Command` and not inherited from the statement. [MEASURED]** Presents: `ffmpeg` (`D:\utils\ffmpeg\bin`), `magick` (`C:\Program Files\ImageMagick-7.1.2-Q16-HDRI`), `gswin64c` (`C:\Program Files\gs\gs10.07.0\bin`), `node`, `go`. Aussentants: `pandoc`, `soffice`, `libreoffice`, `vips`, `qpdf`, `ebook-convert`, `inkscape`, `xelatex`, `tesseract`. Coincided with `PLAN-ORQUESTADOR.md` §2 in the nine cases.

Of the 20 table adapters, in this machine exist **two** (`ffmpeg`, `imagemagick`). Two engines are added that ConvertX does not have but this machine does: **Ghostscript** (PDF/PS/EPS inputs; outputs derived from your actual device list) and **Gotenberg** (LibreOffice with his 132 declared extensions → PDF; Chromium HTML/Markdown → PDF/PNG/JPEG/WebP). ImageMagick was probe with `magick -list format` instead of figuring the board: **246 read and read formats 183 of real writing** in this build, compared with the 245/183 declared by ConvertX — the ConvertX table is faithful here. **[MEASURED]**

| Grafo | Nodes | Targeted | 1 step | ≤2 steps | ≤3 steps | Multiplicator |
|---|---:|---:|---:|---:|---:|---:|
| **Declared** (20 adapters) | 1 022 | 152 478 | 152 478 | 388 912 | 446 006 | **2,93×** |
| **Installed** (FFmpeg, IM, gs, Gotenberg) | 852 | 138 501 | 138 501 | 250 264 | 266 927 | **1,93×** |

**[MEASURED] The first piece of air: with what is installed, the multiplier falls from 2,93× to 1,93×.** Retains the 91 % coverage 1 step (because FFmpeg and ImageMagick are already the 75 % of the formats) but only the **43,8 %** multi-step gain (128 426 new pairs compared with the 293 528 declared), because the interesting intermediate steps gave them the absent engines (Pandoc, caliber, native LibreOffice, vips, inkscape).

### 1.3 How much of these new paths is substantive and how much noise

The 138 501 → 266 927 means **128 426 new pairs** only appearing to 2-3 to separate the noun from the noise two filters are needed, and neither of them is my invention: the two come out of third party code.

**Filter 1 — someone asks for that format?** The catalogue is taken by SnapOtter mode (`packages/shared/src/modality.ts`: `IMAGE_INPUTS`, `VIDEO_INPUTS`, `AUDIO_INPUTS`, `SUBTITLE_INPUTS`, `DOCUMENT_INPUTS`, `FILE_INPUTS`), **86 formats** that a real product declares as its entrance area. It also serves as a free family allowance.

**Filter 2 — fate can carry what brings origin?** `documento → audio` is achievable in the graph and it means nothing: a `.docx` a couple of families are declared plausible only if the destination can represent something of the origin (document→{document, image, data}, image→{image, document}, data→{data, document, image}, video→{video, image, audio, document}, audio→{audio}, subtitle→{subtitle, document, data}).

| | Pairs |
|---|---:|
| New pairs to ≥2 steps (graph installed) | **128 426** |
| …with both ends in the catalogue 86 formats | 1 599 |
| …and also with a couple of plausible families | **610** |
| **Fraction of the multi-step that survives the two filters** | **0,48 %** |

**[MEASURED]** The casting of the 1 599 «orders» teaches why the second filter is needed: `documento→audio` 154, `imagen→audio` 198, `documento→vídeo` 201, `imagen→subtítulo` 54, `audio→documento` 44. Are **947 of 1 599 (59 %) semi-open pairs** that the graph reaches because FFmpeg declares `png` as demuxer and `mp3`, `srt` and `ass` like muxers.

And honest comparison, measuring the same to a step and several:

| On the 7 310 pairs between formats that are requested | Pairs |
|---|---:|
| Alcanzables a 1 step | 3 335 (1 868 composition) |
| Reachable only to 2-3 steps | 1 599 (**610** composition) |
| Untouchable even to 3 steps | 2 376 |

**[MEASURED] The real gain of the multi-high, measured between pairs that someone asks and make sense, is +32,7 %, no +193 %.** AND **820 of those 1 599 (51 %) have PDF as the only possible intermediate** — i.e. the multi-step of this machine is, almost whole, *«pass it for PDF»*.

### 1.4 Nominal players: declared and refuted by execution

The graph declares edges that the binary does not comply with. Those that have been executed and refuted:

| Edge | Motor declaring it | What happens when you run it |
|---|---|---|
| `epub → pdf` | Gotenberg (`.epub` is in `Api.Extensions()`) | **HTTP 500**: `LibreOffice failed to convert the document`. Tested with **three** Different EPUB (oneself, `transmute/assets/samples/epub.epub` 886 KB, `docling/tests/data/epub/…` 402 KB). LibreOffice does not have EPUB import filter: it only exportes it. **[MEASURED]** |
| `txt → png` | ImageMagick (`TXT` figure as `rw+`) | `magick: improper image header … ReadTXTImage/418`. ImageMagick’s “TXT” is its pixel-flying format, not flat text. **[MEASURED]** |
| `pdf → txt` | ImageMagick | Produces a file **159 454 045 bytes** (152 MB) from a PDF 3 KB: is the listing of the 2,2 millions of pixels on the page. Technically “un .txt”, semantically trash. 37,0 s. **[MEASURED]** |
| `mp4 → pdf` | ImageMagick | **It didn't end in 240 s.** Worse: ImageMagick delegates the decoder `ffmpeg`, and by killing the father process for *timeout* the son survived and kept the pipe open, hanging the supervisor. **[MEASURED]** |

**Hard fit for design:** `epub → png` and `epub → docx`, the star examples with which `00-matriz-formatos.md`, `HUECOS.md` §2 and `PLAN-ORQUESTADOR.md` §7 justify the graph, **are not executable on this machine**. The first criterion of acceptance of the milestone 1 («solves at least one conversion 2 steps: `epub→png`, `docx→webp` or `tex→docx`») it's just happening **`docx→webp`**; `tex→docx` is directly unchanged in the graph installed (no Pandoc or xelatex). **[MEASURED]**

---

## 2. Sampling Criterion, declared as bias

**69 pathways, 47 of them multi-step (2-4 steps) and 22 of a leap as control.** The sampling **it's not random and it doesn't pretend to be**: is deliberately loaded into the family crossings and rasterizations, which is where destruction is expected:

1. **Sesgo towards the family crossing.** 13 of the 47 multi-step cross family (document→image, image→document, video→image, video→audio, tabular→in the actual graph, that ratio is much lower. **The sample overrepresents bad cases on purpose**, because the objective is to characterize the fault, not to estimate a population average.
2. **Sesgo del corpus.** They use the 20 files for `corpus/`, chosen in his day for being pathological. `patologico_2pistas.mkv` has two different PCM audio tracks; `alpha.png` it's got no trivial alpha; `patologico_16bit.tif` has 16 bits. A “normal” corpus would give better results.
3. **Inputs manufactured.** Corpus has no ophthalm, so they were generated by hand and without dependencies (`zipfile` + XML) `entrada.docx`, `.xlsx`, `.odt`, `.epub`, `.html`, `.md`, `.rtf`, `.csv`, `.txt`, all with the same sentinel paragraph and the same table 4×3 (`bench/salidas-fidelidad/_entradas.py`). They're documents **minimum and well formed**: do not have styles, images, embedded fonts or footnotes. **A real document would be degraded more, not less.**
4. **One file per pair.** Each path runs once, on a file. There are no medians or repetitions: the tables are indicative and **no** they've taken it with `bench/lib/harness.sh`, so **should not be cited as performance measure**. What is deterministic, and is what is measured here, is fidelity.
5. **The steps I choose them, not Dijkstra.** There is not yet the orchestrator; each path is a chain that I have written by hand imitating the one that would choose a graph by pure connectivity. It is exactly the comparison that interests (connectivity versus cost), but it is worth saying.

Portraits: image control→image (8), document→image (8), document→document (11), image→document (4), video (7), audio (4), «the order matters» (5), nominal edges (4), repair by OCR (4), parameterization of the same pair (6), controls 1 step (8).

---

## 3. Table by road

The ms are of one execution on a machine with load: **orients, not measured with harness**. `im` = ImageMagick, `ff` = ffmpeg, `gs` = Ghostscript, `gt-lo` / `gt-html` / `gt-md` / `gt-shot` = gotenberg routes.

| Id | Group | Chain | Engines | Steps | ms | Categoria | That he was exactly lost |
|---|---|---|---|---:|---:|---|---|
| A1 | control-imagen | `png → webp → png` | im | 2 | 1243 | **DEGRADED** | depth 16→8 bits and png supports 16: loses the intermediate step to webp (regla I4, avoidable with another intermediate) |
| A2 | control-imagen | `png → jpg → png` | im | 2 | 895 | **DEGRADED** | depth 16→8 bits and png supports 16: loses the intermediate step to jpg (regla I4) |
| A3 | control-imagen | `tif → png → tif` | im | 2 | 13426 | **INTACT** | without detectable loss in applied probes |
| A4 | control-imagen | `tif → webp → png` | im | 2 | 19078 | **DEGRADED** | depth 16→8 bits and png supports 16: loses the intermediate step to webp (regla I4) |
| A5 | control-imagen | `png → webp → png` (alpha) | im | 2 | 95 | **DEGRADED** | grafism: 210 colors → 1943 (rule I8, the inventa tones encoder; preserved non-trivial alpha (min 0,000) |
| A6 | control-imagen | `png → jpg → png` (alpha) | im | 2 | 89 | **DESTROYED** | grafism: 210 → 3135 colors; ALFA DESTROYED: alpha non trivial (min 0,000) and png admits it (reglance I2) |
| A7 | control-imagen | `png → avif → png → webp` | im + im | 3 | 4353 | **INEVITABLE LOSS** | depth 16→8 bits, inevitable on webp (regla I5) |
| A8 | control-imagen | `png → bmp → gif → png` | im + im | 3 | 6253 | **DEGRADED** | depth 16→8 in the step to bmp; intermediate step by GIF: palette ≤256 colors per frame, irreversible |
| B1 | doc-a-imagen | `epub → pdf → png` | gt-lo | 2 | 2346 | **FAILURE** | step 1 (gt-lo→pdf) HTTP 500: LibreOffice doesn't matter |
| B2 | doc-a-imagen | `docx → pdf → webp` | gt-lo + im | 2 | 5611 | **INEVITABLE LOSS** | lost text layer: webp cannot represent it |
| B3 | doc-a-imagen | `html → pdf → png` | gt-html + g | 2 | 13841 | **INEVITABLE LOSS** | lost text layer: png cannot represent it |
| B4 | doc-a-imagen | `md → pdf → jpg` | gt-md + gs | 2 | 3737 | **INEVITABLE LOSS** | lost text layer: jpg cannot represent it |
| B5 | doc-a-imagen | `csv → pdf → png` | gt-lo + gs | 2 | 12374 | **INEVITABLE LOSS** | lost text layer: png cannot represent it |
| B6 | doc-a-imagen | `xlsx → pdf → png` | gt-lo + gs | 2 | 3372 | **INEVITABLE LOSS** | lost text layer: png cannot represent it |
| B7 | doc-a-imagen | `rtf → pdf → png` | gt-lo + im | 2 | 2515 | **INEVITABLE LOSS** | lost text layer: png cannot represent it |
| B8 | doc-a-imagen | `odt → pdf → jpg` | gt-lo + gs | 2 | 993 | **INEVITABLE LOSS** | lost text layer: jpg cannot represent it |
| C1 | doc-a-doc | `epub → pdf → txt` | gt-lo | 2 | 25564 | **FAILURE** | step 1 (gt-lo→pdf) HTTP 500 |
| C2 | doc-a-doc | `docx → pdf → docx` | gt-lo + gs | 2 | 995 | **DEGRADED** | altered text: similarity 87,3 %; the table comes in order of COLUMNAS, not rows |
| C3 | doc-a-doc | `docx → pdf → png → pdf` | gt-lo + gs + im | 3 | 1052 | **DESTROYED** | TEXT DESTRUCTED: 380 characters → 0, and pdf YES supports text layer |
| C4 | doc-a-doc | `docx → pdf → png → pdf → txt` | gt-lo + gs + im + gs | 4 | 12801 | **FAILURE** | the destination txt only serves to carry text and goes empty (0 bytes): no conversion |
| C5 | doc-a-doc | `xlsx → pdf → docx` | gt-lo + gs | 2 | 1015 | **DEGRADED** | altered text: similarity 80,8 %; table in order of COLUMNAS |
| C6 | doc-a-doc | `pdf → png → pdf` | gs + im | 2 | 509 | **DESTROYED** | TEXT DESTRUCTED: 104 characters → 0, and pdf YES supports text layer |
| C7 | doc-a-doc | `pdf → pdf → docx` | gs + gs | 2 | 6437 | **INTACT** | text retained (120 characters, similarity 100,0 %) |
| C8 | doc-a-doc | `html → png → pdf` | gt-shot + im | 2 | 6414 | **DESTROYED** | TEXT DESTRUCTED: 392 characters → 0, and pdf YES supports text layer |
| C9 | doc-a-doc | `epub → pdf → docx` | gt-lo | 2 | 5188 | **FAILURE** | step 1 (gt-lo→pdf) HTTP 500 |
| D1 | imagen-a-doc | `png → pdf → txt` | im + gs | 2 | 1721 | **FAILURE** | empty txt (0 bytes). Confirm the pitfall 4 backwards: here `txtwrite` he doesn't even emit the trash 1-3 characters |
| D2 | imagen-a-doc | `tif → pdf → png` | im + gs | 2 | 22635 | **DEGRADED** | geometry 4000×3000 → 8333×6250 (rule I1, effect of the rule P7); depth 16→8 bits |
| D3 | imagen-a-doc | `jpg → pdf → pdf` | im + gs | 2 | 1041 | **INTACT** | without detectable loss |
| D4 | imagen-a-doc | `png → pdf → png` (alpha) | im + gs | 2 | 619 | **DESTROYED** | geometry 200×200 → 417×417; ALFA DESTROYED: non-trivial alpha and png admits it |
| E1 | video-a-imagen | `mp4 → gif → png` | ff + im | 2 | 1270 | **DEGRADED** | intermediate step by GIF: palette ≤256 colors, irreversible |
| E2 | video-a-imagen | `mp4 → png → webp` | ff + im | 2 | 1212 | **INEVITABLE LOSS** | lost audio: webp does not support |
| E3 | video-a-video | `mkv → mp4 → mkv` (`-c copy`) | ff + ff | 2 | 271 | **DESTROYED** | STRUTED PISTS: 2 → 1 and mkv supports several (loss 12 of the catalogue) |
| E4 | video-a-video | `mkv → mp4 → mkv` (recodifica) | ff + ff | 2 | 8206 | **DESTROYED** | STRUTED PISTS: 2 → 1 |
| E5 | video-a-video | `mkv → webm → mp4` | ff + ff | 2 | 25198 | **DESTROYED** | STRUTED PISTS: 2 → 1; frequency 44 100 → 48 000 Hz dragged from Opus |
| E6 | video-a-video | `mp4 → gif → mp4` | ff + ff | 2 | 1273 | **DEGRADED** | intermediate step by GIF: irreversible palette |
| E7 | video-a-audio | `mp4 → mp3 → wav` | ff + ff | 2 | 336 | **DEGRADED** | PCM `d0bd638ebac7` → `7e78a82b153c`: generation with avoidable loss (see J1) |
| F1 | audio | `flac → wav → mp3` | ff + ff | 2 | 278 | **INEVITABLE LOSS** | mp3 destination is with loss: recoding is inevitable |
| F2 | audio | `flac → opus → wav` | ff + ff | 2 | 609 | **DEGRADED** | Different PCM with no loss; frequency 44 100 → 48 000 Hz |
| F3 | audio | `mp3 → flac → wav` | ff + ff | 2 | 196 | **DEGRADED** | PCM `f5ddaa6410d8` → `984b4619d1c3`: FFmpeg inflated the flac to 24 bits |
| F4 | audio | `wav → mp3 → flac` | ff + ff | 2 | 260 | **DEGRADED** | PCM `b1cdfb164f23` → `4d267a0c553e`: generation with loss of destination without loss (see J2) |
| G1 | command | `tif → png` | im | 1 | 6769 | **INTACT** | without loss (16 preserved bits) |
| G2 | command | `tif → jpg → png` | im | 2 | 19181 | **DEGRADED** | the same fate as G1 via JPEG: depth 16→8 |
| G3 | command | `pdf → txt` (txtwrite) | gs | 1 | 186 | **INTACT** | text retained (104 characters, similarity 100,0 %) |
| G4 | command | `pdf → png → pdf → txt` | gs + im + gs | 3 | 1493 | **FAILURE** | the same fate as G3 via PNG: 0 bytes |
| G5 | command | `mkv → mp4` (`-map 0 -c copy`) | ff | 1 | 94 | **INTACT** | 2 preserved tracks |
| H1 | nominal | `mp4 → pdf` | im | 1 | 145884 | **FAILURE** | it didn't end in 240 s; the delegate FFmpeg survived the *kill* |
| H2 | nominal | `txt → png` | im | 1 | 100 | **FAILURE** | `improper image header … ReadTXTImage/418` |
| H3 | nominal | `png → webp` | ff | 1 | 2284 | **INEVITABLE LOSS** | FFmpeg as image converter works; 16→8 inevitable bits on webp |
| H4 | nominal | `pdf → txt` | im | 1 | 37005 | **DESTROYED** | 152 MB of pixel dumping from a PDF of 3 KB |
| I1 | repair | `pdf → png → pdf → txt` (OCR) | gs + im + gs | 3 | 2143 | **INTACT** | text **recovered** after rasterizing: similarity 99,0 % |
| I2 | repair | `docx → pdf → png → pdf` (+OCR) | gt-lo + gs + im + gs | 4 | 3318 | **DEGRADED** | recovered text 87,8 % on a fully rastered document |
| I3 | parameter | `png → webp` (thesy q80) | im | 1 | 38 | **DEGRADED** | grafism of 1 color → 2 colors; 94 bytes |
| I4 | parameter | `png → webp` (thesless) | im | 1 | 65 | **INTACT** | 1 color, **42 bytes**: smaller *and* exact |
| I5 | parameter | `png → pdf` (without density) | im | 1 | 444 | **DEGRADED** | page box 677 mm wide (reglance) P7) |
| I6 | parameter | `png → pdf` (`-density 150`) | im | 1 | 397 | **INTACT** | correct page box |
| I7 | parameter | `png → jpg` (by default) | im | 1 | 1445 | **DEGRADED** | flat on black; 210 → 3135 colors |
| I8 | parameter | `png → jpg` (`-background white`) | im | 1 | 90 | **DEGRADED** | flat on white; 210 → 3067 colors |
| J1 | control-1salto | `mp4 → wav` | ff | 1 | 2548 | **INTACT** | Identical PCM `d0bd638ebac7` |
| J2 | control-1salto | `wav → flac` | ff | 1 | 167 | **INTACT** | Identical PCM `b1cdfb164f23` |
| J3 | control-1salto | `docx → pdf` | gt-lo | 1 | 799 | **INTACT** | text retained 380 characters, similarity 100,0 % |
| J4 | control-1salto | `pdf → pdf` | gs | 1 | 278 | **INTACT** | text preserved, similarity 100,0 % |
| J5 | control-1salto | `pdf → docx` | gs | 1 | 796 | **INTACT** | text preserved, similarity 100,0 % |
| J6 | doc-a-doc | `xlsx → pdf → txt` | gt-lo + gs | 2 | 3784 | **DEGRADED** | altered text: similarity 92,3 % |
| J7 | doc-a-doc | `csv → pdf → docx` | gt-lo + gs | 2 | 3048 | **DEGRADED** | similarity 83,2 %; table in order of COLUMNAS |
| J8 | command | `pdf escaneado → txt` (txtwrite) | gs | 1 | 673 | **FAILURE** | 0 bytes: there is no layer of text to extract |
| J9 | command | `pdf escaneado → txt` (**ocr**) | gs | 1 | 804 | **INTACT** | 71 correct characters: the same edge, other device |
| J10 | repair | `pdf escaneado → docx` | gs | 1 | 589 | **DESTROYED** | docx 9 837 bytes **without a single line** of the document (only metadata) |
| J11 | repair | `pdf escaneado → pdf(OCR) → docx` | gs + gs | 2 | 4216 | **INTACT** | the road 2 steps **win** to the of 1: the docx does carry the text |
| J12 | control-1salto | `mp4 → gif` | ff | 1 | 1727 | **DEGRADED** | audio lost (invitable in gif); 1920×1080 → 320×180 (order) |

### 3.1 The four most charged findings

**(a) The text may survive *corrupted*, and a sentinel doesn't detect it]** In C2 (`docx → pdf → docx`) the paragraph arrives, but `docxwrite` it's a ligature: *fidelity* → *fdelity*, *multi-step* → *multsalto*, *file* → *fchero*, *quantity* → *cantdad*, and `AX-1` → `AX1`. Similarity to character: **87,3 %**. My sentinel `FILEXSENTINELA7743` survived intact (it does not contain "fi", "ti" or scripts) and would have given a false approval. **The correct check is for character coverage, not for the presence of a brand.**

**(b) The table becomes a list of columns. [MEASURED]** In C2, C5 and J7 the text of the table leaves in order of columns (`codigo AX1 BX2 CX3 cantdad 128 256 512 unidad kg kg kg`) instead of by rows. The tabular structure — which is *all* the information of a table— disappears even if there is no character left. It is the case "a figure made in the image" of the statement, but worse, because the result *looks like it looks like it looks like* correct text.

**c) `-c copy` not enough to keep tracks. [MEASURED]** E3 used `ffmpeg -i in.mkv -c copy out.mp4` and still lost the second audio track: the automatic selection of FFmpeg flows acts **before** just the codec `-map 0` save (G5). Strengthen the finding 1.1 of `referencia-nativa.md` and harden it: the restriction of the MKV edge→MP4 it's not "don't recodify", it's `-map 0`.

**(d) Rasterization is reversed, and costs a 1 % of the characters. [MEASURED]** I1 (`pdf → png → pdf → txt` with `-sDEVICE=ocr`) recovers **99,0 %** the text of a PDF that had been reduced to pixels; the same path without OCR (G4) returns 0 in the bytes I2 recovery on a full oysymmatic document down to **87,8 %**. The OCR makes mistakes type `ColC` → `GolG`. Who does that job is the one **device `ocr` of Ghostscript, with Tesseract compiled inside `gsdll64.dll`** (§0.1): there is no call to an external binary in any of the paths of this report: **«"it is not always terminal, but repair it costs and you must know how much it is to be destroyed".**

---

## 4. Work allocation

**Previous notice: this is a purposely biased sample to bad cases (§2), not a census.** Percentages describe this sample; they are not an estimate of the population of 128 426 pathways.

| Category | Multi-salt (n=47) | 1 jumping (n=22) | Total (n=69) |
|---|---:|---:|---:|
| **Complete** | 5 — **10,6 %** | 11 — 50,0 % | 16 — 23,2 % |
| **Unavoidable loss** | 10 — **21,3 %** | 1 — 4,5 % | 11 — 15,9 % |
| **DEGRADED** | 18 — **38,3 %** | 5 — 22,7 % | 23 — 33,3 % |
| **DESTROYED** | 8 — **17,0 %** | 2 — 9,1 % | 10 — 14,5 % |
| **FAILURE** | 6 — **12,8 %** | 3 — 13,6 % | 9 — 13,0 % |

**The answer to the question that opened the document. [MEASURED]** If "acceptable" = ÍNTEGRO + INEVITABLE PEACE (the output retains the essential, or what is missing is not in the destination):

> **Multi-salt: 31,9 % A leap: 54,5 % acceptable.**
> **The 29,8 % of the multi-high paths (14 of 47) or destroy the content or produce nothing.**

By number of steps, on this sample: 2 steps → 32,5 % acceptable (13/40); 3 steps → 40 % (2/5, very small); 4 steps → 0 % (0/2).

By stratum, what discriminates most:

| Group | Acceptable | Commentary |
|---|---|---|
| `doc-a-imagen` (8) | 7/8 | Succeeds **by definition**: destination is an image and therefore losing the text is inevitable. See §6. |
| `doc-a-doc` (11) | 1/11 | The worst stratum with difference: 3 FAILURE, 3 DESTROYED, 4 DEGRADED |
| `video-a-video` (4) | 0/4 | The tracks are lost in all cases without `-map 0` |
| `audio` (4) | 1/4 | Three chains put a generation with avoidable loss |
| `control-imagen` (8) | 2/8 | Even the control "must go well" goes wrong: the middle of the 8 bits pulls the depth |
| `reparacion` (4) | 2/4 | The OCR saves paths that without him would be destructed |

---

## 5. The proposed cost function

### 5.1 The model error that must be avoided first

The measures say three things that **break the naive model of "cost by pair of formats»**:

1. **The cost depends on the file, not only the pair.** J8 and J9 they're the same edge `pdf → txt` with the same engine: one gives 0 the correct text is not in the formats, it is in itself *that's it* PDF has a text layer. **[MEASURED]**
2. **Cost depends on the parameters, not only the engine.** I3/I4 (webp with and without loss: 94 B/2 colors compared with 42 B/1 color), I5/I6 (page 677 compared with 325 mm), I7/I8 (flat on black compared with white), E3/G5 (`-c copy` compared with `-map 0 -c copy`). In the four pairs, connectivity sees **a** edge. **[MEASURED]**
3. **Cost depends on the final destination, not just the step.** Losing the text when passing to PNG is inevitable if the user requested PNG (B3-B8), and it is destruction if the user requested PDF (C3, C6, C8). The same step, the same engine, the same physical loss: different category. **[MEASURED]**

That's why the proposal **it's not a weight tag on the edge**. This is it:

> **Graph node = (form, vector of living abilities).** Arista = (motor, parameterization). The cost of the edge is assessed against the **contract of the request**, calculated once per consultation.

The vector of capacities is small (text, tabular structure, non-trivial alpha, no tracks, depth >8 bits, sample accuracy) — half a dozen bits — so the product graph is still tiny and Dijkstra is still running smoothly.

### 5.2 The three dimensions

**Dimension 1 — Semantic loss (S).** What the user would recognize as "is no longer my file." Discreet, face, and evaluated **against contract**:

```
contrato C = capacidades_medidas(fichero_origen)  ∩  capacidades(formato_destino)
```

`capacidades_medidas` is obtained with the probes §3 about the actual file (text ≥10 printable characters — rule P6; alpha with `min(alfa) < 0,999` — rule I2 and pitfall 1; `ffprobe` for the tracks). `capacidades(formato)` it's a static board of 20 lines.

| Capacity destroyed (being in the contract) | Weight | Calibrated with |
|---|---:|---|
| Text frame | **1000** | C3, C6, C8, G4, J10: 380/104/392 → 0 characters |
| Tabular structure | **1000** | C2, C5, J7: the table leaves in columns |
| Audio tracks (for lost track)) | **1000** | E3, E4, E5: 2 → 1 |
| Not trivial alpha | **300** | A6, D4 |
| Text that gets altered | **1000 · (1 − similarity)** | C2 87,3 % → 127; I2 87,8 % → 122; I1 99,0 % → 10; J6 92,3 % → 77 |

If a step **add** a capacity that the destination admits and that the origin has inaccessible form (OCR on pixels), no cost is reduced: the capacity is marked as alive in the node state, and who pays is the way that comes without it (see the terminal penalty, §5.4).

**Dimension 2 — Metric degradation (D)).** What can be measured with a number and the user may not notice. Additive and cheap:

| Degradation | Cost | Calibrated with |
|---|---:|---|
| Depth of lost bits being the capable destination (regla I4) | 40 | A1, A2, A4, A8, G2, D2: 16 → 8 bits |
| Disadvantaged geometry without asking for it (reglance) I1) | 40 | D2 (4000×3000 → 8333×6250), D4 (200 → 417) |
| Abstract page box for non-declaring density (regulatory) P7) | 25 | I5: 677 compared with the 325 mm I6 |
| Loss of fidelity with loss: `máx(0; 55 − PSNR) · 1,5` | 0…40 | JPEG q85 = 48,7 dB → 9; VP9 crf33 on synthetic = 29,6 dB → 38 (reference) |
| Inventory colours on grafism (reglance) I8) | 30 | I3 (1 → 2 color) compared with I4 (accurate and smaller) |
| Changed sampling frequency | 25 | F2, E5: 44 100 → 48 000 Hz (Opus, pitfall 3) |
| Generation with loss introduced to destination without loss | 60 | E7, F2, F3, F4: PCM other than origin |
| Patette ≤256 colors in an intermediate | 60 | A8, E1, E6: step by GIF |

**Dimension 3 — Operating risk and cost (T)).** Deliberately small: **time must never be able to compensate for a loss.**

| Term | Value | Calibrated with |
|---|---:|---|
| Time | `log10(1 + ms/100)` → 0…4 | H1: 145 884 ms → 3,2; G5: 94 ms → 0,3 |
| Edge **nominal** (declared by a table, never successfully executed here) | **+50** | All edge without a verified execution |
| Edge **refuted** (executed and failed) | **∞** | `epub→pdf`, `txt→png`, `mp4→pdf` |
| Arista whose delegate eslayers *timeout* | **+200** | H1: FFmpeg survives *kill* of ImageMagick |

**Total cost of the edge:** `c = S + D + T`.

### 5.3 The threshold that makes "destroyed" puncture worse than "cannot be»

```
UMBRAL_RECHAZO = 500
```

If the cheapest way costs ≥ 500, the correct answer is **«you can't, and this is the reason»**, like any destruction of a contracted capacity is worth ≥1000, the property you ask `PLAN-ORQUESTADOR.md` §4.1 —*«a road 3 steps that rasterize and destroy the text should score worse than "you can't"»*— **is complied with by construction**, not for fine fit. And as metric degradations add up to a lot ~250 on the worst path measured, **no accumulation of degradations can cross the threshold by accident**: the separation between the two scales is deliberate.

### 5.4 Terminal criminalization

Upon arrival at destination, it is charged once:

```
penal_final = Σ_{p ∈ K(destino) ∩ recuperable(origen)}  w_p · [la salida no lleva p]
```

where `recuperable(origen)` includes what the origin has even inaccessible (text like pixels in a scan). This is what makes a path **longer** I can win: J11 pays two steps and an OCR, but does not pay 1000 of «docx without text» that does pay J10.

### 5.5 Four pairs where this function chooses different than connectivity

**Example 1 — `patologico_escaneado.pdf → docx`: wins the road 2 steps]**

| Camino | Connectivity | Proposed cost | Actual result |
|---|---|---|---|
| `pdf → docx` (`docxwrite`), 1 step, 589 ms | **elected** (less steps) | S = 1000 (recoverable text absent) + T 0,8 = **1000,8** | DOCX 9 837 B **without a line** of the document |
| `pdf → pdf(pdfocr24) → docx`, 2 steps, 4 216 ms | discarded | S ≈ 0 + D 0 + T 1,6 = **1,6** | DOCX with text: `DOCUMENTO ESCANEADO / Texto que solo existe como pixeles / Debe recuperarse con OCR` |

Pure connectivity delivers an empty document that seems correct. The cost function chooses the path seven times slower and is the only one that serves.

**Example 2 — `pdf escaneado → txt`: same arista, same motor, opposite decision. [MEASURED]**

| Camino | Connectivity | Proposed cost | Actual result |
|---|---|---|---|
| `gs -sDEVICE=txtwrite`, 673 ms | indistinguishable | S = 1000 + T 0,8 = **1000,8** | **0 bytes** |
| `gs -sDEVICE=ocr`, 804 ms | indistinguishable | S ≈ 0 + T 0,9 = **0,9** | 71 correct characters |

A graph with cost per couple of formats **can't express this difference**: is the same edge. Only a cost evaluated on the capacity measures of the input file sees it. It is the strongest argument in favor of node = (form, capabilities).

**Example 3 — `docx → pdf`: the correct answer is to refuse. [MEASURED]**

| Camino | Connectivity | Proposed cost | Actual result |
|---|---|---|---|
| `docx → pdf` (Gotenberg), 1 step, 799 ms | elected | S 0 + T 0,9 = **0,9** | text 380 characters, similarity 100 % |
| `docx → pdf → png → pdf`, 3 steps, 1 052 ms | **achievable, and ConvertX would serve if the direct was missing** | S = 1000 (text) + 1000 (table) + T 1,0 = **2001** | PDF of 11 818 B with **0 characters** |

If Gotenberg is fallen—thing that happened during this same session—the connectivity quietly degrades to the path of 3 steps and delivers a PDF that looks like a PDF. With the threshold 500, FileX responds *«there is no way to keep the text from a DOCX to PDF with available engines; the only road to reach is to rasterize»*. That message **is** the differencer not 1 (verification) applied to non-compliance 2.

**Example 4 — `mkv (2 pistas) → mp4`: connectivity sees an edge where there are two. []**

| Parameterization | Connectivity | Proposed cost | Actual result |
|---|---|---|---|
| `ffmpeg -i in.mkv -c copy out.mp4` | **one single edge `mkv→mp4`** | S = 1000 (a missed track) + T 0,4 = **1000,4** | 1 audio track |
| `ffmpeg -i in.mkv -map 0 -c copy out.mp4`, 94 ms | same as above | S 0 + T 0,3 = **0,3** | 2 tracks, `framemd5` identical |

This is exactly the ConvertX bug (`main.ts:213-229`) generalized: it is not just that you choose the engine badly, it is that **the data model has no place to save the difference between two invocations of the same engine**. Modeling the edge as `(motor, parametrización, coste)` it fixes by construction.

---

## 6. Verdict on the Differer No 2

`HUECOS.md` §2 suspects the number over it. **The data confirm it, and with margin.** With all the letters:

**The 2,93× is a marketing figure. The real tip exists, is small, and is almost entirely “read it by PDF».**

What holds that phrase, everything **[MEASURED]**:

1. **De 2,93× to 1,93×** as soon as engines are required instead of declared tables. One third of the multiplier evaporates before converting a single file.
2. **De 128 426 new paths to 610** (0,48 %) demanding that both ends be formats that a real product declares to order and that the couple of families make sense 59 % of the “ordered” pairs that the graph wins are things like `docx → mp3` and `imagen → srt`.
3. **The honest gain is +32,7 %, no +193 %.** 1 868 plausible pairs to a step, 610 more than two or three.
4. **Of the 1 599 new pairs between ordered formats, 820 (51 %) have PDF as the only possible intermediate.** «Conversion Graph with Dijkstra" describes, in this machine, a special case solved by hand years ago within `transmute/backend/converters/libreoffice_convert.py:333` (*"Image output via PDF intermediary"*).
5. **Executed, only the 31,9 % of the multi-high paths of the sample gives an acceptable output**, compared with the 54,5 % of those of a leap. **Almost one in three destroys the content or produces nothing.**
6. **The two star examples of thesis cannot be executed here.** `epub→png` and `epub→docx` die in the edge `epub→pdf`, that Gotenberg declares and LibreOffice does not implement. `tex→docx` of the three criteria of acceptance of the milestone 1, is fulfilled **one**.
7. **And the most uncomfortable case:** the stratum that best scores (`doc-a-imagen`, 7 of 8 acceptable) does so because fate is an image and losing the text is "inevitable" by definition: **multi-step works better right where the result is less useful.** `xlsx → pdf → png` is a formal approval and a spreadsheet that can no longer be added.

### What does stand, and that's what needs to be built

The reformulation of `HUECOS.md` §2 —*«the graph is the correct selection with explicit cost; the multi-step is the tip, not the thesis»*— returns **reinforced** of this measurement, and now with instruments:

- The four examples of §5.5 **are not cases of multi-high**. Three of them compare two single step invocations (J8/J9, E3/G5, I3/I4, I5/I6, I7/I8). The value is in **choose a good choice**, and that's charged in the first step.
- The **17 losses catalogued** of `referencia.json` are not an anecdote: they are literally the weight table of §5.2. The distinction *inevitable/fall of the engine* is the cost function.
- The multi-step deserves to exist in the engine — it costs little and unlocks 610 real pairs plus the **repair edges** by OCR, which are the most useful finding of this report—but **not as a holder**. As a result of having well modeled the cost.

**Specific recommendation for the milestone 1:** replace the acceptance criterion “returns `epub→png`, `docx→webp` or `tex→docx`» by «**resolves `pdf escaneado → docx` keeping the text, and explain why he refuses `docx → pdf` when the only available path rasterizes**». The first is achievability; the second shows the two things that the project truly defends. **[PENDING OF DECISION]**

---

## 7. What's left on the record, and what's missing from measuring

`bench/salidas-fidelidad/` — **3,0 MB** in total (2,6 MB of outputs) after rotting (they erased the 18 files of more than 1 MB and the 14 of more than 150 KB; its measures are in full `clasificado.json`).

| Path | Description |
|---|---|
| `clasificado.json` | The 69 paths with exact order, rc, ms, characterization of each step, category and motifs |
| `resultados.json` | The same without classifying (rained executor)) |
| `grafo-resumen.json`, `grafo-popular.json` | Figures §1 |
| `_grafo.py`, `_entradas.py`, `_sonda.py`, `_caminos.py`, `_clasifica.py` | Reproductive instruments |
| `entradas/` | The 9 inputs manufactured (28 KB) |
| `salidas/` | 125 preserved outputs, those that sustain a finding: `C2_p2.docx` (lost ligatures), `C5_p2.docx` and `J7_p2.docx` (table in columns), `C3_p3.pdf` and `C6_p2.pdf` (text a 0), `J8_p1.txt` (0 bytes) versus `J9_p1.txt` (OCR), `J10_p1.docx` compared with `J11_p2.docx` (the long road wins), `I1_p3.txt` and `I2_p4.pdf` (repair by OCR), `I3_p1.webp` (94 (b) versus `I4_p1.webp` (42 B), `H4_p1.RECORTE.txt` (900 B of the dumping 152 MB) |

### What this report has not measured — **[PENDING]**

1. **If those conversions are asked.** What I already pointed out is still open `HUECOS.md` §2. The SnapOtter catalog is a proxy demand, not demand measured.
2. **The nominal edge rate of the graph.** They've been refuted 4 how many of the 138 501 are nominal is unknown; to sound them all is a work of days and it would be the measurement that actually closes the gap.
3. **Actual documents.** The ophthalm inputs are minimal and without styles. With styles, embedded images and fonts, the similarity of C2/C5/J7 lower.
4. **Arne time.** The ms of §3 if the cost T is imported, we have to redo them with a loading execution `bench/lib/harness.sh` (median n≥9).
5. **Weights of §5.2 are not validated against users.** They are calibrated to the separation between semantic destruction (≥1000) and metric degradation (≤250) to be unequivocal, and to make the threshold of 500 it's a defensible design choice, not an experimental result.
6. **Ghostscript devices without testing:** `hocr`, `pdfocr8`, `pdfocr32`, `xpswrite`, `psdrgb`, `pclm`. Yes, they have been executed `ocr` (I1, J9) and `pdfocr24` (I2, J11).
7. **The intoxicated OCR language data unit is measured, its quality is not** (§0.1): the entire OCR of this report was made with `-sOCRLanguage=eng` about a scan without helds.
