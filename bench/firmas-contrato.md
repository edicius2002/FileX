# Format signature terminology in the verification contract

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/firmas-contrato.md)

**Task F1** — C14 of `ESTADO-Y-REPARTO.md` §3.C, open by `bench/aristas-nominales.md` §11.3:
*«point 1 only the contract was evaluated in the 12 % of destinations of a sample of 498 edges;
expand the vocabulary of verifier signatures (today 24 names) is work pending»*.

**Date:** 21 August 2026.
**Machine:** Windows 10, 12 cores, Python 3.11.9, FFmpeg N-121159, ImageMagick 7.1.2-21 Q16-HDRI, Ghostscript 10.07, container `filex-convertx` (Debian forky/sid) with its 20 engines.
**No GPU and no request for your lock. No new units:** `bench/scripts/verificador.py` remains the standard library of Python and nothing else — there is no `file` nor `libmagic` on this Windows and the table has been built running the engines, not reading specifications.
**Outputs:** `bench/salidas-firmas/` (1,9 MB, **text**, with `MANIFIESTO.md`).

> Each statement is marked **MEASURED** or **PENDING**.
> **Two other agents ran in parallel.** Relative figures within each batch are solid;
> the **absolute milliseconds are not comparable to those of other reports** and it's said where it matters.
> All the cost tandas carry **the two noise witnesses**, with its own end in the process.

---

## 0. The three mandatory sentences, and six more

