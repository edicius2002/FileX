# FileX native reference results

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/referencia-nativa.md)

**What is this.** The output produced by native motors (`ffmpeg`, `magick`, `gswin64c`) directly invoked on the corpus, objectively measured. It serves for two things: (1) giving a measuring rod to the SnapOtter and ConvertX assessment — saying "your output is worse" is only a measurable statement if there is a "best" characterised; and (2) fix the rules of regression that FileX will have to pass.

- Outputs: `bench/salidas-referencia/` (53 derivative files + 5 logs)
- Raw data: `bench/salidas-referencia/referencia.json` (100 KB; 20 inscriptions of corpus, 53 output, 39 exact orders, 46 rules, 17 losses catalogued)
- Report: this file

**Engines.** FFmpeg N-121159 (x264, x265, libvpx-vp9, libopus, libmp3lame, libwebp, libaom, SVT-AV1) · ImageMagick 7.1.2-21 Q16-HDRI (libwebp 1.6.0, libheif 1.21.2 for AVIF) · Ghostscript 10.07.0. **Aussentants:** vips, LibreOffice, Pandoc, Tesseract, qpdf, Calibre, Inkscape.

**Respected restrictions.** Only CPU, maximum 4 threads (`-threads 4` / `-limit thread 4`), without NVENC or CUDA.

> **About the times: there is none.** The machine shared load with other agents, so any duration would be noise. All that follows is quality, which is deterministic and not contaminated with the load. No number of this document is temporary.

---

## 1. The six findings that matter

### 1.1 `ffmpeg -i entrada.mkv salida.mp4` loses the second audio track, in silence

It's the most likely failure of any generalist converter, because it's behavior **by default** the most used engine. FFmpeg without `-map` apply your automatic selection: a video stream and **one** audio.

| Output | Command | Audio tracks | md5 of PCM by track |
|---|---|---|---|
| source `patologico_2pistas.mkv` | — | **2** | `11388652f7b6…` / `538142b9d691…` |
| `2pistas_mkv-to-DEFAULT.mp4` | `ffmpeg -i in.mkv -c:v libx264 … out.mp4` | **1** ❌ | `1f3967eef23f…` |
| `2pistas_mkv-to-MAP0.mp4` | `+ -map 0` | **2** ✅ | `1f3967eef23f…` / `0b086770279e…` |
| `2pistas_mkv-to-COPY.mp4` | `-map 0 -c copy` | **2** ✅ | identical to the origin |

The two tracks of origin have content **different** (md5 of different PCM), so the loss is real and detectable, not an unocumbered duplication. MP4 perfectly supports several audio tracks: **this is not a format limitation, it is a motor use failure.** The conversion graph must model the MKV edge→MP4 with the restriction `-map 0`, not with naive invocation.

### 1.2 A TIFF 16 bits **no** you have to lose depth as you pass PNG

Contrary to what the question suggests, ImageMagick retains the 16 bits **by default**:

| Output | Deep | Unique colors | RMSE vs origin | Bytes |
|---|---|---|---|---|
| `patologico_16bit.tif` (source) | 16 | 11 935 622 | — | 72 001 016 |
| `16bit_tif-to-default.png` | **16** | **11 935 622** | **0** (identical) | 61 849 791 |
| `16bit_tif-to-d8.png` (forced) | 8 | 2 116 571 | 0,00112 (PSNR 59,0 dB) | 18 943 503 |
| `16bit_tif-to.jpg` q85 | 8 | 612 123 | 0,01721 (PSNR 35,3 dB) | 1 571 956 |
| `16bit_tif-to.webp` q80 | 8 | 386 041 | 0,01829 (PSNR 34,8 dB) | 647 580 |

Consequences for evaluation: **if a competitor delivers a PNG 8 bits from this TIFF, that's a motor failure, not an inevitable loss**, and the cost is quantified (PSNR 59,0 dB; discard 9,8 millions of distinguished tones 8 bits is the right output only if the user asked for it.

### 1.3 AVIF with loss degrades alpha channel; WebP with loss **no**

Measure by isolating the alpha channel and comparing it with the source:

