# Milestone 7 · Folder watcher, HTTP API and R10

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/hito7-superficies.md)

**Agent H7 · 23 August 2026 · machine (RTX) 3060, Windows 10, Python 3.11.9)**

Delivered: `filex/watcher.py`, `filex/api.py`, `pruebas/test_hito7.py` (41 and an arrangement in `filex/nucleo.py` that comes out of a measured refutation here.

**Status of the suite:** before `82 passed, 6 skipped` (88); after
`123 passed, 6 skipped` (129). **The 88 previous intact and green.**

> **Notice of comparability, and this report needs it more than others.** The absolute numbers of different tandas are not comparable. Here almost everything interesting is **relative inside a batch** (a watcher configuration against another, a request against three simultaneouss) and so it is presented. The two absolute numbers that are quoted outside a quotient — the cost of building
> `FileX` and the one with the destination lock—they go with their caveat. The remote desktop session was active: everything is `SUCIA` by construction.

---

## 1. The question of the milestone

> **Validation lives in the core, not on the surface** (R10,
> `RESULTADOS-MCP.md` §10). The CLI `kordoc` read files outside of
> `KORDOC_ROOT` with `exit=0` because `safePath` lived in his MCP layer.

With two surfaces that is an affirmation. With four you can **try to try**, and the test is not “I have written it carefully”: it is to pass **the same vectors by the four and demand the same answer**, more read the four files and check that they do not contain the parts of the confinement.

**Short answer: R10 it endured, and the milestone also found a hole that is not of R10 and that it only looks with concurrence.** The detail, by parts.

---

## 2. R10 with four surfaces — MEASURED

### 2.1 Same six vectors for the four (`CuatroSuperficies`)

Each surface is wrapped in an adapter with the signature
`(entrada, salida) -> texto de la respuesta`, and compared **texts**, because R4 it's a rule over what the other side reads.

| Vector | What is required | CLA | MCP | watcher | API |
|---|---|:--:|:--:|:--:|:--:|
| **V1** entry outside the white list | `ruta no accesible` | ✅ | ✅ | ✅ | ✅ |
| **V2** entrance inside but non-existent | **the SAME text V1**, and the four identical to each other | ✅ | ✅ | ✅ | ✅ |
| **V3** name of output reserved (`CON.webp`) | denied (R12) | ✅ | ✅ | ✅ | ✅ |
| **V4** alternative flow (`v4:oculto.webp`) | denied (R12/W9) and **nothing written** | ✅ | ✅ | ✅ | ✅ |
| **V5** legitimate conversion | succeeds **and the point 5 comes covered** | ✅ | ✅ | ✅ | ✅ |
| **V6** the engine fails | **the `stderr` the engine does not appear** in response | ✅ | ✅ | ✅ | ✅ |

**24 of 24 cells.** And two precisions that make the honest test:

- **V2 does not compare the message: compare the four reasons to each other and require a single different value.** If any surface would carry its own copy of the preached it would have to match character to character with the core in the six vectors, which is just what does not happen when someone duplicates.
- **V4 had to be corrected during the writing, and the correction is the lesson.** The original vector was `v4.webp:oculto`; with that name the extension becomes `webp:oculto`, **there is no motor that writes it and the rejection gave it the graph, no R12**. It's a fake green: the test passed without reaching the rule that it said to prove `v4:oculto.webp` —file `v4`, flow
  `oculto.webp`—, which preserves the extension and reaches to `nombre_seguro`.
  **A vector that stops before the rule you want to test proves nothing.**

### 2.2 What can't be on a surface (`R10Estructural`)

The four files are read **without comments or routes** (by `tokenize`, not by “the line starts by `#`»: in this project the documentation chains explain precisely the rules that the test seeks, and a test that is triggered to DOCUMENT the rule punishes what must be rewarded).

| Check | Result |
|---|---|
| No surface name `realpath`, `nombre_seguro`, `MAX_COMPONENTES`, `MAX_LONGITUD`, `_RESERVADOS`, `_dentro`, `_lexico_ok` | ✅ 28 of 28 cells |
| No surface name `subprocess` nor `ejecutar` | ✅ 8 of 8 |
| `nombre_seguro(` his name is **exactly** from `confinamiento.py` and `nucleo.py` | ✅ |
| `filex/api.py` no, he doesn't call `FileX.convertir`: use the `Servicio` of the MCP layer | ✅ |
| **`filex/api.py` it doesn't matter `os`** | ✅ |
| `filex/watcher.py` name `contrato` nor `verificar` | ✅ |

The fourth row came out alone as a non-use import detector passed, and summarizes the milestone better than any phrase: **the surface that receives routes through the network does not touch the route module.** The watcher does use `os` —he has to go directories and derive names—but he doesn't decide with him.

The third is the regression of the failure that the project already paid: **`nombre_seguro` was written and tested from the milestone 1 without a single caller outside of his own test**, while FileX wrote 94 B in the alternative flow of a foreign file returning `veredicto: ok`. Today's test fixes the list of eye-catching:
if tomorrow someone takes it from `nucleo.py`, or copy it to a surface, step.

### 2.3 The only surface that had to bring its own logic, and why is it not R10

**The HTTP API.** And the logic it brings is not of routes: it is of **protocol**.

| Defence | What a avoidance | Measured |
|---|---|---|
| `Host` loopback (or the declared address, or a literal IP) | **DNS rebinding**: `malo.example` resolved to 127.0.0.1 | `421` |
| `Origin` present → rejection | no legitimate request comes from a page | `403` |
| `Content-Type: application/json` compulsory `POST` | **CSRF form**: `x-www-form-urlencoded` it's the only thing a `<form>` you can send without sending *preflight*, and the *preflight* no answer | `415` |
| Body top (64 KiB) | `rfile.read(Content-Length)` is a memory reserve dictated by the client | `413` |
| `OPTIONS` → `405`, zero CORS headers | that a page can **read** the response | `405`, without `access-control-allow-origin` |
| Socket time 30 s | an open connection that sends nothing is an invocation without touching another name | political policy |

**None of the six look at the record**, and that's the line: R10 he talks about the preached who decides if a file can be played, and that one still lives in one place.
The other three surfaces do not need these defenses because they do not open a port.

**And you have to say that the watcher YES calls the confinement, once, when you boot** (`Vigilante.comprobar_raices`): asks the kernel to resolve the guarded and output directories, to refuse to boot instead of turning in vacuum denying file to file. **It's a call to the preacher, not a copy of the preacher** —the same pattern as `Servicio.inspect` in the MCP layer—and fails
with the same `Denegado` opaque. Checked by line of orders:

```
$ python -m filex.watcher --vigilar C:/Users/krato --salida .../sal --destino webp --raiz .../humo
ruta no accesible
rc=2
```

### 2.4 An architectural finding: `Servicio` it's not MCP

`filex/mcp.py` separated `Servicio` the protocol "to be able to prove it without lifting a server" 7 find out what it really was for: **HTTP API does not reimulate anything; it matters `Servicio` and `Trabajos` and is limited to pair HTTP and serialize JSON.** From there comes the free `job_id` when you start (`202 Accepted`), which is §5.2 from the plan, and from there it comes that the two surfaces cannot diverge.

Same with `Trabajos`, whose docstring of the milestone 4 I said: *«a JSON for work also serves the CLI, the watcher and the API: the four fronts see the same work»*. **It was not rhetoric: there is a test that creates a job from the watcher and reads it from the MCP layer to another object `Trabajos` pointing to the same directory** (`test_el_trabajo_del_watcher_lo_ve_la_capa_mcp`).

> **PENDING, AND NAME:** `Servicio` and `Trabajos` living in `filex/mcp.py` and they're not MCP anymore `filex/servicio.py` with re-export
> `filex/mcp.py` I wouldn't break up `pruebas/test_hito4.py`, but it's another agent's file and I don't touch it. **I'll leave it pointed out, not done.**

---

## 3. The watcher: when is a file complete? — MEASURED

### 3.1 The problem

The watcher sees the file **while writing**. An external writer copied
`corpus/imagen/tipico.png` (42 855 B) in 20 pieces with pauses; the watcher smiles every 300 ms.

### 3.2 «Can I read it?» Is not a completeness test

Four states on the same file, on this machine:

| Status | `os.replace(p, p)` | `open(p, 'rb')` |
|---|---|---|
| hold still | **OK** | OK |
| open in `'ab'` by **this is it** process | **FALLA** `PermissionError` WinError 32 | **OK** |
| open in `'ab'` by **another** process | **FALLA** `PermissionError` WinError 32 | **OK** |
| the other process has already closed | **OK** | OK |

**Reading a file in the middle of writing is perfectly legal**, so a watcher who checks “Can I open it?” does not check anything. Renamed on itself does, because an open file without it? `FILE_SHARE_DELETE` it makes me fail `MoveFileEx`.

**In POSIX this lock does not exist** —a `rename` about an open file is legal—and `_estable_en_disco` returns `True` instead of inventing a defense.
**Measuring it in Linux is PENDING**; in Linux the only lock is stability of `stat` (and, if you wish, `fcntl`/`/proc`, that is another investigation).

### 3.3 The three configurations, about the same writer

| Configuration | Conversions | Viewed sizes (of 42 855 B) | Verdicts |
|---|---:|---|---|
| **naive**: `estables=1`, without lock | **5** | 6 426 · 14 994 · 23 562 · 34 272 · **42 855** | 4 × `fallo`, 1 × ok |
| stability alone: `estables=2`, without lock | **1** | 42 855 | ok |
| **defect**: `estables=2` + locked | **1** | 42 855 | ok |

And the case that separates the last two: **a writer who pauses 1,2 half**, longer than two probe intervals, so
`(tamaño, mtime_ns)` stay still **with the file still open**:

| Configuration | Conversions | Viewed sizes | Living writer to attend? |
|---|---:|---|---|
| `estables=2`, **without** locked | **2** | **23 562** (55 %) · 42 855 | **yes** the first |
| `estables=2`, **with** locked | **1** | 42 855 | no |

> **The stability of `stat` it's not enough, and the counterpart is not exotic:
> is a writer who stops more than the probe interval lasts.** Up
> `estables` only moves the threshold; the lock closes the entire class.

**The good news:** the 5 incomplete conversions of the naive watcher **`rc != 0` and verdict `fallo`** — ImageMagick rejects a truncated PNG.
There was no case of "good output from midway to midway"». **But that's a property of this pair (form, motor), not a guarantee**: a CSV or a truncated WAV become so richly. **PENDING**: repeat with a format without a check or length declared.

**Defense Cost:** `estables × intervalo` with the default values (2 × 1,0 (s) are 2 s since the file stops moving.

### 3.4 Numbers to be read carefully

`ms_hasta_primero` was 2 928 / 5 118 / 4 179 / 3 856 / 4 286 ms in the five configurations. **I don't use them at all**: depends on the writer, the time and time when the probe broke out, and the tandas are not comparable to each other. What is the experiment is the column “seen tokens”, which is a discreet and reproducible property.

---

## 4. The watcher: a file that appears twice — MEASURED

Identity is `(ruta con normcase, tamaño, mtime_ns)`. It's not a hash.

| Scenario | New hospitality | Result |
|---|---:|---|
| the same still file, **8 probes** | **1** | converted |
| others 8 probes later | **0** | — |
| **renamed** `uno.png` → `dos.png` | **1** | **converted** → `dos.webp` |
| **rewriting on site** (append 8 B) | **1** | **`saltado`: the fate already exists** |
| **`touch`** without changing a byte | **1** | **`saltado`: the fate already exists** |

Three readings, and all three are decisions, don't neglect:

1. **The renamed is a new file, and it has to be:** his output is called
   `dos.webp` and no one has written it. Identity carries the route on purpose.
2. **Rewriting and rewriting `touch` produces new print—and they must—but they're not asking for anything**, because fate already exists and R9 says *not to overwrite in silence*.
   **The fingerprint detects; R9 decide.** They are two mechanisms and need both.
3. **The `touch` is the declared price of not making hash**, and the price of hash is measured:

| File | bytes | `os.stat` | `sha256` | times |
|---|---:|---:|---:|---:|
| `corpus/imagen/tipico.png` | 42 855 | 0,0207 ms | 0,44 ms | **×21,1** |
| `corpus/imagen/patologico_16bit.tif` | 72 001 016 | 0,0164 ms | 382,85 ms | **×23 311,5** |

Make the hash **before** to decide if the file deserves conversion means to go through each entire file in each probe. A `touch` more.

### 4.1 And a collision that uncovered the first smoke test

A folder with a `tipico.png` and `tipico.jpg` produces **twice `tipico.webp`**.
Nothing is lost — the second comes out `saltado` for reason—but the user requested two conversions and gets one. It is set with test in both branches, and there is
`--conservar-extension` (`tipico.png.webp`, ugly and without collision). **The defect remains the clean name**: most of the monitored folders don't mix formats and a noisy bug is better than a name that nobody recognizes.

### 4.2 Persistence

Without memory on disk, restart the watcher reverts the entire folder.
`--memoria fichero.json` avoids it, and there's test (`v1.paso()` → 1,
`v2.paso()` with the same memory file → 0).

---

## 5. The API: the first surface with real concurrence — MEASURED

### 5.1 First, a number that decides the architecture

| Operation | ms |
|---|---:|
| `FileX()` **cold** (the six engines and the Docker demon) | **23 586** |
| `FileX()` **warm**, process | **750** |

*(Absolutes, of a single batch, with the active remote session: they are worth for the order of magnitude, not to compare with any other report.)*

**Consequence:** the `FileX` is built **once** and shared among all requests. A server that built it on request would take longer to know what it knows to do than to do so.

### 5.2 Eight simultaneous conversions

| Batch | Asa delivered | Total | Files | Sobrantes (point 5) |
|---|---:|---:|---:|---:|
| 1 request | 5,4 ms | 1 019 ms | 1 | 0 |
| 4 parallel | 28,7 ms | **643 ms** | 4 | 0 |
| 8 parallel | 69,6 ms | 693 ms | 8 | 0 |
| **4 in sequence** (control) | — | **2 082 ms** | 4 | 0 |

- **×3,24** of 4 sequential to 4 in parallel, with 12 relative inside the same batch, which is the only comparable.
- **The asa arrives in 5–70 ms**, far below the ~300 ms
  `png→webp`: §5.2 of the plan is met, and there is test that requires `< 250 ms`.
- **R18 hold the concurrence without touching anything**: the disposable directory is a
  `mkdtemp` by conversion, so **the census of the point 5 not contaminated** — 0 undeclared files in the 8.

### 5.3 ⚠ The Finding of the Hittite: **the contract has a hole that only looks with concurrence**

Three requests **simultaneous**, with **three different entries**, to **the same route of output**:

| Request | Status | Verdict | `bytes` declared |
|---|---|---|---:|
| `tipico.png` (42 855 B) | `completed` | `ok_parcial` | **13 516** |
| `tipico.jpg` (87 954 B) | `completed` | `ok` | **14 402** |
| `patologico_16bit.tif` (72 MB) | `completed` | `ok` | **647 580** |

**On disk: A file 647 580 B.** All three returned to success, all three declared the same `ruta_salida`, and **two of the three described a file that no longer exists**.

**And the contract can't catch him, it's not his fault:** judges the output **inside the disposable directory**, which is deprived of each conversion; the hit-up occurs later, in the `shutil.move` to destination. **Point 5 look at the disposable;
to fate no one looked at it.**

It is the emblematic fault of the sector seen from within FileX: `rc=0`, approved contract, and the client's output **it's not the one that describes it**.

#### The arrangement goes in the NEAR, and that's it R10 working

`filex/nucleo.py` wins a set of destinations in progress with its lock **after** to know that there is a way and it is released in `finally`.

- **He found it the fourth surface and the remedy does not live in it.** The CLA, MCP and the watcher had exactly the same hole; it closes once.
- **After the arrangement, the same test:** 1 success, 2 explicit rejections (`otra conversión está escribiendo ya esa ruta de salida`), 1 file in the destination and **the bytes declared by success match the disk**.
  Reproduced twice with different winner: **the winner is not determinist;
  the invariant yes.**
- **Cost:** `reservar + soltar` = **3,2 µs** medium size (p90 4,6 μs) on n = 20 000. Compared with a conversion of ~250 ms is the **0,0013 %**.
- **The motive is NOT opaque, on purpose.** The client **requested** that route, so naming her doesn't tell her anything she didn't know; R4 protects from the oracle on the other disk, not from repeating what the client himself wrote.

> **DECLARATE FUND, without ornaments: it is a PROCESS lock.** An API and a watcher in **different processes** they can still step on. Close it between processes needs a lock file or a mutex with name — the same problem as `gpu_acquire` of `bench/`, which is also of project and not of machine. **PENDING.**

### 5.4 The GPU lock

**There's no GPU lock in `filex/`, nor use of GPU** — the only appearances of
`gpu`/`nvenc`/`cuda` in the package are **three comments** (two citing
`av1_nvenc` as an example of “sounding, not deducing” and one I wrote in §5.3).
Today no graph engine uses the card (ImageMagick, Ghostscript, FFmpeg without NVENC, and the three documentary engines in container), so the contestation cannot break what does not exist. **When they enter NVENC (son 2) and the OCR sidecar (son 6), the API is exactly the surface that you will discover that missing.** PENDING, and noted here so that it does not surprise.

### 5.5 Route and metadata, never contained

| Answer | bytes |
|---|---:|
| `POST /convertir` → `202` with the handle | **121** |
| `GET /trabajos/{id}?accion=resultado` | **278** |
| `GET /inspeccionar?ruta=…` | **280** |
| *(the converted file)* | *13 516* |

**×111 and ×48** in favor of the handle, without uploading a single byte of the file **does not accept bytes**: there is no `multipart`, there is no base64, no climb. They are sent and returned routes, as in MCP, and by the same criterion: **response tokens, not protocol types**.

---

## 6. The API exposed to the network — MEASURED

### 6.1 Why `127.0.0.1` by default

| Listen in | From 127.0.0.1 | From the LAN (192.168.1.107) |
|---|---|---|
| `127.0.0.1` | `200` | **`ConnectionRefusedError` (WinError 10061)** |
| `0.0.0.0` | `200` | **`200`** |

**This API doesn't authenticate anyone.** The white root list protects the disk;
he doesn't decide who to ask `0.0.0.0`, anyone who arrives at the port can convert within the permitted roots `--host` no loopback **also demands `--permitir-red`**, and yet she warns:

```
$ python -m filex.api --host 0.0.0.0 --puerto 8795
me niego a escuchar fuera de 127.0.0.1 sin --permitir-red: esta API no autentica a nadie
rc=2
```

### 6.2 And a self-correction: the two defenses were canceled with each other

First version: the anti-lock-*rebinding* demanding `Host` loopback **always**.
With that, `--permitir-red` **was nothing**: a legitimate request from the LAN arrives with `Host: 192.168.1.107` and rejected.

Second version: admit the address declared when booting
`--host 0.0.0.0` there is no “the” address, so I admitted anything—and
**measured, `Host: malo.example` answered `200`**: the entire lock deactivated by writing `0.0.0.0`.

Third and current: loopback is admitted, the address declared, **or a literal IP**. The *rebinding* he needs a **name** —the attack is that
`malo.example` solve this machine—so with an IP there is nothing to rebind. Measured with the server on `0.0.0.0` and request from the LAN:

| Request | Before | Now |
|---|---|---|
| `Host: 192.168.1.107` | 200 | **200** |
| `Host: malo.example` | **200** ⚠ | **421** |

**Two defenses that are canceled between themselves are not two defenses.** It was only seen when measuring them together.

---

## 7. What was left to be refuted, and what remains to be

### 7.1 Refuted

1. **~~«The five-point contract covers what the engine writes»~~.** Cover what you write **in the disposable**. With two simultaneous conversions to the same destination, **three answers `ok` and a single file** (§5.3). Fixed in the core, and the arrangement is process, not machine.
2. **~~«With stability of `stat` enough to know that a file is complete»~~.** A writer who stops more than the probe interval deceives her, and the watcher turns the 55 % of a PNG (§3.3).
3. **~~«If I can open it to read, it's complete»~~.** `open(p,'rb')` works in the four states, including “another process has it open writing» (§3.2).
4. **~~«The `Host` of loopback and `--permitir-red` are two independent defenses»~~.** They were canceled in the first two versions (§6.2).

### 7.2 And a tension between two rules of the project itself — MEASURED, without fixing

`confinamiento.py` mark as a PENDING R4 requires *«the same latency»* for «prohibited» and «». **Now there's a number**, measured in the core, n = 2 000 per cell:

| Case | median | p90 |
|---|---:|---:|
| **prohibited** (outside the white list) | **9,4 µs** | 11,3 µs |
| inside but **does not exist** | **193,3 µs** | 385,2 µs |
| inside and **exists** | 150,3 µs | 321,6 µs |

**The forbidden is ×20,6 Faster**, and the cause is **R1**: the short lexicon preaching before playing the album, so the denied case never pays the
`realpath`. **Comply R1 is exactly what creates the temporary oracle that R4 prohibition.** They are not compatible without an artificial retardation.

By HTTP the quotient is diluted —**1,913 ms compared with 2,630 ms** of medium, ×1,37, n = 30 intercalated—because the cost of the TCP connection dominates; **but it doesn't go away and it goes in the direction that serves the attacker**. The message and the code are identical (`404`, 30 B, `{"error": "ruta no accesible"}`): what distinguishes is the watch.

> **Proposal, without implementation:** equalizing down is impossible (you have to touch the disk to know if it exists); equaling up means sleeping ~200 μs on the denied path, making the rejection a cheap DoS amplifier. **The honest thing is to measure it, say it, and decide on the surface**: in the CLA there is no attacker that will chronometre; in the API yes. **PENDING.**

### 7.3 Open items appointed

| What | Why it matters |
|---|---|
| The destination lock is **of the process**, non-machine | An API and a watcher in different processes continue to step on |
| The temporary oracle of R4 (§7.2) | R1 and R4 in tension, with number |
| `_estable_en_disco` **in POSIX** | There he comes back `True` and the only lock is `stat` |
| «Incomplete file with a format **without check-in** (CSV, WAV) | Here are the 5 truncated `fallo` **because PNG detects it** |
| Move `Servicio`/`Trabajos` to `filex/servicio.py` | They are no longer MCP; they use three surfaces |
| The **GPU lock** does not exist in `filex/` | When NVENC and the sidecar enter, the API will discover it |
| `job cancelar` he's still not killing the tree | Inherited from the milestone 4, and now you see it also the API |

---

## 8. Reproduce

```
# the entire suite (129 tests)
python -m pytest pruebas/ -q

# just the hit 7 (41 tests, ~17 s with the hot probe)
python -m pytest pruebas/test_hito7.py -q

# the watcher, really
python -m filex.watcher --vigilar D:/entrada --salida D:/salida --destino webp \
                        --raiz D:/entrada --raiz D:/salida --ciclos 4

# the API, really
python -m filex.api --raiz D:/Work/research/FileX
curl http://127.0.0.1:8756/salud
```

Measurements of measurements §3, §4, §5 and §6 they come out of three arnes of one use that live outside the repository (the agent's temporary directorate) because `bench/` it's not mine on this milestone except this file. **What is versioned and executes the same checks is `pruebas/test_hito7.py`**: the 41 tests include naive setting against defect (§3.3), the five scenarios of
duplicate (§4), the batch of 8 and the race for the same destination (§5), and the six protocol defences (§6). The three harnesses only add the
**numbers** —medium size, microseconds—which are the ones on the tables above.

---

## 9. The missing milestone markers

`PLAN-ORQUESTADOR.md` §7 I was just marked the milestone 1. **Marked the 23/08, with the evidence in front and without giving for fact nothing:**

| Milestone | Marking | Evidence | Exception that was written to mark it |
|---|---|---|---|
| **3** — verification contract | HECHO 22/08 | `filex/verificador.py` (5 241 lines, standard library), `filex/contrato.py`, `bench/hito3-mudanza.md` (K2) | the gold standard is still undone **single multi-ficher output**, so it's a loose test for the point 5 |
| **4** — MCP layer | HECHO 22/08 | `filex/mcp.py`, `pruebas/test_hito4.py`, `bench/hito4-mcp.md` (K3) | **two unfulfilled and measured acceptance criteria**: the catalog are 1.503 tokens (≤1.200 and **the latency R4 not equivalent** (§7.2, measured in this milestone) |
| **5** — of the Ophthalm in container | HECHO 22/08 | `filex/motor_contenedor.py`, `pruebas/test_hito5.py`, `bench/hito5-documental.md` (K1) | **the title of the milestone was disproved by his own report**: the path is not Gotenberg, but `filex-c13` |
| **7** — watcher and API | HECHO 23/08 | this report | the destination lock is **of the process**, non-machine |

**The milestones 2 (NVENC) and 6 (IA steel) are NOT marked**: there's no code of yours in
`filex/` and I don't know that they're made.

**And a note on marking a milestone with unfulfilled criteria.** The milestone 4 is marked HECHO **and** it is written in the plan that two of its criteria are not met, with the numbers. Marking it without saying it would be lying; not marking it would be to throw the work done. In both cases the problem is in the criterion, not in the code: the one of the 1.200 tokens clashes with the two coverage rules that prevent a 15–17 % of
silent failures, and the latency collids with R1.

---

## 10. Proposal `CLAUDE.md` (not applied — goes to the FINAL, never in the middle)

> **IMPLEMENTED 23/08 by the orchestrator, like the pitfalls 26, 27 and 28.** G4 proposed at the same time two more with numbers 26 and 27; his left as 29 and 30. The text is the one below; only the header number changes.

> **26. Two simultaneous requests to the SAME output route would return the two
> `ok` — MEASURED** (`bench/hito7-superficies.md` §5.3). Three conversions at once with three different entries and one destination: **three `completed`, three
> `veredicto` approved, three different sizes declared (13 516 / 14 402 / 647 580 B) and UN file on disk**. **The contract can't see it**: judges the output within the disposable directory R18, which is private, and the hit-up occurs in the `move` to destination. **Point 5 look at the disposable; fate was not looked at by anyone.** Closed with a set of current destinations
> `filex/nucleo.py` (3,2 µs, 0,0013 % of a conversion), **process, not machine**: two processes `filex` they're still stepping on and that's still on.
>
> **27. «If I can open it, it is complete" is FALSE, and the stability of `stat` it's not enough either —** (same as above §3.2, §3.3). `open(p,'rb')` works even if another process has the file open by writing; `os.replace(p, p)` flaws with WinError 32 right in that case and it's the only real lock on Windows.
> And with a writer who stands for more than the probing interval, `(tamaño, mtime_ns)` stay still **with the file open**: the watcher converted the
> **55 %** of a PNG. **Stability + lock; neither of them on their own.**
>
> **28. R1 and R4 are in tension, and now there is number — MEASURED** (same as above §7.2).
> Denigation by white list costs **9,4 µs** and “there is but no” costs
> **193,3 µs**: **×20,6**, because the lexicon preaching R1 short before
> `realpath`. The message and the code are identical; **what distinguishes is the watch**. Equalizing up converts the rejection into a DoS amplifier.
> **It is decided by surface, and it is said.**
