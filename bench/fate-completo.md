# FATE coverage and remaining C28 and C16 cases

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/fate-completo.md)

**Task R1 · worker11, CPU/Docker lane new, `edicius2002/filex-fate-completo`.** Direct continuation of `bench/fate-y-aristas.md` (worker2, round 11). Two tasks: go and find FATE 12 formats `C28` that the worker2 roof already left measured (`firmas-cierre.md` §4.4: FATE closes at a very close 15 of 56, and those 15 only 3 had bounce data) and expand the sample `C16` (69 of 445) with **alias** — formats whose formats
demuxer/coder has a name other than the subdirectory of FATE that contains them.

**Machine:** *worktree* `C:\Users\krato\orca\workspaces\FileX\filex-fate-completo`.
Windows 10, Python 3.11.9. **It didn't touch the GPU** — all work is FFmpeg/ImageMagick at CPU. Docker (`29.4.3`) up with `filex-convertx`, `filex-snapotter(+pg,+redis)` and
`filex-gotenberg8` healthy (`docker ps -a` checked before start), although this round did not require any container — all work is about native binary (`ffmpeg`/`ffprobe`/`magick`). **The corpus FATE** (`D:\Work\research\fate-suite`, 1,3 GB, 2 529 files, 303 subdirectories) referred by absolute route, did not copy, did not version, did not enter `corpus/`.

**Date:** 03/09/2026.

---

## 1 · `C28` — the 12 other than the roof 15/56

`firmas-cierre.md` §4.4 he measured that, of the 56 destinations that "no local engine can write", **FATE closes at a very close 15** (11 `AVERROR_ENCODER_NOT_FOUND` + 4 that the engine says directly that it does not know how to write), **and not even good**: FATE is a corpus para *decoding*, not a sample *written* with which to measure the writing marker 15, worker2 already had rebound data from the sample `C16` for 3
(`oma` VIVO, `vc1` VIVO, `evc` DEAD), without going to look for the 12 remaining:
`ac4 avs3 bit c2 cavs cvg dzi lbc nia nii pml rcv`.

### 1.1 The 4 that are not from the domain of FATE — declared, not a failure

`dzi`, `nia`, `nii` and `pml` are the "motor does not know how to write" vips — Deep Zoom Image (Tessera pyramid), NTI ×2) GIMP palette. **They are not audio/video codecs**: FATE is the corpus in accordance with FFmpeg and **has no subdirectory or a single file of any of the three types** between its 2 529.
`os.path.isdir` gives `False` for the three names, and there are no reasonable aliases to search — a NIfTI file or a Pyramid DZI do not have "another name" in a video corpus. It is a data, not a method gap.

### 1.2 The 8 of FFmpeg — 2 Direct VIEWS, 5 not found, 1 collision declared

Same exact method `c16_semi_entrada_fate.py` (pitfall 79): targets
`["mkv","wav","png"]` in that order, enough one alive, tope 25 s, criterion `rc==0 && bytes>0` (pitfall 75). First, the codec REAL alias of each format was sought — already probed by worker2 in `bench/invocacion-aristas.md` L151 (`bit→g729`, `c2→codec2`,
`cavs→cavs`, `cvg→adpcm_psx`, `lbc→ilbc`, `rcv→wmv3`)— and then he searched for that alias in FATE, by directory and, if not, by extension in the entire corpus:

| Format | Royal codec | Directory in FATE? | Extension `.<fmt>` in FATE? | Result |
|---|---|---|---|---|
| `cavs` | cavs | **YES** (`cavs/`) | — | **VIVA** |
| `rcv` | wmv3 | no (but the codec lives in `vc1/`) | **YES**, 2 files in `vc1/` | **VIVA** |
| `bit` | g729 | no | **YES, 231 files** | **COLISION, declared — see 1.2.1** |
| `ac4` | ac4 | no | no | not found |
| `avs3` | avs3 | no | no | not found |
| `c2` | codec2 | no | no | not found |
| `cvg` | adpcm_psx | no (`argo-asf/` exists but it is OTRO format of Argonaut) | no | not found |
| `lbc` | ilbc | no | no | not found |

**`cavs` — VIVA, with a nuance that the directory itself already hid.** `cavs/` has two files: `cavs.mpg` (2 048 000 B, one `mpeg` with the track `Video: cavs` clean) and
`bunny.mp4` (177 752 B, a flow `cavsvideo` raw). The script, by design, takes the MÁS PEQUEÑO —`bunny.mp4`— and conversion to `.mkv` returns `rc=0`, 465 243 B: **VIVA for the cheap criterion.** But `ffprobe` about that same file *«weighted prediction not yet supported»* and *«no frame decoded»* **55 times** in the log of conversion, and
`.mkv` resulting only has 60 frames for 2 s a 30 fps with dozens of them failed `cavs.mpg` (the largest file in the same directory): **decoding clean, 0 warnings, same `rc=0`.** **The heuristic "gets the smallest file" can choose the most degraded sample in the directory** — cheap criterion (`rc==0 && bytes>0`) he doesn't distinguish it, and both count as VIVA, but
one is a complete reading and the other a partial reading with lost frames. Dato for those who reuse the method: **the minimum size is not proxy of "Best sample quality"**.

