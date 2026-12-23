# Video bitrate and locking during encoding (N4)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/bitrate-y-lock.md)

**Date:** 2026-08-28 · **Agent:** N4 · **Worktree:** `agent-a252dc57c56703459`
**Task:** N24 (video bitrate rule in contract), N25 (GPU lock surrounds the encoded), N22 (`.pdb`, the last `sin_vocabulario` real debt).

**Restriction completed:** the GPU was using it by another agent (S6). **No cell in this report encodes on the card.** The only thing that touches her is the only reading consultation `nvidia-smi` that makes `gpu.guardia()`, and it comes out in time §3. The Lock of Machine **it's not taken**: measures §3 and the test `pruebas/test_bitrate_y_lock.py` point `GPU_LOCK` to a file
of the `tempdir`. The NVENC figures shown are **of H2, quoted**.

---

## 0. What comes out of here, in seven lines

1. **N24 — the rule was not missing: the DATO was missing.** *Neither the probe in process nor
   `ffprobe -show_streams` publicize the `bitrate_bps` from a track of VIDEO* — 4 containers 4 with `None`. Remove the filter `tipo == "audio"` reported H2 **I wouldn't have arranged anything** (pitfall 58).
2. **On the only observable — the bitrate of the CONTENDEROR — the two classes SE SOLAPAN**: legitimate **+106,13 %**, pathological from **+82,13 %**.
   **No bilateral threshold**, and the right question was the one of the pitfall 51.
3. **There is an asymmetric rule, and asymmetry has demonstration, not prudence**: audio only SUMA, so the container is cot **superior** from the video. It is always worth it; up, only without audio.
   **Plateau 0 false positives: 60–75 %. `BITRATE_VIDEO_TOL = 0.60`.**
4. **Point to tip 84 cells:** of 12 pathological that went out `ok_parcial`,
   **8 they go on to `fallo`** and 4 are declared unevaluable. **0 false positives on 72 legitimate and 0 of 53 gold standard outputs moved.**
5. **N25 — the measure H2 reproduces and its CIFRA does not.** `gpu.Lock` to take over **1 341,1 µs** compared with his 1 403,6 (−4,5 %), but his patch uses
   `with gpu.Lock(...)`, and `__enter__` call `guardia()`: **47 482,6 µs**,
   **×35,4** what his report attributes to him — and contradicts his own §6.3.
   Applied with the guard **outside the reentry**.
6. **N22 — `.pdb` are not two formats: it is a Palm CONTENDEER with at least TRES types**, and the reason why he left himself out was true by measuring something else: the 32 first bytes of a PalmDB **are the file name**. The marker is on the byte 60. **Securing** — the other way around `vips:mat`.
7. **Footwear, MEASURED and NO resonated:** component `contrato` changes from
   `38626025e73df9e1` to `9beb191c5479d72e` and **caduca in the 5 engines**; the low graph **210 `real` / 5 `nominal`** to **57 / 3 / 155 `sin_sondear`**.
   `filex/nucleo.py` **it's not on any prints**: N25 nothing.

---

## 1. Method and confinement

- Disposable directory in Spain `%TEMP%`, **before and after** (R21). First: 6 files before, **60 appeared, 0 not ordered**. Second: 66 before,
  **28 appeared, 0 not ordered**. It is deleted at the end; nothing binary is versiona.
- Tops: `-t`/`-frames:v` they don't need to because no order uses infinite flow filters, but **all `subprocess` take a ride `timeout` explicit** (900 s encoded, 300 the probes) and `stdin=DEVNULL`. No orphan.
- Container for N22: `docker ps -a` before and after (6 containers, the same), `--name` unique by invocation (`n4-pdb-1`..`n4-pdb-8`), and
  **`--rm --init --entrypoint timeout -k 5 N`** — with `--init`, that without him are
  `rc=125` and zero bytes (pitfall 71).
- **Noise witnesses**, both, with a top of their own 20 s. The batch of §3 repeated: the first ran **with my own encoding campaign on top of it** and the second one is not H2 use the second.
- The suite and the gold standard run with restored LFS corpus (`git lfs checkout`; `tipico.png` = 42 855 B, pitfall 34).

### 1.1 A worktree pitfall that cost a whole batch

