# Milestone 2 · NVENC probing and fallback

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/hito2-nvenc.md)

Agent **H2**, 28/08/2026. Worktree isolated, `main` in `1144a83`.
Outputs and harnesses in `bench/salidas-hito2/` (`MANIFIESTO.md` with the commands).

> **State of the milestone 2: FURTHER IN THEIR THREE PUBLICS, WITH THE THIRD REFORMED AND THEIRD.** The way up there uncovered **two false negatives** that would have left the hit "made" and broken, and **the premise B6 REFUTED**: the lot does not concentrate the advantage of the GPU, the **dilution**.

---

## 0. Executable summary

| # | Claim | Marks |
|---|---|---|
| 1 | `av1_nvenc` see list **and with full help page**; failure to **open the encoder**, with `rc = AVERROR_EXTERNAL (-542398533)` and **0 frames** | MEASURED |
| 2 | **A probe of 64×64 declares to have been `hevc_nvenc` and `h264_nvenc`**, that they do work, we look exactly for bisection: **129×33** and **145×49** | MEASURED |
| 3 | The number of probe frames **he decides nothing** (1→25 identical); the **size** yes | MEASURED |
| 4 | Degradation of **co-coded** without degrading your **control of the rate** produces `rc=-22` and **0 bytes**: `libsvtav1` does not support `-maxrate` | MEASURED |
| 5 | `hevc_nvenc` by default for HEVC; `av1_nvenc` → `libsvtav1` **without intervention**, with its `rc` traveling inside | MEASURED |
| 6 | NVENC's bitrate deviation is coming from **+9,82 % to +24,59 %** and **grows when the bitrate is down**; of the `libx265`, of +2,10 % to +10,35 % | MEASURED |
| 7 | The contract gives **`ok` at 8 cells**, including the +24,59 %: **there is no VIDEO bitrate rule**, only audio | MEASURED |
| 8 | **B6: the lot gives ×4,10, the conversion loose ×7,68.** The lot DILUYE | MEASURED |
| 9 | The `bash` Python finds by name is the one **WSL2**, not the Git Bash | MEASURED |
| 10 | `cerrojo.Candado` **NO** excludes `noclobber` of the harness; `gpu.Lock` **YES**, in both directions and with the two controls | MEASURED |
| 11 | NVENC costs **~211 MiB** VRAM: the threshold 6 000 MiB from `GPU_GUARD` is calibrated to another regimen | MEASURED |
| 12 | The lock **inside the conversion** can't be put from `motores.py`: we need a line on `nucleo.py`, that's not mine | PENDING, Agreed |

**Suite:** `333 passed, 6 skipped, 1 failed`. Declared base: `298 passed, 6 skipped`.
The **36** new ones `pruebas/test_hito2.py`; the red is
`test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado` with `{'ffmpeg': ['motor']}`, **that is the expected red and accepted** (§7).

---

## 1. Where it fails `av1_nvenc`, which is what decides where the degradation goes

The rule of the project says *«`av1_nvenc` listed and not working»*. The operative question was **where**, and the answer changes the design.

**There is nothing to look at before running — MEASURED** (`sonda_nvenc.sh`):

```
Encoder av1_nvenc [NVIDIA NVENC av1 encoder]:
    General capabilities: dr1 delay hardware
    Supported hardware devices: cuda cuda d3d11va d3d11va
    Supported pixel formats: yuv420p nv12 p010le yuv444p ... (14 formatos)
    av1_nvenc AVOptions: ...
```

`ffmpeg -encoders` I'll get it ready and **`-h encoder=av1_nvenc` responds with the entire tab**: devices, pixel formats and private options. A “static” probe — which is what almost everyone would do— **I'd say yes**.

**Fails to open the encoder, before the first frame:**

```
[av1_nvenc] Codec not supported
[av1_nvenc] No capable devices found
[enc:av1_nvenc] Error while opening encoder - maybe incorrect parameters ...
[out#0/matroska] Nothing was written into output file ...
frame=    0 ... Conversion failed!
```

**Consequences of design:** as a failure `avcodec_open2` and not halfway through the flow, degradation can live **before** of the real invocation—a cheap and cashed probe—instead of having to reinvent the entire conversion. If it had failed in half, the milestone 2 I would have needed reintento with
`ffmpeg` already started, which is another cost and another contract.

### 1.1 The `rc` is the answer (pitfall 72), and here he separates two things

| Codecid | `rc` (sign) | Bytes on disk | Message |
|---|---:|---:|---|
| `av1_nvenc` | **−542 398 533** (`AVERROR_EXTERNAL`) | **0** | `No capable devices found` |
| `hevc_nvenc` to 64×64 | **−22** (`EINVAL`) | **0** | `Error while opening encoder` |

