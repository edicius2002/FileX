# Invocation errors and actual engine capabilities

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/invocacion-aristas.md)

**What is this document answering.** `bench/aristas-nominales.md` §11.5 leaves open the question that decides a promise of product, and points it out as *«probably the most valuable slope that opens this report»*:

> «Everything has been measured with the invocation of ConvertX 50,5 % recovers with a better invocation (`-size` for the crude, `-map 0`, `-density`, `-f` explicit) **not measured**, and it's the question that decides if FileX can promise more edges than ConvertX with the same engines.»

Here it is measured E1: it **part of their already classified failures** —the 34 dead entrance semi-edges, 37 and the 118 edges nominal of his sample—and each one rests, one by one, with a declared invocation policy before measuring. It is a **census of judgements E1**, not a new subsample: the only sample uncertainty that comes in is the one that already brought its 23,1 %.

All statements are marked **[MEASURED]** or **[PENDING]**.

- Raw data and instruments: `bench/salidas-invocacion/` (see §12 and its `MANIFIESTO.md`)
- Verification: frozen copy `bench/scripts/verificador.py` → `verificador_p2.py`, sha256 `cb3e479b6a75dddf…`, 3 532 lines, used **in process**. P3 is editing the original in parallel; freezing it prevents measuring against a mobile target, exactly as it did E1.
- **The judge has not touched.** `_p2_lib.juzga()` is verbatim copy `_muestra.py:99` of E1. If the "ninal" criterion changed, the comparison before/after measured the judge and not the invocation.
- Containment: GPU has not been used (P1 it has it exclusively), the master documents have not been touched, nor have they been touched `referencia.json`, nor `bench/scripts/`, nor `bench/salidas-aristas/` (just reading).

---

## 0. The figure

> ### **The 18,8 % of the 50,5 % is invocation, not capacity.**
> **IC 95 %: [16,8 % – 21,3 %]. [MEASURED]**
>
> With the **same engines, the same build and the same corpus**, the rate of nominal edges low **50,5 %** to **41,0 %**: **5 930 edges of the 31 533** that E1 declared nonexistent do exist and what failed was the order.

And the cast in all three categories of the commission **it's the result**, because it changes what can be promised:

| Category | What does it mean | Edges | % of the 50,5 % |
|---|---|---:|---:|
| **1 · Recoverable with flag** | the Arista exists and ConvertX calls it wrong. **Automatic win for FileX** | **3 226** | **10,2 %** |
| **2 · Recoverable with a user parameter** | exists, but the data **it's not in the file** (geometry and depth of crude). **It's a mole, not an automatic edge** | **2 704** | **8,6 %** |
| **3 · Irrecoverable** | the engine can't: no compatible track, or the encoder is not compiled | **25 603** | **81,2 %** |

> **The answer to the question of the order is “a fifth part, and half of that fifth part is not free».** FileX **yes** can promise more edges than ConvertX with exactly the same engines installed —**+3 226 edges without asking for anything to the user, +2 704 more if there is a channel for metadata**—, but **four out of five edges the sector declares of more remain unexistent after well-invoking them**. Thesis of E1 survives almost intact; what changes is that now has a blanket, and the quote is from the product, not from the sector.

**Sensitivity.** If the 4 627 edges who resurrect by semi-edge retain the nominal residue of E1 (23,1 %) instead of improved residue (17,8 %), the figure would be **18,0 %** instead of 18,8 %. The conclusion does not depend on that assumption.

---

## 1. The policy of invocation, declared before measuring

Without this the measurement is worth nothing: to reinvent case by case until green comes out, it does not measure a policy, it measures my stubbornness. **P2-INV** it's written in the head of the head `_p2_lib.py` and it's fixed **before** the first execution. The three rules marked with ⚠ they added after and **each one was born of a mistake of his own**, documented in §7.

| Rule | Engine | What it does | Category that produces |
|---|---|---|---|
| **G** | magick | `-size WxH -depth N` for raw formats without header | **2** — geometry is not in the file |
| **X** | magick | prefix `FMT:` explicit in entry and output, not to depend on the extension | 1 |
| **L** | magick | `-resize 256x256>` + `-define icon:auto-resize=…` for destinations with hard roof (`ico`, `icon`, `icn`, `cur`) | 1 |
| **A** | magick | `-alpha set` when fate demands alpha channel (`matte`, `mask`, `clip`) | 1 |
| **D** | magick | `-units PixelsPerInch -density N` for destinations paged from raster | 1 |
| **M** | ffmpeg | `-map 0:<tipo>` **explicit** for each type of compatible track (CLAUDE.md §5) | 1 |
| **C** | ffmpeg | `-c:v`/`-c:a` = the codec **by default of the muxer**, probe with `ffmpeg -h muxer=X` | 1 |
| **F** | ffmpeg | `-f <muxer>` explicit; and `-f rawvideo -pixel_format -video_size` in the raw entrance | 1 / 2 |
| **R** | ffmpeg | restrictions **own coder declares** (`ffmpeg -h encoder=X`): `gsm` just admit 8 000 Hz monkey | 1 |
| ⚠ **R2** | ffmpeg | sweep **all** the rates declared, not to stay with the first | 1 |
| ⚠ **P** | ffmpeg | **profile codec**: small and declared table of fixed geometries (DV = 720×576@25, X-Face = 48×48) | 1 |
| ⚠ **U** | ffmpeg | `-frames:v 1 -update 1` when fate is **a unique image** and the entrance has several frames | 1 |
| ⚠ **C2** | ffmpeg | if the destination token **name a coder** (`vbn`, `xface`), used that and not the defect of the muxer | 1 |
| ⚠ **NO-C** | ffmpeg | **exception to C**: with the muxer `image2` **don't force the codec**. See §7.2 | — |

AND **a negative rule, which is the one that makes the measure honest**:

> **If the muxer only supports a type of track that the entrance does not have, the edge is IRRECUPERABLE (category 3) and the missing track is not produced.** Convert a `hevc` without audio on a `opus` I would demand to invent the audio. **69 of the 118 nominal edges of E1 they fall exactly here.**

The three deviations of CLAUDE.md §5 are maintained in both invocations and in the two branches of comparison: **`stdin=DEVNULL` first, `-y`/`-nostdin` later, hard timeout**. They are discipline, not political, and therefore **they're not part of what's being measured**.

### 1.1 What counts as recovery

Three conditions, and three at a time. **`rc=0` it's not enough.**

1. The Invocation of ConvertX **that same entrance** has to fail (baseline executed in each case: **1 discrepancy 118**, §2.2).
2. The output P2-INV has to pass the **judge** that he used E1 (N1/N2/N3) and go out **Complete**, **Unavoidable loss** or **DEGRADED** — never **DESTROYED** nor **FAILURE**.
3. The output has to **be of the requested format**, verified by a third party. §7.3 explains why this third condition is not redundant: **removed 4 of the 32 «recoverys” that the first two gave for good.**

---

## 2. Method and biases, declared before results

1. **It's a bug census, not a new sample.** They're reintenting **the 34 + 37 dead semi-edges** (accurate census) and **the 118 nominal edges** of the sample 498 + 100 of E1 (the only sample uncertainty is that of the failures E1: his 118 nominal estimate the residue of the framework.
2. **Figures E1 they reproduced first, without touching them.** `_p2_censo.py` gives **exactly 138 501** edges and `_p2_agrega.py` **exactly 40 252 / 22 235 / 75 874 / 140**. Without that reproduction there would be no need to subtract. **[MEASURED]**
3. **The bias of materialization of E1 it is inherited whole, and it is aggravated at a point.** The seeds write them the engine that reads them. For the crude without header that is *more* favorable to what it looks like, because the engine knows its own packaging; with a `.rgb` of a third the depth might not be 16 bits. **The recovery rate of crude oils is, by construction, a higher ratio.**
4. **The vocabulary of signatures continues to cover little.** Point 1 only is evaluated in the contract 12 % of destinations (E1 §2, bias 3). That's why the control of the §7.3 with `magick identify` and `ffprobe` as third parties.
5. **One single build.** `ffmpeg N-121159`, `ImageMagick 7.1.2-21 Q16-HDRI`, `Ghostscript 10.07`, `Gotenberg 8`, `ConvertX` of `ghcr.io/c4illin/convertx:latest`. §5 shows that **the build decides 19 of the 33 dead departing semiarists of FFmpeg**: in another build the answer changes.
6. **Two attempts at trouble.** Each block has exactly two laps. What did not relive in the second is documented with its exact error and does not touch again.
7. **There is no conclusion that is a time.** The crude data ms are indicative.

### 2.1 The two noise witnesses

With two more agents running (P1 on GPU, P3 on CPU), a single witness is not worth: the monohile is blind to multi-nucleus containment (`verificador-ghostscript.md` §4).

| Moment | Deriva (SHA-256 ×400 000, median of 7) | Level (`ffprobe -version`, median of 9) |
|---|---:|---:|
| closing the campaign | 367,93 ms | **25,64 ms** |
| when it's over | **331,15 ms** | **25,35 ms** |
| reference E1 (minimum) | 330,39 ms | — |
| calibration at rest | — | 26,5 – 26,8 ms |

**The two witnesses say the same thing: the machine was quiet.** The final drift remains to **+0,2 %** of the minimum E1 and the pitch level is **below** of the rest calibration. **[MEASURED]** Remains **Structural success** by the remote desktop session, like all in this repository.

### 2.2 Discipline of execution

**917 engine invocations** in the four blocks of C15 and C17 (364 in semi-edges, 288 in the residue, 116 in the crude, 149 in C17), more than those of C13. **[MEASURED]**

- **1 only *timeout*** (`mkv → wpg` of ImageMagick, 45 s).
- **0 orphan processes** when it's over (`Get-Process magick,ffmpeg,ffprobe,gswin64c` → 0).
- **0 parasites in the root of the repository.** Everything was executed with `cwd` in a disposable directory, which is the rule R18 that E1 proposed; §7.4 tells what appeared inside him.
- **1 discrepancy E1 on 118**: `png → ico` of ImageMagick, here **no fault** with the invocation of ConvertX. The cause is the seed: E1 used to use `pool/in/m.png` (1920×1080, written from the JPEG of the corpus) and here the corpus contributed a smaller PNG. **It is excluded from the numerator and left in the denominator**, that is conservative reading.

---

## 3. Half the most edges kill: the semi-edges

E1 proved that **a dead semi-edge kills all the edges that use it**: 22 235 edges (16,05 % of the population) refuted by 71 probes, it's also where you can get back most, and for the same reason.

| | Dead in E1 | **Revivals with P2-INV** | | IC 95 % |
|---|---:|---:|---:|---|
| Semiarists of **input** | 34 | **22** | **64,7 %** | [47,9 – 78,5] |
| Semiarists of **output** | 37 | **8** | **21,6 %** | [11,4 – 37,2] |
| **Edges that returns to the framework** | | **4 627** | | census, without sample error |

**[MEASURED]** The imbalance between the two rows is the structural finding of this section and has an explanation of a line: **reading bad is a problem of invocation; writing what the binary does not know how to encode is a build problem.**

### 3.1 The 22 semi-edges of entry that revive

| Engine | Formats | Rule | Category |
|---|---|---|---|
| imagemagick | `bgr, bgra, cmyk, cmyka, gray, graya, mono, pal, rgb, rgba, rgbo, uyvy, ycbcr, ycbcra, yuv` (15) | **G + X** | **2** |
| imagemagick | `bayer, bayera` (2) | **G + X** | **2**, and **[PENDING]** reference of fidelity (§4.3) |
| imagemagick | `avs` (1) | small seed: the fault was `unable to extend cache … No space left on device`, a **limit of appeal**, non-format | 1 |
| imagemagick | `pix` (1) | **X** (explicit prefix) | 1 |
| ffmpeg | `rgb, yuv` (2) | **F** at the entrance (`-f rawvideo -pixel_format -video_size`) | **2** |
| ffmpeg | `txt` (1) | **M + C + F** | 1 |

And the **12 that they do not revive**, with its exact cause **[MEASURED]**:

| Format | Engine | Why not |
|---|---|---|
| `bgro` | magick | **`0xC0000005`**. The writer emits **6 bytes per pixel** for a format of **4 channels** (12 bits/channel, which is not a valid width) and the reader is out of memory. It is self-inconsistency of the same binary, and **falls without useful error code** — the same pattern as the pitfall 18 of CLAUDE.md with `-sOCRLanguage=osd` |
| `map` | magick | the reader demands a **pallet file aside** (`No such file or directory @ error/map.c/ReadMAPImage/255`). The data is not in the file or in a parameter |
| `ftxt` | magick | relive `rc=0` **and delivery garbage**: RMSE **0,652** against the reference. §4.2 |
| `g4, msvg, pcl, rgf` | magick | causes of each format, without relation to the invocation |
| `avs, avs2` | ffmpeg | the decoder `davs2` boots and does not produce frames |
| `mpc, mtv` | ffmpeg | `Invalid data found when processing input` about a file that the FFmpeg himself wrote |
| `svg` | ffmpeg | `no decoder found for: svg`. **It is not invocation: FFmpeg does not carry SVG rasterizer** |

### 3.2 The 8 departing semi-edges who revive, and the 19 that are of the build

**The cleaner result of this section is a separation, not a recovery.** Smiling `ffmpeg -encoders` against the codec by default of each muxer, the 33 dead FFmpeg output semiarists are part of three groups that do not admit discussion:

| Group | How many | Formats |
|---|---:|---|
| **The encoder is NOT compiled on this build** | **19** | `ac4, avs3, bit(g729), c2(codec2), cavs, cvg(adpcm_psx), dts, evc, gsm, js, jss(jacosub), lbc(ilbc), oma(atrac3), rcv(wmv3), scc(eia_608), spx(speex), sub(microdvd), sup(hdmv_pgs), vc1` |
| **The muxer does not declare any codec by default** | 2 | `chk` (`webm_chunk`), `xml` (`webm_dash_manifest`) — they're muxers of *steel* DASH, not conversion destinations |
| **The encoder exists and the invocation failed** | **12** | of which **8 revive** |

The 8 that revive, all validated with `ffprobe` on the output **[MEASURED]**:

| Format | Critical rule | Checked out |
|---|---|---|
| `302` | R2: `-ar 96000 -ac 6` (the muxer `daud` he admits nothing else) | `format_name=daud`, `pcm_s24daud`, 1 728 192 B |
| `dnxhd`, `dnxhr` | **P**: `-s 1920x1080 -r 25 -pix_fmt yuv422p -b:v 120M` | `format_name=dnxhd`, 1920×1080 |
| `dv` | **P**: `-s 720x576 -r 25 -pix_fmt yuv420p` | `format_name=dv`, `dvvideo` + `pcm_s16le`, 720×576 |
| `flm` | **P**: `-pix_fmt rgba` | `format_name=filmstrip`, `rawvideo` |
| `tun` | R2: `-ar 11025 -ac 1` | `format_name=alp`, `adpcm_ima_alp` |
| `vbn` | **C2**: `-c:v vbn`, not the `mjpeg` by default `image2` | `format_name=vbn_pipe`, `codec_name=vbn` |
| `xface` | **C2 + P**: `-c:v xface -s 48x48` | `codec_name=xface`, 48×48 |

The 4 that remain dead after sweeping the declared parameters space (`amv`, `gxf`, `mlp`, `thd`) all return `received no packets`. Two attempts spent; **[PENDING]**.

The 4 of ImageMagick (`clip`, `jpt`, `mask`, `thumbnail`) they do not live, and for a reason that it is worth saying: **three of them are not conversion destinations, they are property extractors**. `clip` demands a route of cut, `mask` a mask channel and `thumbnail` a miniature EXIF; `-alpha set` it doesn't make any of the three of us. `jpt` gives `unable to encode image file` JPEG delegate-2000. **That ConvertX declares them as output formats is a catalog error, not a broken edge.**

---

## 4. The headless crudes: the measurement that had to be remade three times

E1 §4.2 points them out as the best starting point: **20 of the 26 formats that ImageMagick declares to read and does not read** are raw pixel formats that fail with `must specify image size`, and **ConvertX doesn't have a place to keep that data**. They are also the block that most edges move: 3 290 of the 4 627 recovered.

**The short answer: yes revive, 17 of 20, but you need DOS external data, not one.**

### 4.1 The depth is as external as the geometry — and that was my mistake

`-size WxH` this ImageMagick is not enough **Q16-HDRI** and write the crudes to **16 bits per channel**: a `.rgb` of 64×48 occupancy **6 bytes per pixel**, no 3. Read it with `-depth 8` **no fault**: consumes half of the file, delivers an image **of the exact geometry requested** and with the wrong pixels.

> **That's the fault that the point 4 the contract does not catch, found this time from within.** Sign correct, correct flows, correct properties, **order = obtained** — and the image is garbage, it's the same gap as the `aristas-nominales.md` §8.2 documented with `resvg`, now in another engine and another way. **The only thing that detects it is a comparison of fidelity.** **[MEASURED]**

That's why the third round measures **bytes per pixel** from what the engine wrote, derives the depth, sweeps a space of closed parameters (`-depth {auto,8,16} × -interlace {defecto,plane}`) and **choose by RMSE**, not for `rc=0`. Pitfall 5 of CLAUDE.md: `SSIM` returns 0 in this build; use of RMSE.

### 4.2 The table

| Format | B/pixel | bits/channel | Variant wins | RMSE vs color | RMSE vs ideal | Verdict |
|---|---:|---:|---|---:|---:|---|
| `rgb` | 6,0 | 16 | `-depth 16` | **0,000000** | — | **Complete** |
| `rgba` | 8,0 | 16 | `-depth 16` | **0,000000** | — | **Complete** |
| `rgbo` | 8,0 | 16 | `-depth 16` | **0,000000** | — | **Complete** |
| `bgr` | 6,0 | 16 | `-depth 16` | **0,000000** | — | **Complete** |
| `bgra` | 8,0 | 16 | `-depth 16` | **0,000000** | — | **Complete** |
| `cmyk` | 8,0 | 16 | `-depth 16` | **0,000000** | — | **Complete** |
| `cmyka` | 10,0 | 16 | `-depth 16` | **0,000000** | — | **Complete** |
| `ycbcr` | 6,0 | 16 | `-depth 16` | 0,000167 | — | **Complete** |
| `ycbcra` | 8,0 | 16 | `-depth 16` | 0,000167 | — | **Complete** |
| `pal` | 2,0 | 16 | `-depth 16` | 0,014153 | — | **Complete** |
| `uyvy` | 2,0 | 8 | `-depth 8` | 0,014153 | — | **Complete** |
| `gray` | 2,0 | 16 | `-depth 16` | 0,353895 | **0,000000** | **Complete** |
| `graya` | 4,0 | 16 | `-depth 16` | 0,353895 | **0,000000** | **Complete** |
| `mono` | 0,125 | 1 | `-depth 1` | 0,422631 | **0,000000** | **Complete** |
| `yuv` | 3,0 | 8 | `-depth 16` | 0,023312 | — | **DEGRADED** |
| `bayer` | 2,0 | 16 | `-depth 16` | 0,071944 | — | **[PENDING]** |
| `bayera` | 2,0 | 8 | `-depth 16` | 0,071944 | — | **[PENDING]** |
| `ftxt` | 20,17 | — | `-depth 16` | 0,652292 | 0,652292 | **DESTROYED** |
| `map` | 1,05 | 8,4 | — | — | — | **FAILURE** |
| `bgro` | 6,0 | **12** | — | — | — | **FAILURE** (`0xC0000005`) |
| `rgb` (ffmpeg) | 7,5 | — | `-f rawvideo -pixel_format yuv420p` | — | — | Complete |
| `yuv` (ffmpeg) | 7,5 | — | same as above | — | — | Complete |

**The "RMSE vs Ideal" column is the one that separates INEVITABLE PÉRDIDA from DESTROYED**, and it was to be added: to compare `gray` against a reference **in color** measures the loss of format, not the invocation. Against its ideal reference degraded (`-colorspace Gray`, `-monochrome`), `gray`, `graya` and `mono` give **RMSE exactly 0**. `ftxt` gives **0,652 against the original**, that should be without loss: **don't live**. **[MEASURED]**

### 4.3 What's open

- **`bayer`/`bayera` [PENDING]**: there is no ideal trivial reference for a CFA mosaic 0,072 against the reference in color is *compatible* with a proper demosaization, but it does not prove it. They are counted as recovered; if they were not, the global figure would drop in a few 366 edges (0,2 points).
- **The other half of the bias**: all the seeds were written by the ImageMagick himself, so the depth of 16 bits is *his* agreement `.rgb` of a camera or other program would come to 8 bits and **the same flag would give garbage**. **That makes the category 2 in something more expensive than it seems**: FileX doesn't need "a data," he needs to **geometry, depth, number of channels and interlacing order**, and it needs to be the real file. **[PENDING]**

---

## 5. The residue: the 118 nominal edges of the sample E1

Of the 118 (115 of the general stratum + 3 of the PDF stratum), **27 recover: 22,9 %** [IC 95 % Wilson: **16,2 – 31,2**]. **[MEASURED]** Verdict of the 27: **Complete 24 · DEGRADED 3**.

| Group | Nominals in E1 | Recovery | % |
|---|---:|---:|---:|
| `imagemagick` · same family | 10 | **8** | **80,0 %** |
| `pdf` | 3 | 2 | 66,7 % |
| `imagemagick` · different family | 3 | 1 | 33,3 % |
| `ffmpeg` · different family | 70 | **12** | **17,1 %** |
| `ffmpeg` · same family | 32 | 4 | 12,5 % |
| **Total** | **118** | **27** | **22,9 %** |

**The gradient is invested with the E1, and that's informative.** E1 measured the worst stratum `ffmpeg` crossing families (76,9 % nominal) and the best `imagemagick` same family (4,2 %). Here's the order *recovery* it's the opposite: **where ConvertX failed little, failed invocation (80 % recoverable); where it failed a lot, it failed by capacity (17 % recoverable).**

### 5.1 Why don't you get back 91 remaining

| Cause | How many |
|---|---:|
| **The muxer does not admit any track that the entrance has** | **69** |
| `received no packets` after sweeping the declared parameters space | 11 |
| The encoder is not compiled on this build (`amr_nb`, `libx266`) | 2 |
| Others (ImageMagick: `epsi→group4`, `ptif→mov`, `pdf→txt`) | 3 |
| *Timeout* (`mkv → wpg`) | 1 |

The 69 they are the heart of the matter and they deserve to read one to one: `hevc → opus` (audio-free video to audio-only container), `gif → caf`, `tta → gif`, `mjpeg → m2a`, `ec3 → 265`, `flac → fits`, `caf → a64`… **They're exactly what they are E1 diagnosed in §5.1: the Cartesian product `473 × 202` FFmpeg crosses modalities and states that a `.aptx` in a `.gif`.** No invocation fixes that, because there's nothing to convert.

> **This is the number that the most weight has in the conclusion: 69 of 118 nominal edges (58,5 %) are meaningless statements, not miswritten orders.** **[MEASURED]**

### 5.2 The 27 that they do recover, and with what

| Rule | Edges | Examples |
|---|---:|---|
| **U** (`-frames:v 1 -update 1`) | **13** | `mjpeg→ppm`, `isma→exr`, `265→jp2`, `h263→pfm`, `f4v→tif`, `hevc→pbm`, `y4m→jpeg`, `266→bmp`, `asf→rs`, `h263→ras`, `mxf→sgi`, `wtv→tif`, `isma→ppm` |
| **L** (ceiling 256 px) | **7** | `data→icn`, `miff→icn`, `pfm→icn`, `gif87→icon`, `cals→icon`, `pdf→cur`, `pdf→ico` |
| **A** (`-alpha set`) | 3 | `pdb→matte`, `ipl→matte`, `hdr→matte` |
| **X** (prefix format) | 1 | `avif→inline` |
| **M+R+C+F** | 3 | `apm→swf`, `aptx→isma`, `msbc→ismv` |

**Rule U deserves a separate line because it's the cheapest in the report.** The «`Error opening output files: Invalid argument`» that E1 found 69 sometimes it has two different causes that its instrumentation did not separate: in most it is the incompatibility of modality (irrecoverable), but in **13 cases** is that **destination is a unique image and the entry has more than one frame**. FFmpeg writes the first frame, does not find the pattern `%d` and abort with the file already on disk. **Two flags fix it.**

And the rule **L** close the case E1 highlighted: `png → ico` and their relatives fail over the roof 256 px of ICO format, and **ConvertX already has the special case in `ffmpeg.ts:702` and he doesn't have it in `imagemagick.ts`**. Here it is confirmed that the arrangement is a line: `-resize 256x256> -define icon:auto-resize=256,128,64,48,32,16` produces a multi-resolution ICO `magick identify` recognized as `ICO 256x256 … 16x16`. **[MEASURED]**

---

## 6. `imagen → pdf` without density: it is not in 50,5 %, and yet it's the most profitable thing

E1 §6 found that **11 of the twelve degradations of the PDF stratum are the same rule** —`P7 · 1 px → 1 pt: página absurda`— and concluded that *«it's not a case, it's the default behavior of all the edges `imagen → pdf`»*.

**Accounting Notice, and it's important: This does NOT enter the 18,8 %.** A degradation is not a nominal edge (E1 §2.1), so these edges already counted as real: **how much quality, not how many edges.**

Of the 12 degradations of the PDF stratum, **7 are `→ pdf`** and **6 they carry the mark P7**. Compared to three invocations about the same edges **[MEASURED]**:

| Invocation | Page resulting (from 1920×1080) | With P7 | Verdict |
|---|---|---:|---|
| ConvertX (`magick ENT -auto-orient SAL.pdf`) | **677,3 × 381,0 mm** | **6 of 7** | DEGRADED 6 · Complete 1 |
| **D** (`-units PixelsPerInch -density 150`) | 325,1 × 182,9 mm | **0 of 7** | **Complete 7** |
| **D adjusted to A4** (calculated density) | **210,0 × 118,1 mm** | **0 of 7** | **Complete 7** |

> **Six out of six degradations P7 they disappear with a single flag.** Category 1, cost a `-density`, and it's the most cost-effective correction that comes out of this job: **affects the default behavior of the entire family `imagen → pdf`, which is of which a real product serves every day.** The variant that fits A4 is the one to implement: `-density 150` continues to give A3 and a half.

---

## 7. Four times I was wrong, and what each one teaches

Refuting a self-conclusive is the most valuable result that can be brought (CLAUDE.md §3). Here's four, and **three change a recommendation**.

### 7.1 The seed was written by the engine that was not going to read it

E1 materializes each format with the **first** for the crude, that's fatal: **`ffmpeg -i s_cif.mp4 m.rgb` use the muxer `rawvideo`, that ignores the extension and blows `pix_fmt` of the entrance (`yuv420p`)**. The file called `m.rgb` my first round refused to build the invocation because it had no geometry, and declared dead `rgb` and `yuv` of ImageMagick, actually **live perfectly** when the seed is written by ImageMagick.

**Consequences of design:** the self-consistency of a capacity probe **demands that the writer and the reader be the same engine**. If FileX sounds the map of capabilities when booting (E1 §9.1), you have to pair them.

### 7.2 To force the codec by default of the muxer is PEOR that does not force anything

Rule C said "uses the codec by default of the muxer, probe." `image2` **that's a pitfall**: its declared “default video codecde” is `mjpeg`, so `-f image2 -c:v mjpeg out.ppm` **writes a JPEG within a file called `.ppm`** — one way out **worse** that the one that gives ConvertX, that by not forcing anything lets FFmpeg choose the codec for the extension, and it is correct.

**Consequences of design, and goes against the intuition of the project:** *«to sound capacities in execution, not to deduce them»* that's correct, **but a sound value that the engine declares as "by default" is not a capacity, it is a default value** — and the engine can have a logic better than that value: **force what the engine cannot deduce (the muxer, the mapping of tracks, the coding restrictions) and do not force what already deduces well (the codec of an image from its extension).**

### 7.3 Positive antifalse control eliminated 4 of 32 «recovery»

The Verifier Signature Vocabulary Covers 24 names and almost no exotic image destination is inside (E1 §2, bias 3). No third, `rc=0` plus a non-empty file **gives a cheerful edge that delivers another format**. They're-executed **the 32 revival** and asked `magick identify` and `ffprobe` what were they really:

| Result | How many |
|---|---:|
| Match with the requested format | 21 |
| Checked by `ffprobe` / head (`swf`, `isma`, `ismv`, `matte`, `inline`) | 7 |
| **DISCREPA — false positive** | **3** |
| Not proof | 1 |

The three false positives, plus one ruled out by prudence **[MEASURED]**:

- **`ogg → im24`** and **`wtv → im1`**: FFmpeg wrote a **Sun Raster** inside files `.im24` and `.im1`.
- **`tta → h265.mp4`**: the pseudoformist asks **video H.265**; the input is only audio and the output is a MP4 **with only AAC and without a single video track**. Pass the signature and fail the point 4 of the contract (*order compared with the obtained*).
- **`266 → y`**: 50 688 B for 352×288 it's exactly half a gray plane; **is ruled out by prudence**.

And before that, the **first** back produced two false positives even clearer: `vbn` and `xface` «they revived" writing **JPEG** through `image2`. The rule **C2** born from there.

> **Without this control the figure would have gone 19,8 % instead of 18,8 %** (31 of 118 in the residue instead of 27). Control costs a refurbishment and a call to a third party. **When the signature vocabulary does not cover the destination, "living edge" is not a measurement: it is a supposition.**

### 7.4 The fifth point of the contract, checked and unrecovered here

The entire waste campaign ran with `cwd` in a disposable directory **listing the directory before and after each invocation**, that's the rule R18 that E1 proposed: **0 of 118 edges wrote outside the declared destination**. **[MEASURED]**

**Not refute to E1: confirms that his finding was specific.** The two cases he found (`ffmpeg … out.mpd` and `magick … out.html`) destinations —`mpd`, `html`— that **do not appear among the 118 nominal edges of your sample**, because those two edges didn't fail: they delivered an incomplete file. **The escape and the failure are disjoined populations**, and that's just why the fifth point is needed: the four points don't see it and the judge of nominal edges either.

*(Method note: there was a parasite file, and it was mine. A mismade template replacement —`x == "__SAL__"` instead of `x.replace(…)`— let it `magick` I would write 39 files called `__SAL__*` they fell into the work directory and not at the root of the repository, which is exactly what the rule serves.)*

---

## 8. C17 — the census of Ghostscript and Gotenberg

They're the **0,10 %** of the population (136 exclusive edges of these engines) and **the entire documentary surface of the graph**. E1 left them out of the sample.

| Engine | Edges | Assessed | **Nominal** | Rate | IC 95 % |
|---|---:|---:|---:|---:|---|
| **Ghostscript** | 9 | **9 (complete census)** | **0** | **0,0 %** | [0 – 29,9] |
| **gotenberg-chromium** | 25 | **25 (complete census)** | **0** | **0,0 %** | [0 – 13,3] |
| **gotenberg-lo** | 102 | 30 | **2** | 6,7 % | [1,8 – 21,3] |
| **Total** | **136** | **64** | **2** | **3,1 %** | **[0,9 – 10,7]** |

**[MEASURED]**

> **The documentary surface of the graph is the most solid that has been measured in this project: 3,1 % of nominal edges, compared with the 23,1 % of the general framework and 50,5 % global.** Match with the 3,0 % that E1 measured for the PDF stratum (§6 of your report) on a completely different path, with other engines and other protocol. **Two independent measures that give the same.**

**Ghostscript, complete census: 9 of 9 actual.** `{pdf, ps, eps} × {docx, pclm, xps}`, all `rc=0` with non-empty output and ÍNTEGRO verdict. Seeds `.ps` and `.eps` it generates the Ghostscript itself from the PDF of the corpus (`ps2write`, `eps2write`).

**Gotenberg/Chromium, complete census: 25 of 25 actual.** `{html, htm, xhtml, md, url} × {pdf, png, jpeg, jpg, webp}` by its real HTTP API (`/forms/chromium/convert/*` and `/forms/chromium/screenshot/*`). The five output firms were checked in process: `pdf`, `png`, `jpeg`, `webp`, all right. **The screenshot route, which is what makes Gotenberg declare `png/jpeg/webp`, works.**

**Gotenberg/LibreOffice: 2 nominal 30 assessed.** Both of you, with your literal error:

| Edge | HTTP | Error |
|---|---:|---|
| `epub → pdf` | **500** | `LibreOffice failed to convert the document 'entrada.epub'` |
| `dbf → pdf` | **500** | `LibreOffice failed to convert the document 's.dbf'` |

`epub → pdf` **reproduces for the third time, and for a third way**, what E1 §8.1 I've already measured twice: it's a free office fault inside the ConvertX container (`rc=1`), fault through Gotenberg (HTTP) 500) and **works with Calibre** (26 817 B, untouched sentinel). It is not a nominal edge of the graph: **is a nominal edge of an engine.**

