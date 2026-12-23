# Enlarged format matrix — transmute, SnapOtter and gotenberg versus ConvertX

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-matriz-formatos-ampliada.md)

Continuation of `00-matriz-formatos.md`. All figures come out of the source code, not the READMEs. Method by motor:

| Repository | What stopped |
|---|---|
| transmute | Python AST on `backend/converters/*.py`: class attributes `supported_input_formats` / `supported_output_formats` of the 22 classes that inherit from `ConverterInterface`, solving references (`video_formats \| audio_formats`, `set(_map.keys())`, `_ALL_FORMATS`). Zero irresolvable cases. |
| SnapOtter | `apps/api/src/lib/file-validation.ts` (`SUPPORTED_INPUT_FORMATS`, `RAW_EXTENSIONS`), `packages/image-engine/src/utils/mime.ts` (`EXT_TO_MIME`), `packages/shared/src/modality.ts` (entry lists per modality), enums `z.enum([...])` of the 30 tool routes declaring output format, and `packages/shared/src/conversion-presets.ts`. |
| gotenberg | `pkg/modules/libreoffice/api/api.go` (`func (a *Api) Extensions()`), paths `Path: "/forms/..."` of each module and its `MandatoryPaths`, and implementations `Convert` of each PDF engine. |
| ConvertX | Self-extraction `properties.from` / `properties.to` to cross concrete sets (see caveat at the end)). |

Comparisons are made **after normalizing aliases** with the table `core/media_types.py` of transmute (`jpg→jpeg`, `tif→tiff`, `htm→html`, `yml→yaml`, `latex→tex`, `ps→eps`, `mpg→mpeg`, `j2k/j2c/jpc/jpx/jpf→jp2`, `tgz→tar.gz`…). Without normalizing, differences are inflated with exclusive false.

---

## 1. Engine coverage

### transmute — 22 class conversions

| Converter | Class | Inputs | Outputs | Exclusive inputs within transmute |
|---|---|---:|---:|---:|
| ffmpeg | `FFmpegConverter` | 34 | 30 | 29 |
| pillow | `PillowConverter` | 37 | 31 | 12 |
| pymupdf | `PyMuPDFConverter` | 26 | 22 | 0 |
| pandas | `PandasConverter` | 23 | 17 | 22 |
| pypandoc | `PyPandocConverter` | 16 | 17 | 13 |
| calibre | `CalibreConverter` | 13 | 9 | 5 |
| inkscape | `VectorConverter` | 10 | 8 | 7 |
| cbz | `CBZConverter` | 9 | 2 | 0 |
| libreoffice | `LibreOfficeConverter` | 9 | 8 | 9 |
| archive | `ArchiveConverter` | 8 | 7 | 5 |
| mesh_render | `MeshRenderConverter` | 6 | 3 | 0 |
| ocrmypdf | `OCRmyPDFConverter` | 6 | 1 | 0 |
| pdf2docx | `PDF2DOCXConverter` | 6 | 1 | 0 |
| pysubs2 | `PySubs2Converter` | 6 | 6 | 6 |
| rename | `RenameConverter` | 6 | 6 | 0 |
| trimesh | `TrimeshConverter` | 6 | 5 | 0 |
| plumbing | `FonttoolsConverter` | 4 | 4 | 4 |
| email | `EmailConverter` | 2 | 10 | 2 |
| drawio | `DrawioConverter` | 1 | 4 | 1 |
| ezdxf | `EzdxfConverter` | 1 | 3 | 1 |
| pkcs7 | `PKCS7Converter` | 1 | 0 | 1 |
| tgs | `TGSConverter` | 1 | 5 | 1 |

**Total transmute: 164 unique input formats, 131 output, 166 different formats in total.**

Two details of the transmute data model that ConvertX does not have:
- Treats PDF profiles as first-class formats: `pdf/a`, `pdf/e`, `pdf/ua`, `pdf/vt`, `pdf/x` are independent inputs (and `pdf/a` also output, produced by `ocrmypdf`). ConvertX knows only `pdf`.
- `PKCS7Converter` declares `supported_output_formats = set()` on purpose: the output format of a `.p7m` is discovered when the signature unfolds. It is the only converter with dynamic output and breaks any static matrix.

### SnapOtter

