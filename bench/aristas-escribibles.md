# Writable formats and exceptions in the conversion inventory (C50, C28)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/aristas-escribibles.md)

**worker10, CPU lane, round 20.** Branch `cpu/aristas-escribibles`.
Outputs in `bench/salidas-aristas-escribibles/`, with its `MANIFIESTO.md`.

**Machine state:** worker11 worked in parallel (Dockerfile and container documentation). We did not share a single file, but **the machine wasn't clear**: milliseconds of this report are orient and no conclusion depends on them. What is published is `rc`, bytes and counts, which are determinists.

**Interpreter:** `python.exe` Windows 3.11.9. **Engines:** `ffmpeg N-121159` (local),
`magick 7.1.2 Q16-HDRI` (local), and `ffmpeg 8.1.1-4` + `ebook-convert` + `msgconvert` inside the container `filex-convertx`.

---

## 0. Summary

| | Before | Now |
|---|---|---|
| Reason for the 445 `no_materializable` | one string, fake 73 | **53 of the 73 written, with his `rc`** |
| Semiarists of entry of those 73 | `indeterminada` | **26 living, 27 dead** (318 reading cells) |
| Indeterminate stratum | 53,88 % (worker9) | **46,78 %** |
| `chk` (residue of C28) | «another paradigm, not a flag» | **written**, and the measured paradigm |
| `oeb` (residue of C28) | «writes a directory» (inferred) | **writes a directory** (measured) |
| `eml` (residue of C28) | «writes a directory» | **rebutted: never executed** |
| «other build of FFmpeg, cost not measured | incognita | **measured: close 3 of 13, cost 0 network** |

**All this report is second machine.** The FATE corpus ~1 GB that the slope `aristas-nominales.md` claimed **it didn't take for one cell**.

---

## 1. The 73: 53 and partition predicts which — MEASURED

Pitfall 122 says the 445 inputs `no_materializable` share a unique motive and that 73 it's false, because `materializa()` just try FFmpeg if the token is in `viva_ff_out`. worker9 broke those 73 in three groups. **Playing your partition was the previous control** (t.58) and da 54 / 14 / 5 exact.

Staircase, with stop to the first success and **4 seeds** by level (`video_cif` 352×288,
`audio48` stereotyped, `subtitulo` SRT, `jpeg_exif`):

| Pass | What a call | Written | Accumulated |
|---|---|---:|---:|
| 1 | `-f <muxer>` and, if it fails, by extension | **36** | 36 |
| 2 | remedy led by `rc` | **+10** | 46 |
| 3 | the same remedy **with `-f <muxer>`** | **+7** | **53** |

**338 cells in 30 s** last time 1; the other two, 5 each cell with his
`argv`, his `rc`, their bytes, their own disposable directory and the directory census before and after (t.21).

### 1.1 Group casting is the finding, not the total — MEASURE

From the past 1, **the 36 written are the 36 of the group «never tried»**:

| Working Group9 | n | written in the past 1 |
|---|---:|---:|
| **never proved to be a destination** | 54 | **36** |
| proved as fate and died | 14 | **0** |
| tried and failed | 5 | **0** |

**The false motive was exactly where there was no probe, and only there.** It's the prediction of the pitfall 122 confirmed by execution: *«it was not possible" and "not tried" they write the same, and here they separate with 338 invocations*.

**And it's not worth extending the conclusion to the three pasts, so I give it whole.** With the remedies of §1.2 posts, the final cast is **43 of 54 · 5 of 14 · 5 of 5**: the two groups that the census had tried also close, because what was missing was the correct invocation and not a probe. **What the partition predicts is the past BARATA** —the one that only force the muxer—and there the cut is clean: 36 and 0. Say
«the already tried ones are not written" would be false; the truth is that **I'd have to try it**.

### 1.2 The `rc` he directed the remedies, and they are the messages of the engine itself

