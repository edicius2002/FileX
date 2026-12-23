# Cost of verifying conversion outputs

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/coste-verificacion.md)

**Date:** 20 August 2026
**Object:** close the two open items `HUECOS.md` §1 — *«the actual cost of implementing the verification contract»* and *«the cost in time to verify each conversion»*.
**Delivery:** this report, `bench/scripts/verificador.py` and raw data `bench/salidas-verificacion/`.

> Each statement is marked **MEASURED** or **PENDING**.

---

## 0. The five lines that matter

1. **Verifying is cheap — but only if you don't launch processes.** **MEASURED.** In process, the full contract costs **0,372 ms per file** (median of 53 outputs × 15 with repetitions `ffprobe`/`magick identify`, **54,06 ms**: **145× more expensive**.
2. **The ratio to verify/convert in process is of 0,14 % to the 0,36 %** by category. **MEASURED.** The Differder No 1 he's healthy.
3. **With subprocesses the ratio is going from 8,9 % to the 70 %, and in 15 of the 39 orders of gold standard verify costs MORE than converting.** **MEASURED.** The “expensive” claim `HUECOS.md` is **only with the correct implementation**; with the obvious implementation is **false**.
4. **Catch the five documented actual flaws**, with the two engines, and **it doesn't give a false positive** on the 53 gold standard outputs. **MEASURED.**
5. **Implementation Cost: 1.503 lines** (1.277 code), of which **the 53 % is to read container heads** and alone **the 26 % is the logic of the contract**. **MEASURED.** The contract is cheap; the *probing without subprocesses* it's what it's hard to write.

---

## 1. The verifier: what did it take to write it

`bench/scripts/verificador.py`. No external units: **only the standard library of Python 3.11**. No Pillow, no FFmpeg-python, no pikepdf.

### 1.1 The four points of the contract

| # | Point | What a check | Where's she coming from |
|---|---|---|---|
| 1 | **Signature** | real magical bytes compared with the requested extension; file 0 bytes; return code | `PLAN-ORQUESTADOR.md` §4.2.1, rules G1/G3 |
| 2 | **Fluent** | video/audio/subtitle tracks obtained compared with the expected | §4.2.2, rules V3/V4/V7 |
| 3 | **Properties** | internal consistency of output: plausible dimensions, duration > 0, declared tracks, UTF-8 valid pages ≥ 1 | §4.2.3, rules G2/G4/A2/A3/D2/D5/D8/P1 |
| 4 | **Order compared with the obtained** | **what was not sought to transform must be preserved**: geometry, aspect ratio, dpi, depth, alpha, duration, frequency, channels, bitrate, pages, rows | **new**, of `bench/mcp-refs-multimedia.md` §6.2 |

Point 4 it's the one who's the one `mcp-refs-multimedia.md` showed that it was missing: the WebP `image-worker-mcp` **pass the first three points** and yet it is a redimensioned image without permission.

### 1.2 Implementation Cost — **MEASURED**

**1.503 physical lines; 1.277 code** (without blank lines or comments).

| Block | Code lines | % |
|---|---:|---:|
| PROCESSING SOUND — image: PNG/JPEG/WebP/GIF/TIFF | 184 | 14,4 % |
| **Point 4** — order compared with the obtained | 187 | 14,6 % |
| PROCESSING SOUND — ISO-BMFF: AVIF + MP4/M4A/MOV | 136 | 10,6 % |
| PROCESSING SOUND — audio: Ogg/WAV/FLAC/MP3 | 129 | 10,1 % |
| PROCESSING SOUND — Matroska/WebM (EBML) | 89 | 7,0 % |
| SUBPROCESSING — `ffprobe`/`magick`/`gs` | 98 | 7,7 % |
| Orchestra + CLI | 79 | 6,2 % |
| **Point 3** — properties | 69 | 5,4 % |
| PROCESSING SOUND — Dispatch + utilities | 49 | 3,8 % |
| **Point 1** — real firm | 44 | 3,4 % |
| PROCESSING SOUND — data: CSV/JSON | 44 | 3,4 % |
| PROCESSING SOUND — PDF | 40 | 3,1 % |
| **Point 2** — flows | 33 | 2,6 % |
| Module tables and constants | 96 | 7,5 % |

**The reading that matters:**

- **The logic of the four points is 333 lines: the 26 % of the file.** There's all the differencer value.
- **The probe is in process 671 lines: the 53 %.** Write PNG header parsers, JPEG, WebP, GIF, TIFF, ISO-BMFF, EBML, Ogg, RIFF, FLAC, MP3, PDF and CSV/JSON is the bulk of the work.
- **The same probe delegated to external binary are 98 lines: the 7,7 %.** *Buy* the probe costs 98 lines; *manufacture* costs 671. **That difference 573 lines is the literal price of the factor 145× performance** section 4.
- Point 4, that did not exist in the plan, is **the biggest logic block** (187 lines compared with 33+69 of the points 2 and 3 together). It is not an incremental improvement: it is half the contract.