1. **The actual destinies fraction with the point 1 of the assessed contract, 12,4 % to the 54,2 %** on the same sample 498 edges of E1, with the same seeds and the same invocation 598 (498 + 100 of the PDF stratum, of the 18,9 % to the 58,0 %; and on 386 that they do deliver a file, 16,1 % to the 69,9 %. **MEASURED.** *(§5.1)*
2. **Positive False that adds on 53 gold standard outputs:**, with the two engines, and with the same 3 notices in process and 4 with subprocesses that published the three previous reports of the verifier 5 documented failures remain trapped and added **6 new manufactured failures** that old vocabulary didn't see. **MEASURED.** *(§6.1)*
3. **Of the 88 % not evaluated (436 of 498), the 47,9 % our debt — you claim that they exist and we didn’t have—and the 17,2 % is the property of the formats: there is no marker to recognize.** There's a left one 9,2 % and an open debt 25,7 % in which there is no file to judge because the edge fails before.
   **Uncovering those 112, the cast is 64,5 % our debt to the 23,1 % format ownership.**
   **MEASURED.** *(§5.3)*
4. **The distinction is not theoretical: 90 of the 381 formats with veredicto (23,6 %) They're not even a marker**, and has been measured, not deduced — by writing them two or three times with different contents and checking that they do not share a byte in fixed position. Pixels raw, fax CCITT, raw PCM and markup in fragment. **MEASURED.** *(§2, §3)*
5. **And a marker doesn't identify a format: 67,4 % of those who have it.** Fifteen formats start by `PK\x03\x04` and another fifteen `<?xml`. To say “is a ZIP” is true; to say “is a DOCX” requires the opening of the ZIP. **MEASURED.** *(§3.3)*
6. **The emblematic failure of the project is reproduced with a real motor and 22 destinations at once:**
   `magick x.png y.group4` returns **rc=0** and delivery **a PNG**. Same with `.null`, `.mvg`, `.msl`,
   `.data`, `.vid`, `.flif`… **Neither the old vocabulary nor the new one catches him by signature**, because for that it would have to know what signature to expect `.group4` and `.group4` he's got a rule that he doesn't need to know —**G6: the output has the same signature as the entrance**— which costs 0 and it goes from **0/22 to 22/22**. **MEASURED.** *(§7.1)*
7. **The answer to the design question is that it is NOT enough to do the points 2-5, and for a structural reason: the contract probe reads CABECERAS, and a format without a marker also has no header.** On a `.rgb` the verifier declared `1_firma`, `3_propiedades` and `4_pedido` **covered** having measured zero. Corrected: now says he can't. **MEASURED.** *(§7.2)*
8. **Cost doesn't move.** `firma_real` on PNG, JPEG, MP4, PDF and FLAC: **0,047–0,065 ms**, like with 24 the only way to face is the ZIP, which opens the central directory to separate docx/xlsx/pptx/epub/odt: **0,255 ms, and only the ZIPs pay for it**. **MEASURED.** *(§6.3)*
9. **And two faults of the own verifier found when measuring, the two corrected:** `csv.Error` **it's not subclass `ValueError`**, so the TXT of 156 MB of ImageMagick **tore the process down**; and a
   `.html` it was classified as CSV and shot `D2 número de campos no constante` —the false positive
   `bench/contrato-quinto-punto.md` §3.1 call *«a false positive that happens by chance»*—.
   **MEASURED.** *(§8)*

---

## 1. The universe: what fates must be truly verified

`analysis/00-matriz-formatos.md` public **896 input and input formats 503 output** declared by the 20 convertX adapters. Retracted with the same pair that you used E1 (`_formatos.py`, which reproduces exactly FFmpeg 473/202 e ImageMagick 245/183) appear **895 and 502**. **The difference of one in each column has not been located and declared**; all he's wearing 502, that is the figure that this report
can play. **MEASURED.**

The ones to verify are **the 502 output**: point 1 judges what is given.

**The three proxies of demand**, because prioritizing in alphabetical order would have been spending the job where nothing is asked:

| Proxy | Description | Size |
|---|---|---:|
| **Gold standard** | destination extensions of the 39 orders `bench/salidas-referencia/referencia.json` | **17** |
| **SnapOtter** | the catalogue of entry `repos/orchestrators/SnapOtter/.../modality.ts` | **86** |
| **Sectoral consensus** | how many of the 20 adapters declare that format as output | 1–8 |

The 17 of the gold standard (`pdf png jpg webp mp4 mp3 flac wav csv gif avif m4a opus json mkv webm tif`) are the ones that a product serves every day, and **the old vocabulary already covered them**. The question of C14 it is not about them: it is about others 485.

---

## 2. The method: probe in execution, not deduce

**There is no `file` nor `libmagic` on this Windows, and reading a magical byte table from a manual would be exactly what this repository has been refuting from the beginning** —`av1_nvenc` it appears listed and does not work. So the table has been built running:

> **Each output format is written DOS or TRES VECES with deliberately different content and looks at which positions of the 64 first bytes match ALL samples.**
>
> - there are stable positions → format has marker;
> - there's no → format **no marker**, and that's an answer, not a lagoon.

**Coverage of census — MDD:**

| Engine | Where | Declared destinations | Written |
|---|---|---:|---:|
| ffmpeg | Windows | 202 | 157 |
| ImageMagick | Windows | 183 | 174 |
| Ghostscript | Windows | 18 maped devices | 17 |
| graphicsmagick, vips, Pandoc, inkscape, potrace, assimp, dasel, libjxl, libheif, vtracer, resvg, dvisvgm, LibreOffice, calibre | container `filex-convertx` | 162 exclusive | — |
| **Total, 502** | | **502** | **423 (84,3 %)** |

The **79 remaining** he doesn't write any engines of this machine or the container. **They are not filled with an assumption: they are declared.** Almost all are formats that E1 I had already refuted another way (`302`, `ac4`, `avs3`, `dnxhd`, `dts`, `dv`, `gsm`, `gxf`, `h261`, `h263`, `mlp`, `thd`…: `Encoder not found` or `received no packets`).

### 2.1 The three answers, not two

| Category | What does it mean | What does the contract do |
|---|---|---|
| **1 · Evaluable and evaluated** | there's a marker and it's on the board | evaluates the point 1 |
| **2 · Evaluable and we do not evaluate** | there is a marker and missing the entrance | **debt**: we have to close it |
| **3 · Not assessed by nature** | there's no marker to recognize | **Not applicable**, and it's said that |

**«It does not apply» and “I don’t know” are not the same, and the verifier did not distinguish them.** To this day
`cobertura["1_firma"]` I was worth it `True` **unconditionally**: declared the point 1 covered in the 100 % of files while E1 I was only evaluated in the 12 % of destinations. **It's the same fault `markitdown-mcp` that this repository has been quoting from the beginning, within its own verifier.** Fixed: `cobertura["1_firma"]` is `True` if evaluated **or if the format doesn't have
marker**, and `False` if it's just not on the board.

### 2.2 Two false positives of the method, paid and corrected

**Refuting the harness itself before publishing is part of the method.** The first census gave two classes of "marker" that were not:

| # | Symptom | Cause | Correction |
|---|---|---|---|
| 1 | the formats of **Raw PCM** (`sb`, `ub`, `sw`, `uw`, `al`, `ul`, `pcm`, `dfpwm`, `g722`, `sbc`, `msbc`, `latm`, `loas`) they were dating a common prefix **64 bytes** | the two audio seeds were **two phase breasts 0**, and the audio track of the two videos was **the same bosom 440 Hz**. The «marker» was the sign | three different audios (synthesis 440 Hz, **white noise**, breast 110 Hz) and a different audio track in each video |
| 2 | `info` (complete route), `shtml` (`<map name="…`), `uil`, `pdb` they were going out with long prefixes | those formats **the name or route of the file** in the head, and my two samples were called similar | each sample is written in **a different directory with a different name** (`d0/v7.x` and `x1/w7919.x`) |

With the correction, the 13 raw PCM formats pass from “have marker 64 bytes» a **«they don't have one»**, that is the truth. **MEASURED.**

### 2.3 Control of three seeds over Pandoc — the cleanest refutation of the report

The two markdown seeds of the census **start both by a title**. The 64 Pandoc destinations inherited that structure and appeared with prefixes 2 to 5 bytes (`==`, `=====`, `{#`,
`\begin{frame}{`, `<section id="`…) they seemed to be markers.

It was added **a third seed beginning with prose plain** and repeated 64 (`_cont_pandoc3.py`):

> **42 of the 64 Pandoc destinations lose the ENTERE prefix.**
> `asciidoc`, `commonmark`, `context`, `djot`, `docbook`, `docbook4`, `docbook5`, `dokuwiki`, `gfm`,
> `haddock`, **`html`, `html4`, `html5`**, `jats` (the four), `jira`, `latex`, `man`, `markdown` (the four), `markua`, `mediawiki`, `ms`, `muse`, `opml`, `org`, `plain`, `rst`, `tei`, `textile`,
> `typst`, `xwiki`, `zimwiki`, `biblatex`, `bibtex`.

The 22 that **yes** they keep prefix with three seeds are those that go inside a container or carry a fixed preamble: `docx`, `epub`, `epub2`, `epub3`, `odt`, `pptx`, `pdf`, `rtf`, `json`, `csljson`,
`ipynb`, `icml`, `fb2`, `opendocument`, `chunkedhtml`, `htmlz`, `beamer`, `revealjs`, `s5`, `slidy`,
`slideous`, `dzslides`, `texinfo`.

**The lesson, and it's worth the whole census:** *a common prefix between two samples is not a marker until it has been tested with a sample that breaks the shared structure.* Without the third seed, this report would have declared 42 «evaluable» markup formats and would have been 42 useless — and dangerous — entries on the table.

### 2.4 What the method cannot decide, declared

| Limit | How many | Why |
|---|---:|---|
| **A single writer by format** | most | a stable prefix can be from **format** or **writer**. `# ImageMagick pixel enumeration`, `# File produced by OpenAsset…`, `solid AssimpScene`, `; FBX 7.5.0 project file`, `GIMP Palette` are banners of the engine. With a single writer you can’t separate: **21 formats are declared undetermined by this** |
| **The engine wrote something else** | **22** | `magick x.png y.group4` the sample describes the engine, not the format (§7.1) |
| **Marker beyond byte 512** | 4 | `pict` he's got it on him 522, `pcd` 0x800 512 bytes at once and does not see them |
| **Not awkward** | 79 | no local motor or container produces it |

---

## 3. The census: the 502 destinations in the three categories

**MEASURED** (`categorias.json`, `_categorias.py`):

| Category | Vocabulary **old** (24 names) | Vocabulary **new** |
|---|---:|---:|
| **1 · Evaluable and evaluated** | **33 (6,6 %)** | **298 (59,4 %)** |
| **2 · Evaluable and We DO NOT evaluate it (debtedness)** | 262 (52,2 %) | **12 (2,4 %)** |
| **3 · Not assessed by nature** | 90 (17,9 %) | **106 (21,1 %)** |
| — · Determined (declared, not filled) | 117 (23,3 %) | 86 (17,1 %) |

And the cast that answers the question of the commission, **on the 469 destinations that old vocabulary did not evaluate**:

| | Targets | % |
|---|---:|---:|
| **It was our debt, and it's closed** | **265** | **56,5 %** |
| **It is the property of the formats: no marker** | **106** | **22,6 %** |
| It's still debt | 12 | 2,6 % |
| Determined | 86 | 18,3 % |

> **On the 381 formats with marker verdict: 291 they have it (76,4 %) and 90 no (23,6 %).**
> **MEASURED.** Almost one in four output formats that ConvertX declares **he can't have the point 1 of the contract, and not because of our.**

### 3.1 The 90 without a marker, by family

| Family | Examples | Why no marker |
|---|---|---|
| **Crude pixels** (20+) | `rgb rgba bgr bgra cmyk cmyka gray graya yuv ycbcr uyvy pal map mono bayer` | the file **it's the pixels**. Geometry goes out 20 that E1 §4.2 found that **ImageMagick can't read it even though he just wrote it** |
| **Fax CCITT** | `g3 g4 fax` | raw compression data, without container |
| **Raw PCM** | `sb ub sw uw al ul pcm dfpwm g722 sbc msbc latm loas` | samples and nothing more |
| **Markup in fragment** | `md rst org textile typst latex man ms docbook jats tei mediawiki gfm commonmark…` | plain text. **MEASURED with three seeds** (§2.3) |
| **Field head without constant** | `tga icb vda vst art wbmp otb palm pix rgf hrz strimg mtv` | the first bytes are values, not constant. *(TGA 2.0 take a ride `TRUEVISION-XFILE` **at the end** and it is optional: it would be another probe)* |
| **Name collision** | `avs` | the same extension are **three formats**: ImageMagick's AVS X image, FFmpeg Argonaut video and AviSynth script. **No signature can decide which one was requested** |

### 3.2 The 12 who remain in debt, on their motive

**None is a forgetfulness: each has a measured reason not to be on the table.**

| Format | Adapters | Reason |
|---|---:|---|
| `pct`, `pict` | 2 | PICT marker is on the **byte 522** and the probe reads 512 |
| `pcd`, `pcds` | 2 | `PCD_IPI` is in the **byte 0x800**; the first 2 KB is filled `0xFF` — and that stuffing **home with the synchronism of audio plot MPEG**, so today a `.pcd` is classified as `mpegaudio` |
| `3ds` | 1 | their marker are **two bytes, `MM`**, that clash with the `MM\x00*` adding it would buy a format and risk all the TIFFs |
| `a64`, `apm`, `aptx`, `aptxhd`, `rso`, `rb` | 1 | markers 2 to 6 bytes of formats with **single adapter**: very low risk of collision due to very little demand |
| `fbxa` | 1 | the prefix is `; FBX 7.5.0 project file`, a **banner of writer** with version number inside |

### 3.3 The taper to say even if the order did not ask for it: a marker does not identify a format

**MEASURED: 291 formats with marker, 196 (67,4 %) share their first four bytes with at least another format.** There are **51 groups**. The elders:

| Marker | n | Formats |
|---|---:|---|
| `PK\x03\x04` | 15 | `docx docm dotx dotm epub epub2 epub3 kepub.epub odt ott odg pptx htmlz txtz 3mf` |
| `<?xml` | 15 | `svg msvg rsvg svgz collada dae fodt fb2 fxg gimppath htm mpd ttml assxml xml` |
| `%!PS-Adobe` | 10 | `ps ps2 ps3 postscript eps eps2 eps3 epsf epsi epi` |
| `\x89PNG` | 8 | `png png8 png00 png24 png32 png48 png64 apng` |
| `\x00\x00\x00\x20ftyp` | 8 | `mp4 m4a m4b m4v f4v psp h264.mp4 av1.mp4` |
| `Y\xa6j\x95` | 7 | `ras sun sunras rs im1 im8 im24` |
| `\x1aE\xdf\xa3` | 6 | `mkv webm av1.mkv h264.mkv h265.mkv h266.mkv` |

**Consequences of design:** the point vocabulary 1 has **two levels**, and mixing them is inflating the figure.

- **Format level**: `firma == "png"` decides that a `.png` it's a PNG.
- **Family level**: for `.csv`, `.md`, `.html`, `.xml`, `.json`, `.txt`… the proof is *«this is text»* or *«this is XML»*, no *«this is CSV and not TSV»*. **28 extensions** they're marked like that (`EXT_FAMILIA`) and the verifier says it with a finding `G5 informativo`.

And there's a face-to-face exception that does make up: **`PK\x03\x04` it's unchanged opening the ZIP**. The second pass reads the member `mimetype` without compressing (byte 38) for ODF and EPUB, and the names of the members (`word/`, `xl/`, `ppt/`) for OOXML. Cuesta **0,255 ms** and **only the ZIPs pay** (§6.3). Without her,
`docx`, `xlsx`, `pptx`, `epub`, `odt`, `ods` and `odp` —seven maximum demand formats—will be indistinguishable among themselves.

---

## 4. The expanded vocabulary

**MEASURED** (`vocabulario.json`):

| | Before | Now |
|---|---:|---:|
| **Signature names** that `firma_real` can return | **24** | **147** |
| Magic byte inputs in `FIRMAS` | 14 | **116** |
| Trademarks `ftyp` of the ISO-BMFF family | 14 | **39** |
| **Extensions in `EXT_A_FIRMAS`** | 26 | **338** |
| Extensions declared **without marking** (`EXT_SIN_FIRMA`) | — | **112** |
| Check extensions **family** (`EXT_FAMILIA`) | — | 28 |

### 4.1 What was added, and where everything comes from

- **The table `FIRMAS`** changes from 14 to 116 inputs `(desplazamiento, bytes, nombre)`. **They all leave the census**, with the real header of at least two formatted writings saved in
  `firmas_censo_local.json` / `firmas_censo_contenedor.json`.
- **Markers who are not in the byte 0**: `ftyp` (4), ` EMF` (40), the version of XWD (4), and
  **`BOOKMOBI` in the byte 60** for MOBI/AZW3 — where the apparent prefix (`Unknown…`) is the **title of the book** that the Calibre print, not a marker.
- **Four preached instead of literal**, because the marker is a set and not a constant:
  the family **PNM** (`P1`..`P7`, `PF`/`Pf`), **PCX** (`0x0A` + version + encoding + bits),
  **MPEG-TS** (0x47 each 188 bytes, and 0x47 in byte 4 for M2TS) and **MPEG audio versus ADTS** (both start with `FF Ex`; layer bits are worth `00` in ADTS and never in MPEG-1/2 audio).
- **Refinement of packaging**: RIFF (webp/wav/avi/rmid), FORM (aiff), ISO-BMFF (39 trademarks),
  **ZIP** (epub/odt/ods/odp/odg/docx/xlsx/pptx) and CFB/OLE.
- **Refining of text**: `%!PS`, `{\rtf`, `#EXTM3U`, `WEBVTT`, `[Script Info]`, `YUV4MPEG2`,
  `;FFMETADATA`, `/* XPM */`, `#define `, and the XML prologue with its root element to separate
  `svg` of `html` of `xml`.

### 4.2 Data-justified exceptions

`bench/verificador-fidelidad.md` §6 I'm afraid that **between the 5 and the 7 % of a verifier are exceptions that are not deducted from the specification**: 85 lines the first time, 74 the second. **Here the constant reappears with another face**: are not poorly calibrated thresholds, they are **board entries that had to be removed or corrected because they had marked a legitimate output as a fault**. They don't count on lines—each is
a line—but **no deduces from a specification: the six came out of execution**.

| # | Retired or corrected entry | What a rat |
|---|---|---|
| 1 | `.obu` I was hoping `flujo_es` (annex-B startup code) | a AV1 OBU **is not Annex-B**: starts by `12 00 0a`. Legitimate departure of marked FFmpeg `fallo`. Replaced by a marker `av1obu` measured on 3 samples |
| 2 | `.y4m` I was hoping `y4m` and not detected | `YUV4MPEG2` I was alone in the branch of the **text**, to which it is not reached because the body of the Y4M is binary. Moved to the table of magical binary |
| 3 | `.avs` I was hoping `flujo_es` | the same extension are **three different formats** in three engines `EXT_SIN_FIRMA` for that reason written |
| 4 | JBIG **behind** ICO in the table | share `00 00 01 00` and the one of JBIG is longer. Reordered: a valid ICO cannot declare 0 images |
| 5 | `.html`, `.xml`, `.txt` with strict signature | Pandoc emits **fragments** without a prologue: `<h2 …`. They accept the text family and are marked as a family check |
| 6 | `.csv`/`.json` keep them up `{"texto"}` | it's the check they already had and **continues to catch a binary in a textual destination** |

The first three found them `_valida_tabla.py` **writing them 385 local destinations and passing the point 1 on each legitimate output** (§6.2). They don't deduce themselves by reading anything.

### 4.3 What you see who invokes the verifier

The CLI doesn't change signature **now he says what he could do with the point 1**:

```
python bench/scripts/verificador.py --salida z.rgb --entrada corpus/imagen/tipico.png --destino rgb
```
```
CONTRATO (grupo A)     AVISO      z.rgb
  [p1 G4 informativo] el formato no tiene marcador (pixeles crudos sin cabecera):
                      el punto 1 NO APLICA a .rgb
  [p1 G6 aviso] la salida tiene la MISMA firma que la entrada (png) y se pidio .rgb:
                el motor no reconocio la extension y conservo el formato de origen
  punto 1: no_aplica
  cobertura: PARCIAL (sin cubrir: 4_alfa, 5_escritura)
```

`verificar()` returns a new key, **`punto1`**, with four values —`evaluado`, `familia`,
`no_aplica`, `sin_vocabulario`— and `punto1_estado(ruta)` the calculate loose. **It's the answer to the question of E1 and that's why it's published apart from the verdict:** coverage and verdict are different things.

---

## 5. The honest metric: the same sample E1, reexecuted

The metric that requests the commission is not "how many signatures I know": it is **what fraction of the actual destinations passes from "non-evaluable" to "evaluated"**. To make the figure comparable to the 12 % of E1 to measure over **the same sample**: his 498 general edges plus 100 the PDF stratum, with the same random seed, the same invocation of ConvertX and the same intake seeds.

`bench/salidas-aristas/` it has been read and **it's not touched**. Your `pool/` I was erased —711 MB, regenerable—so `_remuestra.py` redo the 188 input seeds with the **same provenance** that E1 registered `semi_entrada.json`, in a disposable directory of its own. **The 598 edges have become truly**, JSON has not been reinterpreted: it was necessary to know if the new vocabulary
mark as a fault any legitimate output.

**The control that the remediation is the same measure — MEASURED:** passing the **freezer E1** on new outputs, the point 1 is evaluated in **62 of 498 = 12,4 %**, which is
**exactly** what he published `aristas-nominales.md` §2. In the PDF stratum it leaves 50 compared with his 51 (a different edge). **Reexecution reproduces the starting point.**

### 5.1 The figure

**MEASURED** (`remuestra.json`, `resumen_remuestra.json`):

| | Group **general** (n=498) | Group **PDF** (n=100) | Union (n=598) |
|---|---:|---:|---:|
| **E1, as he published it** | **12,4 %** | 51,0 % | 18,9 % |
| Old Vocabulary, Reexecuted | 12,4 % | 50,0 % | 18,7 % |
| **NEW Vocabulary** | **54,2 %** | **77,0 %** | **58,0 %** |
| — format does not have a marker: **Not applicable** | 15,3 % | 12,0 % | 14,7 % |
| — still without vocabulary: **debt** | 8,0 % | 8,0 % | 8,0 % |
| — there is no file to judge (the edge fails) | 22,5 % | 3,0 % | 19,2 % |

> ### **Point 1 of the contract 12,4 % to the 54,2 % of the real destinations.** **MEASURED.**
>
> And about the **386 edges of the general stratum that did produce a file** —that is where the question makes sense—it goes from the **16,1 % to the 69,9 %**.

**The other half of the figure, and it's the one that makes the 54,2 % it's not a hidden roof:** of what is not assessed, **the 15,3 % is because the format has no marker**, and there the verifier no longer shuts up: he says
`G4 informativo · el punto 1 NO APLICA`. Adding the evaluated and what does not apply, **point 1 has a motivated response in the 69,5 % of destinations**, compared with the 12,4 % before.

### 5.2 None of the 598 legitimate outputs are marked as a failure — **MEASURED**

| | Old Vocabulary | New vocabulary |
|---|---:|---:|
| Edges in which the point 1 shoot `fallo` | **1** | **0** |
| …of them, edges that E1 counted as **actual** | 0 | **0** |

**Zero false positives on the entire sample.** And we must also count the loss, because it is real:

> **The new vocabulary PIERDE the only detection the old man had, and he loses it for being more honest.** Is `epsi → group4`: E1 he marked it, 'cause his board supposed to `.group4` it was to be a TIFF and got text. **That assumption is false, and it has been proven to be executed:** `magick x.png GROUP4:y.dat` write **raw CCITT data 326 bytes, no header**, not a TIFF `.group4` correctly
> declared **without marking**, point 1 says "do not apply" and detection disappears.
>
> **She's recovering G6** (§7.1): the output `epsi → group4` is **PostScript 13 MB**, exactly the signature of the entrance.

### 5.3 The casting of 88 %

E1 could not evaluate the point 1 in **436 of the 498** edges of the general stratum: **the 87,6 %**. This is your cast, measured one by one:

| | Edges | % of the 88 % |
|---|---:|---:|
| **It was our debt, and it's closed** | **209** | **47,9 %** |
| **It is the property of the formats: there is no marker to recognize** | **75** | **17,2 %** |
| It remains a vocabulary debt | 40 | 9,2 % |
| There is no file to judge: the edge fails before (criteriory) N1) | 112 | 25,7 % |

