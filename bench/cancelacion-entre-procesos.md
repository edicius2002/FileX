# Cross-process cancellation and thread lifecycle

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/cancelacion-entre-procesos.md)

**Agent T.** Three open items: **N10** (`bench/cancelacion-y-servicio.md` §4.1,
*«is of process»*), **N11** (same as above §4.3, *«`olvidar_hilo()` […] is a discipline to be remembered»*) and **N13** (`bench/cerrojo-de-maquina.md` §6.5 and §6.6, the two POSIX gaps of the lock).

Outputs: `bench/salidas-cancelacion-procesos/` (`MANIFIESTO.md`,
`n10_medidas.json`, `sonda_afinidad.json`, `sonda_posix.json`,
`arnes_procesos.py`, `sonda_afinidad.py`, `sonda_posix.py`, `logs/`).
Tests: `pruebas/test_cancelacion_procesos.py` (15) and
`pruebas/test_cerrojo_unico.py::DeteccionYAfinidad` (4). Process harness son:
`pruebas/hijo_de_trabajo.py`.

> **Tanda tagged `SUCIA`** — remote desktop session is on purpose (`CLAUDE.md` §3), and there was another agent (**U**) working on the machine. Testimonials of the published batch: deriva **1,086** (14,22 → 15,45 ms, no drift) and level **38,16 → 34,47 ms**. Mid-size **n = 9** in the process and **n = 200** in the microcosts. **No GPU and no container.**

---

## 0. Summary in six lines

| | Before | After | |
|---|---:|---:|---|
| Cancel a job from OTHER process | **21 835,4 ms**, and it ends `completed` | **456,8 ms**, and it ends `cancelled` | ×47,8 — MEASURED |
| `motor_detenido` from another process | **`false` 9 of 9** | **`true` 9 of 9** | MEASURED |
| A `working` whose owner died | **go on `working`, 9 of 9** | **`failed` / `proceso_dueno_muerto`, 9 of 9** | MEASURED |
| Cost in the normal way | — | **643,0 µs** for work + **50,0 μs each 200 ms** | MEASURED |
| `olvidar_hilo()` by hand `servicio.py` | **2 sites** | **0** (and AST test prevents it) | MEASURED |
| Barrer el candado en POSIX | PENDING | **decided that NO: ×1,77 slower and open a race** | MEASURED |

And the price, which is paid in full: **play `filex/invocacion.py` the probe of the five engines and the graph falls from 210 edges `real` to 57** (§6). It's notified, accepted and **he hasn't resonated**.

---

## 1. N10 — what was there, said with precision

C34 left his scope written and was accurate in what he said:

> *«It's PROCESS. The record lives in the memory of a `filex`. Cancel a work read from another process does not reach your `Popen`, and the answer says it instead of pretending: `motor_detenido: false`.»*

**What was NOT accurate is the next-side phrase.** The answer was also the *«cancellation is noted, the engine is not touched»*, and **was not recorded anywhere** — MEASURED reading the code and confirmed by the behavior: `Trabajos.get` build a `Trabajo` **new** reading it from the album and **he doesn't keep it in `self._t`**, so the `t.cancelar.set()` of
`job(..., "cancelar")` marked an object that was thrown when the function returned.
This is pitfall 25 in message version: **an honest field (`motor_detenido:
false`) alongside an inaccurate promise**, and the promise is the part that a reader believes.

Extreme to extreme measuring with **processes of truth** (M1, `sin_canal`):

| | |
|---|---:|
| From `job(…, "cancelar")` until the job ends | **21 835,4 ms** (20 579,6 – 28 099,2) |
| Final State | **`completed` 9 of 9** |
| `motor_detenido` | **`false` 9 of 9** |

That is: **asked to cancel and the conversion was made**, just like before C34 but from the outside, and the 21 835,4 ms **reproduce the 21 741,8 ms that N-a measured for conversion without cancelling** with a 0,4 % in another batch and other route: the cancellation between processes did not subtract anything.

## 2. N10 — solution: a command channel **and** detection

### 2.1 The command

A file `<job_id>.cancelar` in the directory of works, which is already the place where the four surfaces are seen among themselves. Who cancels writes it; the owner process attends it with **a process watcher** —a `scandir` each
`INTERVALO_MANDO = 0,2 s`, not a thread by conversion—and call `cancelar_hilo` of C34, that you can kill the tree and the container. **The command does not reimprove the cancellation: it makes it achievable from outside the process.**