### 1.3 Specific logic by category

| Category | Sounding (lines)) | Rule of the point 4 |
|---|---:|---|
| image | 184 (+136 AVIF shared with MP4) | I1 geometry, I2 alpha no trivial, I4/I5 depth with ceiling by format, look (bars) |
| video | 136 + 89 | V3/V4/V7 tracks, V1 duration ±1 frame, geometry, fps |
| audio | 129 | A1 duration with plot tolerance, A2 channels, A3 exception Opus, A6 inflated depth, bitrate ordered |
| PDF/document | 40 | P1 pages, P4 dpi = pt·dpi/72, P7 page box |
| data | 44 | D1 logical rows, D2 constant fields, D4 BOM/header, D5 UTF-8, D8 JSON valid |

### 1.4 What the prototype **NO** covers — **PENDING**

- **The only data of the contract that requires decoding pixels: `min(alfa)`** (pitfall 1, «alfa trivial” **734,6 ms** with `magick -format "%[fx:minima.a]"` about a PNG 1920×1080 — **1.975× complete verification in process**. In this prototype it is injected from the characterization of the entrance (which a real orchestrator calculates **once per entry**, not one per output). A calculation in process is without writing.
- **Rules that require comparing pixels**: I3 (flat on black or white), I6/I7 (RMSE/PSNR), V6/V8 (framemd5, PSNR), A4/A5 (md5 of PCM **fidelity**, not the contract §4.2; its cost is that of a `magick compare` or a `ffmpeg -f md5`, I mean, the order of conversion itself.
- **The 7 cases `no_evaluable`** of `referencia.json` (DOCX↔PDF, EPUB, SVG, OCR, qpdf, vips) have no engine in this machine and therefore have no output to verify **he doesn't give them for good**: returns a field `cobertura` with what points he could actually evaluate and a verdict `ok_parcial` when one was not evaluated. **This is deliberate**: a verifier who does not distinguish “comprovised and correct” from “I have not been able to check it” exactly repeats the failure of `markitdown-mcp` (empty chain `isError: false`).

---

## 2. Unit cost per contract point — **MEASURED**

Median of **53 outputs × 15 repetitions by file** = 795 motor samples. Tag according to the CPU witness measured before and after the batch (the one `harness.sh` original GPU noise tag; here is not used the GPU). Raw data: `bench/salidas-verificacion/puntos.json`.

### Engine **in process** — `[limpia]`

| Category | probe | p1 signature | p2 flows | p3 props | p4 order | **logic** | **TOTAL** |
|---|---:|---:|---:|---:|---:|---:|---:|
| image | 0,277 | 0,047 | 0,0010 | 0,0015 | 0,0105 | 0,062 | **0,355 ms** |
| audio | 0,251 | 0,039 | 0,0041 | 0,0022 | 0,0154 | 0,060 | **0,315 ms** |
| video | 0,770 | 0,056 | 0,0046 | 0,0029 | 0,0163 | 0,081 | **0,899 ms** |
| pdf | 0,281 | 0,045 | 0,0009 | 0,0012 | 0,0113 | 0,059 | **0,350 ms** |
| data | 0,312 | 0,050 | 0,0010 | 0,0023 | 0,0101 | 0,064 | **0,384 ms** |
| **all** | 0,297 | 0,046 | 0,0012 | 0,0017 | 0,0120 | **0,064** | **0,372 ms** |

### Engine **by subprocess** — `[limpia]`

| Category | probe | p1 signature | p2 flows | p3 props | p4 order | **logic** | **TOTAL** |
|---|---:|---:|---:|---:|---:|---:|---:|
| image | 67,34 | 0,117 | 0,0016 | 0,0023 | 0,0190 | 0,140 | **67,48 ms** |
| audio | 47,44 | 0,107 | 0,0063 | 0,0033 | 0,0259 | 0,142 | **47,59 ms** |
| video | 51,32 | 0,111 | 0,0058 | 0,0033 | 0,0199 | 0,140 | **51,44 ms** |
| pdf | 169,20 | 0,102 | 0,0015 | 0,0021 | 0,0191 | 0,125 | **169,30 ms** |
| data | 0,26 | 0,047 | 0,0009 | 0,0019 | 0,0091 | 0,059 | **0,32 ms** |
| **all** | 53,88 | 0,109 | 0,0018 | 0,0024 | 0,0201 | 0,136 | **54,06 ms** |

### The result that the problem is redoubled

**The logic of the four points of the contract costs 0,064 ms.** Compare two dictionaries is free. **The 99,75 % of the cost with subprocesses (53,88 of 54,06 ms) is the probe**, and the probe is mostly **create a process**.

- Point 2 (flow) — the one that `HUECOS.md` fears for “a `ffprobe` by way of output”—costs **0,0012 ms** of logic `ffprobe` don't pay the point 2: pays it the decision of architecture.
- Point 1 (signature) is **the most expensive of logic** (0,046 ms) — is the only one who opens the file on his own — and quadruples the point 4, follow him, **the probe costs 6,4 times more than he**.
- Category **data** the same thing with the two engines (0,38 compared with 0,32 ms) **because there is no external binary that contributes nothing**: CSV and JSON are stopped in Python in both cases. It is the negative control of the experiment.

### Naked body of outer probes — **MEASURED** (n=11, `[limpia]`)

| Command | Median |
|---|---:|
| `magick -version` (just start) | 24,2 ms |
| `ffprobe` on a MP3 of 194 KB | 51,0 ms |
| `ffprobe -version` (just start) | 57,1 ms |
| `ffprobe` on a MP4 of 16 MB | 64,2 ms |
| `ffprobe` about a MKV 4 MB with 2 tracks | 83,5 ms |
| `magick identify` about a PNG 1920×1080 | 205,5 ms |
| `magick identify` about a TIFF 72 MB to 16 bits | 217,6 ms |
| `magick` alpha channel minimum (PNG) 1920×1080) | 734,6 ms |

**`ffprobe` on a MP4 of 16 MB costs 64 ms and on a MP3 of 194 KB costs 51 ms: 13 ms difference for 84× more file.** The cost **no** is in reading: it is in existence.

### Windows floor, remedied — **MEASURED**

`ANALISIS-COMPLETO.md` §5.3 set the process creation floor in **49 ms**. Here `cmd /c exit` returned:

| Status | Median |
|---|---:|
| machine at rest, n=25 | **14,0 ms** `[limpia]` |
| documented in `ANALISIS-COMPLETO.md` §5.3, n=25 | 49 ms |
| immediately after ~1.500 process releases, n=15 | **91,0 ms** |

**The ground is not a constant: it varies 6,5× with the recent load of the machine.** And that variation is exactly the regime in which a lot works. It is an additional argument, and not less, against paying that floor 53 times in a row.

---

## 3. The ratio to verify ÷ to convert — the figure that the differentiation maintains

`referencia.json` explicitly *«Time measurements have not been taken»*. They've taken here: the **39 orders** of the gold standard, with the same invocations, output to the temporary and then erased: **n=9** below 1,5 s, **n=5** up to 8 s, **n=3** above: `conversion.json` and `ratio.json`.

The 39 conversions add up **74,9 s**. Verify the 39 outputs: **24,2 ms in process**, **7.203 ms with subprocess**.

### Ratio by category — **MEASURED**

| Category | Convert (median)) | **In process** | **ratio** | Sub-processes (best case, `[limpia]`) | **ratio** | Subprocesses (in sustained batch)) | **ratio** |
|---|---:|---:|---:|---:|---:|---:|---:|
| image | 154,2 ms | 0,355 ms | **0,23 %** | 67,5 ms | 43,8 % | 52,1 ms | 27,3 % |
| audio | 158,6 ms | 0,315 ms | **0,20 %** | 47,6 ms | 30,0 % | 287,4 ms | **153,3 %** |
| video | 578,6 ms | 0,899 ms | **0,16 %** | 51,4 ms | 8,9 % | 106,8 ms | 37,3 % |
| pdf | 243,1 ms | 0,350 ms | **0,14 %** | 169,3 ms | 69,6 % | 178,0 ms | 84,3 % |
| data | 107,5 ms | 0,384 ms | **0,36 %** | 0,32 ms | 0,30 % | 0,37 ms | 0,31 % |
| **the 39 orders** | **74.865 ms** | **24,2 ms** | **0,032 %** | — | — | **7.203 ms** | **9,6 %** |