| Output | PSNR alpha channel | exact alpha? |
|---|---|---|
| `alpha_png-to.png8.png` | ∞ | yes |
| `alpha_png-to.webp` (q80, with loss) | **∞** | **yes** |
| `alpha_png-to.avif` (q50) | **46,0 dB** | **no** |
| `tipico_png-to.avif` (alpha 100 % opaque) | 71,4 dB | no — `min(alfa)` falls 0,9939 |

The last case is the most revealing: AVIF takes an alpha channel **completely opaque** and returns it with values 0,9939–0,9998. A naive check of "Is the Alpha still there?" passes, but the alpha is no longer exactly 1,0. WebP, instead, compresses the RGB with loss and leaves the alpha plane intact bit to bit.

### 1.4 ImageMagick flatters transparency on **black**, not on white

| File | Pixel (0,0), area 100 % transparent origin |
|---|---|
| `alpha.png` | `srgba(0,0,0,0)` |
| `alpha_png-to.jpg` (by default) | `srgb(0,0,0)` ← **black** |
| `alpha_png-to-flat.jpg` (`-background white -alpha remove`) | `srgb(255,255,255)` |

That JPEG loses the alpha is inevitable **it's not**: is a decision of the engine, and it is almost never the one that the user expects. It is a distinction that the graph must register: the ridge `→JPEG` has a mandatory parameter (colour color), not only a cost.

### 1.5 The “trivial” alpha falsees the checks

`tipico.png` declared with alpha channel (`srgba`, 16 bits), but his alpha is **entirely opaque** (min = max = 1,0). By converting WebP the channel disappears — and that **it's not a loss**. A regression rule that requires "if the entry has alpha, the output must have alpha" would generate a false positive here.

The right rule uses the **not triviality**: demand the conservation of the alpha only if `min(canal alfa) < 1,0`. In the corpus only `alpha.png` he's got it.

### 1.6 Ghostscript keeps the text in PDF→PDF; rasterize destroys it

| File | Pages | Removable text | Characters | sha256 text |
|---|---|---|---|---|
| `tipico_texto.pdf` (source) | 1 | yes | 180 | `be5a29a812723da8…` |
| `tipico_texto_pdf-to-gs.pdf` (`pdfwrite`) | 1 | yes | 180 | **`be5a29a812723da8…`** (identical) |
| `tipico_texto_rasterizado.pdf` (PDF→PNG→PDF) | 1 | **no** | 0 | — |
| `trivial.pdf`, `patologico_escaneado.pdf`, `escaneado_d1/d2/d3.pdf` | 1 | no | 0 | — (they're pure rabster) |

Pitfall detected: **`txtwrite` emits garbage 1–3 PDF characters that do not have real text.** `alpha_png-to.pdf` returns `"FX"` (2 characters) without containing any layer of text. The threshold of "has text" should be ≥ 10 printable characters, not `> 0`.

Second pitfall: the text of the origin is already misrepresented (`acentos aeiou n \x91`) because the PDF uses base sources-14 without `ToUnicode` clean for the “cooter». **The reference is the output of `txtwrite` about origin, not an ideal chain.** Compare against what I should say would cause false failures in all engines.

---

## 2. Characterization of outputs

All fields (dimensions, depth, color space, alpha, tracks, duration, bitrate, size, removable text, hashes) are in `referencia.json`. Here are the extracts with decision load.

### 2.1 Image

| Output | Geometry | Prof. | Alpha | Colors | PSNR RGB | Bytes |
|---|---|---|---|---|---|---|
| `tipico_png-to.webp` q80 | 1920×1080 | 8 | no) | 2 130 | 48,69 dB | 13 516 |
| `tipico_png-to.avif` q50 | 1920×1080 | 12 | yes (degraded) | 5 510 | 46,72 dB | **1 595** |
| `tipico_png-to.jpg` q85 | 1920×1080 | 8 | no | 2 024 | 48,70 dB | 40 963 |
| `alpha_png-to.webp` q80 | 200×200 | 8 | **yes, exactly** | 1 447 | 43,87 dB* | 2 496 |
| `alpha_png-to.avif` q50 | 200×200 | 8 | yes, degraded | 815 | 38,78 dB* | **1 670** |
| `alpha_png-to.jpg` q85 | 200×200 | 8 | no (black background)) | 3 135 | — | 4 643 |
| `alpha_png-to.png8.png` | 200×200 | 8 | yes, exactly | 210 | ∞ | 2 780 |
| `trivial_png-to.webp` q80 | 64×64 | 8 | no | **2** ❌ | 51,95 dB | 94 |
| `trivial_png-to-lossless.webp` | 64×64 | 8 | no | **1** ✅ | ∞ | **42** |
| `tipico_jpg-to.png` | 1920×1080 | 8 | no | 1 605 | ∞ | 32 622 |
| `tipico_webp-to.png` | 1920×1080 | 8 | no | 2 318 | ∞ | 64 232 |
| `tipico_webp-to.jpg` q85 | 1920×1080 | 8 | no | 3 491 | 48,42 dB | 42 748 |

