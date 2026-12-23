# Cancellation and separation of the service and protocol layers

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/cancelacion-y-servicio.md)

**Agent N-a.** Two inventory pending: **C34** (`job cancelar` I didn't kill the process tree) and **N6** (`Servicio` and `Trabajos` they were no longer MCP).

Outputs: `bench/salidas-cancelacion/` (`MANIFIESTO.md`, `c34_medidas.json`,
`c34_carrera_arranque.json`, `arnes_cancelacion.py`).
Tests: `pruebas/test_cancelacion.py` (13, all fail without the arrangement).

> **Tanda tagged `SUCIA`** — remote desktop session is on purpose (`CLAUDE.md` §3). Testimonials of the published batch: deriva **0,798** (without drift) and level **34,92 → 26,97 ms**. Mid-size **n = 9**. Without GPU.

---

## 0. Summary in five lines

| | Before | After | |
|---|---:|---:|---|
| Cancel a flight engine (invocation) | **5 156,14 ms** (= his top) | **155,13 ms** | ×33,2 — MEASURED |
| Cancel a conversion by `Servicio` | **21 741,8 ms** (until the end) | **279,6 ms** | ×77,8 — MEASURED |
| Container after canceling | **live, 9 of 9** | **dead, 9 of 9** | MEASURED |
| Asa end on the normal road | — | **0,7 µs (0,0026 %)** | MEASURED |
| `filex/mcp.py` | **45 123 B / 994 lines** | **26 968 B / 579 lines** | −40,2 % |

And the price, which is paid in full and not dissimulated: **play `filex/invocacion.py` the probe of the five engines and the graph falls from 210 edges `real` to 57** (§4). It's the mechanism introduced in commit `13181f6` working exactly as designed.

---

## 1. C34 — what was there, and why wasn't it theoretical

`filex/mcp.py:826-833` I was telling the truth about myself:

> *PENDING, and it is said: this stops the work ENTRE steps, does not kill the engine in flight. [...] for that `invocacion.ejecutar` I'd have to return a handle from the
> `Popen`.*

`job(job_id, "cancelar")` I put a `threading.Event` that was only consulted in the loop `batch`. Consequences measures:

- **At the level of invocation** the engine was still running until it was exhausted 5 s: **5 156,14 ms** of medium, and `motivo == "tiempo_agotado"` in **9 of 9**. With the actual MCP top (`TIMEOUT_MCP = 300 s`) the wait would be **up to five minutes**.
- **Extreme to extreme**, `tipico.mp4 → webm` by `Servicio`: canceling didn't change anything and the job ended up **21 741,8 ms**, with state `completed`. That is: *it was asked to cancel a conversion and the conversion was gone*.

It is not theoretical for one more reason, already MEASURED in this repository (`CLAUDE.md` §3,
`bench/hito5-documental.md` §1): **kill `docker run` he doesn't kill the container**, and three `soffice` hanged survived 37 minutes to a `taskkill /F /T`.

## 2. C34 — solution: the handle is not returned, it is made ALCANZABLE

The commentary requested that `ejecutar` **back** the `Popen`. That forces the handle to be threaded `FileX.convertir` → `_un_salto` → `ejecutar` and invent a work identifier that the core doesn't have to know. **And it wasn't necessary**, by an observation that the design itself already guaranteed:

> **A job runs in full on its own thread.** `servicio.py` starts
> `threading.Thread(target=corre, …)` and all conversion—the N steps, the contract, the disposable—is there. So, *«the invocation in flight of this work»* and *«the invocation in flight of this thread»* they're the same thing.

`filex/invocacion.py` now carry a record `{ident de hilo → (Popen, argv)}` and three functions: `cancelar_hilo`, `hilo_cancelado`, `olvidar_hilo`.
**`filex/nucleo.py` doesn't change a line** — which was also a cast requirement, because it was had by another agent.

Three details that are not ornamented:

1. **The brand, besides the handle.** `cancelar_hilo` mark the thread *and* between two steps there is no `Popen` to reach, and without the mark the cancellation would be lost right in that window; `ejecutar()` the query before booting, so a two-leap road canceled on the first **no, no, no, no** (`test_un_hilo_cancelado_no_arranca_el_siguiente_motor`).
2. **The window in `Popen()` and registration.** It closes by checking the mark
   *inside* the same lock with which it is recorded: if the cancellation passed through there, it did not see the handle and it kills at that point. Without this, that window leaves an immortal motor.
3. **`cancelado` is not `agotado` nor “the engine rejected».** `Resultado` wins a field and `motivo` returns `"cancelado"`. This is pitfall 25 of `CLAUDE.md` in another way: *two different causes with the same fault*. With that the work ends in **`cancelled`**, not in `failed` — MEASURED, 9 of 9.

### Numbers (M1 and M2, `c34_medidas.json`)

| Measured | Via | Midsize (n=9) | Route |
|---|---|---:|---|
| M1 invocation (`ffmpeg` eternal, tope 5 s) | cooperative (what was there)) | **5 156,14 ms** | 5 127–5 202 |
| M1 invocation | `cancelar_hilo` | **155,13 ms** | 134–175 |
| M2 service (`tipico.mp4 → webm`) | without cancelling | **21 741,8 ms** | 21 164–24 003 |
| M2 service | `job(…, "cancelar")` | **279,6 ms** | 270–329 |