*(The “best case” column uses the cost per file measured in clean conditions; the “sustained” column uses the measured file cost to file within the own batch of the file 39×9 checks, which is the real regime of a lot. Both are true; the second is the one that is paid.)*

### The uncomfortable corollary — **MEASURED**

**In 15 of the 39 orders of the gold standard (38 %), verify with subprocesses costs MORE than to convert.**

`img.alpha2jpg.negro`, `img.alpha2jpg.blanco`, `img.trivial2webp.lossy`, `img.trivial2webp.lossless`, `pdf.rasterizado`, `vid.mkv2mp4.copy`, `vid.2gif.naive`, `vid.extraer.copy`, `aud.wav2mp3`, `aud.wav2flac`, `aud.flac2wav`, `aud.flac2mp3`, `aud.flac2opus`, `aud.mp32wav`, `aud.mp32flac`.

The worst cases are demolishing:

| Command | Convert | Verify (subprocess) | Ratio |
|---|---:|---:|---:|
| `aud.flac2wav` | 96,6 ms | 383,9 ms | **397 %** |
| `aud.mp32wav` | 155,6 ms | 314,1 ms | **202 %** |
| `img.trivial2webp.lossy` | 30,1 ms | 62,1 ms | **206 %** |
| `vid.mkv2mp4.copy` (remux) | 65,6 ms | 106,8 ms | **163 %** |

