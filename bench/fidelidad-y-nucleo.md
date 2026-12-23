# Generalization of the A7 fidelity signal beyond its original corpus

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/fidelidad-y-nucleo.md)

**Agent N3** · 2026-08-28 · worktree isolated, **without GPU** (H2 she had it exclusively; she didn't touch her lock).
Incarceration: **N18** (to bring to production the signal that he measured N16), **N19** (`DirectorioDeTrabajo.recoger`), **N20** (a destination that is a directory).

Exact orders and outputs: `bench/salidas-fidelidad-n/MANIFIESTO.md`.

---

## 0. What comes out of here, in nine lines

1. **The measure N16 reproduces the centess.** The nine rates separate, the plateau goes from 0,008 to 0,13, 27 of 27 and 0 false 45. **Identical.** — MEASURED
2. **And do not survive the next corpus.** With three sources N16 I didn't have three more codecs: **11 false positives of 152 legitimate conversions, and 6 of them unreducible** —others 5 they're already `fallo` today—with the classes
   **overlapping** (worst +0,0059, better good −0,6724). — MEASURED
3. **The mechanism is the one that already killed the asymmetry step §2.4:** Opus collapses the stereo to monkey and **a legitimately loose channel**. From the output, “Opus threw a channel of −56 dBFS" and "someone silenció before coding" are the same events. — MEASURED
4. **There's a version that does separate** —correlation < 0,05 **with relative floor −12 dB**: 15 of 23, **0 false of the 147 good that today happens**— and **you can't write**: needs alignment, alignment needs a FFT, and `filex` **does not have units by written decision**. Without alignment they are **19 false**. — MEASURED
5. **Savings N16 against an order A7 no.** Yours «364,0 ms» are `astats=metadata=1:reset=0`; A7 run
   `measure_overall=none:measure_perchannel=…`. In the same batch: **166,24 ms, which A7 spends, 465,89 ms control N16 (×2,80), and its path costs ×1,395 of A7, no ×0,50.** — MEASURED
6. **Both `astats` No need** —a single invocation gives the same RMS—
   **and replace them doesn't save anything measurable**: ×0,987 and ×0,955 in two tandas, below the noise between configurations (pitfall 36). **Not applicable.** — MEASURED
7. **What does apply: the blind spot is not bitrate, it is OPUS, and it is DECLARA.** A 32 kb/s on the same fault, mp3 and aac catch **6 of 6** and Opus **1 of 6**. A7 back `cobertura = True` where he probably doesn't see.
   Now return `False`. Cost: zero processes. — MEASURE
8. **N19 was worse than the slope said:** `recoger()` # It was peeing **also the file that another process had opened** (88 B → 20 B, without exception). It is worth the same solution as the `move`. — MEASURED
9. **N20: the `errno` It does not distinguish the two cases** —directory and occupier give the two `EACCES`/`WinError 5`—, so the motive was lying for construction. —

**The restriction that sends: 0 false positives on 53, before and after, and 0 of 53 outputs change from verdict or rules.** Suite in **312 tests (311 pass + 1 of watch that happens alone), 6 skipped**; base 298. **The print NO caducates** — and it's the third time a commission does it for granted.

---

## 1. Method, and what had to be fixed before measuring

* **Corpus.** `git lfs checkout` in the worktree: `corpus/imagen/tipico.png` it happened 130 B a **42 855**. Pitfall 34, paid by sixth consecutive agent.
* **The 53.** Don't turn; they regenerated with
  `bench/salidas-firmas-cierre/_regenera53.py`, that leaves them in the scratchpad.
  **`bench/salidas-referencia/` not written**: `regresion_53_n.py` —arne-shared variant—locates them with `FILEX_REF53`.
* **Confidence.** All the harnesses work in a `mkdtemp` that is ready before and after and deleted whole (R18, pitfall 21). No file appeared outside; the censuses are in each JSON.
* **Timeouts** explicit (180–300 (s) in all invocation, `stdin=DEVNULL`, arguments in array, without shell.
* **Without GPU** and without touching the GPU lock.

---

## 2. N18 — the signal

### 2.1 Reproduced, at the hundredth — MEASURED

`a7_repro_n.py` is the **verbatim copy** of the harness of N16 (pitfall 58: reproduces the measure of others before fixing it). 90 cells, determinists.

| | N16 published | Reproduced here |
|---|---:|---:|
| Cross window, hollow (all rates) | −0,7983 | **−0,7983** |
| `corr(Rsal,Rent)`, gap to 6k / 8k / 12k | +0,1312 / +0,1493 / +0,1599 | **+0,1312 / +0,1493 / +0,1599** |
| … a 16k / 24k / 32k | +0,1658 / +0,7556 / +0,9652 | **+0,1658 / +0,7556 / +0,9652** |
| … a 48k / 64k / 96k | +0,9687 / +0,9903 / +0,9932 | **+0,9687 / +0,9903 / +0,9932** |
| Table of the threshold | 0,008 – 0,13, 27/27, 0 false 45 | **identical** |

**There's nothing to discuss about the work N16 within his corpus.** What follows does not contradict him: he takes him out of him.

### 2.2 Outside of your body, the gap disappears — MEASURED

`a7_corr_ancho.py`: **264 cells** = 8 sources × 14 targets × 2 class, more 5 brutal legitimate remediation by source. The three new axes respond to three specific pitfalls:

* **Pitfall 53 (coverage depends on the DESTINO).** The same fault goes to `opus`,
  `mp3`, `aac` (with loss) **and `flac` and `wav`** (without loss).
* **Pitfall 50 (the entrance varies).** Three sources than N16 I didn't have a: **noise** uncorrelated — the worst thing with a codec—, **inverted phase** (`corr(L,R) = −1`) and **channel right loose** (−40 dB regarding the other, but audible: −56,42 dBFS, far above the threshold −60 of A7).
* **Third class**: `lowpass=500`, `highpass=3000`, to the 8 kHz,
  `pcm_u8` and a monkey mix **without losing a channel**.

With the threshold N16 proposed (0,05) on the minimum of the correlations of the audible channels:

| Umbral | catch | FP good | Brutal PF |
|---:|---:|---:|---:|
| < 0,008 | 84/84 | **6/112** | **5/40** |
| < 0,05 | 84/84 | **6/112** | **5/40** |
| < 0,13 | 84/84 | 7/112 | 6/40 |

**The plateau «0 false" no longer exists: it is 6 fakes all over the plateau.** And the hollow by destination is reversed right where N16 I was:

| Target | worst | better good | hollow | A7 today |
|---|---:|---:|---:|---:|
| opus 6k | +0,0029 | **−0,0386** | **−0,0415** | 0/6 |
| opus 8k | +0,0059 | **−0,0356** | **−0,0415** | 0/6 |
| opus 16k | +0,0048 | **−0,0350** | **−0,0398** | 0/6 |
| opus 32k | +0,0056 | +0,1894 | +0,1838 | 1/6 |
| opus 96k | +0,0044 | +0,6001 | +0,5957 | 6/6 |
| mp3 32k | +0,0000 | +0,2768 | +0,2768 | 6/6 |
| aac 32k | +0,0000 | +0,3397 | +0,3397 | 6/6 |
| flac / wav | +0,0000 | +1,0000 | +1,0000 | 6/6 |

### 2.3 The mechanism, cell to cell — MEASURE

`a7_rejilla.py`. First you have to remove the double count: **of the 84 bad, 61 they're already `fallo` HOY** by the step of silence A7, and **5 of the 11 false gross positives are also** — and it's exactly five o'clock `fase_inv`:
Opus mix L and −L, the entire output remains in **−98,49 dBFS**, conversion is really bad and A7 counting them as false positive new would be counting them twice (pitfall 25 in counting version).

That's what they're left with **23 bad that they eslayer today** and **147 good living**, and the remaining six false positives are of two families:

| Source | Destinies that break | corr | channel level |
|---|---|---:|---|
| `flojo` | opus 6k, 8k, 16k, and two brutal | −0,0386 … −0,0350 | **−40,04 dB** under the other |
| `distintos` | `highpass=3000` | **−0,6724** | −15,15 dB under the other |

**This is pitfall 50 again, and on the same rule.** `contrato-familia-resvg.md` §2.4 withdrew the asymmetry step because *«Opus at low rate collapses the stereo to monkey, and that's a legitimate conversion»*. **The correlation falls by the same:** when a channel goes 40 dB below, collapse it **replace**, and from the output that is indistinguishable from the hand-silted channel
intention.

### 2.4 The version that YES separates — and why you can't write — MEASURE

Adding a second variable — the channel level **relative to the strongest channel of the entrance**, that is a data of the entrance and therefore known before judging—:

| corr < | rel ≥ −100 dB | ≥ −40 | ≥ −20 | ≥ −15 | **≥ −12** | ≥ −6 |
|---:|---|---|---|---|---|---|
| 0,008 | 23/23 · FP 6 | 19/23 · FP 1 | 19/23 · FP 1 | 15/23 · **FP 0** | 15/23 · **FP 0** | 12/23 · FP 0 |
| 0,05 | 23/23 · FP 6 | 19/23 · FP 1 | 19/23 · FP 1 | 15/23 · **FP 0** | 15/23 · **FP 0** | 12/23 · FP 0 |
| 0,13 | 23/23 · FP 8 | 19/23 · FP 3 | 19/23 · FP 3 | 15/23 · FP 2 | 15/23 · FP 2 | 13/23 · FP 2 |

There's a plateau —`corr < 0,008…0,10` × `rel ≥ −15…−6`— and his cell is **15 of 23 new catches with 0 false of the 147 good living**. A7 I'd come by 61/84 to 76/84.

**And that's it, because there's a requirement that can't be paid.** The good cell is the one `r_ref`: correlation **lined up**, with FFT N16. No line:

| `r_grafo` − `r_ref` (528 pairs) | median | p10 | worse fall |
|---|---:|---:|---:|
| | **0,0000** | **−0,2166** | **−1,9785** |

and the same grid with the unaligned metric da, in its best cell,
**15/23 with 19 False positives**. The disphase imports exactly where the corpus matters: **is 0 in the 191 cells of mp3, aac, flac and wav, and only Opus (and the remix) move it** —of −181 to +7 samples—that is just the blind spot that the signal came to cover.

**Aligning needs a FFT or a sweep, and `filex` no units.** It's not a preference: `pyproject.toml` he says —*«add a unit here compels us to justify why it cannot be done in the process»*—, and the entire verifier is written with standard library. Two paths were probed before surrendering:

* **The identity of the three RMS**, `RMS(x−y)² = RMS(x)² + RMS(y)² − 2·cov(x,y)`, assessed in **a single invocation of FFmpeg**. Works — identical FLAC da r = 1,0000 exact—and it is the one that gives the 19 false for not aligning.
* **`audioop`** (I would bring `findfit` in C) **it's prepped 3.11 and eliminated 3.13**, and `requires-python` is `>=3.11`: a rule that disappears alone in the next version of Python is worse than not having it.

**Applied Conclusion: signal does not enter.** It's measured, there's the exact value of what I'd give (+15 captures, 0 false), and there is the price (a dependency or a FFT on pure Python). It is a decision of architecture, not of this distribution.

### 2.5 Replaces A7 or do you add up? — the question was wrongly posed, and there are numbers

N16 §8bis.4 he left it like that: *«If you replace both of us `astats`: 183,1 ms compared with 364,0. Half.»*

**The 364,0 it's not the ones that A7.** The harness of N16 measured his control with
`ffmpeg -i X -af astats=metadata=1:reset=0 -f null -`, that is **all** measures `astats`, without `-map 0:a:0` and without `-vn`. A7 run
`astats=measure_overall=none:measure_perchannel=Peak_level+RMS_level` with
`-map 0:a:0 -vn -sn`, and the report itself of which N16 part said: `contrato-familia-resvg.md` §2.2 public **«A7 complete (two probes):
≈ 110–147 ms»**. No one crossed the two figures.

Measured **all in the same batch** (n=15, clean witnesses: drift 17,5 → 19,7 ms, ratio 1,12; process 42,3 → 35,9 (ms), 8,0 s from stereo to 48 kHz — pitfall 59, which also requires measuring the historical version:

| Trozo | median | p90 |
|---|---:|---:|
| `astats` of the entrance (mit A7) | 96,23 ms | 101,05 |
| `astats` of the output (mit A7) | 70,01 ms | 74,52 |
| **A7 today, both of us** | **166,24 ms** | |
| The graph, a single invocation | 164,04 ms | 171,46 |
| The track N16 (numpy, FFT) | 231,85 ms | 261,38 |
| **CONTROL — the two of us `astats=metadata=1:reset=0` of N16** | **465,89 ms** | |

**The two answers, with number:**

* **Replace or add up?** Not one thing or another in the terms of N16: his way
  **it's not half, it's ×1,395** of what A7 today (×1,460 in a second round «×0,50» it was coming from a split between a control **×2,80 more expensive than the real rule**.
* **They're still missing both of us `astats`?** **Technically not**: a single invocation returns the same RMS per channel — and above the RMS of difference—. **But replacing them doesn't save anything measurable**: ×0,987 and ×0,955 in two tandas, that is to say 2,2 and 7,4 ms over 166, **below the noise between configurations of the same batch** (pitfall 36: measures the piece, not the difference between two totals that contain it). And it brings two modes of failure
  new —`amerge` requires `channel_layouts` declared, and only a monkey and a stereo are known—. **Not applicable.**

*(The numerical agreement is measured, if anyone takes the path: RMS from
PCM against `astats`, **528 channels, |diffus| max 0,0011 dB, median 0,00, 0
discrdes**. Replacement is correct; what is not sustained is its motive.)*

### 2.6 What YES applies: the blind spot is not bitrate, it is Opus — MEASURED

`contrato-familia-resvg.md` §2.5 he titled it *«the blind spot A7 a bitrate low»*, and measured nine cells, **nine o'clock `libopus`**. With the same fault and the same rate against two other codecs:

| Destination to 32 kb/s | A7 catch |
|---|---:|
| `libopus` | **1 of 6** |
| `libmp3lame` | **6 of 6** |
| `aac` | **6 of 6** |
| `libopus` a 16k / 8k / 6k | 0 of 6 |
| `mp3 -q:a 9`, `flac`, `wav` | 6 of 6 |

**It's not the rate: Opus collapses the stereo to monkey and the others don't.** This is pitfall 53 —the coverage of a rule of fidelity depends on the DESTINO—and decides where the remedy goes: not on a new threshold, but on a new threshold **I mean, to say,**. Where A7 provably he doesn't see, `cobertura['A7']` applies `False`, that is the discipline that the verifier already applies when the order moves the energy `ok` of A7 on a
Stereo Opus 8 kb/s was **an approved one that no one had considered**.

**Three details that had to be smiled, not deducted:**

1. **The rate must be deducted.** In a `.opus` the probe returns
   `bitrate_bps = None` on the track (MEASURED, `dbg_opus.py`), so a condition based on that field **I would never shoot in the only format you're pointing to**. It is derived from `8·bytes/duración`, and **only in files without video**: in a container with image the size is not of the audio.
2. **Deduction carries the overrun of the container**, of the 11 to the 14 %: 24k → 27 830, 32k → 36 450, 40k → 44 560, **48k → 53 601**. The step of the 48 000 falls therefore ~43 kb/s of requested rate, which is inside the measured gap (December 32k, psychic at 48k).
3. **They need to ≥ 2 channels.** With one, there is no where to copy: a silenced monkey comes silent and A7 see. **It's what leaves the two Opus gold standard outputs intact, which are monkeys.**

`a7_ciego_opus.py`, 54 cells with the verifier `HEAD` and with the tree:

| | Result |
|---|---|
| Declaring blind spot | **6**: `libopus` 6k, 8k, 16k, 24k, 32k, 40k |
| `libopus` stereo at 48k, 64k, 96k | not blind (right: A7 catch 6/6) |
| `libmp3lame` and `aac`, the 18 cells | not blind (right: 6/6) |
| `libopus` **monkey**, the 9 | not blind |
| They change the verdict | 6, all `ok` → **`ok_parcial`** |
| **New failures** | **0** |

**The silence step is still being evaluated** even if the blind spot is declared:
a fault found is a failure, and 32 kb/s still catches 1 of 6. What changes is that **silence** ceases to count as approved.

### 2.7 What NOT covers this — without ornaments

1. **The signal remains unimplemented.** The 15 faults he would catch (of 23 that today eslayers) **they're still running away**. The only thing that changes is that now, in 6 of the 54 configurations measurements, FileX **says** he can't see them.
2. **The blind spot declared is from A Codecid.** Seclared `libopus` because it's the only one where it's measured *parametric stereo* and could do exactly the same) and any future codec **they're not probe**. **PENDING**, and the harness that measures it already exists.
3. **The threshold 48 kb/s is of the pair (code, content).** With a monocentric voice Opus collapses before; with broad music, then. It is measured over **two sources**.
4. **In a container with video, nothing is declared**, because the rate cannot be deducted and the probe does not publish it. A MKV with audio Opus stereo to 8 kb/s continues to return `cobertura = True`. **PENDING.**
5. **`ok_parcial` it's not free for anyone to read it.** Six perfectly legitimate configurations fall from `ok` to `ok_parcial`. It is the right thing—they were not examined—but it is a change of behavior and declared.
6. **All calibration corpus is manufactured.** The corpus of the project **does not have a single stereo file of uneven channels**: `habla_jfk.flac` gives
   `corr(L,R) = 0,9997` and audio `tipico.mp4` is **monkey**. It's the warning 1 of N16 and it remains the same.

---

## 3. N20 — the destination that is a directory: it was denied well and lied to say why

### 3.1 The mechanism, probed without a single race — MEASURED

`sonda_destino_dir.py`, determinist:

| Case | Exception | `errno` | `WinError` |
|---|---|---:|---:|
| A1 `os.replace(fichero, DIRECTORIO existente)` | `PermissionError` | **13** | **5** |
| A3 `os.replace(fichero, fichero ABIERTO por un tercero)` | `PermissionError` | **13** | **5** |
| A2 `os.replace(DIR, DIR)` — pre-detection | **none** | — | — |

**The `errno` does not separate the two cases**, so the two of them were just in
`DestinoOcupado` and the client read *«another process has open that route of output»* — **false**: there's no other process 44 on the road N12 acababa to fix: an honest verdict (`fallo`) next to a sentence that promises something that has not happened.

AND A2 explains why the defense that had already been: **`os.replace(DIR, DIR)` works**, so `destino_ocupado_por_un_tercero` returns `False` — and he's right, nobody has that directory open.

### 3.2 The arrangement, and the edge of the R1/R4

`filex/nucleo.py`: new exception `DestinoNoEsFichero`, and `_negativa()` choose which to launch asking `os.path.isdir(destino)`.

**He asks after the failure, and that is not a "compromise and then act" of those who forbid the pitfall 63.** The action is already decided and is the same in both cases: to refuse `isdir` is **what phrase is written**, so the worst consequence of a career here is a wrong message, never a hit.

**Opens a channel of information that R1/R4 no — and the check is from the project, not mine.** The opacity of R1/R4 protects routes that the customer **no** allowed: not to be an oracle of the file system. Here the route **the confinement's already passed** —is within a root of the white list—and **asked by the client himself**. It's literally the argument that `nucleo.py` you got it
written three lines above for *«another conversion is already writing that route out»*: *«the client **requested** this route, so naming her doesn't tell her anything she didn't know»*. And on the side of the clock (pitfall) 28, the ×20,6 between R1 and R4): **the two paths of refusal pay the same `isdir`**, so there's no new temporary difference between them.

The check is added **early**, next to the occupier's detection that already existed: if the destination is already a directory, the conversion will end in
`fallo` and there's no need to spend the ~250 it's seen that
`conv.saltos` remains **empty**.

### 3.3 What does not cover

* **A directory that appears MIENTRAS becomes** he gets caught on second check, the one on the one `except`, not the early one, both of you need to.
* **`FILEX_MOVE_SEGURO=0`** continues to get the output into the directory: it is the path of the milestone 7, preserved on purpose to measure the former.
* **POSIX**: `os.replace(fichero, dir)` gives `IsADirectoryError` (errno 21) instead of `EACCES`, but the remedy doesn't change because it doesn't look at the `errno` but
  `isdir`. **PENDING to measure there.**

---

## 4. N19 — `recoger()` I was stepping on, and the file was open to him

### 4.1 The bug, MEASURED — and is worse than the slope that pointed it out

`ventana-antes-del-move.md` §6.6 he left it like that: *«today is a public function that stands in silence»*. Probed (`sonda_destino_dir.py`, cases C1 and C2):

| Case | Before | After |
|---|---|---|
| C1 EXISTENT destination, no one has it open | 88 B → **20 B**, without exception | 88 B → 20 B, without exception |
| C2 target **OPENING FOR ANOTHER PROCESS** | 88 B → **20 B**, without exception | **88 B → 88 B**, `DestinoOcupado` |

**C1 it doesn't change and it's the right thing**: overwriting a destiny that exists and that no one has open is exactly what is asked of a `move`, and it's the point 1 of “what does not cover” N12. **C2 it's the hole**, and it's the same as the pitfall 33 —
`shutil.move` about a destiny that exists does not `rename`, falls `copy2` and overwrite in silence—a level below that N12 closed.

### 4.2 The arrangement: the same solution is worth

`recoger()` delegates to `nucleo.mover_a_destino`, that makes **detection and action in the same system call** (pitfall 63). Free inherit the three things: the `os.replace` that leaves no window, the path of different volumes with its temporary in destiny, and now **the correct reason for a directory**.

**The `import` is local to the function**, and not for taste: `filex.nucleo` it matters
`filex.trabajo`, so at the module level it would be a cycle —`trabajo` it's integer in `sys.modules` before anyone can call here—and it costs a search `sys.modules`.

### 4.3 What does not cover

* **Same thing that doesn't cover `mover_a_destino`**: the third one that writes and closes inside the window, POSIX (where `os.replace` overwrite even if the file is open), and the reader that is enough to refuse.
* **`recoger()` no one's ever called her in production.** She's fixing because she's
  **public** and use it harnesses `bench/` (`salidas-hito5/_sonda.py`,
  `salidas-sondeo-doc/_sonda_p5.py`), not because the core depends on it.

---

## 5. The restriction that sends: zero false positives on the 53

`regresion_53_n.py`, with the verifier `HEAD` (`--antes`) and the tree.
`bench/salidas-referencia/referencia.json` **reads and he doesn't touch**.

| | Before (`HEAD`) | **After** |
|---|---|---|
| **False positives** | **0** | **0** |
| False negatives | 0 | 0 |
| Contract | ok 39 · warning 3 · ok_parcial 10 · failure 1 | **identical** |
| Fidelity | ok 37 · warning 8 · ok_parcial 8 · failure 0 | **identical** |

**`--diff`: 0 of 53 outputs change from verdict or rules.** The motive is measured and not luck: **the two only Opus outputs of the gold standard are MONO** (`tipico_flac-to.opus`, `trivial_wav-to.opus`, two to two 96 kb/s), and the declaration requires ≥ 2 channels **and** below 48 kb/s.

*(I don't publish the difference between the two totals —47 564 ms and 50 250 ms—they are 2 686 with another agent on the machine, and the pitfall 36 it says exactly that is not a measure. What is measured in isolation is the piece: the blind spot costs **zero processes** —a `getsize`, a division and a chain comparison—and is only evaluated within A7, that already runs.)*

---

## 6. The suite

**311 passed, 6 skipped** in the complete batch, more **1 error happens when you execute it only**: `test_hito7.py::ApiDefensas::test_el_asa_llega_al_empezar` measures that the HTTP asa arrives in < 250 ms and returned 278,2 with H2 working in parallel. It is a watch asherto and it does not touch any of this cast; isolated da
`1 passed` in 4,08 s. **Effectively 312 green tests on a basis 298.**

**+14 new test**, all in files of this cast:

| Fichero · class | Test | What document it |
|---|---|---|
| `test_cerrojo.py::DestinoQueEsDirectorio` | `test_el_motivo_no_habla_de_otro_proceso` | **ROJA without the arrangement.** He said "another process has opened that route" without any. |
| | `test_se_rechaza_antes_de_convertir` | **ROJA without the arrangement.** `conv.saltos == []`: the ~250 ms of engine not spent. |
| | `test_no_mete_la_salida_dentro_del_directorio` | The Behavior of the Hittite 7 that N12 I've changed. |
| | `test_la_deteccion_de_ocupante_no_ve_el_directorio` | Why a separate check is needed: `os.replace(DIR,DIR)` works. |
| | `test_mover_a_destino_distingue_las_dos_negativas` | **ROJA without the arrangement.** And that `DestinoNoEsFichero` **no** inherits from `DestinoOcupado`: a `except` the old man can't swallow the new. |
| `test_cerrojo.py::RecogerNoPisa` | `test_no_pisa_el_fichero_de_un_tercero` | **ROJA without the arrangement**, with a third party in another truth process. |
| | `test_a_un_directorio_no_mete_dentro` | **ROJA without the arrangement.** |
| | `test_el_caso_normal_sigue_funcionando` | An arrangement that breaks the 99 % it's not a settlement. |
| `test_a7_ciego.py::PuntoCiegoDeA7` | `test_opus_estereo_a_tasa_baja_no_se_declara_aprobada` | **ROJA without the arrangement.** |
| | `test_la_tasa_se_deduce_cuando_la_sonda_no_la_da` | **ROJA without the arrangement.** And check that `bitrate_bps` is `None` on the track. |
| | `test_opus_estereo_a_96k_si_se_declara_aprobada` | The other side: not to declare blind where it is seen. |
| | `test_mp3_y_aac_a_la_misma_tasa_baja_NO_son_ciegos` | What refutes the old name. |
| | `test_un_opus_MONO_no_es_punto_ciego` | What leaves the intact 53. |
| | `test_el_fallo_de_verdad_sigue_saliendo_fallo` | Declaring a blind spot cannot quench the rule. |

**Five o'clock in eight `test_cerrojo.py` and two out of six out of six `test_a7_ciego.py` ROJAS was checked** with `git stash` of files of `filex/` and greens by restoring them.

---

## 7. The impact on the probe: the NO-deciduous print — MEASURED, and it's the third time

The notice 3 I was saying,: *«Your work expires the component `contrato` of the footprint — `verificador.py` he's accepted.»*

**I don't caducate** (`huella_impacto.py`, with positive control of the compilation of the two sources, pitfall 60):

| | HEAD | Tree |
|---|---|---|
| `huella.de_alcance(verificador.py)` | `38626025e73df9e1` | **`38626025e73df9e1`** |
| Names in closing `verificar()` | 121 | **121** |
| From what I've touched, how many are in the close | | **0 of 5** |

`ENTRADAS_CONTRATO = ("verificar",)`: the hashea print closing calls
**`verificar()`**, and A7 lives in **`verificar_fidelidad()`**, that is another root.
`pruebas/test_sondeo.py` it's green and **there's no mole to resonate for this job**.

**It is not a new finding: it is the confirmation of one.**
`contrato-familia-resvg.md` §6 already measured it and published it (with the previous version of the algorithm: `6af6b556299b`). What this repetition brings is that **it has happened again with another change, another agent and another fingerprint algorithm**, and that the commission returned to do so §6 it's still standing and unresolved: **half of the FIDELITY of the verifier is not on the print**, so
move A7 —that decides `fallo` about royal edges—no cadtute anything. `huella.py` it's not this cast.

---

## 8. Fridges tocquered

| File | What changes |
|---|---|
| `filex/verificador.py` | `A7_OPUS_CIEGO_BPS`, `A7_CIEGO_MIN_CANALES`, `_a7_tasa_efectiva`, `_a7_punto_ciego`; `_a7_energia_por_canal` receive the probe and declare the blind spot. **Public API only AÑADE names**: it doesn't take off or change signature, so the 19 arnes that matter for `bench/scripts/verificador.py` they're still the same. *(The only signature that changes is that of `_a7_energia_por_canal`, private and without a single use outside the module — checked with `grep` especially the repository.)* |
| `filex/nucleo.py` | `DestinoNoEsFichero`, `_negativa()`, `MOTIVO_OCUPADO`, `MOTIVO_NO_ES_FICHERO`, early check `convertir` and the `except` new `_un_salto`. |
| `filex/trabajo.py` | `recoger()` delegates to `mover_a_destino`. |
| `pruebas/test_cerrojo.py` | +2 classes, +8 tests. |
| `pruebas/test_a7_ciego.py` | New, +6 tests. |
| `bench/salidas-fidelidad-n/` | 13 arnes and their JSONs, all text. `MANIFIESTO.md` with the commands. |

**It's not touched** `filex/motores.py`, `filex/gpu.py`, `filex/cerrojo.py`,
`huella.py`, `sondeo.py`, `sondeo/*.json`, `pruebas/test_sondeo.py`,
`invocacion.py`, `servicio.py`, `mcp.py`, `api.py`, `watcher.py`,
`motor_contenedor.py`, `bench/lib/harness.sh`, `bench/salidas-referencia/`, no other report.

---

## 9. Open items that I leave open

1. **The 15 failures that the signal would catch are still unsnatched.** The good cell is measured (`corr < 0,05` **and** channel to ≥ −12 dB of the strongest: 15/23, 0 PPF 147) and price also (numpy, or FFT in pure Python). **It's a decision of architecture: `filex` without units, or A7 with this coverage.**
2. **The blind spot, in the other codecs.** HE-AAC v2 uses *parametric stereo* and I could do exactly what Opus does. `a7_corr_ancho.py` measures it by adding a row to `DESTINOS`.
3. **The blind spot inside a container with video**, where the rate cannot be deduced. Today nothing is declared.
4. **A REAL stereo of unequal channels in the corpus.** The eight sources here and the five of them N16 they are manufactured, and the corpus has none 1 of N16, without closing, and that's what makes all these thresholds provisional.
5. **Half of the FIDELITY of the verifier out of the footprint** (§7). Reoffending.
6. **N20 in POSIX**: there `errno` yes, he separates (`EISDIR`), but it's not measured.

---

## 10. Proposals for `CLAUDE.md` — **NOT APPLIED** (range 78–81, closed)

> **78. A threshold calibrated with a single ENGINE describes that engine, and the next-side pitfall had already said it from the SIGN — MEASURED** (`bench/fidelidad-y-nucleo.md` §2.2, §2.6). `contrato-familia-resvg.md` §2.5 tattooed *«the blind spot A7 a bitrate low»* with nine cells, **9 `libopus`**. On the same fault and the same rate 32 kb/s,
> `libmp3lame` and `aac` catch **6 of 6** and `libopus` **1 of 6**: it wasn't the rate, it was **Opus collapses the stereo to monkey and the others don't**. The name matters because it decides where the remedy goes — with the old name a global threshold would have moved; with the good, it declares `cobertura = False` in a codec. **Pitfall 50 says “the entrance would go”; this says “the ENGINE of destiny”; and the two of them need to be:** N16 she changed the entrance to consciousness and continued
> measuring one codecid.
>
> **And the corollary of the corollary:** with the varied entrance of truth —ruido decorrelacionado, fase invertida y un canal 40 dB weaker—the signal than N16 measured with 0 false 45 gives **11 false 152, 6 of them unreducible**, and the classes **they're all alone**.
> It does not refute its measure, which reproduces at the centess: its scope is refute.

> **79. A ratio against a foreign figure must be redoed with SAME COMMAND, not only in the same batch — MEASURED** (same as above §2.5). Pitfall 59 already forces to measure the historical version in your own batch. **The other half is missing: to check that what you measured is what the code executes.** N16 published *«183,1 ms compared with 364,0: half»*, and those 364,0 are
> `astats=metadata=1:reset=0` —all measures, without `-map` and without `-vn`— while A7 run `astats=measure_overall=none:measure_perchannel=…`. Measuring both of you in the same batch: **166,24 ms, which A7 and spend 465,89 ms control, ×2,80**, so the proposal cost not half but **×1,395**. And the notice was written in the report that N16 I was leaving: `contrato-familia-resvg.md`
> §2.2 public *«A7 complete (two probes) ≈ 110–147 ms»*. **When a control figure comes out of a harness, it sticks the exact order to the side; and when you inherit it, compare it with which the code runs before dividing.**

> **80. A restriction of the DRAFT may invalidate a proposal already measured, and you have to look at it before measuring anything — MDD** (same as above §2.4). The signal N16 is well measured and **you can't write**: your alignment needs a FFT, and `filex` **does not have any units by written decision `pyproject.toml`** (*«add a unit here compels to justify why it cannot be done
> in process»*). Without aligning, the same signal passes from **0 to 19 false positives** —the disfase is worth even **−1,9785** of correlation, and it is **0 in the 191 cells of mp3, aac, flac and wav but not in Opus cells**, that is the case that came to cover. The two remaining outputs were also closed: the identity of the three RMS by FFmpeg graph does not align, and `audioop` —I do
> bring it in `findfit` in C— **is removed from Python 3.13** with
> `requires-python = ">=3.11"`. **Before measuring a proposal, type the line `pyproject.toml`/`CLAUDE.md` that would allow it; if it does not exist, what you are measuring is a decision of architecture, and you have to say so.**

> **81. A graph of `ffmpeg` ENTER flaws so it seems decoration, and its failure is disguised as "no sign" — MEASURED** (same as above §2.4, `proto_diag.py`,
> `proto_graf.py`). Two cells, two faces of the same:
>
> * **`amix=inputs=2:weights=1 -1:normalize=0` NO rest.** About two identical FLACs return `RMS(dif) = 2·RMS(x)`, I mean SUMA, and a deduced correlation there gives **−0,88 for two equal files**. The explicit denial (`volume=-1` before `amix`) yes, it is: `-inf` and r = 1,0000 exact.
> * **`aformat=…:channel_layouts=` it's not decoration.** Without him, `amerge` of three branches returns `Error reinitializing filters!` and `rc=-5` **in monkey, stereo and video with audio**. A harness of 264 cells ran **16 minutes** and returned `None` in the 264: a `None` uniform looks a lot like “the signal does not exist” (pitfall) 25 in harness version), and only uncovered because an earlier prototype, which did carry it, worked.
>
> **All graph of `filter_complex` needs positive identity control before one cell is believed**: the same file against itself has to give the perfect value —r = 1, difference `-inf`—, and if it doesn't, what you've measured is the graph. *(And a third of the same day, of harness: a source made with `atrim=20:28` on a shorter audio **empty**, the `.opus` weighing 136 B and the 27 stereo cells say “no change”. Trampa 38:
> if the condition you say reproduce was given — a `assert` size on the source costs a line.)*

---

## 11. Reproduce

```bash
git lfs checkout                                    # trampa 34
python bench/salidas-firmas-cierre/_regenera53.py   # las 53, fuera del repo
export FILEX_REF53="<...>/scratchpad/REF53"

python bench/salidas-fidelidad-n/regresion_53_n.py --antes
python bench/salidas-fidelidad-n/regresion_53_n.py
python bench/salidas-fidelidad-n/regresion_53_n.py --diff

python bench/salidas-fidelidad-n/a7_repro_n.py        # reproducir a N16
python bench/salidas-fidelidad-n/a7_corr_ancho.py     # sacarlo de su corpus
python bench/salidas-fidelidad-n/a7_rejilla.py        # la rejilla de decisión
python bench/salidas-fidelidad-n/a7_grafo.py          # sin numpy y sin alinear
python bench/salidas-fidelidad-n/a7_coste_grafo.py    # el coste, con su control
python bench/salidas-fidelidad-n/a7_ciego_opus.py     # lo aplicado
python bench/salidas-fidelidad-n/sonda_destino_dir.py # N19 y N20
python bench/salidas-fidelidad-n/huella_impacto.py    # ¿caduca? no

python -m pytest pruebas -q
```
