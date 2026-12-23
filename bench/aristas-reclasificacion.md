# Reclassification of 445 conversion entries (C49)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/aristas-reclasificacion.md)

**What's the answer.** `bench/aristas-nominales.md` publishes that the **54,78 %** of the 138 501 graph edges installed **indeterminate**, and that stratum hangs the whole of the
**445** formats `bench/salidas-aristas/semi_entrada.json` marks `no_materializable`.
The suspect in the commission was that **a part of those 445 are not file formats** — generators, protocols, devices—and call them "not materializable» **inflation** the figure.

**Here it is checked, deriving it from the metadata that the motors themselves publish** and not of the names **[MEASURED]** or **[PENDING]**.

- Raw data and instruments: `bench/salidas-aristas-reclasificacion/` (with its `MANIFIESTO.md`)
- **Machine consumed: seven metadata listings, once each.** No conversion, no container, no suite, no GPU, no file of the `corpus/` read. §9.
- **Nothing has been written in `bench/salidas-aristas/`**, that is the measure output of another agent (`CLAUDE.md` §1).

---

## 0. The three figures

> ### 1. The suspicion is **SCIENCE AND PEQUEÑA**: of the 445, **16** they're not files **429** they're well-qualified. **[MEASURED]**
>
> ### 2. The **54,78 % go to the 53,88 %**: a fall **0,90 points**, not the lump correction that suspected it suggested. **[MEASURED]**
>
> ### 3. And the big find is somewhere else: **73 of the 445 the MOTIVE is false** — `ffmpeg -muxers` declares that the binary **yes, he can write them** —, and **54 of those 73 they never proved themselves**. Are **12 242 edges, the 16,13 % of the indeterminate stratum**. **[MEASURED]**

The third is the one that changes what to do, and **does not require the FATE corpus ~1 GB that
`aristas-nominales.md` §7 declares PENDING**: are formats that FFmpeg writes.

---

## 1. Before you touch anything: how you decided the census (pitfall 58)

*«Before fixing an alien measure, reproduces its measure and probes its mechanism: the fact does not imply the cause.»* The mechanism is in `bench/salidas-aristas/_semi_in.py`, function
`materializa()`, and it is **of three branches**: **[MEASURED]**

1. is in the `corpus/` by extension? → is used;
2. the token is in `viva_ff_out`? → he's trying to write it down **ffmpeg** from 4 seeds;
3. is in `viva_im_out`? → is trying with **magick** from 2 seeds;
4. otherwise → `no_materializable`, motive `"ningún motor local lo escribe"`.

**Two properties of that mechanism decide everything that follows:**

- **`viva_ff_out` and `viva_im_out` They don't come out of `-muxers` nor of `-list format`: leave the Census of LIFE** (`semi_salida.json`), that only covered the **202** destinations that ConvertX declares to FFmpeg. A format that FFmpeg knows how to mux but is not in those 202 **never enters the branch 2**, so you don't try and fall to the default motive.
- **Inputs `no_materializable` guards only `{"estado", "motivo"}`.** The living also keep `procedencia`, `bytes_entrada` and `intentos` with the `rc` of each cell. Verified about JSON: **[MEASURED]**

  ```
  claves de una entrada no_materializable: ['estado', 'motivo']
  claves de una entrada viva             : ['bytes_entrada', 'estado', 'intentos', 'procedencia']
  ```

**And the motive is literally the same string in the 445.** A `Counter` on the field da
**one key**. It's the signature of the pitfall 66 —*if a probe returns the same value for things you know different, the probe is broken*— with the aggravating that here **there's no probe**:
the field is a constant written in `return`. **[MEASURED]**

> **Method sequence, and it is the reason for this report to use metadata and not `rc`:** the precedent `C28` (`firmas-cierre.md` §4.4) resolved its reclassification **reading the `rc` of each cell** — *«the `rc` it's not a track, it's the answer»*. **That way does not exist on the side of ENTRADA**, 'Cause for the 445 nothing was executed and there is no `rc` to read. §7 compares it in detail.

