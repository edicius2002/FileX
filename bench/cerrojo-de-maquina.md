# Cross-process locking for destination files

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/cerrojo-de-maquina.md)

**Agent N-b · 23 August 2026 · machine (Windows) 10 Home 19045, Python 3.11.9, Git Bash)**
**Task N1** of `ESTADO-Y-REPARTO.md` §3.N, open by `bench/hito7-superficies.md` §5.3 and §7.3.
**Fridges tocquered:** `filex/nucleo.py` (+251 / −6), `pruebas/test_cerrojo.py` (new, 11 tests), class `NucleoDestinoEnCurso` of `pruebas/test_hito7.py` (+1 and this report.
**Outputs and logs:** `bench/salidas-cerrojo/`.
**No GPU was used.** The order doesn't need it and there was a lock on the machine; `nvidia-smi` not once.

---

## 0. What we need to know, in five lines

1. **The Hittite Failure 7 is reproduced between the same three figures — MEASURED.** Three `python` different, three different entrances, one output route: **three `ok`**, declaring **13 516 / 14 402 / 647 580 B**, and **a file 647 580 B** two answers describe a file that no longer exists. It is the §5.3 of the milestone 7 arriving on an independent route, with the process lock set and running.
2. **Closed, and with the lesson of L1 applied: the arrangement has DOS halves.** The **exclusion** (file lock per destination in `%TEMP%/filex-destinos/`) close the others `filex`. The **detection** (`os.replace(p, p)`, pitfall 27) is the only protection against a process that would never acquire the lock. **Without the second, FileX was stepping on the open file of a third party and returning `ok`: 4 014 B → 13 516 B — MEASURE.**
3. **The lock is recovered by itself. There is no logic of orphans, and it is deliberate.** A lock was chosen **range of bytes** (`msvcrt.locking` / `fcntl.flock`) and not a `O_CREAT|O_EXCL` 'Cause he lets it go **operating system**: `taskkill /F` to a `filex` **to half conversion** leave the next one going in **551,9 µs**. With `O_EXCL` there would be an eternal orphan and a PID census that in this machine is already known that it cannot be done well (pitfall 31).
4. **Costs 976,6 μs per conversion, the 0,249 %** of a conversion 391,5 ms measured in the same batch. **And the cast is counterintuitive: only 713 μs are the lock; the others ~215 they're from a hole of my own I found measuring** —two scriptures of the same route (short name 8.3) they were **two owners of the same file**— and that it closes by solving the directory.
5. **What does NOT cover is in §6, and the first thing is the same thing you've warned L1: `%TEMP%` is BY USER.** Two Windows users, or VM of WSL2, they'd have different locks and detection **does not distinguish a reader from a writer** — MEASURED.

---

## 1. What was there, and why it wasn't enough

`filex/nucleo.py` I had from the milestone 7 a `set` of destinations in progress with a `threading.Lock`. It was well placed — at the **core**, not in the API, which is R10 working—and his own commentary declared the limit:

> **Scope declared, without ornaments: it is a lock of PROCESS.** Two processes `filex` different — an API and a watcher, for example — continue to get on. [...] **PENDING**.

**And the test couldn't see it.** `ApiConcurrencia` and `NucleoDestinoEnCurso` start **threads**, and a `set` in memory excludes all within the interpreter and none outside. **They were going to the 100 % with the hole open.** A test that cannot fail because of the failure that it says to cover is not test of that failure; therefore the first thing about this commission was a test file that launches `subprocess`.

---

## 2. Reproduction, between truth processes — **MEASURED**

`bench/salidas-cerrojo/carrera_destino.py`, log complete in `logs/carrera_destino.log`.

Three processes, the **three milestone entries 7 §5.3** (`tipico.png` 42 855 B, `tipico.jpg` 87 954 B, `patologico_16bit.tif` 72 001 016 B), **one `salida.webp`**. The shot is a **date in two times**, not a `sleep`: every worker builds his `FileX` —that's the expensive thing, 23,6 s cold—and only then warns; the father waits for the three and releases the gunpowder by touching a file `sleep` would be measuring the interpreter's start.

### 2.1 The BEFORE (`FILEX_CERROJO_DESTINO=proceso`, that is exactly the milestone 7)

| Process | input | verdict | `bytes` declared | `sha256` declared |
|---|---|---|---:|---|
| pid 30040 | `tipico.png` | **ok** | **13 516** | `fc2234fdc39cb987` |
| pid 21016 | `tipico.jpg` | **ok** | **14 402** | `f03f6604a420ec42` |
| pid 34724 | `patologico_16bit.tif` | **ok** | **647 580** | `dc117310b229bc4c` |
| | **IN THE DISCO** | | **647 580** | `dc117310b229bc4c` |

**Three successes, one file, and two answers that describe a file that no longer exists.** The three figures match the milestones 7 a byte, on an independent route and with different surfaces (alli the API, here the CLA of the core). **Process lock was put and active in all three**: no defense jumped, it's that the defense didn't come.

### 2.2 The LATER (`maquina`, the defect), three passes

| Pass | successes | winner | on the disk | successes that lie |
|---|---:|---|---:|---:|
| 1 | **1** | `patologico_16bit.tif` | 647 580 B | **0** |
| 2 | **1** | `patologico_16bit.tif` | 647 580 B | **0** |
| 3 | **1** | `tipico.png` | 13 516 B | **0** |

The two losers return `ok=False` with **`otra conversión está escribiendo ya esa ruta de salida`**, in **10,7–15,8 ms** (the time to build the plan; the lock is taken after knowing that there is a way). **The winner is not deterministic; the invariant is** — the same as the milestone 7 between threads, now between processes.

> **The motive is NOT opaque, and it remains unobliged to be (R4).** The client **requested** that route: naming her tells her nothing she didn't know.

---

## 3. What a mechanism, and why NOT the other two — **MEASURED**

The three candidates have different semantics and the documentation is not enough. `bench/salidas-cerrojo/sonda_primitivos.py` the sondea **performance**, with a son who takes the lock and stays still (`logs/sonda_primitivos.log`):

| Test, from OTHER process | `O_CREAT|O_EXCL` | `msvcrt.locking(LK_NBLCK)` | `os.replace(p, p)` |
|---|---|---|---|
| With the owner **live** | `errno 17 File exists` | `errno 13 Permission denied` (54,1 µs) | `WinError 32` |
| With the owner **dead** by `taskkill /F` | **continues to fail: eternal orphan** | **OK in 22,1 µs** | OK |
| Metadata readable from outside? | yes | **yes** (`b'pid=27884\r\n'`) | — |

**The bytes range lock is chosen by the middle row.** `taskkill /F` **no one runs `finally`** —it's the flaw 2 from the old GPU lock, which made it wait **900 s** to the next agent (`bench/lock-de-maquina.md` §1.2)—, and here you don't need to write a single line of orphan recovery: **let go of the operating system**. That also avoids having to ask about the owner's PID, which is just what the **pitfall 31** says that in this machine you can not automate well.

**A detail that seems cosmetic and is not:** the byte that is blocked is in the offset `1 << 30`, far from the beginning. Thus the lock excludes **and** the metadata (`pid`, epoch, route) **remain readable from another process** while taken — checked in the step 2 a lock that would also prevent reading who has it would be a lock that can't be cleaned.

**Where he lives:** `%TEMP%/filex-destinos/<sha256(clave)[:32]>.lock`, with `%TEMP%` = `C:\Users\krato\AppData\Local\Temp` (measured by L1 in `lock-de-maquina.md` §2.1). The route is summed up instead of using it as a name for two reasons: a route 200 characters don't fit as filename, and the lock directory is common, so **should not filter to which files is accessing another**. Overwritten with `FILEX_CERROJO_DIR`.

---

## 4. The dead owner — **MEASURED** (`logs/huerfano_y_deteccion.log`, scene A)

A `filex` really turning the TIFF 72 MB (≈1,3 s), killed with `taskkill /F /T` to the 350 ms:

```
candado tomado por el que va a morir: True  -> '13968\t1787885017\td:\work\...\sal_a\s.webp'
muerto con taskkill /F (rc=1); murió a mitad de la conversión: True (dijo '')
el fichero de candado sigue ahí: True
el SIGUIENTE toma el candado: True   en 551.9 us
y CONVIERTE de verdad: {'ok': True, 'veredicto': 'ok_parcial', 'ms': 361.5}
en el destino: ['s.webp']
```

The check *«died in half»* is not adornment: if the child had finished, his `finally` I would have let the lock down and the scene would prove nothing **did not get to print your result line**.

**The lock file survives on `taskkill`; the lock not.** That's all the difference, and it's the one that makes a wait 900 s in 551,9 µs.

### 4.1 And what the `taskkill` He's leaving. A disposable one R18 — **MEASURED**

```
desechables de R18 que el taskkill dejó sin borrar: 1
```

`DirectorioDeTrabajo` erase her `mkdtemp` in the `finally` of `convertir()`, and a `taskkill /F` no `finally`. **The lock heals only; R18 no.** I don't fix it here — it's not my order and the file is from the hit 1—, but it's measured: **kill a `filex` half leaves exactly one directory in `%TEMP%` by conversion to flight.** No upper limit if someone kills many.

---

## 5. The one who does not cooperate: half of DETECTION — **MEASURED** (scene B)

It's the lesson that `bench/lock-de-maquina.md` §0.1 left written with all the letters:

> Move the lock to `%TEMP%` **he doesn't close the case that motivated him**: session `D:\Work\research\ASR` **would never use that file**, I'm not sure **excludes the cooperative**.

Here the exact equivalent of the ASR intruder is **a process that is not FileX and has open the output route** — a browser downloading a file, an editor, another converter. It will not take the lock. A process boots, opens `s.webp` in mode `wb`, write 4 014 B and stay still; then FileX is launched against that same route:

| Mode | what does FileX say | the third party file | |
|---|---|---|---|
| `proceso` (milestone 7) | **`ok`**, `ok_parcial`, 295,9 ms | 4 014 B `65701abe…` → **13 516 B `fc2234fd…`** | **PISADO** |
| `maquina` (defect) | **`ok=False` — «another process has open that route of output»**, 4,9 ms | 4 014 B `65701abe…` → **4 014 B `65701abe…`** | **intact** |
| `maquina`, **control without third party** | `ok`, 291,5 ms, 13 516 B | — | convert |

**The case `proceso` is the worst of the entire report** and no one had looked at it: `shutil.move` on a destiny **no** does `rename` —flaws—but falls `copy2`, that **overwrite in silence**. FileX destroys the file of another process and returns success.

The detection mechanism is the **pitfall 27** used backwards: `open(p,'rb')` works in the four states and it doesn't prove anything; `os.replace(p, p)` flaws with `WinError 32` as soon as another process has it open, and **is the only real lock in Windows**. Checked in **two sites**: when booking (not to spend 300 and deny equal) and **right before `shutil.move`**, which is the narrowest window possible.

### 5.1 And a limit of detection to be declared, because it expands the pitfall 27 — **MEASURED**

`sonda_primitivos.log` §5: a son **only opens the file for LEER** (`open(p,'rb')`, without writing a byte) makes it fail equally `os.replace(p, p)` with `WinError 32`.

> **`os.replace(p,p)` He says, "Someone is writing it." He says, "someone has it open."».**

Pitfall 27 as set out in the *«other process writing»* and **that's narrower than what the primitive measures**. Practical Consequences: An open-out image viewer makes a legitimate conversion deny. **It is a possible false positive, and it is accepted knowingly**: denying it costs a restart; treading costs the file of another. It is the same decision that it made L1 with `GPU_GUARD=abortar`.

---

## 6. What this lock **NO** covers — no ornaments

1. **`%TEMP%` it's BY USER, not by machine.** It's the same warning 1 of L1 and I haven't closed it: two Windows users would have two lock directories. For this project it is irrelevant (all agents run as `krato`) there's `FILEX_CERROJO_DIR` to point them to the same place, but **«machine» in the title means " machine and user»**. A **mutex with name** in space `Global\` would be the right thing and it demands privilege `SeCreateGlobalPrivilege`, that an interactive process without elevating has no. **PENDING.**
2. **He doesn't cross the VM WSL2.** The `/tmp` ubuntu is another file system. Same limit as the GPU lock.
3. **Detection is an INSTANT, not a surveillance.** Between the `os.replace(p,p)` and the `shutil.move` there is a window. It has been done as narrow as you can — it is the two following lines— but it is not zero, and whoever comes into that pisa window equals. **Close it completely would require the opening of the destination `FILE_SHARE_NONE` and write through that handle**, that in Python you can not without `ctypes` and `msvcrt.open_osfhandle`. **PENDING, declared.**
4. **Detection does not distinguish a LECTOR from a SCRITOR** (§5.1). Positive phony possible.
5. **In POSIX detection does not exist.** `os.replace(p, p)` it always works there, so `destino_ocupado_por_un_tercero` returns `False` without looking **exclusion** yes, it works in POSIX (`fcntl.flock`). It's the same slope as it is `_estable_en_disco` of the watcher (`hito7-superficies.md` §7.3).
6. **In POSIX the lock file is not sweeped.** In Windows a deleted that is successful **proves** that no one had it open (measure), so sweeping is safe; in POSIX the erased always works and opens the classic race of "boring the lock of another". There the file stays, and they are ~120 B by different destination. **PENDING.**
7. **It does not protect the file after writing.** The lock is released in the `finally`; what happens with the output a millisecond later is not from this lock.
8. **And the one who's not on the list because I found him measuring: the RUTA ALIAS.** It was open, it's closed, and it's going in §6.1 for what he teaches.

### 6.1 A hole of its own, found and closed: the name short 8.3 — **MEASURED**

The milestone 7 I was trying to prove the fate key `normcase` (R3), so that in Windows it does not eslayer by changing the box of a letter. **That's not enough**, and there is no need for any exotic trick to prove it:

```
largo : C:\Users\krato\AppData\Local\Temp\filex-aliaslargisimo-t0huurpm\salida.webp
alias : C:\Users\krato\AppData\Local\Temp\FI09A7~1\salida.webp
clave largo: c:\users\krato\appdata\local\temp\filex-aliaslargisimo-t0huurpm\salida.webp
clave alias: c:\users\krato\appdata\local\temp\fi09a7~1\salida.webp
MISMA CLAVE: False
reserva largo: True   reserva alias: True   -> DOS DUEÑOS: True
```

**Two owners of the same file**, which is exactly what the lock comes to prevent, and the short name 8.3 generates it Windows alone `subst`, a directory link or a UNC would do the same. `abspath` **no** solves them; `realpath` **yes**. Closed solving the **directory** and then again, I hit the name:

```
MISMA CLAVE: True
reserva largo: True   reserva alias: False   -> DOS DUEÑOS: False
```

**The directory is solved and NOT the entire route, by the way.** Destiny may not exist when booking and if there is a release; a key that moves between the two calls would leave the lock taken until the process dies. The price of that decision is that **a destination that is a link to another file continues to give two keys**. **PENDING**, and it's a much weirder case than a name 8.3.

Test: `pruebas/test_cerrojo.py::AliasDeRuta`.

---

## 7. What it costs — **MEASURED**, n = 20 000 by cell, all in the SAME batch

`bench/salidas-cerrojo/coste_cerrojo.py` → `coste.json`, `logs/coste_cerrojo.log`.

| Operation | median | p90 | % of a conversion |
|---|---:|---:|---:|
| `reservar+soltar` **[process]** (just the `set`) | **223,0 µs** | 356,0 | 0,057 % |
| `reservar+soltar` **[machine]** (file lock) | **936,2 µs** | 1 344,9 | 0,239 % |
| `reservar+soltar` **[none]** | 271,1 µs | 399,6 | — |
| detection, **destination that exists** | 138,7 µs | 208,8 | — |
| detection, **non-existent destination** (the normal case) | 20,2 µs | 26,6 | — |
| **conversion `png→webp` complete** (n=11) | **391,5 ms** | 414,0 | 100 % |
| **TOTAL by conversion** (reservation + 2 protection) | **976,6 µs** | | **0,249 %** |

*(Overwrite a destination that already exists, the two detections cost 277,4 μs instead of 40,4 and the total rises to 1 213,6 μs, the 0,31 %.)*

**Noise witnesses:** drift monohilo **0,97**; process witness **38,1 → 32,3 ms**, without exhausting the top of 20 s → **`limpia`**. *(With the active remote session; the witness does not see it because there is no containment of CPU in this batch.)*

### 7.1 Mandatory caveat, and a correction to the issue that was published

**The milestone 7 published 3,2 μs and 0,0013 %** for `reservar+soltar`. **Here's the same way `proceso` gives 223,0 µs.** It's not a regression `set`: is that **the key stopped calculating with `abspath` and it happens to solve the directory** (§6.1), and that's it ~215 μs of `realpath`. **Absolute numbers of different tandas are not comparable**, but this difference is not batch: it's code, and we have to say it like that.

**The cast, then:**

| Trozo | µs | what to buy |
|---|---:|---|
| `set` + `abspath` (the milestone 7) | ~8 | exclusion between threads |
| **`realpath` directory** | **~215** | that a route alias does not give two owners |
| **file lock** | **~713** | exclusion between processes |
| **2 × detection** | **~40** | not to be asked of a third party |

**The 0,249 % is apprehensible and the alternative measure is worse**, so it's not optimized. If someone needed it, the cheap piece of removal is the `realpath`, cacheando el directory: the destinations of a watcher share directory. **PENDING, and it's not necessary today.**

### 7.2 Where the hell are they going 713 μs of the lock — **MEASURED** (soda apart, `desglose.json`)

| Each row adds UNA operation | µs |
|---|---:|
| 1. `open(O_CREAT)` + `close` | 57,0 |
| 2. + `locking`/`flock` | 63,1 |
| 3. + `ftruncate` + `write` (metadata) | **1 195,9** |
| 4. + `unlock` + `remove` — **the entire cycle** | **488,45** |
| 5. cycle **without** the `remove` final | 1 117,5 |
| 6. entire cycle **without** the metadata | 312,1 |

**Two contraintuitive things, and the second is the interesting:**

- **The lock itself costs ~6 µs** (row 2 − row 1). Everything else is the file.
- **Clear the lock when you release it does the cycle ×2,3 Faster** (1 117,5 → 488,45). It's not a cleaning savings: without the `remove`, next `open(O_CREAT)` falls on a file that **already has content**, and the `ftruncate` to 0 it's paid in full `remove`, the following file is born empty. **The cleaning of `%TEMP%` it comes out free and pays on top.**
- Metadata cost **176 µs** (row 4 − row 6). They leave: it is what allows to know who has a lock without guessing it, which is half-pitfall 31.

---

## 8. That the normal case — the 99 %— it's not broken — **MEASURED**

A lock that fixes the 1 % breaking the 99 % it's not a settlement.

| Check | Result |
|---|---|
| **The entire suite** | **163 passed, 6 skipped** in 62,1 s *(base: 151 + 6; +11 of `test_cerrojo.py`, +1 in `NucleoDestinoEnCurso`)*. **Zero movements in the 151 previous.** |
| Three conversions **followed** to the same destination, a process | 3 of 3 `ok`, 1 file |
| Destination **just recently written by FileX** not detected as occupied | `False` — the false positive that would have broken it all |
| The fate **does not exist** not detected as occupied | `False` |
| The mode **by default** it's the insurance | `maquina`, checked in a clean interpreter without the variable |
| **The track of the probe** (`filex/huella.py`, commit `13181f6`) | **`caducados: {}` · `{'real': 210, 'nominal': 5}` — identical before and after.** `nucleo.py` is not in any of the three components, as stated by the author |

---

## 9. The tests, and the one that fails without the arrangement

`pruebas/test_cerrojo.py`, **11 tests, 9,7 s**. Everything is thrown with `subprocess`, which is **the only thing that distinguishes a thread from a process**.

| Class | What's the matter |
|---|---|
| `CarreraEntreProcesos` | §2. Two processes, two inputs, one destination, two times |
| `DuenoMuerto` | §4. `taskkill /F` and recovery; and that the lock file is not left of garbage |
| `TerceroQueNoCoopera` | §5. The two addresses: without detection **pisa**, detection **don't touch** |
| `UnSoloProceso` | §8. The normal case, including the defect is the insurance |
| `AliasDeRuta` | §6.1. The short name 8.3 |

**The test that fails without the arrangement, actually executed against the `nucleo.py` of the milestone 7** (`git checkout HEAD -- filex/nucleo.py`, run, restore):

```
FAILED CarreraEntreProcesos::test_con_el_cerrojo_de_maquina_solo_uno_gana
E  AssertionError: 2 != 1 : esperaba un solo éxito:
   [{'ok': True, 'bytes': 13516}, {'ok': True, 'bytes': 14402}]
1 failed, 1 passed
```

And the one that **passes** with the old code is `test_sin_el_cerrojo_de_maquina_los_dos_procesos_devuelven_ok`, documenting the previous state. **It is not a test that the failure "could" pass:** with the process lock, two different processes **never** they see, so the two successes are determinists.

---

## 10. A trip of environment that is not of anyone of this commission, and it costs 15 red

**The newly created worktree brings `corpus/` as GITT LFS PUNTEROS**, not like files. `corpus/imagen/tipico.png` weighed **130 B** and `magick` answered `improper image header`. **The base suite was `15 failed, 136 passed, 6 skipped`** and none of the fifteen bugs had to do with the code.

```
$ git lfs checkout
Checking out LFS objects: 100% (39/39), 266 MB | 9.8 MB/s, done.
$ python -m pytest pruebas/ -q
151 passed, 6 skipped
```

`CLAUDE.md` §6 he says it (*«after cloning: `git lfs pull`»*) but **does not say “after creating a worktree»**, and that's where he bites: a new agent sees 15 reds that look like yours. **MEASURED**, and proposed below.

---

## 11. Proposals for `CLAUDE.md` — **NOT APPLIED** (they go to the END, never in the middle)

The last pitfall is the **32**. These would be the **33** and the **34**. And the **26** he needs to change his last sentence, which has ceased to be true.

> **Change in the pitfall 26**, last sentence: ~~«**It is a process lock: two processes `filex` different people keep stepping on, and that's still ENDING.**»~~ → **«CLOSED on 23/08 between processes (`bench/cerrojo-de-maquina.md`): file lock in `%TEMP%/filex-destinos/` **more** detection of the other person &apos; s occupant. **Exclusion alone was not enough** —FileX was stepping on the open file of a third party returning `ok`, 4 014 B → 13 516 B—and it's still **user**, non-machine.»**

> **33. A lock that only excludes those who take it solves half the problem, and the other half is called DETECTION — MEASURED** (`bench/cerrojo-de-maquina.md`). It's the same way as the GPU lock (pitfall of the §1 of `CLAUDE.md`) about another resource, and this time with the other case reproduced: with only exclusion, FileX **overwrite the file that another process had opened and returned `ok`** (4 014 B → 13 516 B), because `shutil.move` on an existing destination **he doesn't `rename`: falls `copy2`, that treads in silence**. Detection is the pitfall 27 backwards —`os.replace(p, p)` is the only real lock on Windows—and **costs 20,2 µs** when fate does not exist. **And expand the pitfall 27: `os.replace(p,p)` he says, "Someone is writing it," he says, "someone has it»** — a son who only does `open(p,'rb')` shoot the same `WinError 32` (MEASURED). Two more elections, measures: the lock is **range of bytes** (`msvcrt.locking`/`flock`) and no `O_CREAT|O_EXCL` because **let go of the operating system** —a `taskkill /F` half conversion lets the next enter **551,9 µs**, compared with an eternal orphan—and **`normcase(abspath)` DO NOT identify a destination**: the short name 8.3 that generates Windows only **two owners of the same file** (`…\filex-aliaslargisimo-t0huurpm\` and `…\FI09A7~1\`), and it's necessary `realpath` **directory** (~215 μs). Total cost: **976,6 μs, the 0,249 %** of a conversion.

> **34. A new worktree brings `corpus/` like LFS PUNTERS, and they're 15 reds that are not yours — MEASURED** (`bench/cerrojo-de-maquina.md` §10). `corpus/imagen/tipico.png` weighing **130 B**, `magick` says `improper image header` and the suite da **`15 failed, 136 passed`** without anyone touching the code. `git lfs checkout` in the worktree (266 MB, from the local warehouse, without a network) leaves it in **`151 passed, 6 skipped`**. **Before you believe a red, see if the corpus are pointers.**

---

## 12. What opens this report

| # | Pending | Where |
|---|---|---|
| 1 | **MÁQUINA's Hill of Truth**: mutex with name in `Global\`, or a directory of locks outside of `%TEMP%`. Today is **per user** — the same slope 1 of `lock-de-maquina.md` | §6.1 |
| 2 | **The window between detection and `move`.** It closes opening the destination with `FILE_SHARE_NONE` via `ctypes` | §6.3 |
| 3 | **POSIX**: without detection and without sweeping of the lock | §6.5, §6.6 |
| 4 | **A destination that is an ENLACE to another file** continues to give two keys | §6.1 |
| 5 | **`taskkill /F` leave a disposable R18 by conversion to flight.** It's not on this assignment, but it's measured | §4.1 |
| 6 | **The same primitive serves for the GPU lock on Python** —row **C38** of `lock-de-maquina.md`, «0 of 15 test harnesses `.py` take the lock»—. `_tomar_candado`/`_soltar_candado` are 40 lines and they don't depend on anything `filex`: **extract them to extract them `filex/cerrojo.py` or `bench/lib/gpu_lock.py` is a move, not a design** | §3 |

---

## 13. Files

| File | Description |
|---|---|
| `filex/nucleo.py` | The lock, +251 / −6. The two halves and `_clave_destino` |
| `pruebas/test_cerrojo.py` | 11 tests **between processes**. 9,7 s |
| `pruebas/test_hito7.py` | Just class `NucleoDestinoEnCurso`: +1 test and scope note |
| `bench/salidas-cerrojo/sonda_primitivos.py` + `logs/` | §3 and §5.1: the three primitives are executed |
| `bench/salidas-cerrojo/carrera_destino.py`, `carrera.json`, `logs/` | §2: the reproduction and the three passes of the closure |
| `bench/salidas-cerrojo/coste_cerrojo.py`, `coste.json`, `logs/` | §7: cost, with the two noise witnesses |
| `bench/salidas-cerrojo/desglose_cerrojo.py`, `desglose.json`, `logs/` | §7.2: where the μs go |
| `bench/salidas-cerrojo/huerfano_y_deteccion.py`, `.json`, `logs/` | §4 and §5: owner dead and third party who does not cooperate |
| `bench/salidas-cerrojo/MANIFIESTO.md` | How it reproduces everything |

**No binary output.** Everything is `.py`, `.json`, `.md` and text logs. Disposable directory (`bench/salidas-cerrojo/desechable/`) is ready and erased in each harness; when finished, `git status` does not show a single file loose in the root (R21 verified).
