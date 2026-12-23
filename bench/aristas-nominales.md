# Declared conversions and actual engine support

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/aristas-nominales.md)

**What is this document answering.** `HUECOS.md` §2 and `bench/fidelidad-caminos.md` §7 leave open the only question that the project is reproached on the differentiation 2:

> «**The nominal edge rate of the graph.** They've been refuted 4 how many of the 138 501 are nominal is unknown; to sound them all is a work of days and it would be the measurement that actually closes the gap.»

Here it is measured 138 501 one by one: it is shown that **no need**, because the edges are quadratic (`entradas × salidas`) and the *semi-edge* they're linear (`entradas + salidas`). The census of the 1 104 semi-edges fit in **nine and a half minutes of execution** and decide on its own 45 % the rest is estimated with a **stratified random sample 498 executed and verified edges**.

All statements are marked **[MEASURED]** or **[PENDING]**.

- Raw data and instruments: `bench/salidas-aristas/` (see §10)
- Verification: frozen copy `bench/scripts/verificador.py` (`verificador_congelado.py`, sha256 `c753ca43…`), used **in process**. V1 is editing the original in parallel; freezing it prevents measuring against a mobile target.
- Containment: the GPU has not been used, the master documents have not been touched, `referencia.json`, nor `bench/scripts/verificador.py`.

---

## 0. The figure

> ### **The 50,5 % of the declared edges that have been able to verify.**
> **IC 95 %: [48,2 % – 53,0 %]**, on the **62 487 edges (45,1 % of the population)** for which there is execution verdict. **[MEASURED]**

Discomposed, and without extrapolating anything:

| | Edges | % of the 138 501 | How you know |
|---|---:|---:|---|
| **Refuted by execution of a semi-edge** | **22 235** | **16,05 %** | **Census**, no show: 1 104 executed |
| With the two living semi-edges → sampled | 40 252 | 29,06 % | Sample framework; n=498; **23,1 %** nominal [19,6–27,0] |
| Indetermined (the source could not be manufactured) | 75 874 | 54,78 % | Without verdict; it is declared, it is not filled |
| Ghostscript / Gotenberg (treated separately, §8) | 140 | 0,10 % | |

And about the population **whole**, with the supposed written on each stage:

| Scenario | Amount | Nominal | % of 138 501 |
|---|---|---:|---:|
| **A — lower** | the 75 874 indeterminate **all real** | 31 530 | **22,8 %** |
| **B — central** | the undetermined behaves like the verified ones **of his own engine** | 67 345 | **48,6 %** |
| C — upper | the indetermined are all nominal | 107 404 | 77,5 % |

**Thesis of the commission —*a motif declared by a motor's catalog is not a motif*— is confirmed, and by a margin that does not depend on which scenario is chosen: even in the most favorable of the catalogue, more than one in five declared edges does not exist.** **[MEASURED]**

**And there is a partial refutation, which is the most useful finding:** rate **it's not uniform**. Gone from **76,9 %** (FFmpeg crossing families) to **3,0 %** (edges playing PDF). The edges that the graph uses as **intermediaries** —the ones that sustain the multi-step—it is just the ones that **yes, they do**. See §6.

---

## 1. The population and where it comes from

It's part of it **graph installed** of `bench/fidelidad-caminos.md` §1.2: FFmpeg + ImageMagick (sounded) + Ghostscript + Gotenberg. `bench/salidas-aristas/_censo.py` it reconstructs from scratch and da **exactly 138 501 target edges**, the same published number. **[MEASURED]** That exact reproduction is the one that allows to compare everything that follows with that report.

The distribution of the population by declared engine matters, because it decides where to look:

| Declaring motor | Edges | % |
|---|---:|---:|
| ffmpeg | 93 508 | 67,5 % |
| imagemagick | 42 884 | 31,0 % |
| FFmpeg + ImageMagick | 1 906 | 1,4 % |
| gotenberg-lo | 102 | 0,07 % |
| (gs, gotenberg-chromium, mixed) | 101 | 0,07 % |

**The 98,5 % of the population are two Cartesian products**: `473 × 202` of FFmpeg and `245 × 183` that's where the question is.

---

## 2. Sampling Criterion, declared as bias

Following the model of `bench/fidelidad-caminos.md` §2, the bias, one by one, **before** of results:

1. **The sample framework is not the population.** Just the **29,06 %** of the edges enters the sample: those that have the two living semi-edges **16,05 %** already decided by census and **54,78 %** it's not a verdict, the percentages of §5 describe the framework, and **only** framework.
2. **Propitable segment of the catalogue in the materialization.** To sound if a motor knows *read* format `a`, you have to have a format file `a`. When he's not in the corpus, **writes it the engine itself that reads it**. It is the best possible case: the engine reads its own output `a` of another origin would fail more. **The dead entry semi-edge rate is, by construction, a lower rate.** The book case is `txt`: `txt → png` it's refuted in `fidelidad-caminos.md` §1.4 with a plain text file, and here it comes out **live**, because the "TXT" that ImageMagick makes is its pixel-flying, not text. Both measures are correct and measure different things.
3. **Propitable segment of the catalogue in the criterion N2.** «The actual signature is not the requested format" can only be judged within the closed signature vocabulary that the verifier can read (24 names). **It was evaluated in 62 of the 498 edges of the sample (12 %).** Outside that vocabulary, a junk output of the wrong format passes as good. **Another lower.**
4. **One single execution by edge, with one file.** There are no midsizes: here is not measured time, measured **if the edge exists**, which is deterministic. The crude data ms are indicative and **should not be cited as performance**.
5. **Minimum seeds.** 64×48 px, 0,5 audio and video s. That produces **false dead** (§4.1) that had to be corrected with a second round of richer seeds.
6. **The stratification by "family" is empirical and gross.** The family of a format deduces from what seed he managed to write it. As the video seed carries audio, some audio formats are labeled “video”. That makes it worse *efficiency* of the allocation, not insescurateness: the global estimate is weighted by strategizing and coincides with the unweighted (23,2 % compared with 23,1 %).
7. **One single Windows, one day, these builds.** `ffmpeg N-121159`, `ImageMagick 7.1.2-21`, `Ghostscript 10.07`. §7 shows that the answer **changes with the build**: the same edge `svg → png` is real in the ImageMagick of Windows and nominal in the Debian.

### 2.1 What counts as NOMINAL

Three criteria, and only three. **A degradation is not a nominal edge.**

| | Criterion | Category |
|---|---|---|
| **N1** | the process fails, it exhausts *timeout*, or does not leave file / leaves 0 bytes | **FAILURE** |
| **N2** | the file exists but its **real firm** is not the format of the order (point 1 of the contract) | **DESTROYED** |
| **N3** | the file is the requested format but it is **vacuum of content** (0 tracks, 0 pixels) or is an absurd dump (textual destiny, output >100× the input) | **DESTROYED** |

The rest is a moan **actual**, and is classified with the vocabulary of the gold standard: **Complete** (without findings) or **DEGRADED** (contract findings). *Unavoidable loss* does not appear as a separate category in the sample because the request contract is required to distinguish it from DEGRADED, and here the request is always “convite me to `b`», without more.

### 2.2 Invocation and discipline

The invocation is replicated **actual** of the ConvertX adapters, read of the code:

```
ffmpeg.ts:733-740     ffmpeg -i ENTRADA [-c:v libx264|libx265|libaom-av1] SALIDA
imagemagick.ts:~150   magick ENTRADA -auto-orient SALIDA
```

With **three deliberate deviations**, that ConvertX doesn't have and CLAUDE.md §5 requires: **`stdin=DEVNULL`**, **`-y`** and **timeout hard** (20–60 without them the campaign is hung: `mp4 → pdf` of `fidelidad-caminos.md` §1.4 already demonstrated that the delegate survives *kill*. With them, **zero orphan processes** in the **1 703 engine invocations recorded** (1 105 census + 598 sample), and only **6 *timeouts*** — all over the three same giant seeds (`m.txt` of 103 MB, `m.ftxt` of 54 MB, the MKV of the corpus). **[MEASURED]**

### 2.3 Noise mitigation

V1 measured in parallel CPU. No attempt has been made to avoid the noise: **tag**, with a determinist witness (400 000 SHA-256 chained, median 7) before and after each batch.

| Moment | Median | Deviation on the minimum |
|---|---:|---:|
| before the Semi-edge census | 338,11 ms | +2,3 % |
| before the sample | **330,39 ms** | — (minimum) |
| after the sample | **389,85 ms** | **+18,0 %** |
| when it's over | 355,04 ms | +7,5 % |

**+18,0 % < 20 % → the sample's sludge is labeled LIMPIA regarding the witness. [MEASURED]** Remains **Structural success** for the remote desktop session, like everything in this repository, and it doesn't matter much: **no conclusion of this report is a time.**

---

## 3. Level 0 — the maid by name, and why not enough

First, the cheap: ask the binary if you know the name. `ffmpeg -demuxers` / `-muxers` give the names; `ffmpeg -h muxer=N` give the line `Common extensions:`; `ffmpeg -devices` da devices.

| | ConvertX declares | The binary knows | Unknown |
|---|---:|---:|---:|
| FFmpeg, entrance | 473 | 541 tokens (405 demuxers + 267 ext + 5 devices) | **17** |
| FFmpeg, output | 202 | 300 tokens (184 muxers + 203 ext) | **0** |

**17 entry names that the binary does not recognize → 3 385 edges (2,44 %) dead by name. [STEAD]]**