**The pattern is sharp: the cheaper the conversion, the worse the ratio comes.** A remux `-c copy`, a change of audio container, a PNG of 64×64 → WebP: are conversions **more frequent** in a generalist converter, and they are precisely in which the `ffprobe` double or quadruple verification work.

**With the engine in process, the worst ratio of the 39 is 3,14 %** (`vid.mkv2mp4.copy`, a remux 4 MB 66 ms verified in 2,06 ms). None passes from 3,2 %.

---

## 4. Subprocesses versus in process — comparison, with numbers

| Metric | In process | Sub-processes | Factor |
|---|---:|---:|---:|
| Complete verification, median by file | **0,372 ms** | 54,06 ms | **145×** |
| Worse category of each motor | 0,899 ms (video) | 169,3 ms (pdf) | 188× |
| Ratio verify/convert, median by category | 0,14–0,36 % | 8,9–70 % (up to 397 % by order) | ~180× |
| Lot of 53 outputs, in series | **26,1 ms** | 6.740 ms | **258×** |
| Lot of 53 outputs, better configuration | **15,6 ms** (4 processes) | 3.774 ms (24 threads) | **242×** |
| Processes launched by verification | **0** | 1 (2 if you have to sound the entrance too) | — |
| Code lines of the probe | 671 | 98 | 6,8× |
| External units | none | FFmpeg, ImageMagick, Ghostscript installed and in the PATH | — |

### Bytes read from the disk — **MEASURED**

Sondear in process **the 53 gold standard outputs (204,9 MB on disk) read 334,6 KB: the 0,163 %.**

| File | On disk | Read | % |
|---|---:|---:|---:|
| `16bit_tif-to-d16.png` | 61.849.791 B | **133 B** | 0,0000 % |
| `16bit_tif-to-d8.png` | 18.943.503 B | 141 B | 0,0007 % |
| `tipico_mp4-to.webm` | 17.014.670 B | 888 B | 0,0052 % |
| `tipico_mp4-to.mkv` | 16.235.751 B | 932 B | 0,0057 % |
| `2pistas_mkv-to-COPY.mp4` | 4.085.275 B | 1.397 B | 0,0342 % |

**Verify a PNG 61 MB costs 133 bytes of reading.** All the information on the contract —signature, dimensions, depth, alpha, dpi — lives in the first bytes. The strategy in process is not “quicker doing the same thing»: **it's radically less work**, because it doesn't decode the file.

### Behavioral differences between the two engines — **MEASURED**

They are not interchangeable to 100 %. It was detected:

| Aspect | In process | Subprocess | Who's right |
|---|---|---|---|
| Duration of an Opus 8,000 s | **8,0000 s** (subtract *pre-skip* of `OpusHead`) | 8,0065 s | in process |
| Duration of audio track `tipico.mp4` | 20,0232 s (`mdhd` raw) | 20,0000 s (applies the *edit list*) | subprocess |
| Bitrate by track MP4 | I don't calculate | yes | subprocess |
| `MediaBox` of a PDF | free, reading bytes | requires expanding the PostScript `gs` | tie after widening |
| `min(alfa)` | **he can't** without decoding | 734,6 ms | subprocess |
| Resolution of a PNG | ppm → dpi, correct | `%x` returns **pixels per centimeter**: a PNG of 150 dpi comes out like «59» | in process (the subprocess needs `%U`) |

**Recommendation: the motor in process as the main road, external binary as explicit and minority exception.**

1. Points 1, 2 and 3, and most of the 4: **always in process**. Cover the five real flaws.
2. `ffprobe` **only** when output is audio or video **and** you have to check bitrate by track or align with a *edit list*. No.
3. Data that require pixels (`min(alfa)`, PSNR, framemd5) are calculated **once per entry**, they're falling with the content hash and **never** by way out 5 outputs per entry, cost of `min(alfa)` is divided by 5.
4. If you still have to launch a process, **do it once per file and extract everything from a past**. `ffprobe -show_format -show_streams` give the points 2, 3 and 4 in the same invocation; to ask them separately would triple the cost without adding anything.

