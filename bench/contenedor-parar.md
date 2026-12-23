# Verification of container shutdown

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/contenedor-parar.md)

**Agent Q.** The residue that N-a left named after closing C34 (`bench/cancelacion-y-servicio.md` §4.4):

> *«The container's identifier is still indirect. It deduces from the bind mount because the order does not declare it **`--cidfile`** (or a
> `--name` unique) in `_argv_docker` and a `_EnContenedor.parar()` really — today
> `Motor.parar()` is a `return None` that **none** subclass overwrite—.»*

Outputs: `bench/salidas-contenedor/` (`MANIFIESTO.md`, `sonda_id.py`,
`sonda_id.json`, `arnes_contenedor.py`, `a4_medidas.json`).
Tests: `pruebas/test_cancelacion.py`, what happens from 13 to 20.

> **Tanda tagged `SUCIA`** — remote desktop session is on purpose (`CLAUDE.md` §3). Testimonials of the published batch: deriva **0,978** (without drift) and level **34,18 → 34,15 ms**, not exhausted
> **n = 9**. Without GPU and without taking the lock. **There is another agent (P) working on the machine**: absolute figures are not comparable to those of the N-a batch, and where they are compared are said to be.

---

## 0. Summary in six lines

| | Baseline (N-a) | a4 | |
|---|---|---|---|
| Killing only the client, container 2 later | **live 9 of 9** | **live 9 of 9** | proven premise — |
| Cancel: Dead container | **9 of 9** in 527,2 ms | **9 of 9** in **344,08 ms** | MEASURED, with the saving of batch |
| Boot race | 0 orphans of 9 | **0 orphans of 9** | MEASURED |
| Cancel a conversion kills the side | *it couldn't be checked* | **no: neighbor alive 9 of 9** | MEASURED — new |
| Cost of IDENTIFY to the container | 217,35 ms (`ps` + `inspect`) | **0,01 ms** (read `argv`) | **×21 735** — MEASURED |
| `Motor.parar()` | dead hook, 0 subclasses | **3 subclasses**, proven extreme to extreme | MEASURED |

And the price, which is paid in full: **play `filex/motor_contenedor.py` cadits the component `motor` of the three documentary probes**, besides the `invocacion` that had expired N-a. It was planned and accepted by the commission (§6).

---

## 1. The design decision was not deduced: it was probe

`CLAUDE.md` §5 he demands it, and here it mattered because **Docker's documentation describes the two flags, not what it's for MATAR**. What you decide is *when* the identifier is available and *what happens when the client dies* (`sonda_id.json`, image `alpine:latest`).

| Sonda | Question | Outcome — MEA |
|---|---|---|
| **S1** | Docker rejects a `--name` duplicate? | **Yes**: `rc=125`, *«Conflict. The container name "/filexq-sonda-..." is already in use»* |
| **S2** | `docker kill <nombre>` kills just like by ID? | Yes, `rc=0` in **238,7 ms**, container not alive after |
| **S3a** | When the `--cidfile`? | The file to **107,9 ms**, with the ID inside to **225,6 ms** |
| **S3b** | Docker refuses if the cidfile already exists? | **Yes**: `rc=125`, *«container ID file found, make sure the other container isn't running or delete …»* |
| **S3c** | `--rm` erase the cidfile when you leave? | **No, I survive** |
| **S4** | How long does each identifier take to serve? (n=9) | cidfile **314,7 ms** · name **686,1 ms** · sweeping of assemblies **880,0 ms** |
| **S5** | Solve the name with the CLIENTE already dead? | **Yes**, and there's the real case: `taskkill /F /T` the container is still alive and `docker kill <nombre>` kills him in **260,4 ms** |
| **S6** | The state **`Created`**: who sees it and who kills it? | `docker ps` **Don't list it**; `docker ps -a` yes. `docker kill` **fails** (`rc=1`, *«cannot kill container: ... is not running»*); **`docker rm -f` yes, he erases**, `rc=0` in 120,3 ms |

### Chose `--name`, and S4 says the opposite — why he ignored

