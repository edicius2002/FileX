# FileX output verification and fidelity metrics

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/verificador-fidelidad.md)

**Date:** 21 August 2026
**Object:** close the four PENDING `bench/coste-verificacion.md` §1.4 — `min(alfa)` in process, the rules of fidelity of `referencia.json`, the threshold `txtwrite` and the two blind spots of the §7.
**Delivery:** this report, `bench/scripts/verificador.py` and the raw data in `bench/salidas-verificacion-fidelidad/`.

> Each statement is marked **MEASURED** or **PENDING**.
> Nothing that had been rewritten: they are 1.542 lines **added** and 10 replaced (functional statements and CLI). The four-point contract follows byte a byte where it was.

---

## 0. The six lines that matter

1. **`min(alfa)` you don't need to decode the image: you need to decode *the alpha channel*.** **MEASURED.** In process, the worst case imaginable — a PNG 1920×1080 **RGBA 16 entirely opaque bits**, which forces to go through it whole—is hard to **66,0 ms** compared with the **734,6 ms** of `magick -format "%[fx:minima.a]"` that documented `coste-verificacion.md`, and compared with the **376 ms** that gives the same order remedated today. The best case (actual transparency in the front rows) costs **0,23 ms**: **×226**.
2. **In 7 of the 12 measured cases not read a single pixel.** **MEASURED.** A PNG without `tRNS` no alpha channel, a JPEG, a WebP with loss without `ALPH`, A TIFF without `ExtraSamples`: the header decides, in **0,05–0,17 ms**, up to **×13.569** compared with `magick`.
3. **Covering WebP cost a complete VP8L decoder: 437 lines.** **MEASURED.** The alpha plane of a loss WebP is encoded as an image without loss VP8L (Huffman + color cache + backward references + four transformations). There is no shortcut. AVIF, TIFF compressed and GIF **returns “non-evaluable»**, for the written reason.
4. **The fidelity costs 1.100 times more than the contract and you have to get it out of the hot road.** **MEASURED.** The 53 outputs: **28.858 ms** compared with fidelity **26,1 ms** about the contracts 39 orders of the gold standard, fidelity is the **38,5 %** the cost of converting; the contract remains the **0,032 %**.
5. **The two blind spots are closed, and one of them is free.** **MEASURED.** `alpha_png-to.jpg` flat on black is detected with **a** invocation of `magick` read **a pixel** (25,9 ms). The generic palette of `trivial_mp4-to-naive.gif` detected **in process, in 0,18 ms**, because a generic palette is a regular grid and an calculated one on the clip is not.
6. **There's still a 0 false positives on 53 gold standard outputs**, with both engines and in the three alpha configurations. **MEASURED.** And now, without `min(alfa)`, **11 of the 53 declared `ok_parcial`** instead of approved: the verifier says when he does not know.

---

## 1. `min(alfa)` in process — the expensive case, solved

`min(alfa)` is **the only data of the contract that requires decoding pixels**. It needs the rule I2 and with her the pitfall is not 1 of the project: `corpus/imagen/tipico.png` **declares** channel alfa and it is **entirely opaque**, so demanding that it be preserved would be a false positive. The prototype would dodge it by injecting it from the characterization of the entry.

### 1.1 How: Two observations that change the cost of order

**((a) The alpha channel can be rebuilt without touching R, G and B.** PNG filters (RFC) 2083 §6) operations **byte a byte with displacement `bpp`**: the byte *i* of a row only depends on bytes with **the same residue module `bpp`** in that row and in the previous one. Therefore the alpha lane —1 each 4 bytes in RGBA 8 bits, 2 each 8 in RGBA 16— the filter is removed **separately**, with Paeth included `tipico.png` that's reading 4,1 MB lane instead of 16,6 MB of pixel.

**(b) “This line is 100 % opaque” decides without rebuilding anything.** If the previous row is all `0xFF`, the alpha lane **filtered** of a row opaque has a fixed form that depends only on the type of filter:

| filter | first byte | other | why |
|---|---|---|---|
| 0 None | `0xFF` | `0xFF` | `recon = filt` |
| 1 Sub | `0xFF` | `0x00` | `recon = filt + izq` |
| 2 Up | `0x00` | `0x00` | `recon = filt + arriba` |
| 3 Average | `0x80` | `0x00` | `recon = filt + (izq+arriba)>>1` |
| 4 Paeth | `0x00` | `0x00` | the predictor of Paeth with `a=b=c=255` gives 255 |

*(in the front row, with the "previous" to zeros, the table is `(255,255) / (255,0) / (255,255) / (255,128) / (255,0)`)*

The check is **`lane[0] == b0 and lane[1:] == bytes([resto])*(n-1)`**: two bytes comparisons in C, not a loop in Python **exactly**, non-heuristic: the pattern is fulfilled if and only if the row is opaque. As soon as it fails — there is real alpha — it goes down to the slow lane with the previous known row (`0xFF`), it is truly rebuilt and **short on the first non-opaque pixel**.

The result is that the cost of the worst case is practically **the decompressed**: the floor `zlib` on the 16,6 MB `tipico.png` is **47,2 ms** of the **66,0 ms** totals (**72 %**). There's not much left to optimize without leaving Python.

### 1.2 What formats cover — **MEASURED**