The 17: `alsa, awb, fbdev, iec61883, jack, kmsgrab, mpg, opus, oss, pp, pulse, sndio, ssa, tif, video4linux2, wma, x11grab`. **Ten of the seventeen are Linux capture devices** (`alsa`, `oss`, `pulse`, `jack`, `sndio`, `v4l2`, `x11grab`, `kmsgrab`, `fbdev`, `iec61883`): are not file formats at all, and ConvertX declares them as "input format" because it copied the output `ffmpeg -formats` without filtering.

**But this cribado was wrong twice and we have to say it:**

- **Positive falsehoods, first pass: 20.** `png`, `bmp`, `jpeg`, `tif`, `webp`, `psd`, `pcx`, `sgi`, `dds`… "unknown" because the demuxer is called `png_pipe`, no `png`. Corrected by adding the root of all demuxer `*_pipe`.
- **Positive falsehoods, second pass: 7.** `av1.mkv`, `h264.mp4`, `h265.mkv`, `h266.mkv`… they're not muxer names: they're **pseudoforms «coded.container» that ConvertX decomposes in code** (`ffmpeg.ts:711-714`). Corrected by treating them as alive if their container is.

**Conclusion of level 0: the name-based screening serves to guide and not to conclude.** Just count the execution CLAUDE.md §5 —*«to sound capacities in execution, not to deduce them»*— applied to myself.

---

## 4. Level 1 — semi-Aerist census by execution

**The idea that makes the problem treatable.** A mole is `(a → b, motor)`. It breaks down into two semi-edges:

- **semi-edge output** `(* → b)`: write `b` from a canonical seed;
- **semi-edge entrance** `(a → *)`: read an authentic file `a`.

There are `473 + 202 + 246 + 183 = 1 104` semi-edges compared with 138 501 edges. **And a dead semi-edge kills all the edges that use it.** The complete census cost **9 min 35 s** watch: 25 s the outputs, 7 s the second round of outputs, 297 the inputs and the 246 s its recomprobation. **[MEASURED]**

### 4.1 Semiarists of LIFE — two laps, and the second was necessary

| Engine | Declared | Live | **Dead** | |
|---|---:|---:|---:|---:|
| ffmpeg | 202 | 169 | **33** | **16,3 %** |
| imagemagick | 183 | 179 | **4** | **2,2 %** |

The first round (semillas de la Frontera) 64×48, without subtitle track 41 and 5. **Nine were false dead of mine, not the engine:**

| Revived by | Formats | Why he failed |
|---|---|---|
| seed **subtitle** (`.srt` actual) | `ass, srt, ssa, ttml, vtt, lrc` | subtitle muxers need a subtitle track to write |
| seed **CIF video 352×288** | `h261, h263` | these codecs only admit fixed resolutions; 64×48 it's not a |
| seed **channel alfa** | `matte` (IM) | «the image does not have an alpha channel» |

**Refuting the arne itself before publishing is part of the method, not an anecdote:** without the second round this report would have inflated the nominal rate 9 semi-edges and several thousand edges.

The 33 FFmpeg's dead, already confirmed: `302, ac4, amv, avs3, bit, c2, cavs, chk, cvg, dnxhd, dnxhr, dts, dv, evc, flm, gsm, gxf, js, jss, lbc, mlp, oma, rcv, scc, spx, sub, sup, thd, tun, vbn, vc1, xface, xml`. Two dominant causes, both verified in the stderr: **`Encoder not found`** (the muxer exists, the encoder is not compiled in this build) and **`received no packets`** (the muxer only admits a codec that can not be produced from any of the four seeds 4 of ImageMagick —`clip, jpt, mask, thumbnail`— require a property that the entrance does not bring (a cut-off mask, an EXIF miniature).

### 4.2 Symiarists of ENTRADA — and here appears the uncomfortable finding

| Engine | Declared | Not materializable | Under the framework | Live | **Dead** | |
|---|---:|---:|---:|---:|---:|---:|
| ffmpeg | 473 | 359 | 114 | 106 | **8** | **7,0 %** |
| imagemagick | 246 | 86 | 160 | 134 | **26** | **16,2 %** |

**The 16,2 % of the formats that ImageMagick declares to read, ImageMagick does not read them — and they are files that he just wrote himself. [MEASURED]** It is self-inconsistency of the same binary, in the same session, in the same directory.

Twenty of the twenty-six are the same story and deserve to be read integers: `bayer, bayera, bgr, bgra, bgro, cmyk, cmyka, ftxt, gray, graya, map, mono, pal, rgb, rgba, rgbo, uyvy, ycbcr, ycbcra, yuv`. Everyone makes the same mistake:

```
magick: must specify image size `…/m.rgb' @ error/rgb.c/ReadRGBImage/147.
```

Are **raw pixel formats without header**. Geometry is not in the file: you have to pass it with `-size`. And ConvertX invokes `magick ENTRADA -auto-orient SALIDA`, without `-size`, because **you don't have a place to keep that data**. The edge is irrecoverable with that invocation, and not by a motor failure: **the information is not in the file.** The other six (`avs, g4, msvg, pcl, pix, rgf`) failure due to causes of each format.

From the FFmpeg side, 8 dead (`avs, avs2, mpc, mtv, rgb, svg, txt, yuv`), half for the same reason: raw without header.

**Here too, I had to be corrected.** The first time he declared 48 dead of ImageMagick; **22 they were false negatives of my harness**: the probe was looking exactly `x.png` and `magick` write `x-0.png`, `x-1.png`… when the entrance has several frames or layers. Thirteen were killed **with empty stderr**, which is the classic signature of a harness failure and not of the engine: `avi, avif, flv, gif, m2v, m4v, mkv, mov, mp4, mpeg, mpg, psd, ptif, webm, wmv, ept, ept2, ept3, fits, fts, psb, txt`.

### 4.3 From semi-edges to edges

| | Edges | % |
|---|---:|---:|
| **Refuted: some dead half in all their engines** | **22 235** | **16,05 %** |
| The two half live in some engine (showl marque)) | 40 252 | 29,06 % |
| Undetermined: non-materializable origin | 75 874 | 54,78 % |
| Ghostscript / Gotenberg | 140 | 0,10 % |

Cause of 22 235, according to the main motor: **16 202 by half of the way out**, **5 665 by the entrance**, **368 for the two of us**. **[MEASURED]**

> **The 16,05 % of the declared edges is refracted by execution without having executed one of them.** Eleven minutes of linear probes decide 22 235 quadratic edges. That asymmetry is the methodological result of the report.

---

## 5. Level 2 — stratified random sample of the frame

**498 executed and verified edges**, of the 40 252 frame. Assignment proportional to the size of the stratum, minimum 12, random seed `20260821` scored on `muestra.json`. Each output is sounded and judged **in process** with the freezer.

| Group | N (marco) | n | Nominal | IC 95 % (Wilson) |
|---|---:|---:|---:|---|
| `ffmpeg` · different family | 7 414 | 91 | **76,9 %** | [67,3 % – 84,4 %] |
| `ffmpeg` · same family | 8 985 | 111 | **28,8 %** | [21,2 % – 37,9 %] |
| `imagemagick` · different family | 4 760 | 59 | **5,1 %** | [1,7 % – 13,9 %] |
| `imagemagick` · same family | 19 093 | 237 | **4,2 %** | [2,3 % – 7,6 %] |
| **Total** | **40 252** | **498** | **23,1 %** | **[19,6 % – 27,0 %]** |

Pondered by stratum size: **23,2 %**. The match with the 23,1 % without weighing confirms that the assignment was practically self-pondered.

Categories of gold standard on sample: **Complete 320 · DEGRADED 63 · FAILURE 112 · DESTROYED 3.**

### 5.1 What discriminates is not the motor: it is the family crossing

**76,9 % compared with 4,2 %: a factor 18 between the worst stratum and the best. []** And the explanation is not that FFmpeg is worse than ImageMagick **FFmpeg Cartesian product crosses modalities and ImageMagick's product does not**: the 473 FFmpeg input formats are video, audio, subtitles and a few images, and their 202 outputs too `473 × 202` is to declare that one can convert `.aptx` in a `.gif`. The 245 × 183 ImageMagick are almost all image against image, and there the table is almost true.

Real examples of the sample, with its stderr:

| Edge | Engine | What's going on |
|---|---|---|
| `hevc → opus` | ffmpeg | `Error opening output files: Invalid argument` |
| `avif → aptx` | ffmpeg | same as above |
| `gif → caf` | ffmpeg | same as above |
| `mjpeg → m2a` | ffmpeg | same as above |
| `aptx → isma` | ffmpeg | `received no packets` |
| `png → ico`, `cals → icon` | imagemagick | `width or height exceeds limit … WriteICONImage/1086` — the ICO has a roof 256 px and ConvertX **yes** has a special case for `ico` in `ffmpeg.ts:702` **and he doesn't have it in `imagemagick.ts`** |
| `pdb → matte`, `hdr → matte` | imagemagick | `does not have an alpha channel` |
| `epsi → group4` | imagemagick | **N2**: delivers a text file called `.group4` |
| `avif → inline`, `ptif → mov` | imagemagick | **N3**: container without any track |

`png → ico` deserves a separate line: it is an edge **popular**, of which a real product serves every day, and fails with the invocation that ConvertX makes of ImageMagick while it works with which it makes FFmpeg. **The edge is not of the pair of formats: it is of the pair (motor, parameterization)**, that's exactly what I held `fidelidad-caminos.md` §5.5 example 4.

### 5.2 Side Finding: There are edges that write OUT of fate, and a write in the working directory

After the campaign is over, `git status` about the root of the repository showed **33 files that I had not asked for**: `chunk-stream0-00001.m4s`, `init-stream0.m4s`, `o0478_map.shtml`, `z0486-17_map.shtml`… None were in the temporary directory where the outputs were written. **Reproduced after in a controlled manner, with the exact invocation of ConvertX. [MEASURED]**

| Command | Write in fate | Write down **also** |
|---|---|---|
| `ffmpeg -i trivial.mp4 DEST/t.mpd` | `t.mpd` (1 234 B) | **`init-stream0.m4s` (814 (b) and `chunk-stream0-00001.m4s` (528 447 B) at the WORKING DIRECTORY** |
| `magick trivial.png -auto-orient DEST/u.html` | `u.html` (506 B) **and `u.png` (329 B)** | **`u_map.shtml` (98 B) at the WORKING DIRECTORY** |
| `magick trivial.png -auto-orient DEST/u.map` | `u.map` (4 102 B) | — |

Three consequences, in order of gravity:

1. **The Arista `vídeo → mpd` produces a `.mpd` of 1,2 KB that's useless at all**: the 528 KB video is in two segments that stayed in another directory. It is an edge that **pass the four points of the contract** —correct signature, is a valid DASH manifest—and does not carry the content: **DESTROYED**. My own harness counted it as **Complete**, 'Cause I was just looking at the destination route.
2. **It's a confinement escape, not an aesthetic rarity.** `RESULTADOS-MCP.md` and `PLAN-ORQUESTADOR.md` §4.6 R8 design the *staging* assuming the engine writes **where you are told**. These two don't `cwd` the process writes where the orchestrator is, not where the work is. **The containment has to be a self-employment directory and disposable by conversion, not just a route of output.**
3. **An output can be several files.** `magick … out.html` produces two: the HTML and the PNG you aim at. Return only the declared delivery of a broken document `--sondear` of the verifier, which judges **a** file, you can't see it.

**And it's an autocritic of this measurement:** the criterion N3 does not detect this case, so in the sample there is an unknown number — small, but not zero — of told edges as reals that deliver an incomplete file. **Another reason why he 50,5 % it's a lower hedge.**

---

## 6. The priority stratum — the edges that the graph uses as intermediaries

`fidelidad-caminos.md` §1.3 measured that **820 of the 1 599 new pairs «ordered» (51 %) have PDF as the only possible intermediate**. If an edge to PDF was nominal, a half thesis of the multi-step would fall **100 of the 311 frame edges that play PDF** (537 in the graph declared: 352 towards PDF, 185 from PDF).

| | Result |
|---|---|
| **Nominal** | **3 of 100 → 3,0 %**, IC 95 % **[1,0 % – 8,5 %]** |
| Categories | Complete 85 · DEGRADED 12 · DESTROYED 1 · FAILURE 2 |

> **The edges to and from PDF are, with difference, the most real of the graph: 3,0 % compared with the 23,1 % general.** The «pass for PDF» `fidelidad-caminos.md` I called *«a special case solved by hand years ago»* **is also the only piece of the graph whose edges are held when they are executed.** **[MEASURED]**

The three nominals are illustrative and the three were planned:

| Edge | Category | What's going on |
|---|---|---|
| `pdf → txt` (IM) | DESTROYED | **156 520 548 B from 91 324 B**. Play, with another file and other harness, the find H4 of `fidelidad-caminos.md` §3: ImageMagick’s “TXT” is the pixels’ list |
| `pdf → cur` (IM) | FAILURE | rc=1, 0 bytes |
| `pdf → ico` (IM) | FAILURE | rc=1, 0 bytes — the same roof 256 px |

And the 12 DEGRADED **11 times the same rule**: `P7 · 1 px → 1 pt: página absurda (1920 × 1080 pt = 677 × 381 mm)`, in `png → pdf`, `jpeg → pdf`, `gif87 → pdf`, `group4 → pdf`, `png48 → pdf`, `pjpeg → pdf`, `sf3 → pdf`… **The Arista `imagen → pdf` of ImageMagick exists and works; what is wrong is that no one declares density.** It's the rule P7 the gold standard and the pair I5/I6 of `fidelidad-caminos.md`, now found massively and systematically: **it's not a case, it's the default behavior of all the edges `imagen → pdf`.**

---

## 7. The three scenarios, and why the center is the defendable

The 54,78 % undetermined is not filled with a hidden assumption. It is distributed like this:

| Indeterminate stratum motor | Edges | Summary measured in its framework | Semiarist of dead entrance measure |
|---|---:|---:|---:|
| ffmpeg | 60 664 | 50,6 % | 7,0 % |
| imagemagick | 15 210 | 4,4 % | 16,2 % |

The **stage B** applies to each piece the measured rate **his own engine** —not the global one—and it gives **48,6 %**. It is the one defended for two reasons: (a) 359 non-materializable FFmpeg inputs are uniquely-purpose exotic formats (phone audio, antique videogame containers) that are combined with the same 202 outputs, that is **more family crossing, no less**; and (b) 86 ImageMagick are mostly the same headless crude that already failed.

**PENDING:** close the undetermined stratum requires a corpus of files of those 445 formats. It does not exist in this machine and manufacture them is not possible with local motors — by definition, they are those that no local motor writes. The realistic way is the *corpus* FATE de FFmpeg (~1 GB of download) or sample banks of each format.

---

## 8. C8 — the seven cases `no_evaluable` of `referencia.json`

`bench/salidas-referencia/referencia.json` let go 7 conversions without veredicto due to lack of motor. **What is missing goes in container, not installed by hand.** And the container was already there: **convertX image brings 6 of the 7 missing engines in Windows.**

> **Change of state I provoked, just like `fidelidad-caminos.md` §0:** Docker Desktop was in **stop** when you start (`npipe:////./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified`, and `:3100`/`:3200` I relaunched it; the five containers returned alone. **They're up.** I didn't close anything.

