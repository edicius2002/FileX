# Folder watching outside Windows and incomplete files

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/watcher-y-desechables.md)

**Agent U · 28/08 · N4, N5 and N14.** Suite: **213 passed, 6 skipped** (coming from 194 + 6; +19 testing, zero movement in existing ones: `{'real': 210, 'nominal': 5}`, `caducados = {}`.

---

## 0. What we need to know, in seven lines

1. **In POSIX YES there is equivalent of `os.replace(p,p)`, and the milestone 7 he gave it to nonexistent without looking.** `/proc/<pid>/fd` it's five states for the
   **5,6 ms**; `lsof` costs **110,6** and `fuser` **40,0**. — §1
2. **Cooperative locks are not worth here, and there is a need for positive control to say it:** `flock` just see the writer who takes `flock`, and **in tmpfs
   `lockf` he doesn't see the one who has the `flock`** while in DrvFs, yes. Semantics **depends on the file system**. — §1.1
3. **Observation doesn't cross Windows↔WSL2 in no direction**, with positive control in both of us WSL2 it's invisible to him
   `os.replace(p,p)` Windows. — §1.4
4. **The slope of the milestone 7 half refuted and half confirmed.** A truncated WAV **no** «becomes so richly”: 5 conversions on incomplete input gave `fallo`, and what catches them is the **duration**. — §2.3
5. **And the residue exists, and it is a concrete format: a MP3 without header Xing truncated 50 % returns `ok`, verdict `ok`**, with 4,02 s of entry and 4,02 s output. The variable is not “checking summaries”: it is **or deducted**. — §2.4
6. **A `taskkill /F` leaves a disposable for conversion to flight, and in the
   `%TEMP%` of this machine 978 of them with 211,8 MiB.** The sweep takes them away knowing if the owner lives, **without asking about PID**. — §3
7. **And the sweep had a hole of its own that found the first cell:**
   `cerrojo.directorio()` his name is `filex-destinos` and **starts with the same prefix**. The first version would have erased it whole. — §3.3

---

## 1. N4 — the watcher lock in POSIX — **MEASURED**

The milestone 7 left written, in `filex/watcher.py` and in `hito7-superficies.md` §3.2:

> **In POSIX this lock does not exist** —a `rename` about an open file is legal—and `_estable_en_disco` returns `True` instead of inventing a defense. **Measuring it in Linux is PENDING**.

The first half is true and now is measured. **The second is fake**: that the primitive Windows will not serve does not mean that there is none.

Measured on **WSL2 Ubuntu, kernel 6.18.33.2-microsoft-standard-WSL2, Python 3.14.4**, uid 1000. Sonda: `bench/salidas-watcher/sonda_posix.py`;
results `posix_tmpfs.json` (tmpfs) and `posix_drvfs.json` (DrvFs on
`/mnt/d`). Tandas tagged `limpia` both.

### 1.1 Seven primitives × five states, about tmpfs

| primitive | Hold still | B writing | C only read | D already closed | E writes **with `flock`** |
|---|---|---|---|---|---|
| `os.replace(p,p)` | free | **free** | free | free | **free** |
| `open(p,'rb')` | free | free | free | free | free |
| `fcntl.flock` | free | **free** | free | free | **busy** |
| `fcntl.lockf` | free | free | free | free | **free** |
| `/proc/*/fd` | free | **busy** | **busy** | free | **busy** |
| `lsof -t` | free | busy | busy | free | busy |
| `fuser` | free | busy | busy | free | busy |

The real thing is `ocupado` in B, C and E; `libre` in A and D. **Five states are closed `/proc`, `lsof` and `fuser`. Don't get any of the other four.**

Three readings:

* **`os.replace(p,p)` gives `libre` in the five.** What in Windows is *the only real lock* confirmed, and no longer by deduction.
* **`flock` is cooperative, and positive control is what it says.** Column E exists precisely for that: without a writer taking the `flock`, a «`flock` does not detect anything” would mean *«it doesn't work»* or *«nobody used it»*, and they're different things, it's the third lesson in the pitfall 36.
* **`lockf` he doesn't see the one who has the `flock`** — in Linux are two separate enclosure spaces — **and in DrvFs you see it** (`posix_drvfs.json`, same row, `ocupado`). **Semantics of a cooperative lock depends on the file system**, that is another reason to sound and not deduce.

### 1.2 The cost, and why `/proc` and no `lsof`

Medium of n=11, same batch, still file:

| primitive | tmpfs | DrvFs (`/mnt/d`) |
|---|---:|---:|
| `os.replace(p,p)` | 0,0034 ms | 1,5855 ms |
| `open(p,'rb')` | 0,0170 ms | 3,4187 ms |
| `fcntl.flock` | 0,0044 ms | 2,5285 ms |
| `fcntl.lockf` | 0,0059 ms | 2,5413 ms |
| **`/proc/*/fd`** | **5,6181 ms** | **7,2105 ms** |
| `lsof -t` | 110,6187 ms | 110,2583 ms |
| `fuser` | 40,0320 ms | 44,4511 ms |

**`/proc` is ×19,7 cheaper than `lsof` and ×7,1 that `fuser`**, and also **not depending on whether they are installed**. Pays with comparison in Windows: the
`os.replace(p,p)` costs **128–179 µs** (§2.6), so the POSIX defense is
**×31–44 more face** that of Windows. It is paid once per file **already mature** —the check goes after `estables` probes—not by probing or by file seen.

### 1.3 What NOT Covers — The Roof of the Method

**51 of 96 `/proc/<pid>/fd` are readable** for this user; **45 no**. A writer of **other user** or of `root` is **invisible**, and on Windows
`os.replace(p,p)` he sees them all. **The POSIX defense is not equivalent: it is strictly weaker**, and this is the little brother of the pitfall 31 —what you can't see can't be automated—.

And he inherits the enlargement of the pitfall 27 that did N-b: **does not distinguish a LECTOR from a SCRITOR**. Column C teaches it: a child who only does
`open(p,'rb')` returns `ocupado` in `/proc`, in `lsof` and in `fuser`. It is a possible false positive and is accepted knowingly, with the same argument as there:
delay costs a probe; turning to half costs the output.

### 1.4 The Windows Crossing ↔ WSL2 — **with positive control in the two directions**

P measured that **the lock** this is another question—one is of exclusion, the other of observation—and you cannot deduce from that.
`bench/salidas-watcher/cruce_win.py`, on the **same file** in `/mnt/d`:

| fork | who looks at | result |
|---|---|---|
| **Windows** | Windows | **`os.replace` → busy, WinError 32** ← positive control |
| **Windows** | WSL2 | **free in the seven primitives** |
| **WSL2** | WSL2 | **`/proc`, `lsof`, `fuser` → busy** ← positive control |
| **WSL2** | Windows | **`os.replace` → free** |

**He doesn't cross in any direction**, and the two positive controls fired, so the two “no” meant something: **a writer WSL2 is invisible to half DETECTION `filex/nucleo.py`** — the
`destino_ocupado_por_un_tercero` that N-b put to not step on a third party's file **he doesn't see a third party living in the VM**, even if the file is the same for `/mnt/c`.

### 1.5 Implemented

`filex/watcher.py::_tenedores_posix` + the POSIX branch of `_estable_en_disco`.
Compared to **identity** (`st_dev` + `st_ino`), not the text of the link, as well as `filex/nucleo.py::_identidad_destino`. `FILEX_WATCHER_PROC=0` turns it off, so that you can measure the before and after on the same batch.

**The before and after, with the same writer and the same machine:**

```
CON el arreglo:  proc_con_escritor=ocupado  estable_con_escritor=False
SIN el arreglo:  proc_con_escritor=libre    estable_con_escritor=True
(condicion=True en los dos: el tenedor había abierto el fichero y seguía vivo)
```

If you can't look — there's no `/proc`, or the variable shuts it off—back `True` and
**no defense**: the stability of the `stat`, that's what there was.

---

## 2. N5 — «incomplete file» without check-in — **MEASURED**

The slope, with the words of `hito7-superficies.md` §3.3:

> The 5 incomplete conversions of the naive watcher `rc != 0` and verdict
> `fallo` […] **But that's a property of this pair (form, motor), not a guarantee**: a CSV or a truncated WAV become so richly.
> **PENDING**: repeat with an unsubstantiated format.

Sondas: `sonda_incompletos.py` → `incompletos.json`; `sonda_residuo.py` →
`residuo.json`. The two tandas, `limpia`.

### 2.1 The matrix: what each defense detects

Three candidate defenses on three formats and several truncated points. Each cell checks that the file was left with the bytes that were requested (`condicion_ok`), and they all gave `True`.

| format | cutoff | bytes | **coherence declared** | **last line** | **rest 0,6 s** |
|---|---|---:|---|---|---|
| wav | 10 % | 70 567 | **incomplete** | not applicable | complete |
| wav | 50 % | 352 839 | **incomplete** | not applicable | complete |
| wav | 90 % | 635 110 | **incomplete** | not applicable | complete |
| wav | - No, no 1 B | 705 677 | **incomplete** | not applicable | complete |
| wav | complete | 705 678 | complete | not applicable | complete |
| png | 10 / 50 / 90 % / −1 B | … | **incomplete** ×4 | not applicable | complete |
| png | complete | 42 855 | complete | not applicable | complete |
| csv | 10 / 50 / 90 % | … | **sin_declaracion** | **incomplete** | complete |
| csv | **50 % + end line** | 71 263 | **sin_declaracion** | **complete** ⚠ | complete |
| csv | - No, no 1 B | 142 470 | sin_declaracion | incomplete | complete |
| csv | complete | 142 471 | sin_declaracion | complete | complete |

Three conclusions:

* **The coherence declared correct 8 of 8 truncated and 2 of 2 complete** in the formats that declare its length (RIFF and the piece `IEND` includes the difficult case, **just a byte of less**.
* **Rest does not detect AHONE.** It is useful — it is the watcher's (a) defense—but against a truncated file that no longer moves does not say anything, and that's why it takes the (c)).
* **And there's a row with ⚠**: a CSV cut **in an end line** is indistinguishable of one complete for the three defenses. It is the residue of this format, and it was predictable; now it is a number.

### 2.2 False positives — where a defense falls

| case | complete truth? | what the defense says |
|---|---|---|
| Full WAV written **to a pipe** (`ffmpeg -f wav pipe:1`) | **yes** | RIFF declares **4 294 967 295** → **`sin_declaracion`** |
| `corpus/datos/patologico_bom.csv` (line step **inside quotation marks**) | **yes** | naive version «containing commas» → **`incompleto`** ❌ · version with module `csv` → `completo` |
| Complete CSV **without final line step** | **yes** | «last line» → **`incompleto`** ❌ |

The first is the one that compels a clause in the code: **the same `ffmpeg` writes two different headers according to whether the output is desirable**. A non-selectable file cannot re-fille the size and print the filler marker.
Without treating it, the defense would mark *incomplete* an entire and correct file — and it would be, furthermore, a false positive **structural**, not a machine.

The other two are of the defense of "last line", and they weigh in their discard.

### 2.3 The end to end, with the `Vigilante` I really do

A WAV from 705 678 B copied in 16 pieces with a long pause 3,0 s in half — which is the counterpart of the milestone 7—, watcher a 0,3 s of interval, destination
`mp3`. Register **the bytes that had the entrance to attend to it**, not just the result.

| configuration | conversions | **on incomplete entry** | ms wasted | deferred |
|---|---:|---:|---:|---:|
| naive (`estables=1`, without lock, without coherence) | **6** | **5** | 1 422,8 | 0 |
| stability alone (`estables=2`, without lock, without coherence) | **2** | **1** | 123,4 | 0 |
| **`estables=1` + SOLO coherence** | **1** | **0** | 0,0 | **17** |
| the defect of the milestone 7 (`estables=2` + locked) | **1** | **0** | 0,0 | 8 (open) |
| **new defect** (`estables=2` + lock + consistency) | **1** | **0** | 0,0 | 9 (open) |

*(Mandatory balance: the milliseconds are from this batch and the first level witness came out in 699,62 ms versus 32,64 in the end — cold start, pitfall 7. The columns published as a result are discreet: incomplete conversions and entries.)*

Two things:

* **The row 3 is the find.** Consistency declared **alone**, with the most naive configuration of stability and **without locks**, it gives the same as stability + lock **is the only one of the three defenses that is worth the same in Windows and POSIX**, where the (b) is weaker (§1.3).
* **And the 5 bad conversions from the row 1 they gave them 5 `fallo`**, on the occasion
  `A1/V1: la duración cambia más de la tolerancia`. **The slope predicted the opposite for the WAV, and it's fake**: what catches them is not that FFmpeg rejects anything—codifies a truncated WAV without rechishing—but **the RIFF declares a duration that the output no longer has**. It's the project design rule working: *the contract catches the loss when the lost content is declared in metadata*.

### 2.4 ⚠ THE RESIDUTION: the format whose length is deducted

If what saves the WAV is the statement, the right question is not *«has a check amount?»* but it's not a problem **«its length is declared or deducted?»**.
Four inputs to the 50 %, `sonda_residuo.py`:

| input | coherence | FileX `ok` | verdict | sleep. entrance | sleep. output |
|---|---|---|---|---:|---:|
| wav → mp3 (RIFF declares)) | **incomplete** | `False` | failure | 4,00 s | — |
| flac → wav (STREAMINFO declares) | sin_declaracion | `False` | failure | 8,00 s | — |
| mp3 **with Xing** → wav (declared)) | sin_declaracion | `False` | failure | 8,00 s | — |
| **mp3 SIN Xing → wav** | **sin_declaracion** | **`True`** | **`ok`** | **4,02 s** | **4,02 s** |