The Watcher's thread **born with the first job and dies with the last**, and the decision to die is taken under the same lock with which it is decided to be born: without that line there would be a window in which a job is recorded against a vigilante who was already dating.

### 2.2 The detection, which is the half that forgets

*«A mechanism that only reaches the cooperative solves half»* (pitfall 33, and the lesson of N-b and P). **Here the half missing is a `job_id` whose owner process died without cleaning**: there's no one to take care of the command.

The answer is the gap for which P built `filex/cerrojo.py` and left it written on his docstring: **a job holds a lock while living**, and the bytes range lock **let go of the operating system** when the process dies. So “free lock + disk says `working`» he's an orphan, **and it is without consulting a single PID**, that is what the pitfall 31 declares impossible
automate on this machine. `cerrojo.dueno()` also gives the PID and the instant
**for log**, never as the basis of the decision — as approved
`test_el_dueno_se_puede_saber_sin_preguntar_por_ningun_PID`—.

M2, with the dead son `taskkill /F /T` with the engine in flight:

| | No detection | With detection |
|---|---|---|
| `job(job_id)` returns | **`working`, 9 of 9** | **`failed`, 9 of 9** |
| `motivo` | — | **`proceso_dueno_muerto`, 9 of 9** |
| Change only with time? | **NO, 9 of 9 to the 5 s** | — |
| Cost of the answer | 9,66 ms | **20,74 ms** |

**A `working` eternal is worse than a `failed`**: it makes the four surfaces and the model wait forever, and looks at them **two** actions, not just when canceling: asking about the state is where you ask.

### 2.3 What it costs for detection to not lie

**Work doesn't exist for the rest of the world until it has its lock.**
`Trabajos.nuevo()` write `working` on the disk before I start the thread, and a job `working` without lock **a false orphan**: another process would declare him dead when he was newborn. `Servicio._arrancar` wait — with top — for the lock to be taken before returning the handle. It is the same family as the window between `Popen()` and the registration C34 closed:
**a detection with a window is not a detection, it is a false positive with schedule.**

### 2.4 And the lock is taken from the thread, for a measured reason

The obvious version was to take it in `convert()` and let him go in the `finally` of the thread.
It was probed in execution before writing it (`sonda_afinidad.json`) and this came out:

| Cell | Result |
|---|---|
| A — take and drop in the same thread | free after: **yes** |
| B — take on the main, release on another thread | free after: **yes** |
| C — `ReleaseMutex` raw from another thread | **`False`, `ERROR_NOT_OWNER` (288)** |
| C — `WaitForSingleObject` after `CloseHandle` | **`WAIT_OBJECT_0`** |

**Windows mutex has affinity of thread, and `Candado.soltar()` from another thread works by ACCIDENT**: what releases the name is the `CloseHandle` that comes behind, not the `ReleaseMutex`, from the outside everything square — cell B says `libre_despues: true`— and that's why it's a pitfall: **the day `cerrojo.py` cachee mutex handles, release from another thread would stop running without a single
error**. A mechanism that is supported by a side effect is not a mechanism, so the lock is taken and released in the same thread and `_arrancar` wait.

Documented in `filex/cerrojo.py` and fixed by
`test_el_candado_se_suelta_bien_desde_OTRO_hilo`, that will break **here** instead of in production.

### 2.5 After

| | |
|---|---:|
| From `job(…, "cancelar")` until the job ends | **456,8 ms** (415,4 – 483,1) |
| Final State | **`cancelled` 9 of 9** |
| `motor_detenido` | **`true` 9 of 9** |
| `via` | `"entre procesos"` |

**×47,8**, and the change of state matters as much as the number: `cancelled` is not
`completed` nor `failed`. The 456,8 ms break down in the wait of the vigilante (≤ 200 ms, 100 average), average `cancelar_hilo` of C34 (**155,13 ms** MEANS BY N-A) and the closure of the work — aborted and erased contract of disposable R18—.

### 2.6 A `job_id` it's an SIGN, and here it composes file names

The command compels you to write a file whose name comes from `job_id`, that is written by the model or the user `job_id` with `../` I'd take the command out of the directory (`^[0-9a-f]{6,64}$`) **before composing any route**: is the lexicon preaching of R1 applied to an identifier.