Inventory of `filex-convertx` (Debian forky/sid), checked with `command -v`: **[MEASURED]**

| Present | Ausente |
|---|---|
| `soffice`, `libreoffice`, `pandoc`, `ebook-convert` (Calibre), `vips`, `inkscape`, `resvg`, `magick`, `ffmpeg`, `gs`, `assimp`, `dasel`, `potrace`, `vtracer`, `dvisvgm`, `xelatex`, `msgconvert`, `cjxl`, `djxl`, `heif-enc`, `python3` | **`qpdf`**, **`tesseract`** |

Outcome of the 30 conversions launched inside the container (`c8_dentro.sh`), verified **outside** with the freezer:

| # | Case `no_evaluable` | Engine | Verdict | Evidence |
|---|---|---|---|---|
| 1 | DOCX/XLSX/ODT ↔ PDF | LibreOffice | **CLOSED** | `docx→pdf`, `xlsx→pdf`, `odt→pdf`, `docx→odt`, `pdf→docx` (with `--infilter=writer_pdf_import`): **5/5 rc=0**, sentinel and table present in the five outputs |
| 2 | Markdown/HTML/DOCX ↔ others | Pandoc | **CLOSED** | `md→docx`, `docx→md`, `html→docx`, `md→html`, `docx→pdf` (xelatex), `epub→md`, `md→epub`, `docx→rtf`: **8/8 rc=0**, sentinel and board at eight |
| 3 | EPUB/MOBI/AZW3 ↔ others | Calibre | **CLOSED** | `epub→pdf`, `epub→mobi`, `epub→azw3`, `azw3→epub`, `mobi→epub`, `epub→docx`: **6/6 rc=0** |
| 4 | SVG → PNG/PDF with labelling | Inkscape / resvg / magick | **CLOSED, AND WITH A LOT** | see §8.2 |
| 5 | PDF scan → PDF with text layer (OCR)) | Tesseract / ocrmypdf | **NO CLOSED** | **convertX image does not carry `tesseract`**. It's the order C2 of V1, with the Tesseract embedded in Ghostscript: no duplicate here |
| 6 | PDF → Linearized PDF / Encrypted | qpdf | **NO CLOSED** | `qpdf --linearize` and `qpdf --encrypt`: **rc=127, there is no binary**. No container up brings him |
| 7 | image → image with libvips | vips | **CLOSED** | `png→jpg`, `png→webp`, `png→tif`: **3/3 rc=0**, signatures `jpeg`/`webp`/`tiff` correct |

