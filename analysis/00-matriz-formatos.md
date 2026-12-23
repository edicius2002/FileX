# Format matrix — extracted from the code, not from the README

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-matriz-formatos.md)

Source: automatic declaration parseo `properties.from` / `properties.to` of the 20 convertX adapters (`repos/orchestrators/ConvertX/src/converters/*.ts`). These are the tables that the code consults in execution time.

> ## ⚠️ Reading Notice, added the 21/08/2026: **all of this document is coverage DECLARADA, and now there is your discount factor MEASURED**
>
> `bench/aristas-nominales.md` executed **1 104 semi-edge probes** (full census) and **598 edges** of a stratified random sample, verifying each output with the project verifier:
>
> > **The 50,5 % of the declared edges that have been able to verify.** IC 95 % **[48,2 % – 53,0 %]**, on **62 487 edges (45,1 % of the population)**. **Explicitly declared as COTA INFERIOR.**
>
> **This document is not corrected: your numbers are correct for what they measure.** What changes is how to quote them — **a declared table is not a capacity** —, and that was already the argument of the document itself ('the sector's coverage figures describe declared tables, not real capacities»). **Now you have number.** See §«The discount measured», at the end.
>
> **Expanded 21/08/2026 at 14:00:** discount **has in turn its own recovery 18,8 % of that 50,5 % was INVOCATION, not capacity**: with the same engines and the same build the rate down to **41,0 %**, and **3 226 edges (10,2 %) are automatic gain**. **We have to quote the three numbers together —50,5 % declared, 41,0 % invocation, 3,0-3,1 % in the documentary stratum—or any of them deceives.** See §6.

## Coverage declared by motor

| Engine | Input formats | Output format | Exclusive inputs |
|---|---:|---:|---:|
| ffmpeg | 473 | 202 | **422** |
| imagemagick | 245 | 183 | 78 |
| graphicsmagick | 167 | 130 | 29 |
| assimp | 77 | 23 | 69 |
| vips | 45 | 23 | 17 |
| libreoffice | 41 | 22 | 29 |
| pandoc | 40 | 58 | 31 |
| calibre | 26 | 20 | 16 |
| libheif | 11 | 3 | 4 |
| libjxl | 11 | 10 | 0 |
| vtracer | 8 | 1 | 0 |
| inkscape | 7 | 17 | 0 |
| markitdown | 6 | 1 | 3 |
| dasel | 5 | 4 | 2 |
| dvisvgm | 4 | 2 | 2 |
| potrace | 4 | 11 | 0 |
| xelatex | 2 | 1 | 1 |
| msgconvert | 1 | 1 | 1 |
| resvg | 1 | 1 | 0 |
| v | 1 | 1 | 1 |

**Canonical totals:** **896 unique input formats, 503 output.**

> **Declared balance (22/08/2026).** Re-extraction with the **same pair** that he used E1 gives **895 and 502** (`bench/firmas-contrato.md` §1). **The difference of one in each column has not been located.** No conclusion changes — the percentages match the tenth — but it is left written instead of choosing one of the two figures in silence.

> **Methodological correction.** A first extraction gave 893/496 because the regular expression limited the identifiers to 12 characters and discarded 7 long dialects of Pandoc (`markdown_strict`, `markdown_phpextra`, `asciidoc_legacy`, `jats_archiving`, `jats_articleauthoring`, `jats_publishing`, `pandoc native`). The figures in this document are the ones of the extraction without limit of length, confirmed by a second independent extraction via AST.

## The hole that no one mentions: ConvertX does not convert spreadsheets

Search `xlsx`, `xls` and `ods` in the 20 adapters: **zero appearances**, not as an entry or as an output `ppt` nor `odp`; `pptx` just go in for markitdown and go out for Pandoc.

The cause is in `libreoffice.ts`: register **only the family `text:`** (lines 6 and 51), though the binary `soffice` which calls for converting spreadsheets and presentations without problem. **It's a limitation of the declared board, not the engine.**