**The two return zero bytes and the two «fall when opening».** Just the `rc` he separates them, and they are opposite things: one is a card that he does not know, the other is a wrongly constructed probe `gpu.capacidad()` returns `(funciona, rc, motivo)` and not a boolean, and that's why degradation takes away `rc` inside.

### 1.2 The fate of the probe is equal — MEASURED (`sonda_rc.json`, 20 cells)

`-f null -`, `-f null NUL`, `-f null <devnull>` and a real Matroska file
**the same `rc` in the five codecs**. What doesn't matter is the size.

---

## 2. ⚠ The false negative of the probe: **the small canvas**

This is the closest finding of leaving the hit "made" and broken.

The reflex when writing a capacity probe is to make it **as cheap as possible**: a tiny canvas, a frame, and the pitfall 52 of the project
*oblige* to put the cap in the order (`-frames:v N`), which reinforces that reflection `testsrc=size=64x64 -frames:v 1`:

```
hevc_nvenc  rc=-22   <- FALSO NEGATIVO: este codificador SÍ funciona
h264_nvenc  rc=-22   <- FALSO NEGATIVO
av1_nvenc   rc=-542398533
```

**And it's not the number of frames.** Barrido de 1, 2, 3, 4, 5, 8, 16 and 25 (`sonda_frames.json`, 24 cells): **`rc` identical in the three codecs to the eight durations**. The first hypothesis — "NVENC has pipe delay and a frame does not come to issue"—was plausible and **false**.

**It's GEOMETTERY.** Barrido de 12 sizes (`sonda_geometria.json`, 36 cells, determinists):

| Codecid | 16–128 px | 144×144 | 160×160 | 320×240 |
|---|---|---|---|---|
| `hevc_nvenc` | `-22` | **`0`** | `0` | `0` |
| `h264_nvenc` | `-22` | `-22` | **`0`** | `0` |
| `av1_nvenc` | `-542398533` | `-542398533` | `-542398533` | `-542398533` |

Exact border by independent bisection on each axis (`sonda_frontera.json`), with the pixel less checked in the two axes:

| Codecid | minimum width | high | `w-1` | `h-1` |
|---|---:|---:|---|---|
| `hevc_nvenc` | **129** | **33** | `-22` | `-22` |
| `h264_nvenc` | **145** | **49** | `-22` | `-22` |

`SONDA_LIENZO = "256x256"` in `filex/gpu.py` get out of here, and
`pruebas/test_hito2.py` checks **two** addresses: that the canvas exceeds the two minimums, **and that with 64×64 the false negative continues to reproduce**.
A constant whose pitfall cannot be reproduced is a cosmetic constant.

> **The general form, which is the transferable:** a capacity probe is built with the **smallest possible entry**, and hardware accelerators have **minimum entry**. The cheap probe and the capable encoder **don't be alone**. And the fault mode is the worst possible: `EINVAL`, «invalid argument", which is exactly what one expects from a codifier that does not exist.

---

## 3. ⚠ The second false negative: **degrading the codec does not degrade its flags**

The first version of degradation was correct in the `argv` and **produced a file 0 bytes**. `av1_nvenc` → `libsvtav1`, changing the name of the codec and keeping the rate control:

```
Svt[error]: Instance 1: Max Bitrate only supported with CRF mode
[libsvtav1] Error setting encoder parameters: bad parameter (0x80001005)
[enc:libsvtav1] Error while opening encoder ...
rc = -22 ·  0 bytes
```

`-maxrate`/`-bufsize` are valid in `hevc_nvenc` and in `libx265`, and **SVT-AV1 reject them out of CRF mode**. Degradation **replaced a mistake by another**, and with a `rc` (`-22`) identical to that of the false negative §2.

He closed with him `motores._TASA` + `motores.FAMILIA_TASA`: the rate control is of the
**real encoder** —the one that remains after degradation—not the one that was asked for **performance**, not deducted from four manuals (`matriz_tasa.json`, 7 codecs × 2 mode):

| | target bitrate | constant quality |
|---|---|---|
| `hevc_nvenc`, `h264_nvenc` | `-b:v N -maxrate 1.5N -bufsize 2N -rc vbr` ✔ | `-rc vbr -cq Q -b:v 0` ✔ |
| `libx265`, `libx264` | `-b:v N -maxrate -bufsize` ✔ | `-crf Q` ✔ |
| `libsvtav1` | `-b:v N` **dry** ✔ | `-crf Q` ✔ |
| `libvpx-vp9` | `-b:v N` ✔ | `-crf Q -b:v 0 -row-mt 1` ✔ |
| `av1_nvenc` | ✘ `-542398533` | ✘ `-542398533` |