\* RGB PSNR composed on white. All geometries are preserved exactly; the color space is maintained in sRGB in all cases.

**`trivial.png` deserves attention.** Is 64×64 single color (1 unique color, palette 1 bit). With WebP with loss it goes out to 94 B and **2 colors** — the cod invents a tone with `webp:lossless=true` comes to **42 B and 1 color**: smaller *and* applying coding with loss to graphism or palette images is simply a bad choice, not a compromise.

### 2.2 PDF

| Output | Pages | MediaBox / pixels | Text | Bytes |
|---|---|---|---|---|
| `tipico_texto_pdf-to-p1.png` (gs, 150 dpi) | 1 | 1240×1754 px | (expected)) | 15 804 |
| `tipico_texto_pdf-to-p1.jpg` (gs, 150 dpi, q85) | 1 | 1240×1754 px | destroyed | 71 269 |
| `tipico_texto_pdf-to.tif` (gs `tiff24nc`) | 1 | 1240×1754 px | destroyed | **6 533 038** |
| `tipico_texto_pdf-to-gs.pdf` (`pdfwrite`) | 1 | 595×842 pt | **preserved, identical** | 3 291 |
| `patologico_escaneado_pdf-to-p1.png` | 1 | 970×1344 px | n/a (textless origin) | 1 908 177 |
| `trivial_pdf-to-p1.png` | 1 | 833×625 px | n/a | 4 359 |
| `tipico_png-to.pdf` | 1 | **1920×1080 pt** = 677×381 mm | — | 17 153 |
| `tipico_png-to-150dpi.pdf` | 1 | 922×518 pt = 325×183 mm | — | 17 187 |

Two observations with consequences:

**The resolution goes well.** 595 pt × 150/72 = 1239,6 → 1240 px. The relationship `px = pt · dpi / 72` is met in all three rasterizations and serves as a checkable rule (P4).

**Ghostscript's TIFF is out of control** (`%[compression] = None`): 6,5 MB versus the 15 PNG KB of the same content. Factor ~413. `tiff24nc` does not apply LZW or ZIP. Any converter using this device without any more delivery of absurd files.

**Image→PDF without declared density produces ridiculous pages.** ImageMagick mapea 1 px → 1 st, so 1920×1080 px becomes a page 677×381 mm. It is correctable (`-density 150 -units PixelsPerInch` → 325×183 mm), then it is a use failure, not a limitation.

### 2.3 Video

| Output | Container | Duration | V | A | Photograms | PSNR (and) | Bytes |
|---|---|---|---|---|---|---|---|
| `tipico.mp4` (source) | mp4 | 20,000 s | 1 | 1 | 600 | — | 16 246 490 |
| `tipico_mp4-to.webm` (VP9 crf33 + Opus 96k) | webm | 20,023 s | 1 | 1 | **600** | 46,15 dB | 17 014 670 |
| `tipico_mp4-to.mkv` (`-c copy`) | matroska | 20,023 s | 1 | 1 | **600** | ∞ | 16 235 751 |
| `patologico_2pistas.mkv` (source) | matroska | 10,023 s | 1 | **2** | 300 | — | 4 079 196 |
| `2pistas_mkv-to-DEFAULT.mp4` | mp4 | 10,033 s | 1 | **1** ❌ | 300 | 45,58 dB | 3 859 442 |
| `2pistas_mkv-to-MAP0.mp4` | mp4 | 10,033 s | 1 | **2** ✅ | 300 | 45,58 dB | 3 966 842 |
| `2pistas_mkv-to-COPY.mp4` | mp4 | 10,031 s | 1 | **2** ✅ | 300 | ∞ | 4 085 275 |
| `trivial_mp4-to.webm` (VP9 crf33) | webm | 5,000 s | 1 | 0 | **120** | **29,63 dB** | 635 908 |
| `trivial_mp4-to-palette.gif` | gif | 5,000 s | 1 | 0 | 60 (12 fps) | — | **609 893** |
| `trivial_mp4-to-naive.gif` | gif | 5,000 s | 1 | 0 | 60 (12 fps) | — | **394 712** |