README announces by package, but **`media-engine` and `doc-engine` do not declare any table of formats**: are thin FFmpeg / LibreOffice / Pandoc / Ghostscript / qpdf / pdfcpu. `media-engine/src/encoders.ts` just map 7 objectives of codec (`h264, hevc, av1, vp9, aac, opus, mp3`); `doc-engine/src/libreoffice.ts` pass the string `--convert-to` the real formats live in the Zod enums `apps/api/src/routes/tools/*.ts` and in `packages/shared/src/modality.ts`.

| Sub-system | Inputs | Outputs | Where it is declared |
|---|---:|---:|---|
| Image (gate of the API) | 27 identifiers, one of them `raw` = 23 RAW extensions → **49 families** | **17** | `file-validation.ts` / `routes/tools/convert.ts` |
| Image (sizes sheet, with aliases) | 65 | — | `image-engine/src/utils/mime.ts` |
| Video | 15 | 5 (`mp4 mov webm avi mkv`) | `modality.ts` / `convert-video.ts` |
| Audio | 11 | 5 (`mp3 wav ogg flac m4a`) | `modality.ts` / `convert-audio.ts` |
| Subtitles | 3 (`srt vtt ass`) | 2 (`srt vtt`) | `modality.ts` / `auto-subtitles.ts` |
| Document | 15 | `docx odt rtf txt` + `pptx odp` + `xlsx ods csv` + `pdf html md` | `modality.ts` / `convert-*.ts`, `epub-convert.ts` |
| Files | 6 (`csv json xml yaml yml zip`) | — | `modality.ts` |

**Totals SnapOtter: 106 input formats, 46 output** (with different extensions after normalizing aliases). The catalogue of pairs named (`CONVERSION_PRESETS`) are **83 conversions** concrete: 22 source formats, 19 to the United Nations.

### gotenberg

| Module | Inputs | Outputs | Note |
|---|---:|---|---|
| libreoffice | **132 extensions** (`Api.Extensions()`) | PDF | Single Real Format Conversion Route |
| chromium | HTML + `.md` + URL | PDF, and captures `png` / `jpeg` / `webp` | 6 paths |
| pdfengines | only `.pdf` (15 routes, all `MandatoryPaths([]string{".pdf"})`) | PDF | merge, split, flatten, optimize, convert, metadata, bookmarks, encrypt, embed, watermark, stamp, rotate, factur-x |
| pdfcpu / qpdf / pdftk / exiftool | only `.pdf` | PDF | Handling, not formatting conversion |

**Totals gotenberg: 130 input formats (normalized), 4 output (`pdf`, `png`, `jpeg`, `webp`).** It is not a universal converter: it is an funnel to PDF with 132 mouths.

---

## 2. What Covers Transmute and ConvertX NO

**57 input and input formats 37 output.** Groups:

| Category | Inputs missing in ConvertX | Outputs missing in ConvertX |
|---|---|---|
| Calculation sheets | `xls`, `xlsx`, `ods` | `xlsx`, `ods` |
| Presentations | `ppt`, `odp`, `pot`, `potx`, `pps`, `ppsx`, `pptm` | `ppt`, `odp` |
| Tabulars/scientists | `parquet`, `feather`, `orc`, `sqlite`, `dta`, `sav`, `xpt`, `fwf`, `jsonl` | `parquet`, `feather`, `orc`, `sqlite`, `jsonl` |
| Configuration | `ini`, `env`, `toon` | `ini`, `env`, `toon` |
| Type-file sources | `woff`, `woff2` | `ttf`, `otf`, `woff`, `woff2` |
| Compressed files | `7z`, `rar`, `tar`, `tar.gz`, `tar.bz2`, `tar.xz`, `tar.zst` | the same + `zip` |
| Comic | — | `cbz`, `cbr`, `cb7` |
| Ebook | `azw3`, `kepub` | `kepub` |
| PDF profiles | `pdf/a`, `pdf/e`, `pdf/ua`, `pdf/vt`, `pdf/x` | `pdf/a` |
| Mail | `eml` | — |
| Niches loose | `p7m`, `tgs`, `drawio`, `key`, `vsdx`, `cdr`, `cdt`, `adoc`, `mpl` | `mka`, `off` |
| Image (Pillow) | `blp`, `dib`, `icns`, `flc`, `fli`, `oga` | `blp`, `dib`, `icns`, `mpo`, `msp` |