| Format | Via | Exact? | Note |
|---|---|---|---|
| PNG without alpha or `tRNS` (ct 0/2/3) | head | yes | not read a single pixel |
| PNG RGBA / gray+alpha, 8 and 16 bits | alpha lane | **yes** | fast lane + early cut |
| PNG pallet with `tRNS`, 8 bits | table `translate` on indexes | **yes** | `bytes.translate` + `min` in C |
| PNG pallet with `tRNS`, 1/2/4 bits | table on the packing byte | **yes** | the fill bits of the last cell are masked |
| PNG with `tRNS` key color (ct 0/2) | — | **Cannot be evaluated** | no alpha channel: it requires comparing the value of each pixel |
| PNG intertwined (Adam7) | — | **Cannot be evaluated** | not implemented |
| WebP with loss without loss `ALPH` | head | yes | there's no alpha |
| WebP without loss (VP8L) with `alpha_is_used=0` | VP8L header | yes | the encoder puts that bit to 0 only if all the alphas are worth 255 |
| WebP with `ALPH`, compression 0 | raw + defiltrated plane | **yes** | filters none/horizontal/vertical/gradient |
| WebP with `ALPH`, compression 1 | **decoder VP8L** | **yes** | alpha plane goes on the green channel of a VP8L image |
| WebP without loss (VP8L) with alpha | **decoder VP8L** | **yes** | Complete ARGB |
| WebP animated | — | **Cannot be evaluated** | not implemented |
| JPEG, BMP | definition of the format | yes | they don't admit alpha |
| TIFF without `ExtraSamples` | `SamplesPerPixel` | yes | |
| TIFF with `ExtraSamples` | — | **Cannot be evaluated** | demands to decompress the bands and undo the predictor |
| AVIF / HEIF | — | **Cannot be evaluated** | alpha plane is a flow AV1/HEVC: full video decoder |
| GIF | — | **Cannot be evaluated** (with cota) | the CGE **declares** a transparent index; know if **uses** demands to unzip the LZW |

**«Not Evaluational» is an answer, not a failure.** It is returned with `evaluable: false` and `motivo`, spreads to the `cobertura` of the point 4 and convert the verdict into `ok_parcial`. A verifier that would return `alfa_min = 1.0` («I did not see transparency») where he did not actually see the failure of the `markitdown-mcp`.

The GIF is also returned `cota_alfa_min: 0.0` as information, **but not as a measure**: «declares it is not “has”».

### 1.3 Cost — **MEASURED** (median n=9, tag `limpia`)

| Case | File | In process | `magick` | Factor | Via |
|---|---:|---:|---:|---:|---|
| PNG 1920×1080 RGBA16 OPCW (short case) | `tipico.png` (42.855 B) | **66,03 ms** | 376,3 ms | **x5,8** | alpha lane (2 each 8 bytes) |
| PNG 200×200 palette+tRNS with real alpha (best case) | `alpha.png` (2.780 B) | **0,23 ms** | 47,5 ms | **x226,1** | palette+tRNS |
| PNG 4000×3000 RGB16 without alpha | `16bit_tif-to-d16.png` (59,0 MB) | **0,09 ms** | 1.194,1 ms | **x13.569** | head |
| PNG 64×64 palette 1 bit without alpha | `trivial.png` (316 B) | **0,15 ms** | 39,1 ms | **x289,5** | head |
| PNG 200×200 palette+tRNS (salidated) | `alpha_png-to.png8.png` (2.780 B) | **0,21 ms** | 48,0 ms | **x211,5** | palette+tRNS |
| WebP with alpha-loss | `tipico.webp` (12.796 B) | **0,10 ms** | 208,1 ms | **x1.945** | head |
| WebP with loss + ALPH without loss (VP8L) | `alpha_png-to.webp` (2.496 B) | **8,01 ms** | 44,3 ms | **x5,4** | ALPH compressed without loss (VP8L) |
| WebP without loss (VP8L) without alpha | `trivial_png-to-lossless.webp` (42 B) | **0,13 ms** | 36,1 ms | **x340,9** | VP8L header (alpha_is_used=0) |
| JPEG (the format does not support alpha) | `tipico_png-to.jpg` (40.963 B) | **0,07 ms** | 194,4 ms | **x4.861** | format does not support alpha |
| AVIF with alpha (not evaluated in process) | `alpha_png-to.avif` (1.670 B) | **0,05 ms** | 53,4 ms | **x620,7** | **Cannot be evaluated** |
| TIFF 16 bits without alpha | `patologico_16bit.tif` (68,7 MB) | **0,17 ms** | 797,8 ms | **x6.282** | ExtraSamples/SamplesPerPixel |
| GIF with transparency declared | `trivial_mp4-to-palette.gif` (595,6 KB) | **0,08 ms** | 1.772,8 ms | **x23.326** | graphic control block |

| File | `min(alfa)` in process | `magick %[fx:minima.a]` | Truth `referencia.json` |
|---|---|---|---|
| `tipico.png` | 1,00 | `1` | `alfa_min_max` = `1 / 1` → **match** |
| `alpha.png` | 0,00 | `0` | `alfa_min_max` = `0 / 1` → **match** |
| `16bit_tif-to-d16.png` | 1,00 | `2.7431e+303` | without alpha: 1,0 |
| `trivial.png` | 1,00 | `2.7431e+303` | without alpha: 1,0 |
| `alpha_png-to.png8.png` | 0,00 | `0` | `alfa_min_max` = `0 / 1` → **match** |
| `tipico.webp` | 1,00 | `2.7431e+303` | without alpha: 1,0 |
| `alpha_png-to.webp` | 0,00 | `0` | `alfa_min_max` = `0 / 1` → **match** |
| `trivial_png-to-lossless.webp` | 1,00 | `2.7431e+303` | without alpha: 1,0 |
| `tipico_png-to.jpg` | 1,00 | `2.7431e+303` | without alpha: 1,0 |
| `alpha_png-to.avif` | **cannot be evaluated** | `0` | `alfa_min_max` = `0 / 1` → **declared non-evaluable** |
| `patologico_16bit.tif` | 1,00 | `2.7431e+303` | without alpha: 1,0 |
| `trivial_mp4-to-palette.gif` | **cannot be evaluated** | `100000000000000000000000000000000000000000000000000000000000` | declared non-evaluable |