AND **taking off the 112 where there's nothing to look at**, on the **324 edges who did deliver a file**:

| | Edges | % |
|---|---:|---:|
| **It was our debt** | **209** | **64,5 %** |
| **It is the property of the formats** | **75** | **23,1 %** |
| It's still debt | 40 | 12,3 % |

> **Almost two thirds of the 88 % was a gap in our vocabulary and almost a quarter is a property of the formats.** The census figure 502 targets (§3) points in the same direction from the other side: **56,5 % debt closed, 22,6 % format ownership.** The two measures are independent—one is the declared population, the other one sample executed—and they coincide in the order of magnitude.

### 5.4 G6 on the sample: 19 more edges, 17 that E1 counted as real — **MEASURED**

`_g6.py` rematerializes 188 input seeds, calculate the signature with the new vocabulary and apply the preaching G6 at 598 rows already measures (`g6.json`):

| | |
|---|---:|
| Edges in which G6 shoot | **19** |
| …that E1 classified as **actual** (Complete 13 · DEGRADED 4) | **17** |
| …that E1 already classified as nominal (STRUID)) | 2 |

**The 19 are ImageMagick returning the input format**: `pdf → pocketmod`, `pdf → inline`,
`pdf → data`, `gif → clipboard`, `gif87 → mvg`, `jpc → clipboard`, `j2k → null`, `epdf → null`,
`mat → null`, `dxt5 → data`, `avif → inline`, `mpeg → histogram`, `rsvg → data`, `ept → clipboard`,
`epi → sf3`, `fl32 → sf3`, `vda → vid`, `pcds → pcd`, `epsi → group4`.