**A MP3 without header Xing truncated in half passes the entire contract.** And not for anyone's carelessness: their duration **deducts from the file size**, so the file in half is **consistent with oneself** — declares 4,02 s and delivery 4,02 s. There is nothing that does not fit. Half of the audio and the stated consistency, neither the contract, nor the length of the fidelity, are lost.

*(The `mp3` of the corpus **yes** xing brings, so the residue had to be made:
`ffmpeg … -write_xing 0`. Without making it, the conclusion would have been “no residue”, which is exactly the bias of seed of seed `CLAUDE.md` §3.)*

**The family of the residue, declared:**

1. Formats whose length is **deduce** size: MP3/AAC raw without index header, PCM without container, and all concatenable flow.
2. Formats that **they don't declare anything**: CSV, TSV, text, NDJSON. Here the cut in a line end is undetectable by construction (§2.1). *(In this machine the CSV has no destination: `fx.destinos('csv')` returns `[]`, so the watcher doesn't even look at it **today**.)*
3. WAV written to a pipe (§2.2): floating header, no check.

### 2.5 It is implemented, and what was measured and NOT implemented

**Implemented:** `filex/watcher.py::_coherencia_declarada` (RIFF and PNG) as third defense, with `--sin-coherencia` to turn it off.

**Discarded with number: the structure of the last line of the CSV.** Detects 4 of 5 truncated, but: (a) costs **4,07 ms in 142 KB** because it has to stop the file **whole** to respect the quotes — it is O(n), compared with the 0,06 ms O(1) of the other—; (b) da **two false positives measured** (§2.2); and (c) he eslayers just the interesting court. **To measure that something does not compensate is also a
result.**