Notes:

- **The 734,6 ms `coste-verificacion.md` §1.4 are not reproducible today as**: same order 376 ms at this session. The family of equivalent orders goes from 369 ms (`-alpha extract -format "%[fx:minima]"`) to 1.309 ms (`identify -verbose`), n=9. The two figures are reported and the counter-remeasure factor is calculated, which is the conservative.
- **`magick` gives `2.7431e+303` when there is no alpha channel** (representation Q16-HDRI of "without alpha" and **`1e59` on a GIF**. It is not a usable value without postprocess; the reader in process returns `1.0` with `tiene_alfa: false`.
- The calculated value in process **matching `referencia.json` in the 8 cases with reference truth** (`alfa_min_max`), including `alpha.png` = 0 and `tipico.png` = 1.
- The VP8L decoder was also validated against seven WebPs generated on purpose `-define webp:lossless=true`, `-quality 60`, `webp:alpha-compression=0`, `webp:alpha-filtering=2` and odd dimensions (137×91): **min(alpha) identical to `magick` in the seven**.
- The table `kCodeToPlane` of VP8L (120 flat codes) **it was not copied: it is generated** ordering the displacements `(dx, dy)` by euclid distance. Coincided with the libwebp in the 120 entries — checked.

### 1.4 Where to put it: once for **input**, never by output — **MEASURED**

Calculate `min(alfa)` of the entrance for the 53 outputs costs **320,9 ms**, and alone 11 of the 53 but there's only one **two inputs** image with alpha in the corpus, and produce 11 outputs between the two:

| Input | Outputs that produce | Piss off once | Cost paid for output |
|---|---:|---:|---:|
| `tipico.png` (1920×1080 RGBA16, opaque) | 5 | 66,0 ms | 5 × 66,0 ms |
| `alpha.png` (200×200 palette+tRNS) | 6 | 0,23 ms | 6 × 0,23 ms |
| **total** | **11** | **66,3 ms** | **320,9 ms** |

**Cachear per hash of content divides the cost per 4,8.** It's exactly the recommendation not 3 of the §4 of `coste-verificacion.md`, now with the figure: `min(alfa)` in process **no** belongs to the hot road by output; it belongs to the characterization of the entrance.

That's why `sondear()` **never** I'll calculate it by default: `--alfa` in the CLI, `alfa=True` in `verificar()`.

---

## 2. The rules of fidelity

`referencia.json` define **46 rules of regression**. The contract `PLAN-ORQUESTADOR.md` §4.2 plus the point 4 the ones that were decided with the headers, the ones that were missing are the ones that demand **compare pixels or samples**.

### 2.1 What's implemented

| Rule | What a check | How | Severity |
|---|---|---|---|
| **I3** | the flattening of a non-trivial alpha goes over **white**, not on black | `min(alfa)` **in process** locates the first pixel 100 % transparent entry; **a** invocation of `magick` read that pixel at the output | warning |
| **I6** | conversion without loss declared → identical pixels | `magick compare -metric RMSE` == 0 | failure |
| **I7** | conversion with loss → PSNR ≥ 40 dB | `magick compare -metric PSNR` | warning |
| **I8** | grafism to a destination that admits without loss | origin of pallet + destination WebP/AVIF with loss (in process) | warning |
| **V6** | remux without recodifying → hah **by pixel** identical | md5 of the last column `ffmpeg -f framemd5` | failure if requested `-c copy` |
| **V8** | recodification → PSNR luminance ≥ 40 dB | `ffmpeg -lavfi psnr` | warning |
| **V9** | GIF palette is calculated on the clip | **in process**: is the color table a regular grid? | warning |
| **A4** | chain without loss → PCM identical bit to bit | `ffmpeg -f md5 -c:a pcm_s16le` | failure |
| **A5** | extract audio with `-c:a copy` → Identical PCM | like, against the embedded track | warning |
| **P2** | PDF → PDF retains the text | sha256 of the text `gs -sDEVICE=txtwrite` | failure |
| **P6** | «text» = **≥ 10 characters**, no > 0 | count on `txtwrite` | information |

**Unused `-metric SSIM`.** In this build (`ImageMagick 7.1.2-21 Q16-HDRI`) returns **0 for identical images**: behaves as a dissimilarity, not as a similarity. **MEASURED.**

**You don't look at the file size in any rule.** The GIF of generic palette weighs a 35 % *less* that's good (395 KB versus 610 KB) precisely because it discards color. V9 look at the palette, not bytes.

### 2.2 Individual coste — **MEASURED** (median≥9, `limpia`)

| Rule | Case measure | Median | Compared with the contract (0,37 ms) | Sonda |
|---|---|---:|---:|---|
| I3 | color of the flattening: `magick` reading **a pixel** (JPEG 200×200) | **25,93 ms** | x70 | `magick` |
| I6 | RMSE, PNG palette 200×200 | **33,47 ms** | x90 | `magick` |
| I6 | RMSE, TIFF 72 MB versus PNG 61 MB (4000×3000, 16 bits) | **1.405,00 ms** | x3797 | `magick` |
| I7 | PSNR, 1920×1080 | **306,91 ms** | x829 | `magick` |
| I7 | PSNR on white, 200×200 (two compositions in the same order) | **39,39 ms** | x106 | `magick` |
| V9 | **GIF palette, IN PROCESS** | **0,18 ms** | x0,48 | **in process** |
| V6 | `framemd5` of trivial.mp4 (540 KB, 90 frames) | **129,18 ms** | x349 | `ffmpeg` |
| V6 | `framemd5` of tipico.mp4 (16 MB, 600 frames) | **3.052,32 ms** | x8250 | `ffmpeg` |
| V8 | PSNR video 640×360 (trivial → webm) | **121,34 ms** | x328 | `ffmpeg` |
| V8 | PSNR video 1920×1080 (typical → webm), n=5 | **1.753,62 ms** | x4740 | `ffmpeg` |
| A4 | md5 of PCM (WAV) 706 KB, 8 s) | **51,09 ms** | x138 | `ffmpeg` |
| A4 | md5 of PCM (FLAC) 104 KB, 8 s) | **37,65 ms** | x102 | `ffmpeg` |
| A5 | md5 of PCM track MP4 of 16 MB | **55,46 ms** | x150 | `ffmpeg` |
| P6 | `txtwrite` about a PDF text (3 KB) | **174,80 ms** | x472 | `gs` |
| P6 | `txtwrite` about a PDF raster (6 KB) | **199,64 ms** | x540 | `gs` |
| P6 | `txtwrite` about a scanned PDF (8,5 MB) | **316,02 ms** | x854 | `gs` |
| **CONTRATO** | **the four points, in process (reference)** | **0,37 ms** | x1 | - |