And by the way, he closes a hole that was already, smaller and the same way:
`Trabajos.get` I was `os.path.join(self.dir, f"{jid}.json")` with the `jid` raw, so a `job_id` with a transvestition `job` in **a reader of JSON other than us** —the form of the oracle of existence that R4 avoid, with another name. Now the same filter cuts before touching the disk. **He didn't look for it: he came by asking me where the command file name came from.**

## 3. N11 — the discipline, replaced by a mechanism

C34 he left it said with the words of the repository:

> *«Whoever adds a third kind of work has to do the same, and that is a discipline that needs to be remembered, that is just what this repository avoids in the invocations.»*

Three pieces:

1. **`invocacion.hilo_de()`** — context manager that erases the thread trail in his `finally`, whatever happens.
2. **`servicio.en_curso(trabajos, t, candado)`** — the entire scaffolding tied to a
   `with`: the thread, the control log and the lock.
3. **`Servicio._arrancar(t, cuerpo)`** — the **single door** that builds a thread of work. `convert` and `batch` they go through it; a third kind of work can't forget about the scaffolding because **does not build threads**.

**`hilo_de` It doesn't clean when you enter, and it's a decision, not a forgetfulness.** It would be nice symmetry and open a real career: `Thread.start()` and the first line of the thread fits `job(..., "cancelar")` that mark the `ident` a newborn, and a courtesy erased to the entrance would swallow that cancellation `ident` only happens when the previous thread already **she died**, and stop
then his `finally` it's been through here
`test_hilo_de_NO_limpia_al_entrar`.

### The tests that fail if someone forgets — about the AST, not about behavior

`pruebas/test_cancelacion_procesos.py::ElAndamiajeEsUnMecanismo`:

* **`threading.Thread(` in `servicio.py` can only appear in two functions**,
  `_arrancar` (and work) and `_arrancar_vigilante` (the channel). A third place is a kind of work that jumped the scaffolding.
* **Any function that calls `self.trabajos.nuevo(` you have to call too
  `self._arrancar(`.** Creating a job and not launching it around is forgetting.
* **`olvidar_hilo` no longer bleeds by hand** in `servicio.py`.

The third one caught me: I wrote it looking for the chain `"olvidar_hilo()"` in the text and **found it in a comment that explained that it was no longer called**. A text searcher does not distinguish a call from a mention. It is rewritten about the AST, with the reason pointed in its docstring.

## 4. N13 — POSIX, measured in WSL2 and on ext4

The two open items have a response, and are different answers.

> **Where he measured himself, because it matters:** inside WSL2 and on **`/tmp` of Ubuntu, which is ext4**. Not about `/mnt/d`, which is drvfs: measuring the lock there would be measuring the bridge and not POSIX. And the lock **he doesn't cross** between Windows and WSL2 — MEDICING P with positive control—so these figures describe a FileX deployed in Linux, not this machine.

### 4.1 §6.5 — detection: exists, costs ×182 and it's a tute

Three candidates, each with their control (`sonda_posix.json`):

| Via | Go to the third one who only does `open()`? | Cost |
|---|---|---:|
| `os.replace(p, p)` | **NO** (and in Windows yes: `WinError 32`) | 20,4 µs |
| `fcntl.flock(LOCK_EX\|LOCK_NB)` | **NO** — he sees the one who also does `flock` | 22,7 / 13,3 µs |
| sweep of `/proc/*/fd` | **YES**, and without false positive | **3 679,8 µs** |

**The phrase §6.5 was accurate**: in POSIX `os.replace(p,p)` he doesn't detect anything.
AND `flock` **is exclusion, not detection** — see the cooperative and not the third, which is just the half missing.

Remains `/proc/*/fd`, that does work and brings two numbers to be said together:
**×182 Windows Screening** (3 679,8 μs versus 20,2 μs) and **47 processes denied** of 563 descriptors route — those of **other user**. Without root, this path is blind in the case of multiusers that the mutex `Global\\` from P came to cover.

**Decision: offered, not activated.** `cerrojo.abierto_por_un_tercero(ruta)` is the primitive —Windows by `os.replace`, POSIX for `False`, and `barrido_proc=True` for anyone who wants to pay 3,7 ms (≈ **1 % of a conversion**)—. **It doesn't connect to `nucleo.py`**, and not for prudence: `filex/nucleo.py` what is delivered is the number and the primitive, not the decision.