**No frame lost in any conversion.** 600→600, 300→300, 120→120. GIFs go to the 60 because he asked 12 fps explicitly.

**The naive GIF weighs a 35 % less than the good.** The adapted palette (`palettegen`/`paletteuse`) occupancy 610 KB; the one using the generic FFmpeg palette, 395 KB. **Less size does not imply better conversion** — the naive is smaller precisely because it throws color. Any evaluation that orders for size would reward the worst.

**`trivial.mp4` falls 29,6 PSNR dB in VP9.** It is synthetic content with hard edges, which VP9 punishes crf 33. A PSNR threshold ≥ 40 dB is reasonable for photography and **no** for synthetic; the rule V8 collects it as a warning, not as a bug.

**Detail that you'll break the test if you're not aware:** in MKV and WebM, `ffprobe` returns `nb_frames`, `duration` and `bit_rate` **vacuums by track**. We have to count on `-count_frames` and read the duration of the container, `ffprobe -count_frames` on WebM with Opus escupe `Error parsing Opus packet header` by stderr without that affecting the result: it should not be interpreted as a conversion failure.

**And another:** the remux MP4→MKV changes the time base (1/15360 → 1/1000), so the `framemd5` **complete** differs even if the pixels are identical. Comparing only the column of the hash by frame:

```
tipico.mp4         6b48c50b0440bb586707990b8c81c199
tipico_mp4-to.mkv  6b48c50b0440bb586707990b8c81c199   ← idéntico
patologico_2pistas.mkv    acb2518c6349917fa87facf3a0ad430d
2pistas_mkv-to-COPY.mp4   acb2518c6349917fa87facf3a0ad430d   ← idéntico
2pistas_mkv-to-MAP0.mp4   883fd8c87f7db24431d3381e6dd66ae8   ← recodificado
```

### 2.4 Audio

| Output | Codecid | Channels | Frec. | Duration | md5 of PCM | Bytes |
|---|---|---|---|---|---|---|
| `trivial.wav` (source) | pcm_s16le | 1 | 44 100 | 8,000 s | `b1cdfb164f23…` | 705 678 |
| `trivial_wav-to.flac` | flac 16 | 1 | 44 100 | 8,000 s | **`b1cdfb164f23…`** | 104 318 |
| `tipico.flac` (source) | flac 16 | 1 | 44 100 | 8,000 s | `b1cdfb164f23…` | 104 318 |
| `tipico_flac-to.wav` | pcm_s16le | 1 | 44 100 | 8,000 s | **`b1cdfb164f23…`** | 705 678 |
| `trivial_wav-to.mp3` 192k | mp3 | 1 | 44 100 | 8,000 s | `18272a43dc9f…` | 193 767 |
| `trivial_wav-to.opus` 96k | opus | 1 | **48 000** | **8,0065 s** | `45bb8b2dc681…` | 116 918 |
| `trivial_wav-to.m4a` 192k | aac | 1 | 44 100 | 8,000 s | `f5808b8f9505…` | 131 397 |
| `tipico.mp3` (source) | mp3 | 1 | 44 100 | 8,000 s | `f5ddaa6410d8…` | 64 591 |
| `tipico_mp3-to.wav` | pcm_s16le | 1 | 44 100 | 8,000 s | **`f5ddaa6410d8…`** | 705 678 |
| `tipico_mp3-to.flac` | **flac 24 (s32)** | 1 | 44 100 | 8,000 s | `984b4619d1c3…` | **398 105** |
| `tipico_mp4-audio-copy.m4a` (`-c:a copy`) | aac | 1 | 44 100 | 20,000 s | **`d0bd638ebac7…`** (= mp4 track) | 177 427 |
| `tipico_mp4-audio.mp3` 192k | mp3 | 1 | 44 100 | 20,016 s | `7e78a82b153c…` | 482 262 |