---

## 5. The lot, which is where `HUECOS.md` I was afraid of the problem

`HUECOS.md` it says literally: *«a `ffprobe` by way out is not free on lot»*. **Confirmed, and with the magnitude.** Data: `bench/salidas-verificacion/lote.json`, n=5 by configuration.

### Lot of the 53 gold standard outputs (204,9 MB)

| Configuration | Total | By file | Scaling |
|---|---:|---:|---|
| **floor: `cmd /c exit` × 1** | 14,0 ms | — | — |
| in process, series | **26,1 ms** | 0,49 ms | reference |
| in process, 4 threads | 24,4 ms | 0,46 ms | ×1,07 |
| in process, 12 threads | 26,8 ms | 0,51 ms | ×0,97 |
| in process, 24 threads | 32,1 ms | 0,61 ms | **×0,81 (worse)** |
| in process, **4 processes** | **15,6 ms** | **0,29 ms** | **×1,67** |
| in process, 12 processes | 42,8 ms | 0,81 ms | ×0,61 (worse) |
| subprocess, series | **6.740 ms** | 127,2 ms | reference |
| subprocess, 4 threads | 5.586 ms | 105,4 ms | ×1,21 |
| subprocess, 12 threads | 3.928 ms | 74,1 ms | ×1,72 |
| subprocess, 24 threads | 3.774 ms | 71,2 ms | **×1,79 (ceiling)** |

### The worst case: 24 videos big (`corpus/video/`, 8 past 3 files = 483 MB)

| Configuration | Total | By file | Scaling |
|---|---:|---:|---|
| in process, series | **11,2 ms** | **0,47 ms** | reference |
| in process, 4 threads | 28,4 ms | 1,18 ms | ×0,39 |
| in process, 4 processes | 11,3 ms | 0,47 ms | ×0,99 |
| subprocess, series | 1.982 ms | 82,6 ms | reference |
| subprocess, 4 threads | 574 ms | 23,9 ms | ×3,45 |
| subprocess, 12 threads | 535 ms | 22,3 ms | ×3,71 |
| subprocess, 24 threads | 502 ms | 20,9 ms | **×3,95** |

### Where's the neck — **MEASURED**

**It's not the record.** The process probe reads 0,163 % of the bytes; 483 MB of video is verified in 11,2 ms reading a few KBs. A disk neck would give a time proportional to size, and **the file 61 MB is only worth 42 KB**.

**It's not the parseo.** The logic of the four points is 0,064 ms 0,372. The header parseo (0,297 ms) is the most expensive **cheap motor**, and it is 181 times cheaper than expensive.

**It is the creation of the process.** Three convergent tests:

1. **The climbing is stagnating in ×1,79 with 24 threads on 12 cores** for the 53 if the neck were CPU, 12 yarns would give near ×12; if it were a record, the threads wouldn't give anything. ×1,79 with 24 threads is the signature of a serialized resource in the core of the system: the creation of processes.
2. **With large files the climbing goes up to ×3,95**, 'Cause then `ffprobe` does real work that he flies: **the less useful work to do, the worse scale** — right upside down the intuitive.
3. **The process floor passes from 14 ms at rest to 91 behind a pitch.** The 53 processes of a lot degraded to each other.

**The choir for FileX:** the parallelism **not rescued** the strategy of subprocesses. In the best case (24 yarns) lot of 53 low outputs 6.740 to 3.774 ms; **the engine in process in series, without parallizing anything, takes 26,1 ms.** Remains **145× faster than the parallelized subprocess to the maximum**.

**And for the engine in process, to parallelize is almost all loss.** The threads do not help (the parseum is pure CPU under the GIL) and with 24 threads make a 19 %. A group of 4 persistent processes ×1,67 on 53 files and **nothing** on 24 large files, because to 0,47 ms per task the cast costs more than the work. **Recommendation: to verify in series, in the same process, within the thread that made the conversion.**

---

## 6. The five faults reproduced — catches them? **Yes, all five**

Data: `bench/salidas-verificacion/fallos.json` and `fallos.txt`. Each case runs against the two engines.