**`rcv` — VIVA, clean.** There is no directory `rcv/`, but the codec that declares that fate (`wmv3`, probe by worker2) YES has real files with that exact extension inside `vc1/`: `SMM0005.rcv` and `SMM0015.rcv`. `ffprobe` natural (without force) already detects them as demuxer `vc1test`, stream `Video: wmv3 (Main)` — match the codec expected. Conversion to `.mkv` gives `rc=0`, 410 350 B, **0 "no frame warnings
decoded or "not supported""** in log: clean reading.

#### 1.2.1 `bit` — 231 candidates by extension, 0 genuine: the pitfall 70/73 again

Search `*.bit` in FATE returns **231 files**, but they're all in
`hevc-conformance/`, `vvc-conformance/` and `mp3-conformance/`: are raw bitstreams of
**HEVC, VVC and MP3**, not G.729. `.bit` is the generic extension that these three sets of conformity use for "bitstream raw without container", and coincides by chance with the extension that the muxer `bit` FFmpeg uses for G.729. **It was checked with `ffprobe` before using any**: on `mp3-conformance/si.bit`, natural self-detection (without force formatting) identifies it as **HEVC** (`Video: hevc (Main),
2560x1600`) — el contenido real gana la probabilidad sobre la extensión. Forzando `-f g729` sobre el MISMO file, ffprobe "acepta" leerlo como G.729 (`Audio: g729, 8000 Hz, mono`) **sin ningún error** — lo cual no prueba nada: G.729 es un formato crudo sin cabecera ni marcador, así que CUALQUIER secuencia de bytes "se deja" interpretar como G.729 muestra a muestra. **Es la misma familia que la trampa 73 (`3ds`/TIFF) and the 70
(`.pcd`/`mpegaudio`): a shared extension does not test the same format**, and here the same format (cross, without marking) makes not even a forced attempt to serve as a control: **`bit` remains unmarried in FATE**, and it doesn't count as a right.

### 1.3 Balance of the 12

| Result | n | Formats |
|---|---:|---|
| **VIVA** (real file, decode) | **2** | `cavs`, `rcv` |
| Not found in FATE (ni directory or extension) | **5** | `ac4`, `avs3`, `c2`, `cvg`, `lbc` |
| Declared extension collision, not genuine | **1** | `bit` |
| Outside FATE domain (vips format)) | **4** | `dzi`, `nia`, `nii`, `pml` |