**The 53 gold standard outputs NO version** (`CLAUDE.md` §6: not regenerable binary outputs are versioned, so in a *worktree* new
`bench/salidas-referencia/` he's got only one `MANIFIESTO.md` and `referencia.json`.
`bench/salidas-verificacion/trabajos.py` builds the routes against his own
`RAIZ`, that in a worktree is the worktree, and the first pass of the harness returned

```
[antes] 53 salidas en 88 ms | FALSOS POSITIVOS 52 | contrato {'fallo': 53}
```

**53 `fallo` rules `G1`/`G2` and 52 «false positives» without anyone touching a code line.** This is pitfall 34 on another asset. `referencia.json` already brings the ABSOLUTA route of each output and there is: `regresion_53_n4.py` remapea by base name and reproduce the published verdict **in detail** (`ok 39 · aviso 3 · ok_parcial 10 · fallo 1`, fidelity `37/8/8/0`).

---

## 2. N24 — the video bitrate

### 2.1 The gap is real and its CAUSA was not the one that was published — MEASURED

`hito2-nvenc.md` §4.3 he says, and it's true, `verificador.py` *«comparison
`bitrate_bps` **only against AUDIO tracks** (`x["tipo"] == "audio"`). No video bitrate rule»*. Reproduced: the 8 NVENC cells are released `ok`.

**But removing that filter would not have produced a single comparison**, because the key doesn't exist on the video streams. `bench/salidas-bitrate/dbg_sonda.py`, same entry, four containers:

| target | co-coded | `pista.bitrate_bps` (video) | `sonda.bitrate_bps` (container) |
|---|---|---|---:|
| `.mp4` | libx264 | **`None`** | 970 041 |
| `.mkv` | libx264 | **`None`** | 969 064 |
| `.webm` | libvpx-vp9 | **`None`** | 697 393 |
| `.mov` | libx264 | **`None`** | 969 956 |

And it's not from the probe in process: **`sondear_subproceso` nor does it publish it**, and it looks in its own code — the branch `t == "video"` allot `ancho`, `alto`, `fps` and
`profundidad_bits` and **no** `bitrate_bps`; only the audio branch does it. The same applies to audio tracks within a container: `tipico.mp4` and
`patologico_2pistas.mkv` back `bitrate_bps = None` in **all** their tracks, so **the audio bitrate rule that does exist can also be shot on a video**; only acts on loose audio files.

This is pitfall 58 exactly: *the fact was true and the cause was a lower level*. Whoever would have “drawn the filter” would have written code for a problem that did not exist and would have left the one that did.

### 2.2 The campaign — 84 cells, and the three variables that the pitfall sends to vary

| shaft | values | why |
|---|---|---|
| encoder | `libx264`, `libx265`, `libsvtav1`, `libvpx-vp9` | **pitfall 78**: a calibrated threshold with a motor describes that engine |
| source | `trivial.mp4` (640×480, 5 s, **without audio**), `patologico_2pistas.mkv` (1280×720, 10 s, **2 audios**), `tipico.mp4` (1920×1080, 20 s, 1 audio) | **pitfall 50**: the entrance varies |
| container | `.mkv` and `.mp4` | two muxers, two overloads |
| rate requested | 200 k, 500 k, 1 M, 2 M, 4 M, 8 M | **pitfall 76**: a detour without your rate is not a number |

**72 legitimate cells** by `FileX.convertir` with the vetoed GPU (`gpu._CACHE` preloaded to `False`, the language of `pruebas/test_hito2.py`: does not touch the card or its lock) and **12 pathological**, manufactured to make the engine **ignore** the request: `-crf 51` declaring 4 Mbps, `-crf 10` declaring 300 kbps, and encode a ×0,1 and ×10 of the declaration.

**The instrument** (pitfall 62): the field truth of the video bitrate is taken adding the PAQUETES (`ffprobe -show_entries packet=codec_type,size`). That runs through the entire file and **the contract cannot do**: serves as a rod, not as a probe.

**A poorly mounted cell, registered as such** (pitfall 38): the first time he sent `2pistas` to `.mkv`, and `.mkv → .mkv` he's not on his way. **24 blank cells with `veredicto=None` and without a single error per screen.** They repeated themselves against
`.mp4`, that the container varies by step.

### 2.3 The legitimate detour is enormous, and depends on the FUENTE rather than the engine

About the truth of the field (`desvio_real`), 72 legitimate cells:

| co-coded | n | worse down | worse by the top |
|---|---:|---:|---:|
| `libsvtav1` | 18 | −45,24 % (`trivial` @8 M) | **+56,30 %** (`trivial` @1 M) |
| `libx264` | 18 | **−47,65 %** (`trivial` @8 M) | +2,32 % |
| `libx265` | 18 | −38,07 % (`trivial` @8 M) | +2,19 % |
| `libvpx-vp9` | 18 | **−54,83 %** (`trivial` @8 M) | +7,83 % |

| source | n | route |
|---|---:|---|
| `trivial` (640×480, 5 s) | 24 | **−54,83 % .. +56,30 %** |
| `2pistas` (1280×720, 10 s) | 24 | −38,58 % .. +20,11 % |
| `tipico` (1920×1080, 20 s) | 24 | −33,62 % .. +7,83 % |

**The large deviation is not of the encoder: it is from the INTRADA.** The four worst “down” are the same cell — ordering 8 Mbps to a 640×480 of 5 seconds that does not fill them—and the worst "up" is the same small file with SVT-AV1. About 1080p the four encoders clamp the rate inside ±7 %.

And the corollary for H2: **the +24,59 % of `hevc_nvenc` to 1 Mbps are comfortably within the legitimate range of CPU encoders.** A tolerance of 15 % like the one in the audio rule would **19 false positives of 72**.

### 2.4 There is a threshold? About the good observable YES; on which there is, NO

`desvio_real` — the contract **he doesn't have any**:

| |deviation| legitimate | minimum pathological | |
|---:|---:|---|
| **+56,30 %** | **+89,40 %** | gap **33,09 points** |

`desvio_contenedor` — the only one in process:

| |deviation| legitimate | minimum pathological | |
|---:|---:|---|
| **+106,13 %** | **+82,13 %** | **SE SOLAPAN** |

**The solope makes it the audio, and it is measured:** with the same order 2 Mbps,

| source | `n_audio` | real video | container | delta | what the probe knows about the audio |
|---|---:|---:|---:|---:|---|
| `trivial` | 0 | 1 783 387 | 1 786 182 | **+2 795** | — |
| `tipico` | 1 | 2 008 438 | 2 101 675 | **+93 237** | `[None]` |
| `2pistas` | 2 | 1 993 825 | 2 187 118 | **+193 293** | `[None, None]` |

On 200 kbps orders, those 193 293 audio bps are **+96 %** of bias in a perfectly good conversion: `2pistas → .mp4` to 200 kbps da **+95,17 % (x264)**, **+98,10 % (x265)**, **+101,11 % (vp9)** and **+106,13 % (svtav1)** of
`desvio_contenedor`. **And the probe can't subtract it: public `None`.**

### 2.5 The rule that YES can be written, and its plateau

Asymmetry is not prudence, it is an inequality: **audio only adds**, later

```
bitrate_video  ≤  bitrate_contenedor
```

- **Down the bottom is always worth.** If the container is already short, the video is short secure. No audio track can make a false positive.
- **Upstairs is only decidible without audio.** With audio it declares
  `informativo`, that is what this verifier does where you cannot know.

**The table, on `desvio_contenedor`** (pitfall 51: what catches and what breaks every candidate):

| threshold | ABAJO (72 fp/pitfalls of 6 | ARRIBA without audio (24 fp/pitfalls of 2 |
|---:|---|---|
| 25 % | 10 of 72 / **6 of 6** | 4 of 24 / 2 of 2 |
| 40 % | 3 of 72 / **6 of 6** | 3 of 24 / 2 of 2 |
| 50 % | 1 of 72 / **6 of 6** | 1 of 24 / 2 of 2 |
| **60 %** | **0 of 72 / 6 of 6** | **0 of 24 / 2 of 2** | ← **edge down the plateau** |
| 75 % | 0 of 72 / 6 of 6 | 0 of 24 / 2 of 2 | ← plateau |
| 100 % | 0 of 72 / **0 of 6** | 0 of 24 / 2 of 2 |
| 150 % | 0 of 72 / 0 of 6 | 0 of 24 / **1 of 2** |

Up from 60 to 75 **he doesn't catch a cell anymore**; go down 50 purchase **two false positives for zero detection**. `BITRATE_VIDEO_TOL = 0.60`.

Margins: **5,21 points** on the worst legitimate down (−54,79 %) and **3,43** up without audio (+56,57 %); **22,13 points** below the less bad pathological down (−82,13 %) and **59,33** up (+119,33 %).

**No plateau for a second level `aviso` stricter**: below 60 % all candidates already cost false positives **a level**, the other way around that audio (15 % warning / 50 % failure).

### 2.6 Point by end `verificar()`, before and after —

`bench/salidas-bitrate/verificar_v10.py`, the 84 cells by the entire contract, with the verifier of `HEAD` and with the tree:

| | before (`HEAD`) | **after** |
|---|---|---|
| legitimate (72) | `ok_parcial` 72, **0 findings V10** | `ok_parcial` 72 · **0 false positives** · 4 with `informativo` |
| pathological (12) | `ok_parcial` 12, **0 findings V10** | **`fallo` 8** · `ok_parcial` 4 with `informativo` |

The **4 that doesn't catch is exactly the family declared**: exceed the rate
**with audio tracks** (`2pistas` and `tipico`, `crf10_supra` and `diez_veces_mas`).
They don't hide: they come out with a finding that says why it's not evaluationable.

### 2.7 False positives on 53, before and after —

```
[antes]   53 salidas | FALSOS POSITIVOS 0 | contrato {ok 39, aviso 3, ok_parcial 10, fallo 1}
                                          | fidelidad {ok 37, aviso 8, ok_parcial 8, fallo 0}
[despues] 53 salidas | FALSOS POSITIVOS 0 | contrato IDÉNTICO | fidelidad IDÉNTICA
--diff -> 0 de 53 salidas cambian de veredicto o de reglas.
```

Not one moves, and the motive is structural: **none of the 53 take a ride
`bitrate_video_bps` on your order**, because that key introduced it `motores.py` on the milestone 2 and the gold standard is August. V10 you can't shoot it there.

### 2.8 What this rule does not cover, said by name

- **Overpass the rate with audio** (4 of 12 pathological cells). It closes as soon as the probe — or the `decidido` of the engine—publish the audio bitrate.
  `motores.FFmpeg` **you know that**: write `-b:a 128k` in the `argv`. It'd be enough to put him in `decidido` as `bitrate_audio_bps` and subtract it here. **`motores.py` it is not mine; it is PENDING and bound.**
- **NVENC hasn't been measured in this round.** The four rows of `hevc_nvenc` they're from H2. The rule has been checked against them *as data* —no one comes out
  `fallo`, own test—not against the card.
- **The pathological class is made by me**, four families. There is no real engine that ignores the rate in this corpus; the precedent that motivates it (ConvertX delivers by handing over the rate 64 kbps per 192) is audio.
- **The threshold was warmed with `duracion_s` reliable.** About a file whose declared duration is not the real, `bytes·8/duración` lies and V10 that family covers the rule of truncated (pitfall) 46), not this one.

---

## 3. N25 — the lock surrounds the encoded, and the patch H2 costs ×35

### 3.1 The measure of others, reproduced BEFORE touching anything (pitfall 58)

Two sodas, the first one ran **with my own encoding campaign on top of it** and is published only to see the difference; the comparison with H2 use the second one, with the two clean witnesses (derive ×1,018, level 29,85→29,13 ms).

| piece | H2 §6.3 | **batch 1 (with its own noise)** | **batch 2 (idle)** | n |
|---|---:|---:|---:|---:|
| `gpu.Lock` to take over | 1 403,6 µs | 2 180,3 µs | **1 341,1 µs** *(−4,5 % of H2)* | 21 |
| `guardia()` (`nvidia-smi`) | 46,3 ms | 47,26 ms | **46,86 ms** *(+1,2 %)* | 9 |
| **`with gpu.Lock(...)`** | *(not published)* | 48,67 ms | **47,48 ms** | 9 |
| `gpu.usa_gpu(argv)` | — | 1,3 µs | **0,9–1,0 µs** | 201 |

**The two figures H2 reproduced.** Tag `SUCIA`, structural.

### 3.2 And your patch doesn't cost what it says — REFUTED

§6.5 proposes, literally:

```python
ctx = gpu.Lock(f"filex-{arista.motor}") if gpu.usa_gpu(argv) else contextlib.nullcontext()
with ctx:
    r = invocacion.ejecutar(argv, timeout=timeout, cwd=t.ruta)
```

and the rate at *«1 403,6 μs per conversion using the card — the 0,19 % of a NVENC conversion 5 s»*. **`Lock.__enter__` is not `tomar()`**: call
`tomar()` **and then to `guardia()`**, # That's what he's throwing `nvidia-smi`. The actual cost of the patch as it is written is **47 482,6 µs**:

| | µs | on the 753,5 ms of a NVENC conversion 5 s (H2 §6.3) |
|---|---:|---:|
| what H2 published | 1 403,6 | 0,19 % |
| **what the patch costs** | **47 482,6** | **6,30 %** |
| ratio | | **×35,4** |

And the mistake is not arithmetic: **contradicts one's own §6.3 of H2**, he says
*«ask for the VRAM in each conversion would be expensive; therefore the guard applies when taking the lock, once for a batch, and not for a file»*. Your patch applies it by file — and also **inside a lot that already has the lock**, because `__enter__` call `guardia()` although `tomar()` I've been out of the reentry.

### 3.3 Applied, and why is it not `with gpu.Lock(...)`

`filex/nucleo.py` win `_lock_gpu(etiqueta, argv)`, a context manager:

1. if `gpu.usa_gpu(argv)` it's fake, **it's nothing** — 0,9 μs, cost of a
   `any()` on the `argv`;
2. if that's true, take the lock with the top of the `FILEX_GPU_ESPERA`;
3. **call `guardia()` only if the process was not already locked** (`gpu.poseido()`), that's what the §6.3 of H2 prescribes and his patch fails;
4. he lets it out on a `finally`.

`GpuOcupada` becomes a `Salto` on the occasion, **not in an exception that goes up**: who asked for a conversion deserves a verdict, and “the card is occupied” is an answer.

**It's not touched `filex/gpu.py`** (I read it S6) nor `filex/cerrojo.py`: the primitive is `harness.sh` (`O_CREAT|O_EXCL`), and put the bytes range lock here would be half exclusion (pitfall 77).

### 3.4 N25 I don't dig up a mole, and that's proven, not supposed

`huella.de_motor` has exactly three components: `motor` (class and MRO), `invocacion` (the file `invocacion.py` and `contrato` (the closing of calls `verificar`). **`nucleo.py` it's none of the three**, and there's a test that leaves it written.

### 3.5 The test that fails without the arrangement

`test_la_ejecucion_esta_DENTRO_del_with_en_el_arbol` it's a tour of the **AST** of
`_un_salto` (pitfall 42: a text test does not distinguish a call from a mention) and **check before the source compiles** (pitfall 60). Against the two versions:

```
ANTES (HEAD)     compila=True  ejecutar dentro de with _lock_gpu = False
DESPUES (arbol)  compila=True  ejecutar dentro de with _lock_gpu = True
```

AND `test_la_guardia_no_se_repite_en_la_reentrada` it's the one that separates my patch from the H2: with the lock already taken out, `guardia()` **no** he calls again.

---

## 4. N22 — `.pdb` it's a container, not a two-way collision

### 4.1 The motive for F1 was CERTAIN and it was something else

`firmas-cierre.md` §8.8 let go `gm:pdb` and `calibre:pdb` outside of the vocabulary with the motive *«the common prefix measured is the file path, not a marker»*.
**Literally true**: the 32 first bytes of a PalmDB **they're the name**, and each engine fills it with the filename — the file **output** in ImageMagick and GraphicsMagick, the **input** in Calibre:

```
0000000  67 6d 5f 75 6e 6f 2e 70 64 62 00 ...   >gm_uno.pdb......<
0000048  00 ... 00 76 49 4d 47                  >............vIMG<
0000064  56 69 65 77 ...                        >View............<
```

**The common prefix census was looking at the bytes 0..31.** The real score is the **8 bytes 60..67**, that in PalmDB are `type` + `creator`.

### 4.2 Writers and their Bookmarks — MEASURED IN `filex-c13`

| command | bytes | `cab[60:68]` | external witness (**not the writer**, pitfall 71) |
|---|---:|---|---|
| `magick s.png im.pdb` | 156 | `vIMGView` | `magick identify` → `PDB 64x48` |
| `gm convert s.png gm.pdb` | 1 679 | `vIMGView` | `gm identify` → `PDB 64x48` |
| `ebook-convert s.txt c.pdb` | 147 | `TEXtREAd` | `ebook-meta` → `Title: s` |
| `ebook-convert s.txt c.pdb -f ereader` | 333 | `PNRdPPrs` | `ebook-meta` → `Title: s` |
| `ebook-convert s.txt c.pdb -f ztxt` | **0** | — | **`rc=1`**: this engine doesn't write it here |

And the test that they are different formats gives it a third: **`magick identify` on the `.pdb` of Calibre** returns `improper image header ...
error/pdb.c/ReadPDBImage/348`.

**It's not two formats, it's at least three**, and **they're not two writers, they're four**: ImageMagick writes the same `vIMGView` that GraphicsMagick, so the statement *«the GraphicsMagick»* I described a two-engineer.

### 4.3 Here YES is gaining detection — backwards `vips:mat`

The precedent `vips:mat` was a cession because I hadn't scored to win.
Here it is: 8 bytes ASCII in a fixed displacement, with documented meaning. `firma_real` I used that place to use `BOOKMOBI`/`TEXtREAd`; the only thing missing was **the table instead of the tupla**:

```python
MARCAS_PALMDB = {b"BOOKMOBI": "mobi",  b"TEXtREAd": "mobi",
                 b"vIMGView": "palm_imagen", b"PNRdPPrs": "ereader"}
```

more `("pdb", {"mobi", "palm_imagen", "ereader"})` in `EXT_A_FIRMAS`. Result:

| file | signature | **signature** | `punto1_estado` before | **after** |
|---|---|---|---|---|
| `im.pdb` | `desconocido` | **`palm_imagen`** | `sin_vocabulario` | **`evaluado`** |
| `cal_doc.pdb` | `mobi` | `mobi` | `sin_vocabulario` | **`evaluado`** |
| `cal_ereader.pdb` | `desconocido` | **`ereader`** | `sin_vocabulario` | **`evaluado`** |

**Closes 2 of the 11 `sin_vocabulario` of the container** (`gm:pdb`, `calibre:pdb`) that `firmas-cierre.md` §8.8 the other nine are still as they were:
eight are of the class “the engine wrote another format”—which is G6, no vocabulary—and `gm:shtml` it's not touched.

**And follow the value to where the USA is** (pitfall 70): `CAT_POR_FIRMA` pick the probe, so `palm_imagen → imagen` (and `magick identify` reads it really: 64 px wide) and `ereader → documento`, with other books.

**Two things that are left still and declare:** `TEXtREAd` keep returning
`mobi` even if PalmDoc is not MOBI—change it would move classifications that no one has asked to move—and `.palm` continues in `EXT_SIN_FIRMA` as *«header without constant»*: is another extension of ImageMagick and **not measured**.

### 4.4 The fixture is generated, not typed

The first hand copy of base64 of `cal_ereader.pdb` lost **6 bytes** (327 instead of 333) **without anything failing**: the file was still open and the byte marker 60 it's the pitfall 48 miniature `muestras_pdb.py` generates it with `gen_muestras_pdb.py` and **self-test** when executed.

---

## 5. Impact on probing — MEASURE, **not resonated**

Tocar `verificador.py` inside the closing `verificar()` **yes, caduca** component `contrato`, this time really:

| | before | after |
|---|---|---|
| `huella.de_contrato()` | `38626025e73df9e1` | **`9beb191c5479d72e`** |
| `sondeo.diagnostico()["caducados"]` | `{}` | **the 5 engines, `['contrato']`** |
| graph | **210 `real` · 5 `nominal`** | **57 `real` · 3 `nominal` · 155 `sin_sondear`** |

**155 edges of 215 degraded to `sin_sondear`** (153 from `real`, 2 from
`nominal`). The 60 they're not coming from `filex/sondeo/*.json`, but of evidence declared in the code (`referencia.json`, `bench/salidas-hito5/`,
`bench/invocacion-aristas.md`), and that's why the print doesn't touch them.

**I haven't resonated anything** I've never touched `filex/sondeo/*.json`, `filex/huella.py` nor `filex/sondeo.py`. The resonance is the one who coordinates.

And half that matters: **N25 nothing** (`nucleo.py` is not in any of the three components) and **N22 it's the same as it N24**, 'Cause they both touch the same closing. **The cost of marking this commission is UNO, not two.**

---

## 6. The Public API `bench/scripts/verificador.py`

The ally wrapper in `sys.modules`, so there's only one object-modulum.
**Just ring names** (`MARCAS_PALMDB`, `BITRATE_VIDEO_TOL`) and **two tables are changed inside** (`EXT_A_FIRMAS["pdb"]`, two new keys in
`CAT_POR_FIRMA`). Nothing is removed or changed from signature: 19 harnesses of `bench/` they still matter the same.

**Notice to the one who removes old harnesses:** a `.pdb` changes from `sin_vocabulario` to
`evaluado`, and a video output with `bitrate_video_bps` on the order can win a find `V10`. It's the new rule, not a regression.

---

## 7. Suite

| | |
|---|---|
| before you touch anything | **`348 passed, 6 skipped`** (236,46 s) |
| after | **`363 passed, 6 skipped, 1 failed`** (185,18 s) |

348 + 16 new = 364 = 363 + 1. `pruebas/test_bitrate_y_lock.py` add **16 tests**: **7 of N24** (including the mechanism — the probe does not publish the video bitrate — and that the normal NVENC deviation cannot go out `fallo`, with the four figures H2), **5 of N25** (one of them about the AST, which fails against `HEAD`, and another one that separates my patch from the H2 checking the guard
is not repeated in the re-entry) and **4 of N22**.

### 7.1 The only red, and it's the expected

```
FAILED pruebas/test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado
AssertionError: {'imagemagick': ['contrato'], 'ffmpeg': ['contrato'],
                 'doc_libreoffice': ['contrato'], 'doc_pandoc': ['contrato'],
                 'doc_calibre': ['contrato']} != {}
```

Is **the footprint sentinel doing his job** (§5): he says, right, that we have to resonate. `pruebas/test_sondeo.py` it's T and **don't touch**; the resonating is not mine either `contrato-familia-resvg.md` §8 declared in his day as the only one expected.

### 7.2 Two reds that appeared and are NOT mine — recorded by honesty

In an intermediate past they went out
`test_hito2.py::SondeoEnEjecucion::{test_av1_nvenc_esta_listado_y_no_funciona, test_hevc_nvenc_si_funciona}`. **The four of that kind go by themselves** (`4 passed in 1.18 s`), and in the last final, too: `gpu.capacidad` take the machine lock with
`FILEX_GPU_ESPERA_SONDA=30`, and by exhausting it returns *«the card is occupied»* without cachear. **A red one of those two tests with a neighbor on GPU is not a regression**, and it's good to know before he pursues it.

### 7.3 A file from another agent touched, and is UNA line — declared

`pruebas/test_firmas_cierre.py` (of F2) had `"mobi"` on a list **verbatim** of achievable signatures, precisely because the byte's dispatch 60 was a tupper inside the body `firma_real` and not a board that could be traveled with
`MARCAS_PALMDB` the list is derived:

```python
posibles |= set(V.MARCAS_PALMDB.values())    # y se quita "mobi" del literal
```

Without that, the test
`test_ninguna_extension_espera_una_firma_INALCANZABLE` gives
`['ereader', 'palm_imagen'] != []`. **It's exactly what that test defends** —a literal entry is an entry that stays behind alone—but the file is not mine: if F2 prefers another way, the change is in one place and commented.

---

## 8. Open items that I leave open

1. **The top side of the V10 with audio** (§2.8). He closes himself up
   `bitrate_audio_bps` in the `decidido` of `motores.FFmpeg`, that already knows the value. **4 of 12 pathological cells** depends on that.
2. **The probe doesn't publish the bitrate of any track of a container**, video and audio (§2.1). As a result, no one had written: **the point audio bitrate rule 4 only acts on loose audio files**.
   Nobody has measured it on a `.mkv` with audio.
3. **NVENC v V10, on the card.** All four cells in H2 have been used as data; they have not been produced again.
4. **The Abortion threshold `GPU_GUARD` still calibrated to another regime** (H2 §6.4: NVENC costs ~211 MiB and the abort threshold 6 000 now that the lock surrounds the encoded, that threshold **decides conversions**, not just probes, not measuring.
5. **`.palm` of ImageMagick** continues in `EXT_SIN_FIRMA` without sample (§4.3).
6. **`ebook-convert -f ztxt` gives `rc=1` and 0 bytes** in `filex-c13`. It has not been found out why; `rc` is recorded (pitfall) 72).
7. **The pathological class of §2.2 is manufactured.** A real engine that ignores the video rate would close the actual calibration.

---

## 9. Files

**Code topped:** `filex/verificador.py` · `filex/nucleo.py` ·
`pruebas/test_bitrate_y_lock.py` (my own) · **`pruebas/test_firmas_cierre.py`, a line, declared in §7.3** (of F2).

**Arnes and results** (`bench/salidas-bitrate/`, text):

| file | description |
|---|---|
| `dbg_sonda.py` | the probe that uncovers that the video bitrate does not exist |
| `calibrar_bitrate.py` · `calibracion.json` · `calibracion_2pistas.json` | the 84 cells |
| `analizar_bitrate.py` | plates of plateau and of solepe |
| `verificar_v10.py` · `v10_antes.json` · `v10_despues.json` | the entire contract on the 84 |
| `regresion_53_n4.py` · `regresion_antes.json` · `regresion_despues.json` | the 53 of the gold standard |
| `medir_lock.py` · `medicion_lock.json` · `medicion_lock_tanda1.json` | N25 |
| `muestras_pdb.py` · `gen_muestras_pdb.py` | N22 |
| `MANIFIESTO.md` | how it reproduces everything |

---

## 10. NOT APPLIED — proposed pitfalls for `CLAUDE.md`, 86 to 89

> **86. A rule that cannot be written may not be a missing rule, but a DATA that does not exist — and the probe must be probed before calibrating anything —** (`bench/bitrate-y-lock.md` §2.1). `hito2-nvenc.md` §4.3 reported that the contract compares the bitrate *«only against AUDIO tracks»* (`x["tipo"] == "audio"`), and the fact was true **I would not have produced a comparison**: nor the probe in process
> `ffprobe -show_streams` publicize the `bitrate_bps` from a track of VIDEO —4 containers 4 with `None`, and in `sondear_subproceso` it is seen in the code: the video branch does not assign that key. And it drags a second finding that no one had written: **they don't publish it for the AUDIO tracks inside a container**, so the audio bitrate rule that does exist **just act
> about loose audio files**. This is pitfall 58 in its most expensive form: the obvious arrangement would have been code for a non-existent problem. **Before calibrating a threshold over a magnitude, check that the probe publishes it — in the containers that matter to you, not in which you tested.**

> **87. When the magnitude you want to judge comes mixed with another, inequality decides which half of the rule is written — MEASURE** (same as above §2.4, §2.5). About the bitrate of CONTAINER, the legitimate and pathological classes **they're all alone** (legitimate +106,13 %, pathological from +82,13 %): there is no bilateral threshold, and the entire overlap makes it audio —**+193 293 bps** in a two-track file, with the probe returning `[None, None]`—. But the audio
> only **SUMA**, so the container is a blanket **superior** of the video and **the bottom side is healthy forever**: 0 false positives on 72 cells. **Before removing a single threshold, see if the contamination has SIGNO: half demonstrable rule is worth more than an entire rule calibrated to eye** — and the other half declared `informativo`, with the tabulated plateau (pitfall 51) in
> 60–75 % on both sides.

> **88. A "line" patch can call something that your own report declared expensive, and the ratio is not seen until the entire line is chronoted — MEASURED** (same as above §3.2). `hito2-nvenc.md` §6.5 leaves written
> `with gpu.Lock(...)` and the rate at **1 403,6 μs, the 0,19 %** of a conversion.
> Reproduced: `tomar()+soltar()` gives **1 341,1 µs** (−4,5 %, the measurement is good), but `Lock.__enter__` also call `guardia()` —`nvidia-smi`, **46,9 ms**— and the `with` whole costs **47 482,6 µs: ×35,4**. And the notice was in the same report, two sections earlier: *«ask for the VRAM in each conversion would be expensive; therefore the guard is applied once by batch and not by file»*. **The
> pitfall 58 says “reproduce the measure before fixing”; it adds: reproduce the measure of the PARCHE, not the one of the piece that the patch name** — and when a report is contracted between two sections, it wins the one that brings number.

> **89. The 53 outputs from the gold standard DO NOT EXISTEN in a new worktree, and the harness that judges returns them 52 false positives without anyone touching the code —** (same as above §1.1). This is pitfall 34 about another asset and with a worse disguise:
> the corpus da `improper image header` and it looks, but
> `bench/salidas-referencia/` **he's got only one `MANIFIESTO.md` and `referencia.json`** because the binary outputs are not versioned (§6), and `trabajos.py` he reconstructs them against his own `RAIZ` — that in a worktree is the worktree. The result is `contrato {'fallo': 53}` rules `G1`/`G2`, that is exactly the painting of having broken the verifier. **`referencia.json` already brings the ABSOLUTA route of each output**: is renamed by base name and the published verdict
> reproduces in detail. **Before you believe a red in a worktree, see if the asset you judge is versioned** — and if a harness compares against files that the repository does not save, that it says when it starts and not when it fails.