| # | Failure | Source | Period and rule | In process | Subprocess |
|---|---|---|---|---|---|
| 1 | **PNG with extension `.avif`** | ConvertX | p1 · G3 | **FAILURE** in 22,4 ms* | **FAILURE** in 272,5 ms |
| 2 | **Lose an audio track** (`ffmpeg` without `-map 0` on `patologico_2pistas.mkv`, rc=0) | ConvertX and SnapOtter | p2 · V3 (expected 2, obtained 1) | **FAILURE** in 0,99 ms | **FAILURE** in 98,8 ms |
| 3 | **Degradation 16 to 8 bits** (`patologico_16bit.tif` → PNG without asking `-depth 8`) | SnapOtter | p4 · I4 (expected 16, obtained 8) | **FAILURE** in 0,28 ms | **FAILURE** in 899,3 ms |
| 4th | **Non-solicited re-size with bars** (1920×1080 → 800×600, contents 800×450) | image-worker-mcp | p4 · I1/V7 + aspect ratio notice | **FAILURE** in 0,43 ms | **FAILURE** in 47,0 ms |
| 4b | **Control: the same JPEG→PNG without touching the geometry** | — | none | **OK** in 0,52 ms | **OK** in 114,0 ms |
| 5 | **File for 0 bytes as success** | video-audio-mcp | p1 · G1 + p3 · G2 | **FAILURE** in 0,25 ms | **FAILURE** in 0,27 ms |

\* *the case 1 measures 22,4 ms because the file just created and the reading is cold; hot it costs the same as the others.*

**The first three are the test of acceptance of the milestone 3 of `PLAN-ORQUESTADOR.md` §7: overwhelmed, with the two engines.**

Observations:

- **The case 4 demands the point 4 and only the point 4.** The PNG of 800×600 is a valid PNG (point 1 ✓), is not audiovisual (point 2 does not apply), and is internally coherent (point 3 ✓). Unlike the entrance, **`image-worker-mcp` I would have gone clean**. Confirm what `mcp-refs-multimedia.md` §6.2 anticipation.
- **Case 4a is detected twice**: by dimensions (1920×1080 → 800×600, `fallo`) and by aspect ratio (1,778 → 1,333, `aviso`). The second check is the one that would catch a re-dimension **with the correct canvas but with bars**, that is the case of `trivial.png` expanded ×9,75 in that report.
- **The case 5 it's the only one where the two engines cost the same** (0,25 compared with 0,27 ms): a file 0 bytes is discarded before launching anything. The most serious failure of the catalog is also the cheapest to detect.
- **The case 3 he's got a trick, and he's deliberate:** the verified file is the **same** `16bit_tif-to-d8.png` in the §7 the only thing that changes is the **order**. With `-depth 8` requested is an impeccable conversion; without requesting it is a silent degradation. **The contract does not judge files: it judges files against orders.**

---

## 7. False positives: **0 of 53, with the two engines** — **MEASURED**

A verifier that screams at correct conversions is unfeasible. The complete contract against the **the 53 gold patterned outputs**, with your entry and your order reconstructed from the 39 orders: `correccion.json`, `correccion.txt`.

| Metric | In process | Subprocess |
|---|---:|---:|
| Exited | 53 | 53 |
| **False positives** (`fallo` on a correct output) | **0** | **0** |
| **False negatives** (`ok` on deliberate counterexample) | **0** | **0** |
| Partial coverage (some unvaluable point) | 0 | 0 |
| Notices (all legitimate) | 3 | 4 |

The deliberate counterexample is `2pistas_mkv-to-DEFAULT.mp4`, that the same `referencia.json` catalogs as *«THE ENGINE'S FAILURE»*: detected as `fallo` with the two engines.

The notices issued are all true and all are in the listed losses:

| Warning | Rule | Legitimate? |
|---|---|---|
| `tipico_mp4-audio.flac`: inflated depth | A6 | Yes — `referencia.json`: *«FFmpeg chooses s32/24 bits for mp3→flac: 398 KB instead of ~104 KB, without any additional information»* |
| `tipico_png-to.pdf` and `tipico_jpg-to.pdf`: 1 px → 1 pt, page of 677×381 mm | P7 | Yes — loss no 9 of the catalogue |
| `trivial_wav-to.m4a`: bitrate 128,8 kbps asking 192 | — | Yes — native AAC encoder does not honor the request for mono material |

### But the 0 % it wasn't free: **9 false positives in the first version** — **MEASURED**

The first version of the verifier, written following the contract at the letter's foot, gave **9 false positives with the motor in process and 10 with subprocesses: 17-19 %.** Each demanded a correction. **This is the actual cost of implementation that `HUECOS.md` it was low, and it is the part that is not seen reading the specification.**