No flag from the past 2 comes out of the FFmpeg documentation: **they all come out of the way
`stderr` measured in the past 1**, that this harness keeps **complete** (C28 he's got it 400 characters and he had to run again 8 cells).

| Token | Message measured | Remedies | Result |
|---|---|---|---|
| `daud` | `Invalid number of channels 1, must be exactly 6` | `-ac 6 -ar 96000` | 1 728 192 B |
| `mmf` | `Unsupported sample rate 48000, supported are 4000, 8000, 11025, 22050 and 44100` | `-ar 44100 -ac 1` | 22 619 B |
| `filmstrip` | `only AV_PIX_FMT_RGBA is supported` | `-pix_fmt rgba` | 10 137 636 B |
| `gxf` | `gxf muxer only accepts PAL or NTSC resolutions` | `-s 720x480 -r 30000/1001 -c:v mpeg2video` | 262 052 B |
| `3gp`, `3g2` | `libopencore_amrnb ... Error while opening encoder` | `-c:v libx264 -c:a aac` | 18 698 B |
| `amr` | same as above | `-ar 8000 -ac 1 -b:a 12.2k` | 1 638 B |
| `g723_1`, `g726`, `g726le`, `alp`, `roq`, `dv`, `truehd` | restriction of rate, geometry or `-strict` | see `remedios_ff.py` | written |

### 1.3 Reproduces C28 at the foot of the letter — positive control

`firmas-cierre.md` §4.4 published three specific flags. Executed here, in another batch and with another harness:

| Format | Flags of C28 | write? | bytes |
|---|---|:--:|---:|
| `dnxhd` | `-s 1920x1080 -b:v 36M -pix_fmt yuv422p` | **yes** | 4 710 400 |
| `dts` | `-strict -2` | **yes** | 177 096 |
| `mlp` | `-strict -2 -ar 48000` | **yes** | 35 060 |

AND **`truehd` falls with the same flags as `thd`**, which is its extension: the pair C28 wrote 2/2 complete.

### 1.4 A DEFINITION, and the difference between two passes is the data

Last time 2 compose `ffmpeg -i SEM <remedio> <dest>` and **loses `-f <muxer>`** that was the last one 1 ten tokens passed it the same way because its extension coincides with the name of the muxer; the others returned
`Error initializing the muxer ...: Invalid argument`.

**With the `-f` and without touching a single flag of the remedy, seven pass from EINVAL to writings:** `alp`, `daud`, `filmstrip`, `g723_1`, `g726`, `g726le`, `truehd`.

> **It's not a second attempt to the problem: it's an incomplete harness.** The two pastes are published entirely because **the difference between them measures how much the rule is worth «force the muxer»** of `CLAUDE.md` §5: **7 of 12 cells**, about remedies that were already correct. A remedy that is measured on a different invocation than that which already worked is not measuring the remedy.

### 1.5 The 20 not written, by class — MEASURED

| Class | n | Tokens | What would you need |
|---|---:|---|---|
| `AVERROR_ENCODER_NOT_FOUND` | **13** | `ac4 aea avs3 bit cavsvideo codec2 codec2raw evc gsm ilbc oma vc1 vc1test` | another build (§3) |
| without encoder **subtitle** | **4** | `jacosub mcc microdvd scc` | a coder that this build does not bring |
| requires entry **bit map** | **1** | `sup` | an entry, not a flag |
| **network destination, no file** | **2** | `rtsp sap` | nothing: it is not a file conversion |

**The 4 of subtitles are a `ENCODER_NOT_FOUND` disguised as `EINVAL`.** The `rc` of the past 1 I said `Output file does not contain any stream`, that is read as a misconception; forcing `-c:s` the engine responds
`Error selecting an encoder`. Execution probation, `ffmpeg -encoders` just bring
**11 subtitle encoders** and none is `microdvd`, `jacosub`, `eia_608` nor
`hdmv_pgs_subtitle`. **I amplified the pitfall 72: `EINVAL` is not always “the invocation did not fulfill”, sometimes “the encoder is not” with another suit.**

---

## 2. The second half, which is the one that moves edges:

Materializing is not enough `_agrega.py` a semi-edge input comes out of the undetermined stratum **only if you read it**. The 53 samples became
`mkv`/`wav`/`png` with the invocation of the census (replicating the ConvertX adapter), and with a second round forcing the demuxer. **318 cells, 25 s.**

| Column | Live | What does it mean |
|---|---:|---|
| **nominal** (`ffmpeg -i m.tok x.mkv`) | **26 of 53** | what ConvertX would execute — **is the one that decides the A grafo** |
| demuxer forced (`ffmpeg -f tok -i ...`) | 48 of 53 | if the format is readable even |

**The 22 of difference are, the 22, CRUDOS formats**: `alaw`, `mulaw`, `s8`…`s32be`,
`u8`…`u32le`, `f32le`, `f32be`, `g726`, `g726le`, `filmstrip`, `vidc`. They don't have headers, so FFmpeg can't guess frequency, channels or depth. **It's a clean result and not a lagoon**: a `.s16le` it is not self-descriptive, and a conversion that depends on guessing it should not be declared alive.

**Five don't read or force**, and two of them for a declared limit of my harness:

| Token | Why |
|---|---|
| `ffmetadata` | it's a metadata dump: `Output file does not contain any stream`. Rightful dead |
| `rawvideo` | also needs `-pix_fmt` and `-s`; the demuxer is just not enough |
| `rtp` | needs the SDP, which goes apart |
| `hls`, `dash` | **arne limit, not format**: the sample saved is the `.m3u8`/`.mpd`, and their segments (`m0.ts`, `chunk-stream*.m4s`) they stayed in the disposable. **I don't claim that they're unreadable** |

---

## 3. The debt of “otra build de FFmpeg” ceases to be an unknown — MEASURED

`firmas-cierre.md` §8.2 it was written as an external resource *«~1 GB of FATE, or compile FFmpeg with more encoders»*, and the order asked to say with those words if it was still unmeasured. **Yes, you can measure, and the cost is zero network:** there is a second build of FFmpeg already installed on this machine, inside `filex-convertx` —**8.1.1-4 debian** compared with **N-121159** on Windows—.

The 13 `AVERROR_ENCODER_NOT_FOUND`, executed **inside** the container with the top within the order:

| Result | n | Tokens |
|---|---:|---|
| **are written in Debian and not in Windows** | **2** | `codec2` (182 B), `codec2raw` (175 B) |
| is written with a remedy of parameters | **1** | `gsm` — there `libgsm`, and the failure was `Error while opening encoder`, not «not found»; with `-ar 8000 -ac 1` gives **1 650 B** |
| they're still uncoding on the two builds | **10** | `ac4 aea avs3 bit cavsvideo evc ilbc oma vc1 vc1test` |

> **Debt was worth 13 and applies 10.** AND `gsm` teach again the pitfall 72 on the other side: **«Encoder not found and "Error while opening encoder" are two different things**, and grouping them buys the expensive remedy 5 subtitles were also tested inside: they fail the same, so **are not a default of Windows build**.

**What's next PENDING, and I'm saying it with those words:** for the 10 remaining **it's not measured** I have not downloaded FATE or compiled FFmpeg. What is measured is that **the second most obvious build and already available does not bring them**, so the debt can no longer be paid with "test on another site": it requires a built-in build on purpose, and that cost remains unmeasured.

---

## 4. Linux devices: NUEVE, not ten — REFUTED

The commission was talking about "them 10 Linux devices”. worker9 left them quiet on purpose, and rightly: sorting by **name** is the mistake that your own report corrects. Asked the FFmpeg you do know them, with `docker exec` and not deducing:

| Token | `-devices` | `-demuxers` | `-muxers` | Verdict |
|---|:--:|:--:|:--:|---|
| `alsa`, `fbdev`, `oss`, `pulse`, `video4linux2` | `DE` | — | `Ed` | **device** |
| `iec61883`, `jack`, `kmsgrab`, `x11grab` | `D` | — | — | **device** |
| `awb`, `pp`, `sndio` | — | — | — | **neither does this build know them** |

**Are 9 devices confirmed by execution, not 10.** `sndio` it's not compiled into Debian's FFmpeg, so **I can't confirm it and I don't tell it**; `awb` is an extension (AMR-WB) and `pp` is `libpostproc`, and neither of us is a device.
**Withdrawal 9 and only the 9**, with the same rule that worker9 applied to `lavfi` and
`openal`: the origin is not a file, then the edge does not exist.

### 4.1 And refill worker's half sentence9 — MEASURED

worker9 refuted the teacher with this, and rightly: *«`hls`, `dash`, `rtp`,
`rtsp` and `mpjpeg` appear to be protocols by the name and are file formats that FFmpeg **write**»*. Executed:

| Token | writes a file? | bytes |
|---|:--:|---|
| `hls` | **yes** | 112 B `.m3u8` **+ `m0.ts`**, 21 920 B total |
| `dash` | **yes** | 1 881 B `.mpd` **+ 4 segments**, 21 047 B |
| `rtp` | **yes** | 96 172 B |
| `mpjpeg` | **yes** | 163 537 B |
| `rtsp` | **NO** | `rc=-5`, 0 bytes |
| `sap` | **NO** | `rc=-5`, 0 bytes |

**Acerta en 4 of 6**, not in the 5 that he listed. `rtsp` and `sap` they're in `-muxers` —then "they're muxers" is true—but **they don't write a file**: your destination is a network URL, and neither of them appears on the list of protocols **output**. The distinction that was missing is not "protocol against format", it is **«has a file destination» against «it has no»**.

> And tip, for the fifth point of contract: **`hls` and `dash` write files that nobody asked** —a `.ts` and four `.m4s` next to the declared destination. The cell census saw them because they were ready to dispose of the disposable before and after (tight by cell).21). **Two more destinations of the family of the `ffmpeg -i x out.mpd` that already moved the point 5.**

