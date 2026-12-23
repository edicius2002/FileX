# A shared mechanism for machine-wide locking

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/cerrojo-unico.md)

**Agent P · 27 August 2026 · machine (Windows) 10 Home 19045, Python 3.11.9, Git Bash)**
**Task:** the moving of the point 12.6 of `bench/cerrojo-de-maquina.md`, plus its open items **1** ((b1) and **4** (b4).
**Fridges tocquered:** `filex/cerrojo.py` (new, 400 lines), `filex/nucleo.py` (+96 / −119), `pruebas/test_cerrojo_unico.py` (new, 11 and this report.
**Outputs and logs:** `bench/salidas-cerrojo-unico/`.
**No GPU was used.** The order doesn't need it; `nvidia-smi` not once.
**Another agent (Q) worked on the same machine.** All time comparisons are **inside the same batch**, and where they are not they are said.

---

## 0. What we need to know, in six lines

1. **The slope 1 of N-b is REFUTED, unresolved: the path that was impossible works — MEASURED.** *«A mutex with a name on it `Global\` would be the right thing and it demands privilege `SeCreateGlobalPrivilege`, that an interactive process without elevating has no.»* Well, then **this process does not have it and it creates it**: token de **median integrity**, `BUILTIN\Administradores` marking **«Group used only to refuse»**, and `whoami /priv` list **one privilege, `SeChangeNotifyPrivilege`**. `CreateMutexW("Global\…")` return handle with `GetLastError = 0`.
2. **And I didn't believe it: the object is where it says it's.** `NtOpenMutant` on the absolute route `\BaseNamedObjects\<sello>` open with `NTSTATUS=0`, and negative control with an invented name da `0xC0000034`. Is R7 applied to my own result.
3. **The part that really cost was hidden inside the good track.** The mutex `Global\` with descriptor **by default** is machine in the NAME and **username in the ACCESO**: your DACL measurement is `(A;;0x1f0001;;;<el usuario>)(A;;0x1f0001;;;BA)(A;;0x1f0001;;;SY)` — **«Everyone» is not**. Other user would have received `ERROR_ACCESS_DENIED` and a code written in a hurry calls it “no infrastructure” and **degraded to user lock right in the only case that the mutex came to cover**. It is created with explicit SDDL, and `ACCESS_DENIED` it's treated like **busy**, never as degradation.
4. **WSL2 it does not close, and the motive given was false — MEASURE in both directions and with positive control.** It was said that *«the `/tmp` ubuntu is another file system»*. But **the `%TEMP%` from Windows Yes is seen from WSL2** by `/mnt/c` (9p/drvfs): the file is the same. What does not travel is the same **the lock**. And it's not that `flock` it doesn't work there: **two processes WSL2 they are excluded from among them on that very file**.
5. **b4 reproduced and closed, and `realpath` it wasn't the answer.** A **hard link** I was **DOS DUEÑOS from the same file**, and a hard link **it's not a destination to solve**: the two names are equal to real. It closes the identity of NTFS (`st_dev`+`st_ino`), that matched the three aliases.
6. **Costs 41,7 μs more than the N-b lock, and those 41,7 μs can not be seen in the total.** Total per conversion is **1 169,7 μs, the 0,319 %** of a conversion 367,0 ms of the same batch. **The added is below the noise between configurations**, and that is why it is published measured piece by piece and not by difference — §5.2.

---

## 1. The move: `filex/cerrojo.py`

N-b left him said: *«`_tomar_candado`/`_soltar_candado` are 40 lines and they don't depend on anything `filex`: extracting them is a move, not a design»*. It is, and that's why all we have to justify is **the form of the API**, because it has to serve three consumers and today there is only one connected.

**The module doesn't matter anything `filex`, and that's a test, not an intention** (`ApiDelModulo::test_el_modulo_no_depende_de_nada_de_filex`). The reason is the third consumer: the Arnes `.py` of `bench/` they're not the app, and if
`cerrojo` drag `filex`, the row **C38** of `lock-de-maquina.md` —*«0 of 15 test harnesses `.py` take the lock»*— would remain closed for another reason.

### 1.1 The API, and what piece is from who

```python
class Candado:
    def __init__(self, nombre, *, metadatos="")
    def tomar(self, espera=0.0) -> bool      # `espera` en segundos, con tope SIEMPRE
    def soltar(self)
    tomado: bool                              # ya tomado
    aviso: str                                # degradación declarada, nunca silenciosa
    dueno: str | None                         # "pid\tepoch\tqué"
    def __enter__/__exit__

def esta_libre(nombre) -> bool
def dueno(nombre) -> str | None
def directorio() -> str
def fichero(nombre) -> str
```

| Consumer | What do you use | What he needed and he wasn't |
|---|---|---|
| **1. Conversion destinations** (today, `filex/nucleo.py`) | `Candado(clave).tomar()` — without waiting | nothing: it is the case for which N-b wrote it |
| **2. Cancellation between processes** (next) | **`esta_libre()`** and **`dueno()`** | What you need is not to exclude: it is **know if the owner is still alive without asking anyone about his PID**, that is just what the **pitfall 31** a job keeps his lock while he lives and `esta_libre()` responds to him |
| **3. GPU lock on Python** (row C38) | **`tomar(espera=900)`** | **Bounded wait.** It's the only thing the Arnes ask for and they don't ask for the other two; that's why `espera` it's a parameter and not a mode **the cap is mandatory**: a lock that waits without touch is the flaw 2 from the old lock |

**And a decision of the API that comes out of a measurement of N-b, not tasteful:** metadata remain in the file and in the offset `1<<30`, 'Cause that's what it allows **read who has it while you're taken**. `dueno()` first check that he is really busy — a `taskkill` leaves the file with its load even if the lock is already free—so **the file can lie and the lock
no**, and the function returns `None` as soon as he's free.

### 1.2 Primitive DOS are taken, and it is not redundancy

| | mutex `Global\` | file lock |
|---|---|---|
| Cross of **user** | **yes** | no (`%TEMP%` is by user) |
| Cross to **WSL2** | no | **no** (§3) |
| It works on **POSIX** | does not exist | yes (`fcntl.flock`) |
| Shows **who has it** | **no** — no owner API, MEASURED | yes (`pid`, epoch, what) |
| The system drops it when the owner dies | **yes** (`WAIT_ABANDONED`, 9,7 µs) | yes (551,9 μs, N-b) |
| Cost | **18,1 µs** | ~950 µs |

Neither of us covers the other, and there is a third motive that is not technical but deployment: **file lock is what is already deployed**. A
`filex` with only the mutex and the other with only the file **they wouldn't see**. By 18,1 μs, both taken.

---

## 2. b1 — that “machine” is true

### 2.1 The probe that refutes the slope — **MEASURED** (`logs/sonda_maquina.log`)

First, who smiles, because the result is worth nothing without this:

```
usuario = DESKTOP-P9A9UP0\krato      elevado = False
Etiqueta obligatoria\Nivel obligatorio MEDIO
BUILTIN\Administradores        -> Grupo usado solo para denegar
NT AUTHORITY\Cuenta local y miembro del grupo de administradores -> solo para denegar
whoami /priv -> SeChangeNotifyPrivilege  (y ninguno más)
```

**There is no `SeCreateGlobalPrivilege` in the token, no lifting, no effective administrator.** And yet:

```
== 1. Local\ frente a Global\ ==
  Local\         creado=True  GetLastError=0
  Global\        creado=True  GetLastError=0
== 2. exclusion entre DOS PROCESOS ==
  hijo dice: {'tomado': True, 'wait': 0, 'pid': 27292}
  el padre espera con timeout 0 -> 0x102 (WAIT_TIMEOUT: EXCLUYE) en 25.6 us
== 3. dueno muerto por taskkill /F ==
  taskkill rc=0; el siguiente espera -> 0x80 (WAIT_ABANDONED: el SISTEMA lo suelta) en 9.7 us
== 5. coste ==
  mutex crear+wait+release+close: mediana 7.0 us  p90 7.5 us
```

The row 3 it's the one that decides, just like it decided for N-b: **`WAIT_ABANDONED` means the owner died without letting go and the system delivers it to us**. Do not write recovery of orphans, or ask for a PID — pitfall 31—, nor wait 900 s. It is the same virtue as the bytes range lock, by another mechanism.

**I don't know why it works without privilege, and I'm saying it:** the doctrine says
`Global\` what I know is what I've measured in this machine, which is why the code **degraded with notice** if one day fails in another, and never in silence (pitfall 13).

### 2.2 «It's not "that it's there"» — **MEASURED** (`logs/sonda_namespace.log`)

A handle does not prove where the object lives, and believing the handle is exactly the pitfall error 13 (`get_device()` saying `'GPU'` from the CPU). Two independent checks:

```
== A. Local\S y Global\S VIVOS A LA VEZ ==
  Local\  handle=True err=0
  Global\ handle=True err=0 (objeto NUEVO)      <- no ERROR_ALREADY_EXISTS
  -> son objetos DISTINTOS: True
== B2. abrirlo por ruta absoluta del namespace ==
  \BaseNamedObjects\filex-ns-32812              -> ABRE      NTSTATUS=0x00000000
  \Sessions\1\BaseNamedObjects\filex-ns-32812   -> ABRE      NTSTATUS=0x00000000
  \BaseNamedObjects\filex-ns-32812-NO-EXISTE    -> no abre   NTSTATUS=0xc0000034
```

The second row of B2 it is not contradiction: it is **`Local\` and `Global\` created with the same seal**, so there is an object in each directory — which is just what A says. And the third row is the negative control that makes the first sign something.

*(The **list** of `\BaseNamedObjects` failed and left as failed: first attempt, 0 objects and no error, for not declaring `argtypes` —`BOOLEAN` of NT is of a byte; second, `NTSTATUS=0x00000105`. **Two attempts and stop.** The verdict doesn't need it.)*

### 2.3 The pitfall inside the right track: the DACL — **MEASURED** (`logs/sonda_dacl.log`)

This is where this would have been wrongly published `Global\` with descriptor
**by default**:

```
D:(A;;0x1f0001;;;S-1-5-21-…-1001)(A;;0x1f0001;;;BA)(A;;0x1f0001;;;SY)
  -> lo puede abrir CUALQUIER usuario (WD/BU en la DACL): False
```

**The creator, the administrators and the system. “Everyone” is not.** A mutex is like machine in the name and user in the access: the second user would receive `ERROR_ACCESS_DENIED` and this machine **I wouldn't have noticed**, 'Cause all the agents run like `krato` — is the seed pitfall (`CLAUDE.md` §3) with another face: *when you measure a property of the
solution, the actor varies; if not, you're measuring your actor*.

With explicit descriptor `D:(A;;0x1F0001;;;WD)` comes what was needed, and it is created without mistake:

```
creado=True err=0
SDDL: …D:(A;;0x1f0001;;;WD)
```

**And the corollary goes in the code, not in the report:** `ERROR_ACCESS_DENIED` when creating the mutex is treated as **busy**, if there is an object with that name that we do not have access to, it is that **he's got another one**.
Degradation there would be opening the hole exactly where the mutex needs to be.
Negating costs a reinvent; it is the same choice that N-b made with detection and L1 with `GPU_GUARD=abortar`.

### 2.4 The test that this closes b1

`test_dos_directorios_de_candados_distintos_siguen_excluyendose`. **Two processes with `FILEX_CERROJO_DIR` different is the honest simulation of two Windows users**, because what makes you `%TEMP%` not machine is precisely that each user has its own `FILEX_CERROJO_MUTEX=0` —I mean, with the lock of N-b exactly— it fails:

```
FAILED CerrojoDeMaquina::test_dos_directorios_de_candados_distintos_siguen_excluyendose
E  AssertionError: True is not false : DOS DUEÑOS: el candado sigue siendo de
   usuario, no de maquina — el segundo entro con otro directorio de candados
1 failed, 10 passed
```

---

## 3. WSL2: it doesn't close, and the motive was false — **MEASURED**

It was the limit 2 of `cerrojo-de-maquina.md` §6 and the notice `lock-de-maquina.md`, and he was **deducted**: *«the `/tmp` ubuntu is another file system»*. The deduction doesn't hold the first glance, because **the `%TEMP%` from Windows is seen from WSL2**:

```
C:\ on /mnt/c type 9p (rw,…,aname=drvfs;path=C:\;…)
ve %TEMP%: si
```

So the question was not whether the file looks — it looks, it's the same— but if the file looks—
**lock** about it is respected through the bridge (`logs/sonda_wsl.log`):

| Scene | Result |
|---|---|
| 1. Windows takes `msvcrt.locking` → WSL2 try `flock` | **`TOMADO`** — does not exclude |
| 2. WSL2 here `flock` → Windows tries `msvcrt.locking` | **take it the same** — does not exclude |
| 3. **Control:** WSL2 here `flock` → **other process WSL2** try | **`BLOQUEADO 11 Resource temporarily unavailable`** |

**The scene 3 it makes conclusive the other two.** Without it, “not excluding” might mean that `flock` it doesn't work on 9p at all, which is a different explanation with another consequence: **what doesn't cross the bridge is the lock, not the file.**

The mutex doesn't cross either: WSL2 is a VM and does not share the namespace of Windows kernel objects. **PENDING, and now with identified mechanism.** What would happen to cross is something that does not live in the file system or in the Windows kernel — a port or a service — and that is no longer "a move».

---

## 4. b4 — the link that gave two owners

### 4.1 Reproduced, with the three aliases that Windows gives — **MEASURED** (`logs/sonda_enlaces.log`)

```
real : …\filex-enlaces-6knq2hxi\real\salida.webp
ident: (1105906800, 211387707509988680)

-- enlace duro (mklink /H)
   MISMA CLAVE (lexica) : False      MISMA IDENTIDAD NTFS : True
   reserva real=True alias=True  -> DOS DUENOS: True
-- enlace simbolico (mklink)
   MISMA CLAVE (lexica) : False      MISMA IDENTIDAD NTFS : True
   reserva real=True alias=True  -> DOS DUENOS: True
-- union de directorio (mklink /J)
   MISMA CLAVE (lexica) : True       MISMA IDENTIDAD NTFS : True
   reserva real=True alias=False -> DOS DUENOS: False
```

Two things I didn't expect:

- **The symbolic link could be created without raising** in this machine (developing mode). It was pointed out as "may not be possible, and that would also be a result"; it could be possible.
- **The directory union was already closed** by the `realpath` the directory of N-b. Its arrangement does more than he attributed to it: not only the short name 8.3.

### 4.2 Why `realpath` of the entire route **no** was the answer

It is the solution that the N-b report itself pointed out as "strong," and **I wouldn't have closed the main case**: a **hard link has no destination to solve**. The two names are equally real directory entries on the same MFT record, and `realpath` returns each one as well **NTFS file identifier**, that `os.stat` bring it in:
`st_dev` + `st_ino` **they agreed on the three aliases**, included the hard.

### 4.3 Closure, and the risk that N-b was right to fear

N-b did not solve the entire route for a good and explicit reason: *«destination may not exist when booking and if there is to be released, and a key that moves between the two calls leaves the padlock taken forever»*. **That risk is real and the NTFS identity has it in full**, because it only exists when the file exists — that is, it appears **exactly** between the `reservar` and the `soltar` of
a conversion that works.

It closes without giving up anything: **it keeps what was reserved instead of deducting it again.** The booking notes your keys in `_RESERVAS` under the lexic key — which is stable — and `_soltar_destino` let go **those**, not those who come out of looking at the album again. With that the identity key may appear, change or disappear without consequences.

The test that fixes that regression is
`test_un_destino_que_nace_entre_reservar_y_soltar_se_suelta_igual`: reserve a destination that does not exist, **create it** —that is what the engine does—let go, and re-book. With a `soltar` to recalculate, the second reserve would fail forever.

**And there's a second lap back that's needed and it's not obvious:** now they're taking
**two** locks, so a second-hand rejection has to release the first.
Without that, an identity shock would leave the blocked lexic key until the process died.

### 4.4 What b4 still doesn't cover

A **pendant link** —a symbol to a file that does not yet exist—has no identity to consult, so two conversions, one to the link and one to the non-existent destination, continue to give two keys. It is a rarer case still than the one I close. **PENDING, declared.**

---

## 5. What it costs — **MEASURED**, n = 20 000 by cell, all in the SAME batch

`coste_cerrojo_unico.py` → `coste.json`, `logs/coste_cerrojo_unico.log`.
**Witnesses:** drift monohilo **0,93**; process witness **32,4 → 37,3 ms**, without exhausting the top of 20 s → **`limpia`**. *(With the active remote session and with Agent Q working: the witness does not see containment in this batch.)*

| Settings `reservar+soltar` | median | p90 |
|---|---:|---:|
| **`maquina` (mutex + identity) — NEW** | **1 113,3 µs** | 1 486,9 |
| `maquina` **without mutex** = the lock of N-b | 1 049,4 µs | 1 385,2 |
| `maquina` **without identity** | 1 039,0 µs | 1 333,0 |
| `proceso` (the milestone 7) | 353,4 µs | 492,7 |
| `ninguno` | 361,7 µs | 491,7 |

| Trozo, measured isolated | median |
|---|---:|
| **the mutex `Global\` whole** (create + wait + release + close) | **18,1 µs** |
| lexica key (`realpath` of the directory, of N-b) | 153,5 µs |
| **identity NTFS, destination that does not exist** (the normal case) | **23,6 µs** |
| identity NTFS, destination that does exist | 35,2 µs |
| detection, fate that does not exist (the normal case) | 28,2 µs |
| detection, fate that exists | 179,2 µs |
| **conversion `png→webp` complete** (n=11) | **367,0 ms** |

**Total per conversion** = reservation (1 113,3) + 2 protection (2 × 28,2) =
**1 169,7 µs**, the **0,319 %** of a conversion of the same batch.
**What adds this round: 18,1 + 23,6 = 41,7 μs, the 0,011 %.**

### 5.1 The compulsory health against 976,6 N-b μs

**They're not comparable and I don't share them.** N-b measured in another batch, another day, with other agents on the machine; `CLAUDE.md` §3 what is comparable is the "no mutex" column of the "no mute" column **my** table, that's your code measured in here: **1 049,4 µs**.

### 5.2 And a self-correction: the added cost **can't be seen by difference**

This is the part that I almost published badly:

| | batch 1 | batch 2 | batch 3 |
|---|---:|---:|---:|
| **I'm glad** | 1 053,5 | **978,3** | 1 113,3 |
| **without mutex** (N-b) | 1 094,9 | 1 038,0 | **1 049,4** |
| the new one is more expensive? | **no (−41)** | **no (−60)** | yes (+64) |

**In two of the three tandas the new comes out MORE BARATO than the old, and that's impossible**: does everything the old man did and two things. What the table says is not that the mutex is free: he says that **the noise between configurations of the same batch (±70 μs) is greater than what is meant to be measured (41,7 µs)**.

**That's why the cost is published piece by piece and not by difference.** It is the project's measuring pitfall—"the relative within a batch, yes"— carried a step further: **inside a batch there is also a floor, and below it a difference is not a measure.** If I had published the batch 2 I'd have a beautiful and fake headline: *«machine exclusion comes out free and pays»*.

---

## 6. What this lock **NO** covers

The limits 3 to 7 of `cerrojo-de-maquina.md` §6 **they remain on their feet as** (the window between detection and `move`; POSIX without detection and without sweeping; it does not protect the file after writing:

1. **WSL2 it's open**, now with mechanism measured (§3): none of the two primitives cross, and it's not for the file system. **PENDING.**
2. **Two Windows users have not been tested.** This machine has a user. What is measured is that the object lives in `\BaseNamedObjects`, that your DACL supports `WD` and that **two different lock directories no longer eslayer**, that is the exact mechanism by which it failed. **That a second real user respects it is PENDING**, and I don't call it measured.
3. **A COLGANTE link continues to give two keys** (§4.4).
4. **The mutex doesn't say who has it** — MEASURED: There is no owner API, only
   `OpenMutexW`, metadata still comes from the file, so **if one day the file lock would be removed, half pitfall would be lost 31**.
5. **Detection remains undistinguished a LECTOR of a SCRITOR** (§5.1 of N-b).
   I didn't touch it.
6. **GPU lock still doesn't use this.** The API already has `espera` for him, but **`bench/lib/harness.sh` is of L1 and I don't touch it**, and besides his lock is a
   `noclobber` about a text file: **is incompatible with a bytes range lock**, so connecting them requires changing the `harness.sh` for the `.sh` and the `.py` use the same primitive. **PENDING, and it's not a move: it's a code-shared change by 47 files.**
7. **Cancellation between processes is not connected either.** The API contemplates it (`esta_libre`, `dueno`); nothing more.

---

## 7. That the 99 % it's not broken — **MEASURED**

| Check | Result |
|---|---|
| **The entire suite, before** | `175 passed, 6 skipped, **1 failed**` (75,54 s) |
| **The entire suite, then** | `186 passed, 6 skipped, **1 failed**` (75,65 s) |
| The red | **the same**, `test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado`, with **the same list of five engines by the component `invocacion`** — that's N-a, not mine |
| Movements in the 175 previous | **zero** |
| `test_cerrojo.py` (11, of N-b) + `test_hito7.py` (42) | **53 passed** after the move |
| The track of the probe | **no new edges expired**: the expired remain the five of the `invocacion` |
| R21 | disposable lists before and after in the two arneses that create files; `git status` does not show a single file loose in the root |

**I haven't broken any test from a file that's not mine.**

---

## 8. The tests, and what fails without what

`pruebas/test_cerrojo_unico.py`, **11 tests, 1,7 s**. New and non-touched file of N-b, for integration to see an additive diff.

| Class | What's the matter |
|---|---|
| `CerrojoDeMaquina` | b1: two directories of separate locks, dead owner, metadata, and top `espera` |
| `EnlaceComoDestino` | b4: hard link in a process and **between processes**, and the regression of the destiny that arises between reserve and release |
| `ApiDelModulo` | that `cerrojo` not dependent on `filex`, context manager, and re-entry |

**That they fail by the fault they say they cover**, in the same batch and without touching
`git` — the same trick `FILEX_CERROJO_DESTINO` of N-b:

```
FILEX_CERROJO_MUTEX=0      -> 1 failed, 10 passed   (b1)
FILEX_CERROJO_IDENTIDAD=0  -> 2 failed,  9 passed   (b4, las dos)
sin ninguna de las dos     -> 11 passed
```

---

## 9. Proposals for `CLAUDE.md` — **NOT APPLIED**

The last set is the **32**; N-b proposed the **33** and the **34**, I'm still assuming that I'm still going to apply **35** and the **36**.

> **35. A handle does not prove where the object lives, and the missing permission may be in the DESCRIPTOR and not in the privilege — MEASURED** (`bench/cerrojo-unico.md` §2). A mutex with a name on it `Global\` **is created in this machine from a medium token of integrity, with `BUILTIN\Administradores` marked «only to refuse» and with `SeChangeNotifyPrivilege` as the sole privilege**, what **refute** I need to `SeCreateGlobalPrivilege` he checked where he lives, he didn't get to take it: `NtOpenMutant` on `\BaseNamedObjects\<sello>` open with `NTSTATUS=0` and an invented name da `0xC0000034`. **And the real pitfall is in the right track:** with descriptor **by default** DACL is `(el usuario)(BA)(SY)` and **«Everyone» is not**, so the object is global in the NAME and user in the ACCESO — another user would receive `ERROR_ACCESS_DENIED`, that a code in a hurry calls “no infrastructure” and **right in the case the mutex came to cover**. Created with explicit SDDL (`D:(A;;0x1F0001;;;WD)`) and **`ACCESS_DENIED` is treated as OCUPATE, never as degradation**. Costs **18,1 µs**. General: **when you measure a solution property, the ACTOR varies; if not, you are measuring your actor** — with a single user on the machine, the bad DACL would have gone unnoticed forever.

> **36. Inside a batch there is also a floor, and below it a difference is not a measure — MEASURED** (same as above §5.2). The project already knows that *«absolute figures of different tandas are not comparable; relative figures within a batch, yes»*. **The second half has a limit:** measuring `reservar+soltar` with and without a half that insulatedly costs **41,7 µs**, **in 2 of 3 sodas the version that does MORE work went out MORE BARATA** (−41 and −60 μs), because the noise between configurations of the same batch is of **±70 µs**. Publication of the difference would have given the holder *«machine exclusion comes out free and pays»*, that's fake. **Measure the isolated piece, not the difference between two totals containing it** — and if you can only measure by difference, **repeat the batch and see if the sign is preserved**. And a third notice of the same place: **a plausible explanation is not a mechanism.** *«The lock doesn't cross WSL2 because `/tmp` ubuntu is another file system»* was false — the `%TEMP%` Windows **it looks like** from `/mnt/c` and it is the same file—what does not cross is the lock, and it takes a **positive control** (two processes WSL2 they are excluded from each other on that same file) so that a "does not exclude" means something.

**And a change in the pitfall 26 and in the §1**, who have been short again:
where N-b proposed *«still being user, not machine»*, now it's **machine and user in Windows (modex `Global\` with explicit DACL), and still does not cross WSL2 — what doesn't cross is the lock, not the file**.

---

## 10. What opens this report

| # | Pending | Where |
|---|---|---|
| 1 | **WSL2.** None of the two primitives cross, and you know why | §3 |
| 2 | **Two real Windows users**, there's no | §6.2 |
| 3 | **Connect the GPU lock (C38)**: the API already has `espera`, but it demands to play `bench/lib/harness.sh`, which is L1 and they use it 47 files — and their `noclobber` is incompatible with a bytes range lock | §6.6 |
| 4 | **Connect the cancellation between processes** to `esta_libre`/`dueno` | §6.7 |
| 5 | **A COLGANTE link** continues to give two keys | §4.4 |
| 6 | **The window between detection and `move`** (b2 N-b): not opened, by order of priority | — |

---

## 11. Files

| File | Description |
|---|---|
| `filex/cerrojo.py` | The primitive, moved and expanded. The two mechanisms and the API of the three consumers |
| `filex/nucleo.py` | +96 / −119: delegates to `cerrojo`, and add `_identidad_destino`, `_claves_destino` and `_RESERVAS` |
| `pruebas/test_cerrojo_unico.py` | 11 tests, process with `subprocess` |
| `bench/salidas-cerrojo-unico/` | The five probes, the cost harness, their `.json` and their logs |
| `bench/salidas-cerrojo-unico/MANIFIESTO.md` | How it reproduces everything, including the probe that failed |
