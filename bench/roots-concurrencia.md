# Concurrent access to cached roots (N34)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/roots-concurrencia.md)

**Round 15, CPU lane, worker3.** Close the line **N34**, that
`bench/mcp-cabos-y-techos.md` §2.4 (worker2, round 14) left **measures and without deciding**.

**Decision: SERIALIZAR** —candidate **D**: asynchronous lock held through `await`, and **no result born of a fault seals**—. Costs
**0,5 μs of median on the hot road**, that's the same as it used to cost before because the hot road **he doesn't get to touch the new lock**, and **doesn't make the case worse** (a customer who does not answer). With that, N concurrent tools pass from **N going back 1** and the final status of the session ceases to depend on the termination order.

**And along the way two failures came out that are not of concurrence and live in the same function, one of them a total escape of the confinement.** All three are arranged in `filex/mcp.py`, with three tests **flaws 3 of 3 against the previous code**.

| Marks | What |
|---|---|
| **MEASURED** | Everything about §1 to §5, with `bench/salidas-roots-concurrencia/carrera_{antes,despues}.json` |
| **PENDING** | The REAL Latency of a `roots/list` cable (§6.1) and mixed roots (§4.3) |

**Toughing of the measure:** `.venv-mcp-filex\Scripts\python.exe`, **3.11.9 win32**, `mcp` **2.0.0**, resolution `perf_counter` **1e-07 s** (pitfall 62:
the instrument is asked before chronometer **don't clear up**:
there is another worker on the same lane — CPU on the **42 %**, **424 processes**, **12
`python` live** when you start the suite.

---

## 0. What is inherited, and what was needed to add to it

§2.4 I'm afraid that **two tools that enter at once with the cold cache produce 2 `roots/list`, no 1**, because `threading.Lock` of `asegurar()` gets loose before `await`. And he leaves it unresolved **intentionally**, with this argument:

> *«It is not a correctional fault—the calculation is undeniable and the two calls give the same—but it contradicts what "squalled by session" makes believe»*.

**The question that decides the row is not how many rounds there are: is if the two calls can give the same thing.** And since the settlement of M3 —of the same round, which stopped sealing a transient failure— **they can't**: two concurrent calls can receive answers other than the same client, and then what remains written in the session decides **which ends the last**.

## 1. The harness, and its control (pitfall 114, written yesterday by worker2)

`bench/salidas-roots-concurrencia/sonda_carrera.py` it's a copy of its own —§1 of
`CLAUDE.md`: an output file by agent—with the same double session and its suspension point where a `roots/list` I'd have the right way back.

**Arne control, N0 — MEASURED:**

| Double | `roots/list` | simultaneous entries | the two of them respond |
|---|---|---|---|
| **without ceding the loop** *(negative control)* | 1 | **1** | yes |
| **yielding** | **2** | **2** | yes |

Reproduces §2.4 and here comes the first find, which is **of the harness and against myself**:

> ### 1.1 Negative control stopped discriminating as soon as I fixed the object
>
> Under the arrangement, the two cells of the N0 give **1 and 1**: the pair “cedes / does not yield” no longer shows that there was overlap, because the object no longer produces two rounds or even if there is. The harness continued to print its verdict and that verdict became **`el_arnes_mide_concurrencia: false`** about a harness that worked perfectly.
>
> Is the **pitfall 65** —*when a test documenting an old fault gets green alone, ask yourself what defense is covering it*— applied to
> **control of a harness** instead of a test. **The remedy is to keep the subject with the defect:** the probe brings `A_Historico`, that reimplements the
> `asegurar` before N34, and N0 with that control re-discriminate **on a permanent basis**, and tip the candidate table has its reference row after the arrangement:
>
> | Subject, double-heading | `roots/list` | simultaneous |
> |---|---|---|
> | `A_historico` | **2** | 2 |
> | production (today) | **1** | 1 |

## 2. The candidate table — MEASURED (pitfall) 51)

Four candidates, measured **about the code before** (batch
`carrera_antes.json`), each as subclass of the injected production class before `construir()`, so the road exercised is still
`on_call_tool → gestor.asegurar` (pitfall 109).

| Candidate | `roots/list` with N=1/2/4/8 | the order changes the final state? | seals a wider confining than the intersection? | hot cache (mediana) | with a `roots/list` that he doesn't come back |
|---|---|---|---|---|---|
| **A — today** (accept the race) | **1 / 2 / 4 / 8** | **YES** | **YES** | 0,4 µs | 2 requests hung, 0 respond |
| **B — serialize** | 1 / 1 / 1 / 1 | no | **YES** | 0,6 µs | 1 hung, 0 respond |
| **C — first sealant wins** (without serializing) | 1 / 2 / 4 / 8 | no | **YES** | 0,5 µs | 2 hung, 0 respond |
| **D — serialize + do not seal bugs** | **1 / 1 / 1 / 1** | **no** | **no** | **0,4 µs** | 1 hung, 0 respond |

**Wall time with N=8**: A **64,33 ms**, B **57,03**, C **60,20**, D **64,30**. The four are inside the noise of the batch: **serializing doesn't cost wall time**, because what they used to be 8 requests **parallel** it's just that 1 request that the other 7 wait, and the 8 they already paid for that.
*(The cell `D` with N=1 returned 134,2 ms, the start of the batch; it is declared and not used — pitfall 36: below the noise floor a difference is not a measure.)*

**Winner: D.** B and C close each half the problem; only D closes both, and **cost the same**.

### 2.1 What a lock held during a `await` It doesn't break —

It was the risk that the commission pointed out, and it was measured instead of reasoning it
`roots/list` that **he never comes back** (delay 30 s, top of 1 s):

| | requests hung | tools that respond |
|---|---|---|
| without lock (A) | 2 | **0** |
| with lock (D)) | 1 | **0** |