**And the bias of this census must be said integer: 72 of the 102 LibreOffice extensions could not materialize.** They are the inherited proprietary formats that LibreOffice **reads** and **he doesn't write** (`123`, `wk1`, `wpd`, `pages`, `key`, `numbers`, `hwp`, `cdr`, `lwp`, `mcw`, `vsd`…). The seeds were generated with `soffice --convert-to` inside `filex-convertx` from two bases (text `.odt` and leaf `.xlsx`) more the corpus, which gave 30. **That's him 3,1 % is, like all else of this line of work, a lower cot.** **[PENDING]**

---

## 9. C13 — qpdf and Tesseract: the cost of integration, measured

`aristas-nominales.md` §8 closes 5 of the 7 cases `no_evaluable` of `referencia.json` and leave two open because **`qpdf` and `tesseract` are the only two engines that don't bring any image up**. The order asks to measure what it costs to add them **in container**.

**It's eight lines from Dockerfile, 28 seconds and 50 MB. [STEAD]]**

```dockerfile
FROM ghcr.io/c4illin/convertx:latest
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      qpdf tesseract-ocr tesseract-ocr-spa tesseract-ocr-eng \
 && rm -rf /var/lib/apt/lists/*
```

| Metric | Value |
|---|---|
| Construction time | **28,1 s** (17,3 of `apt-get`) |
| Image size | 5,73 GB → **5,78 GB** (**+50 MB, +0,9 %**) |
| Versions | **qpdf 12.4.0**, **Tesseract 5.5.0** + Leptonica 1.86.0 |
| OCR languages | `eng`, `osd`, **`spa`** — **and this solves the note of passage CLAUDE.md §2**: no need to distribute 2–4 MB by hand language or depending on `tessdata` that left PDFgear |