**The reading:** safe V9, **every rule of fidelity costs between 70 and 8.200 sometimes the full contract**. The only one who pays without thinking about it is V9, because she's the only one who doesn't launch a process.

### 2.3 Data-justified exceptions

`coste-verificacion.md` §7 avisaba: the first version of the contract, written from the specification, gave **9-10 false positives (17-19 %)**. With the rules of fidelity it has happened the same. These are the six corrections that were needed, each with the fact that motivates it:

| # | Positive phony | Cause | Correction | Lines |
|---|---|---|---|---|
| 1 | `alpha_png-to-flat.jpg` gives **1,9 dB** PSNR | a RGBA was compared against an RGB: transparent input pixels do not have a defined color | compose **both sides on white** when one has alpha and the other does not. Play the gold standard figures: AVIF 38,78 dB and WebP 43,87 dB, exact | 12 |
| 2 | `alpha_png-to-flat.jpg`, already composed, da **35,5 dB** < 40 | the threshold 40 dB I7 it's calibrated **«for photography»** (note of the rule itself); `alpha.png` it's a graphism 210 colors with hard edges | if the origin is **of pallet** (exact and ongoing indication: `color type 3` of the PNG), the fall is declared `informativo` on the occasion. **With floor 20 dB**: `alpha_png-to.jpg` gives 0,70 dB because it's flattened on black, and that **yes** it's a find | 8 |
| 3 | `16bit_tif-to.jpg` gives **35,3 dB** and `16bit_tif-to.webp` **34,8 dB** | one entrance 16 amounted bits 8 has a PSNR roof that does not depend on the engine: the PNG itself 8 bits, impeccable conversion, stays in 59,0 dB | exception if the depth of origin > 8 bits and PSNR ≥ 30 dB | 3 |
| 4 | `alpha_png-to.avif` gives **39,8 dB** < 40 | `referencia.json` → `perdidas`: *«AVIF compresses alpha plane with loss even an alpha 100 % opaque degrades to 71,4 dB»* | exception for AVIF/HEIF when entry has alpha | 3 |
| 5 | `tipico_mp3-to.flac`: **A4 failure**, PCM does not match | FFmpeg writes FLAC to **24 bits** (rule A6, «inflated depth»: `tipico.mp3` → `f5ddaa64…` in s16; its FLAC → `984b4619…`. The information is preserved; what changes is round when measuring | if fate is without loss **and** its depth exceeds the actual origin (16 if the origin is with loss), it goes down `aviso` with that explanation | 12 |
| 6 | `tipico_mp4-to.mkv`: **A4 failure** in a remux `-c copy` | the *edit list* of MP4 cut the AAC encoder delay and **Matroska cannot express it** | when declared `copia`, it is checked **exactly**: the PCM of both is turned and looks if one is a suffix of the other. **Measured: `b[2048:] == a` byte a byte — 512 samples *priming*, not one more.** Becomes `informativo` with the number of samples | 30 |

And two corrections to the dispatch, not the threshold:

| # | Symptom | Correction | Lines |
|---|---|---|---|
| 7 | **V9 never executed**: a GIF is category `imagen` for the probe, and V9 unpaid by category | unpack V9 by the **target** (`gif`), not by the output category | 3 |
| 8 | `tipico_texto_pdf-to-p1.jpg` marking I3 as “not covered» | A PDF has no alpha channel to flatten: I3 only applies if **input** it's an image | 3 |

**Summa: 74 exception lines justified by data.** None of them are deductible reading `referencia.json`; **all** they ran against the gold standard. It's the same percentage as in the contract: **the 4,8 % of the 1.542 lines added**, to get off 6 false positives to 0.

---

## 3. The separation contract / fidelity

This is the design delivery **three** groups, not two, because `min(alfa)` it doesn't fit in either of us.

### 3.1 The three groups

| Group | When is it running | What's included | Cost by file | Ratio versus convert |
|---|---|---|---:|---:|
| **A — Contract** | **always**, in series, in the same thread that made the conversion | points 1-4 of §4.2 + «order compared with the obtained»; V9 (GIF palette) | **0,37 ms** | **0,032 %** (the 39 orders) |
| **B — Input characterization** | **once per entry**, cacheada por hash de contenido | `min(alfa)` in process | **0,23–66,0 ms** per entrance with alpha; **0,05–0,14 ms** if he doesn't have it | 0,089 % |
| **C — Fidelity** | **under demand** or in the **regression suite**, never in the interactive lot | I3, I6, I7, I8, V6, V8, A4, A5, P2, P6 | **207 ms** (median of the 39 evaluation outputs) | **38,5 %** |

On the **53 gold standard outputs** passed:

| Group | Total | Compared with the contract | Facing to convert (74,9 s) |
|---|---:|---:|---:|
| A — Contract, in process, in series | **26,1 ms** | ×1 | **0,032 %** |
| A + V9 (just the 2 GIF) | **26,5 ms** | ×1,01 | 0,035 % |
| B — `min(alfa)`, cacheado per entrance | **66,3 ms** | ×2,5 | 0,089 % |
| B — `min(alfa)`, paid for output (what **no** you have to do it) | 320,9 ms | ×12,3 | 0,43 % |
| **C — Full Fidelity** | **28.858 ms** | **×1.106** | **38,5 %** |

### 3.2 How each group is invoked — reproduced without reading the code

The three groups are three different invocations `bench/scripts/verificador.py`, and **each returns his own verdict and his own coverage**. `python verificador.py --help` describes them.

**Group A — contract.** It's the default mode: there's no flag to activate it.

```
python bench/scripts/verificador.py \
    --salida bench/salidas-referencia/imagen/alpha_png-to.jpg \
    --entrada corpus/imagen/alpha.png --destino jpg
```
```
CONTRATO (grupo A)     OK_PARCIAL bench/salidas-referencia/imagen/alpha_png-to.jpg
  [p4 I2 informativo] se descarta el canal alfa y min(alfa) de la entrada no
                      esta calculado: la regla I2 no es evaluable
  cobertura: PARCIAL (sin cubrir: 4_alfa)
  ms: {'total': 0.62, 'logica': 0.06}
```

Verdict: `ok` / `aviso` / **`ok_parcial`** / `fallo`. Here it comes `ok_parcial` **intentionally**: without group B, it is not known if the alpha of the entrance was trivial, and that is not given for good.

**Group B — characterization of the entrance.** Two forms: the loose data, or integrated into the contract with `--alfa`.

```
python bench/scripts/verificador.py --alfa-min corpus/imagen/alpha.png
```
```json
{"formato": "png", "evaluable": true, "exacto": true, "tiene_alfa": true,
 "alfa_min": 0.0, "primer_transparente": [0, 0], "filas_leidas": 1,
 "via": "paleta+tRNS", "ms": 0.236, "alfa_no_trivial": true}
```

```
python bench/scripts/verificador.py --salida … --entrada … --destino jpg --alfa
```
```
CONTRATO (grupo A)     OK         …/alpha_png-to.jpg
  [p4 I2 informativo] jpg no admite alfa: perdida inevitable
  cobertura: completa
  ms: {'alfa': 0.295, 'total': 0.924, 'logica': 0.073}
```

With `--alfa` the verdict rises `ok_parcial` to **`ok`** and the coverage goes to full: the rule I2 it is already evaluationable 0,30 ms over `alpha.png` and 66 ms over `tipico.png`. `--exacto` (only with `--alfa-min`) force the complete route to give the exact minimum instead of cutting on the first non-opaque pixel.

**Group C — fidelity.** `--fidelidad` A and C run and print **the two blocks**; `--solo-fidelidad` runs only C.

```
python bench/scripts/verificador.py \
    --salida bench/salidas-referencia/imagen/alpha_png-to.jpg \
    --entrada corpus/imagen/alpha.png --destino jpg --alfa --fidelidad
```
```
CONTRATO (grupo A)     OK         …/alpha_png-to.jpg
  [p4 I2 informativo] jpg no admite alfa: perdida inevitable
  cobertura: completa
  ms: {'alfa': 0.295, 'total': 0.924, 'logica': 0.073}

FIDELIDAD (grupo C)    AVISO      …/alpha_png-to.jpg
  [pF I3 aviso] APLANADO SOBRE NEGRO: el pixel (0,0), 100 % transparente en la
                entrada, sale negro  esperado=srgb(255,255,255) obtenido=srgb(0,0,0)
  [pF I7 aviso] PSNR por debajo del umbral (sobre blanco)  esperado=>= 40,0 dB
                obtenido=0,704711
  cobertura: completa
  ms: {'I3': 33.235, 'I7': 36.136, 'total': 69.903}
```

And the GIF, with the real order (`escala` and `fps` **yes** they asked, so the contract doesn't protest the mayoral):

```
python bench/scripts/verificador.py \
    --salida bench/salidas-referencia/video/trivial_mp4-to-naive.gif \
    --entrada corpus/video/trivial.mp4 --destino gif \
    --params '{"escala":320,"fps":12}' --solo-fidelidad
```
```
FIDELIDAD (grupo C)    AVISO      …/trivial_mp4-to-naive.gif
  [pF V9 aviso] PALETA GENERICA: la tabla de color es una rejilla regular
                (8x8x4), no se calculo sobre el clip
  cobertura: completa
  ms: {'V9': 0.146, 'total': 1.239}
```

**The two verdicts are separated on purpose and do not mix.** In the first example the contract says `OK` —the conversion delivered exactly what was requested: a JPEG 200×200, and JPEG does not admit alpha—and fidelity says `AVISO` —he gave it flat on black: *«you gave me what I asked?»* and *«how much is it like what was there?»*. Hanging them in a single verdict would require the C group to be paid to respond to the first.

What **yes** is common: the **output code is 1 if either of the two groups gives `fallo`**, to serve in a regression suite.

For a lot, `--lote trabajos.json` respect `--alfa` and `--fidelidad` and blow everything in JSON; it's what you use `bench/salidas-verificacion-fidelidad/medir_fid.py`.

*(Corporal corrected after review: `--fidelidad` **yes** the group C was running, but the plain text printer only turned the contract findings and block C only appeared with the `--json`. Now the two blocks are always printed, each with his verdict, his coverage and his times; and `--help` documents the three groups with one example per group.)*

### 3.3 The decision-making rule

1. **Group A always runs.** It's the differencer 1 and it's still costing 0,032 % nothing added here enters him except V9, which costs 0,18 ms and closes a blind spot.
2. **Group B runs once per entry, in characterization, and is cachea with the hash of content.** Never by way. If the orchestrator doesn't have it, the point 4 returns `ok_parcial` with `4_alfa: false` — **no** default.
3. **Group C does not run in conversion.** Run:
   - in the **regression suite** (IC), where 29 seconds to 53 files are irrelevant;
   - **under explicit demand** the user (“check the fidelity of this conversion”), where the user already knows that he will expect;
   - **never** in a lot of 500 files.
4. **When the C group doesn't run, it doesn't pretend to have run.** `verificar_fidelidad()` has its own verdict and its own `cobertura`; `verificar()` he never calls it (§3.2).

### 3.4 The argument in a sentence

**The contract responds “Did you give me what I asked for?” and costs the 0,032 % to convert. Faithfulness responds “how much does it look like what was there?” and costs the 38,5 %.** They are different questions with different budgets, and putting them in the same function is exactly the mistake that would make the differentiator not 1 FileX in its greatest performance problem.

---

## 4. The threshold `txtwrite`

`referencia.json` rule P6: *«The threshold of "have text" must be ≥ 10 printable characters: `txtwrite` emits garbage 1-3 characters in PDF purely rasterized»*. Implemented and measured on 9 PDF available.

| PDF | Bytes | Characters of `txtwrite` | Sample | Text with threshold `>0`? | With threshold `>=10`? | Cost |
|---|---:|---:|---|---|---|---:|
| `tipico_texto.pdf` | 3.219 | **105** | `FileX - documento de p` | yes | **yes**| 179,3 ms |
| `trivial.pdf` | 6.356 | **0** | `` | no | no | 172,2 ms |
| `patologico_escaneado.pdf` | 8.555.521 | **0** | `` | no | no | 297,4 ms |
| `escaneado_d1.pdf` | 84.653 | **0** | `` | no | no | 189,9 ms |
| `alpha_png-to.pdf` | 6.111 | **2** | `FX` | yes | no | 191,3 ms |
| `tipico_png-to.pdf` | 17.153 | **0** | `` | no | no | 207,4 ms |
| `tipico_jpg-to.pdf` | 89.885 | **0** | `` | no | no | 212,5 ms |
| `tipico_texto_rasterizado.pdf` | 8.689 | **0** | `` | no | no | 181,4 ms |
| `tipico_texto_pdf-to-gs.pdf` | 3.291 | **105** | `FileX - documento de p` | yes | **yes**| 178,5 ms |

**The case that justifies the threshold: `alpha_png-to.pdf` returns `'FX'` — 2 characters — and it doesn't have a real text.** With a threshold `> 0` to be declared “conserve text» **1 of the 9 PDF (11 %)** that he doesn't have it `≥ 10` there is no mistake: the two PDFs with a real text layer give 105 each and the remaining seven give 0 or 2. **MEASURED.**

**Cost: 172,2–297,4 ms**, median 179,3 more about a PDF 3 KB — consistent with «~180 ms” he estimated `coste-verificacion.md`. Is **485× the full contract**, and that's why the contract continues to use `b"/Font" in datos` as a cheap and P6 lives in the C group.

**Ghostscript 10.07 Tesseract's got a crush on him** (`-sDEVICE=ocr`, `pdfocr8/24/32`) but no language data; there are `.traineddata` (`eng`, `osd`) in `C:\Program Files\Tesseract-OCR\tessdata` and it would take `TESSDATA_PREFIX`. **No exercise**: the OCR is not a rule of fidelity `referencia.json`, it's a conversion, and `referencia.json` the catalog **`no_evaluable`**. Remains **PENDING**.

---

## 5. Full reverification

### 5.1 The five documented bugs are still trapped — **MEASURED**

Data: `fallos.json`, `fallos.txt`. Every case against the two engines, now with `alfa=True`.

| # | Failure reproduced | Expected | In process | Cost | Subprocess | Cost |
|---|---|---|---|---:|---|---:|
| 1 | PNG delivered with extension `.avif` | failure | **FAILURE** ✔ | 71,61 ms | **FAILURE** ✔ | 422,83 ms |
| 2 | loses an audio track (`ffmpeg` without `-map 0`, rc=0) | failure | **FAILURE** ✔ | 0,94 ms | **FAILURE** ✔ | 86,97 ms |
| 3 | degradation 16 to 8 bits without asking | failure | **FAILURE** ✔ | 0,50 ms | **FAILURE** ✔ | 465,56 ms |
| 4th | unsolicited re-size with bars | failure | **FAILURE** ✔ | 64,47 ms | **FAILURE** ✔ | 233,48 ms |
| 4b | *control*: the same JPEG → PNG without touching the geometry | ok | **OK** ✔ | 0,42 ms | **OK** ✔ | 115,13 ms |
| 5 | file for 0 bytes presented as success | failure | **FAILURE** ✔ | 0,78 ms | **FAILURE** ✔ | 40,37 ms |

**Zero discrepancies, with the two engines.** Case 4b (control) continues to give `ok`: there's no false positive induced.

### 5.2 Positive falsehoods on 53: **0**, in six configurations — **MEASURED**

Data: `contrato.json`. Full contract against the 53 gold standard outputs with the two engines × three modes of `min(alfa)`.

| Engine | Mode of `min(alfa)` | Outputs | **False positives** | False negatives | `ok_parcial` | Warnings | Cost of `min(alfa)` |
|---|---|---:|---:|---:|---:|---:|---:|
| process | injected from `referencia.json` | 53 | **0** | 0 | 0 | 3 | 0,0 ms |
| process | **calculated in process** | 53 | **0** | 0 | 0 | 3 | 320,9 ms |
| process | not available | 53 | **0** | 0 | 11 | 3 | 0,0 ms |
| subprocess | injected from `referencia.json` | 53 | **0** | 0 | 0 | 4 | 0,0 ms |
| subprocess | **calculated in process** | 53 | **0** | 0 | 0 | 4 | 321,1 ms |
| subprocess | not available | 53 | **0** | 0 | 11 | 4 | 0,0 ms |

- **`inyectado`**: `alfa_no_trivial` it's coming from `referencia.json`, as in the prototype. It is control: reproduces exactly the result of `coste-verificacion.md` §7 (0 FP, 3 notices in process and 4 with subprocesses).
- **`en_proceso`**: `alfa_no_trivial` it **calculator** with the new reader. **Same result, same full coverage.** The reader in process is interchangeable with the characterization of the gold standard.
- **`sin_alfa`**: not calculated or injected. **0 false positives equally, but 11 outputs pass to `ok_parcial`.**

The warnings are the same three of all time and all legitimate: `tipico_mp4-audio.flac` (A6, inflated depth), `tipico_png-to.pdf` and `tipico_jpg-to.pdf` (P7, 1 px → 1 pt). The room with subprocesses is the bitrate of `trivial_wav-to.m4a`.

### 5.3 Fidelity on the 53: **0 failures, 8 warnings** — **MEASURED**

Data: `fidelidad.json`, `fidelidad.txt`.

| Output | Rule | Finding | ¿Legitimate? |
|---|---|---|---|
| `alpha_png-to.jpg` | **I3** | «APLANED ON BLACK: the pixel (0,0), 100 % transparent at the entrance, black out» | **Yes — it's the blind spot not 1 of the §7 of `coste-verificacion.md`, now detected.** |
| `alpha_png-to.jpg` | **I7** | PSNR on white **0,70 dB** | Yes — it is the same finding by another way: the image flattened on black *is* different 20 dB prevents the excuse “is a graphism” from the tape. |
| `trivial_mp4-to-naive.gif` | **V9** | «GENERIOUS PALETE: The color table is a regular grid (8×8×4)» | **Yes — it's the blind spot not 2 of the §7 of `coste-verificacion.md`, now detected.** |
| `trivial_mp4-to.webm` | **V8** | PSNR luminance **29,63 dB** < 40 | Yes — note of the rule itself V8: *«synthetic trivial.mp4 falls 29,6 dB: hard edges punish VP9»*. Reproduced to decimal. |
| `alpha_png-to.avif` | **I8** | encoded graphism with loss in a destination that admits without loss | Yes — `perdidas`: *«Using loss encoding on graphism is a bad choice of engine»*. |
| `alpha_png-to.webp` | **I8** | same as above | Yes — same case. |
| `trivial_png-to.webp` | **I8** | same as above | Yes — rule note I8: *«thesless 42 B and 1 color; lossy q80 94 B and 2 colors»*. |
| `tipico_mp3-to.flac` | **A4** | the PCM does not match, with the inflated depth to 24 bits on a origin 16 actual | Yes — rule A6. `tipico.mp3` gives `f5ddaa64…`; your FLAC 24 bits, measured in s16, da `984b4619…`. Information is preserved; it changes round when measuring it. |
| `tipico_mp4-audio.flac` | **A5** | idem, aac → FLAC 24 bits | Yes — the same case A6, that the contract already marks as notice. |

**No notice is a false positive**: the eight are documented in `referencia.json` (`perdidas` or rule notes) or are the finding that you wanted to catch.

AND **14 of the 53 appear `ok_parcial` with empty coverage**, that is right: to a CSV, to a MP3 with loss or a PDF rastered from an image does not apply to **none** fidelity rule `referencia.json`. The verifier does not invent a check to say "good».

### 5.4 The two blind spots — **CERRADOS**

**1. `alpha_png-to.jpg` flat on black (reglazed) I3, warning).**

The current alpha reader returns, in addition to the minimum, **the coordinate of the first pixel 100 % transparent**: `(0, 0)` in `alpha.png`. A single invocation of `magick … -format "%[pixel:p{0,0}]"` read that pixel at the output:

| Output | Pixel (0,0) | Verdict |
|---|---|---|
| `alpha_png-to.jpg` (without `-background`) | `srgb(0,0,0)` | **notice: APLANADO ON BLACK** |
| `alpha_png-to-flat.jpg` (with `-background white`) | `srgb(255,255,255)` | ok |

Cost: **25,9 ms**. It discriminates perfectly between the bad conversion and the good of the gold standard itself. **MEASURED.**

**2. `trivial_mp4-to-naive.gif` with generic palette (reglance) V9, warning).**