### 1.1 Accurate reproduction, which is what allows to continue

| Figure | Published | Reproduced | |
|---|---:|---:|:--:|
| Formats censed | 719 | **719** | ✅ |
| `viva` / `no_materializable` / `muerta` | 218 / 445 / 56 | **218 / 445 / 56** | ✅ |
| A-Philip A edges | 138 501 | **138 501** | ✅ |
| living / dead / indeterminate / another | 40 252 / 22 235 / 75 874 / 140 | **40 252 / 22 235 / 75 874 / 140** | ✅ |

**[MEASURED]** — `log-recuento.txt`, `log-rehace.txt`.

> **`aristas.json` it's rotten with your order, and that order was forbidden this round** (pitfall 95: look at it `MANIFIESTO` before the disc). Regenerate with `_censo.py` relaunch
> **~590 probes `ffmpeg -h demuxer=…`**. It was not necessary: the A graph is a **cartesian product of declared sets**, and the five are obtained without running a motor —`ffmpeg.ts` it's a file, `im-format.txt` was already dumped, and `censo.json` publishes the Ghostscript and Gotenberg ensembles—. `rehace_aristas.py` gives **138 501 exact**. **[MEASURED]**

---

## 2. The criterion: what metadata decides, motor by motor

**FFmpeg publishes four SEPARATE lists**, and that separation is the data: **[MEASURED]**

| List | Inputs | What it means to be in it |
|---|---:|---|
| `-demuxers` | 405 names | ffmpeg **reads** that file format |
| `-muxers` | 184 names | ffmpeg **write** that file format |
| `-protocols` | 41 input | is a **transport**, not format |
| `-devices` | 5 input | is a **capture source**, not a file |

**ImageMagick publishes it in the field `Module` of `magick -list format`**, that group the coders and does not depend on what the format is called: **[MEASURED]**

```
     FILE* URL       r--   Uniform Resource Locator (file://)
      FTP* URL       r--   Uniform Resource Locator (ftp://)
     HTTP* URL       r--   Uniform Resource Locator (http://)
    HTTPS* URL       r--   Uniform Resource Locator (https://)
       XC* XC        r--   Constant image uniform color
   CANVAS* XC        r--   Constant image uniform color
 GRADIENT* GRADIENT  r--   Gradual linear passing from one shade to another
```

The first four share **`Module = URL`** and the description says *«Uniform Resource Locator»*: **the engine states that they are locators, not formats.** `XC` and `GRADIENT` serve two names each, which confirms that the correct grouper is the module and not the name.

**Probe control (pitfall 66), and it's from a line.** My beggar has to reproduce the census, and two tokens I know different can't go the same: **[MEASURED]**

```
control sonda IM: reproducidas 246, censo 246, difieren NINGUNA
control positivo: png={'modulo':'PNG','modo':'rw-',...'Portable Network Graphics (libpng 1.6.58)'}
                   xc={'modulo':'XC', 'modo':'r--',...'Constant image uniform color'}
```

### 2.1 What the metadata does not decide, and why it is said

The `*` of ImageMagick listing **no pseudo-form**: is `blob_support` (`ListMagickInfo`), and they take him `AAI*` and `PNG` same as `XC*`. **The mode `r--` neither does it separate**: shared by `XC` (generator) and generator `ARW` (a perfectly real camera file).
**There is no flag of "this is not a file»**; what is there is the module and the description, which are metadata published by the engine but not a flag. **That's why every member of the moved classes is published in whole §3 with its raw row: the assertion is verifiable one to one, not an argument of authority.**

---

## 3. The classification of the 445 — [MEASURED]

Nine classes, with the metadata that each decides **445**.