| # | Positive phony | Cause | Correction | Cost |
|---|---|---|---|---|
| 1 | «loses the video track” when extracting audio | `-vn` I was in `params` and the code was looking for it at the root of the order | read the flag of both sites | 4 lines |
| 2 | «the duration changes 15,6 ms” when extracting audio from a MP4 | compared the output track against the **container** input (20,0000 (s) instead of against her **track** (20,0232 s) | compare track against track | 12 lines |
| 3 | «the duration changes 15,6 ms» in AAC → MP3/FLAC | tolerance ±10 ms of the rule A1 is **physically impossible** for a plot codec: a plot MP3 hard 26,1 ms and one of AAC 23,2 ms | tolerance = max(10 ms, plot of origin, plot of destination) | 22 lines + table |
| 4 | «a row is lost” in CSV ↔ JSON | a CSV counts its headboard as a row and a JSON of objects not: constant disconnect 1 | count on `filas_datos` standardized | 6 lines |
| 5 | «degradation 16 to 12 bits» in PNG → AVIF | AVIF has a roof 12 bits: loss is inevitable | maximum depth table per target format, not a binary list of «forms of 8 bits» | 4 lines |
| 6 | «degradation 32 to 16 bits» in a MKV remux → MP4 **without recodifying** | Matroska declares `BitDepth=32` for an AAC; MP4 declares 16. **No one touched a single audio byte** | depth is only compared in image; in audio, only if the destination is without loss | 8 lines |
| 7 | «frequency altered 44.100 → 48.000» on WebM with Opus | the exception of Opus sought the codec `opus`, and Matroska calls him `A_OPUS` | codex Name Normalizer | 12 lines |
| 8 | «bitrate far from the order: 128,8 k versus 192 k» | the bitrate is a **request**, not a contract | calibrated thresholds with actual data: <15 % se acepta, 15-50 % aviso, >50 % (ConvertX) 64 k asking 192: 67 %) | 8 lines |
| 9 | «dpi 59 instead of 150» in three PNG | `magick identify %x` returns **pixels per centimeter** for PNG. 150 dpi → «59» | read also `%U` and convert | 7 lines |

A tenth, found during the correction and deserves separate mention: **`"aac".lstrip("a_")` returns `"c"`**, because `lstrip` operates on a *group* the codec normalizer was broken during two iterations and reintroduced the false positive not 3.

**Suma: a few 85 exception lines justified by data, the 6,7 % to download from the file 17 % of false positives to 0 %.** None of them is deductible from the contract `PLAN-ORQUESTADOR.md` §4.2; **all** they ran against the gold standard.

### The four pitfalls of `PLAN-ORQUESTADOR.md` §8 — **MEASURED**

| Pitfall | Status |
|---|---|
| 1. **Alpha trivial** (`tipico.png` declares alpha but is opaque) | **Avoided.** The rule I2 only requires conservation if `alfa_no_trivial`. `tipico.png` → JPEG/WebP doesn't shoot anything; `alpha.png` (alpha Real) → JPEG shoots a `informativo` inevitable loss. **Limitation:** the data `alfa_no_trivial` injected from the input characterization; calculating it costs 734,6 ms (§1.4). |
| 2. **Less size , worse conversion** | **Avoided by construction.** The Verifier **does not look at the file size** in no rule, except to distinguish 0 bytes de no-0. The GIF naive (395 KB) and the good (610 KB) receive the same verdict on the contract. |
| 3. **Opus force 48 kHz and 8,0065 s** | **Avoided, twice.** The exception of A3 recognizes Opus 48 kHz (after fixing) `A_OPUS`), and the tolerance of duration per plot covers the defase. The motor in process also calculates 8,0000 s exact because it's left *pre-skip* of `OpusHead`. |
| 4. **`txtwrite` emit 1-3 characters of garbage** | **Not exercised.** The prototype uses `/Font` as cheap sign of text layer, not `txtwrite`. Extrating text is a `gs` complete (~180 ms) and belongs to the rules of fidelity, not to the contract of §4.2. The threshold ≥10 characters **PENDING** to implement when adding that rule. |

### Known blind spots — **PENDING**

Two gold standard notices than the contract **no** detects, and why:

- **`alpha_png-to.jpg` flat on black instead of white** (rule I3, severity *warning*). Requires reading the pixel of a transparent area: decoding.
- **`trivial_mp4-to-naive.gif` use generic palette** (rule V9, severity *warning*). Demands to compare pixels.

Are **false negatives of warnings**, no faults. None of the five actual flaws of §6 falls in this category: **the contract §4.2 plus the point 4 covers 100 % of documented failures without decodeing a single pixel.**

---

## 8. Verdict: Is it cheap to verify?

`HUECOS.md` §1 claims, without data: *«It's cheap, `ffprobe` and comparison of declared properties against measures.»*

**The statement is confirmed. The justification that accompanies it is refute.**

### What is confirmed — **MEASURED**