A project 18 500 stars that announce "1000+ formats" cannot convert an Excel. Strengthen the central thesis of this research: **sector coverage figures describe declared tables, not real capacities**, and that's why everything here has been extracted from the code.

## Two conclusions that change priorities

### 1. The "1000+ marketing formats are actually two binary
**FFmpeg and ImageMagick together cover 675 of the 896 input formats: the 75%.** All the rest of the ecosystem provides the 24% to integrate well those two engines is the 76% of the coverage work.

### 2. The irreplaceable engines are identified by their exclusive formats
- **ffmpeg** (422 exclusive): irreplaceable. `264`, `265`, `3dostr`, `4xm`, `669`...
- **imagemagick** (78): `ai`, `bayer`, `bgra`, `bmp2`...
- **assimp** (69): all 3D (`3ds`, `3mf`, `ac3d`, `ase`). *Category excluded by your decision, but the adapter exists if one day interested.*
- **pandoc** (31): the academic markup (`bibtex`, `biblatex`, `commonmark`, `djot`, `creole`).
- **libreoffice** (29): the inherited ophthalm (`doc`, `docm`, `dot`, `abw`, `cwk`, `602`).
- **calibre** (16): ebooks and comics (`azw4`, `cbr`, `cbz`, `cb7`, `chm`, `djvu`).
- **vips** (17): scientific image and microscopy (`mrxs`, `ndpi`, `nia`, `svs`).

None of these seven can be deleted without losing a whole category.

## The calculation that justifies the conversion graph

With the same 20 tables, the coverage of the dispatch of a leap (which makes the entire ecosystem) was compared against a graph directed to the 3 steps:

| Strategy | Couples (origin, destination) achievable |
|---|---:|
| **1 step** (ConvertX, transmute, SnapOtter, all) | 152 584 |
| **Graph, up to 3 steps** | **447 398** |
| **New conversions that cannot be made today** | **294 814** |

**Multiplicator: 2,93× the coverage, with exactly the same engines installed.**

Verified examples on the real graph:

| Conversion | State today | With graph |
|---|---|---|
| `epub` to `png` | ❌ impossible | ✅ 2 steps |
| `docx` to `webp` | ❌ impossible | ✅ 2 steps |
| `tex` to `docx` | ❌ impossible | ✅ 2 steps |
| `cbz` to `pdf` | ✅ already direct | equal |
| `heic` to `avif` | ✅ already direct | equal |

### Honestly saving
Number of 447 398 is a **upper limit of attainability, not a promise of fidelity**. Chain degrada: Passing through a rasterized format loses the selectable text, and some declared pairs are nominal (a "accept" engine a partial support format). That's why the graph needs **cost per glass** —speed, loss of quality, if you preserve text—and not just connectivity. A road 3 steps that destroy the content should score worse than "can't be".

~~Even discounting aggressively, the margin over 152 584 it's huge, and **is purely algorithmic: it does not require a more motor.**~~ **FIXED on 21/08/2026: the phrase “although discounting aggressively” was an intuition without number, and the two discounts are already measured.**

---

## The discount measured — **MEASURED on 21/08/2026**

### 1 · The fidelity of the multi-step (`bench/fidelidad-caminos.md`, 69 roads executed)

- **With the engines really installed the multiplier is 1,93×, no 2,93×** (138 501 → 266 927 pairs). Interesting intermediate steps gave them Pandoc, caliber, native LibreOffice, vips and inkscape, which are not.
- **Of the 128 426 new pairs, only 610 (0,48 %) are plausible**: the honest gain is **+32,7 %, no +193 %**.
- **820 of the 1 599 pairs «ordered» (51 %) have PDF as the only intermediate.** The multi-step of this machine is, almost whole, *«pass it for PDF»*.
- **Just the 31,9 % of the multi-high roads executed gives an acceptable output**, compared with the 54,5 % of a leap.