---

## 5. `clip` and `mask`: ImageMagick declares them `rw+` and are not formats — MEASURED

worker9 left them in `im_pseudo_operador` on the occasion *«consumes a file or image: NO reclassification»*. **The fact is true and now there is mechanism:**

| Case | `rc` | Message | Verdict |
|---|:--:|---|---|
| `magick tipico.png m.clip` | 1 | `image does not have a clip mask @ error/clip.c/WriteCLIPImage/234` | he doesn't write |
| `magick tipico.png -clip m.clip` | 1 | `no clip path defined ... ClipImagePath/730` | he doesn't write |
| `magick alpha.png -clip m.clip` | 1 | also with real alpha | **he doesn't write** |
| `magick tipico.png m.mask` | 1 | `image does not have an mask channel @ WriteMASKImage/353` | he doesn't write |
| `magick alpha.png -alpha extract m.mask` | 1 | same as above | he doesn't write |
| **`magick alpha.png -write-mask alpha.png m.mask`** | **0** | — | **write** |

**Both are dumped from a metadata, not file formats:** write the trajectory of cutter and mask channel *of the input image*, and they only exist if the entrance brings them **exactly the class “metadato, not formatting»** that C28 identified to 8 targets (`No 8BIM / APP1 / IPTC / color profile data is available`), and no one had crossed the two lists.

