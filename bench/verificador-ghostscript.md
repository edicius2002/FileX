# Ghostscript pixel verification and OCR

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/verificador-ghostscript.md)

**Task V1.** Close two of the seven PENDING `bench/verificador-fidelidad.md` §7 —coverage `min(alfa)` in compressed TIFF, GIF and PNG intertwined, plus the fidelity rules **V2** and **V5**— and **exercise for the first time the Tesseract that Ghostscript 10.07 he's got compiled inside**.

**Date:** 21 August 2026, 07:20–09:40.
**Machine:** Windows 10, 12 cores, Python 3.11.9, Ghostscript 10.07, ImageMagick 7.1.2-21 Q16-HDRI, FFmpeg/ffprobe N-121159. **Without GPU and without asking for their lock** (I had it G1).
**No new units:** `bench/scripts/verificador.py` remains the standard library of Python and nothing else.
**Outputs:** `bench/salidas-verificador-gs/` (11 scripts, 20 `.json`, 15 `.txt` of OCR and
`MANIFIESTO.md`; 316 KB, all text — the 48 binaries, 21,6 MB, they're wiped out with their
`sha256` and its reproduction order).

> Each statement is marked **MEASURED** or **PENDING**.
> **Three other agents ran in parallel**; one of them (E1) measuring also on CPU §4 explains why that forced him to **change the noise witness**, and what happened before it did.

---

## 0. The nine lines that matter

1. **The three formats are covered and matched with `magick` in 36 of 36 comparable files.** **MEASURED.** TIFF (without compressing / LZW / Deflate / PackBits, with predictor,
   *chunky* and *plan*, 8 and 16 bits), GIF (decompressing the LZW) and PNG intertwined Adam7.
   AVIF/HEIF continues to say "non-assessable", which is the correct answer. *(§1)*
2. **Without the shortcut of "fila oaca", enlargement of the coverage would have made the verifier *slower than `magick`* in three cases.** **MEASURED.** The TIFF 1920×1080 RGBA16 opaque coast
   **479 ms** compared with 336 ms `magick`, and the equivalent PNG Adam7 **1 208 ms** compared with 413 ms. Translating the PNG trick not intertwined to the other two formats: **80,7 ms** and **66,3 ms**, ×4,1 and ×6,8 in favor. **This shortcut is not an optimization: it is the condition for coverage to be worthwhile.** *(§1.3)*
3. **The GIF no longer says "non-evaluable": 1,0, and he's right.** **MEASURED.** «Declaring a transparent index is not "used". The gold standard palette GIF declares it and its frame 1 not using it: `magick "…gif[0]"` also 1.
   About the entire file, instead, **`magick` returns `1e59`, an unusable number**;
   the reader in process gives the good answer in **12,3 ms** compared with **1 901 ms**. *(§1.4)*
4. **A pre-existing failure was found, and it was not cosmetic.** **MEASURED.** In PNG of palette 1/2/4 bits, the coordinate of the first transparent pixel returned the index **byte**, not the one **pixel**: with 2 bits per pixel, `(12,8)` published as `(3,8)`. That coord is the rule I3 use to read a pixel of the output with `magick`: **read another pixel**. Nobody saw it because `alpha.png`, the only entry with the alpha of the corpus, is
   8 bits. *(§1.5)*
5. **V2 is, with difference, the most expensive rule of the whole group C: Raise the suite of fidelity a 60,6 %.** **MEASURED.** `ffprobe -count_frames` **decodes the entire video**: 3 482 ms above a MP4 of 16 MB, **×10 240 contract**. On the 53 outputs, fidelity passes from
   **28 858 ms to 46 332 ms**, and **16 592 of those ms are only V2**. *(§2)*