And a **correction of myself, found by my own test**: the first version treated any `OSError` as “occupied”, so a fate that
**there is no such thing** —that is the normal case of a converter—was coming out `FileNotFound` → **always busy**. `FileNotFoundError` goes apart, just like in the N-b version `test_un_fichero_que_no_existe_no_revienta` that's why it's a reason why it's not a.

### 4.2 §6.6 — the sweep: **non-compensatory**, and the argument is reversed

The race was reproduced **without relying on any time**, because in POSIX a unlinked file is still alive as long as someone has it open and the next
`open` creates another innoid:

| | B thinks he has it | C thinks he has it | |
|---|---|---|---|
| sweeping, unverified | **yes** | **yes** | **Two owners** |
| sweeping and verifying the inode after taking | no | yes | a landlord |

Close the race costs **3,0 μs in each take**, including those who don't sweep anything, and the reason that justifies sweeping on Windows —N-b measured that without the `remove` cycle is **×2,3 slower**— **invests in ext4**:

| Complete cycle (open, block, truncate, write, drop) | Midsize (n=200) |
|---|---:|
| with sweep | **16,8 µs** |
| without sweeping | **9,5 µs** |

**Barrer is ×1,77 Slower.** They would pay 7,3 μs per cycle plus 3,0 μs per shot, and a new career, **to save ~120 B by name**.

**The slope §6.6 closes as a decision-making, not as a debt**: in POSIX it is not sweeped because it does not compensate, not because it is missing. And the general lesson is wider than the case: **a performance argument measured in a family of file systems is not extrapolated to the other or with the sign.**

## 5. What this **NO** covers — no ornaments

1. **Latency has a floor of `INTERVALO_MANDO` (0,2 s).** The channel is probing, not reporting. A channel with a name (mailslot in Windows, FIFO in POSIX) would lower the floor to the latency of the CPI, in exchange for two implementations and a descriptor by process. **It's not done: 456,8 ms compared with 21 835,4 I didn't justify it, and the floor is the small part of the number.** PENDING, with the alternative named.
2. **The command can be written by anyone who can write in the work directory.** It is the same level of trust that the JSON themselves, who already live there and already carry the state; in Windows that directory is
   `%TEMP%`, which is **per user**. A multi-user deployment would need explicit permissions in the directory. **Declared, not closed.**
3. **Screening declares orphan to a job that ran SIN locked.** If
   `_tomar_candado` flaw — director of unwritten locks and mutex not available at the same time — the work runs equal and `convert` returns
   `aviso_cerrojo`, **but another process will see it as an orphan**. Don't bleed in silence (pitfall) 13), but the warning is received by the one who launches, not the one who asks. **PENDING**: I'd take the JSON notice to work.
4. **There's a minimum window left at birth.** `Trabajos.nuevo()` write
   `working` before the thread takes the lock, and `_arrancar` reduces it to what it takes (**374,0 µs**) with top, but it's not zero. Who looks at the work directory at that moment — not knowing the `job_id`, that has not yet returned—you could see a false orphan.
5. **`cerrojo.abierto_por_un_tercero` it's not connected to anything.** It's a primitive with its number, and its natural consumer (`nucleo.destino_ocupado_por_un_tercero`) is another cast in this round.
6. **The cancellation between processes remains unsynchronous, and does not fake it.** With the living owner is expected to `ESPERA_MANDO = 3 s` to see the effect; if it does not arrive, the answer says *«order left on the disk; the owner process lives and will attend to it, but has not yet done so»* with `motor_detenido: false`.
   **9 of 9 they came inside the top**, but the top is what you promise.
7. **There is no inventory of ENGINE orphans**, which is the slope 5 of C34 and it goes on: here the work is closed, there is no pursuit of a `ffmpeg` that survived the tree.

## 6. The impact on the probe — it pays integer

`filex/invocacion.py` win `hilo_de()`, and component `invocacion` of the print **the AST of the entire file**. MEASURED, before and after (`logs/sondeo_antes.log`, `logs/sondeo_despues.log`):

| | Before | After |
|---|---|---|
| Edges | `real` **210**, `nominal` 5 | `real` **57**, `nominal` 3, `sin_sondear` **155** |
| Engines expired | none | **the five**, all for `invocacion` |