### The most uncomfortable finding: ConvertX does not have spreadsheets

Crossing adapter:

- **`xlsx`, `xls`, `ods`: zero ConvertX adapters declare them, neither entry nor output.** Your adapter `libreoffice.ts` only records the family of text processor (`doc`, `docx`, `odt`, `rtf`, `wpd`…) although the LibreOffice binary that invokes does convert spreadsheets. It is a limitation of the table, not of the engine.
- `ppt` and `odp`: neither are they. `pptx` appears only as input `markitdown` and output `pandoc`.
- `zip` appears only as input `vips` (for Pyramids DZI); `7z`, `rar`, `tar` there are no.
- `cbz`, `cbr`, `cb7`: only inputs `calibre`, never outputs.
- `ttf` / `otf` are only ImageMagick/GraphicsMagick entries (for example) *render* text, not to convert the source; never outputs. `woff` / `woff2` there are no.
- `eml` it's just output `msgconvert`; you can't read a `.eml`.
- `parquet`, `feather`, `orc`, `sqlite`, `dta`, `sav`, `xpt`, `fwf`, `jsonl`, `ini`, `env`, `toon`, `p7m`, `tgs`, `drawio`, `kepub`: non-existent.

---

## 3. What Covers ConvertX and transmute NO

**778 inputs 397 outputs.** No surprise in the cast: it's almost everything `ffmpeg`, `imagemagick`, `graphicsmagick`, `assimp` and `vips`. The 34 FFmpeg formats declaring transmute are a subset cured and verified by hand (with `_decode_only_formats` for `fli`, `flc`, `oma`, `aa3` and comments explaining why they are excluded `ogg` and `amr`) compared with the 473 that declares ConvertX flying the complete binary table.

That is the difference in philosophy and it is appropriate to be clear before merging matrices:

- ConvertX declares **what the binary says supports**. Maximum nominal coverage, unverified reliability by pair.
- transmute declares **what they have proven to work**, with commented exclusions. 164 inputs, but each one with intent.

When building the FileX matrix, import the 893 convertX cost-free by arista replicates your problem: declared pairs that fail in execution.

---

## 4. What Covers SnapOtter and ConvertX NO

**Only 13 inputs 4 outputs**, and of those, only **5 inputs 0 outputs** it doesn't cover them either:

- New inputs compared with ConvertX: `fit`, `gpr`, `m2ts`, `md`, `mts`, `odp`, `ods`, `ogv`, `ppt`, `ptx`, `ts`, `xls`, `xlsx`
- Inputs that do not cover either ConvertX or transmute: **`fit`** (alias FITS), **`gpr`** (GoPro RAW), **`m2ts`** and **`mts`** (AVCHD), **`ptx`** (Pentax RAW)
- New Outputs compared with ConvertX: `odp`, `ods`, `xlsx`, `zip` — all already present in transmute
- New Outputs compared with ConvertX + transmute: **none**

### SnapOtter README compared with your code

> "Supports 55+ input formats (including 23 camera RAW formats) and 17 output formats"

| Claim | Verdict | Evidence |
|---|---|---|
| 23 RAW camera formats | ✅ **Exact** | `RAW_EXTENSIONS` in `apps/api/src/lib/file-validation.ts` she's got exactly 23 inputs: `dng cr2 cr3 nef nrw arw orf rw2 raf pef 3fr iiq srw x3f rwl gpr fff mrw mef kdc dcr erf ptx` |
| 17 output formats | ✅ **Exactly, but not in the engine** | The `z.enum` of `apps/api/src/routes/tools/convert.ts` has 17. But the guy `OutputFormat` of `packages/image-engine/src/types.ts` he only declares **13**; the 4 remaining (`psd`, `ppm`, `eps`, `tga`) adds the API layer with external CLI encoders (`format-encoders.ts` + ImageMagick). The package `image-engine` by itself he doesn't 17. |
| 55+ input formats | ⚠️ **Depends on what counts** | The *gate* real that decides if a file is accepted (`SUPPORTED_INPUT_FORMATS`) has **27 identifiers**, one of which (`raw`) groupings 23 RAW extensions → **49 format families**. The extension table `EXT_TO_MIME` has **65 keys**, but includes aliases of the same format (`jpg`/`jpeg`, `tif`/`tiff`, `j2k`/`j2c`/`jpc`/`jpf`/`jpx`, `fit`/`fts`/`fits`, `epsf`/`eps`, `svgz`/`svg`). "55+" is defendable by counting extensions, not counting different formats: there are 49. |