**×33,2 and ×77,8.** The 155 ms M1 are the cost of `taskkill /F /T` and the
`communicate` the 280 ms M2 add the aborted contract and the deletion of the disposable R18.

## 3. The step in CONTENTION — what the order requested, with the exact words

**It does solve it, and he had to measure it twice to believe it.**

A documentary step is `docker run --rm --init --entrypoint timeout … -k 5 N`.
Killing the tree kills the tree **client** from Docker 9 cells (M3, `docker run … sleep 120` with bind mount):

| What's going on | Container 2 later |
|---|---|
| only the client (`_matar_arbol`) | **`contenedor_vivo` 9 of 9** |
| client **and** container | **`contenedor_muerto` 9 of 9** |

It is the independent confirmation of the MEA `CLAUDE.md` §3 for a third route, and `--rm`, that is not enough.

The remedy lives in `invocacion._matar_contenedor_de(argv)` and it just shoots if
`argv` is a `docker run`: identify the container by **origin of your bind mount deed**, that Docker returns **literally** in `.Mounts.Source` —probe in execution, not deduced: on this machine the Windows route with normal bars returns as, without translating to `/run/desktop/mnt/host/…`—.
Cost: **527,2 ms** of medium (`docker ps` + `docker inspect` + `docker kill` with 5 containers standing).

Three decisions that came out of measure, not thinking:

- **The FIRST container, the customer after.** As soon as the client dies, the thread of work comes out of `communicate`, returns to the core and its `finally`
  **erase the disposable**, that is the origin of the bind mount. That is exactly the aggravating already measured — with the origin erased, `docker rm -f` returns *«did not receive an success event»*—. The other way around there's no race.
- **The assemblies `readonly` they don't identify anything.** The engine is two things: the disposable (written, unique by conversion) and the **input** in only reading, which is a user file. Two conversions from the same file share the second, so counting it would turn the cancellation into a weapon against the neighbor’s work — the pitfall 26 again, with another shared resource.
- **There's a ARTRAKE CARRERA, and it was seen because it was measured —.** In the first round of M5, **1 of 9** cancellations left an orphan container (`c34_carrera_arranque.json`, `contenedores_vivos_despues = [1,0,0,0,0,0,0,0,0]`), and it was just the quickest cancellation (399 ms). The reason: between the client and the demon **create** the container pass hundreds of milliseconds, and in that window `docker ps` he's closing up insisting
  up to `ESPERA_CONTENEDOR = 3 s` **as long as the client remains alive** —which is the window in which the disposable has not yet been erased:
  **0 orphans in 9 of 9**, two sodas in a row.

### M5 — end to end with a container motor

`html → pdf` by `doc_libreoffice`, by the same door that use the four surfaces:

| | Midsize (n=9) |
|---|---:|
| without cancelling | **1 770,6 ms** (`completed` 9/9) |
| `job(…, "cancelar")` | **589,2 ms** (`cancelled` 9/9, `motor_detenido=True`) |
| running containers 2 later | **0, nine** |

**The time gain here is just ×3,0, and to say it matters:** value C34 in container **it's not latency, it's not a living container**. With a heavy documentary conversion the gain of time would be that of M2; with a light is small — and the orphan 37 minutes would have given.

## 4. What C34 **NO** covers

1. **It's PROCESS.** The record lives in the memory of a `filex`. Cancel a work read from another process does not reach your `Popen`, **and the answer says it instead of pretending**: `motor_detenido: false` and *«work does not run in this process»*. It is the same declared scope as the lock of destinations `nucleo.py` (pitfall 26). **PENDING**: close it between processes needs a channel with a name or a command file for work.
2. **A thread, an invocation.** If a step would ever launch two parallel engines from the same thread, in the record it would only be the last.
3. **The `ident` of thread are recycled.** `olvidar_hilo()` it's not optional:
   `servicio.py` the flame in a `finally` in the two jobs, whoever adds a third kind of work has to do the same, and **that's a discipline to remember**, which is just what this repository avoids in the invocations. Close it well asks for a wrapping `with invocacion.hilo_de(t):` — **PENDING**.