**And a decision that was not on the order and needed: the PACIENCE.** A defense that postpones is a **perpetual veto** if you have no cap: a truncated file — your writer died — never moves again, never marks in memory, and the watcher will re-sound it forever without ever attending to it
`paciencia=3` (by default) the defence **postpone three mature probes and then let pass**; the verdict keeps giving him the contract, which on the WAV catches him `aplazados_incompletos` and `rendidos` they separate the two things in the log.

### 2.6 The cost, about the real code (not about the copy of the probe)

Medium of n=21, same batch, `limpia`. `coste_defensas.json`:

| file | `_coherencia_declarada` | `_estable_en_disco` | `os.stat` |
|---|---:|---:|---:|
| wav 705 678 B | **60,30 µs** | 128,70 µs | 17,10 µs |
| png 42 855 B | **108,10 µs** | 127,60 µs | 17,70 µs |
| **tif 72 001 016 B** | **58,00 µs** | 179,30 µs | 28,80 µs |
| csv 92 B | 116,10 µs | 154,30 µs | 28,90 µs |

**Declared coherence does not depend on size, and TIFF 72 MB shows it: it is the cheapest cell in the four** (58,0 μs). Lee 64 bytes of head and 12 it's a tail **cheaper than the lock** that was already there, and it is paid once for mature file.