6. **The two new rules discriminate: 5 of 5 in the faults manufactured**, including the exception of “the fps were asked to change». **MEASURED.** On the gold standard they never fail, and that **no** I showed that they served. *(§2.3)*
7. **False positives remain 0, and the 5 documented failures remain trapped 12 of 12.** **MEASURED.** Six contract configurations × 53 outputs: 0 FP, 0 FN, the same 3 notices in process and 4 with subprocesses. *(§3)*
8. **Ghostscript OCR works, is free to install and solves repair edge in 3 of the 4 scanned with 0,0 % of CER.** **MEASURED.** `pdf escaneado → docx` changes from **2 characters of garbage** (a step, `docxwrite` (direct) to **full text** (two steps, `pdfocr8` and then `docxwrite`), in **438–1 255 ms**. In `escaneado_d3` **failure**, and fail **hallucinating**: 119 % of CER. *(§5.6)*
9. **The lagoon of Castilian is measured, and the blind evaluator is hidden 6,3 points.**
   **MEASURED.** About a accented PDF manufactured for this, `-sOCRLanguage=spa` gives **1,9 %** CER with tilds; `eng` gives **9,2 % read with `ocr_eval.py` and 15,5 % I really do**. The Shared Evaluator **underestimates the error in a 41 % relative** right where it matters most. *(§5.5)*

**And a finding that wasn't on the job:** the verifier **declares `OK`** the OCR repair of `escaneado_d3`, that is pure noise, because the rule P5 says “if the entry had no text, no text is required at the output” and the threshold of P6 (≥10 characters) they overwhelm **75 noise characters**. There's a cheap signal that separates them and is measured. *(§5.8)*

---

## 1. `min(alfa)`: the three formats missing

### 1.1 What's covered now — **MEASURED**

| Format | Before | Now | Via |
|---|---|---|---|
| TIFF without `ExtraSamples` | head | head | `SamplesPerPixel` |
| **TIFF without compressing, with alpha** | **cannot be evaluated** | **exact** | raw band, alpha lane |
| **TIFF LZW** | **cannot be evaluated** | **exact** | LZW of TIFF (MSB, *early change*) |
| **TIFF Deflate (8 and 32946)** | **cannot be evaluated** | **exact** | `zlib` |
| **TIFF PackBits (32773)** | **cannot be evaluated** | **exact** | RLE |
| **TIFF with `Predictor=2`** | **cannot be evaluated** | **exact** | the lane is de-predicted only |
| **TIFF `PlanarConfig=2`** | **cannot be evaluated** | **exact** | the alpha plane goes in their own bands |
| **TIFF 16 bits** | **cannot be evaluated** | **exact** | couple high/low according to the order of bytes |
| TIFF in teselas | — | **cannot be evaluated** | `TileWidth`/`TileLength`: not implemented |
| TIFF with JPEG compression (6/7) | — | **cannot be evaluated** | I would require a JPEG decoder |
| TIFF `SampleFormat=3` (floating) | — | **cannot be evaluated** | not implemented |
| **GIF, transparency declared** | **non-valuable (with a)** | **exact** | LZW de GIF (LSB, without *early change*) of the **table 1** |
| GIF without GCE transparency | head | head | sweeping **actual** block blocks |
| **PNG intertwined (Adam7)** | **cannot be evaluated** | **exact** | 7 past, alpha lane, shortcut by pass |
| PNG with `tRNS` key color (ct 0/2) | cannot be evaluated | cannot be evaluated | there's no alpha channel to read |
| AVIF / HEIF | cannot be evaluated | **cannot be evaluated** | **intentionally**: alpha plane is a flow AV1/HEVC |
| WebP animated | cannot be evaluated | cannot be evaluated | not implemented |

**AVIF/HEIF remains the same for explicit instruction of the order and for the reason of the previous report: it would require a decoder AV1 in process.** Keep saying “not evaluationable” is the correct result, not a task without doing.

### 1.2 True reference: 36 of 36 — **MEASURED**

`prueba_alfa.py` comparison `min(alfa)` against `magick -format "%[fx:minima.a]"` on **38 files, 36 of them comparable** (the other two are the AVIF, which are declared unvaluable on purpose): **26 fixtures new** —13 TIFF, 3 GIF and 10 PNG intertwined—more cases that the previous report already covered.

**Discrepancies: 0 of 36.** Data: `alfa_cobertura.json`.

Fixtures do not leave the corpus: they are generated with `gen_fixtures.py` (ImageMagick),
`gen_predictor.py` and `gen_adam7_4b.py`. Two of them had to write them by hand and the reason is in itself a data:

- **`magick` ignores `-define tiff:predictor=2`**: the file comes byte to byte of the same size as without it. **MEASURED.** It turned out to be irrelevant because **ImageMagick already writes
  `Predictor=2` by default** in TIFF RGBA with LZW and Deflate — the IFD of the six fixtures says — so the path of predictor **yes** is exercised with real motor outputs. Hand fixture adds control with `Predictor=1`.
- **`magick` can't write a PNG of palette less than 8 bits that keep the `tRNS`**:
  `-colors 12` flatten the alpha. Since that road leads the delicate arithmetic (the filler bits of the last cell), it was manufactured with `zlib` + `struct`: 13×9 pixels, 2 bits, with the only transparent pixel in **the lower right corner**, that is just the one who falls in the filling if the arithmetic is wrong. **It's the fixture that uncovered the failure of the §1.5.**

### 1.3 The cost, and why the row shortcut is not optional — **MEASURED**

Medium of n=9. `sin atajo` is the first implementation, complete and correct; `con atajo` it's the final: `cobertura_alfa_sin_atajo.json` and `cobertura_alfa.json`.

| Case | without shortcut | **with shortcut** | `magick` | **factor** |
|---|---:|---:|---:|---:|
| TIFF 1920×1080 RGBA16 **LZW** opaque (small case) | 479,2 ms | **80,7 ms** | 329,4 ms | **×4,1** |
| TIFF 1920×1080 RGBA16 **Deflate** opaque | 426,1 ms | **53,5 ms** | 388,0 ms | **×7,2** |
| **PNG Adam7** 1920×1080 RGBA16 opaque (small case) | 1 207,6 ms | **66,3 ms** | 452,3 ms | **×6,8** |
| PNG Adam7 1920×1080 RGBA8 opaque | 581,1 ms | **37,1 ms** | 365,8 ms | **×9,9** |
| TIFF 200×200 RGBA8 LZW+pred2 with real alpha | 2,85 ms | 2,75 ms | 45,3 ms | ×16,5 |
| TIFF 200×200 RGBA8 Deflate+pred2 with real alpha | 0,64 ms | 0,64 ms | 48,4 ms | ×75,5 |
| TIFF 200×200 RGBA8 PackBits with real alpha | 0,93 ms | 1,34 ms | 49,7 ms | ×37,1 |
| TIFF 200×200 RGBA8 LZW **plan** with real alpha | 1,76 ms | 1,68 ms | 45,2 ms | ×26,9 |
| TIFF 200×200 RGBA16 LZW with real alpha | 5,58 ms | 4,98 ms | 44,9 ms | ×9,0 |
| **GIF 200×200 with transparency USADA** | 0,20 ms | **0,19 ms** | 51,5 ms | **×265,5** |
| **GIF animated that DECLARA and does not use** (gold standard) | 8,59 ms | **12,28 ms** | 1 900,9 ms | **×154,8** |
| GIF animated without declaring it (golden pattern) | 0,61 ms | 0,85 ms | 1 866,5 ms | ×2 188 |
| GIF 1920×1080 (short)) | 0,19 ms | 0,32 ms | 267,1 ms | ×842,5 |
| PNG Adam7 200×200 palette+tRNS with real alpha | 0,30 ms | 0,24 ms | 58,0 ms | ×241,9 |
| PNG Adam7 200×200 RGBA8 with real alpha | 0,44 ms | 0,52 ms | 50,5 ms | ×96,5 |
| PNG Adam7 200×200 RGBA16 with real alpha | 0,78 ms | 0,93 ms | 52,8 ms | ×57,0 |
| PNG Adam7 13×9 palette 2 bits, transp. in the corner | 0,37 ms | 0,57 ms | 49,2 ms | ×85,7 |
| *control:* PNG 1920×1080 RGBA16 opaque (previous report)) | 59,0 ms | 67,6 ms | 469,7 ms | ×6,9 |
| *control:* PNG 200×200 palette+tRNS (best case) | 0,20 ms | 0,29 ms | 55,4 ms | ×189,8 |
| *control:* TIFF 4000×3000 RGB16 without alpha | 0,11 ms | 0,11 ms | 1 163,3 ms | ×10 771 |
| *control:* AVIF with alpha (**not assessed on purpose**) | 0,05 ms | 0,06 ms | 63,5 ms | — |

**Reading, and it is the design result of this part:**

The previous report explained (§1.1b) that “this row is 100 % opaque» is decided in PNG **without rebuilding anything**, comparing the alpha lane **filtered** against a fixed pattern. That trick seemed specific to PNG filtering. **It's not.** The same argument is valid for the TIFF predictor, which is literally the filter `Sub` PNG with another name:

| Format | The exact shape of the alpha lane in a row 100 % opaque |
|---|---|
| TIFF, `Predictor=1` | `FF FF FF …` (all samples at the maximum) |
| TIFF, `Predictor=2` | `FF 00 00 …` (the first to the maximum, the rest of the cans 0) |
| PNG Adam7 | the same `_PATRON_OPACO` PNG plane, **applied by past** |

Are **two comparisons of bytes in C** instead of a Python loop per pixel, and they're
**exact, not heuristic**. The effect is above: **×5,9 in the TIFF LZW, ×8,0 in the TIFF Deflate and ×18,2 in the PNG Adam7**. With the shortcut, the PNG intertwined 1920×1080 costs
**66,3 ms**, practically the same as the uninterlated (67,6 ms at this session): **the interwoven is free**.

**Without the shortcut, the conclusion of the previous report — "in process always wins" — would have ceased to be true in three cases.** It is worth saying so clearly: expanding the coverage of a verifier can *make it worse*, and the only way to know it is to measure the worst case, not the case that one had on hand.

### 1.4 The GIF: "declares" is not "has", and `magick` he can't answer — **MEASURED**

The previous report returned `evaluable: false` with the cot `0.0` and the motive *«DECLARED transparency in the graphic control block; confirm that the index would be used to decompress the LZW»*. Three things went out:

**((a) The sweep of previous blocks was a heuristic.** I was looking for him `b"\x21\xf9\x04"` with
`find()` in the first 64 KB. That sequence **appears by chance within the LZW data**. Now you go through the structure of truth (header, global board, extensions with its sub-blocks, image descriptors with its local table). **It's the correction that makes the rest reliable.**

**((b) The correct answer for `trivial_mp4-to-palette.gif` is 1,0.** Your CGE declares the index 255 as transparent and **the frame 1 he doesn't use it**. Confirmed independently with `magick "…palette.gif[0]" -format "%[fx:minima.a]"` → **1**. In a GIF animated frames 2..- use the transparent index as **differential code** («do not repeat this pixel”), not as visible transparency; therefore the frame is evaluated 1, that's the one
image that is seen, and is returned `nota` saying.

**(c) `magick` on the entire file returns a number that cannot be used.** Gives
`1e59` for the GIF pallet and concatenation `2.7431e+303` + `1e59` for the naive:
adds the frames. The reader in process gives **1,0** in **12,3 ms** compared with **1 901 ms**.
It's one more case from the previous report list (`2.7431e+303` for "no alpha», `SSIM` = 0 for identical images): **the external probe is not the truth, it is another measure with its own defects.**

**Declared limit:** if the frame 1 it's opaque but a later frame *yes* leaves pixels without painting when comming, the reader would say 1,0. Decided to make it a requirement to compose the entire animation.
**PENDING**, and without a case that requires it in the corpus.

### 1.5 The pre-existing failure that uncovered the fixture — **MEASURED**

On the road of PNG of palette 1/2/4 bits, the alpha minimum was correct but the
**coordinated first transparent pixel was wrong**: was returned `car.index(v)`, which is the index of **byte**, and in a PNG 2 bits a byte carries **four** pixels.

| Fixture | Real transparent pixel | Before | Now |
|---|---|---|---|
| `plano_4b_esquina.png` (13×9, 2 bits, **no** interwoven) | (12, 8) | **(3, 8)** | (12, 8) |
| `adam7_4b_esquina.png` (13×9, 2 bits, Adam7) | (12, 8) | **(4, 8)** | (12, 8) |
| *control:* `corpus/imagen/alpha.png` (8 bits) | (0, 0) | (0, 0) | (0, 0) |

**Why it matters:** that coordinate is exactly what the rule is **I3** becomes
`magick … -format "%[pixel:p{x,y}]"` to check on what color the output was flattened.
With the wrong coordinate, **I3 read another pixel** and his verdict was a coincidence. No one detected it because the only entry with the alpha of the corpus (`alpha.png`) is of 8 bits, where byte and index match. Corrected on the two paths, with the explanation in the code (`_pixel_en_byte`).

> This is the same lesson of §2.3 of the previous report by another door: **exceptions and failures are executed against data, not reading the specification.** Here it was enough to make a file with the bad pixel on the bad site.

---

## 2. The rules V2 and V5

### 2.1 What they check

| Rule | `referencia.json` says | Implementation | Severity |
|---|---|---|---|
| **V2** | «the number of video frames is preserved exactly if the fps are not changed»; *«use `-count_frames`: in MKV/WebM `nb_frames` comes empty and ffprobe doesn't estimate»* | `ffprobe -count_frames -select_streams v:0` on entry and output | **failure** |
| **V5** | «the language and title tags of each track are kept when the container admits them» | `ffprobe -show_entries stream_tags=language,title` in the two, compared **track to track** | **warning** |

Three decisions, on their motive:

1. **V2 not run if you asked to change fps.** If requested, the number **must** change and demand equality would be a false positive. It is the same principle of the point 4 of the contract:
   *order compared with the obtained*. Checked with a case manufactured (§2.3).
2. **V5 run even if you have asked to re-scalate or trim.** Re-scaling is no excuse to lose track language. Go, therefore, **before** of the cuts by `escala`/`fps`.
3. **`und` does not count as loss.** It is the default value of MP4 and Matroska: let the output put `und` where the entrance said nothing is not a loss.

### 2.2 Cost — **MEASURED** (median≥9, batch with verified noise level, §4)

| Rule | Case | Median | Compared with the contract (0,34 ms) | Tag |
|---|---|---:|---:|---|
| **V2** | `-count_frames` of `trivial.mp4` (540 KB) | **143,3 ms** | ×421 | (sighs) +21 %) |
| **V2** | `-count_frames` of `trivial_mp4-to.webm` (VP9) | **172,1 ms** | ×506 | idle |
| **V2** | `-count_frames` of `patologico_2pistas.mkv` (4 MB) | **719,5 ms** | ×2 116 | idle |
| **V2** | `-count_frames` of `tipico.mp4` (16 MB) | **3 481,8 ms** | **×10 240** | DIRTY (level ×1,2) |
| **V5** | labels `patologico_2pistas.mkv` | **36,6 ms** | ×108 | idle |
| **V5** | labels `tipico.mp4` | **44,9 ms** | ×132 | idle |
| **V5** | labels `tipico.flac` | **32,8 ms** | ×96 | (sighs) +28 %) |
| *control* | **V6** `framemd5` of `trivial.mp4` | 147,4 ms | ×434 | idle |
| *control* | **CONTRATO** complete in process | **0,34 ms** | ×1 | idle |

The two controls reproduce the previous report (V6: 147,4 compared with 129,2 ms; contract: 0,34 compared with 0,37 ms), so the batch is comparable.

**V2 is the most expensive rule of the project, and for a structural reason: `-count_frames` decodes the entire video.** There is no shortcut: it is exactly what the note of the rule itself demands, because `nb_frames` you can't believe it 53 gold standard outputs:

| Faithful suite | Total | V2 | V5 | Resto |
|---|---:|---:|---:|---:|
| Previous report (10 rules) | 28 858 ms | — | — | 28 858 ms |
| **With V2 and V5 (12 rules)** | **46 332 ms** | **16 592 ms** | **1 289 ms** | 28 451 ms |
| Increase | **+60,6 %** | **36 % total** | 2,8 % | — |

**Consequences for design, and it is the one that must be carried:** group C was already out of the hot road for costing the 38,5 % to convert; with V2 comes to the cost **the 61,9 %**. **V2 deserves its own switch within the C group**: in a night regression suite yes; in a "check the fidelity of this conversion" ordered by a user on a two-hour video, no. The cheap alternative —comparing `nb_frames` declared—it is precisely the one that
rule prohibits.

### 2.3 Five out of five — **MEASURED**

On the 53 gold standard outputs, V2 and V5 **never fail**. That doesn't prove to be useful:
they may not know how to fail. `discrimina_v2_v5.py` manufactures the four faults and their controls.
Data: `discriminacion_v2_v5.json`.

| Case manufactured | Expected | Contents |
|---|---|---|
| V5 control: remux with `-map 0 -c copy` that preserves the labels | without notice | **information: « 2 track labels are preserved»** ✔ |
| V5 fault: the same remux with `-map_metadata -1` | warning | **AVISO: «pist 1 language: 'spa' → None; track 1 title: 'Castellano' → None…»** ✔ |
| V2 control: remux with all frames | without failure | **information: «300 conserved frames (contados)»** ✔ |
| V2 failure: output delivery **150 of 300** frames | failure | **FAILURE: «The number of video frames is NOT preserved» (300 → 150)** ✔ |
| V2 exception: **requested** `fps=15` | without failure | **V2 not assessed; verdict `ok`** ✔ |

Note required: to test V5 there was a need to **add** labels to `patologico_2pistas.mkv`, because he doesn't bring them, that's what the note of the rule itself says in `referencia.json` (*«patologico_2pistas.mkv DO NOT bring language labels; do not discriminate»*) and remain **confirmed**: in the 53 outputs, V5 says "the entry does not bring labels... the rule does not discriminate" in **12 of the 22 times** assessed. **The corpus has no purpose in exercising V5.**

### 2.4 Effect on coverage — **MEASURED**

The `ok_parcial` of fidelity come down from **14 to 8**. The six that change are audio outputs to which they used to **did not apply any rule** and to those now applicable V5.

**And here is a design decision that should be put on top of the table, not hide:** in these six cases V5 it's because the entrance had no tags to lose **true**. It's marked `cobertura: true` —the rule *evaluated*, both sides were read and there was nothing to demand, which is not the same as “I couldn’t check it”—but **a stricter reading would leave them in `ok_parcial`**. The eight that follow partial are the correct ones: three
`.csv`/`.json` and five PDFs→image, to which you continue without applying any rule of fidelity.

---

## 3. Regression: nothing has broken — **MEASURED**

### 3.1 Positive falsehoods on 53: continue to **0**

Data: `contrato53.json`. Same protocol as the previous report: two engines × three modes
`min(alfa)`.