No need to compare pixels. **A generic palette is a Cartesian product; an calculated on the clip is not.** The default FFmpeg palette is the grid 8×8×4 (R and G steps from 36, B steps from 85):

| GIF | different values per channel | product | ¿== 256 colors? | Verdict |
|---|---|---:|---|---|
| `trivial_mp4-to-naive.gif` | R 8, G 8, B 4 | **256** | **yes → grill** | **notice: GENERICAN PALETA** |
| `trivial_mp4-to-palette.gif` | R 134, G 120, B 127 | 2.042.160 | no | ok |

Cost: **0,18 ms, in process, reading `13 + 3n` bytes.** It's the cheapest check of the whole verifier after the signature. **MEASURED.**

*(Honest limitation: the criterion detects **regular grilles**. A generic palette that was not a grid — for example a padded "web-safe" or an inherited from another clip — would not be detected. That would require comparing pixels, and it would be a C group.)*

### 5.5 Coverage remains honest — **MEASURED**

Added a fifth key to `cobertura`: **`4_alfa`**. Applies `true` if (a) there is no entry, (b) the entrance has no alpha — there is nothing to check — or (c)) `min(alfa)` is known, calculated or injected. In any other case, the verdict `ok` degraded to `ok_parcial`.

The 11 outputs falling into `ok_parcial` without `min(alfa)` they're exactly the ones 11 whose entry declares alpha: 5 of `tipico.png` and the 6 of `alpha.png`. **The verifier distinguishes “comprovised and correct” from “I have not been able to check” also in the only rule that requires pixels.**