| Class | n | ¿departs from the population? | Metadato decides | Examples |
|---|---:|:--:|---|---|
| `ff_solo_demuxer` | **174** | no | in `-demuxers`, **no** in `-muxers` | `3dostr`, `4xm`, `ape`, `concat`, `sdp` |
| `ff_extension_de_demuxer` | **98** | no | is not the name of demuxer/muxer and **no** is in `censo.muertos_in` → by complement is in the "Common extensions" of some demuxer | `302`, `722`, `mka`, `s3m`, `thd` |
| `ff_declarado_muxer` | **73** | no | **is in `-muxers`** → the reason for the census is **false** | `dts`, `dnxhd`, `hls`, `rawvideo`, `webvtt` |
| `im_formato_real_solo_lectura` | **65** | no | `-list format` mode `r--`, real decoder module | `arw`, `cr3`, `heic`, `ttf`, `xcf` |
| `ff_desconocido_por_el_binario` | **12** | no | in `censo.json` `ffmpeg.muertos_in`: none of the four lists recognizes it | `alsa`, `pulse`, `x11grab`, `video4linux2` |
| **`no_aplica_generador`** | **10** | **YES** | `-list format`: synthesizer module, mode `r--` | `xc`, `gradient`, `plasma`, `caption` |
| `im_pseudo_operador` | **7** | no | pseudo-formet that **yes, it consumes** a file or an image | `msl`, `pango`, `text`, `tile` |
| **`no_aplica_protocolo`** | **4** | **YES** | `-list format`: **`Module = URL`** | `file`, `ftp`, `http`, `https` |
| **`no_aplica_dispositivo`** | **2** | **YES** | `ffmpeg -devices`, and **no** it's demuxer | `lavfi`, `openal` |

### 3.1 The three classes that move, published ENTERAS

Are 16 claims, and each one goes with its crude row of engine. **[MEASURED]**

**`no_aplica_dispositivo` (2)** — `crudo/ff-devices.txt`, and none appear in `-demuxers`:

```
 D  lavfi           Libavfilter virtual input device
 D  openal          OpenAL audio capture device
```

**`no_aplica_protocolo` (4)** — `crudo/im-format.txt`, `Module = URL`:

| Token | Module | Mode | Description |
|---|---|---|---|
| `file` | `URL` | `r--` | Uniform Resource Locator (file://) |
| `ftp` | `URL` | `r--` | Uniform Resource Locator (ftp://) |
| `http` | `URL` | `r--` | Uniform Resource Locator (http://www://) |
| `https` | `URL` | `r--` | Uniform Resource Locator (https://) |

**`no_aplica_generador` (10)** — the engine describes the image **synthesize or capture**:

| Token | Module | Mode | Description |
|---|---|---|---|
| `xc` | `XC` | `r--` | Constant image uniform color |
| `canvas` | `XC` | `r--` | Constant image uniform color |
| `gradient` | `GRADIENT` | `r--` | Gradual linear passing from one shade to another |
| `radial-gradient` | `GRADIENT` | `r--` | Gradual radial passing from one shade to another |
| `plasma` | `PLASMA` | `r--` | Fractal image |
| `fractal` | `PLASMA` | `r--` | Fractal image |
| `pattern` | `PATTERN` | `r--` | Predefined pattern |
| `caption` | `CAPTION` | `r--` | Caption |
| `label` | `LABEL` | `r--` | Image label |
| `screenshot` | `SCREENSHO` | `r--` | Screen shot |

### 3.2 The seven that do not move, and why — the uncomfortable part

*«Each reclassification is a verifiable statement: if you can't hold it, leave it in your class and say it.»* Seven Pseudo-forms of ImageMagick **they stay where they were**, although the suspicion of the commission appointed four of them: **[MEASURED]**

| Token | Module / Mode | Why don't you move |
|---|---|---|
| `msl` | `MSL` `r--` | *Magick Scripting Language*: read a **XML file script**. It's a file |
| `pango` | `PANGO` `r--` | reads **pango**, that can come from file |
| `text` | `TXT` `r--` | renders a **text file** as image |
| `tile` | `TILE` `r--` | here **other image** as texture |
| `stegano` | `STEGANO` `r--` | here **other image** as carrier |
| `clip` | `CLIP` `rw+` | mode `rw+`: **ImageMagick declares that he writes it** |
| `mask` | `MASK` `rw+` | same as above |

`clip` and `mask` they're the clearest case: **are declared to be written by the engine itself**, so if anything is, it's class `ff_declarado_muxer` of §4 in ImageMagick version — a false motive, not a non-form.

---

## 4. The Big Find: 73 false motives, 54 without trying

The motive of the 445 says *«no local engine writes it»*. **For 73 of them, `ffmpeg -muxers` it says otherwise.** And the mechanism of §1 explains why the census did not see it:
**[MEASURED]** (`log-gate.txt`)

| Of the 73 that FFmpeg declares to be… | n | What happened |
|---|---:|---|
| tried to write them and failed | **5** | the reason is inaccurate but the conclusion remains |
| proved as **target** and they went dead | **14** | they didn't get in `viva_ff_out`, so the branch 2 **not executed** |
| **never proved as a destination** | **54** | the output census only covered the 202 destinations of ConvertX |

The 54, integers:

```
aea, alaw, alp, argo_asf, cavsvideo, codec2, codec2raw, dash, daud, dirac, f32be, f32le,
f64be, f64le, ffmetadata, film_cpk, filmstrip, g723_1, g726, g726le, h264, hls, ilbc,
image2, jacosub, kvag, mcc, microdvd, mpjpeg, mulaw, rawvideo, rtp, rtsp, s16be, s16le,
s24be, s24le, s32be, s32le, s8, sap, smjpeg, truehd, u16be, u16le, u24be, u24le, u32be,
u32le, u8, vc1test, vidc, webvtt, wsaud
```

**Are 10 908 edges of the A grafo.** And many are trivial to write: `rawvideo`, `s16le`,
`u8`, `image2`, `webvtt` are formats that FFmpeg produces every day.

### 4.1 And the repository had already refuted four of them, without knowing

`firmas-cierre.md` §4.4 (`C28`) wrote **six formats** with a better invocation,
**2 of 2 each one**. Crossing that list with the 445: **[MEASURED]**

| Format | State in `semi_entrada.json` | Class | ¿he wrote it C28? |
|---|---|---|:--:|
| `dnxhd` | `no_materializable` — *«no local engine writes it»* | `ff_declarado_muxer` | **yes (2/2)**, with `-s 1920x1080 -b:v 36M -pix_fmt yuv422p` |
| `dts` | `no_materializable` — same as above | `ff_declarado_muxer` | **yes (2/2)**, with `-strict -2` |
| `mlp` | `no_materializable` — same as above | `ff_declarado_muxer` | **yes (2/2)**, with `-strict -2 -ar 48000` |
| `thd` | `no_materializable` — same as above | `ff_extension_de_demuxer` | **yes (2/2)**, with `-strict -2 -ar 48000` |
| `h261` | `viva` | — | yes |
| `h263` | `viva` | — | yes |

> **Four formats carry in the undetermined stratum with the motif "no local engine writes it" while another report of the same repository had them written.** None of the two reports could see it: `C28` look at the side of LIFE and `aristas-nominales.md` the one of the INTRADA, and **the entry census does not consult the output more than through
> `viva_ff_out`, that was calculated before**. This is pitfall 106 —*search where the repository already declared its exception*— and this time the exception was in a brotherly report.

---

## 5. The corrected number, with its derivation

**What's with her.** A ridge `xc → png` is not a mole that is missing for measuring: it is an edge that **does not exist**, because its origin is not a file **population**, not only the numerator — if only the numerator was subtracted, it would be asserting that the conversion exists and is viable, which is the opposite of the measured.

A wreath is withdrawn **only if ALL their engines declare it from an origin that is not a file for that engine** (FFmpeg+ImageMagick mixed edges survive if any of them hold it).

| | Before | After | |
|---|---:|---:|---|
| **Population** | 138 501 | **135 535** | −2 966 retreated edges |
| Vivas (sampling sea)) | 40 252 (29,06 %) | 40 252 (**29,70 %**) | none are lost |
| Refuted by execution | 22 235 (16,05 %) | 22 113 (**16,32 %**) | −122 |
| **Indeterminate** | **75 874 (54,78 %)** | **73 030 (53,88 %)** | **−2 844** |
| Ghostscript / Gotenberg | 140 (0,10 %) | 140 (0,10 %) | — |

**[MEASURED]** — `recuento.py`, `log-recuento.txt`.

> ### The 54,78 % go to the **53,88 %**. Suspect is true and worth **0,90 points**.

The 2 966 they are distributed like this, and the breakdown matters because it shows that the correction is small **by arithmetic, not by chance**: each token retired multiplies by the live outputs of its engine, and only withdraw 16 tokens of 445.

| Class withdrawn | Tokens | Indetermined edges | Total retreats |
|---|---:|---:|---:|
| `no_aplica_generador` | 10 | 1 790 | |
| `no_aplica_protocolo` | 4 | 716 | |
| `no_aplica_dispositivo` | 2 | 338 | |
| **amount** | **16** | **2 844** | **2 966** (2 844 indeterminate + 122 that were already reflux) |

### 5.1 Where the real weight is—and it's not where I looked at the suspicion

| Class of origin | Indetermined edges | % of the stratum |
|---|---:|---:|
| `ff_solo_demuxer` | 29 406 | **38,76 %** |
| `ff_extension_de_demuxer` | 16 470 | **21,71 %** |
| **`ff_declarado_muxer`** | **12 242** | **16,13 %** |
| `im_formato_real_solo_lectura` | 11 451 | 15,09 % |
| `ff_desconocido_por_el_binario` | 2 028 | 2,67 % |
| `no_aplica_generador` | 1 790 | 2,36 % |
| `im_pseudo_operador` | 1 253 | 1,65 % |
| `no_aplica_protocolo` | 716 | 0,94 % |
| `no_aplica_dispositivo` | 338 | 0,45 % |
| mixed (two motors)) | 180 | 0,24 % |

**The three classes `no_aplica` they're together 3,75 % of the stratum. `ff_declarado_muxer` alone is the 16,13 %, and closes with FFmpeg invocations, not with a corpus downloaded.**

---

## 6. What I refine, including the order list

The commission gave a list “height looking at names” and expressly asked not to give it for good.
**Hired with metadata, correct 15 of 26 — the 57,7 %.** **[MEASURED]**

| Token proposed | Verdict | Why |
|---|---|---|
| `xc`, `gradient`, `radial-gradient`, `plasma`, `canvas`, `label`, `caption`, `pattern`, `screenshot` | **achitta** (9) | synthesizer modules, mode `r--` |
| `file`, `ftp`, `http`, `https` | **achitta** (4) | `Module = URL` |
| `lavfi`, `openal` | **achitta** (2) | `ffmpeg -devices` |
| `text`, `tile`, `stegano`, `msl` | **fails** (4) | they're pseudo-forms, but **consume a file or image**: §3.2 |
| `concat`, `sdp` | **fails** (2) | are **demuxers reais**; the file `concat` is a text list and that of `sdp` a session description |
| `hls`, `dash`, `rtsp`, `rtp`, `mpjpeg` | **fails** (5) | are **muxers**: they're in the papers 54 of §4 |
| — | **he eslayers** (1) | **`fractal`**, which is the same module `PLASMA` that `plasma` |

**The two refutations that matter:**

1. **On the side of FFmpeg the suspicion fails 7 of 9.** `hls`, `dash`, `rtp`, `rtsp` and `mpjpeg` appear to be protocols by the name and are file formats that FFmpeg **write** — a
   `.m3u8` and a `.mpd` they're files, and `rtp`/`hls` they appear **at once** in `-protocols` and in
   `-muxers`: **being on the list of protocols does not prevent being a format**, that is just the nuance that the criterion of names cannot have.
2. **I also refine a part of my own first cross.** My initial probe declared **110 tokens «unknown by the binary»** 'Cause I just looked at the **names** of
   `-demuxers`/`-muxers`; the census also counted the **«Common extensions»** of each demuxer. Crusader against `censo.json`, **98 of the 110 yes, they were known** and only **12** they really are 110 would have been a better-looking regression.

---

## 7. Against the precedent `C28`, as requested by the commission

`firmas-cierre.md` §4.4 made this same reclassification on his 56 targets.
**The two criteria do not crash: they measure different axes, and neither of them is in the axis of the other.** **[MEASURED]**

| | `C28` (`firmas-cierre.md` §4.4) | `C49` (this report) |
|---|---|---|
| Axis | semi-edge **output** (56 targets) | semi-edge **input** (445 origin) |
| Evidence | **the `rc` of each cell** | **the engine metadata listings** |
| Class «not a format» | *«metadata, non-format»*, **8 of 56 (14,3 %)** | `no_aplica_*`, **16 of 445 (3,6 %)** |
| Main remedy | a better invocation: **21 of 56** | a better invocation: **73 of 445** |

**They match what matters and that's why I trust:** both find a class “this is not a destination/conversion source”, both conclude that **the FATE corpus ~1 GB is not the main remedy**, and both of them point to *«a correct invocation»* like the cheap way.

**And where they don't match, the cause is identified:** `C28` he could use the `rc` because his census
**executed** the 56 cells and kept the code **he didn't execute anything** in the 445 and kept a constant (§1). **It's not like I prefer the metadata to the `rc`: it's that in this axis the `rc` does not exist.** The settlement §8 is, precisely, making it exist.

---

## 8. Where the settlement lives

**Yes: the census must issue a fourth state.** The project already uses `no_aplica` at the point 1 of the contract with exactly this semantics —*property cannot be evaluated because the object does not have it*— and `CLAUDE.md` §5 he says that **coverage goes in four states and not in a boolean**. Here the undercover boolean is "materializable yes/no».

**Correct file: `bench/salidas-aristas/_semi_in.py`.** Two changes, both of you in
`materializa()` and in the `res[...]` of `__main__`. **I have not written them: the file is the measured output of another agent and this branch does not touch `filex/` nor `pruebas/`.**

**((a) A fourth state `no_aplica`, decided BEFORE I try to materialize.** A table derived from the lists — not a handlist — with the 16 tokens of §3.1:

```python
# FFmpeg: in `-devices` and not in `-demuxers`  ->  capture source, no file
# ImageMagick: Module == "URL" - PHP locator, no file
# ImageMagick: synthesizer module, mode r-- - plan generator, file
if es_no_aplica(motor, a):
    res["%s|%s" % (motor, a)] = {"estado": "no_aplica",
                                 "motivo": evidencia_del_listado(motor, a)}
    continue
```

And in `_agrega.py`, the edges whose origin is `no_aplica` **for all your engines** they leave the population instead of counting as undetermined — it is the block that `recuento.py` already implements and reproduces the figures §5.

**((b) The reason for the continued.** It is the cheapest arrangement and the one that would have saved the most: today the 445 share a string that stops **73 of them is false**. Just register **what was attempted**, even if nothing was tried:

```python
return None, {"corpus": False,
              "ffmpeg_intentado": a in viva_ff_out,
              "ffmpeg_declara_muxer": a in mux_nombres,   # <- lo que faltaba
              "magick_intentado": a in viva_im_out,
              "magick_modo": im_modo.get(a),
              "intentos": det}                            # con su `rc`, como las vivas
```

With that field, the 54 of §4 would have been seen **the day of the census** and without running anything: JSON himself would have said *«FFmpeg declares to die and not tried»*. **It's the lesson of `C28` —registers the `rc` of each cell—extended to the case in which there was no cell: it also records that there was NO cell, and why.**

**(c) `aristas-nominales.md` §7 ask for a nuance, not a correction.** Your PENDING says to close the stratum *«demands a corpus of these 445 formats... manufacturing them is not possible with local engines — by definition, they are the ones that no local engine writes»*. **The definition is not fulfilled 73 of the 445**, so the PENDING is right for ~372 and false for 73.

---

## 9. Machine consumed, and what remains

**Consumption: seven metadata listings, once each** —`magick -list format`,
`magick -list delegate`, `ffmpeg -hide_banner` with `-protocols`, `-devices`, `-demuxers`,
`-muxers`, `-formats`—, all instant and read only. **Zero conversions, zero containers, zero suite, zero GPU, zero readings `corpus/`.** The rest are JSON readings and text already on disk. `git lfs checkout` **it was not necessary and not executed**: no instrument of this report opens a file of the corpus. **[MEASURED]**

**And that's not said, it checks, because the worktree gives control for free:**
`corpus/imagen/tipico.png` weighing **130 B** —is a non-downloading LFS pointer (pitfall) 34)— during the entire report. If any instrument had read the corpus, it would have failed loudly; the four controls §1.1 they come out exactly with the corpus in pointers, which is the positive test that none touches it. *(And it's the reverse of the pitfall 107: there
`os.path.exists` on a pointer `True` and let him in `ffmpeg`; here what is checked is the **size**, that is what the pitfall prescribes.)*

**PENDING, by order of what returns:**

1. **Write the 54 of §4.1 with FFmpeg** and materialize them **10 908 edges** (14,4 % of the stratum) with **seconds and seconds of invocations 0 network bytes**. Four are already written by `C28`: `dnxhd`, `dts`, `mlp`, `thd`.
2. **The 10 devices from another platform.** Of the 12 `ff_desconocido_por_el_binario`, ten are Linux captures —`alsa`, `oss`, `pulse`, `jack`, `sndio`, `fbdev`, `kmsgrab`,
   `x11grab`, `video4linux2`, `iec61883`—. **I didn't move them, because to say it by name is exactly the mistake this report came to correct** and this build of Windows does not declare them on any list. It is confirmed with **an order** in the round you can use containers: `docker exec filex-convertx ffmpeg -hide_banner -devices`. If they appear, they are
   `no_aplica_dispositivo` and the 53,88 % other **~2 028 edges**, up to ~**53,4 %**.
3. **`clip` and `mask`** (§3.2) are declared `rw+` by ImageMagick: check if the output census tested them, like the 73 of FFmpeg.
4. **The 98 `ff_extension_de_demuxer`** they're classified here **by complement** against
   `censo.muertos_in`, not by direct reading: direct reading requires ~590 probes
   `ffmpeg -h demuxer=…`. The complement is accurate given `censo.json`, but **does not publish what demuxer is extension each**, that's what I'd say if they're materializable.

---

### 9.1 `ci/integridad.py`: 8 of 9, and the red that remains is on demand

**When it's over, `python ci/integridad.py` gives 8 green and UNA red:** **[MEASURED]**

```
MAL  informes-registrados   103 informes, todos citados
      aristas-reclasificacion.md
FALLA: informes-registrados
```

**It's right and I can't fix it.** The check requires that any report `bench/` is quoted in the table §1 of `ESTADO-Y-REPARTO.md`, and **the order expressly prohibits me from editing that file**. The two instructions clash, and the honest resolution is
**do not touch the forbidden file and declare the red**, not to queue an edition to put green a verifier. **The row that closes it is written verbatim in §10.1: paste it on
`ESTADO-Y-REPARTO.md` §1 put the check in green and it's all right.** The other eight —`citas` (57 living, 0 dead), `manifiestos`, `binarios`, `trampas`, `secretos`,
`inventario`, `un-emoji-por-fila`, `en-curso`— pass.

*(And it goes with its control: before beginning, on the clean tree, the nine passed. The red introduces it the new report and only it.)*

---

## 10. Proposed text for documents that I should not edit

### 10.1 For `ESTADO-Y-REPARTO.md` §1

> | 04/09 | **`bench/aristas-reclasificacion.md`** (worker9, `cpu/aristas-reclasificacion`) | **`C49` closed: the suspicion is CERTAIN and it is worth 0,90 points — the 54,78 % go to the 53,88 %.** Of the 445 `no_materializable`, **16 are not files** (10 ImageMagick generators, 4 of `Module=URL`, 2 FFmpeg devices) and leave the population: 138 501 → **135 535** edges, undetermined 75 874 → **73 030**. The others **429 they're well-qualified**. **The big finding is in the MOTIVE, not in the state:** for **73 of the 445** `ffmpeg -muxers` declares that the binary **yes, he writes them** —**12 242 edges, the 16,13 % of the stratum**— and **54 they never proved themselves**, because the output census only covered the 202 destinations of ConvertX. **Four of them —`dnxhd`, `dts`, `mlp`, `thd`— I've already written them `C28` 2/2**, in a brother report that neither of us could cross. Refut 11 of the 26 conjectures of the order (`hls`, `dash`, `rtp`, `rtsp`, `mpjpeg` are **muxers**, non- protocols) **and one's own**: the first cross 110 «unknown” and are **12**. Reproduces 138 501 / 40 252 / 22 235 / 75 874 / 140 exact before touching anything. **Consumption: seven metadata listings.** Pitfall **122** |

### 10.2 For `CLAUDE.md` §4 — new pitfall, to the end

> 122. **A field of motive that is a CONSTANT `return` is not a measure, and survives because no one compares its value between cases — 04/09** (`bench/aristas-reclasificacion.md`). The **445** inputs `no_materializable` of `bench/salidas-aristas/semi_entrada.json` share **one single string**: *«non-materializable (no local engine writes it)»*. **For 73 of them is false**, and dismiss the engine itself: `ffmpeg -muxers` declares them to be —`rawvideo`, `s16le`, `image2`, `webvtt`, `hls`—. The cause is not a probationary failure but rather **there was no probe**: `materializa()` just try FFmpeg if the token is in `viva_ff_out`, which comes out of the census **output** and only covered the 202 destinations that ConvertX declares, so **54 of the 73 never proved** and they fell to the default motive 66 without probe to break —*the same value for things you know differently*— and the **25** a level higher: *«could not»* and *«not tried»* writes the same. **The price of not seeing is measured in the repository: `firmas-cierre.md` §4.4 there was a SCRIME `dnxhd`, `dts`, `mlp` and `thd` 2 of 2** while they were still marked “no local engine writes them,” and neither of the two reports could cross it because one looks at the output and the other the entrance. **And the remedy of `C28` —«the `rc` is not a track, it is the answer”—It is NOT applicable here: non-materializable entries keep `{estado, motivo}` and the living keep `intentos` with its `rc`, so on the axis of entry `rc` does not exist.** The rule that remains: **a negative state records what was attempted, and when nothing was tried, it records that and reason** —sufficient `{"ffmpeg_declara_muxer": True, "ffmpeg_intentado": False}` so that the failure will be seen on the day of the census and without running anything. Corolary on the other side, and it is a self-refutation: **sorting by the NAME fails 7 of 9** in FFmpeg (`hls`, `dash`, `rtp`, `rtsp` and `mpjpeg` they look like protocols and they're **muxers**; `rtp` and `hls` are **at once** in `-protocols` and in `-muxers`), so **being on the list of protocols does not prevent being a format**, and the separate list only decides when token **no** it's also in `-demuxers`.