---

## 3. N14 — the disposable R18 that a `taskkill /F` leave it un erased — **MEASURED**

### 3.1 How much is left, and where it accumulates

**Controlled scene** (`sonda_desechables.py`, `%TEMP%` private to not touch the other agent): 5 TIFF conversions 72 MB to `webp`, killed with
`taskkill /F /T` **inside the conversion**. The 5 valid cells — it started, there was disposable with inside content, and **did not get to print your result line**—:

```
matados 5 · celdas válidas 5 · huérfanos 5 · 1 295 160 B
```

**One per flight conversion. No upper limit.**

**And the census of the `%TEMP%` REAL OF THIS Machine** (`censo_temp.py`, **just reading**, 28/08):

| | |
|---|---:|
| total inflows `%TEMP%` | 2 526 |
| **directories `filex-*`** | **978** |
| **bytes** | **222 041 261 (211,8 MiB)** |
| empty / with content | 406 / 561 |
| **maximum** | **0,20 days** |

The elders are 15 batches of batches **17 014 670 B** each with one `salida.webm` inside: **canceled video conversions**. **Almost a thousand disposable and 212 MiB in less than five hours of a round**, and the clock does not stop: between the first measurement and the last, 967 → 978.

### 3.2 Who cleans, and how do you know if the owner lives

`filex/trabajo.py::barrer_huerfanos`, call **once a process** from
`FileX.__init__`. Liveza is known **without asking about PID** (pitfall 31): each
`DirectorioDeTrabajo` take a `cerrojo.Candado` with the name of **your own route**, and that lock **let go of the operating system** when they kill the owner — which is exactly the mechanism that N-b chose for the destination lock, and for the same reason.

| disposable state | what is it done |
|---|---|
| lock **taken** | nothing: the owner lives |
| free lock **and its file exists** | it's erased: the owner **she died** |
| **without** file of lock | it gets deleted only if you have more **24 h** |

The third row is for a `filex` before this or one whose lock was degraded.
She's the only one who decides by age, and the age is deliberately lazy.

**Scene B, with a `filex` I live in the same batch:**