- **Verify costs the 0,14-0,36 % to convert**, according to category 39 complete orders of the gold standard: **74,9 s of conversion compared with 24,2 ms of verification, the 0,032 %**.
- **The worst individual ratio of the 39 is the 3,14 %.** There's not a case to verify that you come near to cost what to convert.
- **Catch the five documented actual flaws**, including the original contract **no** cubría.
- **False positives** on 53 correct outputs by construction.
- **Zero units.** You don't need FFmpeg to be installed to check that a MP4 has two audio tracks.
- **In lot is practically free**: 53 outputs, 204,9 MB, **26,1 ms in series reading 334,6 KB**.

**The Differder No 1 FileX is healthy. It is defendable with numbers.**

### What's cool — **MEASURED**

**«`ffprobe` of flows» is exactly the implementation that makes the differentiation expensive.**

- With `ffprobe`/`magick identify`, verify costs **145× more**: 54,06 ms per file instead of 0,372.
- **In 15 of the 39 orders (38 %), verifying would cost more than converting.** In `flac → wav`, **four times more**.
- Parallelism does not save: **the climbing roof is ×1,79 with 24 threads** on 12 cores, because the neck is the creation of process, not the CPU or the disk.
- And there's a second order effect: **a drop-out shelf degrades the floor itself 14 to 91 ms.**

**If FileX implements the contract as it is written in `PLAN-ORQUESTADOR.md` §4.2 —«expected flows against the obtained (`ffprobe`)»— the differencer not 1 becomes its greatest performance problem.** That sentence must change.

### What needs to be corrected in the documents

1. **`PLAN-ORQUESTADOR.md` §4.2 point 2** says «(`ffprobe`)». You must say: *reading of the container headers in process; `ffprobe` only as a documented exception.*
2. **`PLAN-ORQUESTADOR.md` §4.2 must incorporate the point 4**, «properties ordered compared with obtained”. It is half the logic of the verifier (187 of 333 lines) and it's the only thing that catches the failure `image-worker-mcp`.
3. **`HUECOS.md` §1, «It's cheap»**, can be maintained, with the coletilla: *cheap if you read the header; expensive — sometimes more expensive than converting — if a process is launched.*
4. **Add to §6, «known pitfalls»**: a naive verifier written from the specification gives a **17 % of false positives** on the gold standard ~85 exception lines §7 are inseparable part of the contract, not a later refinement.
5. **The two open items `HUECOS.md` §1 they're closed.**

### The cost of implementation, in a sentence

**1.503 lines, without units, of which the contract is 333 and the rest is to read headers.** It's a week of work, not a quarter — and buys an argument that none of the six competitors can replicate without doing the same job.

---

## 9. Raw data index

Everything in `bench/salidas-verificacion/` (236 KB; there is no large device left: conversions were written in the time and erased).

| File | Contents |
|---|---|
| `puntos.json` | Cost by contract point, by category and motor. 53 files × 15 repetitions = 795 motor samples. **It's the source of the §2.** |
| `conversion.json` | Real time of the 39 orders of the gold standard (n=9/5/3 per cost). **Close the gap `referencia.json`, that he didn't measure time.** |
| `ratio.json` | Ratio verify/convert order to order, with the two engines. **Source of the §3.** |
| `lote.json` | Front-to-face series 4/12/24 threads compared with 4/12 processes, for both engines and the two batches. **Source of the §5.** |
| `correccion.json` / `correccion.txt` | Verdict and findings of the 53 gold standard outputs. **Source of the §7.** |
| `fallos.json` / `fallos.txt` | The 5 faults reproduced with the two engines. **Source of the §6.** |
| `unitario.json` | Naked body of external probes and added by category. |
| `bytes_leidos.json` | Bytes read by the probe in process, file to file. |
| `conversion.log` | Complete Trace of the Conversion Tanda. |
| `trabajos.py` | The 53 outputs with your entrance, your **order** reconstructed and his expected verdict. |
| `medir.py`, `puntos.py`, `ratio.py`, `convertir.py`, `conv_datos.py`, `fallos.py` | The measuring banks. |

**Methodology.** Midsize, never stockings≥9 in all that is reported as unit cost (nn=15 by file in the §2, n=25 on the floor of process, n=5 in the batch configurations, n=9/5/3 in conversions according to cost). Heating before each batch. Tag `limpia`/`SUCIA` by a deterministic CPU witness measured before and after each batch; it is marked `SUCIA` if it deviates more from 20 %. **All figures §2, of the §5 and the conversions are labeled `limpia`.** The GPU was not used or the lock was taken. Machine: Windows 10, 12 cores, Python 3.11.9, FFmpeg/ffprobe N-121159, ImageMagick 7.1.2-21, Ghostscript 10.07.