| Engine | Mode of `min(alfa)` | Outputs | **False positives** | False negatives | `ok_parcial` | Warnings | Cost of `min(alfa)` |
|---|---|---:|---:|---:|---:|---:|---:|
| process | injected from `referencia.json` | 53 | **0** | 0 | 0 | 3 | 0,0 ms |
| process | **calculated in process** | 53 | **0** | 0 | 0 | 3 | 322,5 ms |
| process | not available | 53 | **0** | 0 | 11 | 3 | 0,0 ms |
| subprocess | injected | 53 | **0** | 0 | 0 | 4 | 0,0 ms |
| subprocess | **calculated in process** | 53 | **0** | 0 | 0 | 4 | 308,4 ms |
| subprocess | not available | 53 | **0** | 0 | 11 | 4 | 0,0 ms |

**Identical to the previous report in the six configurations**, including 3 and 4 notices and warnings 11 outputs falling to `ok_parcial` without `min(alfa)`. The expansion of coverage **has not touched any verdict of the contract**, which is exactly what should happen: new formats do not appear as alpha input in the gold standard.

### 3.2 Fidelity on the 53: **0 faults, the same 8 warnings**

Data: `fidelidad53.json`. The eight notices are the same eight of the previous report (`tipico_mp3-to.flac`, `tipico_mp4-audio.flac`, `alpha_png-to.avif`, `alpha_png-to.jpg`,
`alpha_png-to.webp`, `trivial_png-to.webp`, `trivial_mp4-to-naive.gif`,
`trivial_mp4-to.webm`). **V2 and V5 not add a warning or a failure.**

### 3.3 The five documented flaws: **12 of 12** — **MEASURED**

Data: `fallos5.json`. Each case against the two engines, with `alfa=True`.

| # | Failure | Expected | In process | Cost | Subprocess | Cost |
|---|---|---|---|---:|---|---:|
| 1 | PNG delivered with extension `.avif` | failure | **FAILURE** ✔ | 72,3 ms | **FAILURE** ✔ | 324,4 ms |
| 2 | loses an audio track | failure | **FAILURE** ✔ | 1,1 ms | **FAILURE** ✔ | 100,7 ms |
| 3 | degradation 16 to 8 bits without asking | failure | **FAILURE** ✔ | 0,7 ms | **FAILURE** ✔ | 469,5 ms |
| 4th | unsolicited re-examined | failure | **FAILURE** ✔ | 65,4 ms | **FAILURE** ✔ | 230,8 ms |
| 4b | *control*: JPEG → PNG without touching geometry | ok | **OK** ✔ | 0,7 ms | **OK** ✔ | 102,9 ms |
| 5 | file for 0 bytes presented as success | failure | **FAILURE** ✔ | 0,9 ms | **FAILURE** ✔ | 52,8 ms |

---

## 4. The witness who saw nothing — method correction

**This is an auto-correction and it goes here because it affects how everything else is read.**

The noise witness you set `verificador-fidelidad.md` §8 —a deterministic Python loop measured before and after each, `SUCIA` if it deviates more from 20 %— **is blind to multi-core containment**. With 12 cores and other agent (E1) measuring at CPU, a Python monohil loop **fits into a free core and doesn't find out**, while external probe go several times slower.

**The evidence, with the same measure repeated three times — MEASURE:**

| Measured | Batch 1 | Batch 2 | Batch 3 (with new witness) | Previous report |
|---|---:|---:|---:|---:|
| V6 `framemd5` of `trivial.mp4` | **879,3 ms** `limpia` | 163,4 ms `limpia` | **147,4 ms** `limpia` | 129,2 ms |
| V5 labels `patologico_2pistas.mkv` | **131,3 ms** `limpia` | 40,5 ms `SUCIA` | **36,6 ms** `limpia` | — |
| Complete contract in process | 0,71 ms `limpia` | 0,40 ms `limpia` | **0,34 ms** `limpia` | 0,37 ms |
| Full fidelity suite (53 outputs) | **109 978 ms** | — | **46 332 ms** | 28 858 ms |

**A tagged batch `limpia` returned ×6,8 on the same control of the previous report.** With the previous project — a batch that coincided with a download and gave a mistake ×7,4— parallelism is too accurate to ignore.

**Correction: a second witness, process launch.** It measures the same as an external probe (planner, E/S, Defender), not what a Python loop suffers. It is calibrated with the rest machine at the start and marked `SUCIA` if the level rises more than 20 %:

```python
def _testigo_sub():
    t = time.perf_counter()
    subprocess.run(["ffprobe", "-v", "quiet", "-version"], capture_output=True,
                   stdin=subprocess.DEVNULL, timeout=60)
    return (time.perf_counter() - t) * 1000
```

**The two witnesses measure different things and we have to take both of us:** the monohile detects
**drift inside** the batch; the subprocess detects the **level** of the machine.
The first one alone, no. And there is a calibration value that comes out for free and is useful for itself:

| Witness at rest | Median |
|---|---:|
| `ffprobe -version` | **26,5–26,8 ms** |
| `gswin64c --version` | **121,7 ms** |

**Ghostscript's late 122 ms in start** —load `gsdll64.dll`, 27,7 MB—before looking at the file, that number re-appears in the file §5.4 and change how the comparison with the GPU is read.

**All the measures in this report reported as a unit cost are taken with the two witnesses**, except for the three tandas that are explicitly indicated `cobertura` of the §1.3 they only carry the monohile (they took before the correction) and that's why the §1.3 supported
**comparisons within the same batch** (without shortcut / with shortcut / `magick`), which are robust at the load level.

---

## 5. C2 — the OCR that FileX gets without card

### 5.1 Make it work — **MEASURED**

Data: `ocr_sonda.json`.