**With this, the 15 completes of the roof `firmas-cierre.md` §4.4 they're left with direct data, one by one**: `oma` VIVO, `vc1` VIVO, `evc` DEAD (rebound of `C16`, worker2) +
`cavs` VIVO, `rcv` VIVO (this report) = **5 with confirmed actual reading** (4 living, 1 and dead), and **10 without real file profitable in FATE** (5 not found, 1 collision, 4 out of domain). **The slope §8.2 of `firmas-cierre.md` ("go get the 12 remain closed.** This **no** changes the declared roof —FATE still does not provide ESCRITURA capacity for any of the 56, and "not even good" was still
being the right sentence even for `cavs`/`rcv`: confirms that the LECTURA codec exists and works, not that FFmpeg can Wraith that destination. What closes is the question "Is there more real files to look?", and the answer is not to 10 of the 12.

---

## 2 · `C16` — the sample of aliases: n=69 → n=95

`c16_semi_entrada_fate.py` (worker2) pairs by **directory name identical to format name** — 69 of 445. The order asks to go beyond **aka known**:
formats whose demuxer/decoder in FFmpeg or ImageMagick has a name other than the subdirectory of FATE that actually contains them.

### 2.1 Method: Each candidate verifies BEFORE spending on the batch

A naive fuzzy-match (normalize scripts/underscores and search for subchain) on the 376 remaining formats (291 ffmpeg + 85 ImageMagick) returns **79 candidates**, and most are noise by subchain coincidence (`nfo` "fits in" inside
`h264-conformance` because it contains the subchain `nfo` in "co"**nope**rmance"; `mac` ""suits" with `smacker`; etc..). **Each candidate smiled with `ffprobe` SIN FORCE format** before using it — if the demuxer that FFmpeg actually detects in the smaller file of the candidate directory matches the name of the alias, it is accepted; if not, it is discarded. This is the same discipline that already paid the pitfall 73/70 in the section
1: a name similar does not prove the same format.

**24 FFmpeg candidates passed the probe** (23 with natural self-detection + `mvi`, more `asf_o` that is declared apart for need of forced):

| Alias | Directory of FATE | Self-detected demuxer (without force)) |
|---|---|---|
| `cavsvideo` | `cavs/` | `cavsvideo` ✓ |
| `vc1test` | `vc1/` (file `.rcv`, no `.vc1`) | `vc1test` ✓ |
| `roq` | `idroq/` | `roq` ✓ |
| `anm` | `deluxepaint-anm/` | `anm` ✓ |
| `c93` | `cyberia-c93/` | `c93` ✓ |
| `dfa` | `chronomaster-dfa/` | `dfa` ✓ |
| `iss` | `funcom-iss/` | `iss` ✓ |
| `wsvqa` | `vqa/` | `wsvqa` ✓ |
| `wsaud` | `westwood-aud/` | `wsaud` ✓ |
| `daud` | `d-cinema/` | `daud` ✓ |
| `argo_asf` | `argo-asf/` | `argo_asf` ✓ |
| `amr` | `amrnb/` | `amr` ✓ |
| `ipmovie` | `interplay-mve/` | `ipmovie` ✓ |
| `dsicin` | `delphine-cin/` | `dsicin` ✓ |
| `ans` | `ansi/` | `tty` (subtitype, same demuxer text — accepted) |
| `psxstr` | `psx-str/` | `psxstr` ✓ |
| `film_cpk` | `film/` | `film_cpk` ✓ |
| `bethsoftvid` | `bethsoft-vid/` | `bethsoftvid` ✓ |
| `brender_pix` | `brenderpix/` | `brender_pix` ✓ |
| `alias_pix` | `aliaspix/` | `alias_pix` ✓ |
| `ea_cdata` | `ea-cdata/` | `ea_cdata` ✓ |
| `tiertexseq` | `tiertex-seq/` | `tiertexseq` ✓ |
| `mvi` | `motion-pixels/` | `mvi` ✓ |
| `asf_o` | `asf/` | `asf` (NO `asf_o` — see 2.2) |

AND **2 candidates for ImageMagick**, searched for EXTENSION in the entire corpus (there is no directory-per-format agreement in ImageMagick): `heic` (6 real files in
`heif-conformance/`, `magick identify` recognizes them as true HEIC) and `3gp` (4 real files in `aac/CT_DecoderCheck/`, legitimate 3GP containers of AAC audio testing). A third candidate, `.raw` (3 files), **discarded as collision**:
`magick identify` he's trying to read them as a DNG (`error/dng.c/ReadDNGImage`) and fails — are a TrueHD audio dump and two filter graphs, not a RAW camera image.

**Appeared and rejected, no one repeats them:** `dtshd` (forcing `-f dtshd` on the `.dts` smaller than `dts/`, ffprobe da *"chunk size too big"* / *"Invalid data found"* — it's not DTS-HD, it's DTS core) and `.raw` of ImageMagick (up) ~55 remaining fuzzy-match candidates were not investigated one by one — they are subchain matches without semantic base (`mac→smacker`, `dat→ea-cdata`,
`raw→quickdraw`...) and chase them all would have been spending the batch in known noise.

### 2.2 `asf_o` — the only forced, and the only new dead of FFmpeg

No file `asf/` autodetecta el demuxer legacy `asf_o`: all solve naturally to modern demuxer `asf`. To try `asf_o` you really need to force him (`-f asf_o`), and explicitly declared — it is not the same measure as an alias that is detected only. **Outcome: DEATH.** `ffmpeg -f asf_o -i bug821-2.asf out.mkv` flaws in the three destinations with *"Invalid data found when processing input"*.
It is a genuine data, not a method failure: ASF's legacy parser, in this build, does not support the same file as the modern parser does read — consistent with which `asf_o` be inherited code and less permissive.

### 2.3 Outcome, level 1 (semi-edge entrance)

Same criterion as `c16_semi_entrada_fate.py`: targets `["mkv","wav","png"]` for FFmpeg (one alive is enough), `["png"]` for ImageMagick, top 25 s.

| | n | VIVA | MUERTA | % live |
|---|---:|---:|---:|---:|
| FFmpeg (aliases)) | 24 | 23 | 1 (`asf_o`, forced) | 95,8 % |
| ImageMagick (aliases)) | 2 | 1 (`heic`) | 1 (`3gp`, without video track) | 50,0 % |
| **alias, total** | **26** | **24** | **2** | **92,3 %** |
| Original worker2 sample (69) | 69 | 67 | 2 | 97,1 % |
| **COMBINADO** | **95** | **91** | **4** | **95,8 %** |