**Case 6 — qpdf: 7 of 7 operations, all `rc=0`. [MEASURED]**

| Operation | Bytes | ms |
|---|---:|---:|
| `--linearize` | 3 814 | 563 |
| `--encrypt "" ownerpw 256` | 3 014 | 835 |
| `--password=… --decrypt` | 3 203 | 316 |
| `--check` | 195 | 404 |
| `--json` | 4 333 | 1 068 |
| `--split-pages` | 1 408 | 117 |
| `--empty --pages … --` (fusion) | 1 586 | 171 |

**Case 5 — Tesseract on PDF scanned.** Rasterized with Ghostscript **a dpi native** (rule R1) and CER with the metric **accentuated** (`ocr_eval_p2.py`, copy `ocr_eval_tildes.py`; `ocr_eval.py` it's arne shared and it's not touched):

| Document | native dpi | CER to 150 dpi | **CER to native dpi** |
|---|---:|---:|---:|
| `patologico_escaneado` | 200 | 0,00 % | **0,00 %** |
| `escaneado_d1` | 150 | 0,00 % | **0,00 %** |
| `escaneado_d2` | 100 | **0,00 %** | **32,10 %** |
| `escaneado_d3` | 100 | 100,00 % | **100,00 %** |
| `escaneado_d4` | 200 | 82,89 % | **51,15 %** |