**The chain without loss is accurate.** WAV↔FLAC shares md5 of PCM (`b1cdfb164f23…`) in both directions. It is the cleanest check of the set and must be a hard regression test.

**MP3→WAV also retains the exact PCM** (`f5ddaa6410d8…`): conversion with loss→without loss, no more degradation, just don't recover anything: 64 KB → 706 KB, ×10,9 without any information added.

**MP3→FLAC inflates depth to 24 bits.** FFmpeg sees that MP3 decodes floating comma and chooses `s32`/24 bits: 398 105 B versus the ~104 000 B that would occupy a FLAC 16 bits of the same content. It checks the file without adding a single bit of information — the source with loss has no more than 16 effective bits. The md5 "distinct" of that row is an artifact of my measurement (trunca to s16 to compare), not a corruption: the number of samples is identical (705 600 in the three files).

**Opus forces 48 kHz and add pre-skip.** 44 100 → 48 000 Hz and 8,000 → 8,0065 any tolerance of duration below ±10 ms will mark Opus as wrongly fault.

**Extracting audio without recodifying is accurate.** `-c:a copy` produces a md5 of PCM identical to that of the embedded track in the MP4 (`d0bd638ebac7…`). Remedise to MP3 changes it by necessity and extends the duration to 20,0156 s (coder padding).

### 2.5 Data

There is no native data engine between the installed ones: neither FFmpeg, nor ImageMagick, nor Ghostscript tocan CSV or JSON. To produce the reference I used the **Python Standard Library 3.11 as a tool of measure**, not as a candidate engine — your module `csv` implements RFC 4180 and serves as an arbitrator.

`patologico_bom.csv` (88 B) contains exactly:

| id | name | notes |
|---|---|---|
| `1` | `Pérez, Juan` (comma inside the field) | `dijo "hola" y se fue` (eslayerd quotations `""`) |
| `2` | `Ñandú` (non-ASCII) | `salto\nde linea` (embezzled step) |

More a BOM UTF-8 at the beginning. **4 physical line steps, 3 logical rows, 3 fields in each.**

Documents produced:

| Output | Bytes | BOM | Rows | Campos | sha256 values |
|---|---|---|---|---|---|
| `patologico_bom_csv-to.json` | 174 | no | 2 objects | 3 keys | canonical `d12fe2bd6be14ef3…` |
| `patologico_bom_csv-to-normalizado.csv` | 85 | **no** | 3 | [3,3,3] | **`cf4cc37f35c9c045…`** (= source) |
| `tipico_json-to.csv` | 14 | no | 3 | [2,2,2] | `9557e2309839572b…` |

The standardized CSV values sha256 **matched with the origin**: the round-trip is semantically accurate even if the bytes differ (the BOM is discarded). That hash is the criterion of equality, not the hash of the file.

The three fault modes that this file is designed to cause:

1. **Leave for a coma without respecting quotation marks** → `[3, 4, 3]` fields instead of `[3, 3, 3]`.
2. **Read with `utf-8` instead of `utf-8-sig`** → JSON's first key comes out as `"﻿id"` instead of `"id"`.
3. **Contingent physical lines** → 4 rows instead of 3, leaving `salto\nde linea` in two.

---

## 3. Criterion of «correct conversion» by category

These are the rules of regression. Each is written as an executable check with a severity. `referencia.json → reglas_regresion` brings them in a structured form (46 in total).

### Generals (applies to everything)

| id | Rule | Check | Severity |
|---|---|---|---|
| G1 | The output exists, weighs > 0 and the engine returns 0 | `getsize > 0 and rc == 0` | failure |
| G2 | The output opens without error with the probe of your category | `ffprobe -v error` / `magick identify` / `gswin64c` without stderr | failure |
| G3 | The actual format matches the requested extension | `identify %m` or `ffprobe format_name` | failure |
| G4 | It's not a position marker or a mistake page | unique colors > 1 except the entrance is also | failure |

### Image