It's the mechanism introduced in commit `13181f6` working as designed: the file that decides the `rc` of all the edge changed, and the measures that depended on him say that they no longer count instead of pretending that they do. **It's not resonated and it's not touched
`filex/huella.py` neither the field `huella` of any `filex/sondeo/*.json`**, according to the order: the orchestrator resonates once at the end of the next round.

`filex/servicio.py` and `filex/cerrojo.py` **are not components of the footprint** (they're just `motor`, `invocacion` and the closure `verificar()`), so their changes don't expire — checked in the diagnosis, where the only component that appears is `invocacion`.

## 7. The suite

| | |
|---|---|
| Before | `194 passed, 6 skipped` |
| After | **`212 passed, 6 skipped, 1 failed`** |

**The only red is the expected**, and it gets red on purpose:
`pruebas/test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado`, that says exactly what happened: *«the code that decides these edges changed after they sounded: you have to RESONDEAR»*. No other agent files have been touched and no other test has moved.

Movement, test:

* **+15** `pruebas/test_cancelacion_procesos.py` (new file).
* **+4** `pruebas/test_cerrojo_unico.py::DeteccionYAfinidad` (file mine).
* **1 renamed, no change in account**:
  `test_cancelacion.py::CancelarPorElServicio::test_cancelar_un_trabajo_de_otro_proceso_lo_dice_en_vez_de_fingir` → `…::test_sin_canal_lo_dice_en_vez_de_fingir`. It asserted the limit that N10 closes; now affirms the **degraded** (`FILEX_MANDO=0`), that's my file.
* **−1 green, +1 red**: the sealing, up.

### That fails without the arrangement — checked, not supposed

With the channel off in the entire batch (`FILEX_MANDO=0`), the new ones
**`4 failed, 1 passed`**:

```
FAILED …::CancelarEntreProcesos::test_cancelar_alcanza_al_motor_de_otro_proceso
FAILED …::CancelarEntreProcesos::test_el_candado_del_trabajo_se_suelta_al_terminar
FAILED …::CancelarEntreProcesos::test_el_dueno_se_puede_saber_sin_preguntar_por_ningun_PID
FAILED …::DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra
```

**The fifth passes without the arrangement and we have to say it**:
`test_el_mando_se_borra_al_terminar_el_trabajo` checks that there is no garbage left, and no channel is written anything that can stay. It is a hygiene test, not capacity.

**And those of N10 they launch real processes** (`pruebas/hijo_de_trabajo.py`). Two
`Servicio` in the same interpreter share the record of the `filex.invocacion` and they would have given green without any channel: it's the pitfall 38 —*«A harness waiting for the wrong race goes green»*— and it's the mistake that would have been easier to make here.

## 8. What costs in the normal way — piece to piece

**Measured the isolated piece, not the difference between two totals** (pitfall 36:
inside a batch there is a floor of ±70 μs). n = 200:

| Trozo | Median | When you pay |
|---|---:|---|
| take the lock of the work | **374,0 µs** | once for work |
| let him go | **269,0 µs** | once for work |
| a guard's tick (`scandir`) | **50,0 µs** | each 200 ms as long as there are jobs |
| write command | **393,0 µs** | only when canceling |
| delete the command | **184,0 µs** | once for work |

**643,0 μs per work** in the lock and 184,0 in cleaning — the **0,23 %** of a conversion 366 ms, and the **0,004 %** of the 21,8 the watcher is **50 μs each 200 ms**, I mean the **0,025 % of a core**, and only while there is something to watch: the thread does not exist when there is no work.

And an asymmetry I didn't expect, at the cost of **ask if the owner lives** (M4, n = 200):

| `cerrojo.esta_libre` | Median |
|---|---:|
| lock **free** (answer `True`) | **618,0 µs** |
| lock **busy** (answer `False`) | **168,0 µs** |

**Asking for a living job is 3,7× cheaper than asking for a dead one**, because "occupied" the mutex cuts it in 7 μs while “free” makes the entire file cycle — to create, truncate, write metadata, unlock and sweep. It’s the pitfall 28 somewhere else **with the sign backwards**: there the refusal was cheap; here the expensive answer is “yes”. It is not
exploitable — the one who asks is the FileX itself and already knows the `job_id`—, but anyone who puts `esta_libre` in a loop you should know which of the two branches is measuring.

## 9. Fridges tocquered

| File | What |
|---|---|
| `filex/invocacion.py` | `hilo_de()` and `import contextlib`. **The probe expires.** |
| `filex/servicio.py` | Command channel, the vigilante, `en_curso`, `_arrancar`, detection in `job()`, filter `job_id`. |
| `filex/cerrojo.py` | `abierto_por_un_tercero()` and the N13 and the affinity of thread in the header. |
| `pruebas/test_cancelacion.py` | A renamed test to the degraded pathway. |
| `pruebas/test_cancelacion_procesos.py` | New, 15 tests. |
| `pruebas/test_cerrojo_unico.py` | `DeteccionYAfinidad`, 4 tests. |
| `pruebas/hijo_de_trabajo.py` | New `filex` for what is really between processes. |
| `bench/salidas-cancelacion-procesos/` | New. Arnés, two probes, measurements, logs and `MANIFIESTO.md`. |

**None of U** (`filex/watcher.py`, `filex/trabajo.py`, `filex/nucleo.py`,
`pruebas/test_hito7.py`, `pruebas/test_cerrojo.py`), none of the prohibited (`filex/huella.py`, `filex/sondeo.py`, `filex/sondeo/*.json`,
`pruebas/test_sondeo.py`, `filex/mcp.py`, `filex/api.py`,
`filex/motor_contenedor.py`, `filex/motores.py`, `filex/verificador.py`) and no master document.

---

## 10. Proposed pitfalls — **NOT APPLIED**

They're numbered from the 40 and **have not been written `CLAUDE.md`**, the five are from this round and all of the MDDs.

**40. A mutex named Windows has HILO AFINITY, and to release it from another thread works by accident — MEASURED** (`bench/salidas-cancelacion-procesos/sonda_afinidad.json`). `ReleaseMutex` from a thread that is not the owner returns `False` with `ERROR_NOT_OWNER` (288); what leaves the name free is the `CloseHandle` that comes behind. I saw from the outside everything block —`esta_libre()` says `True` then, and a behavior test passes—
and that's why it's a pitfall: **the day `filex/cerrojo.py` cachee mutex handles, release from another thread would stop running without a single error**. General choral, which is the one that is worth: **when a test of behavior passes, the mechanism also sounds; “functions” and “functions for what you believe” are two different affirmations.**

**41. A performance argument measured in a family of file systems is not extrapolated to the other, nor with the sign — MEASURED** (`sonda_posix.json`, WSL2/ext4). In Windows, sweeping the lock file makes the cycle **×2,3 faster** (MEANING BY N-B) because `open` next saves the `ftruncate`. In ext4 the same sweep is **×1,77 slower** (16,8 μs versus 9,5), **and on
opens the career of the unspeaked inode**, what do you give **two owners of the same lock** determinist form and cost 3,0 μs per shot close §6.6 of
`cerrojo-de-maquina.md` it was not a debt: it was a decision that no one had measured.

**42. A structural test that seeks TEXT does not distinguish a call from a mention — MEASURE on my own face.** `assertNotIn("olvidar_hilo()", fuente)` failed against **a comment that explained that it was no longer called**. The form tests are done on the **AST**, that's what I've done `test_sondeo.py` and what he does `huella.py`. This is pitfall 25 in harness version: two different things
with the same paint.

**43. `os.replace(p, p)` as a detection says "occupied" when the file DO NOT EXISTE, which is the normal case of a converter — MEASURED.** Starts
`FileNotFoundError`, that is a `OSError`, so a `except OSError: return True` in a hurry turns detection into a permanent "no" above all new destination. `nucleo.py` he already treated it apart; the new copy did not, and found it his own test before any conversion. **All detection by exception needs to separate “not can” from “not in».**

**44. An honest field next to a false note is read as an honest answer — MEASURED.** `job(…, "cancelar")` about a work of another process returned `motor_detenido: false` (and *«cancellation is noted»* (false: `Trabajos.get` built a `Trabajo` new one that didn't keep in the record, so the `Event` it was marked on an object that was thrown). The boolean field was fine and **nobody would have discussed it**; the prose next door
promised something that didn't happen. **The notes for the model are part of the contract and expire just like the code: when you change what a branch does, you read what you say.**