**Two honest nuances, and that's why G6 is `aviso` and no `fallo`:**
- **`pcds → pcd` and `vda → vid` are conversions within the same family** (PhotoCD and TGA): the signature cannot change can be correct `aviso` is the right severity; a `fallo` it would be a false positive.
- **`vda → vid` also uncovers the TGA/CUR collision** declared §10: A non-compressed TGA begins with
  `00 00 02 00`, like a Windows cursor, and the verifier calls it `cur`. G6 it shoots correctly — the two signatures match—but the name it publishes is wrong.

**This confirms the note `aristas-nominales.md` §11.3 —*enlargement of the vocabulary can only go up 50,5 %, never lower it*— and he puts number on it: +17 edges of the general stratum and the PDF that E1 counted as real and they deliver the input format.** What is not done here is to recalculate the 50,5 %: that demands redoing the extrapolation of E1 and it's his report. **PENDING.**

---

## 6. What can't be broken

### 6.1 The 53 gold standard outputs: **0 false positives** — **MEASURED**

`regresion53.json`. Same protocol as the three previous reports: the two engines, `alfa=True`.

| Engine | Outputs | **False positives** | False negatives | Verdicts | Warnings |
|---|---:|---:|---:|---|---:|
| process | 53 | **0** | 0 | 49 `ok_parcial` · 3 `aviso` · 1 `fallo` | 3 |
| subprocess | 53 | **0** | 0 | 48 `ok_parcial` · 4 `aviso` · 1 `fallo` | 4 |