| Check | Result |
|---|---|
| `gswin64c --version` | **10.07.0** |
| Devices declared in `-h` | **`ocr`, `hocr`, `pdfocr8`, `pdfocr24`, `pdfocr32`**, `txtwrite`, `docxwrite`, `xpswrite`, `pclm` |
| **Without** `TESSDATA_PREFIX` | `rc=1` · `Error opening data file ./eng.traineddata` → `Tesseract couldn't load any languages!` |
| Without him, with `-sOCRLanguage=spa` | `rc=1` · `Error opening data file ./spa.traineddata` |
| With `TESSDATA_PREFIX` = `C:\Program Files\Tesseract-OCR\tessdata` | **`eng` works**; **`spa` fails**: that tessdata only brings `eng` and `osd` |
| With `TESSDATA_PREFIX` to the directory (`eng`+`osd`+`spa`) | **`eng`, `spa`, `spa+eng` and `eng+spa` they're all four** |
| `-dOCRLanguage=spa` | `rc=1` · `Invalid value for option -dOCRLanguage=spa, use -sNAME= to define string constants` |
| `-sOCRLanguage=deu` (it's not in the tessdata) | `rc=1` · `Error opening data file …\deu.traineddata` |
| **`-sOCRLanguage=osd`** | **`rc=3221225477` (0xC0005, violation of access)** · `Error: LSTM requested, but not present!!` |

Everything that `bench/fidelidad-caminos.md` §0.1 and it appears **a new and serious thing**:

> **`-sOCRLanguage=osd` does not return an error: revolve Ghostscript with a violation of access.** **MEASURED.** `osd.traineddata` exists, is loaded, and is not a model of recognition; the result is a `0xC0000005`, not a output code. **FileX Direct Design Rule: The OCR language can never come from the user input without passing through a white list.** It's the same family of failure that `av1_nvenc`, which appears listed and
> it doesn't work: **to sound in execution, not to deduce from the catalogue.**

**On `spa.traineddata`: we didn't have to download it, and that doesn't mean it's free.**
**MEASURED.** Is in `C:\Program Files\PDFgear\tessdata\spa.traineddata` (2 294 433 bytes), with others 15 languages. **It put it PDFgear, not this project.** The distribution cost is real and you have to say it with your number:

| Language | Bytes | Where it comes from in this machine |
|---|---:|---|
| `eng` | 4 113 088 | Tesseract-OCR (extra to project) |
| `osd` | 10 562 727 | Tesseract-OCR (extra to project) — **and it makes up `gs` if requested as a language** |
| `spa` | 2 294 433 | **PDFgear** (outside the project) |

**Distribution Conclusion: Ghostscript brings the engine but not the data.** If FileX is supported on this path, you have to **distribution `.traineddata` of each language that declares to endure** — of the order **2–4 MB per language**, apache license-2.0 in `tessdata`/`tessdata_fast`— and fix
`TESSDATA_PREFIX` **in the environment of the child process**, not on the machine. The scripts of this report do so on purpose: **no system environment variable has been touched.**

### 5.2 CER to native dpi, comparable to canonical table — **MEASURED**

Data: `ocr_cer.json`. Rasterized **to native ppps** of `ocr-ppp-nativos.md` §1 (pathological 200, d1 150, d2 100, d3 100): **it's not overseasy**. Metric:
`bench/scripts/ocr_eval.py` **without modifying**, for the figures to enter the canonical table.

| Engine | pathological (200) | d1 (150) | d2 (100) | d3 (100) |
|---|---:|---:|---:|---:|
| PaddleOCR (PP-OCRv6 medium, is) · **GPU** | 0,0 % | 0,0 % | 0,0 % | **2,5 %** |
| Docling+RapidOCR torch (v6 small) · **GPU** | 0,0 % | 0,0 % | 0,0 % | 75,9 % |
| RapidOCR (PP-OCRv5 mobile, ONNX) · **GPU** | 1,3 % | 0,0 % | 0,0 % | 77,2 % |
| EasyOCR (CRAFT) + latin_g2) · **GPU** | 0,0 % | 0,0 % | 43,0 % | 54,4 % |
| **gs `-sDEVICE=ocr`, `spa` · CPU** | **0,0 %** | **0,0 %** | **0,0 %** | **165,8 %** |
| **gs `-sDEVICE=ocr`, `eng` · CPU** | **0,0 %** | **0,0 %** | **1,3 %** | **245,6 %** |
| **gs `-sDEVICE=ocr`, `spa+eng` · CPU** | **0,0 %** | **0,0 %** | **0,0 %** | **216,5 %** |

*(The first four rows are from `bench/ocr-ppp-nativos.md` §3 and quote, don't re-ass.)*

**Three readings:**

1. **In the three documents that the current route solves, the CPU OCR solves them the same: 0,0 %.** No card, no venv, no downloading a model, no cold load.
2. **`spa` bat to `eng` where the document is marginal.** In d2 `eng` confuse «only» with «golo»» (1,3 %) and `spa` achitta. `spa+eng` inexpensive with `spa`: combine not contribute.
3. **In d3 it doesn't fail: hallucination.** The CER is coming from 100 % because **the output is longer than the
   reference and noise**: `'a O | o — | o a a . a | oO a ENS CANEADO EE ES'`. It's a way of
   failure **qualitatively different** to the of the three GPU engines that also fail in d3, which return **little** text (less 30 characters, the headline and nothing else). **An orchestrator who only looks at "there is text?" would classify this failure as success.** See §5.8.

*(Method warning: `ocr_eval.py` defines CER = editing distance / reference length. **It can happen from 100 %** and here it happens. It is not a metric error; it is what it means when the engine invents.)*

### 5.3 The rule R1 confirmed, and in d3 it is brutal — **MEASURED**

Data: `ocr_ppp.json`. 60 cells: 3 documents × 10 resolutions × 2 languages
`ocr_eval.py`.

| dpi | ×native (d3) | **d3 `spa`** | **d3 `eng`** | d2 `spa` | d2 `eng` | d1 `spa` |
|---:|---:|---:|---:|---:|---:|---:|
| 75 | ×0,75 | **105,1 %** | 153,2 % | 3,8 % | 2,5 % | 0,0 % |
| **100 (native d2/d3)** | **×1,00** | **165,8 %** | 245,6 % | **0,0 %** | 1,3 % | 0,0 % |
| 125 | ×1,25 | 307,6 % | 462,0 % | 0,0 % | 1,3 % | 0,0 % |
| 140 | ×1,40 | 303,8 % | 573,4 % | 0,0 % | 0,0 % | 0,0 % |
| 150 | ×1,50 | 402,5 % | 853,2 % | 0,0 % | 1,3 % | **0,0 %** (native d1) |
| 160 | ×1,60 | 250,6 % | 700,0 % | 0,0 % | 0,0 % | 0,0 % |
| 175 | ×1,75 | 481,0 % | 1 654,4 % | 0,0 % | 1,3 % | 0,0 % |
| 200 | ×2,00 | 715,2 % | 1 449,4 % | 0,0 % | 2,5 % | 0,0 % |
| 250 | ×2,50 | 635,4 % | 1 402,5 % | 0,0 % | 0,0 % | 0,0 % |
| 300 | ×3,00 | **834,2 %** | **1 570,9 %** | 0,0 % | 0,0 % | 0,0 % |

- **In d3, overshowing is monotonously catastrophic**: of 105 % to 834 % with `spa`, of 153 % to 1 571 % with `eng`. **There is no cliff: there is a ramp.** The more pixels, the more noise invents. It is the strongest confirmation of R1 which has produced the project, and comes from a motor completely different from the four with which it was warmed.
- **In d2 and d1 there is no roof ×1,4 visible with `spa`: the curve is flat on 0,0 % of 100 to 300 dpi.** The cliff between ×1,4 and ×1,6 that `ocr-ppp-nativos.md` §5 myself **is from PaddleOCR, not from the resolution**. Here comes the other half of the same argument: over-sampling **exists but depends on the engine**.
- **The ground down YES reproduces**: to 75 dpi d2 pass 0,0 % to 3,8 % (`spa`) and d3 gets worse.
  Match with the measured for RapidOCR (0,0 → 44,3 % in d2 to 75 dpi). **Subsampling hurts before it oversamples it**, also here.

**Consequences for the rule:** `ppp_ocr = clamp(ppp_nativos, 100, ppp_nativos × 1,4)` **remains the right choice** — it's the only one that goes well with the five engines measured, with the nuance that the roof protects some engines and the floor all.

### 5.4 Time, and honest comparison with the GPU — **MEASURED**

Data: `ocr_tiempo.json`. Medium=9, with the two witnesses (§4).

| Document | dpi | `-sDEVICE=ocr` **eng** | **spa** | `pdfocr8` **spa** |
|---|---:|---:|---:|---:|
| `patologico_escaneado` | 200 | 726,9 ms | 664,5 ms | 1 087,0 ms |
| `escaneado_d1` | 150 | 243,2 ms | 242,4 ms | 355,1 ms |
| `escaneado_d2` | 100 | 236,5 ms | **225,8 ms** | 253,7 ms |
| `escaneado_d3` | 100 | 1 025,3 ms | 1 030,6 ms | 1 071,7 ms |
| *floor:* `txtwrite` on d2, **without OCR** | — | — | **189,0 ms** | — |
| *floor:* `gswin64c --version` (just start) | — | — | **121,7 ms** | — |

**Comparison with GPU engines must be made with two warnings, and without them it is pitfall:**

- The table of `ocr-ppp-nativos.md` §7.1 measures **the OCR on an already rasterized image, in a already hot process**. The top-footed **start the process, load 27,7 DLL MB, parsear el PDF, rasterizar y recognize**, all within the same invocation.
- That's why the comparable number is not the gross but the **increase on the ground**.

| Document | G. Gross (`spa`) | g - floor `txtwrite` | PaddleOCR GPU | RapidOCR GPU | EasyOCR GPU |
|---|---:|---:|---:|---:|---:|
| `patologico_escaneado` (200) | 664,5 ms | ~475 ms | 270,6 ms | 465,3 ms | 537,4 ms |
| `escaneado_d1` (150) | 242,4 ms | ~53 ms | 151,3 ms | 149,3 ms | 276,6 ms |
| `escaneado_d2` (100) | 225,8 ms | **~37 ms** | 90,7 ms | 82,1 ms | 183,8 ms |
| `escaneado_d3` (100) | 1 030,6 ms | ~842 ms | 82,6 ms | 69,1 ms | 309,2 ms |

**The result you decide:**

1. **In the rough, the CPU OCR is in the same order of magnitude as the GPU engines** —of ×1,6 to ×2,5 slower than the best of them in the three documents it solves—not on another planet.
2. **Desconting the ground, in d1 and d2 is faster than any of them.** The work of OCR itself said costs ~37 ms in d2.
3. **And the cold load is not compared: there is no.** GPU engines cost **3,4–17,3 s** cold loading (`ocr-ppp-nativos.md` §7.1); Ghostscript, **122 ms**. For a CLI that converts a file and ends, **the cold charge is the cost**, and there the difference is
   **28× to 142×** in favor of the CPU.
4. **d3 costs 4,5× more than d2 to the same resolution** (1 031 ms compared with 226 ms). Alucinar is expensive: the recognizer emits many more boxes. **Time is, by itself, a sign of degradation** — pointed as a candidate for the heuristics B7 of `ESTADO-Y-REPARTO.md`,
   **PENDING** calibration.
5. **VRAM: 0 MiB.** It is not a small figure: it is an entire column of the steel budget (hythm) 6) EasyOCR came to the 11 877 of 12 288 MiB with **a document on a page**.