**Serializing does not make the case worse for the mute client**: the only thing that changes is that there is **a** petition hanging instead of N, which is strictly better. And the way **warm** —the 99 % of the calls, with the cache solved— **comes out before touching the new lock**: the first guard remains the `threading.Lock` the measure
(0,4 compared with 0,4 μs) confirms it, but the argument that sustains it is structural, not the watch.

## 3. The Finding that Decides the Line: The Race YES Diverage — MEASURED

Two concurrent calls, the same pair of answers (one responds with one root, the other failure), and **only changes which ends before**:

| Termination order | final status `sin_acceso` | `_resuelto` | confinement |
|---|---|---|---|
| wins the bug | **False** | True | root |
| wins the answer | **True** | False | **none** |

**The same customer, the same instant, two different sessions.** That is what makes an inefficiency in a session security failure: a race decides whether the session is accessible or without it. With D, the two orders give the same final state (`el_orden_cambia_el_estado_final: False`).

**And a welcome that needs to be published because it limits the damage**: the probe checks **on the AST** (pitfall 42) that between the writing of
`fx.confinamiento` and the `sin_acceso` **there's no `await`** —the only one is in the `roots/list`, up—so, **another corrutina can't watch the pair in half**: there is never an open door window without confinement for the corrutins. What is diverging is the remaining state **after**, not an intermediate state. *(For background HILES —`convert` run on one—that one
atomicity is not demonstrated: **PENDING**, §6.2.)*

## 4. Two non-competitive faults and were in the same function

### 4.1 A failure to ask was sealing a more CNG-freed-up — MEASURED (N3)

`_interseca(servidor, [])` returns **the entire server list**. So with `--raiz` on, on `roots/list` which fails leaves no “root”: it leaves
**all**, and with `efectivas` not empty the rule of M3 —`_resuelto = not (fallo and not efectivas)`— **sealing `True` for the entire session**.

| | after the failure | after the re-entry |
|---|---|---|
| **before** | `_resuelto=True`, confinement = **root of the server** | 1 `roots/list`: **never ask again** |
| **after** | `_resuelto=False`, confinement = server root | 2 `roots/list`: **closes to the customer root** |

R13 says the customer's roots are **intersect**, not replaced; sealing fixed otherwise. **This is pitfall 43 a level further in where M3 applied**: a mistake when asking does not distinguish *«the client has no roots»* of
*«the client has roots and did not answer»*, and only the first justifies staying with the server. The correct condition is **`_resuelto = not fallo`**.