### 2 · How many of the declared edges exist (`bench/aristas-nominales.md`)

> **The 50,5 % of the declared verifiable edges**, IC 95 % [48,2 – 53,0], on **62 487 edges (45,1 % of the population)**. About the entire population: **lower 22,8 %, central 48,6 %, superior 77,5 %**. **It's a declared bottom-line.**

**Method, because that's what makes the figure credible:** the edges are quadratic (`entradas × salidas`) and the **semi-edge** linear (`entradas + salidas`). The census of the **1 104 semi-edge** costs **9 min 35 s** and **a dead semi-edge kills all the edges that use it**: **22 235 edges (16,05 %) are reflux without executing one of them.** The rest is estimated with **stratified random sample, n=498**, annotated seed, with each verified output `verificador.py`.

**What exactly happens to the tables in this document:**

| Engine | Declared | Live when you run them | **Dead** |
|---|---:|---:|---:|
| ffmpeg · **outputs** | 202 | 169 | **33 (16,3 %)** — `Encoder not found` or `received no packets` |
| imagemagick · **outputs** | 183 | 179 | **4 (2,2 %)** — `clip`, `jpt`, `mask`, `thumbnail` |
| ffmpeg · **inputs** materializable | 114 | 106 | **8 (7,0 %)** |
| imagemagick · **inputs** materializable | 160 | 134 | **26 (16,2 %)** |

**And the level 0, the maid by name: of the 473 input formats that this document attributes to FFmpeg, the binary does not recognize 17** → **3 385 edges (2,44 %) dead by name only**. **Ten of the seventeen are Linux capture devices** (`alsa`, `oss`, `pulse`, `jack`, `sndio`, `video4linux2`, `x11grab`, `kmsgrab`, `fbdev`, `iec61883`): **are not file formats at all**, and ConvertX declares them as inputs because it copied the output `ffmpeg -formats` without filtering.

**The 16,2 % ImageMagick deserves to be read in full, because it is the best illustration of the thesis of this document:** of the 26, **20 are raw pixel formats without header** (`bayer`, `bgr`, `bgra`, `cmyk`, `gray`, `map`, `mono`, `pal`, `rgb`, `rgba`, `uyvy`, `ycbcr`, `yuv`…), all with the same mistake —`must specify image size`— **about files that ImageMagick just wrote himself**. The geometry **it's not in the file**, and ConvertX invokes `magick ENTRADA -auto-orient SALIDA` **without `-size` 'Cause he doesn't have a place to keep that data**. **The edge is irrecoverable with that invocation, and not by a motor failure: the information is not.**

### 3 · But the rate is NOT uniform — factor 18, and this saves the argument of the graph

| Group | Nominal | IC 95 % |
|---|---:|---|
| `ffmpeg` **crossing** families | **76,9 %** | [67,3 – 84,4] |
| `ffmpeg` same family | 28,8 % | [21,2 – 37,9] |
| `imagemagick` different family | 5,1 % | [1,7 – 13,9] |
| `imagemagick` **same** family | **4,2 %** | [2,3 – 7,6] |
| **edges playing PDF** (n=100) | **3,0 %** | **[1,0 – 8,5]** |

**It is not that FFmpeg is worse than ImageMagick: it is that the Cartesian product of FFmpeg crosses modalities and that of ImageMagick is not.** The `245 × 183` ImageMagick are almost all image against image, **and there the board is almost true**.

> **And the priority stratum —PDF as an intermediate, the one that supports the multi-high of this document — goes to the 3,0 %.** **The edges that the graphus really uses YES exist.** The two facts — the 50,5 % global and 3,0 % useful stratum— **you have to quote them together or the number is misleading.**

### 4 · The three examples of the table above, reexecuted

