# Timing between file detection and moving the output

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/ventana-antes-del-move.md)

**Agent Y · 2026-08-28 · row N12** Files: `filex/nucleo.py`, `pruebas/test_cerrojo.py`, `bench/salidas-ventana/`.

---

## 0. What we need to know, in six lines

1. **The window exists and is NOT microseconds: 681,4 μs of median** (n=15, clean witnesses; tour 451,6–1 148,2 μs between cells **×34 the detection itself**, which costs 20,2 μs on a non-tariff.
2. **Reproduced between truth processes: 12 of 12 cells** with
   `la_ventana_se_abrio = true` they're done with FileX back `ok` about another's file **without any synchronization hook, 5 of 40**: the window doesn't make the harness.
3. **The remedy he proposed `bench/cerrojo-de-maquina.md` §6.3 —`FILE_SHARE_NONE` by `ctypes`— it works and it's expensive.** With that open handle the third one makes
   **0 openings in 12 393 attempts**… **and my own `os.replace` also fails with `WinError 5`**. To remain the handle compels to write through it, that is to convert a `rename` in a full copy.
4. **What closes the window is not having it: `os.replace` instead of
   `shutil.move`.** About the same state, `shutil.move` **PISA** (4 014 B → 13 516 (b) and `os.replace` **she refuses** leaving the file intact. Detection and action become **same call from the system**.
5. **It doesn't cost: PAGA.** About a destination that already exists, `mover_a_destino` costs
   **556,5 µs** compared with the **10 041,1 µs** of `shutil.move`: **×18,0 faster**, because `shutil.move` I was falling `copy2`. Crossing volumes costs **+712,3 µs** (+7,7 %), the 0,18 % of a conversion.
6. **And there's a side effect that I didn't expect and that's the secondary find:** with the `move` safe insurance, **FileX protects the third party even if the detection is off**. A test of the previous cast got red for that and it had to be turned off **two** variables to continue reproducing the historical failure.

Suite: **256 passed, 6 skipped** *(base 251 + 6; +4 of `VentanaAntesDelMove` and +1 of `TerceroQueNoCoopera`. **Zero movements in the 251 previous**, except one that got red and updated — and the motive is the finding of §7)*.

**And with the time it was sober, N16 — only measurement, without touching
`filex/verificador.py`:** the blind spot A7 a bitrate low **closes in whole**, but not with the signal that the slope proposed —`corr(Rsal,Lent) − corr(Rsal,Rent)`— **it doesn't separate** (hollow −0,7983); the simple term **`corr(Rsal, Rent)` yes**, in the **nine** rates, with a threshold plateau **0,008 to 0,13** in the one that catches **27 of 27 with 0 false positives of
45**, compared with the **9 of 27** that catches A7 today **183,1 ms** where A7 I'm already on the job **364,0**. Details in §8 bis.

---

## 1. Where the line came from, and what exactly did it say

`bench/cerrojo-de-maquina.md` §6, point 3:

> **Detection is an INSTANT, not a surveillance.** Between the `os.replace(p,p)` and the `shutil.move` there is a window. It has been done as narrow as you can — it is the two following lines— but it is not zero, and whoever comes into that pisa window equals. **Close it completely would require the opening of the destination
> `FILE_SHARE_NONE` and write through that handle**, that in Python you can not without `ctypes` and `msvcrt.open_osfhandle`. **PENDING, declared.**

Two agents had her assigned and none of them came **measure before fixing**, and he warned that he could shrink when he measured it, like N4 and N5. **It's not getting any more.** What has fallen is the proposed remedy.

---

## 2. The window exists, and lasts 681,4 µs — **MEASURED**

`bench/salidas-ventana/medir_ventana.py --modo A`. No third and no hook:
only two watches, one when the final detection returns and another when the movement ends. n=15 for batch, clean witnesses in both.

| Batch | median | min | p90 | max | witnesses |
|---|---:|---:|---:|---:|---|
| **before** (`shutil.move`, `FILEX_MOVE_SEGURO=0`) | **681,4 µs** | 471,4 | 996,1 | 1 148,2 | drift 0,81 · process 36,6→42,4 ms · `limpia` |
| **after** (`os.replace`) | 556,6 µs | 423,7 | 811,8 | 971,6 | drift 0,87 · process 38,1→41,4 ms · `limpia` |

A previous n-size=12 returned **498,0 µs**; the absolute numbers of different tandas are not comparable, so what is published is the **order of magnitude: half millisecond long**, not microseconds.

**Against what is compared.** `bench/cerrojo-de-maquina.md` §7 publishes detection in **20,2 µs** (absentee destination) and **138,7 µs** (this batch, with the same primitives, gives **26,6** and **193,4 µs**: same regime, something more loaded. **The window is ×34 the detection that precedes it.**

### 2.1 The watch is almost taken forward by the measure — **MEASURED**

The first time he used `time.time_ns()`, which is the obvious to compare two processes, and published a median **~1,00 ms** with cells **exactly 0 ns** and of **1 000 100 ns**. It wasn't the code: **`time.get_clock_info('time').resolution` applies 0,015625 s on this machine**, I mean a tick **15,625 ms**. The size of the tic was being measured.

What is worth, and **is probe in execution, not deducted**:
`time.perf_counter_ns()` in Windows is `QueryPerformanceCounter` **raw** —with
`QPF = 10 000 000` measured, `perf_counter_ns() − QPC×100 = 600 ns`, which is the time between the two calls—so **is comparable between processes** even if the documentation only guarantees it within one. Resolution: 100 ns.

---

## 3. The mechanism, probed without a single race — **MEASURED**

`sonda_mecanismo.py` → `sonda_mecanismo.json`. All states are built by hand, as in `bench/contenedor-parar.md` §1: here you won't win any race.

| | Question | Answer |
|---|---|---|
| **M1** | `shutil.move` about a destiny that exists, does it `rename`? | **No.** `os.rename` flaws with `FileExistsError`/**`WinError 183`** and `shutil` falls `copy2`: the fate of 4 014 B goes by to be worth 1 000 B. Confirm the pitfall 33. |
| **M2** | `shutil.move` to the destination **open by a third party** | **PISO.** 4 014 B → **13 516 B**, which are the exact numbers of the milestone 7 reproduced by another route. |
| **M3** | `os.replace(origen, destino)` in **that same state** | **He refused**, `PermissionError` / **`WinError 5`**, and the third party file **remained 4 014 B**. |
| **M4** | `os.replace` of `C:` to `D:` | Failure with **`WinError 17`**, that comes as **`errno.EXDEV` (18)**. Distinguished from "occupied", which is `EACCES` (13). |
| **M5** | `CreateFileW` with `dwShareMode = 0` | **Get the handle** (`GetLastError = 0`) and **excludes the third party completely: 0 openings in 12 393 attempts**. **But it also excludes me:** with the open handle, `os.replace` on that fate `WinError 5` and `shutil.move` gives `Errno 13`. |

**M5 that's what the slope is refuteing.** `FILE_SHARE_NONE` it's not a lock that's put next to the `move`: it's a lock that's a **prevents** the `move`. To use it you have to open the destination at first and **to turn the content through the handle**, which (a) replaces a `rename` by a copy always, and (b) creates the target file — empty— **before** to know whether conversion will succeed.

M3 he says it's not necessary. **`os.replace` it's already the `os.replace(p,p)` of the pitfall 27 and the movement at once.** There are no “between” where to sneak in because there are no two calls.

---

## 4. Reproduction between processes, with `la_ventana_se_abrio` per cell — **MEASURED**

Pitfall 38 says a race harness that doesn't check if the condition is given goes green without trying anything. Each cell records the clock **of the third** —another process—and compares it to the interval `[detección, fin del movimiento]` **of the converter**. That's what the common clock demands §2.1.

Two scenarios, because they're not the same fault:

* **E1 — destination AUSENTE**, the normal case of a converter. Detection says “free” rightly and the third **create** the file inside the window.
* **E2 — and free.** The detection says "free" rightly and the third is correct **open it** inside the window.

### 4.1 Mode B — with sentinel (the race made)

The hook releases the third just when the detection has said "free". All the stitching, n=12, clean witnesses.

| Batch | `la_ventana_se_abrio` | hit them | FileX verdicts |
|---|---:|---:|---|
| **E2 before** (`shutil.move`) | **12 / 12** | **12** | 12 × `ok_parcial` |
| **E2 after** (`os.replace`) | **12 / 12** | **0** | 12 × `fallo` |
| **E1 before** | **12 / 12** | **12** | 12 × `ok_parcial` |
| **E1 after** | **12 / 12** | **0** | 12 × `fallo` |

In the four sodas **the condition was given in the 12 cells**, so the two of them "after" are a zero meaning something. And in the ones of "after" the third file was left **intact 4 014 B, with his head `TTTT`**, cell.

### 4.2 Mode C — hammer, without any hook (control)

A third party that hits the destination in loop with 2 ms of pause, without knowing anything about FileX. n=40.

| Batch | `la_ventana_se_abrio` | hit them |
|---|---:|---:|
| **before** | **5 / 40** | **5 of 5** |
| **after** | **0 / 40** | 0 |

**The 5 of “before” are what makes B honest: the window does not make it.** The 5/40 is consistent with the clock — the window occupies ~0,68 ms of each ~2,3 ms hammer cycle, and only counts if it falls out of the instant of detection—.

**The 0/40 from "after" does not prove the arrangement**, and saying it's half the job:
are zero cells in which the condition was given, exactly the pitfall 38. What he does say is that **the window was shrinking** by disappearing `copy2`. The test of settlement is §4.1, where the condition was given 12 of 12.

---

## 5. The arrangement, and what it costs — **MEASURED, isolated piece**

`filex/nucleo.py::mover_a_destino`, call from `_un_salto` instead of
`DirectorioDeTrabajo.recoger`:

1. `os.makedirs(dir_destino, exist_ok=True)`;
2. **`os.replace(origen, destino)`** — and it is the one who decides;
3. if and only if the `errno` is **`EXDEV`**, copy to a temporary
   `.filex-<uuid>.parcial` **in the destination directory** and do it again
   `os.replace` about him;
4. `FileNotFoundError` **it's allowed to pass as** — «is not "you can't" (pitfall) 43), and here “is not” would be our fault, not an occupier;
5. any other `OSError` becomes `DestinoOcupado`, that `_un_salto` translates to the same `fallo` and the same reason that the detection was already back.

`FILEX_MOVE_SEGURO=0` returns the `shutil.move` for the same reason that they exist `FILEX_CERROJO_DESTINO` and `FILEX_CERROJO_MUTEX`: measure the before and after inside the same batch, and that a test may fail by the fault that it says cover. **The defect is the insurance**, and there's a test that checks on a clean interpreter.

### 5.1 The cost

`coste_move.py`, n = 1 500 by row (400 cross-volume), load 17 530 B — the actual output size `png→webp` of the corpus. Clean batch: derivative **1,01**, process witness **35,7 → 28,9 ms**. **Nothing is measured by difference** (pitfall 36):
each row cronometra its operation and the source file is manufactured outside the clock.

| Operation | median | p90 |
|---|---:|---:|
| `os.replace` target **absent** (volume) | 312,3 µs | 403,5 |
| `os.replace` target **existing** (volume) | 382,0 µs | 486,9 |
| `shutil.move` target **absent** (volume) | 365,6 µs | 509,6 |
| **`shutil.move` existing** (falls `copy2`) | **10 041,1 µs** | 12 158,6 |
| `mover_a_destino` **crossing volume** | 9 994,4 µs | 11 826,9 |
| `shutil.move` **crossing volume** | 9 282,1 µs | 10 725,8 |
| **`mover_a_destino` absentee destination** (volume) | **470,5 µs** | 579,5 |
| **`mover_a_destino` existing** (volume) | **556,5 µs** | 725,1 |
| *control* — detection, absentee destination | 26,6 µs | 43,7 |
| *control* — detection, existing destination | 193,4 µs | 245,8 |
| *control* — `os.makedirs(exist_ok=True)` | 136,5 µs | 198,9 |

**How you read, without subtracting anything:**

* **Overwrite a destination that already exists: 556,5 μs versus 10 041,1. ×18,0 in favour of the settlement.** It is not a searched optimization: it is that the path before copying 17 KB where now renames.
* **Fate absent: 470,5 µs**, compared with the 365,6 of the `shutil.move` **more** the 136,5 of the `makedirs` that `recoger` it was the same — that is to say, **502,1 μs of equivalent work**. The difference falls into the ground ±70 μs of the pitfall 36, so the honest thing is **«without measurable difference»**, no «−31,6 µs».
* **Crossing volume there is a real charge: +712,3 µs (+7,7 %)**, that's the one
  `os.replace` on the temporary, on the conversion `png→webp` of 391,5 already published, that's the **0,18 %**. The whole lock costs 1 169,7 µs (0,319 %); the arrangement goes up to him **~1 882 μs, the 0,48 %**, and only when the disposable and the destination are on different disks.

### 5.2 A data from the harness that almost cost a fake publication

The first pass of `coste_move.py` I reused the same destination names between rows, so from the second **the fate already existed** and the ranks “AUSENTE” were the way of “EXISTANT”»: `shutil.move` I was going out **10 137,5 µs** in a `rename` that was not such:
*«`os.replace` is 32× faster than `shutil.move`»*. This is pitfall 38 in measurement version: **the harness wasn't in the state that said**.

---

## 6. What NOT Covers — No Decorators

1. **The third one you write and CLOSE in the window.** `os.replace` a destination that exists and that no one has open — **has to**, because that is exactly overwriting a legitimate destiny. From within the process the two cases are indistinguishable. *(Only `FILE_SHARE_NONE` from the beginning of the conversion would cover it, at the price of §3 M5 and to create the destiny before
   know if the conversion goes well.)*
2. **POSIX.** There `os.replace` overwrite even if the file is open, just like before: **detection remains unexistent** (`cerrojo-de-maquina.md` §6.5, nuanced by the pitfall 45). What POSIX **yes, he does** is the **atomicity**: there's never a destination left to write. **PENDING to measure there.**
3. **A LECTOR is still enough to refuse.** The false positive of the pitfall 33 it does not improve or worsen: it is the same primitive, and `WinError 5` he doesn't distinguish who's got the handle or what for.
4. **After writing.** What happens to the output a millisecond later remains unbelievable from this lock (point 7 of the N-b list).
5. **If fate is an existing DIRECTORY**, `shutil.move` placed the output inside and `os.replace` she refuses. **It's a behavior change** and to refuse is the right thing — no one asked for that route — but it comes wrapped in
   `DestinoOcupado`, so the reason the customer sees says “another process has opened that route” and **it's false in that case**. **PENDING**, and it's the pitfall 44:
   a message that promises something that has not happened.
6. **`DirectorioDeTrabajo.recoger` it's still in existence and no one calls it in production.** It's not touched because `filex/trabajo.py` is another cast;
   who inherits it has to decide whether to erase it or rewrite it
   `mover_a_destino`, because **today is a public function that stands in silence**.

---

## 7. The suite, test

**256 passed, 6 skipped** (base: 251 + 6). The five new tests are from
`pruebas/test_cerrojo.py`, which is a file of this cast.

**+4 new test**, in `pruebas/test_cerrojo.py::VentanaAntesDelMove`:

| Test | What a check |
|---|---|
| `test_con_shutil_move_el_tercero_de_la_ventana_es_atropellado` | The failure, between two truth processes, with `FILEX_MOVE_SEGURO=0`. **Fails if the arrangement is set and the variable is not shut down**, that is what makes it a test of failure. |
| `test_con_os_replace_filex_se_niega_y_no_lo_toca` | The settlement: `fallo`, correct motive and the third party file **intact 4 014 B**. **This is the one that gets red if it's reversed `mover_a_destino`.** |
| `test_el_move_seguro_es_el_defecto` | In a clean interpreter without the variable, `_move_seguro()` is `True`. |
| `test_cruzar_volumen_no_se_confunde_con_ocupado` | The way `EXDEV`: move, erase the origin and **he doesn't leave the `.parcial`**. Steps if there are no two volumes by hand. |

**Checked that they fail without the arrangement, not of course.** With `_move_seguro()` forced `False` —I mean, reversing `mover_a_destino` to `shutil.move`— the suite responds **`2 failed, 1 passed`**:
`VentanaAntesDelMove::test_con_os_replace_filex_se_niega_y_no_lo_toca` falls with
`AssertionError: True is not false` (FileX returned `ok`) and with him
`TerceroQueNoCoopera::test_aun_sin_deteccion_el_move_seguro_protege_al_tercero`.
`test_cruzar_volumen_no_se_confunde_con_ocupado` it's still happening, because the way `EXDEV` works on both versions.

The first two **check `la_ventana_se_abrio` before looking at the result**, and that field produces it the process of converting, not the arne father. Without that check, the second would pass the same if the third had never arrived.

**The test makes the window on purpose, and we have to say it:** the hook waits for the third party acuse before following. The real window is closed 12 of 12 times without waiting for anything (§4.1), but **a regression test cannot depend on successful career**. Measurement does not carry that wait; the test does.

**+1 new test and 1 movement**, in `TerceroQueNoCoopera`:

* `test_sin_deteccion_filex_pisa_el_fichero_de_un_tercero` **he got ROJA** under the post arrangement: `FILEX_CERROJO_DESTINO=proceso` and I expected FileX to step on, and **`os.replace` it refuses even if the detection is off**. It's been updated to shut down **both** half (`FILEX_MOVE_SEGURO=0`). It's my file, so it's up here.
* And it's added `test_aun_sin_deteccion_el_move_seguro_protege_al_tercero`, that fixes that finding: **the two halves are no longer independent.** Pre-detection stops being the only defense and becomes **A shortcut** —save 250 ms of conversion and, crossing volumes, a whole copy. It has been left for that, not for redundancy.

**No test of a foreign file moved.**

**The probe's print didn't move** — proven, not of course:
`sondeo.diagnostico()` returns `{"sin_huella": [], "caducados": {}, "build_distinto": []}` on the 215 before and after. `nucleo.py` does not enter any of the three components.

---

## 8. What opens this

1. **POSIX: measure whether atomicity is enough.** `os.replace` there he doesn't detect, but he never leaves a destination halfway. **PENDING**, and `cerrojo.abierto_por_un_tercero(..., barrido_proc=True)` it already exists for anyone who wants to pay 3 679,8 µs.
2. **The case “writes and closes inside the window» (§6.1) has no cheap defense.** Before writing one, you should measure whether it ever happens outside a harness: it is a third party that opens, writes and closes a file in less than half millisecond.
3. **The false motive of §6.5.** Separate “destiny is a directory” of “there is an occupier” costs `os.path.isdir` (~30 μs) and fixes a message that lies today. It is small and it is from this file.
4. **`DirectorioDeTrabajo.recoger` it's public code that goes silently** and no one calls him anymore.

---

## 8 bis. N16 — the blind spot A7 a bitrate low: **the signal exists, and it is not the proposal**

*(Pure Meditation. **It's not touched `filex/verificador.py`**, what follows is a proposal with its numbers, not a change.)*

`bench/contrato-familia-resvg.md` §2.5 left the blind spot measured — below 48 kb/s Opus fills the silent channel with one copy of the other and A7, that looks RMS per channel, can't think; a 32 kb/s fault **1,03 dB**— and its slope 2 proposed
*«compare the CORRELATION between input and output channels.»*

`bench/salidas-ventana/a7_bitrate_bajo.py`: **90 cells**, 5 sources × 9 rates × 2 class, all determinists.

### 8bis.1 The slope hypothesis falls — **MEASURED**

The natural form of the proposal is the **cross-experience**: if the right was lost and Opus filled it by copying the left, the right of the output should be looked like the **left** of the entrance.

    advantage = corr(Rsal, Lent) − corr(Rsal)

**It doesn't separate anything:** bad `[−0,0001 , 1,0266]`, good in `[−1,0414 , 0,7982]`,
**hollow −0,7983**. The motive is the pitfall 50 again: at low rate **Opus collapses the stereo to monkey also in good conversion**, so `Rsal ≈ Lsal ≈ Lent` in both classes and the term crossed rises in the two.

The other two "obvious" signals are also not: "Is the output mono?» (`RMS(L−R)` compared with the mixture) da **hollow −∞**, and `corr(Lsal, Rsal)` gives **−0,9963**.

### 8bis.2 What does separate is the term SIMPLE — **MEASURED**

**`corr(Rsal, Rent)` dry**, with the output aligned to the entrance:

| Rate | worst MALA | better BUENA | hollow | A7 today |
|---|---:|---:|---:|---|
| 6k | +0,0029 | +0,1341 | **+0,1312** | 0 / 3 |
| 8k | +0,0059 | +0,1552 | **+0,1493** | 0 / 3 |
| 12k | +0,0054 | +0,1653 | **+0,1599** | 0 / 3 |
| 16k | +0,0048 | +0,1706 | **+0,1658** | 0 / 3 |
| 24k | +0,0069 | +0,7625 | **+0,7556** | 0 / 3 |
| 32k | +0,0009 | +0,9661 | **+0,9652** | 0 / 3 |
| 48k | +0,0048 | +0,9735 | +0,9687 | 3 / 3 |
| 64k | +0,0051 | +0,9954 | +0,9903 | 3 / 3 |
| 96k | +0,0044 | +0,9976 | +0,9932 | 3 / 3 |

**Nine rates separate.** A7 today catches **9 of 27**; the signal, **27 of 27**.

**The plateau, tabulated before choosing the threshold** (pitfall 51):

| Umbral | catch | false positives |
|---:|---:|---:|
| < 0,002 | 15 / 27 | 0 / 45 |
| < 0,005 | 23 / 27 | 0 / 45 |
| **< 0,008 … < 0,13** | **27 / 27** | **0 / 45** |
| < 0,15 | 27 / 27 | 1 / 45 |
| < 0,20 | 27 / 27 | 4 / 45 |
| < 0,70 | 27 / 27 | 12 / 45 |

The plateau is coming from **0,008 to 0,13** and it's flat, the bottom edge is a hair of the worst bad case (0,0069), so **the value to be proposed is 0,05** —near the geometric center of the plateau, √(0,008 × 0,13) ≈ 0,032— and not its edge: here “the edge of the lower plateau” of the pitfall 51 I would leave **1,4 dB** and the center leaves a factor **×7**.

### 8bis.3 The third class that was not in the statement

Of the 90 cells, 45 they're good, **27 they're bad that they're giving up something** and **18 they're bad. They're not losing anything**: if the two channels of the entrance were already equal, filling the right with a copy of the left does not destroy information. Counting them as "bad" would invent a singlepe that does not exist, so they separate themselves by
`corr(Lent,Rent) < 0,90`, it's a data **of the entrance** and therefore known before judging the output.

The signal is on **8 of those 18**, and **are not false positives**: it's the ones that ≥32 kb/s, where the right channel actually comes out mute (**−77,75 to −300,22 dBFS**). A7 already catches 6 of the 8; the 2 that eslayers him is just the ones of **32 kb/s**, that is
**the case that failed 1,03 dB**. The signal closes it **without touching the threshold −80 dBFS**, the objection to the original report.

### 8bis.4 The cost — **MEASURED, isolated piece**, on 8,0 s from stereo to 48 kHz

`a7_coste_senal.py`, n=15 by row, clean batch (derive 1,09, process witness 29,9 → 30,1 ms).

| Trozo | median | p90 |
|---|---:|---:|
| decode the SIGN to PCM | 69,75 ms | 77,83 |
| decode the LIFE to PCM | 54,60 ms | 57,27 |
| **align by FFT + 3 correlations** | **58,72 ms** | 73,04 |
| *(aligning with brute force, the harness)* | *1 813,69 ms* | 1 862,30 |
| *control* — `astats` from the entrance (what A7 today) | 102,78 ms | 108,20 |
| *control* — `astats` from the output (what A7 today) | 261,26 ms | 276,84 |

**The two readings, and you have to give the two:**

* **If you're ADD** to what A7 today: **+183,1 ms** on the 364,0 that already spends, a **+50,3 %** of the rule.
* **If you're in trouble** to both of us `astats` —the RMS per channel departs from the same PCM that you have to decode the same—: **183,1 ms compared with 364,0. Half.** This is the proposal.

### 8bis.5 Two notices, and the second almost tomb the result

1. **The only stereo file in the corpus is practically mono.**
   `corpus/audio/habla_jfk.flac` has **`corr(L,R) = 0,9997`**; the other four are monkeys. **A7 it's never been calibrated against a real stereo**, and the four uneven channels of this batch had to be manufactured.
   This is pitfall 50 in the form of a corpus: if you do not vary the entrance, measure your entry.
2. **The first time it was concluded that a 6 and 8 kb/s There was no sign, and it was of the harness.** The lineup by sweep to **step 8** the optimal one steps: on the same pair returns the 0 where the FFT returns −2, and with that disfase the correlation of a good output rises from **0,9415 to 0,9718**. Round the alignment **underestimates only the good side**, that is just the one that fixes the gap: with step 8, 6k and 8k were out of flaps (−0,0165 and −0,0191) and the holder
   was going to be *«the blind spot is reduced from six to two rates»*. With the correct alignment **closes in whole**. The positive control that uncovered him is in
   `a7_coste_senal.json`.

### 8bis.6 What hasn't been measured

* **Other codecs.** All this is `libopus`. A MP3 or a low-rate AAC can do something else (`joint stereo` it's not the same thing as Opus's monkey collapse).
* **Real sources of uneven channels.** The four are made by the harness; the corpus has none (flavored) 1).
* **The lost IZQUIERDO channel**, and the tracks beyond the 0 — which is the slope 3 of the original report and remains the same.
* **What happens when the order changes the energy on purpose.** A7 already withdrawn in that case (`_A7_PEDIDO_MUEVE_ENERGIA`) and the signal would have to be removed the same.

---

## 9. Proposals for `CLAUDE.md` — **NOT APPLIED** (they go to the END, never in the middle)

> **62. The CHAIRPERSON of the instrument can be thicker than the effect, and then what you publish is the grid — MEASURED, twice on the same day** (`bench/ventana-antes-del-move.md` §2.1 and §8bis.5).
>
> * **The watch.** `time.time_ns()` is the obvious to compare two processes and **on this machine has a 15,625 ms** (`time.get_clock_info('time') .resolution`). Mid-a half-millisecond window returned cells
>   **0 ns** and of **1 000 100 ns**, and the first last published «~1 ms of median", which was the size of the tic and not the window.
>   `time.perf_counter_ns()` gives 100 ns and **in Windows is
>   `QueryPerformanceCounter` raw, without origin by process** —probed:
>   `perf_counter_ns() − QPC×100 = 600 ns` with `QPF = 10 MHz`—, so **yes, it serves between processes** even if the documentation only guarantees it within one.
> * **The alignment.** Find the gap between two audios with a sweep to
>   **step 8** the optimal one is jumped: where a FFT da −2 samples, the sweep gives 0, and the correlation of a BUENA low conversion **0,9718 to 0,9415**. As the mistake only tightens the good side, **made a single-handed,** and the conclusion was to be “a 6 and 8 kb/s no signal».
>
> **Before chronometing or correlating, ask your instrument for its resolution and match it with the effect you seek.** `get_clock_info` says it and it costs nothing; for the rest, measure the fine version once as positive control — if it gives another number, the thick was not the same measure.

> **63. `os.replace` is not «`os.rename` which overwrites": it is DETECTION and ACTION in a single call, and therefore leaves no window — MEASURED** (same as above §3).
> The project already knew that `os.replace(p, p)` is the only real lock in Windows (pitfall 27) and that `shutil.move` about an existing destination falls to `copy2` and piss (pitfall 33). **The missing consequence is that they are the same primitive**: if the final movement is made with `os.replace(origen, destino)`, the occupant stops him with `WinError 5` and there are no “between stocks” where to go — 12 of 12 cells
> with the open window passed from 12 hits to 0. **And above it is ×18,0 faster** to overwrite, because the way before I copied. **When a defense consists of “comprove and then act”, it seeks the call of the system that does both things before writing a lock around.**

> **64. A lock that excludes everyone excludes you, and the price is not in the lock but in what forces you to do afterwards — MEASURED** (same as above §3 M5). `CreateFileW` with `dwShareMode = 0` on the fate of the third party
> **0 openings of 12 393 attempts**, that is exactly what was asked of him; but with that open handle **`os.replace` and `shutil.move` of the owner
> `WinError 5`**, so the only way to use it is **to dump the content through it** — a `rename` converted into a copy, and a fate created empty before knowing if the operation is going to work well. **A slope that proposes a mechanism carries within a cost that no one has measured: probate it before inheriting it, because the good remedy may be another and cheaper.**

> **65. Close the window of a defense can make the other half redundant, and that is seen because a VIEJA test gets red — MEASURED** (same as above §7). With the
> `move` atomic position, `test_sin_deteccion_filex_pisa_el_fichero_de_un_tercero` —that turned off detection to reproduce the historical fault— **he stopped being able to reproduce it**: we need the **two** variables. It was not a remending of the harness: it was the warning that the previous detection has gone from being the only defense to being **A shortcut** (save 250 ms of conversion and, crossing volumes,
> a full copy). **When a test documenting an old fault gets green alone, don't relax it: ask yourself what new defense is covering it and write it down.**

---

## 10. Files

| File | Description |
|---|---|
| `filex/nucleo.py` | `mover_a_destino`, `DestinoOcupado`, `_move_seguro`, and the call in `_un_salto`. |
| `pruebas/test_cerrojo.py` | `VentanaAntesDelMove` (4) + `test_aun_sin_deteccion...` (1); `TerceroQueNoCoopera` updated. |
| `bench/salidas-ventana/MANIFIESTO.md` | The exact orders that reproduce all of this. |
| `bench/salidas-ventana/*.py` | N12: `tercero.py`, `sonda_mecanismo.py`, `medir_ventana.py`, `coste_move.py`. N16: `a7_bitrate_bajo.py`, `a7_coste_senal.py`. |
| `bench/salidas-ventana/*.json` · `logs/` | The outputs. All text; the binaries live in disposable that are deleted. |