- The **3 notices in process** are the ones of always and all legitimate: `tipico_mp4-audio.flac` (A6, inflated depth), `tipico_png-to.pdf` and `tipico_jpg-to.pdf` (P7, 1 px → 1 pt). The room with subprocesses is the bitrate of `trivial_wav-to.m4a`. **Identical to `verificador-fidelidad.md` §5.2,
  `verificador-ghostscript.md` §3.1 and `contrato-quinto-punto.md` §3.3.**
- The only `fallo` is `2pistas_mkv-to-DEFAULT.mp4`, **whose expected verdict is `fallo`**.
- The 49 `ok_parcial` are the price of the point 5 without census, measured by P3, not this job.
- **`punto1` of the 53: `evaluado` in the 53.** No one falls in «family», «does not apply» or «no vocabulary»».

**And the faults manufactured — MEASURED:**

| Case | Expected | Old Vocabulary | New vocabulary |
|---|---|---|---|
| **PNG delivered with extension `.avif`** (the failure 1 of the catalogue) | failure | **FAILURE** ✔ | **FAILURE** ✔ |
| *control*: PNG with extension `.png` | ok | OK ✔ | OK ✔ |
| file for 0 bytes presented as success | failure | **FAILURE** ✔ | **FAILURE** ✔ |
| **PNG with extension `.svg`** | failure | I was just going to go | **FAILURE** ✔ |
| **PNG with extension `.docx`** | failure | I was just going to go | **FAILURE** ✔ |
| **PNG with extension `.ico`** | failure | I was just going to go | **FAILURE** ✔ |
| **PNG with extension `.eps`** | failure | I was just going to go | **FAILURE** ✔ |
| **PDF with extension `.epub`** | failure | I was just going to go | **FAILURE** ✔ |
| **FLAC with extension `.aiff`** | failure | I was just going to go | **FAILURE** ✔ |

**Six new bugs trapped, zero regressions.**

### 6.2 The broad test: 345 legitimate outputs — **MEASURED**

The 53 they are an essential but **short: tocan 17 extensions and the new board has 338**.
`_valida_tabla.py` write **the 385 destinations that FFmpeg and ImageMagick declare**, with the invocation of ConvertX, and pass the point 1 on each output:

| | Result |
|---|---|
| Written destinations | **345 of 385** |
| State of the point 1 | 253 `evaluado` · 60 `no_aplica` · 32 `sin_vocabulario` |
| **`fallo` of the point 1 on a legitimate output** | **0** |
| `aviso` G6 | **12** — and the 12 are ImageMagick delivering a PNG (§7.1) |

**The first pass of this same test gave 3 failures** (`obu`, `y4m`, `avs`). It's the first three exceptions §4.2. **Without this test, those three would have come to the report as "better».**

### 6.3 The cost — **MEASURED** (median=9, with the two witnesses)

| File | `firma_real` **old** | `firma_real` **new** | Factor |
|---|---:|---:|---:|
| PNG 1920×1080 | 0,0586 ms | **0,0536 ms** | ×0,91 |
| JPEG | 0,0631 ms | **0,0485 ms** | ×0,77 |
| MP4 of 16 MB | 0,0701 ms | **0,0469 ms** | ×0,67 |
| PDF | 0,0504 ms | 0,0653 ms | ×1,30 |
| FLAC | 0,0445 ms | 0,0506 ms | ×1,14 |
| **DOCX (ZIP: second pass)** | 0,1031 ms | **0,2550 ms** | **×2,47** |
| **Complete contract on 53** | 52,2 ms | **47,6 ms** | ×0,91 |

**The reading:** the expanded vocabulary **it's nothing** in the normal case — differences in ±30 % on 0,05 ms are inside the noise of the batch, which was labeled `SUCIA` level ×1,20—. The only way that does cost is **second pass of the ZIP**, and is paid only when the file is a ZIP.
On the 53 contract **it doesn't get worse**.

> **Mandatory balance (CLAUDE.md §3):** these milliseconds **are not comparable** with the 0,37 ms per output `verificador-fidelidad.md` and the 0,43 ms `contrato-quinto-punto.md`. Here the suite includes the input probe and there were two more agents working. **The comparable is the old column compared with the new column, taken in the same batch.**

---

## 7. The design question: if the point 1 not apply, do you have to go with the points 2, 3, 4 and 5?

**No. And the short answer is that a format without a marker doesn't have a header either, and the contract probe reads headers.**

### 7.1 The emblematic flaw, reproduced 22 times with a real engine — **MEASURED**

`magick corpus/imagen/tipico.png -auto-orient salida.group4` returns **rc=0** and delivery **a PNG of 313 bytes with signature PNG**. Same with others 21 destinations that ImageMagick and GraphicsMagick declare to be able to write:

```
b  c  g  k  m  o  r  y  p7  preview  clipboard  data  flif  group4
histogram  inline  msl  mvg  null  pocketmod  sparse  vid
```

**It's literally the fault 1 of the catalogue `HUECOS.md` —a PNG delivered with another extension and state "Done"— produced by a frontline engine, 22 sometimes, at the same session.**

| | Contract 5 points, vocabulary **old** | Vocabulary **new, just for signature** | With the rule **G6** |
|---|---:|---:|---:|
| Detected 22 | **0** (the 22 appear `ok_parcial`) | **0** (the 22 appear `ok_parcial`) | **22** (the 22 appear `aviso`) |

**And the intermediate result is the one to emphasize, because it refutes the hypothesis I started with:
enlarge vocabulary DO NOT catch this case.** To catch `.group4` by signature, you need to know what signature to expect `.group4`, and `.group4` is raw CCITT data: **has no**. The others 21 are not even file formats: they are ImageMagick pseudoforms.

**The rule that does catch him doesn't need to know anything about fate:**

> **G6 — the output has the SAME signature that the entrance and it was not that which was requested.** It is triggered when (a) the target extension is not in the table, (b) the output signature is a recognized format name, and (c) coincides with the entry signature, with another extension.
> **Costs 0: the two signatures are already calculated.** Severity **`aviso`**, no `fallo`: proves he's suspicious, not that he's wrong.

On the 53 of the gold standard **G6 don't shoot at all** (his 53 destinations are in the table) and on the 345 legitimate outputs from §6.2 shoot **exactly on the 12 where ImageMagick delivers a PNG**. **MEASURED.**

**Consequences for the catalogue, which is where this really fixes:** here 22 edges are nominal and **you need to erase them from the reported coverage**, not to verify them better. It is the consequence not 3 of `aristas-nominales.md` §9 —*«or FileX saves geometry outside the file, or those formats are not formats and you have to delete them from the catalog»*— applied to another family.

### 7.2 The blind spot of the crude without header — **MEASURED**

`corpus/imagen/tipico.png` reduced to 64×48 and written `.rgb`:

| Measured | Value |
|---|---|
| Bytes del `.rgb` | **18 432** = **6,00 bytes per pixel** → derived depth **16 bits** (this ImageMagick is Q16-HDRI) |
| Withdrawal with `-size 64x48 -depth 16` | **1 file**, RMSE compared with the original **0** |
| Withdrawal with `-size 64x48 -depth 8` | **2 files** (`-0.png` and `-1.png`), RMSE **0,359972** — pixels rubbish |

Two things, and they both matter:

1. **Pitfall 23 of CLAUDE.md reproduces in the middle that says the result is garbage** (RMSE 0,36) **and we have to kill her in the other:** with the PNG of origin as reference, **the contract YES catches him**, by the point 4 (`I4 · DEGRADACIÓN DE PROFUNDIDAD no pedida ni inevitable`), 'Cause the entrance is from 16 bits and output comes out of 8. AND **`magick` writes DOS files**, that is a finding
   of the point 5. **What happens the four points is the case in which the reference is the crude itself**, and there the contract has no to compare: it is the stage of `bench/invocacion-aristas.md` §4.1.
2. **And that scenario is the one that exposes the real problem.** Checking the `.rgb` in itself:

```
CONTRATO   punto1 = no_aplica
  [p1 G4 informativo] el formato no tiene marcador (pixeles crudos sin cabecera):
                      el punto 1 NO APLICA a .rgb
```

**The verifier declared `1_firma: True`, `3_propiedades: True` and `4_pedido: True` about a file I had not read anything at all**, because the probe doesn't return *error* with a crude: return
`categoria: "desconocida"`, and the coverage just looked at if there was a mistake. **Fixed**: points 3 and 4 only count as covered if the probe has been classified.

> ### The answer, in a sentence
>
> **Unsigned formats are exactly those in which the contract is weaker, and not by chance: the same absence of header that prevents the point 1 prevents points 2 and 3, because the three feed on the same.** What remains in the category 3 is the **point 4** —order compared with the obtained, and only for what the order declares—the **point 5** —where the engine wrote—and
> **G6**. For the content it is necessary **fidelity**, that is the conclusion that
> `contrato-quinto-punto.md` §4.4 I'd already picked up another door.

