# Probing 70 FFmpeg conversions

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/sondeo-ffmpeg.md)

**Agent S2 · 22/08/2026 · build `ffmpeg N-121159-g0bd5a7d371-20250921`** Data: `filex/sondeo/ffmpeg.json` · raw and order: `bench/salidas-sondeo-ff/`

---

## 0. Summary

The **70 edges** they've been gone **executed**, one by one, by `FileX.convertir()` —with disposable directory, the point census 5 and the five-point contract inside—with **n = 3** by edge. **MEASURED:**

| | edges |
|---|---:|
| **`real`** (rc = 0 and the contract does not dictate `fallo`) | **49** |
| **`nominal`** (rc ≠ 0 or the contract `fallo`) | **21** |

And the casting of the 21, that is what was meant to be distinguished:

| cause | edges | it's FFmpeg? |
|---|---:|---|
| **The probe in the process of the verifier does not read the format** | **16** | **no** |
| **FileX Parameterization: `-map 0` against the muxer `gif`** | **4** | **no** |
| **Contract threshold: the plot *priming* AAC** | **1** | **no** |
| Uncompiled coder (`build`) | **0** | — |
| The engine produced something wrong | **0** | — |

> **Not one of the 21 it's for FFmpeg.** There's no coding without compiling between these 70 —work allocation «19 of 33 are build» de
> `bench/aristas-nominales.md` of the **semi-edges of output** of the full nominal catalogue, not of which FileX declares—; **the catalog that FileX declares for FFmpeg is well chosen, and what fails is FileX looking at himself.**

**MEASURED, and it is the number of the report: 5 lines of change in
`filex/verificador.py`, 16 of the 21 they go on to `real`** (§4.4). With 1 line more in `filex/motores.py`, the 5 of `gif` also (§5.3).

Each `nominal` JSON's field is in `causa` —`verificador`,
`verificador_tolerancia` or `parametrizacion`— besides the `motivo`.
`sondeo.aplicar` ignores the keys you don't know, so the field doesn't change the behavior of the graph: it's so the next person doesn't have to rediagnose the same.

**Point 5 of the contract was not fired at once**: 0 leftovers in the 70 conversions, census taken in the 70. None of these edges write out of the statement; the case `.mpd` needs a destination `.mpd`, that is not in the catalogue. **It's reported as non-hallazgo, it's not quiet.**

**`-map 0` it's still working: 45 of 45.** All video sources derive from
`corpus/video/patologico_2pistas.mkv` and they're carrying **two audio tracks**; the 45 sounded edges with that source delivered exactly the expected tracks (the two when the destination is video, one when it is audio). **Zero regressions.**

**And a motif that the catalogue declared `real` it's REFUTED:** `mp4→gif` (`referencia.json:vid.2gif.paleta`). I was just passing because `trivial.mp4` **he doesn't have audio track**. With any MP4 I do have it, it fails just like the other four: **5 of 5 edges video→rotating gif** (§5).

> That's why `filex/sondeo/ffmpeg.json` has **71 inputs and no 70**: the first septuagésima is `mp4>gif`, and **degraded to `nominal` a mole that the engine declares `real`**. It's on purpose and with the evidence ahead:
> a table that knows that a mole does not work and continues to announce it is the fault that this repository exists to not commit.

---

## 1. How it was measured

**A graph of A A edge by probing.** `convertir()` plan, and the planner **does not always choose the direct edge**: a `sin_sondear` costs
`1,0 + 2,0 = 3,0` (`grafo.py:_coste_paso`) and two `real` chained, they cost
`1,0 + 1,0 = 2,0`. Ask him `mp3→opus` the whole graph makes you take
`mp3→wav→opus` and **the wizard who wanted to smile is not executed**. For each edge it is replaced `fx.grafo` by a `Grafo([arista])`; everything else — the order `motores.FFmpeg.orden()`, `stdin=DEVNULL`, the disposable, the census, the contract—is the core without touching.

**The `pedido` declares what is requested.** See §3: without declaring `solo_audio`, 13 of the 24 edges video→audio that today come out `real` they'd come out `fallo` it is declared, and it is measured also what happens without declaring it.

**Diagnosis apart for those who fail.** When the contract is issued `fallo` the kernel erases the disposable and the output is lost `nominal` the EXACTA order is repeated in a diagnostic directory and is probe with `ffprobe`. That is what separates “the engine produced nothing” from “the engine produced a good file that the verifier does not read”, and without it the engine produced them 21 they would have stayed in a
indistinguishable lot.