**S4 favors `cidfile` (314,7 compared with 686,1 (ms) and still discarded.** Two motives, and the second is the one that decides:

1. **The measure S4 has a bias of order that I declare**: the loop first checks the cydfile — a local file reading, microseconds — and then the name, which demands a round-trip to the demon (~120–240 ms). The actual advantage of the parade is not that the container exists before, is that **detect it is local**. Number of S4 partly measure my loop, not just Docker.
2. **And it doesn't matter, because the cydfile is a FICHERO with its own life cycle, and its natural site is just the one that can't be.** The cidfile would live in the disposable directory R18 — and that's exactly the directory that the
   `finally` the core erases as soon as the client dies (`CLAUDE.md` §3: with the origin of the bind mount erased, `docker rm -f` returns *«did not receive an success event»*) reopened in another remedy:
   **with the cidfile inside the disposable, killing the client destroys the identifier**. Taking it out requires inventing a directory with its own cleaning — and S3b/S3c they say that **the file survives `--rm` and that Docker refuses to boot if it already exists**, so a failed cleaning leaves the engine unstable.

**The `--name` has none of those problems: he's INSIDE `argv`.** Whoever cancels already has the `argv` —`_EN_VUELO[ident] = (proc, argv)`—, so, I.D. costs zero readings of the demon and zero files S1 adds what is missing: **oneness is not a promise of my generator, the devil imposes it**.

**What the `--name` It doesn't fix, and we have to say it: the starter race.** The name does not exist before the container. S4 he measured it (686,1 ms of median until it responds) and M7 I quantify it in orphans, the wait of N-a is still in need of it.

---

## 2. What was done

### 2.1 `filex/motor_contenedor.py` — the order declares the container

`_argv_docker` add `--name <nombre>` right after `--rm --init`. The name stabs him **`invocacion.nombre_de_contenedor()`** and it has the shape
`filex-<pid en hex>-<uuid4>`.

Two decisions that are not aesthetic:

- **The format knows it `invocacion` and nobody else.** Whoever coins and validates are the same piece, so they can't diverge. `motor_contenedor` ask for a name; he doesn't know how it is.
- **The PID goes inside on purpose.** `CLAUDE.md` §4.31 says that in this machine the only attribute of a process is its line of orders. Here the **name of the container** says what process `filex` he threw it, which is what you can't know today about an orphan and the prefix `filex-` makes the whole family feel unthinkable:
  `docker ps -a --filter name=filex-`.

Also named `docker run` of `_sondear_binarios`: it's just
`invocacion.ejecutar`, then it's in the log by thread and it's cancelable, and without
`--name` I would **the only container of FileX that a cancellation would not reach**.

### 2.2 `filex/motor_contenedor.py` — `parar()` I really do

The problem was not to write the method, it was **who to stop**. `Motor.parar()` does not receive arguments and **the engine is unique to the entire process** —
`nucleo._un_salto` does `self.motores[arista.motor]`—. Save the name on
`self` would make two simultaneous conversions step on the identifier and one stop the container of the other: **pitfall 26 with a third resort**.

It's safe **by HILO** (`_HILO = threading.local()`), that is the same observation that N-a solved C34: a job runs whole in its own thread `_argv_docker`, which is the only place where a
`docker run` of a motor — **there's no way to get it out**, so it is not “a value to be remembered to fix”, which is the defect that this same file had already documented with `self._tope_dentro`.

`parar()` does `docker kill` **and** `docker rm -f`: the first one for which he runs, the second one for which he was created and did not start. Both are safe because the name was coined by FileX and S1 guarantees that it is unique.

### 2.3 `filex/invocacion.py` — the deduction, replaced

`_fuentes_de_montaje` and `_victimas` **they've been wiped out**. Instead,
`_nombre_contenedor_de(argv)`, read the `--name` of his own `argv`.

**And there's a new guarantee that there was no such thing.** The old identification was protected from the neighbor with a *convention*: not count the assemblies `readonly`, because the input is a user file that two conversions of the same file share. The new one is protected with a *preached about the identifier*: `_nombre_contenedor_de` **only returns a name that I marry
`_RE_NOMBRE`**, I mean one coined by this module `--name` that came within the order of the engine, or of the user's data, does not comply with it.
`matar_contenedor` and `barrer_contenedor` repeat the check at your door:
**there is no way in FileX to kill a container that FileX has not released.**

### 2.4 What ADDEN about N-a: the closing sweep

`cancelar_hilo` now three things in this order: **container, customer, sweep**.

The third is new and closes a hole that the deduction could not close `docker run` two things —**create a** the container and **- [Sighs] - [Screwing]**— and if the `taskkill` between the two, there's a container **created and not torn**. The three properties of that state are **MEASURED and are determinists** (S6, `sonda_id.json`): building it by hand
`docker create`,

- **`docker ps` don't list it** and `docker ps -a` yes — so a census of orphans with `docker ps` he's blind to him, and the sweeping of assemblies never saw him;
- **`docker kill` fails**, with `rc=1` and *«cannot kill container: ... is not running»*, so that the cancellation path does not reach;
- **`docker rm -f` yes, he erases**, `rc=0` in **120,3 ms** — and that **demands to have an identifier**, that it is just what the deduction lost when the client died, because the disposable disappeared with him.

**And the state actually appears in the cancellation window, though intermittently.** In the arm without defenses of M7 it's out **1 of 9 in state
`Created`** in a batch (`a4_m7_estado_created.json`) and **0 of 9** in another: it is the same way as the orphan 1 of 9 that chased N-a. **Honestly said: about that cell my two observers came to disagree** —two
`docker ps -a` one saw him and the other did not, and that's why the pitfall rests on S6, which is deterministic, and not in that observation.

**The sweep only shoots if the `kill` He didn't get it**, that's when the weird state can exist, if the container came running and killed himself, `--rm` cleans it up alone and one `docker rm -f` it would cost another way back to the devil (**238,7 ms**, S2) without changing anything.

---

## 3. The measures (`a4_medidas.json`, n=9)

### M1 — the premise, reproduced before nothing

Killing **only** the customer's tree, without touching the container:

| | Median | Route | Container 2 later |
|---|---:|---|---|
| `_matar_arbol` dry | **188,25 ms** | 167,5–199,6 | **live, 9 of 9** |

It is the independent confirmation, by fourth route, of the `CLAUDE.md` §3 (*kill `docker run` he doesn't kill the container, and `--rm` neither either*). **If this stopped playing, everything else would be left**, and that's why he goes first.

### M2 — the remedy

| | Median | Route | |
|---|---:|---|---|
| N-a, deducting from bind mount | 527,2 ms | — | dead 9 of 9 |
| **a4, by the name declared** | **344,08 ms** | 332,9–385,1 | **dead 9 of 9** |

`motivo == "cancelado"` in **9 of 9**, asa found in **9 of 9**, client dead **9 of 9**.

> **Salvedad, and he goes in bold because `CLAUDE.md` §3 demands:** are **two different tandas**, with another agent on the machine, and *«absolute figures of different tandas are not comparable»*. What is defendable is the **mechanism**: the old way was `docker ps -q` + `docker inspect` of the whole machine before killing (M3: **217,35 ms**), and the new one doesn't make either of us
> of 183 ms falls into that savings.

### M3 — the cost of IDENTIFY, A/B within the same batch

With a real container standing and the 6 of the project in the machine. **Not including
`docker kill`, which is the same by the two tracks**: what is compared is only what the statement saves.

| Via | Median | Matches |
|---|---:|---|
| Deduction by assembly (`ps -q` + `inspect`) | **217,35 ms** | 9 of 9 |
| Declaration (leer) `--name` of the `argv`) | **0,01 ms** | 9 of 9 |

**×21 735.** And there's something the quotient doesn't say: **deduction scale with the number of containers of the machine** —`docker inspect` receives the entire list—while the statement is O(1). In a machine 6 containers 217 ms; in one of 60, more.

### M4 — the start race is still closed

Cancelled **with the `Popen` already registered** —the customer CORRE—and without waiting for the container to exist:

| | |
|---|---|
| The container existed when canceled | **0 of 9** *(the window is real)* |
| Orphans later | **0 of 9** |
| Median of `cancelar_hilo` | 711,38 ms |

The 711 ms are the wait: `docker kill` fails until the container starts, and S4 measures that apparition 686,1 ms of median. **It is time that you pay only when you cancel on the first second of a conversion.**

> **And here's a self-correction worth it.** The first version of this harness was waiting for the **thread** would start, rather than waiting for the `Popen` I was registered with that `cancelar_hilo` back `False` in **0,01 ms**,
> `ejecutar()` I was going out for the brand without launching anything **there was no container**: they're out **0 orphans of 9 that they proved absolutely nothing**. This is pitfall 25 in arne version — two different causes with the same success story — and it was about to be published as “the race is still closed».

### M5 — what N-a couldn't check: the neighbor

Two simultaneous conversions than **share to the work directory** —the worst case imaginable, which in production does not occur because the disposable R18 is private—and a:

| | |
|---|---|
| They've opened the two containers | 9 of 9 |
| The canceled dies | **9 of 9** |
| **The neighbor's still alive** | **9 of 9** |

This is the fault that the assembly `readonly` would have caused if it had been counted as an identifier: two conversions **of the same input file** share the `.Mounts.Source` with the name there is no shared resource to confuse. **The identifier is CONTENDEOR, not a resource.**

### M6 — cost on the normal road

| | Midsize (n=2001) |
|---|---:|
| Inquire the name | **2,9 µs** |
| `_argv_docker` full, with name | **4,0 µs** |

About a documentary conversion **1 770,6 ms** (the one of N-a, `html→pdf`), coining the name is the **0,00016 %**. It is the only thing that is always paid for; everything else runs when canceling or after the top is exhausted.

### M7 — the two defenses, one against the other

M4 measure the **wait**, not the **sweeping**: wait finds the container,
`docker kill` kills him, and the sweep never gets shot. To have something to do, you have to cancel the regime before C34 (`ESPERA_CONTENEDOR = 0`). Three arms, client running and container not yet, n=9 each one:

| Arm band | Orphans | Median |
|---|---|---:|
| **No wait or sweep** (before C34) | **9 of 9** | 256,75 ms |
| Just swept (`rm -f` of the name, without waiting) | **0 of 9** | 520,25 ms |
| Just wait (N-a) | **0 of 9** | 685,75 ms |

Three things read here:

1. **Without either, the orphan is systematic in this window: 9 of 9.** N-a saw 1 of 9 because his harness waited for the thread; with the `Popen` already registered, the window is always closed.
2. **Either of you, separately, enough**: 0 of 9. They are not redundant by neglect: the wait kills the container **while the client lives**, which is what guarantees the order « container before client» and avoids the *«did not receive an success event»*. The sweep runs after and competes with the `finally` that's why the wait goes first and the sweep is the network.
3. **The sweep closes the race**, and in 165 less. It is an option than deduction by assemblies **I couldn't offer**, because when the customer dies the origin of the bind mount disappears and there is nothing left to name.

---

## 4. What a4 **NO** covers

1. **Cancellation remains of PROCESS.** The thread-based record lives in the memory of a `filex`. It's the residue 1 of N-a and not touched: the declared name **yes** crosses processes — it is in `argv` and the devil—but whoever wants to use it from another process needs to read that `argv`, and that requires the channel with a name or the command file for work that N-a left
   **PENDING**.
2. **The sweep covers the state `Created`, but I haven't seen him cover it *in production configuration*.** The MEASURE is: (a) about a `Created` hand-built, `docker kill` flaws and `docker rm -f` works (S6, determinist); (b) the state appears in the cancellation window, 1 of 9 in a sludge M7; and (c) the sweep alone, without waiting, leaves 0 orphans of 9.
   What **no** I have managed to provoke at will is the exact conjunction — container `Created` **and** waits exhausted **and** swept it out—because with `ESPERA_CONTENEDOR = 3 s` the wait almost always comes before *necessary* in production, and not just enough, it is **PENDING**.
3. **`parar()` it's from the HILO, not from work.** If a step will launch two containers from the same thread, `_HILO.contenedor` I'd only have the last one.
   It's the residue 2 of N-a with another face.
4. **There is no inventory of orphans, but now you can do it.** The prefix
   `filex-` and the PID in the name make a census
   `docker ps -a --filter name=filex-` filtered by `_RE_NOMBRE` — that's what the harness does. **Nobody executes it in production**: go on **PENDING**, but it's stopped being impossible, which is what it was.
5. **One `docker`, one machine.** All this is worth for a local demon.
   With `DOCKER_HOST` remote or `docker context`, `docker kill <nombre>` goes to the devil who says the environment, and that environment doesn't fix FileX. **PENDING.**
6. **NATIVE engines remain the same.** `_matar_arbol` I already declared that to kill the tree *«is the minimum, not the guarantee»*. A4 doesn't touch that.

---

## 5. The suite

| | Before | After |
|---|---|---|
| `python -m pytest pruebas/ -q` | 175 passed, 6 skipped, 1 failed | **182 passed, 6 skipped, 1 failed** |

**+7 tests, and the same only red.** Movements, one by one:

1. **+7 net `pruebas/test_cancelacion.py`** (13 → 20). They're taken away 2 and add 9:
   - **Quited** `test_la_entrada_readonly_no_identifica_al_contenedor`: claimed ownership `_fuentes_de_montaje`, that no longer exists. **What he claimed was still proven, and better**: `test_cancelar_una_conversion_NO_toca_el_contenedor_de_la_de_al_lado` checks it with two real containers instead of a string list.
   - **Rewrite** `test_un_motor_nativo_no_dispara_la_caza_de_contenedores`, which now covers also `_barrer_contenedor_de`.
   - **New**: the order declares the container · each invocation coins a different name (50 of 50) · only one name is accepted coined by FileX · the hook
     `parar()` he's no longer dead · `parar()` without container in this thread does nothing · canceling on the startup does not leave orphan · the neighbor survives ·
     `parar()` for the container when you shoot the top off.
2. **The expected red is still the same**,
   `test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado`, and now you name **more**: to the `invocacion` of the five engines is added to
   **`motor`** of the three documentaries (`doc_libreoffice`, `doc_pandoc`,
   `doc_calibre`), because `motor_contenedor.py` changed. **It was planned and accepted by the commission.** It's not touched `filex/huella.py`, neither the field
   `huella` of any `filex/sondeo/*.json`, and it's not resonated.
3. **0 movements in the rest**, including 6 tests of `test_hito5.py` that index `argv` of `_argv_docker`: they all do **relative to the name of the image** (`a[a.index("filex-c13") + 4]`), so insert `--name` before the image didn't move them.

### A test from another file **no** I've arranged

None, but there is a **test harness** broken foreigner, and I say it here because it's the same kind of debt:

> **`bench/salidas-cancelacion/arnes_cancelacion.py` (N-a) no longer executes their blocks M3 and M5.** Call `invocacion._fuentes_de_montaje`, that this work has been erased. **I didn't touch it** —is of their cast—and their figures remain published in `c34_medidas.json` and reproduced here by the new way (M1 and M2). Whoever wants to relive it has to replace those two calls with it
> `invocacion._nombre_contenedor_de`.

---

## 6. Container census

`docker ps -a`, **before and after each of the four tandas**:

```
filex-convertx           Up 40 hours
filex-snapotter          Up 40 hours (healthy)
filex-snapotter-pg       Up 40 hours (healthy)
filex-snapotter-redis    Up 40 hours (healthy)
filex-gotenberg8         Up 40 hours (healthy)
filex-gotenberg          Exited (255) 3 weeks ago
```

**6 before, 6 orphans with the shape `filex-<pid>-<uuid4>`: 0.**

And a warning about the census itself, which cost a false reading: **filtering by the prefix `filex-` it's not worth it**, because the five permanent containers of the project start the same. The first version of the harness gave
`huerfanos_de_filex: ["filex-snapotter-redis"]`. The correct filter is the full regular expression, which is the one that coins `nombre_de_contenedor()`.

---

## 7. Reproduction

```
python bench/salidas-contenedor/sonda_id.py            # S1-S5, ~2 min
python bench/salidas-contenedor/arnes_contenedor.py    # M1-M7, ~15 min
python -m pytest pruebas/test_cancelacion.py -q        # 20 pruebas, ~22 s
```

**Notice, it repeats because it happened again:** a *worktree* new
`corpus/` as **Git LFS pointers** and that makes it fail 15 tests for “the engine rejected conversion”, indistinguishable from a real regression.
`corpus/imagen/tipico.png` # And yet # **42 855 B**; if he weighs 130, `git lfs checkout` inside the *worktree* it fixes without a net.

---

## 8. Fridges tocquered

| File | What |
|---|---|
| `filex/invocacion.py` | `nombre_de_contenedor`, `_nombre_contenedor_de`, `matar_contenedor`, `barrer_contenedor`, `_barrer_contenedor_de`, `_docker_ok`; **deleted** `_fuentes_de_montaje` and `_victimas` |
| `filex/motor_contenedor.py` | `--name` in `_argv_docker` and in `_sondear_binarios`, `_HILO`, `_EnContenedor.parar()` |
| `pruebas/test_cancelacion.py` | 13 → 20 tests |
| `bench/contenedor-parar.md` | this report |
| `bench/salidas-contenedor/` | **new**: sonda, harness, two JSON and `MANIFIESTO.md` |

**It's not touched** `filex/nucleo.py`, `filex/cerrojo.py`, `filex/motores.py`,
`filex/servicio.py`, `filex/mcp.py`, `filex/api.py`, `filex/watcher.py`,
`filex/huella.py`, `filex/sondeo.py`, `filex/sondeo/*.json`, `pruebas/test_hito5.py`,
`pruebas/test_sondeo.py`, `pruebas/test_cerrojo.py`, no master document or report of any `bench/` that's not mine.

> `filex/motores.py` I was in my cast **it's not necessary to touch it**:
> `Motor.parar()` already had the correct signature and documentation; what was missing was a subclass that implemented it.

---

## 9. Proposed pitfalls — **NOT APPLIED**

Numerated from the 35 (N-b proposed the 33 and the 34). **I haven't written them in
`CLAUDE.md`.**

**35. `docker ps` It does not see all the containers, and he who eslayers is just the one who leaves orphans — MEASURED** (`bench/contenedor-parar.md` §1 S6, §2.4). The customer of `docker run` **create** the container and then it **start**; kill the client between the two things leaves a container in state `Created`, and about that state — purposely built `docker create`, without races—three
answers: **`docker ps` Don't list it** (only list those running) while
`docker ps -a` yes; **`docker kill` FALLA** with `rc=1` and *«cannot kill container:
… is not running»*; and **`docker rm -f` yes, he erases**, `rc=0` in 120,3 ms. In the cancellation window appears intermittently: **1 of 9** in an arm without defenses, 0 of 9 in another. **Count orphans with `docker ps -a`, never with
`docker ps`, and kill them with `docker rm -f`, not with `docker kill`.** Design workbook: **that can only be done if the order DECLAREs the identifier** — when the client dies, the disposable R18 he disappears and with him `.Mounts.Source` from which it was deducted, so a container `Created` without `--name` is unnamed and immatable.

**36. A career harness that awaits the HILO measures the wrong race, and goes green — MEASURED** (same as above §3 M4). Waiting for the thread of work to start is not waiting for the `Popen` exist: canceling in that window, `cancelar_hilo` returns `False` in **0,01 ms**, `ejecutar()` it's out by the brand **without launching the process** and there is no container **0 orphans of 9 that
they're not trying anything**, and with the right window — waiting for `_EN_VUELO[ident]`— the same regime without defenses gives **9 orphans of 9**. This is pitfall 25 in version of harness: **two different causes with the same success pin.**
**Record if the condition you say reproduce was given** (`existia_al_cancelar` in each cell), not only the result.

**37. A `--cidfile` is a FICHERO, with everything that it drags — MEASURED** (same as above §1, `sonda_id.json` S3). Three things that the documentation does not highlight and that discard it as a identifier of a container that must be killed: (a) **`--rm` He doesn't erase it when he gets out**; (b) **Docker refuses to boot if the file already exists**, with `rc=125` and *«container ID file found»*, so a cleaning that
fails to leave the engine unfeasible; and (c) your natural site would be the disposable directory R18, **that is just the one who gets wiped out when the client dies** —the same aggravating agent already measured, re-appeared in another resource `--name` only one is inside the `argv`, has no life cycle, and **his uniqueness imposes it the devil**: a duplicate comes out with `rc=125` and *«Conflict. The container name ... is
already in use»*, I mean a visible error instead of a silent hit.