Minor detail: `packages/image-engine/src/formats/detect.ts` detects `cin` (Cineon) as its own format, but the validation of the API maps the same magic signature to `dpx`, so `cin` never appears as format accepted by his name.

**FileX Consequences: SnapOtter Provides ~0 new coverage.** Yours 23 RAW are 21 that ConvertX already declares via FFmpeg/ImageMagick, more `gpr` and `ptx`. What it does—and it doesn't look in a format matrix—is the *architecture*: RAW/PSD/EXR/HDR decoding to external CLI with pixel and `AbortSignal`, and healed of SVG against SSRF. That’s what you have to look at from SnapOtter, not your matrix.

---

## 5. What brings dripenberg

**69 convertX has no, 55 that has none of the other three.** The entire block is inherited oysmatic formats that the LibreOffice import filter accepts and that the ConvertX table omitted:

`123` `bib` `cgm` `cmx` `dbf` `fodg` `fodp` `fods` `fopd` `ltx` `met` `mml` `numbers` `odd` `odg` `odm` `otg` `oth` `otp` `ots` `potm` `ppsm` `pub` `pxl` `sda` `sdc` `sdd` `sgl` `slk` `smf` `stc` `std` `svm` `sxc` `sxd` `sxg` `sxi` `sxm` `uof` `uop` `uos` `uot` `vdx` `vor` `vsd` `vsdm` `wb2` `wk1` `wks` `xlsb` `xlsm` `xlt` `xltm` `xltx` `xlw`

I mean, StarOffice (`sd*`, `s[tx]*`), Lotus (`123`, `wk1`, `wks`), MS Works/Publisher (`wps`, `pub`), Visio (`vsd`, `vdx`, `vsdm`), Apple iWork (`numbers`, `pages`, `key`), Chinese UOF (`uof`, `uop`, `uos`, `uot`), openDocument templates (`ot*`), excel templates (`xlt*`) and OpenDocument Flat XML (`fod*`).

**If you want to expand the LibreOffice matrix, the dropenberg list is the correct source: 132 front of the extensions 41 convertX.**

### README/dripper counters compared with your code

`pkg/gotenberg/pdfengine.go` declares **8 PDF/A profiles** as public constants: `PDF/A-1a`, `PDF/A-1b`, `PDF/A-2a`, `PDF/A-2b`, `PDF/A-2u`, `PDF/A-3a`, `PDF/A-3b`, `PDF/A-3u`, more `PdfUa`.

But **only 4 are producible**. The only engine whose `Convert` no return error is `LibreOfficePdfEngine`, and its implementation (`libreoffice/api/libreoffice.go:405-415`) just map three cases:

```go
case gotenberg.PdfA1b: args = append(args, "--export", "SelectPdfVersion=1", ...)
case gotenberg.PdfA2b: args = append(args, "--export", "SelectPdfVersion=2", ...)
case gotenberg.PdfA3b: args = append(args, "--export", "SelectPdfVersion=3", ...)
```

more `PdfUa` separately. `pdfcpu`, `qpdf`, `pdftk` and `exiftool` have the four of them the same comment: `// Convert is not available in this implementation.` **Profiles `-1a`, `-2a`, `-2u`, `-3a`, `-3u` are declared in the API and unreachable**; they ask for a `ErrPdfFormatNotSupported`.