**Five out of seven closed without installing anything on Windows.** The actual integration cost is: **two engines** (`qpdf`, `tesseract`) that would have to be added to an image, not seven.

### 8.1 `epub → pdf`: the most cited nominal edge of the project, refuted as universal

`fidelidad-caminos.md` §1.4 and the statement of this commission point to it as *the best example of a nominal edge of the project*: Gotenberg declares `.epub` and LibreOffice returns HTTP 500 with three different EPUBs. **That measure has not been repeated.** Two more have been made, which place it:

| Via | Result |
|---|---|
| **LibreOffice inside `filex-convertx`** (`soffice --headless --convert-to pdf entrada.epub`) | **rc=1, no output.** **[MEASURED]** |
| **Calibre inside `filex-convertx`** (`ebook-convert entrada.epub c_epub.pdf`) | **rc=0, PDF of 26 817 B, 565 recovered characters, sentinel `FILEXSENTINELA7743` and the table `AX-1` present.** 7 045 ms **[MEASURED]** |

**Two consequences, and the second changes a design rule.**

1. **The fault is from LibreOffice, not Gotenberg.** It reproduces with another build, in another operating system, invoking `soffice` directly. LibreOffice **export** EPUB and not **it matters**; that Gotenberg liste `.epub` in `Api.Extensions()` it's a declared board that your engine doesn't meet.
2. **`epub → pdf` It is NOT a nominal edge of the graph: it is a nominal edge *of a motor*.** With Calibre it exists and works **has** Calibre Adapter (`calibre.ts`, 26 inputs / 20 outputs). So the star example of the gap 2 —`epub → png` in two steps— **is achievable**; what fails is **the choice of motor**, that is the known bug of `ConvertX/src/converters/main.ts:213-229`.