`verificar_fidelidad()` replicates the mechanism with its own coverage dictionary, rule-to-rule.

---

## 6. Implementation Cost — **MEASURED**

`git diff` on `bench/scripts/verificador.py`: **1.542 lines added, 10 replaced.** De 1.503 to 3.035 lines, **1.287 they're code** (without whites or comments).

| Block | Lines | Code | % of the added |
|---|---:|---:|---:|
| **VP8L Decoder** (bits LSB, canonical Huffman, color cache, references back, 4 transformations, 14 predictors) | **437** | 381 | 28,3 % |
| **`min(alfa)` in PNG** (alpha lane, row pattern opaque, palette+tRNS, lazy IDAT flow) | 281 | 220 | 18,2 % |
| **Fidelity** (external probes + 11 rules + orchestration) | 515 | 420 | 33,4 % |
| **`min(alfa)` on WebP** (ALPH, VP8L dispatch, `alpha_is_used`) | 104 | 83 | 6,7 % |
| ALPH Defilter, alpha despachador, GIF, TIFF | 116 | 104 | 7,5 % |
| Integration into the contract (`sondear`, `verificar`, coverage `4_alfa`, rule I2) + CLI | ~89 | ~79 | 5,8 % |

**The reading that matters:**

- **The 61 % of the added (938 lines) is to read pixels without external decoder.** It's the same pattern as in the original prototype, where the 53 % was reading headers. **Manufacturing access to the data is always the bulk; the rule logic is cheap.**
- **A single format —WebP — cost 437 lines**, the 28 % of the total, and only because its alpha plane is compressed with VP8L. It is the literal price of not returning “not evaluating” in the most common web image format.
- **The 11 rules of fidelity, with their probes, are 515 lines.** The pure logic of the rules (without the seven functions of external probe) are a few 300.
- **74 lines are exceptions justified by data**, the **4,8 %** in the original prototype were 85 lines, the 6,7 %. **The ratio is maintained: between the 5 and the 7 % of a verifier is the list of cases in which the specification lies.**