### 5.5 Castellano with tildes: the two readings — **MEASURED**

No measurement of OCR of the project was carried by tilds, and `bench/scripts/ocr_eval.py` **normalizes by taking them off** (`NFKD` + discarding of combiners + `[^a-z0-9 ]`). To close that lagoon, a Spanish PDF was made 150 dpi with tilds, eñes and diéresis —**in `fixtures/`, without touching
`corpus/`, which is the basis of 296 cells already measures**— and he measured himself with **the two evaluators**.
The Tildes Sensitive Is `ocr_eval_tildes.py`, **copy** of `ocr_eval.py` (which is a shared harness and is not modified: `ocr_acentos.json`.

Royal text: `INFORME TÉCNICO` / `La conversión se añadió en el último año.` /
`Ñandú, camión, acción, pequeñez y ambigüedad.`

| Language | CER with `ocr_eval.py` (**blind to tildes**) | **Real CER (with tildes))** | Points that hide the evaluator | Exact phrases |
|---|---:|---:|---:|---:|
| **`spa`** | 2,0 % | **1,9 %** | −0,1 | **2 of 3** |
| **`eng`** | **9,2 %** | **15,5 %** | **+6,3** | **0 of 3** |
| `spa+eng` | 2,0 % | 1,9 % | −0,1 | 2 of 3 |

What returns each:

```
spa : INFORME TÉCNICO / La conversión se añadió en el último año.
      / Ñandú, camión, acción, pequeñez y ambigiledad.
eng : INFORME TECNICO / La conversion se afiadio en el ultimo afio.
      / Nandu, camion, accién, pequefiez y ambigiiedad.
```

**Three conclusions, and the second is the important one for the entire project:**

1. **`spa` read Spanish accented well: 1,9 % of CER.** Its only fault is the diresis:
   `ambigüedad` → `ambigiledad`. Close the PENDING that left `fidelidad-caminos.md` §0.1.
2. **The shared evaluator underestimates the error of `eng` in 6,3 points, a 41 % relative.**
   `eng` transcribe **`añadió` → `afiadio`, `año` → `afio`, `Ñandú` → `Nandu`**: systematically destroys the eñe and all the tilds. `ocr_eval.py` gives 9,2 % because **normalizes exactly the error you want to measure**. The blindness is not theoretical: **is of 6,3 points on a three-line text.** Confirms the diagnosis of `ocr-ppp-nativos.md` §8 with a number.
3. **Choosing the language badly costs 13,6 actual CER points (1,9 → 15,5 %) and it doesn't cost a millisecond** (§5.4: `eng` and `spa` it takes the same time, 236,5 and 225,8 ms in d2). **The language of the recognizer is a mandatory parameter, not a preference**, and there is no reason for the cost to not fix it.

*(Limit: they are 3 phrases and phrases 105 characters, a case, not a corpus. The strong comparison between engines and tildes will give it the `escaneado_d4` of G1. What's left here **MEASURED** is that the evaluator's blindness is sized and not despicable.)*

### 5.6 The Arista of Reparation, and the Question of the Hit 1 — **MEASURED**

Data: `ocr_reparacion.json`. Two paths per document, with the same destination.

| Document | 1 step: `docxwrite` direct | | 2 steps: `pdfocr8` → `docxwrite` | | |
|---|---:|---|---:|---:|---|
| | **chars** | verdict | **chars** | **CER** | total time |
| `patologico_escaneado` | **2** | DESTROYED | **99** | **0,0 %** | 1 255 ms |
| `escaneado_d1` | **2** | DESTROYED | **102** | **0,0 %** | 549 ms |
| `escaneado_d2` | **2** | DESTROYED | **102** | **0,0 %** | 438 ms |
| `escaneado_d3` | **2** | DESTROYED | 173 | **119,0 %** | 1 225 ms |

And the text layer that remains within the intermediate PDF, read with `txtwrite`:

| Document | characters | CER | exceeds the threshold P6 (≥10)? |
|---|---:|---:|---|
| `patologico_escaneado` | 97 | **0,0 %** | yes |
| `escaneado_d1` | 114 | **0,0 %** | yes |
| `escaneado_d2` | 100 | **1,3 %** | yes |
| `escaneado_d3` | 170 | **93,7 %** | **yes — and it's noise** |

**This reproduces and quantifies J10/J11 of `fidelidad-caminos.md`:** the road of a step delivers a `.docx` **without a single line of the document** (2 characters, below the threshold P6, which is exactly the case for which the threshold was warmed) and the path of **two** steps wins: **0,0 % of CER in three of the four**, and **the full cost below 1,3 s**.

> ### The answer to the question of the order
>
> **«Stop Ghostscript's OCR at CPU for repairs `pdf escaneado → docx` keeping text, which is the "best objective" of the milestone 1?»**
>
> **Yes, in 3 of the 4 documents of the corpus, with 0,0 % CER and 438–1 255 ms — and NOT in the room.** **MEASURED.**
>
> With three precisions that change how the answer is used:
>
> 1. **The Arista `pdf escaneado → docx` of a leap there is no**: `docxwrite` direct delivery 2 what exists is that of **two** steps, `pdfocr8` and then `docxwrite`. The criterion of acceptance of the milestone 1 is fulfilled **if and only if the graph can insert the OCR step**, that's just what it is `fidelidad-caminos.md` §6 proposed to demonstrate.
> 2. **`escaneado_d3` it is not solved, and of the five engines measured in this project only PaddleOCR solves it (2,5 %).** The repair edge on CPU covers the normal case, not the case degraded. For the degraded, the GPU sidecar (hytocar) is still needed 6).
> 3. **And today the verifier can't distinguish one case from the other** (§5.8). As long as I don't know, the edge is usable but **it's not verifiable**, and in this project that is a half-a-a-a response.