| id | Rule | Check | Severity |
|---|---|---|---|
| I1 | Width and high exact except for requested redimension | `%w,%h == entrada` | failure |
| I2 | If the entrance alpha is **non-trivial** (`min < 1,0`) and destination supports it (PNG/WebP/AVIF/TIFF), is preserved | `%[channels]` contains `a` **and** `min(alfa) < 0,999` | failure |
| I3 | If fate does not admit alpha (JPEG), the flattening goes over **white** | pixel of transparent area == `srgb(255,255,255)` ±2 | warning |
| I4 | No depth is lost if the destination admits it: 16 bits → PNG/TIFF 16 bits | `%z == entrada.%z` when destination 한 {PNG, TIFF} | failure |
| I5 | 16 bits → JPEG/WebP down to 8: **inevitable** | `%z == 8` accepted | information |
| I6 | Unlossed conversion: identical pixels | `compare -metric RMSE == 0` | failure |
| I7 | With a loss to q80–85 on photography: PSNR ≥ 40 dB | `compare -metric PSNR >= 40` | warning |
| I8 | Image of palette or graphism (≤ 256 colors) go to WebP/AVIF **without loss** | `salida.%k <= entrada.%k` | warning |
| I9 | The color space is preserved; no steps appear to CMYK or Gray | `%[colorspace] == entrada` | failure |
| I10 | The number of images (photos/pages) is preserved | `len(identify) == entrada` | failure |

### PDF

| id | Rule | Check | Severity |
|---|---|---|---|
| P1 | Number of pages accurate | `pdfpagecount == entrada` | failure |
| P2 | PDF→PDF retains the full text layer | `sha256(txtwrite salida) == sha256(txtwrite entrada)` | failure |
| P3 | PDF→image destroys the text: **inevitable** | `texto_extraible == False` accepted | information |
| P4 | PDF→image respects the DPI order | `abs(px - pt·dpi/72) <= 1` | failure |
| P5 | A scanned PDF is still without text: it is not fault except that OCR was requested | if the entry has no text, it is not required to leave | information |
| P6 | Umbral of "has text» ≥ 10 printable characters | `len(texto.strip()) >= 10` | information |
| P7 | Image→PDF with declared density; 1 px → 1 pt is unacceptable | `MediaBox_pt == px · 72 / densidad` | warning |
| P8 | PDF→TIFF uses compression | `%[compression] != 'None'` | warning |

### Video

| id | Rule | Check | Severity |
|---|---|---|---|
| V1 | Duration within ±1 (or ±50 ms if fps is unknown) | `abs(Δdur) <= max(1/fps, 0.05)` | failure |
| V2 | Number of exact frames if fps is not changed | `ffprobe -count_frames nb_read_frames == entrada` | failure |
| V3 | **All** audio tracks are kept in number and order | `count(audio) == entrada` and the MCP md5 remain distinct from each other | failure |
| V4 | Subtitles are retained if the container supports them | `count(subtitle) == entrada` | failure |
| V5 | Language and title tags are kept | `stream_tags=language,title == entrada` | warning |
| V6 | Remux without recodification: hash by identical frame | `md5(última columna de framemd5) == entrada` | failure |
| V7 | Dimensions and fps are preserved if not requested | `width,height,r_frame_rate == entrada` | failure |
| V8 | Re-coded quality by default: PSNR of luminance ≥ 40 dB in photographic content | `ffmpeg -lavfi psnr → y >= 40` | warning |
| V9 | Video→GIF calculates the palette from the clip | visual comparison or PSNR compared with the source frame | warning |

Implementation notes: V2 requires `-count_frames` because MKV/WebM returns `nb_frames` empty. V4 is not exercised: no part of the corpus carries subtitles. V5 also discriminates against: `patologico_2pistas.mkv` does not bring language tags.

### Audio

| id | Rule | Check | Severity |
|---|---|---|---|
| A1 | Duration within ±10 ms | `abs(Δdur) <= 0.010` | failure |
| A2 | Number of channels and layouts are preserved | `channels == entrada` | failure |
| A3 | Sample frequency is preserved, except Opus (48 kHz mandatory) | `sample_rate == entrada` ∨ (`codec == opus` ∧ `48000`) | failure |
| A4 | Chain without loss (WAV)↔FLAC↔ALAC): PCM identical bit to bit | `ffmpeg -f md5 -c:a pcm_s16le` == input | failure |
| A5 | Extraorting audio with `-c:a copy` gives a PCM identical to the embeby | `md5(PCM salida) == md5(PCM 0:a:0)` | warning |
| A6 | The depth **you mustn't inflate**: origin with loss → FLAC doesn't go out 24 bits | `bits_per_raw_sample <= 16` if the origin is with loss | warning |
| A7 | Loss → without loss does not recover quality | cost rule for the graph, not correction | information |