- **`epub → png`: It's not a dead edge, it's a motor selection failure.** `epub→pdf` flaws with **LibreOffice** (`rc=1` invocating `soffice` directly on Linux, and HTTP 500 via Gotenberg) **and it works with Calibre** (`rc=0`, PDF of 26 817 B, 565 characters, sentinel and table intact). **And ConvertX has Calibre Adapter** (`calibre.ts`, 26 inputs / 20 outputs): what fails is the bug of the dispatch of `main.ts:213-229`.
- **`docx → webp`** works.
- **`tex → docx`** is untouchable in Windows (without Pandoc or XeLaTeX) and **achievable inside the container** of ConvertX, that does bring them.

### 5 · The design consequence

> **The node of the graph cannot be the format and the ridge cannot be the pair.** Four independent measures say it: `epub→pdf` is real with Calibre and nominal with LibreOffice; `png→ico` is real by FFmpeg and nominal by ImageMagick; `svg→png` is real in the ImageMagick of Windows and nominal in the Debian; and the headless crudes are irrecoverable with the invocation of ConvertX and trivials with `-size`.
>
> **The minimum viable edge is `(origen, destino, motor, parametrización, build)`.**

**And an operational consequence:** **sound the map of abilities when booting, not read these tables.** Costs **1 104 probes and ~11 minutes cold** for FFmpeg + ImageMagick and **decide the 45 % of the population of the**. With that census, the term *«+50 by nominal edge»* that `bench/fidelidad-caminos.md` §5.2 proposed for cost function **go away**: for the semi-edges no longer have to guess.

**PENDING:** the **54,78 %** of undetermined edges—which could not be sounded because there is no way to make a file of the source format—requires a corpus of **445 formats that no local motor writes**. It's the only thing that makes the central stage (48,6 %) in a measured number.

Even with all this, **the margin on 152 584 remains large and remains purely algorithmic: it does not require a more motor.** What you can't say anymore is *«still discounting aggressively»* without giving the discount.

---

## 6 · And the discount has its own recovery — **MEASURED on 21/08/2026, 14:00** (`bench/invocacion-aristas.md`)

The 50,5 % top **was measured whole with the invocation of ConvertX**. The question left open —*how much of that is capacity and how much order is*— he closed himself up **the 34 + 37 dead semi-edges and 118 nominal edges**, that is **a census of the failures, not a new sample**, with a declared invocation policy **before** of measurement and **with the same judge**, not to measure the judge instead of the invocation.

> ### **The 18,8 % of the 50,5 % is invocation, not capacity.** IC 95 % [16,8 – 21,3].
> With the **same engines, the same build and the same corpus**, the lower nominal rate **50,5 % to 41,0 %**.

| Category | Edges | % of the 50,5 % |
|---|---:|---:|
| **Recoverable with flag — automatic win** | **3 226** | **10,2 %** |
| Recoverable with a user parameter | 2 704 | 8,6 % |
| **Irrecoverable** | **25 603** | **81,2 %** |

**What exactly happens to the four rows of the table §2 of this document:**

| | Dead | **Revival** | |
|---|---:|---:|---:|
| Semiarists of **input** | 34 | **22** | **64,7 %** |
| Semiarists of **output** | 37 | **8** | 21,6 % |

**Read bad is a problem of invocation; writing what the binary does not know how to encode is a build problem:** of the 33 dead departing semiarists of FFmpeg, **19 are non-compiled encoders** (`ac4`, `dts`, `gsm`, `speex`, `vc1`…) and **2 are DASH sidecar muxers who do not declare codec by default** — that is, **21 of 33 they are not invocation at all**. And of the 4 of ImageMagick, **three (`clip`, `mask`, `thumbnail`) are not conversion destinations but property extractors: that ConvertX declares them is a catalog error, not a broken edge**.