---

## 7. What's next **PENDING**

1. **`min(alfa)` AVIF/HEIF, TIFF compressed, GIF and PNG interlaced.** They return “not evaluated” with the motive. AVIF would require a decoder AV1 —out of discussion in process—; TIFF and GIF would require LZW/Deflate + predictor, which is yes approachable (estimation: 120-180 lines); Adam7 are some 40.
2. **The VP8L decoder scale badly.** A WebP without loss 1920×1080 **with** the o'clock would take the order 2,3 s in pure Python (measured on a opaque VP8L of that size **before** add the shortcut `alpha_is_used`). Below ~0,3 Mpx wins `magick`; as the shortcut covers the opaque case and the case with short real alpha soon, the problem is theoretical today, but it is there.
3. **`min(alfa)` with early cutting does not give the exact minimum.** With `exacto=False` (default mode) is cut in the first non-opaque pixel and returned `exacto: false`. For the rule I2 enough — only interested `< 1,0`—, but if any future rule would need the exact value, you have to ask `exacto=True` and pay the entire tour.
4. **V9 only detects regular grids** (§5.4).
5. **V2** (number of frames with `-count_frames`), **V5** (language and Title tags) and **D3/D6/D7** (exact content of the fields) remain unimplemented. The first three are cheap; D3/D6/D7 they're already covered in fact by D1/D2/D4 in the available corpus.
6. **OCR with Ghostscript's Embeded Tesseract** (§4).
7. **The 7 cases `no_evaluable` of `referencia.json`** (DOCX↔PDF, EPUB, SVG, OCR, qpdf, vips) remain unmotorized in this machine. **They haven't been good**: they have no way to verify.