Two more details of the same function `Extensions()`:
- He's wearing a `// FIXME: don't care, take all on the route level?` above: the list is hand copied from LibreOffice filters and its own authors do not trust it.
- Contains `.fopd` **and** `.fodp`. `.fodp` openDocument Presentation Flat XML; `.fopd` is not a format: it is a mistake that has been on the list for years.

---

## 6. Updated account of unique formats

| Set | Inputs | Outputs | Different formats (entry ¢ output) |
|---|---:|---:|---:|
| ConvertX only | 885 | 491 | 1 011 |
| + transmute | 942 | 528 | 1 057 |
| + SnapOtter | 947 | 528 | 1 062 |
| + gotenberg | **1 002** | **528** | **1 118** |

Marginal input of each source on the previous ones, in input formats:

| Source | New inputs | New outflows |
|---|---:|---:|
| ConvertX (base) | 885 | 491 |
| transmute | +57 | +37 |
| SnapOtter | +5 | +0 |
| gotenberg | +55 | +0 |

Inputs **exclusive** of each source (that none of the other three states):

| Source | Exclusive |
|---|---:|
| ConvertX | 715 |
| gotenberg | 55 |
| transmute | 41 |
| SnapOtter | 5 |

### At the level of pairs (origin → destination), a step

| Source | Different pairs |
|---|---:|
| ConvertX | 152 584 |
| transmute | 3 370 |
| Transmute pairs that ConvertX doesn't have | **1 445** |
| ConvertX + transmute | 154 029 |

transmute adds a **+0,95 %** the number is tiny and **is exactly the argument of the previous report**: the coverage is not gained by adding adapters, it is earned by chaining. What transmute brings is not volume, it is *new categories* — and a new category is worth more in the graph than 40 000 pairs more of FFmpeg, because it opens a node that before it didn't exist.

*(The 3 370 transmute pairs are a top-to-face: `PyMuPDFConverter.can_convert()` restricts output image inputs `pdf` only, and `RenameConverter` only allows 6 pairs of your `_RENAME_MAP`. The rest of the converters make simple proof of belonging, so the Cartesian product is good approximation for 20 of the 22.)*

---

## 7. The niches that only covers transmute

Four categories where transmute is the **unique** of the four sources with real support, with the specific formats.

### 7.1 Type-file sources — `fonttools_convert.py`

`FonttoolsConverter`, on `fontTools.ttLib` with `Cu2QuPen` / `Qu2CuPen`.

- **Inputs (4):** `ttf`, `otf`, `woff`, `woff2`
- **Outputs (4):** `ttf`, `otf`, `woff`, `woff2`
- Full two-way matrix: 12 pairs. Three different types of operation according to the pair: re-involtory without touching contours (TTF/OTF ↔ WOFF/WOFF2), conversion of quadratic contours ↔ cubicles (TTF ↔ OTF) and re-compression (WOFF) ↔ WOFF2).
- **ConvertX:** `ttf` and `otf` exist only as *inputs* ImageMagick/GraphicsMagick, and to render a sample of text to image, not to convert the source. `woff` and `woff2` do not appear in any adapter. **Real Coverage of ConvertX: Zero.**
- It is a whole category with obvious web demand (subsetting and conversion to WOFF2 is a routine task of frontend) and with pure dependence of Python, without external binary.

### 7.2 Subtitles — `pysubs2_convert.py`

`PySubs2Converter`, on `pysubs2`.

- **Inputs (6) = Outputs (6):** `ass`, `ssa`, `srt`, `sub` (MicroDVD), `mpl` (MPL2), `vtt`
- Full two-way matrix: 30 pairs.
- Handle the real problem of format: MicroDVD works in frames, not in time, so it needs FPS. There is a `_default_microdvd_fps = 24` and capture of `UnknownFPSError`. That nuance does not fit in a format matrix and it is just what to model as an option for edge.
- **ConvertX:** `srt`, `vtt`, `ass`, `ssa`, `sub` exist within the table of FFmpeg (entry and output), and `microdvd`, `sami`, `smi`, `lrc` as inputs; `ttml` as a way out *can* make srt↔vtt, but as a side effect of FFmpeg, without FPS control or ASS styles. `mpl` (MPL2) it's not ConvertX.
- The value of transmute here is not the coverage of formats but the **specialized motor**: pysubs2 preserves styles and times so that FFmpeg does not.

### 7.3 Tabulars and data — `pandas_convert.py`

`PandasConverter`. It is the second largest transmute converter by number of exclusives (22 of its 23 inputs are not covered by any other transmute converter).

- **Inputs (23):** `csv`, `tsv`, `fwf`, `json`, `jsonl`, `xml`, `yaml`, `toml`, `ini`, `env`, `toon`, `html`, `xls`, `xlsx`, `ods`, `parquet`, `feather`, `orc`, `sqlite`, `dta` (Stata), `sav` (SPSS), `xpt` (SAS), `vcf`
- **Outputs (17):** `csv`, `tsv`, `json`, `jsonl`, `xml`, `yaml`, `toml`, `ini`, `env`, `toon`, `html`, `xlsx`, `ods`, `parquet`, `feather`, `orc`, `sqlite`
- **ConvertX:** adapter `dasel` covers `yaml`/`toml`/`json`/`xml`/`csv` (5 inputs, 4 and is already in. **No spinner (`parquet`, `feather`, `orc`), no databases (`sqlite`), no statistics (`dta`, `sav`, `xpt`), no spreadsheet (`xls`, `xlsx`, `ods`), no configuration (`ini`, `env`), nothing `jsonl` nor `fwf`.**
- The six exclusive formats that most justify integrating it: `parquet` and `feather` (interoperability with the data world), `sqlite` (a table is a data file like any other), and `dta`/`sav`/`xpt` (Stata, SPSS and SAS — the owner statistical software trio whose users do not have a free way to export).
- Asymmetry to document: `dta`, `sav`, `xpt`, `fwf`, `xls` and `vcf` are **just reading**. You can read a `.sav` SPSS and take it out to Parquet, not the other way around.

### 7.4 Mail — `email_convert.py`

`EmailConverter`. The converter with the most pronounced in/output asymmetry of the entire ecosystem (2 → 10).

- **Inputs (2):** `eml`, `msg`
- **Outputs (10):** `pdf`, `docx`, `odt`, `rtf`, `html`, `md`, `rst`, `epub`, `json`, `txt`
- **ConvertX:** adapter `msgconvert` does exactly **a** conversion: `msg` → `eml`. You can't read a `.eml`, and can't get an email out of any readable format.
- It is the case of more obvious file/legal use (exporting a PDF or structured JSON tray) and ConvertX does not cover it at all.

### 7.5 And tip, four niches more than just transmute

| Converter | Coverage | Commentary |
|---|---|---|
| `archive_convert.py` + `rename_converter.py` | `7z`, `rar`, `tar`, `tar.gz`, `tar.bz2`, `tar.xz`, `tar.zst`, `zip` ↔ and `zip↔cbz`, `rar↔cbr`, `7z↔cb7` | ConvertX doesn't have files. `RenameConverter` is elegant: it recognizes that cbz *is* a zip and conversion is to change the extension, cost zero |
| `pkcs7_convert.py` | `p7m` → format discovered in execution time | PKCS digital signature#7. Unique converter with non-declarable output |
| `ezdxf_convert.py` | `dxf` → `pdf`, `png`, `svg` | ConvertX only has `dxf` as a assimp input (Golden 3D), which is a different reading of the format |
| `drawio_convert.py` / `tgs_convert.py` | `drawio` → `png`/`svg`/`pdf`/`jpeg`; `tgs` → `json`/`gif`/`webp`/`apng`/`mp4` | Telegram stickers and diagrams. Non-existent in the other three sources |

---

## 8. Savings

1. **The re-extraction of ConvertX doesn't fit 100 % with the previous report.** Here they go 896 inputs / 503 outputs (without normalizing aliases) compared with the 893 / 496 documented. **The difference is entirely in the adapter `pandoc`** (43/65 right here compared with 40/58 before); the rest of the 19 adapters match exactly. They are Pandoc dialects with composite name (`markdown_mmd`, `markdown_phpextra`, `markdown_strict`, `commonmark_x`, `asciidoc_legacy`, `jats_archiving`, `jats_articleauthoring`, `jats_publishing`, `pandoc native`) counted differently. It does not change any conclusion, but it is appropriate to fix a single canon extraction before building the graph.

2. **The figures of dripenberg and ConvertX are statements, not checks.** The 132 of dripenberg come with a `FIXME` of their own authors and contain at least one mistake (`.fopd`). The 473 FFmpeg on ConvertX are the dumping of the binary table.

3. **SnapOtter pairs cannot be reduced to a matrix.** Its architecture is "a tool = a route", not "a motor = a board" 83 `CONVERSION_PRESETS` are a SEO/UI catalog, not the actual system capacity: the route `/convert` accepts any of the 49 input formats to any of the 17 output (833 pairs) although only 27 be appointed as presets.

4. **Nothing has been executed.** No containers, no binaries, no GPU. Everything is static parseo on cloned repositories, which have not been modified.