`mask` **yes, it is** activating the mask (`-write-mask`), so your entry semi-edge is materializable; `clip` **no**, because no image of the corpus has a history of cutting `alpha.png` and no `tipico.png` for the alpha case by the pitfall 1: the alpha `tipico.png` it's entirely opaque.

---

## 6. The residue of `C28`: the three cells

### 6.1 `chk` — is written, and the paradigm is measured

`fate-y-aristas.md` §1.2 he left it out for a right reason —*«it's not a flag, it's another invocation paradigm»*— but **in the round 11 not executed**: lived in the dictionary `OTRO_PARADIGMA`, outside the loop that invokes. Here it runs.

| Case | `rc` | Files | bytes |
|---|:--:|---|---:|
| a single output file (which the census made) | −22 | 0 | 0 |
| header + pieces, with the two tracks | −22 | 0 | 0 |
| **`-map 0:v:0 -an -c:v libvpx -f webm_chunk -header h.chk -chunk_start_index 1 m_%d.chk`** | **0** | `h.chk`, `m_1.chk` | **22 777** |
| **audio variant** (`-map 0:a:0 -vn -c:a libvorbis`) | **0** | `ha.chk`, `a_1.chk` | **6 383** |

**`webm_chunk` writeable.** What was missing, and the `stderr` I was saying (`Output file does not contain any stream`), was **give him a single track**. And the verdict C28 confirmed in what matters: **the output is N files, not one**, so the contract of "a target file" is still unapplied. **The cell closes: not as "unwritten", but as "written outside the mold of a destination
unique”, and now with `rc`, files and bytes instead of with a note.**