> **This reinforces, does not weaken, the conclusion of `fidelidad-caminos.md` §6:** *«what is held from the graph is the correct selection with explicit cost»*. The Arista exists; the orchestrator chooses the engine that does not implement it. **The unit of the graph cannot be the pair of formats: it has to be `(formato_origen, formato_destino, motor, parametrización)`.**

### 8.2 SVG: the rasterizer that returns a perfect PNG without a single letter

The case 4 asks “SVG” → PNG/PDF **with the label**». It's rasterization itself `e1.svg` (two texts, one *sans* and one *serif*, more figures) with three rasterizers and the **ink in the text band** (`y = 155…205`), which is what the word "type" means:

| Rasterizer | Bytes | Geometry | **Ink in the text band** | Total ink | rc |
|---|---:|---|---:|---:|---:|
| Inkscape (container)) | 13 456 | 400×200 | **14,02 %** | 13,38 % | 0 |
| **resvg 0.46.0 (container)** | 8 973 | 400×200 | **0,00 %** | 8,78 % | **0** |
| magick 7.1.2 (Windows) | 8 628 | 400×200 | **15,07 %** | 13,39 % | 0 |
| magick ( Debian container)) | — | — | — | — | **1** |

MRI between pairs: Inkscape↔resvg **0,1294**; Inkscape↔magick-Windows **0,1381**; resvg↔magick-Windows **0,1369**.

**resvg returns output code 0, a PNG with valid PNG signature, of the exact geometry requested — and without a single letter. [MEASURED]** The four points of the verification contract give it good: correct signature, correct flows, correct properties, order = obtained. The only thing that the failure relates is in `stderr`:

```
Warning (in usvg::text:129): No match for '"DejaVu Sans", sans-serif' font-family.
Warning (in usvg::text:129): No match for 'serif' font-family.
```

…and the container **has 153 installed sources** (`fc-list | wc -l`). It's not a source problem: it's that this build of resvg doesn't solve families.

**This is new material for `HUECOS.md` §1, the list of documented verification failures.** It's a case that **none of the four points of the contract catches** and that **yes** I'd catch a rule of fidelity: *if the SVG origin contains elements `<text>`, the rastered output must have ink where they were*. Cost: a comparison of ink by band, of the order of the 26 ms than `verificador-fidelidad.md` measures for group C.

**And a measured portability note:** `magick svg → png` **works on the ImageMagick of Windows and fails (rc=1) debian container**. The same edge, the same engine, the same major version: real in one machine and nominal in another. **[MEASURED]** Any table of edges that don't carry the *build* as a dimension is lying in some machine.

---

## 9. Consequences for FileX Design

1. **Sound the map of abilities when booting, not reading tables.** Costs **1 104 probes** and **11 minutes** cold for FFmpeg + ImageMagick, and decide the 45 % of the population of the. `fidelidad-caminos.md` §5.2 proposed a term `T` with **+50 for "selectoralist (never successfully executed here)»** and **∞ for “refused aerist»**. With this census, **the +50 go away**: for the semi-edges no longer have to guess. There is ∞ for the refuted and a penalty for the composition residue only.
2. **The node of the graph cannot be the format, and the ridge cannot be the pair.** Four independent measures say it: `epub→pdf` is real with Calibre and nominal with LibreOffice (§8.1); `png→ico` is real by FFmpeg and nominal by ImageMagick (§5.1); `svg→png` is real in Windows and nominal in Debian (§8.2); the crude without header are irrecoverable **with the invocation of ConvertX** and trivials with `-size` (§4.2). The minimum viable edge is **`(origen, destino, motor, parametrización, build)`**.
3. **Unstop raw formats need a channel for geometry.** Are **20 of the 26** formats that ImageMagick declares to read and does not read. O FileX saves geometry outside the file and passes it with `-size`, or those 20 formats are not input formats and you have to **erase them from the catalogue declared**. Declaring them and not being able to fulfill them is what `saturacion-herramientas.md` §8 identified as **silent failure**, and that is why the declared coverage of `convert` is a security requirement.
4. **`imagen → pdf` needs explicit density, always.** Eleven of twelve degradations of the PDF stratum are the rule P7. It's not a weird case: it's the **defect** of that family of edges.
5. **The signature verification only covers the 12 % of destinations.** The Verifier Signature Vocabulary (24 names) is enough for the formats that people ask and **clearly insufficient** for the catalogue declared. ~~If FileX declares 500 output formats, you have to be able to verify 500 signatures — or **declare less**.~~

   > **Killed 22/08 (`bench/firmas-contrato.md` §3): THEY CAN'T SEE VERIFIFICATION 500 THEY DON'T EXISTEN 500 FIRMAS.** De **381 formats with veredicto, 90 (23,6 %) they don't have a marker**. The correct sentence is *«or verify those that exist and declare `no_aplica` in which he does not, or declares less»*. Enlargement of the vocabulary led the point 1 of the **12,4 % to the 54,2 %** — **but by signature, `fallo` in 0 of the 598**, and who really gets up the number is **G6** (19 edges, 17 of them that this report counted as REAL).
