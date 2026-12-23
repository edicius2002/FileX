# FATE samples and supported conversion routes (C28, C16)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/fate-y-aristas.md)

**Task R11 · worker2, CPU/Docker lane, `edicius2002/filex-cpu`.** Order:
cheap `C28` (the 8 `sin_clasificar` + the 17 of 23 without trying) before playing FATE; then `C16` with FATE. The first two rows are complete; the third (the 56 that no engine writes) is left out — why, §3.

**Machine:** *worktree* `C:\Users\krato\orca\workspaces\FileX\filex-cpu`. Windows 10, Python 3.11.9. **worker1 has the card** on the GPU lane of the round 11 (`N31`,
`N26`): it didn't touch **48 %** (`wmic cpu get loadpercentage`) during the batch — moderate load, shared with worker1. Docker (`29.4.3`) up with
`filex-convertx`, `filex-snapotter(+pg,+redis)` and `filex-gotenberg8` healthy, 12 h of uptime, checked before touching anything. **The corpus FATE** (`D:\Work\research\fate-suite`, 1,3 GB, 2 529 files, 303 subdirectories) referred by absolute route and did not copy, did not version, did not enter `corpus/`.

**Date:** 03/09/2026.

---

## 1. `C28`-cheap: the 8 `sin_clasificar` and 17 of the 23 without trying

### 1.1 The 8 `sin_clasificar` — the `stderr` truncated, reproduced integer

`firmas-cierre.md` §4.4 diagnosed the unsolved cause: the original census (`_censo_firmas.py::corre()`) save only `(p.stderr or "")[-400:]`. The 8 formats —`8bimwtext`, `app1jpeg`, `clip`, `iptcwtext`, `jpt`, `mask`, `matte`, `thumbnail`— reproduced with the SAME invocation (`magick <entrada> -auto-orient <salida>`, same seed `a1.png` of 64×48 with random noise, this time without truncating
separate control confirms that JPEG2000 writes well on this build (`.jp2`, `rc=0`, 20 351 B) — to isolate “this build has no JP2» of "this variant of JP2 fails».

**Results, in three classes — MEASURED:**

| Format | `rc` | Full message | Real class |
|---|---:|---|---|
| `clip` | 1 | *«image does not have a clip mask»* | metadata/channel absent in the |
| `mask` | 1 | *«image does not have an mask channel»* | metadata/channel absent in the |
| `matte` | 1 | *«image does not have an alpha channel»* | metadata/channel absent in the |
| `thumbnail` | 1 | *«image does not have a EXIF thumbnail»* | metadata/channel absent in the |
| `jpt` | 1 | *«unable to encode image file»* (`error/jp2.c/WriteJP2Image/1271`) | the delegate JP2 does not support ESTA variant (control: `.jp2` it works) |
| `8bimwtext` | **0** | *(empty: neither stdout, nor stderr, nor file)* | double silence — see 1.1.1 |
| `app1jpeg` | **0** | *(same as above)* | double silence |
| `iptcwtext` | **0** | *(same as above)* | double silence |

**4 of 8 (`clip`, `mask`, `matte`, `thumbnail`) are the MYSELF class that the existing bucket “metadato, not formatting»** (8 formats: `8bim`, `app1`, `exif`, `icc`, `icm`,
`iptc`, `iptctext`) **— the regimen that classified them did not reach them, not because
cause was different.** The pattern `No (8BIM|APP1|IPTC|color profile|EXIF)[^.]* data
is available` requires the phrase “data is available”. ImageMagick instead used “does not have a/an X” for these four sources, meaning that the channel, profile, or mask was absent. **The "qualmetato, non-format" comes from 8 to 12; the remedy is the same: an entry that carries that data.**

**1 of 8 (`jpt`) is a new class: the delegate YES exists but not this variant.** It is not “falta a ticket”: it is that the own writing code JP2 (`error/jp2.c/WriteJP2Image`) rejects the profile `jpt` with a build that does write
`.jp2` closer to “another engine or other build” than “metadato”».

#### 1.1.1 The finding that was not on the slope: double silence

**3 of 8 (`8bimwtext`, `app1jpeg`, `iptcwtext`) they have no message to capture because there is no RRROR: there is a `rc=0` that writes absolutely nothing** — neither the file ordered, nor `sal-0.ext`, not a stdout line or stderr. Tracking where the `sin_clasificar` original: **these three are NOT in ImageMagick's LOCAL Census** (`firmas_censo_local.json` he doesn't have them), **come from the census of the
CONTENTION, AND THE ENGINE `graphicsmagick`**, it does fail — with `rc=1` and **error completely empty** (`"errores": ["rc=1 "]`, (i) Verbatim): **GraphicsMagick fails in silence (`rc=1`, zero explanation) and local ImageMagick “successfully” in silence (`rc=0`, zero bytes written).** Neither of the two engines gives a usable track; the `rc=0` ImageMagick is the most dangerous of both of us because **a
`rc=0` without verifying the output file would be read as correct conversion** — is the same family of failure that motivates the point 5 (check what the engine WRIVER WROW, not what it declared) **PENDING** blush if there is an ImageMagick flag that makes it fail instead of silent; this round has not been searched.