**Three things to get out of that board:**

1. ~~**Tesseract 5.5.0 external failure `d3` returning a file 0 bytes.** The Tesseract **in Ghostscript** flaws in the same document **hallucinating** (165,8 % of CER, `verificador-ghostscript.md`). **Same nominal motor, two opposite modes of failure** — the difference has to be in the preprocessing that applies each wrapper. It is material for the heuristic of severe degradation (B7): **a motor that returns 0 bytes and another that returns more text than the reference are the same signal of failure seen from two sides.** **[PENDING]** to isolate the cause.~~ **CLOSED
   the 03/09/2026 by worker2 (`C24`, round 9) — `bench/psm-gs-y-crudos.md` §1, and the cause was NOT preprocessed.** It was the `--psm` by default, without further: the external Tesseract of this table does not declare `--psm` (stays in the 3 factory, which about `d3` it's quiet —
   `CLAUDE.md` pitfall 8, «psm 3/4 back 0 bytes”), and the Ghostscript is behaved as `--psm 6` —**INFERED by behavioral footprint, not probe directly: there is no switch that displays the parameter**—, on the same document aluciona (my own pitfall 8, «psm 6/11 back 113,92 % and 188,61 %»). **Same engine, same document, `--psm` different by default: silence and hallucination are that only
   parameter, not two different preprocesses.**