**The figure moves, and it's published in a move**: of 97,1 % (n=69) to 95,8 % (n=95). Go on
**over** of the 48,6 % of Scenario B and of 77,5 % scenario C (top box), and the movement is small (1,3 points) for an increase in the 38 % in `n` — there is no indication that the sesgo of coverage (forms with better support in FFmpeg) is breaking with this expansion: the 24 aliases of FFmpeg are mostly formats of VIDEOJUEGOS ANTIGUOS (Interplay, Delphine, Bethsoft, Cyberia, Chronomaster,
Argonaut, Tiertex, Sega FILM, Westwood) — SAME category "dedicated test case format in FATE because someone once needed to decode it," so biasing §2.2 of `fate-y-aristas.md` continues to apply equally strong to the extended sample. **It is not a data that breaks the declared bias: it confirms it with more `n`.**

`asf_o` (DEATH) and `evc` (DEATH, already known) are the only two deaths with DIAGNOSTICADA cause (parser legacy stricter; young codec without decoder in this build); the other two DEATHs of the original worker2 sample do not have any additional diagnosis in this report.

### 2.4 Level 2 (edges, 6 destinations by origin) on 24 living origins of aliases

Same method as `c16_muestra_aristas_fate.py`: 6 fixed destinations that cross family (`mkv/gif/png/mp3/wav/flac` for FFmpeg, `png/jpg/webp/bmp/tiff/gif` for ImageMagick), cheap criterion `rc==0 && bytes>0` (pitfall 75), **no** the contract 5 points.

| | n origins | n edges | good | % |
|---|---:|---:|---:|---:|
| Alias (this report)) | 24 | 144 | 96 | 66,7 % |
| Original sample (worker2) | 67 | 402 | 269 | 66,9 % |
| **COMBINADO** | **91** | **546** | **365** | **66,85 %** |

**24/24 origins of aliases have at least a good destination of 6 tested** (tautological in part: the level destinations 1 —`mkv`/`wav`/`png`— are subset of the 6 level 2, so all level OLD 1 inherited at least a good destination at level 2). **The rate of edges remains virtually identical** (66,9 % → 66,85 % combined) — the "mkv almost universal, png/gif fall into pure audio origins" pattern that
worker2 already documented is reproduced in the sample of aliases without surprises.

### 2.5 What this changes — and what NOT

**Still not closing 54,78 % whole.** 95 of 445 formats "no_materializables" now have real data (21,3 %, compared with the 15,5 % of the worker sample2), and remain **350** without any real file known in FATE. The fuzzy-match of this round found 26 new aliases about 376 potential candidates (6,9 % of the correct rate of the method) —
**extrapolating** that rate (without measuring it: it is a projection, not a measurement) to the 350 to the other 24 aliases more to find the same effort, but
**no such comprehensive search has been undertaken** and that precision is not invented here: **with n=95 (more than double the original sample), the living semi-edge rate remains in the range 95-97 %** and the rate of interest is still in ~67 % — scenario B (48,6 %) still seems too pessimistic for the FATE stratum, and the worker-declared sessage2 (mature forms) is maintained with more data,
it's not diluted.

---

## 3 · Verification

**Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, Python 3.11.9, `win32`.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q
```

**Result:** `459 passed, 4 skipped, 130 subtests passed` in 292,02 s. No faults.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe ci/integridad.py
```

**Result:** the 9 checks `OK` (`citas`, `inventario`, `un-emoji-por-fila`,
`trampas`, `informes-registrados`, `manifiestos`, `secretos`, `binarios`, `en-curso`).

**What was left out of the check and why:** this is round **he didn't touch any files `filex/`** — is bank research (`bench/`) on external motors (FFmpeg, ImageMagick) and the FATE corpus. No GPU, no Docker container (checked `docker ps -a` when starting with discipline, but no script in this round invokes `docker run`). No product code to verify beyond the
existing suite, which runs unchanged to confirm that nothing was broken by accident.

**Machine state:** Windows 10, CPU without charge reported from other lanes at the time of this batch (not checked `wmic cpu get loadpercentage` explicitly — the sodas of this report are FFmpeg/ImageMagick of seconds per cell, no minutes, and no cell approached to top 25 s). No GPU taken. Docker up and healthy but not used by any script of this round.

---

## 4 · Outputs on disk

`bench/salidas-fate-completo/` — see `MANIFIESTO.md`, with `sha256`, sizes and exact orders. No binaries: the temporary directories of each script are created and deleted when finished (`tmp_c28_12/`, `tmp16b/`, `tmp16c/`, `tmp16im/`). The FATE corpus was referred by absolute route and was not touched or copied.