### 1.2 The 17 of 23 «with better invocation” — probe, not deducted

`firmas-cierre.md` §4.4 I had already written 6 of the 23 (`h261`, `h263`, `dnxhd`, `dts`,
`mlp`, `thd`). They left 17: 15 `EINVAL` (`302`, `amv`, `avs2`, `chk`, `dnxhr`, `gxf`,
`js`, `mmf`, `rco`, `roq`, `sup`, `tco`, `tun`, `vbn`, `xface`) + 2 `AVERROR_INVALIDDATA` (`dv`, `flm`). The census only kept the ETIQUETA from the `rc`, not the actual restriction —**performance probation** with `ffmpeg -h muxer=X` / `-h encoder=X` before writing a single line of invocation, not deducted from the documentation.

**14/17 written in truth, with DOS seeds each and common prefix stable — MEASURED, same method as `_c28_prueba21.py`:**

| Format | Real Restriction (sound, not guessed)) | Stable prefix |
|---|---|---:|
| `302` (daud) | **exactly 6 channels** to **96 000 Hz** — two chained restrictions, each uncovered when fixing the previous | 10 B |
| `amv` | **2 mandatory streams** (video+audio) + audio to **22 050 Hz** + `-block_size 882` (the FFmpeg himself suggests it: *«Try -block_size 882»*) | 64 B |
| `avs2` | pure video, **without** audio track (the muxer does not support it) | 64 B |
| `dnxhr` | explicit DNxHR profile (`dnxhr_hq`) + `yuv422p` | 64 B |
| `gxf` | PAL geometry (720×576) + `mpeg2video`/`pcm_s16le` explicit | 64 B |
| `mmf` | 44 100 Exactly Hz (a seed was born to 48 000 and the muxer rejected her) | 64 B |
| `rco`, `tco` | `g723_1` to 8 000 Hz — **same fix as `C25`, round 9** | 0 B (raw, no header — expected) |
| `roq` (video) | `yuvj444p` explicit (the `roq_dpcm`/22 050 Hz audio was already set on `C25`) | 26 B |
| `tun` (alp) | **22 050 Hz exact** — *«Sample rate must be 22050 for TUN files»* | 16 B |
| `vbn` | co-coded and `pix_fmt` explicit (`image2` I guessed the codec wrong by default) | 64 B |
| `xface` | **48×48 fixed** + `pix_fmt monow` (the encoder only supports that pixel format) | 0 B (raw, waited) |
| `dv` | NTSC 720×480@29,97 + `yuv411p` | 64 B |
| `flm` (filmstrip) | `pix_fmt rgba` explicit | 0 B (raw, waited) |

Four (`rco`, `tco`, `xface`, `flm`) give **common prefix 0 bytes: they are raw formats without header, and that is what is expected, not a failure** — the same conclusion as
`C25` he's already measured `g723_1`. The others 10 give stable header 10 to 64 bytes.

**2/17 they have no invocation to fix: this build of FFmpeg DO NOT TRAKE the codec.**
`ffmpeg -h encoder=jacosub` and `-h encoder=hdmv_pgs_subtitle` - You're both right *«no encoders for it are available»*. **`js` and `sup` they were wrongly wrapped like
`EINVAL`** (the actual failure occurs when trying to open a non-existent encoder for an OBLIGATORIO stream, and that manifests itself as `Invalid argument` instead of the
`AVERROR_ENCODER_NOT_FOUND` textual that give the optional codecs) **and actually belong to the SAME class than the 11 `AVERROR_ENCODER_NOT_FOUND` already known: another engine or other build, not a flag.** It's a real refinement of the casting
`firmas-cierre.md` §4.4, not a cosmetic review.