4. **The container's identifier is still indirect.** It deduces from bind mount because the order does not declare it **`--cidfile`** (or a
   `--name` unique) in `_argv_docker` and a `_EnContenedor.parar()` really — today
   `Motor.parar()` is a `return None` that **none** subclass overwrite—.
   It's not done here for two reasons, and they're both told: `filex/motor_contenedor.py` it's from another cast, and touching it **the print would also expire `motor` of the three documentary probes**, which is a greater cost than that already paid.
   **PENDING, with the file and the line named.**
5. **No orphan inventory.** `_matar_arbol` I already declared that to kill the tree *«is the minimum, not the guarantee»*. It's still the same for native engines.

---

## 5. N6 — service outside the protocol module

`filex/mcp.py` they were **45 123 B / 994 lines** and contained `Trabajo`, `Trabajos` and
`Servicio`. The test that they were no longer of MCP was in two imports:

```
filex/api.py:76      from .mcp import Servicio, Trabajos
filex/watcher.py:59  from .mcp import COMPLETADO, FALLIDO, Trabajos
```

**Two surfaces that do not speak MCP importing from the protocol module.** Is R10 in its reverse form: it is not validation that falls to the surface, it is
**core trapped inside a**.

Now: `filex/servicio.py` (**24 134 B / 524 lines**) with `Trabajo`, `Trabajos`,
`Servicio`, the budgets of top (`TIMEOUT_MCP`, `TIMEOUT_MAXIMO`,
`SONDEO_MS`) and the SEP state vocabulary-1686. `filex/mcp.py` remains in
**26 968 B / 579 lines** (−40,2 %) with what is the protocol: the catalogue, the *roots* and the server.

### The decision that requested the commission: **NO REEXPORT**

`filex/mcp.py` **no** leaves an alias of compatibility:

1. An alias would keep the old answer alive *«where the work lives?»*, that is exactly the one N6 the coupling would continue, in silence.
2. **There are no external users**: is a research repository and the importers' census fits into four lines.
3. The proof that the separation is real can be automated, and has been done: `test_ninguna_superficie_entra_por_la_puerta_vieja` runs through the AST of all `.py` of `filex/` and `pruebas/` and fails if any one takes `Servicio`,
   `Trabajo`, `Trabajos` or the four states of `filex.mcp`. With re-export that test would be impossible to write.

**Honest Matiz:** `filex/mcp.py` yes `from .servicio import Servicio, Trabajos`, because you can't build a server without your service, and that leaves
`filex.mcp.Servicio` accessible **for own use**, not a documented alias, and the previous test is responsible for anyone else coming in. The arrow now points in the right sense: the protocol depends on the service, and `test_servicio_no_importa_el_protocolo` checks that there is no return.

### Structural Testing R10 (`pruebas/test_hito7.py:225`)

Affirmed the verbatim text `"from .mcp import Servicio, Trabajos"` inside
`api.py`. **It's been updated, not deleted**: continues to test the same — that the API does not re-implement the kernel — with the correct way (`from .servicio import …`), and added to it `assertNotIn("from .mcp import", …)`. The claim does not change;
changes its direction, which was itself part of the flaw.

---

## 6. The impact on the probe — the print worked, and it pays full

Before I touch anything, and then:

```
antes    {'sin_huella': [], 'caducados': {}, 'build_distinto': []}
         {'real': 210, 'nominal': 5}

después  caducados: {'imagemagick': ['invocacion'], 'ffmpeg': ['invocacion'],
                     'doc_libreoffice': ['invocacion'], 'doc_pandoc': ['invocacion'],
                     'doc_calibre': ['invocacion']}
         {'sin_sondear': 155, 'real': 57, 'nominal': 3}
```