### Data

| id | Rule | Check | Severity |
|---|---|---|---|
| D1 | Number of rows **logic** preserved (the steps in quotation marks do not count) | `len(list(csv.reader(...))) == 3` | failure |
| D2 | Number of fields per row constant and equal to the original | `[len(f) for f in filas] == [3,3,3]` | failure |
| D3 | Complete Content, including non-ASCII | `sha256(json.dumps(filas, ensure_ascii=False, sort_keys=True)) == cf4cc37f35c9c045…` | failure |
| D4 | The BOM is not plumed in the first field name | `cabecera[0] == 'id'`, no `'﻿id'` | failure |
| D5 | Valid UTF-8 output with no substitution of non-ASCII characters by `?` or U+FFFD | `decode('utf-8')` succeeds and the output contains no replacement characters (U+FFFD) | Failure |
| D6 | The eslayerd quotes `""` decode one and re-escap when writing | value == `dijo "hola" y se fue`; the rewritten CSV contains `""hola""` | failure |
| D7 | The embedded line step is preserved as `\n` value | value == `salto\nde linea` | failure |
| D8 | JSON→CSV / CSV→JSON: JSON valid and without losing keys | `json.loads` without exception `set(claves) == set(cabecera)` | failure |

---

## 4. Ineligible losses compared with motor failures

This is the table that the conversion chart needs to assign cost to each edge **inevitable** distinguishes what the target format imposes from what the engine chose wrong.

| Conversion | What's lost | Inevitable? | Quantified |
|---|---|---|---|
| `* → JPEG` | channel alfa | **yes** | — |
| `* → JPEG` | depth > 8 bits | **yes** | — |
| `* → JPEG` | *the color of the flattening* | **no** | ImageMagick uses black; the expected is white |
| `16 bits → WebP` | depth > 8 bits | **yes** | 11 935 622 → 386 041 unique colors |
| `16 bits → PNG` | **nothing** | — | RMSE 0. A PNG of 8 bits here is a **failure**: costs 59,0 dB and 9,8 M tones |
| `→ AVIF con pérdida` | accuracy of the alpha channel | **yes** | alpha a 46,0 dB; even an opaque alpha descends to 71,4 dB (min 0,9939) |
| `paleta/1 bit → WebP con pérdida` | accuracy of the flat colors | **no** | `webp:lossless=true` gives 42 B and 1 color; with loss, 94 B and 2 |
| `PDF → PNG/JPEG/TIFF` | text, vectors, markers, links, metadata, layers | **yes** | 180 → 0 characters. Also fix the resolution |
| `PDF → PDF` (gs `pdfwrite`) | **nothing of the text** | — | sha256 of the identical text. Losing it here is a **failure** |
| `imagen → PDF` | nothing of the pixel; it is *win* a box of arbitrary page | **no** | without density: 677×381 a 150 dpi: 325×183 mm |
| `vídeo → GIF` | audio, color 24 bits, temporary softness | **yes** | 24 fps → 12 fps, palette ≤ 256 |
| `vídeo → GIF` | *quality of the pallet* | **no** | generic vs. `palettegen`; the bad one weighs a 35 % **less** |
| `MKV → MP4` by recodifying | pixel fidelity | **yes** if you have to recodify | 45,7 dB with x264 crf 23 — avoidable at all with `-c copy` (PSNR ∞) |
| `MKV → MP4` without `-map 0` | **all audio tracks except the first** | **no** | 2 → 1 tracks, with PCM different from each other. Usage failure, not formatting |
| `* → Opus` | original frequency and exact alignment | **yes** | 44 100 → 48 000 Hz; 8,000 → 8,0065 s |
| `con pérdida → sin pérdida` | nothing else, but he doesn't recover anything | **yes** | PCM accurate (`f5ddaa64…`); 64 KB → 706 KB |
| `MP3 → FLAC` to 24 bits | *nothing; space is wasted* | **no** | 398 KB instead of ~104 KB, no information added |
| container remux | no pixel; change time marks | — | `framemd5` complete difference (1/15360 → 1/1000); the hash by frame is identical |
| `CSV → JSON` | the types: everything remains as a chain | **yes** | `"1"` and no `1` is correct except for inference |
| `CSV con BOM → *` | nothing if you read with `utf-8-sig` | **no** | with `utf-8` the key goes out like a dry one `"﻿id"`. **Failure** |