**1/17 (`chk`, `webm_chunk`) is not a flag: it is OTHER PARADIGMA of invocation.** Demands to fragment the output in several files (`chunk_start_index`, a separate header file) — there is no way to solve it with a `-c:v`/`-s` because the CONTRACT itself of "an output file" does not apply to this muxer. It is declared apart and does not force itself into the mold of the others 16.

### 1.3 Balance of `C28`-cheap

**22/25 cells of this half are closed with direct evidence** (14 written invocations + 4 reclassified to the metadata bucket + 1 reclassified to under delegate + 3 diagnosed with the exact mechanism of double silence
**2 in the extended "other motor/build" bucket** (`js`, `sup`) and **1 in a paradigm of invocation not covered** (`chk`). No need for FATE.

---

## 2. `C16` — the 54,78 % undetermined: a measured number, not a sample of 2 529

### 2.1 What is measured and why not 2 529 cells

The 75 874 "indetermined" edges are because their ORIGEN format is one of the
**445** that **no local engine knows ESCRIBIR** (`bench/salidas-aristas/ semi_entrada.json`+`semi_entrada2.json`, `estado == "no_materializable"`: 359 of FFmpeg + 86 without being able to produce a file of that format, the ENTRADA semiarist could never be tested. FATE solves exactly that lack:
are REALES files, not manufactured by the engine itself that would then read them (which would be the favorable bias already declared in `aristas-nominales.md` §2.2).

**They haven't blushed 445**, and it doesn't need to: you take a **sample stratified by availability** — the formats whose directory name in FATE matches the name of the format — and it is declared exactly that bias, it is not hidden.

### 2.2 The pairing, and its declared bias

**69 of the 445 (15,5 %) have a deputy director in FATE with the same name**: 68 of FFmpeg, 1 of ImageMagick (`heif`). **It's a sinking bias, not a random sample**: FATE organizes its deputy Directories by decoder, and the formats that have their own name in FATE tend to be those that once motivated a dedicated test case — that is to say, **formats with more mature and more proven implementation**
in FFmpeg, which sesges the show to the optimistic side. Two dubious couples declare themselves apart: **`imf`** paired with `ASSETMAP.xml` (an index, not a media file — MFI is a multi-fichero package) and **`gsm`** with `ciao.wav` (GSM embedded in WAV, not the `.gsm` raw without header than the extension names). Both count on the result with their declared actual file; the imperfect match is not dissimulated.

### 2.3 Level 1 — the input semiarist, with real files: 67/69 VIVA (97,1 %)

Misma invocation that `_semi_in.py` (pitfall 79): FFmpeg contra `["mkv","wav","png"]` in that order, ImageMagick against `["png"]`, cap 25 s, level criterion 1 (enough of a living destiny). **MEASURED**, n=69:

| | n | VIVA | MUERTA | % live |
|---|---:|---:|---:|---:|
| ffmpeg | 68 | 66 | 2 | 97,1 % |
| imagemagick | 1 | 1 | 0 | 100 % |
| **total** | **69** | **67** | **2** | **97,1 %** |

The two dead: **`evc`** (MPEG-5 EVC, a young codec — FFmpeg does not decode it in this build) and **`imf`** (the dubious couple §2.2: `ASSETMAP.xml` is not a media file, so your "death" doesn't say anything about the real support of MFI).

**97,1 % it's MUY higher than it is 48,6 % of the Scenario B** (which assumed that the undetermined behave like the YA MEASURED rate of their own motor on the materializable stratum. With the moisturizing of bias §2.2 declared — this sample favors mature formats—, **is direct evidence that Scenario B was conservative for the stratum that FATE can achieve**: at least a substantial part of the 75 874 undetermined are not a real question sign, they are
living edges that could never be tested for lack of file.

### 2.4 Level 2 — sample of real edges, 6 destinations by origin: 269/402 (66,9 %)

On the 67 living origins, 6 fixed destinations that cross family (video `mkv`, image `gif`/`png`, audio `mp3`/`wav`/`flac` for FFmpeg; `png`/`jpg`/`webp`/`bmp`/
`tiff`/`gif` for ImageMagick). **Criterion: `rc==0` and `bytes>0` (pitfall 75) — NO contract 5 full points that you use `aristas-nominales.md` for its 23,1 %.** The bar difference is explicitly stated: this number is a **cheaper floor** on a stratum that the original sample never covered, not a replacement of that.

| Target | good/probated |
|---|---:|
| `mkv` | 66/66 |
| `mp3` / `wav` / `flac` | 50/66 each one |
| `gif` | 42/67 |
| `png` | 7/67 |
| `jpg`/`webp`/`bmp`/`tiff` (ImageMagick) | 1/1 each one |

**269/402 = 66,9 %.** `mkv` is almost universal (FFmpeg envelops almost anything in Matroska); `png`/`gif` they fall because many origins are pure audio, without video that rasterize — the same pattern of "other family costs more" than
`aristas-nominales.md` §6 I've already measured. **67/67 origins have AL MENOS a good destination** of the 6 tested, consistent with the 97,1 % level 1 (redundancy of control: `mkv`/`png` appear in the two tandas and are not contradicted).

### 2.5 What this changes — and what NOT

**The table of Scenarios of `aristas-nominales.md`.** What is provided is a REAL measurement on a sub-sample of the 75 874 (69 of 445 formats, 402 of the edges that hang from them), with two levels and their declared criteria:

| Level | n | rate | criterion |
|---|---:|---:|---|
| Semiarist of entry (Is there a living destination?) | 69 origin | **97,1 %** | rc==0, bytes>0, 1 of 3 destinations enough |
| Arista (origen×destino) | 402 pairs | **66,9 %** | rc==0, bytes>0, without a fidelity contract |

The two figures are **above** of the 48,6 % of Scenario B, and the semi-edge is near the 77,5 % of Scenario C (top). **With the bias of §2.2 declared** (formats with more support in FATE tend to have better support in FFmpeg), the defendable is: **the 54,78 % undetermined It does NOT behave uniformly as Scenario B assumes it; for the subset that FATE can materialize, it is behaved
behaves quite closer to Scenario C.** Close the 54,78 % whole — the 445 complete formats, no 69— go on **PENDING**, and would require or find more real files from the 376 formats that FATE does not name equal (sample jars of each format, one to one) or accept the coverage bias as definitive.

---

## 3. What was left out, explicitly

**The 56 destinations `C28` that "no engine writes" have not touched this round**, beyond a free cross: 3 of the 15 that `firmas-cierre.md` §4.4 it was called “need FATE or a new engine» (`oma`, `vc1`, `evc`) **they've got a data** because they turned out to be in the sample as well C16 —`oma` and `vc1` VIVOS, `evc` DEAD—but he hasn't gone to get the 12 the remaining tables have not been rebuilt
`firmas-cierre.md` §4.4 the order of the order put `C28`-cheap before FATE precisely because the piece that FATE solves **already has a measured ceiling: it closes like a lot 15 of 56** (`firmas-cierre.md` §4.4) — with the budget of this round already spent on closing `C28`-cheap whole and get him out `C16` a number with two measurement levels, complete those 15 the rest would have been to polish a roof already known instead
to open new ground. It remains for a future round, with the advantage of the matching methodology by name of `c16_semi_entrada_fate.py` is directly reusable.

---

## 4. Verification

**Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, Python 3.11.9, `win32`.

**Environment:** Docker up (§0, verified before the suite — pitfall 94), without GPU taken, CPU shared with worker1 to 48 % during the batch.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q
```

**What was left out of the check and why:** this is round **he didn't touch any files `filex/`** — all the work is bank research (`bench/`) about external motors (FFmpeg, ImageMagick, FATE). There is no product code to verify beyond the existing suite, which runs unchanged to confirm that nothing was broken by accident (no file of the existing suite) `filex/` touched, no risk of regression
but it runs anyway by discipline).

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe ci/integridad.py
```

**Machine state:** declared in the head and in §0. **`N30`** (the two intermittent tests) did not come red in this batch.

---

## 5. Outputs on disk

`bench/salidas-fate-y-aristas/` (8 files: 4 scripts + 4 `.json` of result) — see `MANIFIESTO.md`, with `sha256`, sizes and exact orders. Without binaries: the temporary directories of each script are created and deleted at the end. The FATE corpus was referred by absolute route and was not touched or copied.