### 5.7 The 99,0 % of `fidelidad-caminos.md` **no** reproduced — **MEASURED**

The way I1 (`pdf con texto → png → pdf → txt` with OCR) is attributed a similarity of the
**99,0 %**, and it's the figure that holds the weight `1000 · (1 − similitud)` of its cost function (§5.2 of that report:

| Standardization | `eng` | `spa` |
|---|---:|---:|
| Standardized spaces (`" ".join(t.split())`) | **94,7 %** (7 of 105) | **94,7 %** (7 of 105) |
| Spaces **ignored** | **97,1 %** (3) | 96,2 % (4) |
| With `ocr_eval.py` (blind to tildes) | 97,5 % | 94,2 % |

**He doesn't get to the 99,0 % with none of the three readings.** The distance is small — from 3 to 7 characters 105— and differences are identifiable: `FileX` → `Filex`, the character
*mojibake* that the original PDF already brought (`ˆ\x91`), and the three spaces of `Col A` / `Col B` /
`Col C` that the OCR unites in `ColA`.

**It is not declared refuted, it is declared NOT REPRODUCED**, and for a specific reason: that report
**does not publish the ppps of its rasterized or the language of OCR or its similarity formula**, and here it has been used 150 dpi and two different normalizations, which is left **MEASURED** is that
**the correct order of magnitude is 94–97 %, no 99 %**, and that **most of the loss are spaces, not letters** — which, if confirmed, makes the number *best* of what appears to be for the use to which it is intended (recover content) and *worse* for the other (reproduce machetation). **PENDING** the publication of the parameters I1 to close it.

### 5.8 The Verifier declares `OK` A hallucination — **MEASURED**

Passing the repaired PDF `escaneado_d3` by the verifier itself:

```
CONTRATO (grupo A)     OK          escaneado_d3_ocr_spa.pdf
  (sin hallazgos)                  cobertura: completa   ms: 0,89
FIDELIDAD (grupo C)    OK          escaneado_d3_ocr_spa.pdf
  [pF P6 informativo] texto extraido: 75 caracteres imprimibles (umbral 10)
  [pF P5 informativo] la entrada no tiene capa de texto (0 caracteres):
                      no se exige texto en la salida
```

**The text is 75 characters of pure noise and the verifier does not protest.** The string is correct rule by rule and wrong as a set:

- **P5** says: *«a PDF scan without a text layer still doesn't have it after conversion: it's not a bug unless you asked for OCR»*. OCR was requested, but **the `pedido` he's not wearing that data**.
- **P6** requires **≥10 printable characters**, threshold calibrated against garbage 1-3 characters `txtwrite`. **75 noise characters over it seven times.**

**The threshold P6 protects against the garbage `txtwrite`, not against the hallucination of an OCR. It is two different flaws and the project was only measured.**

**There's a cheap signal that separates them, and it's in process.** On the four really produced OCR layers, plus control of a PDF with real text layer (`senal_alucinacion.json`):

| Text frame | tokens | **average length** | **% of tokens 1 letter** | % with ≥3 letters | passes P6? |
|---|---:|---:|---:|---:|---|
| `patologico_escaneado` (0,0 % CER) | 12 | **5,67** | **0,0 %** | 100 % | yes |
| `escaneado_d1` (0,0 %) | 12 | **5,67** | **0,0 %** | 100 % | yes |
| `escaneado_d2` (1,3 %) | 11 | **6,18** | **0,0 %** | 100 % | yes |
| **`escaneado_d3` (93,7 %)** | 34 | **2,03** | **61,8 %** | 26,5 % | **yes** |
| *control:* `tipico_texto.pdf`, layer **actual** | 24 | 4,04 | 33,3 % | 62,5 % | yes |

**Proposal, marked as what it is:** a rule `P9` for the repair edge —
*«if OCR was requested, the resulting layer must have average token length ≥ 3,0 and less than 50 % of single-letter tokens»*— separates the five cases, **it costs microseconds and does not launch any process** (the text is already extracted by P6). **It's calibrated over 5 points: it is a proposal, not a validated rule.** Control is deliberately the most difficult case: a PDF with a table (`Col A` / `1 2 3`) he's coming to the 33,3 % of tokens of a letter, so the margin between
33,3 % and 61,8 % it's what's there, and it's not huge. **PENDING** to validate against a corpus of actual OCR layers.

**And the correction that does not need to calibrate: the `pedido` has to take `ocr: true`.** Without that data P5 he can't do his job, because the rule itself says *«except for the request of OCR»* and today the verifier has no way of knowing it 4 of the contract:
**order compared with the obtained**.

### 5.9 An unreproduced observation, which is recorded as

In the **first** execution of the verifier on `escaneado_d3_ocr_spa.pdf`, P6 back **0 characters** instead of 75. Immediately removed: 75. Repeated **20 times followed over the two files: 20 of 20 with the same value** (75 d3, 70 d2). **Two attempts, not reproduced, documented and followed.** It does not affect any conclusion—in fact the bad value led to the conservative verdict—but a `txtwrite` that returns void once of each
would be serious for a rule of severity `fallo` as P2, and it's pointed out.

---

## 6. Implementation Cost — **MEASURED**

`bench/scripts/verificador.py`: of **3 035** to **3 859** lines, **+824 net**. It's still without a single external dependency.

| Block | Lines | Code |
|---|---:|---:|
| **TIFF compressed** (Complete IFD, decompression, lanes, predictor, planar, 16 bits) | 209 | 173 |
| **PNG interwoven Adam7** (7 past + shortcut by past) | 144 | 126 |
| **LZW of TIFF + LZW of GIF + PackBits** | 118 | 93 |
| **GIF** (actual block sweep + frame 1) | 111 | 99 |
| **V2/V5**: probes `ffprobe` | 33 | 30 |
| **V2/V5**: rules within `fidelidad_video` | ~65 | ~57 |
| `_pixel_en_byte` (the correction of the coordinate) | 17 | 15 |
| Opaca, CLI, Unpair, and Help Line Shortcuts | ~127 | ~110 |

**The three readings:**

- **The 70 % of the added (582 of 824 lines) is again "manufacturing access to the data».** It's the third report that's still worth the same: 53 % in the original prototype, 61 % in the extension of fidelity, **70 % here**. **The rule logic is never the cost.**
- **The two LZW dialects are 93 code lines and are half the risk.** TIFF package MSB first with *early change*; GIF, LSB first without him. **Confusing them doesn't make mistakes: it gives plausible and wrong bytes**, that for a verifier is the worst possible fault 36 contrasts against `magick` of the §1.2 are not an ornament: they are the only test that the decoder is correct.
- **The estimates of the previous report were short, and little by little.** I thought I was a child 120-180 lines for "TIFF and GIF" and 40 for Adam7; the actual cost is **438** for TIFF+GIF+LZW and
  **144** for Adam7 —×2,9 and ×3,6—. The whole difference is what you don't see from the outside:
  predictor, planar, 16 bits, the correct sweep of GIF blocks and shortcuts without which coverage did not compensate.

---

## 7. What's next **PENDING**