**12 of 14 cells OK**, and the 2 that they fail is two of them `av1_nvenc`, which is the premise of the milestone. The cell counts OK with `rc == 0 **y** bytes > 0`: with only the `rc`, the broken version would have happened.

---

## 4. The Criteria of the Hittite 2, clause

> «`hevc_nvenc` is used by default when the destination is HEVC; `av1_nvenc` it's probe, fault, and degrade to `libsvtav1` **without intervention**. The bitrate deviation is recorded in the output metadata.»

### 4.1 «When destiny is HEVC” — the criterion names something that is not a destination

**HEVC is not a destination in this graph.** The edges are `(extensión origen, extensión destino)` and HEVC is a **codec inside** of `mkv`/`mp4`/`mov`.
`formatos.formato("hevc")` returns `None` and he must keep returning it.

Resolution **without touching the graph**: `codec_video` is a **parameterization** of the video edges that already exist. The graph is still in **215 edges** (§7).
`pruebas/test_hito2.py::ElFormatoHevcNoEsUnaExtension` it leaves it written so that no one “closes the milestone” by adding a `Formato("hevc", …)`.

**Implemented — MEA.** With the probe capacity in `True`:

```
elegir_codec("hevc") -> codec_video_real='hevc_nvenc', nvenc=True, degradado_de=''
```

### 4.2 «It is bludgeoned, faulted, and degraded without intervention" —

Point by end `FileX.convertir`, n=9, on `corpus/video/tipico.mp4` (1920×1080, 20 s), without anyone configuring anything:

| Request | Royal codec | Median | Bytes | Tracks | `comment` in the file |
|---|---|---:|---:|---:|---|
| `codec_video: hevc` | `hevc_nvenc` | **1 899,7 ms** | 5 766 274 | 2 | `filex.codec=hevc_nvenc; filex.bitrate_pedido_bps=2000000` |
| `codec_video: hevc` (GPU vetoed) | `libx265` | 14 588,6 ms | 5 302 898 | 2 | `…; filex.degradado_de=hevc_nvenc rc=0` |
| **`codec_video: av1`** | **`libsvtav1`** | 8 697,8 ms | 5 452 547 | 2 | `filex.codec=libsvtav1; …; **filex.degradado_de=av1_nvenc rc=-542398533**` |

Third row **is the criterion**: requested AV1, nobody intervened, a file came out AV1 valid 5,4 MB with its two tracks, and **the file is written why**.

The probe costs **~250 ms** and **cachea per process**, as I asked
`PLAN-ORQUESTADOR.md` §4.3. The case is not cachea «the card was occupied»:
that's not a card measure, it's a watch measure, and cachearlo would leave a long life process degrading forever by a coincidence of 30 s.

### 4.3 «Bitrate deviation is recorded in the output metadata» — REFORM

**The clause, as it is written, is not implemented in a past**: the deviation does not exist when the `argv`. Register *inside the file* I would demand **remuxar** after measuring, that is to say a second pass above all the content to write a string 60 bytes.

**What is done, and is equivalent and free:** the file is written **I asked** (`-metadata comment=filex.bitrate_pedido_bps=…`, plus actual codec and degradation), and **the obtained is derived from the file itself** (`bytes·8/duración` less the audio declared). With the two halves inside, **the detour is computable without asking FileX anything** — that is what the clause pursues.

And a reading pitfall that almost gives a false “not written»: **the same
`-metadata comment=…` it's like it's coming out `comment` in MP4 and like `COMMENT` in Matroska.** A probe that searches for the literal key returns `None` in half of the container.

**The deviation, MEASURE** (`corpus/video/tipico.mp4`, HEVC, contract executed):

| Order | `hevc_nvenc` | deviation | `libx265` | deviation | Contract verdict |
|---:|---:|---:|---:|---:|---|
| 1 000 000 | 1 245 937 | **+24,59 %** | 1 103 453 | +10,35 % | `ok` / `ok` |
| 2 000 000 | 2 302 135 | **+15,11 %** | 2 118 408 | +5,92 % | `ok` / `ok` |
| 4 000 000 | 4 422 089 | +10,55 % | 4 144 073 | +3,60 % | `ok` / `ok` |
| 8 000 000 | 8 785 354 | +9,82 % | 8 167 678 | +2,10 % | `ok` / `ok` |

Two things than `HUECOS.md` §4 I didn't say:

1. **The deviation is not a coder constant: it grows when the bitrate is down.** The «8–11 %» published is the extreme **comfortable** A 1 Mbps are
   **+24,59 %**, and NVENC's already in `-maxrate 1,5·N` and `-bufsize 2·N` post.
   This is pitfall 68 again: **a detour without the bitrate to which it was measured is not a number.**