**Sources.** The corpus does not bring `.webm`, `.mov`, `.avi`, `.m4a`, `.opus` nor
`.ogg`. They are derived with `ffmpeg` direct (not with FileX: yes `wav→ogg` failure, there would be no source `.ogg` and others 5 edges would fall for a reason that is not his).
Verbatim orders, with `sha256`, in `bench/salidas-sondeo-ff/MANIFIESTO.md`.

**A source that cost an attempt:** `-c:v copy` of H.264 from MKV to AVI
**fails** — «Error writing trailer: Invalid data found».264 departs in AVCC and the classic AVI index requires Annex B. AVI is written with MPEG-4 part 2 + MP3, which is also what a `.avi` real inside. **It's from the container, not the invocation.**

### 1.1 Ruid — the batch is `SUCIA`

Active remote session and **three agents working** (S1 ImageMagick, S3 containers). Two witnesses, n = 140 each, with top of 20 in the process:

| witness | min | median | p90 | max | max/min |
|---|---:|---:|---:|---:|---:|
| process (`ffprobe -version`) | 30,7 | 37,7 | 53,7 | **299,8** | **9,8×** |
| drift (monkey-hilo) | 23,7 | 31,2 | 39,6 | 57,0 | 2,4× |

Again the pattern of CLAUDE.md §3: **the monohile is blind to multi-nucleum containment** (2,4× compared with 9,8×). No witnesses were touched. **The `ms` of this report unpacked within the batch; not compared to another report.**

---

## 2. The 70, one at a

`veredicto` is the contract one; `—` means there was no way out to judge.

### 2.1 Video → video (17): 13 `real`, 4 `nominal`

| edge | status | verdict | ms (n=3) | note |
|---|---|---|---:|---|
| `avi>mkv` | actual | ok | 3143,8 | |
| `avi>mov` | nominal | failure | 2239,9 | the probe doesn't read `.mov`; recovered with the patch |
| `avi>mp4` | actual | ok | 3318,7 | |
| `avi>webm` | actual | ok | 11270,5 | |
| `mkv>avi` | actual | ok_parcial | 2153,7 | no AVI reader: points 3 and 4 without coverage |
| `mkv>mov` | nominal | failure | 2140,4 | the probe doesn't read `.mov`; recovered with the patch |
| `mkv>webm` | actual | ok | 8917,6 | |
| `mov>avi` | actual | ok_parcial | 2233,4 | no AVI reader: points 3 and 4 without coverage |
| `mov>mkv` | actual | **warning** V3/V7 | 2342,8 | the same defect `.mov`, on the side of the |
| `mov>mp4` | actual | **warning** V3/V7 | 2134,1 | same as above |
| `mov>webm` | actual | **warning** V3/V7 | 9556,9 | same as above |
| `mp4>avi` | actual | ok_parcial | 2231,6 | there is no reader of AVI |
| `mp4>mov` | nominal | failure | 5435,1 | the probe doesn't read `.mov`; recovered with the patch |
| `webm>avi` | actual | ok_parcial | 2075,1 | there is no reader of AVI |
| `webm>mkv` | actual | ok | 2288,2 | |
| `webm>mov` | nominal | failure | 1978,3 | the probe doesn't read `.mov`; recovered with the patch |
| `webm>mp4` | actual | ok | 2490,0 | |

### 2.2 Video → audio (28): 24 `real`, 4 `nominal`