**It's a find, not a drawback:** says where to spend the effort 90 formats without marking, investing in vocabulary does not buy anything; investing in **pass the geometry outside the file** (proposal `aristas-nominales.md` §9.3) and in **drift the depth of bytes ÷ pixels** buy everything.

---

## 8. Two faults of the own verifier, found when measuring

**None of them were on the job.**

### 8.1 `csv.Error` it's not subclass `ValueError` — **MEASURED, and the process was toppled**

By reexecuting the sample E1, the process died with:

```
File "bench/scripts/verificador.py", line 1280, in _datos
    filas = list(csv.reader(io.StringIO(texto, newline="")))
_csv.Error: field larger than field limit (131072)
```

He shoots it out **actual**: ImageMagick’s “TXT”, which is the list of pixels — the same as E1 §6 measured in **156 520 548 bytes from 91 324**—. `sondear_en_proceso` capture
`(OSError, struct.error, IndexError, ValueError)` and **`_csv.Error` he's not in that hierarchy**, so the exception ran out whole. **A verifier who dies is not a verifier that says "I don't know».** Corrected on both sites (`_datos` returns the error as a data; `sondear_en_proceso` capture
`csv.Error`).

### 8.2 The `.html` which was classified as CSV

`contrato-quinto-punto.md` §3.1 he let it down: *«the probe does not have HTML vocabulary, classifies it as CSV and shoots `[p3 D2 fallo] número de campos no constante`. It's a false positive that happens by chance C14.»* Closed: `xml`, `html`, `svg`, `postscript` and `rtf` now have their own signature and category `documento`, and **they don't go through the CSV analyzer**. The text family that is
tabular (`texto`, `im_texto`) go on `_datos`.

---

## 9. Implementation Cost

`bench/scripts/verificador.py` changes from **4 185 to 4 792 lines** (+607 net), and **remains without a single external dependence**.

| Block | Description |
|---|---|
| Table `FIRMAS` (14 → 116 and entrances `MARCAS_FTYP` (14 → 39) | the magic, all with their header back |
| `_firma_zip`, `_firma_cfb`, `_firma_texto`, `MARCAS_TEXTO` | the refinement of packaging and text |
| The four preached (PNM, PCX, MPEG-TS, MPEG audio/ADTS) | markers that are a set, not a constant |
| `EXT_A_FIRMAS` (26 → 338), `EXT_SIN_FIRMA` (112), `EXT_FAMILIA` (28) | **the part that decides if the point 1 shoot** |
| `punto1_estado()`, findings `G4`/`G5`/`G6`, honest coverage of `1_firma`/`3_propiedades`/`4_pedido` | the three answers instead of two |
| `csv.Error` in `_datos` and in `sondear_en_proceso` | §8.1 |

**What is repeated for the fourth time in this verifier:** the bulk is not the rule logic — the point 1 remains a comparison of sets—but **manufacture access to the data and, above all, know what to expect**. Here the face part was not the code: it was the **423 formats written twice or three times** that make each line of the table have a measurement behind.

---

## 10. What this report leaves **PENDING**

1. **The 86 undetermined destinations**: 79 that no engine of this machine writes and 7 where the sample describes the writer and not the format. Close them requires or the FATE corpus de FFmpeg (the same PENDING does not 1 of `aristas-nominales.md` §11) or a second writer by format.
2. ~~**The 12 of the remaining debt** (§3.2), each with his motive `pict` and
   `pcd`: I'd just read it beyond the byte 512 **only when the extension asks for it**.~~ **FIXED on 03/09/2026 per worker2 (ronda 6), about what he already measured F2 the 28/08:** the door *«only when the extension asks for it»* it's refuted with number — `bench/firmas-cierre.md` §2.3 I'm afraid that
   `open+read(2056)` compared with `open+read(512)` about the same 78 files da **64,75 and 77,9 μs per file**, the difference comes out **negative** (under the floor of the batch), and instead the door would cost him `firma_real` their invariant that the extension does not decide the answer. **It reads always** (`filex/verificador.py`, `_NCAB_LARGO = 2056`, the two of them with the constant
   driveable (`pict`, `pcd`) are **CERRADOS** from the 28/08 (`pruebas/test_firmas_cierre.py::MarcadoresMasAllaDel512`).
3. ~~**`.pcd` is classified today as `mpegaudio`** because of his 2 KB filler `0xFF` marry the symchronism of plot. It does not produce false positive —`.pcd` it is not on the table—but it is declared.~~
   **REFUTED on 22/08 by `bench/hito3-mudanza.md` §6.2, and the 28/08 by F2** — the old figure gets stubborn, it doesn't get erased (pitfall 44: an honest field next to a fake note is read as an honest answer). *«It does not produce false positive»* was **false**: a `png→pcd` of this ImageMagick (`rc=0`, 788 480 B `veredicto: FALLO`, because the firm `mpegaudio` he's not staying
   point 1 — **contaminates CATEGORY**, and the category sends the file to the audio probe, which finds `duración = None` and shoot `G4` with severity `fallo`. `.pcd` no longer is outside the table: it has its own marker in `FIRMAS_LARGAS` (byte 0x800, `PCD_IPI`) from the 28/08, and
   `filex/verificador.py` check it again 03/09/2026 about a real file (`bench/pcd-y-memoria.md` §1): `veredicto: ok_parcial`, without a single `fallo`.
4. **The TGA/CUR collision**: both start with `00 00 02 00`. There's no false positive because `.tga` it doesn't have a marker, but a TGA with extension `.cur` I'd come by. **CONFIRMATION IN IMPLEMENTATION 22/08** (`bench/hito3-mudanza.md` §6.3: a real TGA `magick`, delivered with extension `.cur`, I was just going to go
   `evaluado` with **zero findings** — indistinguishable of an authentic cursor) **and the 03/09/2026 per worker2 (ronda 6):** a valid CUR cannot declare 0 images (bytes 4-5), and
   `00 00 02 00 00 00` —just what he writes `magick` for a TGA without ID or color map—it is that impossible case. It is a form that the JBIG/ICO pair that already existed two lines above in `FIRMAS`. Now
   `firma_real` returns `desconocido` for that pattern and the point 1 shoot `G3 fallo` (`bench/pcd-y-memoria.md` §2, `pruebas/test_firmas_cierre.py::TGAEntregadoComoCUR`).
5. **G6 is calibrated over 22 single-motor cases.** Is `aviso` on purpose `fallo` requires measuring it over more engines and checking that it does not mark legitimate format conversions to equivalent format (`png` → `apng`, `mkv` → `mka`).
6. **The family level has not been taken to the verdict.** Today `G5` is `informativo` and the coverage counts the family check as a cover. A stricter reading would leave them in
   `ok_parcial`, like he argued `verificador-ghostscript.md` §2.4 for V5.
7. **Verification of census within container** just kept 64 bytes header by sample, so wide test of false positives (§6.2) covers **the 385 local destinations**, not the 162 repeating it inside would require the verifier there.
8. ~~**`_datos` read the entire file in memory.** With the TXT 156 ImageMagick MB that's 156 MB of RAM to count commas. It is out of commission and is pointed.~~ **THE ERA FALSE CIFRA — MEASURED el 22/08 by `bench/hito3-mudanza.md` §6.1, and the 03/09/2026 per worker2 (ronda 6).** Is not ×1: was **×21,3** in the normal branch (×7,0 in the degraded), and the culprit was not the `fh.read()`
   but it's not a problem `d["csv_filas"] = filas` — list of lists `str`, one by CAMPO, which was inside the probe 156 520 548 B of ImageMagick were **≈1,1 GB of peak**, no 156 MB.
   **Fixed:** no contract rule reads the rows themselves — only the four aggregates that already published `_datos` (`csv_n_filas`, `csv_n_campos_por_fila` for D2, `csv_cabecera`, `filas_datos` for D1)—, so now they're calculated on a single tour `csv.reader` without materializing the complete list. **ACTION back after settlement** (`bench/pcd-y-memoria.md` §3,
   `bench/salidas-pcd-y-memoria/datos_ram.json`): the low peak **×21,3 to ×6,2** on a CSV 32 MB (207 280 691 B of peak), reproducible to the MiB between cumshots (`csv.Error`, the one of ImageMagick's TXT doesn't change — it never materialized `filas`— and stays in ×7,0-7,5.

---

## 11. For those who consolidate — what changes in the master documents

**I haven't touched any masters** (he's got them D3 in parallel). This is what needs to be taken:

| Document | What do you say today | What to add | Source here |
|---|---|---|---|
| `ESTADO-Y-REPARTO.md` §3.C | **C14** open: «to override the vocabulary of signatures (today 24 names)» | **CLOSED.** 24 → 147 names, 26 → 338 extensions, and a third table 112 extensions **without marking**. Point 1 comes from the 12,4 % to the 54,2 % of the sample of the destinations E1, with **0 false positives on 53** | §4, §5, §6.1 |
| `aristas-nominales.md` §9.5 | «the signature verification only covers the 12 % of destinations... if FileX declares 500 output formats must be able to verify 500 signatures — or declare less» | **To kill with the measure: cannot be verified 500 signatures because there are no 500 signatures.** De 381 formats with veredicto, **90 (23,6 %) they don't have a marker**. The correct sentence is *«or checks out those who exist and declares "does not apply" in which it does not, or declares less»* | §3 |
| `aristas-nominales.md` §11.3 | «enlargement of the vocabulary can only go up 50,5 %, never lower it» | **It's still true and now it's numbered, but it doesn't come where it was expected.** By signature the point 1 new shot `fallo` in **0** of the 598 (the old, in 1, and that detection is lost because it is more honest **G6: 19 edges, 17 of them E1 counted as REAL** | §5.2, §5.4 |
| `HUECOS.md` §1 (documented failures) | the failure 1 is «a PNG delivered with extension `.avif`» | **Reproduced with a frontline motor and 22 destinations at once:** `magick x.png y.group4` return rc=0 and deliver a PNG. **Neither the old vocabulary nor the new one catches him by signature**; he catches him G6 | §7.1 |
| `PLAN-ORQUESTADOR.md` §5 (design rules) | «Verify the output always. Real firm, flows, declared properties, ordered compared with obtained, and that did not write out» | **Add the measured tape: the point 1 does not apply to 23,6 % of the formats, and there do not apply the points 2 and 3, 'Cause the three of them feed on the header.** For category 3 there's a point left 4, point 5 and G6 | §7.2 |
| `PLAN-ORQUESTADOR.md` §4.2 | the contract declares the point 1 | **Coverage has to be honest: `1_firma` I was worth it `True` in the 100 % of files evaluating the 12 %.** Now there are four states: `evaluado` / `familia` / `no_aplica` / `sin_vocabulario` | §2.1 |
| `analysis/00-matriz-formatos.md` | «896 input formats, 503 output» | **Re-extraction with the same pair of E1 gives 895 and 502.** The difference of one in each column has not been located and declared | §1 |
| `contrato-quinto-punto.md` §3.1 | «the probe classifies a `.html` like CSV: material for C14» | **Closed.** `xml`, `html`, `svg`, `postscript` and `rtf` have their own signature and category | §8.2 |
| `verificador-ghostscript.md` §5.9 / methodology | — | **New failure of the verifier: `csv.Error` it's not subclass `ValueError` and tore the process on the TXT 156 MB of ImageMagick. Corrected** | §8.1 |
| Methodology (all) | two noise witnesses | **A third sessage of measurement, and not of noise: the one of the SEED.** With two markdown seeds that start with a title, 42 Pandoc formats seemed to have a marker; with a third one that starts with prose, none has it | §2.3 |

---

## 12. Raw data index

In `bench/salidas-firmas/`, with its `MANIFIESTO.md`: **~2 MB, all text**, 17 instruments, 15 `.json` of results and 13 logs, with the exact order that each reproduces. Nothing binary versioned: the 423 written formats, the 598 edges refurbished and seeds live in a disposable directory (`F1_TMP`) and they get wiped out when they're finished.

**Methodology.** Medium, never medium; n=9 at all unit cost. Heating before each tan.
**Two noise witnesses** —CPU monohile for drift, process release for level—, with
**cap 20 s in the second**, threshold 20 % the cost-shots came out `SUCIA` level ×1,20–1,31, which is the structural of this machine with the active remote session and two more agents working. **The GPU has not been used and its lock has not been asked `corpus/`, `repos/`,
`bench/salidas-referencia/referencia.json`, `bench/salidas-aristas/` (only reading), no shared harness, no system environment variable, no master document. The root of the repository was clean.**