2. **The contract approves the eight cells, including the +24,59 %.** It's not a contract failure: `verificador.py:3719` comparison `bitrate_bps` **only against AUDIO tracks** (`x["tipo"] == "audio"`). **No video bitrate rule.** It remains as a declared void (§8) — I don't touch it, because
   `filex/verificador.py` is of N3.

> **And there's a reason to NOT reuse the existing key, which cost a `fallo` avoided:** if the video bitrate is declared as `bitrate_bps`, the contract rule would compare the **2 000 kbps video** against the **128 kbps of the audio track** and return `fallo` about a perfect output, that's why
> `decidido` uses `bitrate_video_bps`, and there's a test that watches him.

### 4.4 `-map 0` explicit — proven tip to tip

`corpus/video/patologico_2pistas.mkv` it exists for this B6, by
`Servicio.batch`, **the two clips coming from it retain their two tracks**:

```
clip05.mkv  ['hevc,video', 'aac,audio', 'aac,audio']
clip06.mkv  ['hevc,video', 'aac,audio', 'aac,audio']
```

---

## 5. B6 — the lot on a real folder, and the premise **REFUTED**

`HUECOS.md` §4 declares the lot *«the only stage where the 8,39× HEVC decides something: for a loose conversion, 16 compared with 2 s doesn't change anyone's behavior»*.

**Royal kit:** 8 clips 5 s, 39 920 528 B, recodified from the four sources of the corpus (including 4K and two audio tracks).
**Real road:** `Servicio.batch`, the one that uses the four surfaces, with
`job_id` and wait with a hump.

| Via | Midsize (n=3) | Tanks | Status | Outputs |
|---|---:|---|---|---|
| GPU (`hevc_nvenc`) | **7 645,6 ms** | 6 553 / 7 951 / 7 646 | `completed` | 8/8 |
| CPU (`libx265`) | **31 330,0 ms** | 31 330 / 31 759 / 29 997 | `completed` | 8/8 |

**Lot win: ×4,10.** (A second independent harness, with
`FileX.convertir` in loop on the same folder, **×4,43**: the order of magnitude is reproduced between Arnes.)

**Winning in conversion SUELTA, same batch: ×7,68** (14 588,6 / 1 899,7).

> ### The lot DILUYE the advantage; does not concentrate it. The premise B6 it's the other way around.

**And the mechanism is measured, not supposed.** The gain depends on the
**length of entry**, because the start of `ffmpeg`, the staging, the disposable, the census of the point 5 and the contract are costs **fixed**:

| Duration | `hevc_nvenc` | `libx265` | Winner (batch A) | Winner (batch B) |
|---:|---:|---:|---:|---:|
| 1 s | 660,4 ms | 3 871,5 ms | ×5,86 | ×2,44 |
| 2 s | 753,1 ms | 2 158,6 ms | ×2,87 | ×3,39 |
| 5 s | 775,1 ms | 3 934,1 ms | ×5,08 | ×4,68 |
| 10 s | 1 184,9 ms | 8 347,4 ms | **×7,04** | **×6,38** |
| 20 s | 1 932,5 ms | 15 202,3 ms | **×7,87** | **×6,83** |

**Cells of 10 s and 20 s reproduced between tandas; those of 1 s and 2 s no** (×5,86 compared with ×2,44 on the same file). Below ~5 the difference is not a measure: it is the floor of the instrument (pitfall 36), and the noise enters on the side of the CPU, not on the side of GPU — see §5.2.

FileX's fixed cost on the engine, isolated (nn=9, clip 5 s):

| Via | `ffmpeg` raw | `FileX.convertir` whole | Fixed |
|---|---:|---:|---:|
| `hevc_nvenc` | 753,5 ms | 780,7 ms | **+27,2 ms (+3,6 %)** |
| `libx265` | 4 047,4 ms | 4 488,8 ms | +441,4 ms (+10,9 %) |

**FileX does not eat the advantage: it costs 27 ms about a GPU conversion.** What is eaten is that a short clip does not give the card time to amortize the start of the process. **The lot is not the scenario where the GPU decides: the scenario is the LARGO file, is loose or in lot.**

### 5.1 Mandatory balance: the neighbor of CPU

**N3 I was working on CPU in parallel throughout the campaign.** It looks in the data and we have to say it:

- Cells of **GPU** reproduce between thighs inside **±2 %** (1 899,7 / 1 889,7 / 1 932,5 ms for the same file 20 s).
- The ones **CPU**, inside **±9 %** (14 588,6 / 12 907,3 / 15 202,3 ms).