| edge | status | verdict | ms (n=3) | note |
|---|---|---|---:|---|
| `avi>flac` | actual | ok | 57,0 | |
| `avi>m4a` | actual | ok | 852,2 | |
| `avi>mp3` | actual | ok | 126,2 | |
| `avi>ogg` | actual | ok | 177,7 | passes **because the probe does not read the AVI of origin** (§4.3) |
| `avi>opus` | actual | ok | 138,7 | |
| `avi>wav` | actual | ok | 59,2 | |
| `mkv>flac` | actual | ok | 79,9 | |
| `mkv>m4a` | nominal | failure | 818,8 | *priming* AAC against the threshold (§4.5) |
| `mkv>mp3` | actual | ok | 143,3 | |
| `mkv>ogg` | nominal | failure | 174,8 | vorbis granule; recovered with patch |
| `mkv>opus` | actual | ok | 173,6 | |
| `mkv>wav` | actual | ok | 85,9 | |
| `mov>flac` | actual | ok | 113,1 | |
| `mov>m4a` | actual | ok | 1923,6 | |
| `mov>mp3` | actual | ok | 150,5 | |
| `mov>ogg` | nominal | failure | 669,8 | vorbis granule; recovered with patch |
| `mov>opus` | actual | ok | 169,4 | |
| `mov>wav` | actual | ok | 92,3 | |
| `mp4>flac` | actual | **warning** A6 | 75,4 | inflated depth AAC→FLAC |
| `mp4>ogg` | nominal | failure | 159,6 | vorbis granule; recovered with patch |
| `mp4>opus` | actual | ok | 140,4 | |
| `mp4>wav` | actual | ok | 71,0 | |
| `webm>flac` | actual | ok | 86,3 | |
| `webm>m4a` | actual | ok | 1097,4 | |
| `webm>mp3` | actual | ok | 177,8 | |
| `webm>ogg` | actual | ok | 295,8 | passes **because the origin is Opus a 48 kHz** (§4.3) |
| `webm>opus` | actual | ok | 153,0 | |
| `webm>wav` | actual | ok | 90,5 | |

### 2.3 Audio → audio (21): 12 `real`, 9 `nominal`

| edge | status | verdict | ms (n=3) | note |
|---|---|---|---:|---|
| `flac>m4a` | actual | ok | 642,1 | |
| `flac>ogg` | nominal | failure | 118,9 | vorbis granule; recovered with patch |
| `m4a>flac` | actual | **warning** A6 | 59,6 | inflated depth AAC→FLAC |
| `m4a>mp3` | actual | ok | 111,9 | |
| `m4a>ogg` | nominal | failure | 125,9 | vorbis granule; recovered with patch |
| `m4a>opus` | actual | ok | 108,6 | |
| `m4a>wav` | actual | ok | 63,6 | |
| `mp3>m4a` | actual | ok | 588,2 | |
| `mp3>ogg` | nominal | failure | 120,1 | vorbis granule; recovered with patch |
| `mp3>opus` | actual | ok | 109,4 | |
| `ogg>flac` | nominal | failure | 57,2 | vorbis granule; recovered with patch |
| `ogg>m4a` | nominal | failure | 565,1 | same as above |
| `ogg>mp3` | nominal | failure | 100,3 | same as above |
| `ogg>opus` | nominal | failure | 110,5 | same as above |
| `ogg>wav` | nominal | failure | 66,8 | same as above |
| `opus>flac` | actual | ok | 91,4 | |
| `opus>m4a` | actual | ok | 688,1 | |
| `opus>mp3` | actual | ok | 113,7 | |
| `opus>ogg` | actual | ok | 146,9 | **the only `→ogg` what's going on**: the origin already goes 48 kHz |
| `opus>wav` | actual | ok | 70,1 | |
| `wav>ogg` | nominal | failure | 152,5 | vorbis granule; recovered with patch |

### 2.4 Video → GIF (4): 0 `real`, 4 `nominal`

| edge | status | rc | ms (n=3) | note |
|---|---|---|---:|---|
| `avi>gif` | nominal | 3165764104 | 43,5 | `-map 0` against the muxer `gif` (§5) |
| `mkv>gif` | nominal | 3165764104 | 56,4 | same as above |
| `mov>gif` | nominal | 3165764104 | 66,7 | same as above |
| `webm>gif` | nominal | 3165764104 | 56,8 | same as above |

---

## 3. The core gap: the engine decides `-vn` and you don't tell the contract

`motores.FFmpeg.orden()` add `-vn` when the destination is audio category.
`nucleo.py:_un_salto` call the contract with `dict(pedido, destino=…)` and **nothing more**, so the contract doesn't know that audio was requested, compares the output to the track entry and demands that a `.wav` extracted from a `.mp4` keep the video track: **`V7 fallo`, «number of video streams other than expected»**.

**MEASURED**, running each edge with audio destination twice — one declaring
`solo_audio` and another without declaring—:

| | edges |
|---|---:|
| pass from a verdict **without failure** to **`fallo`** for not declaring | **13** |
| decrease `ok` to `aviso` | 5 |
| they don't change | 31 |