```
mirados 7 · vivos 1 · borrados 6 · 1 295 160 B recuperados · 73,986 ms
el vivo sobrevivió: True
```

**Scene E, negative control:** with `FILEX_BARRER=0`, the orphan **he's still there**.
Without this scene, the B wouldn't prove that whoever wipes is the sweep.

### 3.3 ⚠ A hole of its own, found by the first cell of the probe

`cerrojo.directorio()` is `%TEMP%/filex-destinos`. **Start with it `filex-`.** The first version of `barrer_huerfanos` treated him as a disposable one more, and the first cell of scene A fell because the harness reported his content:

```
A 0 ... desechable_en_vuelo=…\filex-destinos
       contenido=['99047760….lock', 'c8d4769b….lock']
```

**A sweep that takes the locks directory from the whole machine** this is pitfall 26 committed by the remedy itself, about the remedy that protects it. Closed excluding **by identity**, not by name, so that whoever moves `FILEX_CERROJO_DIR` keep protected:
`test_no_toca_el_directorio_de_candados`.

And a second mistake of his own, of the same family: **`cerrojo.esta_libre()` CREA the lock file** when taking it and dropping it, asking for the file
*after*, the second sweep saw *«was locked and died»* where the first saw *«never had»* — and **the old guard was jumping**. Fixed looking before and undoing the file `esta_libre` stop:
`test_dos_barridos_seguidos_no_cambian_la_decision`.

### 3.4 The danger reproduced — and a premise MÍA refuted to medians

**Scene C**: a naive sweep (`rmtree` by prefix, or "for antiquity" with antiquity to zero — are the same sweeping) while `filex` convert:

```
condición reproducida: True (el vivo tenía su desechable con salida.webp dentro)
ficheros arrancados: 0 · directorio borrado: False
el hijo terminó: FIN True ok · produjo el fichero: True
```

**He took nothing.** Windows protects the file that the engine has open, and
`rmtree` can't with the directory. **The strong form of my premise — "a naive sweep breaks a current conversion" — is FALSE on Windows while the engine writes.**

**But it's not closed, and the two missing scenes say it** (`sonda_ventana.py`):

**F — the isolated primitive, with positive control on both sides:**

| side | fork with open file | deleted directory | deleted file |
|---|---|---|---|
| **Windows** | yes (`ABIERTO`, live) | **False** | **False** |
| **WSL2** (fork and `rm -rf` the two inside) | yes (`ABIERTO`, live) | **True** | **True** |

**The danger of naive sweep is a danger of POSIX while the engine writes.** In Windows the system covers it.

**G — the window of the already closed file, which is where it does bite in Windows.** Between the engine closes its output and `recoger()` moves to the destination there is a stage — the point census 5 and **the entire contract**— in the one that inside the disposable **there's nothing open**. This exact state is reproduced (exacted with `os.replace` that there is nothing open in fact) and the two are launched
swept against a `filex` **living from another process**:

| sweeping | nothing open inside | follow the directory | follow the file | what the son saw |
|---|---|---|---|---|
| **naiveo** | True | **False** | **False** | `RESULTADO False False` |
| **good** | True | **True** | **True** | `RESULTADO True True` |

**The naive sweep will rip the ground off to a `filex` also live in Windows**;
it's only necessary to get on the good stage, and that stretch is not narrow: on a large streak, the contract is hundreds of milliseconds.

And the aggravating already measured by the project is still standing: if the disposable is the origin of a *bind mount*, erase it below leaves Docker answering *«did not receive an success event»* (`hito5-documental.md` §1).

### 3.5 The cost — **measured in isolation, not by difference** (pitfall 36)

Medium of n=11, same batch, `limpia`:

| piece | median |
|---|---:|
| life lock: `tomar()` + `soltar()` | **592,6 µs** |
| `mkdtemp` + `rmtree` (the disposable scale)) | 369,9 µs |
| `DirectorioDeTrabajo` complete (with lock) | 1 134,6 µs |
| sweeping with **0** disposable | **0,063 ms** |
| sweeping with **20** disposable | **16,832 ms** |

From where: **0,838 ms by disposable glance**, dominated by the `esta_libre` that takes it and lets it go:

* **The sweep is proportional to the disposable, not to the `%TEMP%`.** With the **978** of this machine would cost **~0,82 s**, once a process and only the first time: after that they are not left (0 orphans) costs **0,063 ms**.
* **The life lock rises `DirectorioDeTrabajo` of ~370 to ~1 135 µs.** About a conversion ~250 ms (§2.3) is the **0,45 %**, and there's one for jumping.
  It's the same order as the N-b destination lock (1 169,7 µs, 0,319 %).

### 3.6 What's sweeping **NO** covers