Of the seven open items `verificador-fidelidad.md` §7, **the locks are closed 1 (except AVIF/HEIF, closed by decision) and 5 (V2 and V5; D3/D6/D7 they're still not implementing)**. What this report leaves open:

1. **`min(alfa)` of AVIF/HEIF.** It remains “non-evaluable”» **intentionally**: I would demand a decoder AV1 it's not a task, it's a decision taken.
2. **TIFF in teserae, TIFF with JPEG compression, floating comma and WebP animated.** Four new “non-evaluable” each with their written motive. None appear in the corpus.
3. **GIF animated whose frame 1 does not cover the canvas and whose subsequent frames do reveal transparency.** I would demand to compose the animation, without a case that I ask.
4. **Validate `P9`** (the signal against the hallucination) against a corpus of actual OCR layers. It is calibrated on 5 points.
5. **Add `ocr: true` to the `pedido`** for that P5 can distinguish “no OCR was asked” from “no noise was asked”. It is a line of the contract, not the verifier.
6. **V2 needs your own switch within the C group.** It's costing the 36 % of the suite.
7. **`D3/D6/D7`** (accurate content of data fields) remain unimplemented, as the previous report already said.
8. **The 7 cases `no_evaluable` of `referencia.json`** they're still out of the engine on this machine (it's the order C8, of E1).
9. **The `txtwrite` that returned empty once** (§5.9). Not reproduced in 20 attempts.
10. **The parameters of I1** in `fidelidad-caminos.md`, to be able to close 99,0 % (§5.7).
11. **Time as a sign of OCR degradation** (§5.4, point 4): d3 costs 4,5× which d2 to the same resolution. Fills with the slope B7 and it's uncalibrate.

---

## 8. For D1 — what this report changes in the master documents

**I haven't touched any masters** (he's got them D1 in parallel). This is what needs to be carried, with its source:

| Document | What do you say today | What to add | Source here |
|---|---|---|---|
| `HUECOS.md` §5 | Ghostscript's embedded OCR appears as a way of unexerciting | **Grafted.** 0,0 % of CER in pathological, d1 and d2 to native dpi `spa`; fails in d3 hallucinating (165,8 %). VRAM 0. Cold cargo 122 ms compared with 3,4–17,3 s | §5.2, §5.4 |
| `HUECOS.md` §5 | — | **The repair motif `pdf escaneado → docx` works on 3 of 4, with 0,0 % CER and < 1,3 s**, and only with **two** steps: the `docxwrite` direct delivery 2 characters | §5.6 |
| `PLAN-ORQUESTADOR.md` §4.2 / §4.6 | Dpi rule with roof ×1,4 and ground 100 | **It is confirmed with a fifth motor and from another angle:** in d3 the Gs OCR worsens **monotonously** to show (105 % → 834 %); in d2/d1 the curve is **flat** between 100 and 300 dpi. **The cliff ×1,4/×1,6 is from PaddleOCR; the floor 75 dpi is of all** | §5.3 |
| `PLAN-ORQUESTADOR.md` §5 (design rules) | «Sounding capacities in execution, not deducting them» | **New and more serious case than `av1_nvenc`: `-sOCRLanguage=osd` revitalize Ghostscript with `0xC0000005`.** The language of OCR **demands white list**, never user input | §5.1 |
| `PLAN-ORQUESTADOR.md` §7, milestone 1 | Proposed approach: "return `pdf escaneado → docx` keeping the text» | **Alcanzable today and without GPU, in 3 of the 4 documents**, on the condition that the graph knows **insert** the OCR Pass (two steps, not one) | §5.6 |
| `PLAN-ORQUESTADOR.md` (distribution) | — | **Ghostscript brings the OCR engine but not the language data.** FileX would have to distribute 2–4 MB per language and set `TESSDATA_PREFIX` in the environment of the child | §5.1 |
| `HUECOS.md` §1 / `ANALISIS-COMPLETO.md` | Prototype: 3.035 lines, 5/5 failures, 0 PPF 53 | **3.859 lines 0 FP in the six configurations and 12/12 bugs trapped.** Faithfulness passes from 28 858 to **46 332 ms** (+60,6 %) by V2 | §2.2, §3 |
| `ocr-ppp-nativos.md` §8 / any appointments `ocr_eval.py` | «the current metric is structurally blind to the tilds» | **Now with number: hidden 6,3 CER points (9,2 % compared with 15,5 % for `eng` about accented Spanish.** AND `spa` read the tilds well: 1,9 % | §5.5 |
| Methodology (all) | CPU Witness before/after, threshold 20 % | **That witness is blind to multi-nucleus containment.** Tag `limpia` a batch that came out ×6,8 about the same control **a second witness, process launch** | §4 |
| `fidelidad-caminos.md` §3 (I1) | Similarity 99,0 % | **NO REPRODUCED.** 94,7 % with standard spaces, 97,1 % is not declared refuted: that report does not publish its parameters | §5.7 |

---

## 9. Raw data index

Everything in `bench/salidas-verificador-gs/`, with its `MANIFIESTO.md` (48 binaries, 21,6 MB, erased, with `sha256`, size and exact order that reproduces each).

| File | Contents |
|---|---|
| `gen_fixtures.py`, `gen_predictor.py`, `gen_adam7_4b.py` | The 27 test files. The second type enters TIFF with `Predictor=2` by hand because `magick` ignores the option; the third, PNG palette 2 intertwined bits, which `magick` he can't write with `tRNS` |
| `inspecciona_fixtures.py`, `fixtures_inspeccion.json` | IFD and the headers of each fixture, and the truth of `magick`. **Source of the §1.2** |
| `prueba_alfa.py`, `alfa_cobertura.json` | `min(alfa)` compared with `magick`, **36 files, 0 discrepancies**. **Source of the §1.2 and the §1.5** |
| `medir_gs.py` | Measurement Bank. Copy adapted from `medir_fid.py`, which is from the previous report and **don't touch**. Five subcommands and **the two noise witnesses** |
| `cobertura_alfa_sin_atajo.json` / `cobertura_alfa.json` | Cost of `min(alfa)` in new formats, **before and after** of the row attack. **Source of the §1.3** |
| `reglas_v2_v5.json` | Unitary coste V2 and V5, median≥9, with verified level. **Source of the §2.2 and the §4** |
| `contrato53.json` | The 53 outputs by contract, 2 engines × 3 alpha modes. **Source of the §3.1** |
| `fidelidad53.json` | The 53 outputs by the 12 fidelity rules. **Source of the §2.2 and the §3.2** |
| `fallos5.json` | The 5 documented failures, with the two engines. **Source of the §3.3** |
| `discrimina_v2_v5.py`, `discriminacion_v2_v5.json` | The four faults manufactured and their controls. **Source of the §2.3** |
| `ocr_gs.py` | Embedded OCR Bank. Six subcommissions. `TESSDATA_PREFIX` **only in the environment of the child** |
| `ocr_eval_tildes.py` | OCR Assessor **sensitive to the tilds**. Copy of `ocr_eval.py`, that is shared harness |
| `ocr_sonda.json` | Devices, languages, exact errors and `0xC0000005`. **Source of the §5.1** |
| `ocr_cer.json`, `ocr/*.txt` | CER to native dpi, 4 documents × 3 languages, with the text returned. **Source of the §5.2** |
| `ocr_ppp.json` | 60 dpi sweep cells. **Source of the §5.3** |
| `ocr_tiempo.json` | Medium=9 of `ocr` and `pdfocr8`, with both floors. **Source of the §5.4** |
| `ocr_acentos.json` | The Spanish PDF accented, with the two readings. **Source of the §5.5** |
| `ocr_reparacion.json` | The four repair chains and the road I1. **Source of the §5.6 and the §5.7** |
| `senal_alucinacion.py`, `senal_alucinacion.json` | The signal separating text recovered from noise. **Source of the §5.8** |

**Methodology.** Medium, never medium; n=9 at all unit costs (nn=15 in the reference contract). Heating before each batch. **Two noise witnesses** —one of CPU monohile for drift, another process launch for level—, threshold of 20 % in the two; see §4 for why the second had to be added to the middle of the job. **The GPU was not used or his lock was taken** (I had it G1). **No system environment variable has been modified, no
file of the corpus, no shared harness and no master document.** No new units: `verificador.py` remains the standard library of Python and nothing else.