The 13: `mp4>wav`, `mp4>flac`, `mp4>opus`, `mkv>wav`, `mkv>flac`, `mkv>mp3`,
`mkv>opus`, `webm>wav`, `webm>flac`, `webm>mp3`, `webm>m4a`, `webm>opus`,
`webm>ogg`.

**They're not 28 because the defect is covered with another:** of origin `.avi` they don't fail because the probe **he can't read AVI** and the point 2 remains unreferred; those of origin `.mov` they don't fail because the probe reads **0 tracks** and then «0 expected video, 0 obtained» block. **Two defects that are canceled are not half defect: two.**

The probe declares `solo_audio` —that is the truth of what is asked for—and that is why 24 appear `real`. **But the core as it is today does not declare it**, so in production those 13 conversions would deliver `fallo`. Diff in §6.1.

---

## 4. The main finding: 16 of the 21 `nominal` they're from the SONDA, not the engine

The 16 have `rc = 0`, deliver a file `ffprobe` read without a complaint, and the contract will lie down because **`verificador.sondear_en_proceso` reads the file wrong**. There are four different defects, and the four are in the process header reader — the piece that CLAUDE.md §5 defends (“checking reading headers in process, not with `ffprobe`»). **The rule does not fall; the reader has
holes, and this probe measures which and how much they cost.**

### 4.1 `.mov` → «0 quickTime puts a second `hdlr`

`_isobmff` it's a tour of the `trak` and stays with **the last `hdlr` what do you see**. In a MP4 there's only one on the track, in the `mdia`, and it goes well. **QuickTime writes a SECOND `hdlr` inside `minf`** with the DATOS handler. Verbatim flow of the `hdlr` of the two files, byte a byte the same content:

```
=== f.mp4                      === f.mov
  hdlr -> b'vide'                hdlr -> b'vide'
                                   hdlr -> b'url '      <-- dentro de minf
  hdlr -> b'soun'                hdlr -> b'soun'
                                   hdlr -> b'url '
  hdlr -> b'soun'                hdlr -> b'soun'
                                   hdlr -> b'url '
```

Result: the three tracks are classified as "other», `n_pistas = 0`. The duration goes well (the `mvhd` yes read), so the category is still `av` and the file **looks like it looks like it looks like** readable.

And the damage is **asymmetrical**, that's what makes you not step in the eye:

* with `.mov` of **TARGET**: `obtenido < esperado` → **`V7 fallo`** → 4 edges
  `nominal` (`mp4>mov`, `mkv>mov`, `webm>mov`, `avi>mov`);
* with `.mov` of **SOURCE**: `obtenido > esperado` → **`aviso`** → 3 edges (`mov>mp4`, `mov>mkv`, `mov>webm`) appear `real` with a false warning;
* `avi>mov` it doesn't even give `V7`: gives **`G4 fallo`, «the container does not declare any track»**, because the AVI origin is not readable and the point 2 does not come to execute. **The same defect with two different symptoms according to the entry.**

### 4.2 `.avi` → there is no reader. Coverage, no fault

`sondear_en_proceso` has no branch for RIFF/AVI: returns
`categoria: "desconocida"`. With the correction F1 of the self-verifier that
**no** is a `fallo` — it's fake coverage `False` in the points 3 and 4, and the verdict goes down to `ok_parcial`. **4 edges** (`mp4>avi`, `mkv>avi`, `webm>avi`,
`mov>avi`) appear `real` but **without checking out anything**, and the 6 of origin AVI `real` with the point 2 informational statement.

**It's the most honest hole in the five and the most dangerous**: it doesn't break anything, and that's why nobody looks at it **writes AVI and cannot verify**.

### 4.3 `.ogg` of Vorbis → duration ×0,91875. The granule won't go 48 kHz

`_ogg` does `duracion_s = (granulo - preskip) / 48000.0`, **always**. It's right for Opus, which by definition delivers to 48 kHz, and **false for Vorbis**, whose granule goes to the frequency of its own flow. A Vorbis 8,000 s a 44,1 kHz is read as **7,350 s** = 8 × 44100/48000. Difference: **650 ms** against tolerance 23,2 ms.

**The control that closes it**, measured on purpose: the same audio rewritten to 48 kHz (`-ar 48000 -c:a libvorbis`) read **8,0 s accurate** in process and 8,0 in
`ffprobe`. And the pattern appears only on the 15 where it is fulfilled:

| edge | source | result | why |
|---|---|---|---|
| `wav>ogg`, `flac>ogg`, `mp3>ogg`, `m4a>ogg`, `mp4>ogg`, `mkv>ogg`, `mov>ogg` | 44,1 kHz | **failure** | the Vorbis of the Exit inherited 44,1 kHz |
| `webm>ogg` | Opus 48 kHz | **ok** | the output Vorbis is going to 48 kHz |
| `opus>ogg` | Opus 48 kHz | **ok** | same as above |
| `avi>ogg` | 44,1 kHz | **ok** | the AVI origin is not readable: there is no comparison (§4.2) |
| `ogg>wav/flac/mp3/m4a/opus` | Vorbis 44,1 kHz | **failure** | now the misread is the ORIGEN |

**12 edges fall through the granule** (7 with `.ogg` and 5 with `.ogg` of origin) **and a thirteenth, `avi>ogg`, pass by blind.** Of the 15 edges who play `.ogg`, just two —`webm>ogg` and `opus>ogg`— they go through the good reason.

### 4.4 What the patches recover — MEASURED

They pass the 21 `nominal` by himself `FileX.convertir()`, with the patched probe **in memory** (don't touch `filex/verificador.py`, that is of another agent) and with `_isobmff` **verbatim copy save three lines**:

| | before | after |
|---|---|---|
| `mp4>mov`, `mkv>mov`, `webm>mov`, `avi>mov` | failure | **ok** ×4 |
| `wav>ogg`, `flac>ogg`, `mp3>ogg`, `m4a>ogg`, `mp4>ogg`, `mkv>ogg`, `mov>ogg` | failure | **ok** ×7 |
| `ogg>wav`, `ogg>flac`, `ogg>mp3`, `ogg>m4a`, `ogg>opus` | failure | **ok** ×5 |
| `mkv>m4a` | failure | failure (§4.5) |
| the 4 of `gif` | rc≠0 | rc≠0 (§5) |

**16 of 21, with 5 lines.** Crude in `bench/salidas-sondeo-ff/reparacion.json`.

And a methodological notice that cost an iteration: **the first patch of the `.mov` I counted the tracks and I didn't read their properties**, and then the point 3 shoot
`V7 fallo, «pista de video sin dimensiones»` — I'm back 0 of 4. The good patch is the three-line patch on the original function, which you read `tkhd` and
`stsd`. **Repairing the probe hand instead of fixing the probe actually gives the wrong number.**

### 4.5 The one that doesn't recover: the one *priming* AAC against the threshold

`mkv>m4a`, and only that one. `rc = 0`, `ffprobe` reads **10,030998 s**, the hard driveway 10,023 s. But the probe in process reads from `mdhd` **10,054 s**:

```
433 tramas AAC × 1024 = 443 392 muestras / 44 100 = 10,0542 s   <- mdhd
menos 1 024 de priming  = 442 368 muestras / 44 100 = 10,0310 s <- lo que ve ffprobe
```

**A `elst` (edit list) cuts exactly a plot *priming*, and `_isobmff` don't read `edts/elst`.** Δ = 31,0 against tolerance 23,2 ms (a plot of AAC). It is the fifth defect of the probe, and the most subtle, because **normally canceled only**: if the origin is also ISO-BMFF with AAC, the probe adds the same *priming* on both sides and the rest goes well. **It's just that when the
origin is of another family** —Matroska here—which is just the case in which a
`elst` it matters.

Calibration note, with the current numbers of the four `→m4a` (tolerance = AAC plot = 1024/44100 = **23,22 ms**):

| edge | entrance (s) | output, track (s) | Δ | result |
|---|---:|---:|---:|---|
| `mkv>m4a` | 10,0230 (track) | 10,0540 | **31,0 ms** | **failure** |
| `mov>m4a` | 10,0310 (container: no legible tracks) | 10,0540 | **23,0 ms** | ok **by 0,22 ms** |
| `webm>m4a` | 10,0380 | 10,0524 | 14,4 ms | ok |
| `avi>m4a` | — (origin unreadable) | 10,0804 | — | ok, **without comparison** |

**Two of the three that pass do it through the edge or blindness.** The threshold is not poorly calibrated: what is wrong is that the probe measures the `mdhd` raw.

---

## 5. `-map 0` and the morxer `gif` destroy each other

The 4 edges video→gif dan `rc = 3165764104`. In addition to two that is
**`-1129203192 = AVERROR_ENCODER_NOT_FOUND`**, and the literal motive:

```
Automatic encoder selection failed
Default encoder for format gif (codec none) is probably disabled.
Error selecting an encoder
```

`orden()` add **`-map 0`** to any destination other than audio category, GIF included. The muxer `gif` **no audio codec by default**, so drag the audio tracks from the input abort the conversion before encode a single frame.

**It is the collision of two MEASURED rules of the project.** `-map 0` exists because without it FFmpeg discards the second audio track in silence; here it is precisely `-map 0` which breaks the edge.

### 5.1 And it refutes an edge that the catalog declares `real`

`mp4→gif` it's marked `real` with evidence `referencia.json:vid.2gif.paleta`.
**Exactly the same.** The reference used `corpus/video/trivial.mp4`, that
**he doesn't have audio track**: without audio there's nothing to map and `-map 0` it's unnoticed with a MP4 that does — the normal case — the abort conversion.

> **The Arista wasn't `real`: was `real para una entrada sin audio`.** It is the same mistake that this project denounces in the catalogs of others, committed at home and with the evidence well put.

### 5.2 The stairs: 0 → 2 → 5 of 5

Measure on the **five** edges video→gif, n = 3, without touching `motores.py` (the method is patched in memory):

| step | `real` |
|---|---:|
| **A** — the code today (`-map 0`), audio sources | **0/5** |
| **B** — `-map 0:v:0` only when fate is `gif` | **2/5** |
| **C** — B + order declares the scale that the engine applies | **5/5** |
| **D** — C + probe `.mov` patched | **5/5** |

**What B-step teaches is more valuable than the arrangement.** The 3 that they continue to fail **`I1/V7 fallo: REDIMENSIONADO NO SOLICITADO`** — because `orden()` I'll get it `scale=320:-1` on fire and **you don't tell the contract**. I mean, the fourth point of the contract, written to catch the silent re-dimensionate of
`image-worker-mcp`, **catches FileX doing the same thing.** And the 2 that "passes" in B are `mov>gif` and `avi>gif`: pass **because the probe does not know how to read its origins and cannot compare the size**. A blindness approval is not an approved one — hence step D, which confirms that with C the 5/5 it's really.

### 5.3 The shape of the defect is the same as that of the §3

`-vn` and `scale=320:-1` are **two decisions that make the engine and that the contract does not come to know**. In a case it costs 13 edges, in the other 3. **They're not two mistakes: `motores.orden()` and `contrato.verificar()` they don't share the same
`pedido`, and the one who knows what was done is the engine.** The timely arrangement is in §6; the structural — that the engine returns, along with the order, what that order declares—is what this probe recommends and **is PENDING**.

---

## 6. Changes I ask

I haven't touched it `filex/*.py`. These are the exact diffs, with the number each recovers.

### 6.1 `filex/nucleo.py` — the core declares `solo_audio` (recovers 13)

```diff
--- a/filex/nucleo.py
+++ b/filex/nucleo.py
@@ _un_salto
         censo = t.censo()
         s.sobrantes = t.sobrantes([nombre])

-        res = contrato.verificar(dentro, entrada, dict(pedido, destino=arista.destino),
-                                 censo)
+        # El motor decide `-vn` por la categoría del destino
+        # (`motores.FFmpeg.orden`) y el contrato no se enteraba: exigía que un
+        # `.wav` extraído de un `.mp4` conservara la pista de vídeo. MEDIDO
+        # (`bench/sondeo-ffmpeg.md` §3): 13 aristas vídeo→audio pasan de un
+        # veredicto sin fallo a `V7 fallo` por no declararlo.
+        ped = dict(pedido, destino=arista.destino)
+        _f = formatos.formato(arista.destino)
+        if _f is not None and _f.categoria == "audio" and not ped.get("solo_audio"):
+            ped["solo_audio"] = True
+            ped["params"] = dict(ped.get("params") or {}, solo_audio=True)
+        res = contrato.verificar(dentro, entrada, ped, censo)
```

(`formatos` it's already imported into `nucleo.py`. **The two places are needed**: point 2 look `pedido['solo_audio']` **or** `pedido['params']['solo_audio']`, and the point 4 look **only** `pedido['params']`.)

### 6.2 `filex/verificador.py` — the first `hdlr` of the `trak` (recovers 4, and take it off 3 false warnings)

```diff
--- a/filex/verificador.py
+++ b/filex/verificador.py
@@ _isobmff
             elif tipo == b"hdlr":
-                fh.seek(di + 8)
-                estado["handler"] = fh.read(4)
+                # QuickTime pone un SEGUNDO `hdlr` dentro de `minf` con el
+                # manejador de DATOS ('url ', 'alis'). Quedarse con el ÚLTIMO
+                # clasifica las tres pistas de un `.mov` como «otro» y el
+                # fichero entero como «0 pistas». MP4 no trae el segundo; MOV
+                # sí. MEDIDO: `bench/sondeo-ffmpeg.md` §4.1.
+                if estado.get("handler") is None:
+                    fh.seek(di + 8)
+                    estado["handler"] = fh.read(4)
```

`estado["handler"]` it's already restarted `None` upon entering each `trak`, so the guard is on the track and it doesn't drag anything between them.

### 6.3 `filex/verificador.py` — the Vorbis granule (repeated) 12)

```diff
--- a/filex/verificador.py
+++ b/filex/verificador.py
@@ _ogg
     if pos >= 0:
         gran = struct.unpack_from("<q", cola, pos + 6)[0]
-        d["duracion_s"] = round(max(0, gran - preskip) / 48000.0, 4)
+        # El gránulo de Opus SIEMPRE va a 48 kHz; el de Vorbis va a la
+        # frecuencia del propio flujo. Dividir siempre por 48000 deja un
+        # Vorbis de 8,000 s a 44,1 kHz en 7,350 (×0,91875) y dispara
+        # `A1/V1 fallo` en 11 aristas. MEDIDO: §4.3.
+        base = p.get("sample_rate") if p.get("codec") == "vorbis" else 48000
+        d["duracion_s"] = round(max(0, gran - preskip) / float(base or 48000), 4)
```

### 6.4 `filex/motores.py` — `-map 0:v:0` for GIF (regarder 4, and return `mp4→gif`)

```diff
--- a/filex/motores.py
+++ b/filex/motores.py
@@ FFmpeg.orden
         solo_audio = fo is not None and fo.categoria == "audio"
         if solo_audio:
             argv.append("-vn")
+        elif d == "gif":
+            # `-map 0` y el muxer `gif` se destruyen mutuamente: `gif` no tiene
+            # códec de audio por defecto y arrastrar las pistas de audio de la
+            # entrada aborta con AVERROR_ENCODER_NOT_FOUND. MEDIDO: 5 de 5
+            # aristas vídeo→gif rotas, `mp4→gif` incluida —que pasaba solo
+            # porque `trivial.mp4` no tiene audio— (`bench/sondeo-ffmpeg.md` §5).
+            argv += ["-map", "0:v:0"]
         else:
             # -map 0 EXPLÍCITO. Sin esto ffmpeg descarta la segunda pista de
```

…**and the other half, without her alone, recovers 2 of 5**: `orden()` applicable
`scale=320:-1` without declaring it, and the point 4 it calls it unsolicited re-dimensionate. Or the engine stops climbing by default, or the core has to receive from the engine what the order declares. The minimum thing that works today is that
`orden()` type in the order `ancho` that you will use — but **that demands that
`orden()` I can return something besides the `argv`, and that's already API change.** I leave it formulated, not patched.

### 6.5 PENDING, NO DIFFERENT

* **RIFF/AVI Reader `sondear_en_proceso`** (§4.2). Today FileX writes AVI and
  **it doesn't verify anything** of what he writes: 4 in the `ok_parcial` and 6 with the point 2 information.
* **`edts/elst` in `_isobmff`** (§4.5). 1 edge, and a tolerance that today passes through the edge in two other.
* **Let the engine declare what his order does** (§5.3). It's the root of §3 and half of the §5.

---

## 7. What was NOT found, said as such

* **Point 5: 0 leftovers in 70 conversions**, with census taken in the 70.
  None of these edges write out of the statement `.mpd` —528 DASH segment KB—needs a destination `.mpd`, that **is not in the catalog that FileX declares**, so I couldn't get out here.
* **0 non-compiled encoders.** This build brings `libx264`, `libx265`,
  `libvpx-vp9`, `libopus`, `libvorbis`, `libmp3lame` and `aac`, that's all that's what 70 edges need. The build/parameterization distinction that requested the commission **it exists and here it comes out 0/21 for `build`**; the dimension that does send in this catalogue is a third: **the verifier**.
* **`-map 0`: no regression.** 45 of 45 with two tracks source.