**How to read it for the graph.** The marked rows “inevitable = yes” are intrinsic cost of the edge: FileX must assign a weight and warn the user, but it cannot avoid them. The marked “no” is cost that a good engine puts to zero — and therefore the exact site where FileX can win SnapOtter and ConvertX without being faster, only being more correct.

---

## 5. Not evaluated with the engines present

I didn't install anything. These conversions need absent engines and they are explicitly out of the reference:

| Conversion | Motor required |
|---|---|
| DOCX/XLSX/PPTX/ODT ↔ PDF | LibreOffice (`soffice`) |
| Markdown/HTML/DOCX ↔ document | Pandoc |
| EPUB/MOBI/AZW3 ↔ others | Calibre (`ebook-convert`) |
| SVG → PNG/PDF with labelling | Inkscape or resvg |
| PDF scan → PDF with text layer (OCR)) | Tesseract u ocrmypdf |
| Linearized PDF / repaired / encrypted | qpdf |
| image → image with libvips | vips |

About the OCR: `patologico_escaneado.pdf` and `escaneado_d1/d2/d3.pdf` what is established is his **status of departure**: all four of them have **0 removable characters**. When there's an OCR engine, that's the point of comparison.

About qpdf: Ghostscript `pdfwrite` partially covers the recompression of PDF (and covers it well: identical text), but not the linearization or encryption.

---

## 6. Errors and listings found

None of the 39 conversions failed (`bench/salidas-referencia/logs/`) they're empty except for the progress of FFmpeg **no** are faults and that you need to know how to ignore when automating:

1. `[opus @ …] Error parsing Opus packet header` — he's giving it up `ffprobe -count_frames` about WebM with Opus audio. It does not affect the photogram count or the file.
2. `not matching timebases found between first input: 1/16000 and second input 1/1000` — it emits the filter `psnr` when comparing a remux with its origin. The resulting PSNR (∞) is correct.

And a limitation of the measuring tool: **`magick compare -metric SSIM` returns 0 for identical images** in this build by ImageMagick 7.1.2, I mean, he behaves like a dissimilarity, not like SSIM. `PSNR` (120 = identical) and `RMSE` (0 = identical) they behave as expected and are those who support all the figures in this report.

---

## 7. How to use this

**To evaluate a competitor.** Cargo `referencia.json`, locating the equivalent order `ordenes[]`, compare the characterization of its output against the corresponding entry `salidas[]` and evaluate the rules of `reglas_regresion` a rule of severity `fallo` that doesn't happen is an attributeable defect `informativo` that doesn't happen is an inevitable loss and doesn't count.

**For FileX regressions.** The 46 rules are executable as the ones with severity `fallo` integration should be blocked; integration `aviso` should generate a report.

**The toughest invariants**, those that are worth as exact assertions:

```
PCM sin pérdida  : b1cdfb164f2319cd862dbf24a43679e5   (trivial.wav ≡ tipico.flac)
PCM de mp3       : f5ddaa6410d81575bcdcc6b5b3a8f59b   (tipico.mp3 → wav)
PCM del mp4      : d0bd638ebac7…                      (tipico.mp4 0:a:0 ≡ m4a copiado)
texto del PDF    : be5a29a812723da8…                  (tipico_texto.pdf ≡ pdfwrite)
fotogramas mp4   : 6b48c50b0440bb586707990b8c81c199   (tipico.mp4 ≡ remux mkv)
fotogramas mkv   : acb2518c6349917fa87facf3a0ad430d   (2pistas.mkv ≡ remux mp4 copy)
valores del CSV  : cf4cc37f35c9c045…                  (origen ≡ normalizado)
pistas de audio  : patologico_2pistas.mkv = 2, y deben seguir siendo 2
16 bits          : patologico_16bit.tif → PNG debe dar %z = 16 y RMSE 0
```
