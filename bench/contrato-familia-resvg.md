# The resvg format family, V8 requirements and G6

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/contrato-familia-resvg.md)

**Agent V · branch `integracion-r2` · 28/08/2026**
**Task:** C19, C21, C27 and C29 of `ESTADO-Y-REPARTO.md` §3.C.
**Fridges tocquered:** `filex/verificador.py`, `pruebas/test_contrato_v.py` (new).
**Raw data:** `bench/salidas-contrato-v/` (all text, with `MANIFIESTO.md`).
**Machine:** Windows 10, 12 cores, Python 3.11.9, FFmpeg N-121159, ImageMagick 7.1.2-21 Q16-HDRI, Ghostscript 10.07, container `filex-convertx`. Without GPU.
**Suite:** `231 passed, 6 skipped, 1 failed` → **`250 passed, 6 skipped, 1 failed`**, with the same only red expected (`test_sondeo.py::SelladoDelDisco`, of Agent T).

---

## 0. What comes out of here, in six lines

1. **C19 CLOSED.** Fifth member of the family of `resvg` is manufactured, it is shown that it passed the five points of the contract and the fifteen rules of fidelity, and it closes the new rule **A7** with **28,48 dB margin** on the side of false positive and **88,44 dB** for the false negative (§2).
2. **AND A7 has a blind spot:** below **48 kb/s, Opus collapses the stereo to monkey** and return the silenced channel
   **audible**; A7 don't shoot 32 kb/s fault **1,03 dB** (§2.5).
3. **C21 CLOSED, AND WITH THE REFUTED CLOT AS requested.** The two classes are all alone **15,66 dB**: there is no PSNR floor that separates them. The best compromise measured is **10 dB** — and get him up 12, 15 or 18 **catches exactly the same 12 cells** and add **3 false positives** (§3).
4. **C27: It's not possible to be G6 to `fallo`, and here's the list.** Four false positives reproduced (`vda → icb/vst/tga/vid`) and, **seven engines**, only ImageMagick produces the fault that G6 catch: **32 of 32 in `magick`, 0 of 41 in the other six** (§4).
5. **C29 uncovered a DEFECT, not a decision.** `EXT_FAMILIA` built **without
   `.split()`**: contained them *characters* the family level was
   **dead code** — `punto1_estado` he didn't return `familia` not once in the 53 and the 54 the wide set. Fixed. And with the question already questionable, the answer is **no**: move **3 of 53 (5,7 %)** and it's just the three of the probe
   `_datos` verify **best** that the signature (§5).
6. **And there is a refutation of the own order: my change does not decode the footprint.** The warning said that the component would expire `contrato`. **MEASURED: not deciduous** (`6af6b556299b` before and after), and that uncovers a pitfall gap 32 (§6).

**False positives on 53 of the gold standard, demonstrated with the entire batch before and after** (§7). `bench/salidas-referencia/referencia.json` he read and he didn't touch.

---

## 1. Method and confinement

- The 53 gold standard outputs **they're not versioned** (`MANIFIESTO.md`: 195,4 MB removed). They live in the main tree; the *worktree* the ones reached by **five directory unions** (`New-Item -ItemType Junction`) on
  `bench/salidas-referencia/{audio,datos,imagen,pdf,video}`, that are in
  `.gitignore`. They read; they are not written.
- **Pitfall 34 paid before you believe any red:** the *worktree* I was in the house
  `corpus/` as LFS pointers (`tipico.png` = 130 B). `git lfs checkout` restored 266 MB of the local warehouse, no network, and left `tipico.png` in **42 855 B**.
- Everything runs in disposable directories under `%TEMP%`, listings before and after (R21). No batch left undeclared file.
- **Containers with `docker ps -a`** (pitfall 37) before and after:
  6 before, 6 after, **orphans**. None were created: only `docker exec` on `filex-convertx`, with the top **inside** (`timeout -k 5 60`).
- Mid-size **n≥9** for costs; verdicts are deterministic and are published as an account, not as median.

---

## 2. C19 — the fifth member of the family of `resvg`

### 2.1 The case, and the test that no one sees it today — MEASURE

`bench/contrato-quinto-punto.md` §5 he left it written and here it reproduces before touching anything (`bench/salidas-contrato-v/c19_antes.json`, generated against the verifier `HEAD`, not against the one in the work tree):

| Output | Contract | Fidelity | Rules assessed | Who catches him |
|---|---|---|---|---|
| `bueno.mp3` (control) | `ok_parcial` | `ok` | V5 | — correct |
| **`malo.mp3`** | `ok_parcial` | **`ok`** | V5 | **NADIE** |
| **`malo.opus`** | `ok_parcial` | **`ok`** | V5 | **NADIE** |
| **`malo.m4a`** | `ok_parcial` | **`ok`** | V5 | **NADIE** |
| `malo.flac` | `ok_parcial` | `fallo` | A4, V5 | **A4** |
| `bueno.flac` (control) | `ok_parcial` | `ok` | A4, V5 | — correct |
| `atenuado20.mp3` | `ok_parcial` | `ok` | V5 | NADIE |
| `atenuado6.mp3` | `ok_parcial` | `ok` | V5 | NADIE |
| `mono2estereo.mp3` (control) | `ok_parcial` | `ok` | V5 | — correct |