The two noise witnesses gave `limpia` in the main campaign, and **that's just the case that's already known**: the monohile witness fits into a core free of the 12 and you don't see the containment. **All the ratios of this report carry the CPU in the denominator, so they are conservatives on the good side of the GPU and noisy on the other side.** The order of magnitude (×4 in lot, ×7–8 loose and long
reproduces in three independent harnesses; decimals, not.

### 5.2 A gap that the lot uncovers and is not mine

A mixed lot **cannot transcode integer**: `nucleo.convertir` rejects
`origen y destino son el mismo formato` when the extension matches, and “convert this folder to HEVC” is exactly the case of a `.mkv` that's already in the destination container, **3 of 8 files** they failed for this (2) and for an artifact of my corpus (1). Re-re-decoding inside the same container is a legitimate operation and today it does not exist `filex/nucleo.py`,
which is N3: **it is declared, unresolved**.

*(The third fault was mine: cut the clips with `-c copy` falls into the nearest key frame and leaves a stated duration that is not the real one, so the rule A1/V1 of the contract brand `fallo` the following conversion. The final clips are recodified. The contract was right.)*

---

## 6. N7 — GPU lock inside `filex/`

### 6.1 The question to be answered in number

`bench/cerrojo-unico.md` §6.6 and its slope 3 they say the `noclobber` of the harness *«is incompatible with a bytes range lock»*. **Reproduced with the two controls** (`medicion_n7.json`):

| Primitive | control − (`sh` with no one) | control + (`sh` vs `sh`) | py inside → `sh` | **`sh` LIVE IN → py** | **Excluding?** |
|---|---|---|---|---|---|
| `cerrojo.Candado` (range of bytes) | ✔ here | ✔ blocked | ✔ blocked | **✘ NO BLOOD** | **NO** |
| `gpu.Lock` (`O_CREAT\|O_EXCL`) | ✔ here | ✔ blocked | ✔ blocked | **✔ blocked** | **YES** |

**And asymmetry is worse than clean incompatibility.** `cerrojo.Candado`
*yes* block the shell — from rebound, because it creates the file and `noclobber` stare at his mere existence— **but the shell doesn't block him**, because the lock looks at ranges of bytes and not existence. It is a half exclusion, and a half exclusion is worse than no: **from the side of the `.py` it seems to work.**

**Answer to the order question: the protocol is used `harness.sh`.**
`filex/gpu.py` implementa `O_CREAT|O_EXCL` on **the same file** (`$GPU_LOCK` or `%TEMP%/filex-gpu.lock`) with **the same TSV of six fields** (`etiqueta·pid_msys·winpid·imagen·epoch·raiz`) and **the same collection of orphans** (PID + image name, robbery under `mkdir` atom). It is not touched
`bench/lib/harness.sh` nor `filex/cerrojo.py`.

**Counterpart, declared:** `O_CREAT|O_EXCL` **the operating system doesn't let go** —which is fair for what `cerrojo.py` chose the bytes lock—.
That's why the collection of orphans is mandatory and is measured: a lock of a dead PID recovers in **122,3 ms**, and one of the living owners **no** it's stolen.

### 6.2 ⚠ The finding that almost invalidates this section: `bash` **is WSL2**

The first batch said, "The shell can't take the lock **and nobody inside**». That is a negative suspended control, and with it the entire board was worth nothing — although the "positive control" was green (false): `sh_toma` I always returned `BLOQUEADO`, so “the second is blocked” was true and empty. It’s the pitfall 38 in the harness of N7.

The Comfortable Explanation—"The Positioning arguments of `bash -c` they don't work here"—it was **false**. Probed (`dbg_quebash.py`):

| Invocation from Python | `uname -a` | `$BASH_VERSION` | `/mnt` |
|---|---|---|---|
| `subprocess.run(["bash", …])` | `Linux … 6.18.33.2-microsoft-standard-WSL2` | *(empty)* | `c d wsl` |
| `subprocess.run([shutil.which("bash"), …])` | `MINGW64_NT-10.0-19045 … Msys` | `5.3.9(1)-release` | *(empty)* |

**`bash` seca solves `C:\Windows\System32\bash.exe`, the launcher WSL2.** The harness ran inside the VM, where neither the routes `%TEMP%` nor the environment cross—which is exactly the limit that the project already had written («`%TEMP%` it's by user and not crosses WSL2»), appeared by accident instead of by design. Now it is measured by purpose and as its own row (`n7_wsl2`).

**Consequences that go beyond my harness:** any code of `filex/` or of
`bench/` that invokes `bash` **by name** from Python on this machine is talking to another machine.

### 6.3 Coste, and the re-entance that the defense itself needed

| Piece | Median | n |
|---|---:|---:|
| `gpu.Lock` to take over | **1 403,6 µs** | 21 |
| `cerrojo.Candado` to take over to sunrise (comparison)) | 625,3 µs | 21 |
| Guard (`nvidia-smi --query-gpu=memory.free`) | **46,3 ms** | 9 |
| Picking up an orphan | 122,3 ms | 1 |
| Capacity probing (once, cacheado) | ~250 ms | — |