**The exact fall: 210 → 57 edges `real` and 5 → 3 `nominal`; 155 they go on to
`sin_sondear`** (153 actual + 2 the notice of the order was prescribed «210 to 57 and the 153 from the disk to `sin_sondear`»: **match the unit**, with the accuracy that the ones that are lost are 155, no 153, 'Cause two of them fall too
`nominal`.

Footprint components, before and after:

| Component | Before | After |
|---|---|---|
| `invocacion` | `de4a69976377acb8` | `9cc8c5ee57d3f27d` |
| `contrato` | `6af6b556299be217` | `6af6b556299be217` (without moving) |
| `motor` (the five) | — | **without moving** |

**The mechanism was well behaved and I say it as refutation of my own initial suspicion.** I went into this commission looking for a solution that doesn't touch
`invocacion.py`, because the warning said the best solution would be that. **There is no, and the expiration is also CORRECTA, not a false positive:**

- `nucleo.py` it's out of my cast and it's who calls `ejecutar`, so the only place where the handle can be published is inside `ejecutar`.
- And even though the print `invocacion` out **call closure** from
  `ejecutar` —like the one `contrato`, instead of the entire file— **it would be the same**: the change is inside `ejecutar`. So the thick granularity of this component has cost nothing in this particular case: the fine affinity would have given the same result.
- And the expiration is not superstitious: `ejecutar` can now **return without launching the process** (thread already canceled) and **dying for a hand of others**. That changes the `rc` marking is the right thing to do.

**What I have NOT done, by explicit instruction of the order: resonate.** It's a lot of container hours and it wasn't the job **PENDING, nominated**:

> Re-run the three probing harnesses —`bench/salidas-sondeo-im/sonda_im.py`,
> `bench/salidas-sondeo-ff/sondear_ff.py` and `bench/salidas-sondeo-doc/_sonda23.py` with their JSON writers—and reseal `filex/sondeo/*.json` until then the graph declares **57 edges `real`** and the other 155 `sin_sondear`, that is the honest degradation that the design wanted:
> **prefers to say “I don’t know” to inherit 20 false measures of 21.**

**And this has a coordinating consequence that should be written:** any future change in `invocacion.py` it costs a complete resonance of the five engines. It is the most expensive file of the repository to play, and until today it has changed **0 times from the initial commit** —he says it himself `huella.py`—.
This is the first `invocacion.py` and resonating once is worth more than five loose arrangements.

---

## 7. The suite

| | Before | After |
|---|---|---|
| `python -m pytest pruebas/ -q` | 151 passed, 6 skipped | **163 passed, 6 skipped, 1 failed** |

The three movements, one by one:

1. **+13**: `pruebas/test_cancelacion.py`, new 13 fail without the arrangement (4 asa, 2 extreme to extreme service, 3 container, 4 of N6).
2. **−1 new failure**: `test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado`.
   **It's the test that N-huella wrote so this wouldn't happen in silence, and he's doing his job.** Your message is explicit: *«you have to RESONDEAR and reseal, not edit the footprint»*, so **the fingerprint of the probing files has not been touched**. It closes by resonating (§6), not editing.
3. **0 movements in the rest**: the 151 continue to pass, including
   `test_hito7.py::test_la_api_no_reimplementa_el_servicio` with its updated structural statement.

> **Reproduction notice:** the *worktree* I came with `corpus/` in Git LFS pointers and that made it fail 15 "the engine rejected conversion" – nothing to do with this job—. `git lfs pull` inside the *worktree* he fixes it.
> It deserves to be written: the failure mode is indistinguishable from a real regression.

---

## 8. Cost of the arrangement on the normal path

`M4`: the record are two locks, an insertion and a deleted in a dictionary. **0,7 μs of median**, compared with **27,3 ms** of the cheapest invocation that exists (`ffmpeg -version`): **0,0026 %**. About a real conversion 21,7 it's a s **0,000003 %**. The hunt of the container **don't pay** on the normal road: it only shoots when canceling, and only if `argv[0]` is `docker` and
`argv[1:3]` contains `run`.

## 9. Fridges tocquered

| File | What |
|---|---|
| `filex/servicio.py` | **new**: `Trabajo`, `Trabajos`, `Servicio`, topes and states |
| `filex/mcp.py` | −40,2 %: left catalogue, *roots* and server |
| `filex/invocacion.py` | record by thread, `cancelar_hilo`, `Resultado.cancelado`, death of the container |
| `filex/api.py` | a line of import |
| `filex/watcher.py` | a line of import |
| `pruebas/test_hito4.py` | `M.*` → `S.*` where the name moved |
| `pruebas/test_hito7.py` | only the structural affirmation of R10 (line 225) and its import |
| `pruebas/test_cancelacion.py` | **new**, 13 tests |
| `bench/salidas-cancelacion/` | **new**: harness, two JSON and `MANIFIESTO.md` |

**It's not touched** `filex/nucleo.py`, `filex/motores.py`, `filex/motor_contenedor.py`,
`filex/sondeo/*.json` nor any master document.