6. **The multi-step is reinforced right where `fidelidad-caminos.md` I'd let him:** the edges to and from PDF are the most solid of the graph (3,0 % nominal). The tip is small, but **the tip exists and its edges are real**.
7. **A self-employment and disposable work directory by conversion, not just a route.** §5.2: FFmpeg writes the DASH and ImageMagick segments the image map **in the `cwd` of the process**. AND **a conversion can produce several files**: `magick … out.html` delivers an HTML and the PNG to which it points. The verification contract needs a fifth point —*«the engine wrote something out of the statement?»*— which is trivial to implement (read the work directory before and after) and that today has no one.

---

## 10. What's left on disk

`bench/salidas-aristas/` — **1,2 MB** after rotting, they've been erased: `pool/` (**711 MB** of materialized seeds), `tmp*/`, `aristas.json` (5,8 MB) and `marco.json` (0,9 MB), all regenerable. `MANIFIESTO.md` it's a name, `sha256`, size and **the exact order** each.

| File | Description |
|---|---|
| `censo.json`, `log-semi-*.txt` | Level 0 and level 1: by name and by execution |
| `semi_salida.json` / `semi_salida2.json` | Census of demists of output, with the two turns and the stderr of each attempt |
| `semi_entrada.json` / `semi_entrada2.json` | Input Idem, with the origin of each seed |
| `agregado.json`, `resultado.json`, `escenarios.json` | Edge-level accounting and the figure with your IC |
| `muestra.json` | The 598 edges executed (498 general + 100 of the PDF stratum), one by one, with order, rc, bytes, signature, category and motive |
| `testigo.jsonl` | The six measures of the CPU witness |
| `c8/resultado.tsv`, `c8/verificado.json`, `c8/svg_comparacion.json` | The 30 conversions C8 and its verification |
| `c8/out/` | The outputs of C8 (170 KB; it was deleted `v.tif`, 16 MB) |
| `fuga/` | The controlled reproduction §5.2: files that FFmpeg and `magick` write out outside of fate |
| `_censo.py … _svg_comp.py`, `c8_*.sh/py` | Instruments, reproducible |
| `verificador_congelado.py` | Frozen copy of the verified V1 (sha256 `c753ca43…`), so that the measure does not depend on its current editions |

---

## 11. What this report has not measured — **[PENDING]**

1. ~~**The 54,78 % indeterminate.** Demands a corpus de los des 445 formats that no local motor writes. It is the only way to move from stage B to a measured number (§7).~~ **UPDATED on 03/09/2026 by worker2** (`bench/fate-y-aristas.md` §2, round 11, FATE corpus already in disk): with real files on **69 of the 445** formats (declared coverage range, does not show randomness of the 445),
   the entrance semiarist comes VIVA in the **97,1 %** and a sample of da edges
   **66,9 %** (cheaper than the contract 5 points) — the two MUY above 48,6 % of Scenario B, near 77,5 % of Scenario C. **Don't close the door 54,78 % whole**: continues to PENDING 376 formats that FATE does not name.
2. **The other half of the bias of materialization.** All input semiarists were tested with files written by the engine itself. With third party files the rate **I'd go up**, and you don't know how much, the case `txt` (§2, bias 2) shows that the difference can be total.
3. **The 88 % of destinations where N2 it's not evaluationable.** Are **436 of the 498** sample edges: in them, an output with the wrong signature passes as good. Expand the vocabulary of verifier signatures (today 24 names) is work of V1, and **he can only climb the 50,5 %, never lower it**.
4. **The 140 Ghostscript and Gotenberg** they have not shown: they are the 0,10 % of the population, but they are **all** the documentary surface of the graph. `fidelidad-caminos.md` already 69 roads on them; census is missing.
5. **The alternative invocation.** Everything has been measured with the invocation of ConvertX 50,5 % recovers with a better invocation (`-size` for the crude, `-map 0`, `-density`, `-f` explicit) **not measured**, and it is the question that decides if FileX can promise more edges than ConvertX with the same engines. It is probably the most valuable slope that opens this report.
6. **If those conversions are asked.** What they already pointed out is open `HUECOS.md` §2 and `fidelidad-caminos.md` §7.1. A nominal edge in a format that nobody asks for is nothing; one in `png → ico`, yes.
7. **qpdf and Tesseract** they're still without engine in any image up (§8, cases 5 and 6).