2. **`escaneado_d2` it's a counterexample to the rule R1, with n=1.** A 150 dpi gives **0,00 %** and his 100 native dpi da **32,10 %**. `clamp(nativos, 100, 200)` he assigns to him 100 and **gets worse**. The rule was measured on neuron engines; **Tesseract is not one of them** and your line detector seems to need more pixels. **[PENDING]**: sweep the curve for Tesseract before applying it R1.
3. **In `d4`, in return, R1 acerta long**: 82,89 % to 150 dpi versus **51,15 %** to 200. AND **51,15 % leave Tesseract the worst of the five engines** of the corpus d4 (PaddleOCR 19,30 · RapidOCR+normalization 18,62 · Docling+RapidOCR 36,91 · RapidOCR ONNX 41,78 · EasyOCR 61,41). **It still has a decisive advantage: VRAM 0 and it goes in the same container as the rest.**

> **The cost of real integration of 7 cases `no_evaluable` is measured: two engines, 50 MB, 28 seconds.** It is not an argument against adding them: it is a proposition. **[MEASURED]**

---

## 10. Consequences for FileX Design

1. **The product promise can be written, and is more modest than it seemed.** *«FileX Delivers 3 226 edges that ConvertX declares and does not meet, with the same engines and without asking for anything to the user»* — a **10,2 %** of the nominal edges, adding a channel of metadata, **5 930** (18,8 %). What **no** you can promise it's the other 81,2 %.
2. **The viable minimum edge gains its sixth dimension, and the sixth is the one that commands the most.** E1 she left her in `(origen, destino, motor, parametrización, build)`. This work confirms that **`build` decide 19 of the 33 dead departing semiarists of FFmpeg** —the encoder is simply not compiled—and that **`parametrización` decide others 8**. A catalog that doesn't carry the two lies as soon as you change the machine.
3. **Category 2 it forces to decide something that is not decided today: what FileX does with the 17 raw formats.** They're real edges that **require four data that are not in the file** (geometry, depth, channels, interlacing). The three possible outputs are: (a) ask the user, (b) save them in a *steel* when FileX himself wrote the file, or (c) **erase them from the catalogue declared**. Declaring them and not being able to fulfill them is the **silent failure** that `saturacion-herramientas.md` §8 measured the 15–17 %.
4. **`imagen → pdf` needs a density adjusted to a page, not a fixed density.** `-density 150` removes the mark P7 but it keeps producing a A3 the right rule is **calculate density so that the image fits on the target page**: 6 of 6 degradations disappear and the page leaves exactly A4.
5. **`-frames:v 1 -update 1` is the flag with the best cost/benefit ratio of the report.** Recover **13 of the 27** the edges of the residue, and their absence is the cause of a part of the `Invalid argument` that E1 found 69 times.
6. **The rule “force what you are” needs an exception.** With `image2`, forcing the codec by default is worse than not forcing it (§7.2). The formulation that survives is: **force the muxer, the mapping of tracks and the restrictions of the encoder; do not force the codec when the muxer deduces it from the extension.**
7. **All skill probing has to pair writer and reader of the same engine** (§7.1), or the map that comes out will be measured against files that are not what they say they are.
8. **When the signature vocabulary does not cover the destination, a third party is required.** Control §7.3 removed 4 of 32 recovery. In production that third is the extension of the vocabulary that asks for C14; as long as it doesn't exist, **an outside of the vocabulary cannot be declared alive, only “without refusing»**.
9. **The documentary surface is where the graph is held.** 3,1 % nominal in gs+Gotenberg (§8) and 3,0 % in the PDF stratum E1, measured by independent paths. **If FileX has to choose where to promise, it's here.**
10. **qpdf and Tesseract enter 50 MB and 28 s.** There is no cost argument to leave them out.