**The 20 raw without head — the star example of §2 from this document—relive 17 of 20, and that compels us to nuance the phrase that this document wrote:** *«the edge is irrecoverable with that invocation, and not by a motor failure: the information is not»* **is correct, and now it is known that the missing information is FOUR data, not one**: geometry, **depth**, number of channels and interlaced order. **This ImageMagick is Q16-HDRI and write the crudes to 16 bits per channel**, so a `.rgb` of 64×48 occupancy **6 bytes per pixel**; **reread it with `-depth 8` does not fail: delivers the exact geometry requested and rubbish pixels**. *(`ftxt` does not revive — MRS 0,652 against the original—, `map` requires a separate palette file, and `bgro` with a coat `0xC0000005` because the writer emits 12 bits per channel, which is not a valid width.)*

**And the bias of that recovery must be said: all the seeds were written by ImageMagick himself, so the seeds 16 bits are YOUR agreement.** A `.rgb` of a camera or other program would come to 8 bits and **the same flag would give garbage**. **The recovery rate of crude oils is, by construction, a higher ratio**, and that makes the category “recoverable with a parameter» **more expensive than it seems**.

**The other discount of this document — the `imagen → pdf` with an absurd page—recovers whole:** the **6 of 6 degradations P7 they disappear** with explicit density. *(Accounting Notice: **no** enters the 18,8 %, because a degradation is not a nominal edge — these edges already counted as real. Here it is measured **quality, not quantity**.)* **AND `-density 150` it's not enough: it's still producing a A3 and a half (325,1 × 182,9 the correct variant calculates the density so that the image fits on the target page: 210,0 × 118,1 mm, A4 exact, 7 of 7 Complete.**

### 6.1 · The documentary stratum, with a complete census — and coincides with the 3,0 % of §3

| Engine | Edges | Assessed | **Nominal** | Rate |
|---|---:|---:|---:|---:|
| **Ghostscript** | 9 | **9 (complete census)** | **0** | **0,0 %** |
| **gotenberg-chromium** | 25 | **25 (complete census)** | **0** | **0,0 %** |
| gotenberg-lo | 102 | 30 | 2 | 6,7 % |
| **Total** | **136** | 64 | **2** | **3,1 %** [0,9 – 10,7] |

> **The documentary surface is the most solid one that has been measured: 3,1 % face to face 50,5 % global — and COINCIDE with 3,0 % of the PDF stratum §3, measured with other engines, another protocol and another sample. Two independent measures that give the same.** It is the strongest argument that has the graph of this document.

The two nominal ones are `epub → pdf` and `dbf → pdf`, both with HTTP 500 of LibreOffice. **`epub → pdf` reproduces by THIRD time and by a third path** —flaws invoking `soffice` directly (`rc=1`), fault via Gotenberg (HTTP) 500) and **works with Calibre**—, confirming the §4 of this document. **And the whole bias: 72 of the 102 LibreOffice extensions could not materialize** —are the inherited proprietary formats that **read and don't write** (`123`, `wpd`, `pages`, `key`, `vsd`…)—, so **that's it 3,1 % is also a lower height.**

### 6.2 · What this changes in how this document is quoted

1. **The phrase “a declared table is not a capacity” remains correct, and now it has its DOS numbers: 50,5 % of nominal edges with the invocation of the sector, 41,0 % with a careful invocation.** The difference between the two **is the product, not the sector**.
2. **You can write a concrete promise: 3 226 edges more than ConvertX with exactly the same engines installed and without asking the user.** AND **you can't promise** the 81,2 % remaining.
3. **The sixth dimension of the edge is confirmed from the other side:** the `build` decide **19** of the 33 dead FFmpeg and dead-end semi-edges `parametrización` other **8**. **A catalog that doesn't carry the two lies as soon as you change the machine.**
4. **And the sound when you start gains a method condition: writer and reader have to be the same engine.** `ffmpeg -i x m.rgb` use the muxer `rawvideo`, that **ignores the extension and blows the `pix_fmt` of the entrance**: the file called `m.rgb` **does not contain RGB**, and a built capacity map would be measured against files that are not what they say they are.