The entrance is a stereo WAV 8,000 s a 44 100 Hz with **two different tones**, 440 Hz on the left and 880 Hz in law, with two channels equal the case
**there would be no**: losing one would not notice
`-af "pan=stereo|c0=c0|c1=0*c0"`, that's what a `pan` miswritten.

**Why the five points pass, point by point:**

1. **firm**: MP3/Valid Opus/M4A, correct signature for extension → `evaluado`.
2. **flows**: 1 audio track at the entrance, 1 at the output.
3. **properties declared against measures**: **2 channels, 44 100 Hz, 8,000 s** — the header declares exactly what is there, because the right channel *exists*:
   it's full of zeros 3 read the truth and the truth is correct.
4. **order compared with the obtained**: nothing was asked to surrender.
5. **write**: nothing out of the declared.

And the fifteen rules of fidelity, either: **A4/A5 withdrawn on their first line** because fate has loss and **there are no PCMs to compare**. It's the exact phrase P3: *«coverage depends on the DESTINO, not the fault»* — the same mistake for FLAC does catch him A4, and here it is reproduced in the row `malo.flac`.

### 2.2 Where the rule lives: fidelity, no contract — DECIDED WITH NUMBER

The formulation of `contrato-quinto-punto.md` §4.4 decide alone: *the contract catches the loss when the lost content is **declared in metadata**; needs fidelity when the content only exists as **pixels or samples**.* The energy of a channel **it's not in any headboard** of MP3, Opus and AAC: only exists as samples, and to read it you have to decode.

The two numbers that close it:

| | Coste (median n=9) |
|---|---:|
| Five-point contract on an audio output | **~0,37 ms** (figure `verificador-fidelidad.md` §3.1) |
| `ffmpeg -af astats` on a stereo WAV 8 s | **69,85 ms** |
| `ffmpeg -af astats` on the MP3 of 8 s | **54,34 ms** |
| `ffmpeg -af astats` about audio `tipico.mp4` | **73,40 ms** |
| **A7 complete (two probes: input and output)** | **≈ 110–147 ms** |

Put it in the contract would multiply it by **300–400**. It's the same order of magnitude that led to I9 in fidelity to (×75–5 700) and A4/A5, that they already use `ffmpeg`.
And on the side of the regime: **there is no option in process** — reading energy by channel in process would require a decoder MP3/AAC/Opus, which is exactly what this verifier of 5 241 standard library lines don't have or want to have. The rule of the two regimes (*headers in process; from ~0,1 Mpx, the outer probe*) here does not apply: there is no header to read.

**A7 lives in fidelity, group C.** It is declared with `measure_overall=none` and only the two measures you use (`Peak_level+RMS_level`), that's what cheapens her.

### 2.3 The two thresholds: 136 legitimate cells, zero eye-catching — MEASURED

The rule is **«a channel that was carrying a signal comes MUDO»**, not «a low channel X dB».
The difference decided the measure, and explained in §2.4.

```
A7 fallo  ⇔  RMS_entrada(canal i) > −60 dBFS   Y   RMS_salida(canal i) ≤ −80 dBFS
```

Three tandas, with the VARIADA entrance on purpose (the third bias of `CLAUDE.md` §3, the one of the): 17 gold standard audio outputs, 28 deliberately brutal recodifications of four sources, and 45 cells with stereo sources of
**unequal channels**, which is where the whole stereo can move the energy of one channel and not the other.

| Class | Cells (channel × output) | Worse output level of an audible channel |
|---|---:|---:|
| **Legitimate** (gold + aggressive + uneven pattern) | **132** | **−51,52 dBFS** (`desigual30dB` + `mp3 8k`, channel 2) |
| **Failure C19** | **4** | −271,31 / −168,44 / −inf / −inf dBFS |

**Margins:**

- To the threshold of silence (−80 dBFS): **28,48 dB** above the worst legitimate and
  **88,44 dB** below the best of the four faults.
- The threshold *audible* (−60 dBFS) is not decorative. **A −100 dBFS appears a real false positive**: `mp3 -q:a 9` converts a channel **−91,57 dBFS** in
  **−inf**, and it is legitimate — a lost codec throwing something unheard of −60 let go **31,57 dB** against that case.

On the gold standard, the 17 audio outputs give a **maximum fall 0,26 dB** no risk ace.

### 2.4 REFUTED: the second step A7 (asymmetrical fall) is impossible —