---

## 8. Raw data index

Everything in `bench/salidas-verificacion-fidelidad/`.

| File | Contents |
|---|---|
| `medir_fid.py` | The measuring bank. Six subcommissions: `alfa`, `contrato`, `reglas`, `fidelidad`, `texto`, `fallos`. Imports the table 53 work `bench/salidas-verificacion/trabajos.py` and add the marker `copia` of the three orders with `-c copy`. |
| `alfa.json` / `alfa.txt` | `min(alfa)` compared with `magick`, 12 cases, median=9, with the floor `zlib`. **Source of the §1.** |
| `reglas.json` / `reglas.txt` | Unitary body of each rule of fidelity, median≥9. **Source of the §2.2 and the §3.** |
| `fidelidad.json` / `fidelidad.txt` | The 53 outputs by the rules of fidelity, with findings and cost per rule. **Source of the §5.3.** |
| `contrato.json` / `contrato.txt` | The 53 outputs by contract, 2 engines × 3 alpha modes. **Source of the §5.2.** |
| `texto.json` / `texto.txt` | The threshold `txtwrite` on 9 PDF. **Source of the §4.** |
| `fallos.json` / `fallos.txt` | The 5 documented failures, with the two engines. **Source of the §5.1.** |

**Methodology.** Midsize, never stockings=9 in all that is reported as unit cost (nn=5 on the 1080p video PSNR, n=15 in the reference contract). Heating before each batch. Tag `limpia`/`SUCIA` by a deterministic CPU witness measured before and after each batch; it is marked `SUCIA` if it deviates more from 20 %. **The GPU was not used or his lock was taken** (another agent had it). Machine: Windows 10, 12 cores, Python 3.11.9, FFmpeg/ffprobe N-121159, ImageMagick 7.1.2-21 Q16-HDRI, Ghostscript 10.07. Without new units: the verifier remains **Python Standard Library and Nothing More**.