---

## 11. What this report has not measured — **[PENDING]**

1. **The 54,78 % indeterminate is still undetermined.** Worse: when reviving semi-edges of entry, **2 868 edges pass from "dead" to "no verdict"»** (their other half could never materialize). They are counted as nominal in the conservative figure, and **could be additional recoveries**. Close it still requires the corpus describing C16.
2. ~~**The depth of third-party crudes.** All measured are files that ImageMagick himself wrote to 16 bits `.rgb` of 8 bits of other origin **I'd give garbage with the same flag**, and you don't know how many people have it 8 bits.~~ **Partly closed 03/09/2026 by worker2 (`C25`, round 9) — `bench/psm-gs-y-crudos.md` §3.** A crude `.rgb` of 8 genuine bits/channel, written by **ffmpeg** (no ImageMagick — another
   actual origin), **it's not garbage** with the rule that §4.1 I already prescribed (to devise the depth of bytes ÷ pixels, not to assume it): the rule predicts 8 bits and the MRI against the reference is **0, exact**. And the fear of the slope was asymmetrical: sub-summer depth (read a crude of slope 16 bits with `-depth 8`, already measured in §4.1) is the PELIGROSO fault because it is silent; over-assuming it (reading a crude of 8 bits with `-depth 16`,
   measured now) is AUTOPROTECTOR — ImageMagick asks for twice as many bytes as there are and refuses to write anything (`rc≠0`). Go on **PENDING**, and in the strict sense: only one format (`rgb` flat), a geometry and an external producer — not how many people in the real world have their crudes to 8 bits, which is not measurable from this repository.