### 6.2 `oeb` — the inference was correct, and now it is measured

C28 it was classified as “the engine writes a directory”, and that word was **a rankingr's inference**: the only thing recorded was `rc=0` and absence of regular file, because his harness only looked `os.path.isfile`. Executed with Calibre inside the container and **listing the directory**:

```
RC=0
--- que es salida.oeb --- DIRECTORIO
content.opf 1614 · cover_image.jpg 46695 · index.html 400 · page_styles.css 51
page_styles1.css 166 · stylesheet.css 334 · titlepage.xhtml 787 · toc.ncx 479
--- cola del log --- OEB output written to /tmp/c50/salida.oeb
```

**Eight files, `rc=0`, and the Calibre itself writes «OEB output written to».** Confirmed by observation C28 proposed — treating fate as a directory — is the right one.

### 6.3 `eml` — REFUTED: does not write a directory, is that it never executed

**His class came out of the default value of a sorter to a list of empty errors.** `_c28_los56.py` assign «rc=0 and without file → the engine writes a directory» when the error text is empty, and the `eml` **was empty because nobody measured it**: `eml` it doesn't even appear in `firmas_censo_local.json` nor in
`firmas_censo_contenedor.json`. There is no `rc`, nor `stderr`, neither bytes.

And when you go to measure it, they appear **two** more corrections:

1. **`msgconvert` Is present in the container**: `/usr/bin/msgconvert`. `bench/docker.md` §198 says the startup of ConvertX *«declares absent `dasel` and `msgconvert`»* — he'll declare it, but the binary is.
2. **And it's broken.** `msgconvert --help` returns **`rc=2`**:
   `Can't locate Email/Address.pm in @INC (you may need to install the Email::Address module) ... BEGIN failed--compilation aborted at /usr/bin/msgconvert line 8.`

> **The real state of `eml` it's none of the two that had been put on it.** It is not “the engine writes a directory” and it is not “the motor is not”: it is **motor present and inoperating by a unit of Perl that is missing**, with its `rc` and his message, it's the pitfall 122 **in the axis of SALIDA**, and worse: there the default value was a pattern string, and here it is a **class of remedy**, that's what someone is
> I would have gone to implement.

---

## 7. The corrected number of the stratum, with its derivation

**Two controls before moving anything** (t.58), and both with `assert` in the code:

| Control | Expected | Measured |
|---|---|---|
| the original aggregation of `_agrega.py` | 138 501 / 40 252 / 22 235 / 75 874 / 140 | **match** |
| worker9 count (`C49`) | 135 535 / 73 030 indeterminate | **match** |

`aristas_A.json` **was rotten with his order** (t.95): rebuilt with
`rehace_aristas.py`, copied to my directory as send `CLAUDE.md` §1, and returns 138 501 exact without running a motor.

Apply **two** changes, and only two:

**((a) Withdraw** of the population 9 Linux devices. Misma rule of worker9:
A ridge comes out only if **all of you** their engines declare it from an origin that is not a file. **−1 818 edges.**

**((b) Move** of `indeterminada` to `viva`/`muerta` the 53 tokens materialized **and read**, with the state that dictates the nominal column.

| | Original | worker9 (`C49`) | **C50** |
|---|---:|---:|---:|
| Population | 138 501 | 135 535 | **133 717** |
| Live | 40 252 (29,06 %) | 40 252 (29,70 %) | **44 641 (33,38 %)** |
| Refuted by execution | 22 235 | 22 113 | **26 379** |
| **Indeterminate** | **75 874 (54,78 %)** | **73 030 (53,88 %)** | **62 557 (46,78 %)** |
| Another engine | 140 | 140 | 140 |

> ### The 53,88 % go to the **46,78 %**: **7,10 points and 10 473 edges**, compared with the 0,90 points `C49`.

**And arithmetic says why it's so different from worker's correction9.** His withdrawal 16 tokens of the **population**, and each token removed only multiplies by the live outputs of its engine. Mine **reclassification 53 tokens of ENTRADA**, and each multiplies by 202 declared outputs: therefore a correction of the same size in tokens is worth eight times more in edges. **`ff_declarado_muxer` was the 16,13 % of the
stratum and complete closure.**

### 7.1 Sensitivity control: the chosen column does not touch the stratum

If the graph decided with the **demuxer forced** instead of the nominal invocation:

| | C50 (nominal) | C50 (forced) |
|---|---:|---:|
| Live | 44 641 | 48 359 (**+3 718**) |
| Indeterminate | **62 557** | **62 557** (equal) |

**The choice of column spreads live/dead and does not move the stratum or a edge**, because the two columns materialize the same 53 tokens. I publish both: the 46,78 % is robust to that decision, and the 3 718 are the price that FFmpeg cannot guess the parameters of a crude file.

---

## 8. What I refining

1. **The order: «the 10 Linux devices».** Are **9** confirmed by performance. `sndio` it's not compiled on the build that could confirm it, and `awb` and
   `pp` they're not devices (§4).
2. **worker9: «`hls`, `dash`, `rtp`, `rtsp` and `mpjpeg` are formats that FFmpeg writes».** Acerta en **4 of 6** measured: `rtsp` and `sap` they're in `-muxers` and **they don't write a file** (§4.1).
3. **C28: «`eml` and `oeb`: the engine writes a directory».** Right and now **measured** for `oeb`; **fake `eml`**, that never was executed (§6.3).
4. **C28: `chk` cannot be closed with an invocation.** His diagnosis was correct and his cell **yes, you can execute**: written (§6.1).
5. **«The cost of another build of FFmpeg is not measured».** He's already there 3 of the 13, cost 0 network (§3). For the 10 remaining **remains unmeasured**, and I say it with those words.
6. **Two defects of mine**, corrected before publishing: the last 2 lost the `-f` (§1.4), and `timeout <builtin>` back `127` making Calibre seem absent (§9).

---

## 9. What I almost published wrong — three instrument flaws

1. **Windows returns `rc` of FFmpeg SIN SIGNO.** `4294967274` is `−22`. Without turning it, my sorter `rc` I didn't recognize **not one `AVERROR`** and the 338 bugs would have gone off with the label `otro_rc_4294967274`, which is the exact look of “I don’t know what happened”. It was detected in the calibration, before the batch.
2. **`timeout <builtin>` returns 127.** Compose the cap as
   `sh -c "timeout N cd /tmp/... && ..."` makes `timeout` try to run `cd` as a binary `oeb` published `RC=127 ... NO_EXISTE`, **indistinguishable «Calibre is not in the container»** — and Calibre was: the previous order, which began by `rm`, I had written an epub 20 721 B. Corrected with
   `timeout N sh -c '<orden>'`. **This is pitfall 25 in the container harness.**
3. **A probe of `-encoders` that I returned `None` in 13 of 13.** It was the signature of the pitfall 66. With positive control (`aac`, `libx264`, `pcm_s16le`, `flac`: the four present of 226) turned out **certain**, but it was replaced equally **run** the 13 instead of looking at them on a list, which is the project rule.

**Orphans at the end: 0.** `docker ps -a` give the same 5 containers of the start and no new; `tasklist` he can't find a `ffmpeg.exe` nor a `magick.exe` (t).37, t.112). **Files outside the disposable: 0** — the cell census only saw the log appearing of the harness itself.

---

## 10. What's left of the PENDING

1. **The 10 without encoder in either of the builds** (`ac4 aea avs3 bit cavsvideo evc ilbc oma vc1 vc1test`). **The cost of a build built on purpose is not measured.** I don't mean it.
2. **`hls` and `dash` as an ORIGEN**: the sample I saved is the playlist without its segments, so its "dead" is from the harness. It closes by keeping the entire directory, which is a change of harness of three lines.
3. **`sup`** requires a bit map subtitle entry, which the corpus does not have.
   It's a remedy for **input**, like the 8 «metadata, non-format» C28.
4. **`clip`** requires an image with a cutting path (perfil 8BIM). None of the corpus brings it.
5. **`eml`**: missing measure if installing `Email::Address` in the container fixes it, and how much it costs «+50 MB and 28,1 of `qpdf`/`tesseract`.
6. **`sndio`** remains unconfirmed: none of the available builds brings it, so **I don't claim it's a device** even if it seems by the name — that it is just the mistake that this report avoids in §4.
7. **The 53 samples have not been passed by the contract.** Are 53 new file formats that the gold standard does not cover, and know how many exceed five points is another round.

---

## 11. Changes I propose and I have not made

I haven't touched it `filex/`, `pruebas/`, `ESTADO-Y-REPARTO.md`, `CLAUDE.md` nor
`PLAN-ORQUESTADOR.md`, I have not overwritten worker9 outputs.

### 11.1 In `bench/salidas-aristas/semi_entrada.json` — fund-raising arrangement

**I don't propose to edit the JSON measured**, but change who writes it
`bench/salidas-aristas/_semi_in.py`, function `materializa()` returns
`(None, "no materializable (ningun motor local lo escribe)")` without having tried anything when the token is not in `viva_ff_out`. **The negative state has to say what was attempted** (t.122). Exact site: the `return` end of `materializa()`, that happens to return a dictionary instead of a string:

```python
return None, {"motivo": "no materializable",
              "ffmpeg_declara_muxer": a in MUXERS,     # de `ffmpeg -muxers`
              "ffmpeg_intentado": a in viva_ff_out,
              "magick_intentado": a in viva_im_out}
```

With that, **the failure is seen on the day of the census and without running a motor**: 73 rows would say
`declara_muxer=True, intentado=False`.

### 11.2 In `ci/integridad.py` — notice of delivery

The check `informes-registrados` demands that everything `.md` of `bench/` figure
`ESTADO-Y-REPARTO.md`, and **the order forbids me to edit it**. So this delivery leaves that check in red until it sticks **a line**. Proposed text for table §1:

```
| C50 | `bench/aristas-escribibles.md` | worker10 | 🟢 | 53 de 73 tokens escritos con su `rc`; el estrato indeterminado baja del 53,88 % al 46,78 % |
```

### 11.3 Pitfall 125 proposed

> 125. **A remedy must be measured on the invocation that YA worked, or what you measure is the new invocation — 04/09** (`bench/aristas-escribibles.md` §1.4). Last time 1 of `C50` I wrote with `ffmpeg -i SEM -f <muxer> dest`; last time 2 added the remedies that the `stderr` dictated and, when he recomposed `argv`, **lost the `-f <muxer>`**. Ten tokens passed it the same — its extension matches the name
> of the muxer—and **the other twelve returned `EINVAL` with `Error initializing the muxer`, read as “the remedy is not good»**. With the `-f` and post **without touching a single flag of the remedy, seven pass from `EINVAL` a written**: `alp`, `daud`,
> `filmstrip`, `g723_1`, `g726`, `g726le` and `truehd`. The mode of failure is the worst possible, because the wrong failure is *«this class has no choice»*, that is a conclusion that no one ever looks again 79 —*check that what you measured is what the code executes*— moved from a control figure to a `argv`, and the 75 on the other side: there the flags were not transferred between motors, here **it
> lost the flag that was not of the remedy but of the mold**. **When you try a remedy, do it for DIFERENCE on the previous invocation—here, don't recommend—and publish the two passages: the difference between them is the data.**

---

## 12. How it reproduces

```sh
cd bench/salidas-aristas-escribibles
python rehace_aristas_copia.py   # reconstruye aristas_A.json sin ejecutar motores
python escribe_ff.py             # pasada 1: 338 celdas, ~30 s
python remedios_ff.py            # pasada 2
python remedios2_ff.py           # pasada 3
python contenedor2.py            # dispositivos, otra build, oeb, msgconvert
python cierres.py && python cierres2.py   # chk, clip, mask, gsm, eml
python lectura.py                # 318 celdas de lectura, ~25 s
python recuento50.py             # el número, con sus dos controles
```

All right: **less than two minutes machine**, without network and without GPU.
