# Comparison with SnapOtter and ConvertX

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/competidores.md)

**Date:** 2026-08-19. **Status:** closed. **96 actual conversion invocations** (38 matrix cases + 1 reinvent + 57 past cronometa, all executed
**of one in one** against the container already lifted.

This document closes the remaining criteria of the plan: it was known so far that SnapOtter and ConvertX *answered*, and what SnapOtter did *according to your code*, but **none of them had turned a single file**. Here they are converted to the corpus, they are kept all the outputs and one to one checks.

Outputs: `D:\Work\research\FileX\bench\salidas-competidores\` (`snapotter\`, `convertx\`,
`gotenberg\`) — 45 files and 47 MB SnapOtter, 42 and 82 MB of ConvertX, 4 and 40 KB of Gotenberg. 128 MB in total. They are preserved **all** outputs of the matrix; of the chronomete repetitions only the duplicate PNGs of the 31 and 70 MB of pathological TIFF.

---

## 0. Warning that conditions the entire reading

Docker's VM has **2 vCPU and 1,86 GiB de RAM** (`docker info` → `NCPU=2`,
`MemTotal=1996603392`), compared with the 12 cores and 32 GB of the host. It is a deliberate decision of the user in his `.wslconfig` and **it's not touched**.

Consequences, which must accompany any quote from this report:

1. **The times of §7 only serve to compare SnapOtter against ConvertX to each other.** Both run in the same strangled VM and suffer identical restriction, so comparison *relative* it's legitimate. Compare them to the native times of
   `bench/results.md` **it's not**: are magnitudes of different worlds.
2. **The five containers share those 1,86 GiB.** Any absolute number is inflated by memory containment and by 2 vCPU distributed between PostgreSQL, Redis, SnapOtter, ConvertX and Gotenberg.
3. **Everything was strictly implemented in series.** With 2 vCPU, launch two conversions at the same time would have falseed both. There is not a single concurrent measurement in this report.

Relevant result of the point 2: **there was no OOM.** It was watched
`OOMKilled`/`RestartCount` of both containers before and after each heavy case (TIFF of 72 MB, PDF scanned 8,5 MB, MKV 4 MB, 1080p video 16 MB) and always stayed in `OOMKilled=false Restarts=0 running`. The limit of 1,86 GiB **it didn't become the limiting factor** with this corpus; yes, the time of CPU.

---

## 1. Executive summary

| | SnapOtter | ConvertX |
|---|---|---|
| Cases of the matrix attempted | 19 | 19 |
| Successes | **18** | 15 |
| Failures | 1 | 4 |
| Failures *silent* (HTTP success, unfeasible file) | 0 | **1** |
| Silenced quality degradation | **1** (16→8 bits) | 2 (Fixed DPI, fixed bitrate) |

The three findings that matter most to FileX:

1. **ConvertX can declare "Done" and deliver a file that is not the requested format.**
   `png → avif` with ImageMagick returns state *Done* and a file `.avif` that is a
   **PNG** (`89 50 4E 47`). The real error (`no encode delegate for this image format 'AVIF'`) only appears as *warning* in the container log and never reaches the user. It is exactly the case "HTTP 200 with corrupted file = default" of the order.
2. **The two engines silently discard the second audio track.** The MKV of 2 tracks come out with 1 in both, without notice. It is a shared fault and a direct opportunity for FileX.
3. **SnapOtter clap the pathological CSV and ConvertX can't even try**: your data converter (`dasel`) is broken in the published image.

---

## 2. How each engine is invoked (IPR discovery))

This section is the reusable deliveryble: if FileX ever uses these engines as a reference or as a back-end, this is what you need.

### 2.1 SnapOtter v2.2.0 — Documented EST, one POST per conversion

**First-startup block (imprescindible).** The account `admin`/`admin` born with
`mustChangePassword: true` and **all** the API returns `403 {"error":"Password change required","code":"MUST_CHANGE_PASSWORD"}` until the change is completed. It is not optional:
without this step you can not convert anything by API.

```
POST /api/auth/login             {"username":"admin","password":"admin"}  -> {"token": "..."}
POST /api/auth/change-password   {"currentPassword":"...","newPassword":"..."}  -> {"ok":true}
POST /api/auth/login             (de nuevo: el cambio invalida las demás sesiones y las API keys)
```

> In this test bank the password of `admin` changed to `<CONTRASENA-REDACTADA>` (local research container, is not a real secret). Without that change, `bench/docker.md` I would not have been able to go beyond checking that the service responds — which is right where it stayed.

**No step of the way up.** A single multipart POST carries the file and the settings:

```bash
TOKEN=...   # de /api/auth/login
curl -X POST http://localhost:1349/api/v1/tools/<seccion>/<toolId> \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@entrada.png" \
  -F 'settings={"format":"webp","quality":85}'
```

- `<seccion>` ∈ `image | video | audio | pdf | files`. Careful: the spreadsheets fall
  in **`files`**, not in `pdf`.
- `settings` is a JSON in a text field (max. 65 536 B). The file field name is not validated.
- Authentication: `Authorization: Bearer <token>`; serves as an API key (`POST /api/v1/api-keys` → `si_<96 hex>`).

**Hybrid, synchronous or asynchronous response according to the tool:**

- Quick tools → **200** with
  `{"jobId":..., "downloadUrl":"/api/v1/download/<jobId>/<fichero>", "originalSize":..., "processedSize":...}`
- Long tools (`convert-video`, `video-to-gif`, `excel-to-pdf`,
  `convert-spreadsheet`) → **always 202** `{"jobId":...,"async":true}`.
  The quicks that pass the window also fall here `SYNC_WAIT_MS` (8 s).

**Tracking is SSE, there is no endpoint of state probing:**

```bash
curl -N http://localhost:1349/api/v1/jobs/<jobId>/progress
# data: {"phase": "processing", "percent":42,...}
# data: {"phase": "complete", "percent":100,"result":{"downloadUrl":"/api/v1/download/..."}}
```

The flow is self-stained `phase: complete|failed`; the final frame brings `downloadUrl`, that is the only way to know the name of the output file in the asynchronous works.
Late a `{"type":"heartbeat"}` each 20 s, so the client needs a *read timeout* > 30 s.

**Download:** `GET /api/v1/download/<jobId>/<fichero>` — **public**, without authentication header: the UUID of the job acts *capability token*.

**Discovery of the catalogue:** there is no endpoint that lists all the tools.
What's in it is `GET /api/v1/tools/popular`, `GET /api/v1/pipeline/tools` (incomplete: omits own routes as `pdf-to-image` and `image-to-pdf`) and, the only reliable,
`GET /api/v1/openapi.yaml` more `/llms.txt` and `/llms-full.txt`.

Identifiers used in this test:

| Operation | Path |
|---|---|
| image → image | `/api/v1/tools/image/convert` `{"format":"webp\|avif\|png...","quality":1-100}` |
| image → PDF | `/api/v1/tools/image/image-to-pdf` `{"pageSize":"A4","orientation":...,"margin":...}` |
| PDF → image | `/api/v1/tools/pdf/pdf-to-image` `{"format":"png","dpi":36-2400,"pages":"all"}` |
| spreadsheet → PDF | `/api/v1/tools/files/excel-to-pdf` `{}` (accepts xlsx/xls/ods/csv) |
| video → video | `/api/v1/tools/video/convert-video` `{"format":"mp4\|webm\|...","quality":"high\|balanced\|small"}` |
| video → GIF | `/api/v1/tools/video/video-to-gif` `{"fps":1-30,"width":64-1280,"startS":...,"durationS":...}` |
| audio extract | `/api/v1/tools/video/extract-audio` `{"format":"mp3\|wav\|m4a\|ogg"}` |
| audio → audio | `/api/v1/tools/audio/convert-audio` `{"format":...,"bitrateKbps":32-320,"sampleRate":...}` |
| CSV ↔ JSON | `/api/v1/tools/files/csv-json` `{"pretty":true}` (address inferred by the extension) |

Relevant limits: `MAX_UPLOAD_SIZE_MB=100` by file (→ **413**), `SYNC_WAIT_MS=8000`,
`JOB_TIMEOUT_FAST_S=120`, `JOB_TIMEOUT_LONG_S=7200`, `LIBREOFFICE_TIMEOUT_S=120`,
`FILE_MAX_AGE_HOURS=72` (the outputs expire).

**Pitfall found in the code**, undocumented: in the *presets* of the group `registry` the adjustment scheme is narrowed to `z.object({})` except for a few exceptions, that is, call `/video/mp4-to-gif` with `{"fps":24,"width":800}` **discards those parameters in silence** and apply the default values. You have to call the base tool (`video-to-gif`) for the adjustments to take effect. This is a silent degradation
quality camouflaged comfort — just what FileX should avoid.

### 2.2 ConvertX v0.18.0 — no API, there is a web form

ConvertX **does not expose API REST**: is an Elysia/Bun application with routes designed for a browser. It is driven with multipart + cookies, in four steps and keeping the session:

```
GET  /                         -> fija cookies `auth` (JWT) y `jobId`; CREA un trabajo nuevo
POST /upload                   -> multipart, campo `file` (admite varios)
POST /convert                  -> form-urlencoded:
                                    file_names = ["entrada.png"]      (JSON en una cadena)
                                    convert_to = "webp,vips"          ("<formato>,<conversor>")
                                  responde 302 -> /results/<jobId>
POST /progress/<jobId>         -> HTML; el estado por fichero es texto plano:
                                    "Done" | "Failed, check logs" | "File type not supported"
GET  /download/<userId>/<jobId>/<fichero>   (el userId de la URL se ignora: manda la cookie)
GET  /archive/<jobId>          -> tar con todas las salidas
```

Details that cost discovering and that need to automate it:

- **Each `GET /` creates a new job** and rewrite the cookie `jobId`. Without that prior EGG,
  `/upload` and `/convert` to redirect `/` and they do nothing.
- The name of the output is **the entrance with the replaced extension** (`tipico.png` →
  `tipico.webp`). No JSON returns it: you have to build it.
- `convert_to` it's a pair `"<formato>,<conversor>"`. The converter is mandatory and
  **of capital** (`markitDown`, no `markitdown`).
- There is no JSON state anywhere: progress is read **scraping HTML**.
- `ALLOW_UNAUTHENTICATED=true` + `UNAUTHENTICATED_USER_SHARING` make the `user.id` whatever
  `0`, from there that the internal routes are `./data/uploads/0/<jobId>/`.

**Declared inventory** (`GET /converters`, HTML table): 20 converters. Relevant:

| Converter | Entries declared | Deported outputs |
|---|---:|---:|
| `ffmpeg` | 473 | 202 |
| `imagemagick` | 245 | 183 |
| `graphicsmagick` | 167 | 130 |
| `assimp` (3D) | 77 | 23 |
| `pandoc` | 43 | 65 |
| `vips` | 45 | 23 |
| `libreoffice` | 41 | 22 |
| `calibre` (ebooks) | 26 | 20 |
| `libjxl`, `libheif`, `inkscape`, `potrace`, `vtracer`, `resvg`, `dvisvgm`, `xelatex`, `dasel`, `vcf`, `msgconvert`, `markitDown` | — | — |

About ConvertX paper covers **much more ground** that SnapOtter (3D, ebooks, LaTeX, vectoring, wikis). §4 and §5 show how much of that resists contact with a real file.

### 2.3 Gotenberg 8.36 — used here as a witness, not as a competitor

It does not enter the matrix (it is not a universal converter, it is LibreOffice + Chromium after HTTP), but it was used as a **independent control**: the `hoja.xlsx` and `hoja.ods` I needed §4 they didn't exist in the corpus and they had to be generated. Before using them they were validated against Gotenberg:

```bash
curl -X POST http://localhost:3200/forms/libreoffice/convert --form "files=@hoja.xlsx"
# HTTP 200 -> 14 268 B, %PDF-1.7
curl -X POST http://localhost:3200/forms/libreoffice/convert --form "files=@hoja.ods"
# HTTP 200 -> 15 042 B, %PDF-1.7
```

Thus, any subsequent SnapOtter or ConvertX errors with those files would be attributable to the engine and not to a defective input. (The files were generated in the file *scratchpad*;
**nothing was written in `corpus/`**.)

---

## 3. Functional coverage matrix

`OK` = success with verified output. `OK*` = success **quality degradation** (detail in §5). `FALLO` = does not produce output. `FALSO OK` = the engine says it worked and the file **no** that's what you asked for.

| # | Conversion | Input | SnapOtter | ConvertX | Note |
|---|---|---|---|---|---|
| 1 | png → webp | `tipico.png` | OK | OK | equivalents |
| 2 | png → avif | `tipico.png` | OK | **FAILURE** (vips) / **FALSE OK** (imagemagick) | §5.1 |
| 3 | png → webp with alfa | `alpha.png` | OK | OK | transparency preserved in both |
| 4 | jpg → png | `tipico.jpg` | OK | OK | |
| 5 | **tif 16 bits 72 MB → png** | `patologico_16bit.tif` | **OK\*** 16→8 bits | **OK** preserves 16 bits | §5.2 |
| 6 | image → pdf | `tipico.png` | OK (A4) | OK\* (page 1920×1080 pt) | §5.3 |
| 7 | pdf → png | `tipico_texto.pdf` | OK (150 dpi) | OK\* (72 dpi fixed) | §5.4 |
| 8 | **pdf scanned → png** | `patologico_escaneado.pdf` | OK (150 dpi) | OK\* (72 dpi fixed) | §5.4 |
| 9 | **xlsx → pdf** | `hoja.xlsx` (generated) | OK | **OK** (not declared!) | §4.1 |
| 10 | **ods → pdf** | `hoja.ods` (generated) | OK | **OK** (not declared!) | §4.1 |
| 11 | csv → pdf | `patologico_bom.csv` | OK | OK | text selectable on both |
| 12 | mp4 → webm | `trivial.mp4` | OK | OK | vp9 640×480 in both |
| 13 | **mkv 2 tracks → mp4** | `patologico_2pistas.mkv` | **OK\*** loses 1 track | **OK\*** loses 1 track | §5.5 |
| 14 | video → gif | `trivial.mp4` | OK (fps/width applied) | OK\* (without control) | §5.6 |
| 15 | extract video audio | `tipico.mp4` | OK (192 kbps) | OK\* (64 kbps) | §5.7 |
| 16 | flac → mp3 | `tipico.flac` | OK (192 kbps) | OK\* (64 kbps) | §5.7 |
| 17 | wav → flac | `trivial.wav` | OK | OK | identical, 104 320 B both |
| 18 | **csv with BOM → json** | `patologico_bom.csv` | **OK** (perfect) | **FAILURE** | §4.2, §5.8 |
| 19 | json → csv | `tipico.json` | FAILURE (seased)) | FAILURE (roto)) | §4.3 |

**Effective Coverage: SnapOtter 18/19, ConvertX 15/19** (16/19 if you count the `.avif` false as success, that is just what we don't have to do).

### 3.1 About the casting of victories

It's not a sweep: everyone wins in different things. ConvertX is the only one that's the one who wins **preserves the 16 bits** of pathological TIFF, which is a first order fidelity.
SnapOtter wins in parameters control, in the CSV and not lying about the output format.

---

## 4. Verifications that the order explicitly requested

### 4.1 «ConvertX does not declare spreadsheets: checks if it actually fails»

**It doesn't fail: convert xlsx and ods to PDF correctly.** The statement is the one that's wrong.

The converter `libreoffice` convertX declares 41 inputs **none `xlsx`, `xls` nor
`ods`**: are the filter game *Writer* (`doc docm docx odt rtf ...`) more `csv`, `tab` and `tsv`. However, by force `convert_to=pdf,libreoffice` by the API, the log of the container shows:

```
convert /app/data/uploads/0/18/hoja.ods as a Calc document
   -> /app/data/output/0/18/hoja.pdf using filter : calc_pdf_Export
Converted ./data/uploads/0/18/hoja.ods from ods to pdf successfully using libreoffice. Done
```

And the resulting PDF contains the actual and selectable text:

```
$ pdftotext convertx/xlsx2pdf__convertx.pdf -
producto tornillo tuerca arandela  unidades precio  1200  0.05  800  0.03  450  0.02
```

**Conclusion:** ConvertX does not validate the entry against its own declared list; it is passed as `soffice`, that accepts it because LibreOffice brings Calc **it exists but it is hidden**: the web interface builds the list of destinations from the declared entries, so a user that drops a `.xlsx` in the browser **you won't see the PDF option**. It's only achievable by calling `/convert` directly.

It's a catalog defect, not a motor. And it's a lesson for FileX: **the list of declared formats and what the engine really does have to get out of the same source**, or you just hide functions that you already have.

### 4.2 Pathological CSV (BOM, commas, eslayerd quotes, embedded step)

Input (`corpus/datos/patologico_bom.csv`, 88 B), with the four pitfalls at once:

```
ef bb bf                          <- BOM UTF-8
id,nombre,notas
1,"Pérez, Juan","dijo ""hola"" y se fue"     <- coma en campo + comillas escapadas
2,Ñandú,"salto
de linea"                                     <- salto de línea dentro del campo
```

**SnapOtter — impeccable.** `/api/v1/tools/files/csv-json`:

```json
[
  { "id": "1", "nombre": "Pérez, Juan", "notas": "dijo \"hola\" y se fue" },
  { "id": "2", "nombre": "Ñandú",      "notas": "salto\nde linea" }
]
```

Verified point by point:

| Check | Result |
|---|---|
| Eat inside intact field | ✔ |
| Comillas eslayerd (`""` → `"`) | ✔ |
| UTF-8 ((chu) intact | ✔ |
| Embeded line balance preserved | ✔ |
| **BOM consumed, not glued to the header** (key `id`, no `\ufeffid`) | ✔ |
| **JSON of output without BOM** (correct according to RFCs 8259) | ✔ |

The fifth point is the one that most fails in practice and SnapOtter does it well: if the BOM is not consumed, the first column is called `\ufeffid` and any subsequent consumer stops finding it.

**ConvertX — you can't try.** See §4.3.

### 4.3 The ConvertX data converter is broken into the published image

`csv → json` and `json → csv` both fail, with the same error:

```
Failed to convert ./data/uploads/0/20/patologico_bom.csv from csv to json using dasel.
error: Error: Command failed: dasel --file ./data/uploads/0/20/patologico_bom.csv --read csv --write json
dasel: error: unknown flag --file
```

It's not like the binary is missing: **and answer**, but ConvertX calls it on the syntax
`dasel` v1 (`--file`) against a `dasel` v2, which no longer accepts that flag. The container’s own log was detonated at half (`dasel is not installed`), because your version probe also fails: **ConvertX offers conversions in its interface
`yaml/toml/json/xml/csv` and none can work.** It's advertising a non-existent capacity.

SnapOtter fails `json → csv` **but for a legitimate and well-explaned reason**:

```
HTTP 422 {"error":"Processing failed",
          "details":"JSON input must be an array of objects to convert to CSV"}
```

`tipico.json` is `{"items":[...]}`, an enveloping object, not an array of objects in the root. Conversion is not representative as a flat table without deciding which branch to flatten. The contrast is interesting: SnapOtter says **what** passes and **why**;
ConvertX says `Failed, check logs` and hides the motive in the log of the container.

### 4.4 The TIFF 72 MB: There is no OOM, there is loss of bits

`patologico_16bit.tif`, 4000×3000 to 16 bits, 68,7 Real MiB (72 MB on disk). It is below the SnapOtter cap (`MAX_UPLOAD_SIZE_MB=100`), so it doesn't refuse.

**None of the two containers fell.** Before and after:
`OOMKilled=false Restarts=0 running` both of you 1,86 GiB shares, a PNG of 4000×3000 to 16 bits (≈ 69 MB of output) was processed without lying down. The expected result —"OOM would be a valuable finding"— **did not occur**, and that is also a data: the RAM limit of this VM will hold this corpus.

What did appear is a difference of fidelity (§5.2).

### 4.5 The PDF scanned

`patologico_escaneado.pdf` (8,5 MB, without a text layer, tilted, with noise) is rastered without problem in both engines. But it is worth saying what **no** it was tested and why: **none of the two made OCR**, because they were not asked and because, according to `bench/docker.md` §5.6, snapOtter container ripped off **without `torch`, `rembg` nor `mediapipe`**; their AI tools would return `501 FEATURE_NOT_INSTALLED`. Recovering the text layer of this PDF
being the ground of the IA lane, not the conversion lane.

As a check that the input has no text layer:
`pdftotext patologico_escaneado.pdf -` does not return useful text, consistent with "scaning"".

---

## 5. Output quality: where they really separate

A HTTP 200 all outputs were checked with `magick identify`,
`ffprobe`, `pdftotext` and file signature check.

### 5.1 The `.avif` that is actually a PNG (ConvertX)

First try, `vips` — **fails cleanly**, and the error is informative:

```
Failed to convert ... from png to avif using vips.
error: Command failed: vips copy ./data/uploads/0/9/tipico.png ./data/output/0/9/tipico.avif
heifsave: Unsupported compression
```

I mean, the `libvips 8.18.3` of the image brings libheif but **without encoder AV1** (aom/rav1e/svt-av1), so you can't write AVIF. Up here, correct: fails and says it.

Second attempt, `imagemagick` — **here's the problem**. ConvertX report:

```
Converted ./data/uploads/0/13/tipico.png from png to avif successfully using imagemagick. Done
stderr: magick: no encode delegate for this image format `AVIF' @ warning/constitute.c/WriteImage/1402.
```

`Done`. And the downloaded file:

```
$ head -c 16 img-png2avif__convertx-imagemagick.avif | xxd
00000000: 8950 4e47 0d0a 1a0a 0000 000d 4948 4452  .PNG........IHDR
$ magick identify img-png2avif__convertx-imagemagick.avif
... PNG 1920x1080 16-bit sRGB 42855B
```

**It's a PNG extension `.avif`.** ImageMagick, not having an AVIF delegate, issues an
*warning* (not a mistake), it falls back to the source format and comes out with code 0. ConvertX only looks at the output code and checks that the file exists, so it's good for it.

Compared with this, SnapOtter produces a real AVIF:

```
$ head -c 16 img-png2avif__snapotter.avif | xxd
00000000: 0000 001c 6674 7970 6176 6966 0000 0000  ....ftypavif....
$ magick identify img-png2avif__snapotter.avif
... AVIF 1920x1080 8-bit sRGB 3137B
```

3 137 B versus 42 855 B: **13,7 times smaller**, which is just the reason why AVIF is requested. The user of ConvertX is taken with a file 13,7× greater than it will also burst into any consumer that opens it by extension.

**This is the most important lesson in the report for FileX** and developed in §8.

### 5.2 TIFF 16 bits: ConvertX conserves, degraded SnapOtter

| | Format | Dimensions | Deep | Size |
|---|---|---|---|---|
| Source `patologico_16bit.tif` | TIFF | 4000×3000 | **16 bits** | 68,7 MiB |
| SnapOtter | PNG | 4000×3000 ✔ | **8 bits** ✘ | 31,7 MB |
| ConvertX (vips) | PNG | 4000×3000 ✔ | **16 bits** ✔ | 69,9 MB |

SnapOtter **throws half of the dynamic range without warning**. For a consumer photo no matter; for scientific, medical or file image — which is exactly the type of file that arrives in TIFF 16 bits—is an irreversible loss, and there is no parameter in
`/api/v1/tools/image/convert` to ask for a reservation: the scheme only supports `format` and `quality`.

Here ConvertX wins clearly, and is its best result of the entire matrix.

### 5.3 image → PDF: page of document vs page of pixels

| | PDF version | Size of the page | Interpretation |
|---|---|---|---|
| SnapOtter | %PDF-1.3 | **595×842 pt** | A4 with margin: it is a document |
| ConvertX | %PDF-1.4 | **1920×1080 pt** | pixels converted into points: 67,7×38,1 cm |

SnapOtter exposes `pageSize` (A4/Letter/A3/A5), `orientation`, `margin` and `collate`.
ConvertX does not offer any parameter: delivers a page 68 cm wide that no printer will accept. Both are "PDF valid"; only one is a document.

### 5.4 PDF → image: 150 dpi contra 72 dpi fixed

| Case | SnapOtter (dpi=150) | ConvertX (vips) |
|---|---|---|
| `tipico_texto.pdf` | 1240×1755 | 595×842 |
| `patologico_escaneado.pdf` | 971×1344 | 466×645 |

ConvertX rasteriza **1 point = 1 pixel**, I mean, 72 dpi, and does not display any control. For a scanned PDF that you will then have to read or OCRizar, 72 dpi is unservable: 150 dpi is the minimum practical and 300 the usual. SnapOtter admits `dpi` of 36 to 2400, more `pages`, `colorMode` and `quality`.

Plus SnapOtter returns **all pages** —a ZIP with `page-1.png`, `page-2.png`… plus a list `pages[]` with the URL and the size of each and one `pageCount`— while ConvertX delivers **one PNG**. This corpus is not noted (the two PDFs are on one page, verified), but with a PDF of 50 pages the difference is between having everything and having the cover.

### 5.5 The MKV of 2 tracks: **both lose one, quietly**

| | Video | Audio tracks | Duration |
|---|---|---|---|
| Source `patologico_2pistas.mkv` | h264 1280×720 | **2** (aac monkey, aac monkey) | 10,023 s |
| SnapOtter → mp4 | h264 1280×720 ✔ | **1** ✘ | 10,008 s |
| ConvertX → mp4 | h264 1280×720 ✔ | **1** ✘ | 10,008 s |

Both report success, both of them deliver a file where they can **half of the audio is missing**.

The cause is the same in both: they involve `ffmpeg` without `-map 0`, and the selection of FFmpeg default flows takege **a** flow of each type (the "best"). It is the default behavior of the tool, inherited without thinking by the two wrappers.

For a file with original + folded track, with director's comment, or with descriptive audio, this is a data loss that the user has no way of detecting except comparing to `ffprobe`. **It is the clearest gap that this report finds the two competitors at once.**

### 5.6 video → GIF: parameters that apply and parameters that do not exist

Request `fps=12`, `width=480`, `durationS=5`:

| | Dimensions | fps | Photograms | Size |
|---|---|---|---|---|
| SnapOtter | **480×360** ✔ | **12** ✔ | 60 | 1,42 MB |
| ConvertX | 640×480 | 24 | 120 | 2,29 MB |

SnapOtter applies the order. ConvertX has no place to ask: it reproduces the entire video to original resolution and cadence, and a GIF outputs **61 % greater**. (Reminder of §2.1: in SnapOtter we have to call `video-to-gif`, not to *preset* `mp4-to-gif`, or parameters are discarded in silence.)

### 5.7 Audio: 192 kbps versus 64 kbps

| Case | SnapOtter | ConvertX |
|---|---|---|
| `tipico.flac` → mp3 | mp3 **192 kbps** (order) | mp3 **64 kbps** |
| `tipico.mp4` → mp3 | mp3 **192 kbps** | mp3 **64 kbps** |
| `trivial.wav` → flac | flac, 104 320 B | flac, 104 320 B (IDENT)) |

Sample frequency (44 100 Hz), channels (mono) and duration are kept in all cases in both engines. The difference is in the bitrate: SnapOtter exposes
`bitrateKbps` (32–320) and `sampleRate`; ConvertX **he doesn't expose any** and remains with the default value `libmp3lame` for monkey, 64 kbps. Triplicating compression without asking is audible degradation.

Unlossed (wav) → flac) the two produce exactly the same number of bytes, as it should be.

### 5.8 What they both do right

To not leave only the list of defects:

- **Transparency:** `alpha.png` (200×200, alpha *Blend*) → webp with alpha preserved in the two.
- **Dimensions:** not a single case of the matrix changed the dimensions without being asked.
- **Media duration:** preserved to the millisecond in the two (10,008 of 10,023 s in the remultiplex, normal container difference).
- **Selectable text:** the PDFs generated from xlsx/ods/csv retain the removable text with `pdftotext` in the two engines, with identical content.
- **vp9 on webm:** both choose vp9 and respect 640×480 and 5 s.

---

## 6. All the faults, with their exact error

| # | Engine | Case | Verbatim error | Nature |
|---|---|---|---|---|
| 1 | ConvertX (`vips`) | png → avif | `heifsave: Unsupported compression` | **Honest failure.** libvips without encoder AV1 |
| 2 | ConvertX (`imagemagick`) | png → avif | `magick: no encode delegate for this image format 'AVIF' @ warning/constitute.c/WriteImage/1402` — reported as `Done` | **Silent failure.** Deliver a PNG with extension `.avif` |
| 3 | ConvertX (`dasel`) | csv → json | `dasel: error: unknown flag --file` → `ENOENT: no such file or directory, open './data/output/0/20/patologico_bom.json'` | Incompatibility of version (v1 vs v2). The user arrives `Failed, check logs` |
| 4 | ConvertX (`dasel`) | json → csv | identical to the previous | same. |
| 5 | SnapOtter | json → csv | `HTTP 422 {"error":"Processing failed","details":"JSON input must be an array of objects to convert to CSV"}` | **Rightful and well-explaned failure**: the entry is not representative as a table |

Infrastructure failures: **none**. Zero OOM, zero container restart, zero timeouts, zero 413, zero 429 in the 96 the only transport incidents were 3 connection resets during the rise of large loads, detailed in §7.4.

Method note on the case 2: the commission allowed two attempts to deal with the problem 1 (`vips`) failed in an honest way; the attempt 2 (`imagemagick`) it is the one who uncovered the silent failure. Without that second attempt, ConvertX would have simply been recorded as "does not support AVIF", which is a much less serious conclusion and **false**.

---

## 7. Comparative times

> **Read it §0 before this table.** These figures come from a Docker VM with **2 vCPU and 1,86 GiB** shared between five containers. **They serve to compare SnapOtter with ConvertX and for nothing more.** Put them next to the native times of `bench/results.md` would be a reading error: those were measured without this restriction.

### 7.1 Method

- **9 conversions** that the two engines successfully complete, **3 each one by motor**: 54 measurements, plus 3 recovery repetitions (§7.4) = 57.
- **Strictly in series.** Never two conversions at once, not between engines 2 vCPU the concurrence would have falseed both columns.
- The chronometer covers the **full operation from end to end**: up HTTP + conversion + expected result (SSE on SnapOtter, probing of `/progress` convertX)
  + downloading the file. It is what a real client measures, and is identical for both.
- Statistic: **median** of the 3 the dispersion of this VM (§7.3) makes the average unstable.
- The measurements of the matrix (§3) **no** come here: they are first cold calls (§7.2).

### 7.2 Cold starter dominates everything else

Before comparing engines, the biggest effect of the bank is neither of the two:

| Case | 1.a invocation (cold) | Hot medium | Factor |
|---|---:|---:|---:|
| `pdf2png` SnapOtter | 8,42 s | 0,16 s | **53×** |
| `pdf2png` ConvertX | 13,18 s | 0,41 s | **32×** |
| `xlsx2pdf` SnapOtter | 10,78 s | 2,41 s | 4,5× |
| `xlsx2pdf` ConvertX | 3,90 s | 0,76 s | 5,1× |
| `vid-audio` SnapOtter | 2,63 s | 0,88 s | 3,0× |
| `img-png2webp` ConvertX | 1,34 s | 0,37 s | 3,6× |

Match what you already warned `bench/docker.md` §5.5 for Gotenberg: **the first measurement of each engine must always be discarded**. A 53× difference between the first call and the second would ruin any comparison that would mix both.

### 7.3 Median of 3 (seconds, less is better)

| Conversion | SnapOtter (crossing)) | **med.** | ConvertX (crossing)) | **med.** | Faster |
|---|---|---:|---|---:|---|
| `png → webp` | 0,28 · 0,76 · 1,58 | **0,76** | 0,37 · 0,37 · 0,67 | **0,37** | ConvertX 2,1× |
| `jpg → png` | 0,14 · 0,14 · 0,24 | **0,14** | 0,37 · 0,38 · 0,69 | **0,38** | SnapOtter 2,7× |
| `imagen → pdf` | 1,25 · 1,37 · 2,56 | **1,37** | 0,37 · 0,38 · 0,73 | **0,38** | ConvertX 3,7× |
| `pdf → png` | 0,13 · 0,16 · 1,10 | **0,16** | 0,41 · 0,41 · 0,42 | **0,41** | SnapOtter 2,6× |
| `xlsx → pdf` | 1,84 · 2,41 · 3,64 | **2,41** | 0,71 · 0,76 · 4,80 | **0,76** | ConvertX 3,2× |
| `flac → mp3` | 0,32 · 0,39 · 2,94 | **0,39** | 0,39 · 0,45 · 2,26 | **0,45** | SnapOtter 1,2× |
| `vídeo → gif` | 2,45 · 2,59 · 5,43 | **2,59** | 0,68 · 0,83 · 1,39 | **0,83** | ConvertX 3,1× |
| `extraer audio` | 0,73 · 0,88 · 2,77 | **0,88** | 0,66 · 0,74 · 1,40 | **0,74** | ConvertX 1,2× |
| `tif 16b 72 MB → png` | 3,41 · 4,28 · 13,77 | **4,28** | 4,33 · 4,55 · 24,66 | **4,55** | SnapOtter 1,1× |

**5 to 4 to ConvertX in case number**, but the cast is not random and the big differences have architectural explanation, not motor:

- **Where ConvertX wins 3×** (`imagen→pdf`, `xlsx→pdf`, `vídeo→gif`) SnapOtter is paying for his **architecture asynchronous**: those tools carry `executionHint: "long"`, so **always** respond `202` and force to open a separate SSE connection and wait for the frame `complete`. It is a fixed cost of back and forth that has nothing to do with conversion. ConvertX, which runs and leaves the file on disk, saves it.
- **Where SnapOtter Wins** (`jpg→png`, `pdf→png`) are synchronous routes, and there is a direct response `200 + downloadUrl` bat to the ConvertX cycle
  `GET /` + `POST /upload` + `POST /convert` + probing `/progress` each 300 ms.
- In `pdf → png` is worth remembering that **SnapOtter is 2,6× faster doing more work**: rasterizes to 150 dpi (1240×1755) compared with the 72 dpi (595×842) of ConvertX, i.e. ~4,3× more pixels. Normalized by pixel, the real difference is much greater.
- In `vídeo → gif` the opposite happens: ConvertX is faster because it does **less** (don't re-schoose it 480 px, no down to 12 fps), and that's why it delivers a GIF 61 % greater (§5.6).

**Performance conclusion:** between these two engines, in this VM, **there's no clear speed winner**. The measurement differences are explained by the invocation model (synchronous against tail + SSE) and by how much work each one actually does, not because a conversion engine is faster than the other. Below, the two call the same tools: FFmpeg, LibreOffice, libvips/ImageMagick.

### 7.4 Dispersion and stability: the most useful data in this section

Variability is huge and is **the direct effect of the restriction of the VM**:

| Case | Minimum | Maximum | Dispersion |
|---|---:|---:|---:|
| `tif 16b → png` ConvertX | 4,33 s | 24,66 s | **5,7×** |
| `tif 16b → png` SnapOtter | 3,41 s | 13,77 s | **4,0×** |
| `flac → mp3` SnapOtter | 0,32 s | 2,94 s | **9,2×** |
| `png → webp` SnapOtter | 0,28 s | 1,58 s | 5,6× |

With 2 vCPU distributed between five containers, **the same conversion of the same file takes up 9 times more according to what the VM was doing at that moment.** That's why the median is used and therefore any difference less than ~2× of this table (the cases of 1,1×, 1,2×) to be considered **no noise, no signal**.

**Three connection resets in 57 past (5,3 %)**, all during the **subsequent** of the large loads:

```
ConnectionError: ('Connection aborted.',
  ConnectionResetError(10054, 'Se ha forzado la interrupción de una conexión
  existente por el host remoto'))
```

Two at the TIFF 72 MB (one by motor) and one on SnapOtter right after a heavy case. **They're not OOM** —`OOMKilled=false`, `RestartCount=0` at all times—but the server cuts off the CPU pressure connection while receiving the multipart body. The three were repeated and completed to the first (two-attack rule), and those repetitions are those that appear on the table §7.3.

For FileX is a useful operational observation: **upload by HTTP files from tens of MB to a service with little CPU fails from time to time and you have to restart.** A client without reinvent would have recorded those three cases as conversion failures, which is just what they were not.

---

## 8. What makes each other better, and what should FileX learn from both of them

### 8.1 What SnapOtter does better

1. **It's the only one of us with an API designed for machines.** Documented REST,
   `Bearer`, a POST per conversion, JSON answer with `downloadUrl`, `originalSize` and
   `processedSize`, and SSE for the long. ConvertX forces to scrape HTML.
2. **Explains the parameters that decide the quality**: `dpi`, `quality`, `bitrateKbps`,
   `sampleRate`, `fps`, `width`, `pageSize`, `margin`, `colorMode`, `pages`. It's the difference between converting and *control* the conversion, and explains almost all columns "OK\*" convertX to §3.
3. **Failure to explain why.** The `422 ... "JSON input must be an array of objects"` it's actionable. `Failed, check logs` it's not.
4. **Treats documents as documents**: A4 real in image→PDF, all the pages more
   `pageCount` and URLs per page in PDF→image.
5. **Clear the pathological CSV**, including the detail of the BOM that almost everyone fails.
6. **Codifies AVIF for real**, with 13,7× reduction.

### 8.2 What ConvertX does better

1. **Fidelity of bits in image.** He's the only one who keeps the 16 bits of TIFF. For scientific or file image, this point can only weigh more than anything else.
2. **Brute catalogue width, without comparison.** 20 converters and territories where SnapOtter does not enter: 3D models (`assimp`, 77 formats), ebooks (`calibre`), LaTeX (`xelatex`, `dvisvgm`), rasterized vector→SVG (`potrace`, `vtracer`), documents and wikis (`pandoc`, 43→65 formats), JPEG XL (`libjxl`).
3. **You can choose the engine.** `convert_to="avif,imagemagick"` compared with
   `"avif,vips"` allows you to dodge a motor that can't with a format. SnapOtter doesn't offer that choice: if your route fails, there is no plan B.
4. **Zero access friction.** No login, no password change required, no token. SnapOtter blocks the 100 % from your API until the password is changed
   `admin` — the reason the previous phase could not convert anything.
5. **No climbing size limit.** `maxRequestBodySize: Number.MAX_SAFE_INTEGER`, compared with the 100 MB SnapOtter.

### 8.3 What **none of the two of us** and FileX should

1. **Keep all tracks.** Shared failure §5.5. A serious converter passes
   `-map 0` (or question), and if you really have to rule out something, **he says**.
2. **Check the output before declaring success.** Not one of the two checks that the file produced is the requested format `head -c 12` and a table of magic numbers would have caught the `.avif`-that-is-PNG in microseconds.
3. **Distinguish "convert" from "loss-free converter"".** 16→8 bits, 192→64 kbps, 150→72 dpi: the three are degradations that the user did not request and of which he does not know.

### 8.4 What FileX should take, in order of importance

**1. A post-conversion verification contract, mandatory.** It is the central conclusion. No conversion should be able to declare itself correct without passing, at least:

- **signature of the file** (magic number) against the requested format — catches the `.avif`/PNG;
- **expected flows compared with the obtained flows** (`ffprobe`) — catch the lost track;
- **properties declared against obtained**: bit depth, dimensions, dpi, bitrate, page number — catches the three cases of §8.3.3.

And if an external motor emits an *warning* but it's out of code 0, **that's not a success**:
ImageMagick warned and ConvertX didn't hear it.

**2. A single source of truth for the catalogue of formats.** The case xlsx→PDF of §4.1 is a warning in both senses: ConvertX **hide** a function that does have because its declared table does not match what the engine accepts. If the list of formats and the dispatcher do not leave the same place, or you lie promising more, or you sabotage promising less.

**3. A faithful report on every conversion.** It is not enough to return the file. Return next to it what was preserved and what not — "16 bits → 8 bits", "2 audio tracks → 1", "192 kbps → 64 kbps", "150 dpi" — turns three invisible degradations into three informed decisions. SnapOtter already returns
`originalSize`/`processedSize`/`pageCount`; is the correct embryo, only it stays in size.

**4. First class quality parameters, with senseless default values.** Copy of SnapOtter the Set (`dpi`, `quality`, `bitrateKbps`, `sampleRate`, `fps`,
`width`, `pageSize`, `margin`, `pages`, `colorMode`) and ConvertX **nothing** in this section:
their default values (72 dpi, 64 kbps, page of 68 cm) are precisely the problem.
And not repeating the mistake of the *presets* snapOtter (§2.1), that **accept** parameters and throw them away uninformed: an unsupported parameter must be an error, never a silence.

**5. Several engines per format, with alternative resource — but with verification.** The ConvertX Converter Choice is a good idea (`vips` failed in AVIF where another could serve) and FileX should have that automatic resource chain. But the same case teaches the pitfall: **an alternative resource without verification is worse than not having it**, because it makes an honest failure into a silent failure. Alternative resource + verification
signature, always together.

**6. Driveable errors.** The `422 {"details":"JSON input must be an array of objects to convert to CSV"}` snapOtter is the model. `Failed, check logs` is the antimodel: it forces the user to have access to the log of the container, which almost never has.

**7. Watch the inlet friction.** The blockade `MUST_CHANGE_PASSWORD` snapOtter is safe-defensible, but it is exactly what prevented the previous phase from converting a single file. If FileX forces something before the first use, the error message says
**how** unlock it, not only that it is blocked.

**8. That the default mode is the faithful.** ConvertX keeps the 16 bits because `vips` it does it by default, not by design decision. Anyway: the result is the correct.
In FileX it should be an explicit decision — **to preserve by default, degradate only if requested**.

---

## 9. Reproducibility

Used customers (in the *scratchpad* session, not in the repository):
`so_auth.py` (snapOtter First Boot Unlock), `so.py` (customer REST + SSE),
`cx.py` (multipart customer + ConvertX cookies), `mkcalc.py` (generation `hoja.xlsx` and `hoja.ods`), `run.py` (matrix), `reps.py` (repetitions).

Verification tools, all at the host (do not disturb the VM):
`magick identify` (ImageMagick 7.1.2), `ffprobe` (ffmpeg), `pdftotext` (poppler), and
`zipfile`/`json` Python.

Files **no** tocquered, according to the order: `analysis/`, `bench/docker.md`,
`bench/gpu-fase1.md`, `bench/gpu-fase2.md`, `bench/results.md`, `corpus/`, `repos/`,
`.wslconfig`, `.venv-ai`, `.venv-paddle`. No GPU was used. No container was re-inited.

Unique change of state in the environment: **password `admin` on SnapOtter**, what happened to `admin` to `<CONTRASENA-REDACTADA>` because your API requires it before you attend to any request (§2.1). It's a local research container.