The first batch left a temptation: besides silence, warn when a channel falls far more than the other. `atenuado20.mp3` (channel right −20 (dB) da **20,00 dB asymmetry** and today no one sees it **a** action against the right (`lowpass=500`, 8,23 (dB) the threshold seemed to fit in the middle.

**With the varied entrance, it falls.** Opus at low rate **the stereo to monkey collapses**, and that is a perfectly legitimate conversion:

| Source | Codecid | RMS incoming | RMS output | Asymmetry |
|---|---|---|---|---:|
| `desigual12dB` | opus 8k | −21,07 / −33,07 | −27,12 / −27,12 | **12,00 dB** |
| `desigual30dB` | opus 8k | −21,07 / −51,08 | −27,80 / −27,80 | **30,01 dB** |
| `derecho_-70dB` | opus 8k | −21,07 / −91,57 | −27,42 / −27,42 | **70,50 dB** |

The loose channel **increases 64 dB**. Any asymmetry threshold below 70,50 dB marks as a suspect a good conversion, and above all it no longer catches 20,00 dB of the channel attenuated. **There's no room.**

**Consequences published:** a channel **mitigated but not mute** is not distinguishable from a low-rate Opus, and A7 he's not trying. `atenuado20.mp3` and `atenuado6.mp3` they're still not catching anyone, and that's measured, not ignored.

*(And it reinforces the step that does exist: the criterion had to be the SILENCE, not the fall. The measure chose it for me.)*

### 2.5 The blind spot A7, probe in execution — MEASURED

Yes Opus a 8 kb/s makes audible a channel −91 dBFS, what does it do to a channel
*exactly* silenced? It does not deduce: it is probed (nine cells, the same right channel silenced towards Opus at nine rates).

| Rate | RMS output | A7 shoot? |
|---|---|---|
| 6k | −27,43 / −27,43 | **NO — Blind Spot** |
| 8k | −27,47 / −27,47 | **NO** |
| 12k | −27,13 / −27,13 | **NO** |
| 16k | −27,18 / −27,18 | **NO** |
| 24k | −21,52 / −47,28 | **NO** |
| 32k | −21,07 / **−78,97** | **NO — 1,03 dB** |
| 48k | −21,09 / −168,26 | yes |
| 64k | −21,06 / −168,29 | yes |
| 96k | −21,07 / −168,44 | yes |

**Below 48 kb/s, Opus fills the silent channel with one copy of the other and A7 he can't see it.** It is not a rule defect: the output file **he's no longer got the mute channel**, at that rate Opus is inventing the channel, not keeping it.

**And the case of 32 kb/s is the reason not to touch the threshold.** Verdict by **1,03 dB**.
Lower the silence −70 dBFS would catch him and leave the legitimate margin in 18,48 dB instead of 28,48. **A threshold moved to catch a cell that fails 1 dB is a threshold adjusted to that cell**, that is just what this project calls putting a floor to eye −80 and the blind spot is published.

### 2.6 The result, and what doesn't change

`bench/salidas-contrato-v/c19_despues.json`:

| Output | Contract | Fidelity before | Fidelity **after** |
|---|---|---|---|
| `bueno.mp3` | `ok_parcial` | `ok` | `ok` (A7 deck) |
| **`malo.mp3`** | `ok_parcial` | `ok` | **`fallo` (A7)** |
| **`malo.opus`** | `ok_parcial` | `ok` | **`fallo` (A7)** |
| **`malo.m4a`** | `ok_parcial` | `ok` | **`fallo` (A7)** |
| `malo.flac` | `ok_parcial` | `fallo` (A4) | `fallo` (A7 **and** A4) |
| `bueno.flac` | `ok_parcial` | `ok` | `ok` |
| `atenuado20/6.mp3` | `ok_parcial` | `ok` | `ok` (§2.4) |
| `mono2estereo.mp3` | `ok_parcial` | `ok` | `ok_parcial` (A7 **not covered**) |

That last row is deliberate: when the number of channels changes (1 → 2), A7 **not declared approved, declared not covered**. Changing the number of channels is a property *declared* and judges it the point 3 of the contract in microseconds; A7 the same when the order comes `canales`, `mezclar`, `volumen`,
`recortar` or a filter: A7 with a finding `informativo` and
`cobertura: False`. It's the discipline of A4/A5 with `sample_rate`.

**On the 53 of the gold standard A7 assessed 17 outputs, the 17 with coverage
`True`, zero notices and zero failures.**

---

## 3. C21 — the hard ground V8, and the refutation that he brought

### 3.1 What was requested

*A whole black video comes out with 5,39 dB and severity `aviso`. 5,39 dB is not an aggressive re-re-ification: it is another image.* The precedent exists: I7 carries a floor 20 dB from `verificador-fidelidad.md` §2.3.

### 3.2 The calibration: 48 cells manufactured + 6 of the gold standard — MEASURE

Three sources (`trivial.mp4` 640×360 synthetic, `tipico.mp4` 1920×1080,
`patologico_2pistas.mkv`), nine recostings **legitimate** all the aggressive that the encoders allow, and five forms **pathological** that the container is correct and the content has nothing to do with.

| Class | n | Minimum | Maximum |
|---|---:|---:|---:|
| Legi, **without declared filter** (x264 crf 51 / 20 k, x265 crf 51, VP9 crf 63 / 20 k, MPEG-4 q31, MPEG-1 50 k) | 21 | **19,84 dB** (`tipico.mp4` → x264 20 k) | 37,05 dB |
| Legi, **filter declared** (`format=gray`, `format=gray,eq=contrast=40`) | 6 | **10,10 dB** (`2pistas.mkv` → gray + contrast) | 46,84 dB |
| Pathological **without the freeze** (black, white, noise, negative) | 12 | 5,13 dB | **8,88 dB** (noise) |
| Pathological: **frozen video** | 3 | **22,78 dB** | **25,76 dB** |
| **Gold standard** (the 6 outputs with video) | 6 | **29,63 dB** (`trivial_mp4-to.webm`) | ∞ (two exact remux) |

Black reproduces the 5,39 dB P3 to the centess: **5,385942 dB** on
`trivial.mp4`.

### 3.3 REFUTED: There is no floor that separates the two classes — MEASURED

The two classes **they're all alone 15,66 dB**: legitimate 10,10 to 46,84 dB;
pathological 5,13 to 25,76 dB.

- Up, **the video CONGELADO (22,78–25,76 dB) falls within the legitimate range and above seven good recodifications.** No PSNR threshold separates it. The floor closes **four out of five** pathological forms, not five.
- Down the bottom, **a conversion to gray with contrast 10,10 dB**, below any “redging” floor that one would put to eye.

### 3.4 The value, chosen by its table, not by its form — MEASURED

| Floor | Positive falsehoods on 21 legitimate without filter | Positive falsehoods on 6 filter | Pathological cells trapped | Outputs of the gold standard moved |
|---:|---:|---:|---:|---:|
| **10 dB** | **0** | **0** | **12 of 15** | **0 of 53** |
| 12 dB | 0 | **3** | 12 of 15 | 0 of 53 |
| 15 dB | 0 | **3** | 12 of 15 | 0 of 53 |
| 18 dB | 0 | **3** | 12 of 15 | 0 of 53 |
| 20 dB | **1** (x264 20 k) | 3 | 12 of 15 | 0 of 53 |

**Up the floor 10 to 18 dB catches exactly the same 12 cells and add 3 false positives.** Buying zero detection with three false positives is not a change: it is a regression with better paint. And this project takes care more of false positives than negative ones, with 53 good outputs that cannot be marked.

**`PSNR_SUELO_VIDEO = 10.0`.** Under, V8 changes from `aviso` to **`fallo`**.

Published margins, with their salvation: **1,12 dB** about the worst pathological trapped (ruled, 8,88 (dB) and **0,10 dB** under the worst legitimate measured (`h264_2colores`, 10,10 dB). The second margin is fine and it must be said; what makes it tolerable is that **that case needs a video filter that FileX's order does not express today** — against what FileX can really produce, the
margin is **9,84 dB** up to `x264 -b:v 20k`, and of **19,63 dB** to the minimum of the gold standard.

### 3.5 What's still open

- **The frozen video doesn't catch the PSNR.** I'd catch him to compare the hash by picture of the output **with himself** (all the same frames) — is a new rule, not a threshold. **PENDING, without measuring.**
- The floor is calibrated with **three sources** and seven encoders AV1, neither HDR nor video interwoven.

---

## 4. C27 — G6 You can't go up to it `fallo`, and these are the cases

### 4.1 First rebuttal, and it is from the very statement — MEASURED

C27 names two risks: *«not mark legitimate conversions between equivalent formats (`png` → `apng`, `mkv` → `mka`)»*. **Neither of us can shoot G6, and there's no need to turn anything to know:** G6 requires, as a first condition, that the extension of the destination **I'm not in `EXT_A_FIRMAS`**, and both of them are:

| Extension | Status | Signatures admissible |
|---|---|---|
| `.apng` | `EXT_A_FIRMAS` | `png` |
| `.mka` | `EXT_A_FIRMAS` | `matroska` |

Checked also by converting: `png → apng` and `mkv → mka` with `G6 = False`, along with others **twelve** legitimate conversions between equivalent formats (`mkv → webm`, `mp4 → mov`, `mp4 → m4a`, `jpg → jfif`, `tif → tiff`,
`flac → oga`, `png → tga/vda/icb/vst`, `png → g4`, `png → bgr`). **G6 shoot 0 of 14.**

*(Two honest notes of that batch, which are not of G6: `png → apng` returns `fallo` by **I4** — `magick` writes APNG a 8 bits from a PNG 16, which is a real and unsolicited degradation of depth; and three rows come out `fallo` by V3/V7 because my harness asked `-vn`/`-map 0:v:0` without declaring it on the order. None is a false positive of the verifier.)*

### 4.2 Where YES is wrong G6: the aliases without marking — 4 false positives

`firmas-contrato.md` §5.4 I had anticipated it (*«`pcds → pcd` and `vda → vid` are conversions within the same family»*). Here it is reproduced in execution:

| Conversion | rc | Signature entry → output | G6 | Verdict |
|---|---:|---|---|---|
| `vda → icb` | 0 | `cur` → `cur` | **shoot** | `aviso` |
| `vda → vst` | 0 | `cur` → `cur` | **shoot** | `aviso` |
| `vda → tga` | 0 | `cur` → `cur` | **shoot** | `aviso` |
| `vda → vid` | 0 | `cur` → `cur` | **shoot** | `aviso` |

The four are **allys of TGA in ImageMagick**: the conversion is legitimate and the file format **does not change by construction**. With G6 in `fallo`, the four would be good outputs thrown into the trash, and the aggravator already known is still there:
the signature G6 publica is **`cur`**, that is wrong — it is the TGA/CUR collision (`hito3-mudanza.md`, C31).

**The risk set is not an eye-list: it is exactly `EXT_SIN_FIRMA` (112 extensions) more than is not in the vocabulary.** Inside it live several families of aliases — TGA (`tga icb vda vst`), CCITT (`g3 g4 fax group4`), raw pixels (`rgb rgba bgr bgra…`), Raw PCM (`s16le sb ub sw…`) — and any conversion between two members of the same family shoots G6 with formal reason and
without practical reason.

### 4.3 Second condition: more engines. **No second engine** — MEASURED

68 cells, seven engines, each with their `rc` (look) 25):

| Engine | Cells | Filed | **G6 shoot** | What does it do with an extension that does not recognize |
|---|---:|---:|---:|---|
| **`magick` (native)** | 27 | 27 | **27** | `rc=0` and **delivery of the PNG of the entrance** |
| **`magick` (container)** | 5 | 5 | **5** | identical |
| `ffmpeg` | 16 | **0** | 0 | `rc=−22`, without file → he catches him **G1** |
| `vips` | 5 | **0** | 0 | `rc=1`, without file → **G1** |
| `soffice` | 5 | **0** | 0 | `rc=1`, without file → **G1** |
| `gswin64c` | 5 | **0** | 0 | **`rc=0` and without file** → **G1** («the output file does not exist») |
| `inkscape` | 5 | **0** | 0 | **`rc=0` and without file** → **G1** |
| `pandoc` | 5 | **5** | **0** | write **text**, and `texto` is in `FIRMAS_INDEFINIDAS` |

The 22 pseudoforms of `firmas-contrato.md` §7.1 reproduced **22 of 22**, and the five invented extensions (`.zzz .xyz .formato .dat .out`) — which is the real case of a user — also: **27 of 27 in ImageMagick**.

**Conclusion: G6 remains a UN engine rule.** Not because it has not been sought, but because the other six fail in a way that the contract already catches: or `rc≠0`, or `rc=0` without writing. Two of them (Ghostscript and Inkscape) return **`rc=0` without producing anything**, that is a different silent fault and already covered by G1.

**And there's a new blind spot, measured:** **Pandoc writes file in 5 of 5** with unknown extension G6 **he can't see it**, 'Cause his way out is `texto` and
`texto` is in `FIRMAS_INDEFINIDAS`. The guard that prevents false positives in generic containers (`zip`, `isobmff`, `riff`, `cfb`, `texto`) it's also the one blinding G6 before the whole family of markup. **PENDING.**

### 4.4 The decision

**G6 stays in `aviso`.** Neither of the two conditions is met C27 required: there is no second engine to produce the fault (0 of 41 cells in six engines), and there are false positives on legitimate conversions (4 of 4 between aliases of TGA). *«If you come out that you can't go up, that's a good answer whenever you bring the list of cases that prevent you from going up»* — the list is §4.2.

**What does open up, and it's measurable:** the four false positives share a form `EXT_SIN_FIRMA` I'll take, besides the motive, one **family label** (`tga`, `ccitt`, `pixeles_crudos`, `pcm`, `markup`), G6 could be quiet when origin and destination are from the same family and go up to `fallo` when not ~112 labels on a table that already exists. **PENDING, without measuring.**

---

## 5. C29 — the question could not be asked: `EXT_FAMILIA` was broken

### 5.1 The Defect — MEASURED

```python
for _n in ("csv json yaml yml toml txt text md markdown tab tsv srt lrc sub scc "
           "jss xml html htm xhtml ... opendocument"):      # ← falta .split()
    EXT_FAMILIA.add("." + _n)
```

Without `.split()`, the loop runs through **characters** the real result was:

```
EXT_FAMILIA = {'. ', '.2', '.4', '.5', '.a', '.b', '.c', '.d', '.e', '.f', '.g',
               '.h', '.i', '.j', '.k', '.l', '.m', '.n', '.o', '.p', '.r', '.s',
               '.t', '.u', '.v', '.w', '.x', '.y'}
```

**28 entrances of a character.** AND `bench/firmas-contrato.md` §4 public «`EXT_FAMILIA`: 28 family check extensions». **The count was by chance**, 'Cause that chain has exactly 28 is the reason that no one saw it: the number was the correct and the content was not.

**Consequences, measurement on two sets:**

| Set | `punto1 == familia` before | after |
|---|---:|---:|
| The 53 of the gold standard | **0** | **3** |
| Wide set (54 outputs of `g6.json`) | **0** | 0 |

`punto1_estado` **he didn't return `familia` not once**, and the finding `G5` —the one that says *«FAMILY marker, not format»*— **never issued** since it was written, the whole family level, with its 42 extensions and their fourth coverage state, was dead code.

*(The declared vocabulary was not 28: fixed, `EXT_FAMILIA` has **42** extensions. It is a correction to `firmas-contrato.md` §4, that is not my file.)*

Fixed with a `.split()`. Checked out **none of the 8 extensions of a character that do exist** (`.b .c .g .k .m .o .r .y`, ImageMagick raw pixels) produced a `familia` false: `punto1_estado` query `EXT_A_FIRMAS` first and none are there, so they're out `no_aplica`, that's right.

### 5.2 Already with the question: the answer is NO — MEASURE

With the census of the point 5 provided (if not, 53 they're coming `ok_parcial` by the point 5 and the question cannot be raised):

| | n |
|---|---:|
| Gold standard outputs | 53 |
| `punto1 == evaluado` | 50 |
| `punto1 == familia` | **3** |
| **They'd move from `ok` to `ok_parcial` with strict reading** | **3 (5,7 %)** |

And the three are: `patologico_bom_csv-to-normalizado.csv`,
`patologico_bom_csv-to.json` and `tipico_json-to.csv`.

**There's the argument to not do it.** Three are `.csv`/`.json`, and for those two formats the contract **it's not in the firm**: the probe `_datos` opens the file, parsea it whole and checks header, number of columns and number of rows — are rules **D1, D2, D4 and D5**, and it's just what caught the fourth member of the family of `resvg` (CSV → JSON with a lost column
to `ok_parcial` I would say *«I couldn't check the format»* on **the three best verified outputs of its category**.

The precedent C29 invocation —*«before `1_firma` I was worth it `True` in the 100 % of files evaluating the 12,4 %»*— it's a case of **lying for optimism**. Applying it here would be **lying for pessimism**, which is the same defect with the changed sign:
the verdict would stop describing what was verified.

**Decision: `familia` continues to count as coverage of the point 1, and `G5` remains `informativo`.** What changes is that **now it's really broadcast**, that's what it is C29 I wanted to see the family level visible.

**And the formulation that comes out of here, and that is transferable:** *level
`familia` counts as coverage when another part of the contract identifies the format; it does not count when the signature is the only thing that there is.* On the 53 the distinction does not change anything (the three are data) 39 extensions `EXT_FAMILIA` —`.xml`, `.html`, `.srt`, `.gltf`, `.dxf`…— **there's no probe that Identifies them, and those should fall `ok_parcial`**. Measuring it requires outputs
of those 39 destinations, this commission has no. **PENDING.**

---

## 6. Rebutting of the own order: the NO-deciduous print — MEASURED

The notice 2 I was saying,: *«Your work expires the component `contrato` of the footprint —`verificador.py` is exactly that component—and it is accepted.»*

**I don't caducate.** Component `contrato` of the five motors probed:

| | Stored in `filex/sondeo/*.json` | Calculated with me `verificador.py` |
|---|---|---|
| `contrato` | `6af6b556299b` | **`6af6b556299b`** |

`huella.diferencias()` returns `['invocacion']` for the five engines, before and after my change. **Zero edges expired by this job.**

**The mechanism, and why is it a hollow and not a lucky.** Pitfall 32 chose hashear *«standardized AST call closure `verificar()`»*, and that choice is good: isolating the noise of comments, but my work touched three places, and **none of them are in that close**:

1. `verificar_fidelidad()` → `fidelidad_audio` → `_a7_energia_por_canal` — another root, another closure.
2. `fidelidad_video` and the constant `PSNR_SUELO_VIDEO` — same as above.
3. **`EXT_FAMILIA`, which is a module level DATA TABLE.**

The third is the one that matters. `EXT_FAMILIA` **decides the verdict of the point 1** —I just moved it in 3 of the 53 outputs—and the closure of calls **he doesn't see**, because it's not a call: it's a `set` that `punto1_estado` consultation 32 a level below:

> **The closure of calls hashea the CODE you decide, not the DATA that code reads.** Change `EXT_A_FIRMAS`, `EXT_FAMILIA`, `EXT_SIN_FIRMA`, `FIRMAS` or
> `MARCAS_FTYP` changes the verdict of royal edges and **no, no, no, no**.

And the warning says it without wanting it: *«it's already expired `invocacion`, so it doesn't cost anything extra»*. This time, by chance, another thing had expired the footprint.
There won't always be.

**I've been meaning to do it and I've been reporting it** — `filex/huella.py` it is not mine and the order expressly prohibits it §9.

---

## 7. The restriction that sends: zero false positives on the 53

`bench/salidas-contrato-v/regresion_53.py` it's all right 53 by the **contract** and for the
**fidelity**, with the verifier `HEAD` (`--antes`) or the one from the work tree, and compares verdict to verdict. `referencia.json` reads; it is not touched.

| | Before (`HEAD`) | **After** |
|---|---|---|
| **False positives** | **0** | **0** |
| False negatives | 0 | 0 |
| Contract | ok 39 · warning 3 · ok_parcial 10 · failure 1 | **identical** |
| Fidelity | ok 37 · warning 8 · ok_parcial 8 · failure 0 | **identical** |

The eight fidelity notices are **the same eight** of `verificador-fidelidad.md` §5.3 and of `contrato-quinto-punto.md` §7. The only `fallo` is
`2pistas_mkv-to-DEFAULT.mp4`, the deliberate counterpart of the gold standard.

**The only three differences in the 53 are coverage, not verdict:**

```
patologico_bom_csv-to-normalizado.csv   punto1  evaluado -> familia
patologico_bom_csv-to.json              punto1  evaluado -> familia
tipico_json-to.csv                      punto1  evaluado -> familia
```

They're the arrangement of `EXT_FAMILIA` making it visible. **A7 assessed 17 of the 53 with coverage `True` in the 17 and zero findings of severity**; the floor V8 does not touch any (the minimum of the gold standard is 29,63 dB, **19,63 dB above**).

**Cost.** I don't publish the difference between the two totals (50 279 ms and 51 063 ms):
are 784 ms **below the noise between configurations of the same batch**, and the pitfall 36 it says exactly that's not a measure. What is measured in isolation is the piece: A7 are **two `astats`, 54,34–73,40 each**, on the 17 audio outputs — of the order **1,9–2,5 s** added to a suite ~50 s, i.e. **~4 %**. The floor V8 and the settlement of `EXT_FAMILIA` they're not going to get a problem
**zero**: a comparison and a table that was already built.

---

## 8. The wrapping `bench/scripts/`

`bench/scripts/verificador.py` allysea `sys.modules`, so **there's only one object-modulum**: verified, `bench.scripts.verificador is filex.verificador` →
`True`, with `A7` in `REGLAS_FIDELIDAD` and `EXT_FAMILIA` of 42 entrances on the two tracks. **Public API doesn't change: only names are added** (`A7_AUDIBLE_DBFS`,
`A7_SILENCIO_DBFS`, `PSNR_SUELO_VIDEO`, `_ffmpeg_astats`, `_a7_energia_por_canal`,
`_db`, `_dbfs`) and corrects the content `EXT_FAMILIA`. Nothing is removed or changed from signature, so the 19 harnesses of `bench/` they still matter the same.

**Notice to the one who removes old harnesses:** the `punto1` of destinations `.csv`,
`.json`, `.xml`, `.html`, `.md`, `.txt`, `.srt`… pass from `evaluado` to `familia`, and
`G5` starts to appear as a finding `informativo`. It's the correction of the §5.1, no verdict moves.

**No test of a foreign file is broken.** Suite: `250 passed, 6 skipped, 1 failed`, with the only red expected (`test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado`, agent T, intact).

---

## 9. Open items that I leave open

1. **The CONGELADO video does not catch any PSNR thresholds** (22,78–25,76 dB, within the legitimate range). A new rule would be required: the hash by the output frame **against itself**. No measuring.
2. **The blind spot A7 with Opus below 48 kb/s** (§2.5): the codec fills the silent channel. No solution by energy; it would have to be compared
   **correlation** between input and output channels.
3. **A7 just look at the audio track 0**, same as A4/A5. A file with two tracks and the second silenced is not seen by anyone.
4. **G6 and families without marking** (§4.4): tag `EXT_SIN_FIRMA` with a family, I would let the 4 false positives and up G6 to `fallo` outside of them. ~112 labels. No measuring.
5. **G6 is blind to the whole markup** because `texto` is in `FIRMAS_INDEFINIDAS`, and Pandoc writes 5 of 5 with unknown extension (§4.3). No measuring.
6. **The level of `familia` other 39 extensions** (§5.2): on `.xml`,
   `.html`, `.srt`, `.gltf`… there is no probe that identifies the format and **yes** they should fall `ok_parcial`. Real outputs from such destinations are required.
7. **The print doesn't see the data tables** (§6). `filex/huella.py` it's not mine.
8. **The signature that G6 public for TGA is `cur`** and is wrong (TGA/CUR collision, already open as C31 in `hito3-mudanza.md`). G6 and correct **publishes a false name**.
9. **`bench/firmas-contrato.md` §4 needs a correction**: `EXT_FAMILIA` he doesn't have any 28 extensions 42, and until today I had **zero**. It's not my file.

---

## 10. Proposals for `CLAUDE.md` — NOT APPLIED

> Numerated from the 48, as requested by the commission. **I didn't apply them.**

**48. A correct count does not prove a correct content, and a `for` on a chain is the cheapest way to have both things at once — MEASURE** (`bench/contrato-familia-resvg.md` §5.1). `EXT_FAMILIA` built with
`for _n in ("csv json yaml …"):` **without `.split()`**, so it contained the
*characters* of the chain: `{'. ', '.2', '.4', '.5', '.a', … '.y'}`. The whole family level — four coverage status, finding `G5`, 42 extensions—was
**dead code**: `punto1_estado` he didn't return `familia` not once in the 53 of the gold standard or in the 54 wide set. **And no one saw it because the RECENT was blocking**: `bench/firmas-contrato.md` §4 published «28 extensions» and the string has exactly 28 characters. **When you post the size of a table, it also publishes two elements of it**; a `len()` it's a control of
very weak integrity and here was worse than none, because it gave confidence.

**49. Closing of the fingerprint hashea the CODE you decide, not the DATA that code reads — MEASURED** (same as above §6). Pitfall 32 chose the standardized AST of the call closure `verificar()` and it came to the noise of comments, but
**`EXT_A_FIRMAS`, `EXT_FAMILIA`, `EXT_SIN_FIRMA`, `FIRMAS` and `MARCAS_FTYP` are module tables, not called**. Fix `EXT_FAMILIA` moved the `punto1` of **3 of the 53 gold standard outputs** and **not a ridge**: component
`contrato` continued `6af6b556299b` before and after. **Tables that decide a verdict go on the print, or the print lies by default.**

**50. When you caliber a threshold, I'd turn the envelope before you believe the gap —** (same as above §2.4). With a single stereo source of equal channels, an asymmetrical step ≥ 12 dB” seemed to cleanly separate a dim channel 20 dB of all legitimate (legitimate): 8,23 dB). With channel sources **unequal**, Opus to 8 kb/s **the stereo to monkey collapses** and produce **70,50 dB asymmetry in
a perfectly good conversion**, up the loose channel 64 dB. There is no room, and the step is withdrawn. It is the third bias `CLAUDE.md` §3 —the one of the SEMILLA—applied to a threshold instead of a signature: **if you calibrate with an entry, you're measuring your input.**

**51. A floor that does not catch anything new and adds false positives is not a safer floor: it is a better-painted regression — MEASURED** (same as above §3.4). The floor V8 post 10, 12, 15 or 18 dB catches **exactly the same 12 pathological cells**; of 12 onwards add **3 false positives**. The intuition — "Let's make it generous, like that of 20 dB I7»— I would have bought **zero detection
with three good outputs thrown**. **Before choosing a threshold, tabulate what catches and what breaks in each candidate value: there is almost always a plateau, and the bottom edge of the plateau is the answer.** And the corollary that brought the same batch:
**the two classes were overlapping 15,66 dB**, so the right question was not “where is the ground?” but “is there?».

**52. `ffmpeg` has filters that generate INFINITO flow, and the customer's top is not enough — MEASURED** (same as above §1). `-vf "loop=loop=-1:size=1:start=0"` without
`-frames:v`/`-t` never ends. `subprocess.run(timeout=…)` killed the client and
**the `ffmpeg.exe` remained running 9 minutes** with the open file; the next tantrum died with `PermissionError [WinError 32]` by deleting his disposable, it's the same way as the `docker run` of `CLAUDE.md` §3 on another process: **the top must be INSIDE of the order** (`-frames:v N`, `-t D`), and the census that identified it was by **order line** — pitfall 31 to the
back: It is not suitable for attribute VRAM, it is perfectly useful to know what
*worktree* there was a hanging process.

**53. Coverage of a faithful rule depends on the DESTINO, not the fault, and that is a hole with a name — MEASURED** (same as above §2.1, confirming
`contrato-quinto-punto.md` §5). The same misrepresented file — a silencing channel — comes out `fallo` towards FLAC (A4 compares PCM) and it was released **`ok` towards MP3, Opus and AAC**, because A4/A5 withdraw when the destination is lost. **Before decking a family of failures, test the SAME fault against a destination with loss and against one without loss**: if only one catches it, what you have is one
rule of destination, not failure.

---

## 11. Reproduce

From the root of the project, with the 53 gold standard outputs present in
`bench/salidas-referencia/{audio,datos,imagen,pdf,video}` (`MANIFIESTO.md` of that directory 39 orders that regenerate them):

```
python bench/salidas-contrato-v/fabricar_c19.py --antes   # C19, estado previo
python bench/salidas-contrato-v/fabricar_c19.py           # C19, con A7
python bench/salidas-contrato-v/calibrar_a7.py            # 54 filas + coste n=9
python bench/salidas-contrato-v/calibrar_a7_asimetria.py  # 45 filas, la refutación
python bench/salidas-contrato-v/a7_margenes.py            # márgenes + punto ciego
python bench/salidas-contrato-v/calibrar_v8.py            # C21, 48 celdas + oro
python bench/salidas-contrato-v/medir_g6.py               # C27, 68 + 18 celdas
python bench/salidas-contrato-v/medir_familia.py          # C29
python bench/salidas-contrato-v/regresion_53.py --antes
python bench/salidas-contrato-v/regresion_53.py
python bench/salidas-contrato-v/regresion_53.py --diff
python -m pytest pruebas/test_contrato_v.py -q            # 19 pruebas
```

`fabricar_c19.py --antes` and `regresion_53.py --antes` load the verifier with
`git show HEAD:filex/verificador.py`, so the “before” table is regenerated
**after** a comparison that cannot be made again is not a comparison.