**The 46,3 ms of the guard are the figure that decides an architecture**: is the
**6,1 %** of a NVENC conversion of a clip 5 s (753,5 ms). Asking for the VRAM in each conversion would be expensive; therefore the guard is applied **when you take the lock**, once for a batch, and not for a file.

**And a pitfall that the defense created itself:** a lot that takes the lock for the whole batch and then calls `capacidad()` **it would block itself against itself**, I'd exhaust the cap and **"This card does not know how to do this"»** — a false permanent negative produced by the lock itself. `gpu.poseido()` and the re-entry by process closes it, with self-testing.

*(Second pitfall of the same site: collecting orphans **I didn't try to**.
With `espera=0` —the case of those who do not want to block—recovered the orphan and went out for the top in the same round, returning `False` with the lock already free.
The measure said “the mechanism does not work” and it worked.)*

### 6.4 The other half: `GPU_GUARD`, and its threshold is calibrated to another regimen

`filex/gpu.py` applies **thresholds** that the harness (flavored) 7 500 MiB, abortion 6 000) by VRAM free **TOTAL**, never by PID (pitfall 31). No process census: a census that only gives suspects cannot automatically decide.

**But NVENC is not the regime for which that threshold was warmed — MEASURED:**

| | MiB |
|---|---:|
| Repent (n=5, identical) | 1 473 |
| I paint during a conversion `hevc_nvenc` 1080p/20 s (n)=9 samples to 0,2 s) | 1 684 |
| **NVENC's own body** | **~211** |

The abortion threshold is **above the cost of the most expensive engine measured, EasyOCR +4 430 MiB**. NVENC costs **×21 less**. Keeping it is correct—it is a shared machine threshold and there should be no two policies—but **abort a NVENC conversion because they remain 5 999 Free MiB is to abort a task you need 211**. It is declared, not changed (§8).

*(Environment note: the desk occupied **1 473 MiB** during this campaign, not the 3 292–3 448 MiB documented 23/08. The desktop tour depends on what you have opened; the documented number is not a constant of the machine.)*

### 6.5 What is NOT closed, accurately matched

**Lock is taken around SONDEO, and not around CODIFICATE.**

`Motor` she's got three handles —`sondear()`, `orden()` and `parar()`— and **no envelops the execution**: who launches the process is `nucleo._un_salto`, who calls `motor.orden(...)` and then to `invocacion.ejecutar(...)`. From `motores.py` there's no honest way to hold a lock between the two calls: `orden()` returns before the engine starts and `parar()` only invokes when the
invocation is exhausted.

**I didn't force him**, because a lock that is taken in `orden()` and let go “somewhere” is exactly *«a lock that seems to work and not exclude»*.

**The patch is one line and is ready**, in `filex/nucleo.py:_un_salto`, right before `invocacion.ejecutar`:

```python
import contextlib                    # nucleo.py NO lo importa hoy: comprobado
from . import gpu
ctx = gpu.Lock(f"filex-{arista.motor}") if gpu.usa_gpu(argv) else contextlib.nullcontext()
with ctx:
    r = invocacion.ejecutar(argv, timeout=timeout, cwd=t.ruta)
```

`gpu.usa_gpu(argv)` already exists and decides **lexicamente sobre el argv built**, that is the only thing that does not depend on each point of invocation agrees to declare it. It is measured if applied: **1 403,6 µs** by conversion using the card — the **0,19 %** of a NVENC conversion 5 s—and **0** for those who do not.
`filex/nucleo.py` is of **N3**: I don't touch it.

Meanwhile, whoever wants exclusion has it around the batch, which is what the three harnesses of this report do and what a lot will do. **The probe — which is what the card is playing today from the package — does take the lock always.**

---

## 7. Impact on probing — measured, **not resonated**

Tocar `FFmpeg` cadits the component `motor` of his footprint. **I've measured it and I haven't resonated anything**, I've never touched `filex/huella.py`, `filex/sondeo.py` neither the field
`huella` of any `filex/sondeo/*.json`.

| Engine | Commodified components | Edges en su archivos | Caducan |
|---|---|---:|---:|
| `imagemagick` | — | 62 | **0** |
| **`ffmpeg`** | **`['motor']`** | 70 | **70** |
| `doc_libreoffice` | — | 16 | 0 |
| `doc_pandoc` | — | 16 | 0 |
| `doc_calibre` | — | 8 | 0 |