3. **`bayer` and `bayera`** have no ideal reference: your recovery is **as at**, not demonstrated (≈366 edges, 0,2 points).
4. **The 4 semi-edges of output who resisted the sweep** (`amv`, `gxf`, `mlp`, `thd`) and the 11 edges of residue with `received no packets`. Two attempts spent on each.
5. **72 of the 102 gotenberg/Free extensions** they're still without seed 3,1 % of C17 is lower.
6. **The dpi curve of Tesseract.** `escaneado_d2` refute R1 for this engine with n=1. He hasn't swept away.
7. ~~**The cause of asymmetry between the external Tesseract (silence) and the Ghostscript embryo (aluination))** on `escaneado_d3`.~~ **CLOSED on 03/09/2026 by worker2 — see the point correction 1 of §10: is the `--psm` by default (3 compared with the 6 Ghostscript inferred), not the preprocessed.**
8. **If these edges are asked.** The usual thing remains open: recover `mxf → sgi` it's not worth the same thing to get back `png → ico`. Of the 27 recovered from the residue, **family members `ico` are the only ones that a real product serves every day**.
9. **Cost in time of P2-INV compared with the invocation of ConvertX.** It has not been measured: to probe the muxer and the cod adds two process releases by arista, cacheables, but not quantified here.

---

## 12. What's left on disk

`bench/salidas-invocacion/` — **1,09 MB** in 112 files after rotting **380 MB** regenerable: `pool/` (225 MB of seeds), `pool2/`, `pool3/`, `sem_c17/`, the eleven `tmp_*/`, `aristas.json` (5,8 MB), `marco.json` (0,9 MB) and binary `c13/`. `MANIFIESTO.md` it's a name, `sha256`, size and **the exact order** of each file, plus the full execution order.

| File | Description |
|---|---|
| `inventario_e1.json` | Failures E1 extracted and classified: 34 + 37 semi-edge, 118 nominal edges |
| `semi_in_p2.json`, `semi_in_p2b.json` | The two rounds on the entrance semi-edges |
| `crudos_p2.json`, `crudos_ideal.json` | The 20 raw with its deep sweep and its MRI against the ideal reference |
| `semi_out_p2.json`, `semi_out_p2b.json` | The two laps on the demists of output, with the encoder probe |
| `resid_p2.json`, `resid_p2b.json` | The 118 nominal edges, each with its base line ConvertX and its P2-INV |
| `validacion_p2.json`, `validacion_p2_extra.json` | Positive anti-false control `magick identify` and `ffprobe` |
| `densidad_p2.json` | The three invocations of `imagen → pdf` with its page size in mm |
| `c17.json`, `c17b.json` | The Ghostscript and Gotenberg census |
| `c13/res.tsv`, `c13/res_ocr.tsv`, `c13_cer.json` | qpdf and Tesseract within `filex-c13`, with your CER |
| `final_p2.json`, `resumen_p2.json` | Accounting and the figure with its interval |
| `testigo.jsonl` | The two noise witnesses |
| `verificador_p2.py` | Frozen copy of the verifier (P3 edits the original in parallel) |
| `Dockerfile.c13` | The two engines missing, in eight lines |
| `_p2_*.py`, `c13_*.sh` | Instruments, reproducible |

**The image `filex-c13` built** (5,78 GB, share layers with the base 28 with the Dockerfile.