> **This put ROJA a test yesterday, and the test was wrong.**
> `test_un_fallo_CON_raiz_de_servidor_si_se_sella` claimed *«if there is any root left, the answer is good even if the client did not answer, and then again to ask, it would not change anything»*. **Go back to asking if the answer changes**, and the rewritten test measures it: the confining passes from the root of the server to the client, which is closer. The test was not related: its premise was refuted with the cell N3 in front, and the new test affirms rebuttal.

### 4.2 A root that did not confine left FileX WITHOUT CONFINEING — MEASURED (N7)

The worst of all three, and **it doesn't need a mistake or a mistake**.

`Confinamiento` starts `ValueError` when no root confines —**R3**: *«a root that normalizes at the root of a unit does not confine anything»*—. `asegurar` I caught him and put him on `confinamiento = None`, **leaving `sin_acceso = False`** because `efectivas` it wasn't empty, and in the core, `_resolver()` with
`confinamiento is None` **returns the route as**.

| Raice declaring the client | `sin_acceso` | confinement | read another directory? | reads **other unit**? |
|---|---|---|---|---|
| a normal directory *(control)* | False | the directory | **no** | **no** |
| **`C:\` (root of unit), BEFORE** | **False** | **none** | **YES** | **YES (D):)** |
| `C:\` (unit root), LATER | **True** | none | no | no |

With the client declaring `C:\`, FileX read a file from a different temporary directory **and the corpus of unit D:**, while control with a normal root denied both. **`Confinamiento.__init__` he says what to do** —*«R6: deny by default. Without any accessible root, it does not start»*—: `filex/nucleo.py` let the `ValueError` and **was this surface that swallowed it**. Checked, not supposed: the core builds
`Confinamiento(...)` without `except`, so the hole is **exclusive MCP**.

Arrangement: `sin_acceso = (not efectivas) or sin_confinar`.

### 4.3 The price of the settlement 4.2, measured and unhindered — PENDING

`Confinamiento._preparar` # # # # ## ## ### #### **a** root doesn't confine, so a client declares `["C:\", <un directorio legítimo>]` loses **also** the legitimate directory:

| | `sin_acceso` | confinement | reads its own legitimate root? |
|---|---|---|---|
| before | False | **none** | yes — **but without confiding in anything, I read anything** |
| after | **True** | none | **no** |

Both are incorrect and **the after faults to the safe side**. The right thing would be **discard the roots that do not confide and stay with those that do**, and that lives in `filex/confinamiento.py`, that **it's not mine in this round**:
remains **PENDING**, with the cell `N8` already written to verify.

## 5. The suite, with its four statements (pitfalls) 94 and 101)

**492 tests · 0 failures · 3 jumped · 236,87 s.**

1. **Interpreter:** `.venv-mcp-filex\Scripts\python.exe`, **3.11.9, win32**.
2. **Environment:** Docker **29.4.3** up, **12 images**. `mcp` 2.0.0.
3. **What was left out of it:** the 3 jumped are declared and honest —
   *«no real pair rasterizes to a target with text on this machine»*,
   *«need the card: `FILEX_PRUEBAS_SIDECAR=1`»* and *«missing the raster (`bench/salidas-hito6/preparar_h6.py`)»*.
4. **Machine state:** **Don't clear**. Another worker in the same lane:
   **CPU 42 %**, **424 processes**, **12 `python` live**. The batch took a long time
   **236,9 s** compared with the 165,3 I'm just saying that `CLAUDE.md` documents with the quiet machine: **×1,43**, of the same order as the ×3,4 of the pitfall 101 and without any fault, but **the time figures of this batch are not comparable to those of another**.

And the control that requires the pitfalls 60 and 109: **the three new tests fail 3 of 3 against the previous code** (`git show HEAD:filex/mcp.py` restored, suite of the module executed, the three reds with the message of their assertion), and pass with the arrangement `assert` that is never evaluated is indistinguishable from one that is fulfilled.

## 6. What remains PENDING, said as a slope

### 6.1 The actual latency of a `roots/list` cable

Everything about §2 use a delay **simulated 50 ms** where a `roots/list` that is enough for what the row decided — the number of petitions, the divergence and the order of magnitude of the waiting—, **but the expectation that serialization imposes the second caller is exactly that latency, and I haven't measured it against a real client.** The instrument exists (`mcp.shared.memory.create_client_server_memory_streams` allows to mount a pair
`ClientSession`/`Server` and give a **lower**;
the latency against Claude Code `stdio` he doesn't give it any harnesses of this repository. **PENDING, and I do not declare it closed with the simulated figure.**

### 6.2 The atomity of the pair compared with HILOS, not to corrutinas

§3 shows about the AST that no corrutina can see
`(confinamiento, sin_acceso)` average. **`convert` it runs in a thread of background** and `nucleo._resolver()` reads `self.confinamiento` **inside that thread**, so a thread can see the window between the two scriptures. Today that can only **narrow or widen** the confinement of a conversion already admitted — whose routes have already passed `validar()`—, but **I didn't measure it**. PENDING.

### 6.3 The actual emission of `notifications/roots/list_changed`

It remains unobserved (inherited from the milestone 4). The counter `Raices.emisiones` and its record by file are still in place and 0.

---

## 7. Proposed row for `ESTADO-Y-REPARTO.md`

> **`ci/integridad.py` gives 8 of 9 in this branch, and the ninth is this.**
> `informes-registrados` demands that the name of the report be listed in
> `ESTADO-Y-REPARTO.md`, and that file **it's not mine in this round** («I consolidate it” **only** by `roots-concurrencia.md`; the other eight pass, and
> `manifiestos` it's been since the `MANIFIESTO.md` is **commit** —reads
> `git ls-files`, not the record, which is just the pitfall 104—. It closes with the row below, which already contains the file name.

> **N34 — the root cache in concurrence. 🟢 CLOSED (ronda) 15, worker3,
> `bench/roots-concurrencia.md`).** It **serialize**: asynchronous lock held through `await` and **no result born of a fault seals**. N tools concurrent with the cold cache pass from **N goings and rounds to 1** (8 → 1 with N=8) and the final status of the session ceases to depend on the termination order — two orders of the same pair gave `sin_acceso=False` with confining `sin_acceso=True` without him **0,4 µs** on the road
> hot, what **he doesn't get to touch the lock**, and **it doesn't get worse** the case of the silent client (0 tools respond with lock and without it; what changes is 1 petition hung instead of N). **And the row uncovered two bugs that are not in turn**: a `roots/list` failed with `--raiz` I was sealing the white list of the server **whole**, wider than the intersection that demands R13; and
> the `except ValueError` of `asegurar` it became "no root confine» (R3) in
> **«without confinement” with the door open** — a client who declared `C:\` read files from another directory **and other unit**. PENDING: the actual latency of a `roots/list` cable (§6.1), the atomicity compared with threads of background (§6.2) and mixed roots, which today denie more (§4.3,
> `filex/confinamiento.py`).

## 8. New pitfall proposal (the 116)

> 116. **Negative control of harnesses can stop discriminating just when the object is fixed, and the harness continues to publish its verdict — MEASURED el mismo 04/09** (`bench/roots-concurrencia.md` §1.1). Pitfall 114 rightly prescribed a control without suspension point next to all arnés of asynchronous concurrence: *if the two cells give the same, the one upstairs didn't measure concurrence*. **The pair “cedes / does not yield” discriminates because the SUJETO
> has the defect.** Fixed the root cache, the two cells pass to give
> **1 and 1**, the verdict composed of harness turned
> `el_arnes_mide_concurrencia: false` **on an impeccable harness**, and the two possible readings are the two bad ones: believing that the harness broke, or —why — to believe that no longer needed. **The positive control of a race harness is not a double variant: it is the SUJETO WITH the DEFECT, preserved on purpose** (here, a subclass that re-implements the `asegurar` previous). It is the pitfall 65
> —*when a test documenting an old fault gets green alone, ask yourself what defense is covering it*— moved from the test bank to the instrument that measures it. And the corollary that makes it cheap: **retaining the old subject further gives the reference row of the candidate table after the arrangement**, if you don't have to go find a JSON from another batch — and that's no longer comparable (§3 of `CLAUDE.md`)—.

## 9. Salvety on commit quotes from this branch

This report **he doesn't quote any hash from his own branch**, (trampas) 115): the two tandas are distinguished by the file name (`carrera_antes.json` / `carrera_despues.json`), not for a commit that
`--squash` the order that reproduces each is in the `MANIFIESTO.md`.