**70 edges expire; the 102 of the other four engines, none.** The granularity by motor `huella.py` promises to be fulfilled: hashea the class and its MRO, and `ImageMagick` and `Ghostscript` they don't share anything with you `FFmpeg` below `Motor`, I didn't touch.

**The graph's still having 215 edges**; what changes is your state:

| | Before (declared)) | Now |
|---|---:|---:|
| `real` | 210 | **142** |
| `nominal` | 5 | **3** |
| `sin_sondear` | 0 | **70** |

142 + 68 = 210 and 3 + 2 = 5: the 70 that go to `sin_sondear` are **exactly** the ones of FFmpeg. `sondeo.aplicar` refuses to apply a expired file, which is correct. **A FFmpeg resonating returns it to 210 + 5.**

By motor, after the change:

```
imagemagick     {'real': 67}
ghostscript     {'real':  4}
ffmpeg          {'sin_sondear': 70, 'real': 15}   <- los 15 que declara _MEDIDAS
doc_libreoffice {'real': 16, 'nominal': 2}
doc_pandoc      {'real': 24}
doc_calibre     {'real': 16, 'nominal': 1}
```

The 15 `real` that they have left to FFmpeg are the ones that their own code declares with evidence of `referencia.json`, that does not depend on the probing file.

Expected and accepted red:
`pruebas/test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado` → `AssertionError: {'ffmpeg': ['motor']} != {}`.

---

## 8. What opens this report

| # | Pending | Where he lives | Why don't I close it up |
|---|---|---|---|
| 1 | **Resondear `ffmpeg`** (70 edges) | `filex/sondeo/ffmpeg.json` | The order explicitly reserves |
| 2 | **Lock around the encoded** (§6.5), patch of a line ready | `filex/nucleo.py` | Is of N3 |
| 3 | **There is no VIDEO bitrate rule in the contract** (§4.3): +24,59 % it's like `ok` | `filex/verificador.py:3719` | Is of N3 |
| 4 | **A mixed lot is not transcoded**: `origen y destino son el mismo formato` (§5.2) | `filex/nucleo.py` | Is of N3 |
| 5 | **`GPU_GUARD` to 6 000 MiB for a consuming engine 211** (§6.4). Umbral by type of task, or one? | `harness.sh` + `gpu.py` | Changing one would only create two policies |
| 6 | **`h264_nvenc` works and is not used by default**: `codec_video` must be requested. Should `mp4→mkv` choose GPU alone? | `motores.py` | It's a product decision, not a measure |
| 7 | **NVENC's detour grows when the bitrate is down** (§4.3). There are `-rc`/`-multipass` to hold him down 2 Mbps? | — | No probe |
| 8 | **All here is from A card.** The minimums 129×33 and 145×49 are from Ampere NVENC; another generation may have other | — | No second card |

---

## 9. Files

| File | Description |
|---|---|
| `filex/gpu.py` | **New.** Lock compatible with `harness.sh`, VRAM guard and NVENC cacheado NVC capability probe |
| `filex/motores.py` | `CODECS_VIDEO`, `_TASA`, `FAMILIA_TASA`, `FFmpeg.elegir_codec`, `_video_codec`, `_metadatos`, `_a_bps` |
| `pruebas/test_hito2.py` | **New.** 36 tests; card and card `ffmpeg` they step on their own |
| `bench/salidas-hito2/` | Arneses, JSON and logs. `MANIFIESTO.md` with orders and `sha256` of the erased |

**GPU State upon completion:** lock **free** (`/tmp/filex-gpu.lock` there is no), zero own living processes, VRAM in 1 578 Used MiB / 10 538 free.

---

## NOT APPLIED — proposed pitfalls for `CLAUDE.md`, 74 to 77

*I don't apply them 4; they are grouped where needed.*

**74. A probe is written with the smallest possible entry, and the accelerator you want to sound has a MENIMOTE SIGN IN — MEASURED** (`bench/hito2-nvenc.md` §2). With `testsrc=size=64x64`, `hevc_nvenc` and
`h264_nvenc` —that **yes** they work on this card—return `rc=-22`, and the cheap probe declares that it was wrong just what was coming to validate. **It's not the number of frames**: the sweep of 1 to 25 he's the same `rc` in the three encoders;
is geometry, and the exact minimums by bisection are **129×33 for
`hevc_nvenc` and 145×49 for `h264_nvenc`** (the pixel of less in any of the two axes is enough). The destination of the probe —`-f null -`, `NUL`, `os.devnull` or a real file— **it doesn't matter 20 of 20 cells**. And the fault mode is the worst possible: `EINVAL`, «invalid argument", which is exactly what one would expect from an existing coding. **Pitfall 52 pushes towards the mistake** —the top
goes within the order, and from there to make it minimal there is a step—the cap is put in the duration, **never in size**. Corolary: `av1_nvenc` flaws with
`AVERROR_EXTERNAL (-542398533)` and the probe missized with `-22`; **the two of them leave 0 bytes and the two “fall when opening the encoder”, and only the `rc` he separates them** (pitfall 25 and 72 about a new resource). And the other side: `av1_nvenc` appears in `ffmpeg -encoders` **and `-h encoder=av1_nvenc` returns the entire chip** —devices, 14 pixel formats, AVOptions—so that **there's nothing
that sound statically**: flaws `avcodec_open2`, with `frame=0`.