1. **It does not cross the user or WSL2.** `%TEMP%` is by user, `cerrojo` also.
   It's the same limit of `cerrojo-de-maquina.md` §6.1 and §6.2.
2. **It does not erase orphaned lock files that are not yours.** Erase the disposable that buries (sure even in POSIX: a name of `mkdtemp` no repeat, so no one will take it again `.lock` of
   `filex-destinos` —destinations, ~120 B each—they continue **PENDING**, and they're not mine.
3. ⚠ **The 978 orphans who are HOY is not going to sweep them until tomorrow**, and that's right, even if it doesn't seem like it: `filex` **before this lock**, so they don't have a lock file and they fall in the third row of the table — the old one, 24 h. It is the guard doing his job: from the outside, a disposable without lock of a `filex` old and one of a `filex` whose lock was degraded are alive **indistinguishable**, and the sweep prefers
   wait. **The sweep closes the problem forward, not backwards**;
   the already accumulated debt goes alone in one day, or by hand.
4. **The guard 24 h is an unmeasured assumption.** He chose to be lazy because the cost of waiting is a mega and the mistake of making it is the conversion of another. **PENDING**: there's no evidence to say 24 I'm better than that 1 or that 72.
5. **No newspaper sweeping**, A long life process—the API, the watcher—makes their own orphans if they kill him, and he won't swept back until he restarted. **PENDING**, declared.
6. **A disposable one `filex` that he ripped off with `FILEX_BARRER=0` and died** is indistinguishable from a normal one: it has its lock, the lock is free, it is sweeped. That’s fine. What is not covered is the reverse: **a `filex` whose lock was degraded** (`cerrojo` without any of the two halves) is left without protection after 24 h. It is the same “never degraded in silence” of P: the notice exists, but the sweep does not read it.

---

## 4. Arnes that measured something else — the pitfall 38, three times in a day

It is recorded because it is the pitfall that this commission was assigned and **fell three times**, always with the same paint: a plausible number.

1. **The scene A gave «5 valid deaths, 2 orphans».** It wasn't that the system was cleaned: **each new child would sweep the previous** in his own
   `FileX.__init__`. The defense working destroyed the measure of damage.
   Fixed throwing the children of scene A with `FILEX_BARRER=0`.
2. **The scene B gave «6 orphans erased" with `parte.borrados = 0`.** I had erased them from the start of the `filex` alive, not the call that was being measured.
   Same arrangement.
3. **The condition "the child printed ARRANCA" is not the condition.** Between that
   `print` and the `mkdtemp` there is validation of routes and planning: killing there is no orphan left, and zeros would come out that seem to be a success of the defense.
   The correct condition —**and the cell that is recorded in each cell**— is *«there's a new disposable and it has something inside»* (`esperar_desechable`).

And a **self-correction of conclusion**, that's what's best: §3.4 refutes the premise I started with N14. The naive sweep does not break a conversion to Windows **while the engine writes**; we had to look for the window where it was — the file already closed — and measure it apart, and we had to go WSL2 to see the case where the danger is direct.

---

## 5. The Tests—and those that fail without the fix

`pruebas/test_watcher_n.py`, **19 tests**, `python -m pytest pruebas/test_watcher_n.py -q` → **19 passed en 3,86 s**.

| class | what is fixed |
|---|---|
| `CerrojoPosix` | `os.replace(p,p)` yes it serves on Windows (**positive control**) · `/proc` see the writer and `os.replace` no, **full cumshot inside WSL2** with a fork that also lives there · with `FILEX_WATCHER_PROC=0` no defense |
| `CoherenciaDeclarada` | WAV and PNG truncated to the 10/50/90 % and **a byte of less** · the FIRST **no** is an incomplete · the CSV returns `sin_declaracion`, that is not an approved |
| `PacienciaDelWatcher` | **THE BEFORE**: without coherence, `Vigilante` matures a WAV in half · with it postpones · **patience is over**: no perpetual veto · an entire WAV is not postponed |
| `BarridoDeHuerfanos` | erase the dead · respect the living of the same process **and the other process** (with the closed file window, checked) · **don't touch `filex-destinos`** · the old guard · **two swept a few decide the same** · `FILEX_BARRER=0` (negative control) · `cerrar()` loose and wipe out his lock |

**Failure without settlement, checked:** `test_proc_ve_al_escritor_y_replace_no` claims `estable_con_escritor == False`, and with `FILEX_WATCHER_PROC=0` the same probe returns `True` (§1.5). `test_sin_coherencia_madura_un_wav_a_medias` it's the explicit control of the former `BarridoDeHuerfanos` they didn't exist because there wasn't a sweep.

**A red one that was mine and taught something:** `test_borra_al_muerto` I failed because I simulated the dead owner with `tomar()` + `soltar()`, and **`soltar()` erases the lock file in Windows** — that's what simulates a owner **it's over**. A
`taskkill /F` no `soltar()`: the system releases the lock and **the file is left with its load inside**. The good simulation writes the file by hand.

---

## 6. Summary of cost

| defence | where | cost | when paid |
|---|---|---:|---|
| stability `stat` | both | 17–29 µs (`os.stat`) | by file and probing |
| open: `os.replace(p,p)` | Windows | **128–179 µs** | by file **mature** |
| open: `/proc/*/fd` | POSIX | **5,6 ms** (tmpfs) · 7,2 (DrvFs) | by file **mature** |
| coherence declared | both | **58–116 μs, O(1)** | by file **mature** |
| ~~CSV last line~~ | — | 4,07 ms / 142 KB, **O(n)** | **discarded** |
| disposable life lock | both | **592,6 µs** | by step |
| orphans' sweep | both | 0,063 ms empty · **0,838 ms/disposable** | once a process |

---

## 7. N12 — **NOT COMPLIED**

The window between detection and `move` in `filex/nucleo.py`, that would close by opening the fate with `FILE_SHARE_NONE` via `ctypes`. It was explicitly the last thing on the commission and N4, N5 and N14 they took time. **It remains open and declared** in `cerrojo-de-maquina.md` §6 point 3.

The only thing that N4 adds, and it is good for me to write: **that window is not the only thing missing from detection.** §1.4 I'm afraid that **a third party who lives in WSL2 it's invisible to `destino_ocupado_por_un_tercero`**, with positive control
`FILE_SHARE_NONE` close the race and don't close that case.

---

## 8. Proposals for `CLAUDE.md` — **NOT APPLIED** (they're going to the END, from the 45)

*(T uses from 40; these start at the 45 to not crash.)*

**45. «There is no equivalent in the other system" is a deduction until it is sounded, and here it was false — MEASURED** (`bench/watcher-y-desechables.md` §1). The milestone 7 wrote that in POSIX there is no lock because `os.replace(p,p)` no fault:
the first is true (5 of 5 states `libre`) and **the second is not followed**.
`/proc/<pid>/fd` it's five states for the **5,6 ms**, compared with **110,6** of
`lsof` and **40,0** of `fuser`. Two cholars that cannot be deduced: the locks **cooperative** (`flock`, `lockf`) just come to the one who takes *the same* primitive—a control writer who takes it is missing, or the "no detects anything" does not mean anything—and **its semantics depends on the file system**: in tmpfs
`lockf` **no** see the one who has the one `flock` and in DrvFs **yes**. And the roof of the method: **51 of 96 `/proc/<pid>/fd` are readable**; a writer from another user is invisible, so the POSIX defense is **strictly weaker** that of Windows, not equivalent.

**46. What saves a truncated file is not your check sum: it is that its length is DECLARED and not DEDUCED — MEASURED** (same as above §2). The slope of the milestone 7 I said, *«a CSV or a truncated WAV become so richly»*: for the WAV is **false** —5 of 5 conversions on incomplete input gave `fallo` by `A1/V1`, because the RIFF declares a duration that the output no longer has—and
for the general case is **true, with an exact example**: a **MP3 without header Xing** truncated to 50 % returns `ok`, verdict `ok`, **4,02 s of entry and 4,02 s output**, because its duration is deducted from the size and the file is consistent with itself. Compare “declared in header” with “disk beets” detects **8 of 8** WAV/PNG truncated — including *a byte of less*—
by **58–116 μs and O(1)**: the TIFF 72 MB is the cheapest cell and two nuances that cost a false positive each: **`ffmpeg` writing to a pipe `0xFFFFFFFF` in the RIFF** of a perfectly integer file, and the defense of the “last line” of the CSV **is ruled out with number** (O(n), 4,07 ms in 142 KB, two false positives, and he eslayers just the cut in line).
**A defense that only postpones needs PACIENCE**, or is a perpetual veto on the file whose writer died.

**47. An orphaned resource sweep has to know if the VIVE owner, and in Windows the system covers the bug just enough to keep you from seeing it — MEASURED** (same as above §3). A `taskkill /F` no `finally`: let go **a disposable R18 by conversion to flight**, and the `%TEMP%` from this machine came **978 directories and directories 211,8 MiB in less than five hours of a round**. The sweep knows
who lives **without asking about PID** (pitfall 31): each disposable takes a lock with the name of its own route and the system lets it go when killing the owner; it costs **592,6 µs** for disposable and **0,838 ms** by directory looked.
**And the danger of naive sweep is measured differently in each system:** with the engine writing, on Windows `rmtree` **he's not wearing anything** (the open file protects it) and in POSIX it is carried **all** —both with positive control—;
**but in Windows it bites in the window where the engine has already closed its output and `recoger()` he hasn't moved it yet**, that is the whole contract: there the naive sweep leaves the `filex` live without directory and without file, and the good is not.
**Corolary that almost costly: the prefix of the sweep hunted
`cerrojo.directorio()`**, that's called `filex-destinos` — the remedy would have erased the directory of locks of the entire machine. **It is excluded by identity, not by name.**

---

## 9. Reproduce

```bash
# First of all, if the corpus are punters (trampas 34)
git lfs checkout

# N4 — POSIX, inside WSL2 (routes go in /mnt format/…)
W=/mnt/d/Work/research/FileX/.claude/worktrees/agent-ae00d82508a52ef45
wsl.exe -e python3 $W/bench/salidas-watcher/sonda_posix.py \
  --origen $W/corpus/imagen/tipico.png --dir /tmp/filex-n4 --etiqueta tmpfs \
  --salida $W/bench/salidas-watcher/posix_tmpfs.json \
  --log    $W/bench/salidas-watcher/logs/posix_tmpfs.log
# (with --dir $W/bench/outside-watcher/tmp-n4 and --etiqueta drvfs_mnt_d returns posix_drvfs.json)

# N4 — the crossroads, from Windows (PowerShell)
python bench\salidas-watcher\cruce_win.py --origen corpus\imagen\tipico.png ^
  --dir %TEMP%\filex-cruce --salida bench\salidas-watcher\cruce.json ^
  --log bench\salidas-watcher\logs\cruce.log --segundos 30

# N5 — the matrix, false positives and extreme to extreme
python bench\salidas-watcher\sonda_incompletos.py --tmp %TEMP%\filex-n5 ^
  --salida bench\salidas-watcher\incompletos.json ^
  --log bench\salidas-watcher\logs\incompletos.log

# N5 — the residue (manufactures the mp3 without Xing himself)
python bench\salidas-watcher\sonda_residuo.py --tmp %TEMP%\filex-n5r ^
  --salida bench\salidas-watcher\residuo.json ^
  --log bench\salidas-watcher\logs\residuo.log

# N14 — damage, sweep and cost. PRIVATE TEMP: if not, the damage is sweeped
# disposable from another agent. Put TMP and TEMP before launching.
set FILEX_TEMP_REAL=%TEMP%
set TMP=%TEMP%\filex-n14-privado
set TEMP=%TMP%
python bench\salidas-watcher\sonda_desechables.py ^
  --entrada corpus\imagen\patologico_16bit.tif --tmp %TMP%\salidas ^
  --salida bench\salidas-watcher\desechables.json ^
  --log bench\salidas-watcher\logs\desechables.log --matados 5 --espera 1.0

# N14 — the primitive isolated and the closed file window
python bench\salidas-watcher\sonda_ventana.py --tmp %TEMP%\filex-n14-ventana ^
  --salida bench\salidas-watcher\ventana.json ^
  --log bench\salidas-watcher\logs\ventana.log

# N14 — the census of the actual %TEMP%.
python bench\salidas-watcher\censo_temp.py --salida bench\salidas-watcher\censo_temp.json

# The cost of defenses, about the real code
python bench\salidas-watcher\coste_defensas.py --salida bench\salidas-watcher\coste_defensas.json

# The test
python -m pytest pruebas/test_watcher_n.py -q      # 19 passed
python -m pytest pruebas/ -q                       # 213 passed, 6 skipped
```

---

## 10. Files

**Code (mine):**

* `filex/watcher.py` — `_tenedores_posix`, the POSIX branch of `_estable_en_disco`,
  `_coherencia_declarada`, patience, `--sin-coherencia`, `--paciencia`.
* `filex/trabajo.py` — `barrer_huerfanos`, `_nombre_candado`, the life lock of the `DirectorioDeTrabajo`.
* `filex/nucleo.py` — the call to the sweep, once per process, in the start.
* `pruebas/test_watcher_n.py` — 19 tests.

**Sondas and Arnes** (`bench/salidas-watcher/`): `escritor_lento.py`,
`tenedor.py`, `sonda_posix.py`, `prueba_posix.py`, `cruce_win.py`,
`sonda_incompletos.py`, `sonda_residuo.py`, `hijo_convierte.py`,
`hijo_desechable.py`, `sonda_desechables.py`, `sonda_ventana.py`,
`censo_temp.py`, `coste_defensas.py`.

**Results:** `posix_tmpfs.json`, `posix_drvfs.json`, `cruce.json`,
`incompletos.json`, `residuo.json`, `desechables.json`, `ventana.json`,
`censo_temp.json`, `coste_defensas.json`, and `logs/*.log`.

**Nothing binary**: 301 610 B in total, all text. Disposable and temporary files generated are deleted; `MANIFIESTO.md` the folder carries the exact order of each output.