**75. Degrading a spare engine is not changing the name: your BANDERAS are not transferred, and degradation becomes the new failure — MEASURED** (same as above §3). Degradation `av1_nvenc` to `libsvtav1` keeping the rate control da
`Svt[error]: Max Bitrate only supported with CRF mode`, `rc=-22` and a file
**0 bytes**: SVT-AV1 rejects `-maxrate`/`-bufsize` out of CRF mode, while
`hevc_nvenc` and `libx265` they accept them `argv` was impeccable and degradation worked “on paper». **Parameterization belongs to the motor that EXECUTE, not to which it was requested**, and the table that fixes it cannot be deducted from the documentation of four different projects: the cells are executed and the `rc` each (12 of 14 OK; the 2 that fail are the premise).
**And a cell counts good with `rc == 0` AND `bytes > 0`**: with only the `rc`, the broken version passes 23 in the spare engine shaft.

**76. The advantage of an accelerator depends on the input TAMAÑO, so a small file lot DILUYE instead of concentrating it — MEASURED, and refute
`HUECOS.md` §4** (same as above §5). The gap B6 declared the lot *«the only stage where the 8,39× HEVC decides something»*. About a real folder 8 clips by
`Servicio.batch`, GPU wins **×4,10**; on **one** long conversion of the same batch, **×7,68**. The mechanism is measured and is a fixed cost: the same file to 1, 2, 5, 10 and 20 S da ×2,4–5,9 / ×2,9 / ×4,7–5,1 / ×6,4–7,0 /
**×6,8–7,9**, and FileX only adds **27,2 ms (+3,6 %)** on the `ffmpeg` raw, so **it's not the orchestrator**: is that a short clip does not amortize the start of the process. **The scenario where the GPU decides is the LARGO file, loose or in lot.** Two notices that go with this: below ~5 the difference is on the floor of the instrument and **it does not reproduce between the thongs** (×5,86 and ×2,44 on the
same file 1 s); and with a neighboring agent on CPU, **GPU cells reproduce inside ±2 % and CPUs within ±9 %** — all ratio GPU/CPU takes the noise in the denominator. Corolario, which is the pitfall 68 again:
**a «×N» without the length of the entry is not a number**, and the ×8,39 I didn't declare it **it's not a constant**: the «8–11 %» published is the comfortable end, and to 1 Mbps are
**+24,59 %**.

**77. `bash` from Python is NOT the Git Bash: it is the launcher of WSL2, and a cross-check machine without saying it —** (same as above §6.2).
`subprocess.run(["bash", …])` solves `C:\Windows\System32\bash.exe` (`uname -a` → `Linux … microsoft-standard-WSL2`, `$BASH_VERSION` **empty**,
`/mnt` → `c d wsl`), while `shutil.which("bash")` Git's (`MINGW64_NT-10.0-19045`, bash 5.3.9), that is the one who executes
`bench/lib/harness.sh`. With the wrong one, the control **negative** of the locks harness gave «the shell can't take the lock **and nobody inside**» —true, and on another machine—and control **positive** it came out green for the wrong reason, because a probe that always responds “blocked” makes “the second one is blocked” trivially true. **Invocates the interpreter by
route solved, never by name**, and when negative control suspends, suspects the instrument before the object. *(And the second finding of the same site, which is content: `filex/cerrojo.py` **no** excludes `noclobber` of the harness, but **he's blocking him** —bounce, because it creates the file—so exclusion is **asymmetrical**: from the side of the `.py` it seems to work
exclusion is worse than any. The answer is to use the primitive harness,
`O_CREAT|O_EXCL`, with its same file, its same six-field TSV and its same orphan collection — and declare that this primitive, unlike the bytes range lock, **the operating system doesn't let go**, so the collection of orphans is no longer a luxury. A re-entry lock from the process is not a luxury either: without it, a lot that takes the lock for the whole batch is blocked
against himself by sounding **a false «no»**.)*
