# MCP inventory and declared limits (C36, C28, C16)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/mcp-cabos-y-techos.md)

**worker2, CPU/Docker lane, round 14** · branch `cpu/mcp-cabos-y-techos` · outputs in `bench/salidas-mcp-cabos-techos/`

Two different orders in a report, and it is appropriate to separate them from the title:

- **`C36`** are **MCP strings** that close **measuring**: three of the five living open items `hito4-mcp.md` §13 (items 5, 6 and 2), more
  **instrumentation** of which one cannot force (item 3) and the express statement of the one remaining (item 1).
- **`C28`** and **`C16`** are **ceilings already measured by two independent routes**.
  Here is no more measurement: it is written **what exactly is left out, how much it would cost to go from the ceiling and with what file source, and the exact statement that can be published today**. The decision to close the ranks is from the teacher.

**The five sentences that summarize the report:**

1. **`session.list_roots()` —the way FileX asks the roots—is DEPRECTED in the protocol 2026-07-28, and the FileX server is already issuing today the notice: 1 `MCPDeprecationWarning` when they were built, against 0 control without root handler — MEASURED.**
2. **A transient failure of `roots/list` I was leaving the denied session for the first time: `sin_acceso = True` sealed with `_resuelto = True`, and the client's re-intent never asked again (1 call, no 2) — MEASURED AND ARMED.** This is pitfall 43 —*“You cannot” separate from “not»*— inside a module that already quoted it.
3. **The rule of subsumption `PLAN-ORQUESTADOR.md` §4.4 has two sets and only one is automated, and the price is measured:** against the only known catalogue of the 27 tools for `video-audio-mcp`, of the `RESULTADOS-MCP.md` §4 declares 13 particular cases of 2— the strict preaching catch **2 of 13** and the relaxed **13 of 13 with 1 false positive**. FileX returns **0 with the two variants**.
4. **My own harness measured his double instead of FileX, and the correction reverses the answer:** with a `roots/list` that does not yield the event loop, two concurrent tools gave **1** back and forth; with a suspension point where a `roots/list` I would have it, they give **2 of 2**. The root cache **is not sure in the first concurrent call**.
5. **The partition of the 56 inscribed destinations that publish the pitfall 72 of
   `CLAUDE.md` amount 42, no 56** — missing three classes (8 without classifying, 4 of vips, 2 `AVERROR_INVALIDDATA`). The entire partition, eight-class, is in
   `firmas-cierre.md` §4.4 and yes, 56. This is pitfall 48 about another account.

---

## 0. How he measured himself, and with what machine

| | |
|---|---|
| **Interpreter** | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, **3.11.9, win32**. It's the only venv with `mcp>=2.0.0` (pitfall 14) |
| **SDK** | `mcp 2.0.0`, `mcp-types 2.0.0` |
| **Environment** | Docker up (`docker info` → `29.4.3`) |
| **Machine state** | **Don't clear**: there is another worker on the GPU lane working in parallel. No figure of this report is a TIEMPO — they are deterministic, insensitive, recounts and verdicts (trampas 101 declared, not drawn) |
| **Corpus** | `git lfs checkout` done; `corpus/imagen/tipico.png` = **42 855 B**, no 130 (pitfalls 34 and 107: checks the TAMAÑO, and the probe publishes it in its JSON) |
| **GPU Lock** | **NOT TAKE**. None of this uses the card |

---

## 1. `C36` I'm afraid of it 2 — what's wrong with him `roots` in the protocol 2026-07-28

`hito4-mcp.md` §13 he left it written as *«R13 I haven't investigated him»*. Investigations **running the SDK installed**, not reading the specification: what is only read `PENDIENTE` and it is said what is (pitfall) 111).

**Sonda:** `bench/salidas-mcp-cabos-techos/sonda_protocolo.py` →
`protocolo.json`.

### 1.1 Measured results

| Cell | Result |
|---|---|
| `KNOWN_PROTOCOL_VERSIONS` | `2024-11-05`, `2025-03-26`, `2025-06-18`, `2025-11-25`, **`2026-07-28`** (5) |
| `LATEST_PROTOCOL_VERSION` | **`2026-07-28`** |
| `SUPPORTED_PROTOCOL_VERSIONS` | five |
| `ServerSession.list_roots.__deprecated__` | **`"The roots capability is deprecated as of 2026-07-28 (SEP-2577)."`** |
| **Notices when building the FileX server** | **1**, `MCPDeprecationWarning`, with that exact text |
| **Negative control: `Server(...)` without `on_roots_list_changed`** | **0 warnings** |
| Capabilities declaring FileX Server | `tools` (`list_changed: false`), `experimental`, `extensions`. Nor `resources` nor `prompts` — as measured |
| `ListRoots` (marker *resolve*) | **exists and is NOT pre-deprecated** |
| Campos `ClientCapabilities` | `elicitation`, `experimental`, `extensions`, **`roots`**, `sampling`, `tasks` |

**Attribution is clean because the probe carries its refutation inside** (pitfall 111): the warning shoots him `on_roots_list_changed`, and it is proved to be building the same `Server` without that handler, it emits **0**.

**The answer to the question of the slope, with the trace ahead:** to `roots`
**does not replace a new capacity — the channel is removed**. What changes is the *transport* of the question, and the SDK itself says in the docstring of
`mcp/server/mcpserver/resolve.py`, that the probe keeps whole in
`protocolo.json`:

> *«The transport follows the negotiated protocol: **>= 2026-07-28 batches the requests into an `InputRequiredResult` and resumes when the client retries with `input_responses`/`request_state`**; <= 2025-11-25 each standalone server-to-client request mid-call. […] **Solver bodies may re-run on every round**»*

I mean, the way FileX uses today — a request `roots/list` from the server to the customer **half-call**— it's exactly the one that's 2026-07-28 what's left in his place is the one *resolve* `Annotated[T, Resolve(fn)]` which returns
`ListRoots()`, and whose body **can be executed again in each round** — which is literally the item 6 of this same commission. **The two open items §13 are the same mechanism seen from two sides**, and neither of us said it.

### 1.2 The PENDING, said by his name

- **What's SEP saying-2577.** I haven't read it: there is no network in this session and the text of the SEP is not in the tree. Everything above comes out of the tree **run the SDK**, which is an implementation of the specification, not the specification.
- **When Claude Code will leave to negotiate `2025-11-25`.** `hito4-mcp.md` I've never checked it again at this session, so I inherited it as an inherited.
- **If `roots` withdrawn or only depreciated.** It's still a field of
  `ClientCapabilities` in `mcp-types 2.0.0` and `ListRoots` is not pre-precated: this is compatible with "precated but alive" and with "live only for old versions". The SDK does not distinguish it alone.

### 1.3 Side finder, and not small: **Tasks**

`PLAN-ORQUESTADOR.md` §5.3 justifies building the handle `job_id` whole with this premise: *«Tasks (SEP-1686) **was removed from the specification**, so the handle has to be built whole»*. Against the installed SDK — MEASURED:

- **`ServerCapabilities` it's got the field `tasks`**, and `ClientCapabilities` also.
- `mcp_types` export **30 types** task: `Task`, `TaskStatus`,
  `CreateTaskResult`, `GetTaskRequest`, `GetTaskResult`, `CancelTaskRequest`,
  `ListTasksRequest`, `TaskMetadata`, `TaskStatusNotification`…
- **`TaskStatus` = `working | input_required | completed | failed | cancelled`** —
  four of the five states are exactly the ones that the tool `job` FileX invented by hand.
- **None of the five probed types is marked as deprecated** (`Task`,
  `CreateTaskResult`, `GetTaskRequest`, `CancelTaskRequest`,
  `ListTasksRequest`: the five `False`).
- **And the nuance that prevents this from turning into a joyful refutation:** the seven probe docstrings say, evenly, **«(2025-11-25 only)»**.

**What this does allow to assert (MEASURED):** in `mcp 2.0.0`, the surface of Tasks exists entirely, without prepping, and attached by its own documentation to
`2025-11-25` — **that is fair the version that Claude Code negotiates today**. **What does NOT allow to assert:** that §5.3 your sentence is probably correct
**for 2026-07-28** and deceitful for the present.

**PENDING, and I propose new row:** measure if `convert` long can be delivered as `Task` native against Claude Code 2.1.238 instead of with him
`job_id` I couldn't get it on this job and I didn't touch it.

---

## 2. `C36` I'm afraid of it 6 — actual idempotence `Resolve(ListRoots)` double

The slope §13: *«The body is written idempotent to the root line, but **no customer has exercised that shoots him**: Claude Code uses classic track today»*.

**Test harness:** `bench/salidas-mcp-cabos-techos/sonda_idempotencia.py` →
`idempotencia.json` (and `idempotencia_antes.json`, the same probe before the arrangement M3). Recovers the handler **actual** that `filex.mcp.construir()` registered `Server._request_handlers["tools/call"]` and invokes it with the model of parameters that the own `HandlerEntry` states: it is the way of production, not a copy (pitfall 109).

### 2.1 M0 — the slope attributes the cause to mean

| Cell | Result |
|---|---|
| Machinery `Resolve` in `mcp.server.lowlevel` | **none**: `Resolve`, `ListRoots`, `Elicit`, `Sample` → **0 of 4** |
| Same in `mcp.server.mcpserver.resolve` | **4 of 4** |
| Can FileX suffer today double execution? | **NO** |

**The fact of §13 is true and the cause is incomplete.** It's not just that *the client* use the classic pathway: **FileX builds your server with
`mcp.server.lowlevel.Server`, and machinery `Resolve` lives in
`mcp.server.mcpserver`**, that FileX doesn't use, even if tomorrow Claude Code will negotiate 2026-07-28, the body of FileX **I'd still be out of power** to be executed by this way:
what would happen to him is another thing—that `session.list_roots()` it's pre-pre-trial (§1)—.
This is pitfall 58: *the fact does not imply the cause*, and whoever would have waited for a new client would have waited half the wrong system.

### 2.2 M1/M2 — I cache it, and why the order of the body is the piece that holds

Two calls identical to `convert`, same meeting:

| Magnitude | Value |
|---|---|
| `roots/list` orders | **1** |
| `job_id` returned | **2, different** (`20ef99338f41`, `abee12ff3de3`) |
| registered | **2** |

**The root cache fulfills** (1 question per session, not one per tool): it is the first time that R13 is checked for execution and not for reading. **And the body beyond the root line is NOT idempotent**, and it's not like two calls are spending two `job_id` and they launch two conversions to the same destination. That's right for two normal calls, and that's exactly why **position
of `asegurar()` as the first sentence of the handler is structural and non-style load**: it would be enough to move a line below it `Trabajos.nuevo()` for a re-execution to filter `job_id` today is well placed — checked in the code that is executed, not in the comment that says it.

### 2.3 M3 — the fault, and it's a real fault

It's getting failed **a** time to `roots/list` (that is what would make a fallen back channel, a `NoBackChannelError`, or abortion 2026-07-28 enter), with the server torn **without `--raiz`**:

| | **Before** (`idempotencia_antes.json`) | **After** |
|---|---|---|
| `roots/list` after the failure | 1 | 1 |
| `sin_acceso` | `true` | `true` |
| `_resuelto` | **`true`** | **`false`** |
| **`roots/list` in the client’s re-entry** | **1 — don't ask again** | **2** |
| Rearrest response | `{"error": "ruta no accesible"}` | the `inspect` complete |
| `sin_acceso` after the re-entry | **`true` — forever** | **`false`** |

**A transitional failure was sealed as a permanent denial of the entire session.** The `except Exception` of `asegurar()` not distinguishing *«the client has no roots»* —legitimate, it's the case of `--raiz` alone— *«couldn't ask»*, and back `_resuelto = True`. Is the **pitfall 43** —*all detection by exception needs to separate “no can” from “no»*— reopened
in a module whose own commentary no longer named the first half of the problem.

**And the fault mode is the worst kind:** the answer is the opaque message R1/R4, which is *correct from the user* and that's why **indistinguishable of a legitimate denial** no one would have seen him without provoking him.

**The arrangement does not classify exceptions, because they are not categorized**: is limited to
**not sealing the result in the only corner where to ask again can change the answer** — failed the question *and* there is no effective root left:

```python
self._resuelto = not (fallo and not efectivas)
```

Cost: one more round trip per call, and only in the session that was already denied. The counterpoint is measured and also test: **with `--raiz` set, a customer failure YES sella** (1 call, no 2), because the answer is already good and re-requiring would not change it.

Three new tests on `pruebas/test_hito4.py` (`RootsCacheYFallo`):
`test_los_roots_se_preguntan_UNA_vez_por_sesion`,
`test_un_fallo_al_preguntar_NO_deja_la_sesion_denegada_para_siempre`,
`test_un_fallo_CON_raiz_de_servidor_si_se_sella`.

### 2.4 M4 — my harness measured my harness, and the correction reverses the sign

First version, two tools launched at once with the cold cache:
**1 `roots/list`**. It seemed like a result — the cache held the concurrence.

**It was false, and the cell that records it was delated if the condition was given.** My
`list_roots` false was a `async def` **without a single `await` inside**, so it does not return control to the event loop: the two corrutins were executed **serial**, and the `entradas_simultaneas_en_roots_list` I added to check it was worth it **1**. This is pitfall 38: *register if the condition you say reproduce was given, not only the result*.

With a suspension point where a `roots/list` real—a round-trip cable—would have it:

| Double variable | `roots/list` | simultaneous entries | the two of them respond |
|---|---|---|---|
| **without ceding the loop** *(negative control of harness)* | 1 | **1** | yes |
| **yielding** | **2** | **2** | yes |

**The root cache is not safe in the first concurrent call:** the
`threading.Lock` of `asegurar()` let go **before** of the `await`, so N tools that enter at once with the cold cache make **N** back and forth.
It is not a correctional fault—the calculation is idempotent and the two calls give the same—but **contradicts what "square by session" makes**, and the cost is linear in the number of tools that the model shoots in parallel.

**I haven't fixed it, by the way**: the natural arrangement is to hold the lock through the `await`, and that's changing a `threading.Lock` by one of the `anyio` in a module that does not have that imported unit right now, with the risk of turning one round of more into an interlocking. **I leave it measured and proposed as a new row**, which is cheaper than a unmeasured arrangement.

---

## 3. `C36` I'm afraid of it 5 — automatic subsumption test

`PLAN-ORQUESTADOR.md` §4.4: *«if the A tool scheme is a
**strict subset** of B **with the same semantics**, To spare»*.

**The rule has two sets and only the first one is automated.** Everything that follows measures **how much is that means worth preaching**, because a verifier that only ran on FileX catalog — five tools whose parameter names are **safe `formato_destino`**— I'd return **0 always**, with the verifier and the broken verifier (pitfalls) 60 and 109).

**Verifier:** `bench/salidas-mcp-cabos-techos/subsuncion.py` →
`subsuncion.json`.

### 3.1 The preached, and the condition that no one writes

`A ⊑ B` if:

0. **`props(A) ≠ ∅`.** A tool without parameters is not a particular case of anything. Without this line, `health_check` it's subsumed **by the 26 remaining** of `video-audio-mcp` — MEASURED.
1. **`props(A) ⊆ props(B)`, with the same guy.**
2. **`req(B) ⊆ props(A)`.** If `B` requires a parameter `A` does not even have, whoever calls `A` I wouldn't know what to fill it with.
3. **Stratum**: with identical schemes there is no "A leftover", there is a tie.

### 3.2 Positive control: las 27 of `video-audio-mcp`

`RESULTADOS-MCP.md` §4 measured that **13 of the 27 are particular cases of 2** (`convert_video_properties` and `convert_audio_properties`). The catalogue is rebuilt **by AST of the source** —FastMCP derives the outline of the type annotations—because `.venv-mm-vamcp` it was erased in the cleaning of 31/08 and the server can no longer start.

| Variant | couples | tools that will be left | about the 13 | eslayerd | not declared by the report |
|---|---:|---:|---:|---:|---|
| **`req(B) ⊆ props(A)` required** | 2 | 2 | **2** | **11** | 0 |
| **relaxed** | 14 | 14 | **13** | **0** | **1** (`trim_video`) |

**Why the strict only catches 2:** the only two that fall are
`convert_video_format` and `convert_audio_format`, 'Cause they're the only ones they're wearing `target_format` — **the mandatory subsumer parameter**. Eleven
`set_*` they don't have it, so calling the subsumitor would require inventing a target format that nobody asked for. **The “are particular cases” of the report is a semantic trial, not a relation of schemes**, and the 2/13 shows it with number.

**And the false positive of the relaxed is not an artifact: it is the demonstration that half semantics cannot be removed.** `trim_video(video_path, output_video_path, start_time, end_time)` it's subsumed by
`add_image_overlay(video_path, output_video_path, image_path, position, opacity, start_time, end_time, width, height)`: **perfect strict subset**. And it's absurd — cutting a video is not a particular case of putting a watermark on it. What happens is that **`start_time`/`end_time` means different things in each**: in `trim_video`, where to cut; in `add_image_overlay`, when
the logo appears. It's the way the pitfalls are 70 and 73 on another object: **same name in two places is not the same data**, and no scheme distinguishes it.

### 3.3 Subject: FileX catalogue

**0 couples subsumed, with the two variants of the preaching.** The five schemes:

| Tool | properties | mandatory |
|---|---|---|
| `convert` | `entrada`, `salida`, `formato_destino`, `parametros` | `entrada`, `salida` |
| `inspect` | `ruta` | `ruta` |
| `list_targets` | `formato_origen`, `formato_destino` | `formato_origen` |
| `batch` | `entradas`, `directorio_salida`, `formato_destino` | all three |
| `job` | `job_id`, `accion` | `job_id` |

That the 0 get out **also with the relaxed preaching** is what makes him say something: it is not a property of the strictest preacher than I chose.

### 3.4 What is delivered, and what cannot be delivered

**A test is delivered in the suite** (`pruebas/test_hito4.py`, class
`Subsuncion`), with three cases and **hermetic** —their positive control is synthetic, because `repos/` is in `.gitignore` and does not exist in a clone or in the runner (pitfall 104: what is checked is what is versioned)—:

- `test_el_comprobador_atrapa_una_subsuncion_de_verdad` (positive control),
- `test_el_comprobador_no_atrapa_lo_que_solo_se_PARECE` (negative control),
- `test_el_catalogo_de_filex_no_tiene_ninguna_herramienta_que_sobre`.

**You don't give a PUERTAIN, and you have to say it with the number ahead:** with recall 2/13 the strict preaching lets pass 85 % of the actual redundancy, and with the relaxed — 13/13— **1 each 14 candidates are false and there is no way to know which without reading semantics**. The defending is **a female candidate who is a human**, not a `assert` that blocks a PR from a
third. The suite test takes advantage of the FileX da 0 in the two variants: there the generator and the door match, and only there.

---

## 4. `C36` I'm afraid of it 3 — the actual emission of `roots/list_changed`: instrumented, not forced

`hito4-mcp.md` §13 and `CLAUDE.md` §5 they say the same thing: Claude Code 2.1.238 declares
`roots.listChanged: true` —commits to warning—and **observe a real emission follows PENDING**, because *headless* there is no way to change the roots at half a session.

**I have neither simulated it nor recorded it as observed.** The delivery is to leave the place where it would look:

- `Raices.emisiones` — a counter, which today is worth **0** and climb in each
  `notifications/roots/list_changed`. Coste: an integer.
- `Raices.VAR_REGISTRO` = **`FILEX_MCP_REGISTRO_ROOTS`** — if you name a file, each issue is recorded there with time mark and PID. **Opt-in**: without the variable is not written anything, and an impossible fate **do not lie down the server** (both, with test).

The counter lives and dies with the server process, and a real issue would come within a Claude Code session that no one observes from within: that's why the log goes to file and not just memory.

**Status: `PENDIENTE`, and it's still.** What changes is that the day that comes will be where to see it without re-acting:
`test_la_emision_de_roots_list_changed_queda_CONTADA` and
`test_el_registro_de_emisiones_es_opt_in_y_no_revienta`.

---

## 5. `C36` I'm afraid of it 1 — and declares

**Repeat `hito4-mcp.md` §4 with another model and n≥10.** I haven't tried it halfway ≥10 actual customer sessions with two catalogues, and it does not fit with the other thing about this order. **There is no new data from you in this report**, and his row follows exactly where he was.

**Account `C36` behind this round:** of the nine originals, two were already closed (`gotenberg-y-mcp.md`), two workers' locks10 (`suelo-y-mcp.md` §2),
**three closes them this report** (items 2, 5 and 6), **one is instrumented and declared `PENDIENTE`** (I'm afraid of it 3, that cannot be forced) and **one left out** (I'm afraid of it 1).

---

## 6. `C28` — the ceiling, written with its cost

**I haven't measured anything again `C28`.** This section is the reading of what has already been measured by `firmas-cierre.md` §4.4 (the ceiling), `fate-y-aristas.md` §1 (worker2, round 11) and `fate-completo.md` §1 (worker11, round 13), the way the order was requested.

### 6.1 What are the 56, and a counting correction

The **56** are the destinations that the signature census marked `0_indeterminado` on the occasion *«could not be written with any available motor»* — from there that there is no sign of the one to make up their marker 86 indeterminate `firmas-cierre.md` §4.1: **86 = 56 + 17 + 13**.

**And here's a correction to be published.** Pitfall 72 of `CLAUDE.md` summarizes the distribution of those 56 by `rc` in **five** classes:

> *«**11** `AVERROR_ENCODER_NOT_FOUND`, **3** `AVERROR_EXPERIMENTAL`, **18**
> `EINVAL`, **8** which are not formats but ambush, and **2** in which the engine writes a directory»*

**11 + 3 + 18 + 8 + 2 = 42, no 56.** The full partition is in
`firmas-cierre.md` §4.4 and he has **eight** classes:

| Class by `rc` | n |
|---|---:|
| `EINVAL (-22)` — the encoder is and the invocation did not fulfill | **18** |
| `AVERROR_ENCODER_NOT_FOUND` — this build doesn't bring it | **11** |
| «metadata, not format” — dump that only exists if the entry brings it | **8** |
| **without classifying** (`rc=1` of ImageMagick, `stderr` truncated 400 car.) | **8** |
| **the engine doesn't know how to write** (`dzi`, `nia`, `nii`, `pml`: vips) | **4** |
| `AVERROR_EXPERIMENTAL` — sufficient `-strict -2` | **3** |
| `rc=0` and without file — the engine writes **directory** | **2** |
| **`AVERROR_INVALIDDATA`** (`dv`, `flm`) | **2** |
| | **56** |

The three of them that cheated 72 omit are the **8 without classifying**, the **4 of vips** and the **2 `INVALIDDATA`**. Is the **pitfall 48** again —*a correct count does not prove a correct content*— with the aggravating that the count here **not even block**, and nobody added it in a month. I propose the corrected text in §8.

### 6.2 ((a) What is exactly outside the ceiling

**The roof is 15**, and `firmas-cierre.md` §4.4 says which and why only those:

> *«**FATE would close, at most, 15 of 56** (the 11 without encoder + 4 that the engine says he can't write) **and not even good**: FATE is a corpus of files for **decoding**, and what the census needs is a sample
> **written**»*

The 15: `ac4 avs3 bit c2 cavs cvg dzi evc lbc nia nii oma pml rcv vc1`.

**The 41 remaining = 56 − 15**, and **are not a homogeneous block of work without touching**: 18 `EINVAL` + 8 metadata + 8 without classifying + 3 `EXPERIMENTAL` + 2 directory + 2 `INVALIDDATA`. His real state, after the round 11:

| Sub-block | n | Status |
|---|---:|---|
| Invocation (`EINVAL`+`EXPERIMENTAL`+`INVALIDDATA`) | 23 | **6 written** in `firmas-cierre.md` + **14 of 17** written by worker2 with two seeds and stable prefix = **20 closed**; **2** (`js`, `sup`) **reclassified** a «no shrink in this build» — that is, **they move to the block of the 15**—; **1** (`chk`) demands another paradigm of invocation (fragmenting the output), not a flag |
| «metadata, non-format» | 8 | **They are not conversion destinations.** And worker2 moved **4** of the Unclassified Here: The actual bucket is **12**, no 8 |
| Without classifying | 8 | **Closed with `stderr` complete**: 4 to the metadata bucket, 1 delegate who does not admit the variant (`jpt`), **3 with new finding** — GraphicsMagick fails in total silence and ImageMagick returns `rc=0` without writing a byte |
| Directory | 2 | A change of harness, without measuring |

**Uneasy consequence, and it is the one that must be brought to the line:** the published ceiling —15/56— **is outdated regarding its own refinement**, and declares it the worker2 himself in `fate-y-aristas.md` §3: *«the table has not been rebuilt `firmas-cierre.md` §4.4 with them»*. With `js` and `sup` moved, the block “other engine or other build” is from **17**, of 15. **Nobody has recommended
partition, and that's why the row keeps saying 15/56.**

### 6.3 ((b) How much it would cost to move from the ceiling, and to what source

**For the 15 (the ones that FATE could touch: FATE is already down and it is not enough.**
`fate-completo.md` §1.3 closes one to one: **5 with confirmed actual reading** (`oma`, `vc1` living and living `evc` dead bounce C16; `cavs` and `rcv` and living) and
**10 without real file profitable** (5 not found —`ac4`, `avs3`, `c2`,
`cvg`, `lbc`—, 1 declared extension collision —`bit`, whose 231 `.bit` in FATE are HEVC/VVC/MP3 in accordance with—, 4 outside of FATE domain —`dzi`, `nia`,
`nii`, `pml`, which are vips and non-coded formats—).

**And the roof doesn't move with those 5**, for the reason that it was already written:
confirms that the codec **LECTURA** exists, not that FFmpeg can **ESCRIBIR** the only source that would close the 15 it's really the other half of the sentence §4.4: **«compile FFmpeg with more coders»** —or bring another build—.
**Sad: I don't measure it, and I don't take it here.** It's the only debt `C28` that continues to ask for a download or a compilation.

**For the 41: no file source closes them, by construction.** Your prices are priced `firmas-cierre.md` §4.4 and are machine, not network:

| Remedies | n | Price written |
|---|---:|---|
| correct invocation | 23 | **minutes of FFmpeg, 0 network bytes** — 20 already written |
| entry with metadata inside | 8 | build an entry with ICC/IPTC/EXIF profile: **minutes** |
| treat fate as a directory | 2 | **a change of harness** |
| look at the `stderr` complete | 8 | **run those again 8** — already |

What's really left without doing in the 41 are **3 cells**: `chk` (another paradigm of invocation) and **2** of the directory bucket. Everything else is closed or reclassified.

**FATE COST, for registration:** `D:\Work\research\fate-suite`, **2 529 files, 1 345 840 190 B, 303 deputy Directories**, outside of the repository by §6.
**The download time and bandwidth are NOT registered anywhere in the repository** — I've looked for it on the 15 files that quote
`fate-suite`. It's a minor traceability gap, but it's worth saying before someone quotes a cost that nobody measured.

### 6.4 ((c) The statement that can be published today, drafted to paste

> **`C28` — roof declared with its cost.** Of the **56** destinations that the signature census gave for inscriptions, **FATE closes at a very close 15, and actually closes 0**: the corpus provides capacity for **read** and what the census needs is a sample **written**. With FATE already on disk (2 529 files, 1 345 840 190 B) the 15 have a direct data one to one —**5 with real reading, 10 without the profitable file**— and **the roof doesn't move**. The **41
> the remaining files are not a file problem and do not close any downloads**:
> are 23 of invocation (**20 already written**, 0 network bytes), 8 metadata dumps **are not conversion destinations**, 8 of `stderr` truncated (**already resolved**) and 2 in which the engine writes a directory. **No, three cells left** —`chk` and the two of them in the directory—and **a single debt that asks for external resources: a build of FFmpeg with more codifiers, whose cost is not
> measured.** *(And two counting notices: the partition of the pitfall 72 amount 42, no 56 —the full eight-class, is in `firmas-cierre.md` §4.4—; and the roof «15» does not incorporate the refinement of the round 11, that moves `js` and `sup` to that class and leave it in 17.)*

---

## 7. `C16` — the ceiling, written with its cost

I've never measured anything again: `aristas-nominales.md` §0/§4.2/§7 (the 445 and the three scenarios), `fate-y-aristas.md` §2 (n=69) and `fate-completo.md` §2 (n=95).

### 7.1 Where the hell they come from 54,78 % and the 445

The **75 874 undetermined edges** it's the one **54,78 %** of the 138 501 of the graph, and they are because **its format of ORIGEN is one of the 445 that no local motor knows** (`semi_entrada.json`, `estado == "no_materializable"`:
**359 of FFmpeg + 86 of ImageMagick**). Without being able to produce a file of that format, the input semiarist could never be tested.

The three scenarios of `aristas-nominales.md` §0:

| Scenario | Amount | Nominal | % |
|---|---|---:|---:|
| **A — lower** | the 75 874 are **all real** | 31 530 | **22,8 %** |
| **B — central** | behave like the verified ones **of his engine** | 67 345 | **48,6 %** |
| **C — upper** | they're all nominal | 107 404 | **77,5 %** |

### 7.2 ((a) What exactly is left out

**350 formats** (445 − 95) **without a single real file known in FATE.**

The covered are **95 of 445 (21,3 %)**: 69 of worker2 — paired by FATE deputy director with the same name — more 26 aka of worker11, each verified with `ffprobe` **without forcing format** before using it, not to repeat the collision of the name of the pitfalls 70/73. Per engine: **92 ffmpeg + 3 ImageMagick** (`heif`, `heic`, `3gp`).

| Level | n | criterion | result |
|---|---:|---|---|
| **Semiarist of entry** | 95 origin | `rc==0 && bytes>0`, sufficient 1 living destiny of `["mkv","wav","png"]` (`["png"]` in IM), top 25 s | **91 VIVA = 95,8 %** |
| **Edge** (origin × destination) | 546 pairs | the same, **NO** the contract 5 points | **365 good = 66,85 %** |

The 4 dead: `evc` (MPEG-5 EVC), `imf` (dubious pairing, declared),
`asf_o` (flaws in the three destinations with *«Invalid data found»*) and `3gp` (without video track).

**The bias, textual and without diluting** (`fate-y-aristas.md` §2.2): *«It is a bias of COBERTURA, not a random sample: FATE organizes its subdirectories by decoder, and the formats that have their own name in FATE tend to be those that once motivated a dedicated test case — that is, formats with more mature and more proven implementation»*. When folding the `n`, the bias **it
confirms instead of diluting**: the 24 aliases of FFmpeg are mostly old video game formats (Interplay, Delphine, Bethsoft, Westwood...), same category.

**And the number moves when it expands, and it publishes moved**: 97,1 % (n=69) →
**95,8 %** (n=95). It's still way above the 48,6 % of Scenario B.

### 7.3 ((b) How much it would cost to move from the ceiling, and to what source

**Via 1 — more aliases within FATE.** The *fuzzy-match* de worker11 found 26 aliases about 376 candidates: **correct rate of method, 6,9 %**. Extrapolating — and `fate-completo.md` §2.5 he declares it **projection, non-measurement**— they'd come out
**~24 aliases plus** with the same effort on the 350. That would lead to the coverage of 95 to ~119 of 445 (**~27 %**) and **it doesn't close**: the rest of the 350 it doesn't have a file in FATE because FATE doesn't have them, and it's not for 4 of them is diagnosed why (`dzi`, `nia`, `nii`, `pml` **are not audio/video codecs**: FATE is the corpus in accordance with FFmpeg and has no file of these types among its 2 529).

**Via 2 — sample banks by format, one to one.** She's the only one named in the three places where she's written (`fate-y-aristas.md` §2.5,
`aristas-nominales.md` §7, `HUECOS.md`), and **in none has a measured cost**.
On 350 exotic formats, each with its different source, is linear work in the number of formats without scale economy. **That's the bottom line for which `C16` it's a roof and not a task.**

**Via 3 — accept the bias of coverage as definitive**, that is the one that the report itself puts next to the 2. It's not a cost and it's what the claim of §7.4 explicit.

### 7.4 ((c) The statement that can be published today, drafted to paste

> **`C16` — lower cot with its declared bias, not a 54,78 % slope of measurement.** Of the **445** formats that no local engine can write — and that's why they leave **75 874 edges (54,78 %) without verdict**—, **95 (21,3 %) today have data with REAL files of FATE**, not manufactured by the engine itself 95: **semi-edge entrance 91/95 VIVA (95,8 %)** and
> **edge 365/546 (66,85 %)**, criteria `rc==0 && bytes>0` — **cheaper than the five-point contract, and declared**. The two figures are **far above 48,6 % of Scenario B** and near 77,5 % of Scenario C, which allows to assert that **the 54,78 % undetermined It does not behave uniformly as Scenario B assumes**. **The bias is covered and declared**: FATE names by decoder, so the sample favors the
> formats with more mature support — and **by folding the `n` of 69 to 95 the bias was confirmed instead of diluting** (the 24 new aliases are the same category:
> old video games with case of dedicated test). **They're left 350 formats without a single known real file**, and **no downloads closes them**: the same method would ~24 more alias (projecting from a successful measure rate of 6,9 %, not a measurement), and the rest requires **format to format sample banks, whose cost is not measured anywhere in the repository**.

---

## 8. What I propose to the teacher — I have not written it in the files that govern

**I haven't touched it `ESTADO-Y-REPARTO.md` nor `CLAUDE.md`**, as requested by the commission.
Here goes the text for the teacher to consolidate.

### 8.1 Row `C36`

> **THREE OF THE RESTING CINCO, 04/09/2026 by worker2** (`bench/mcp-cabos-y-techos.md`, round 14). **Ithom 2 — what's wrong with him `roots` in 2026-07-28**: MEASURED running the SDK, not reading the specification —
> `ServerSession.list_roots` is `@deprecated` with *«The roots capability is deprecated as of 2026-07-28 (SEP-2577)»* and **`filex.mcp.construir()` today, that notice**, 1 against **0** control without `on_roots_list_changed`. No replacement capacity: the withdrawal **channel** —the server's request half-called—and what's left is the *resolve* `Resolve(ListRoots)`, transport
> ≥2026-07-28 **batte in a `InputRequiredResult` and re-execute the body in each round**, that is literally the item 6. **Ithom 6 — idempotence**: the root cache fulfills (**1** `roots/list` per session, checked by execution on the real handler `Server._request_handlers`), and **FileX cannot suffer double execution today for a reason that §13 did not give: the SERVIDOR** —`lowlevel` no
> exportes any of the 4 parts `Resolve`, `mcpserver` the four—not just the client **a real fault,**: a transient failure of
> `roots/list` I'm leaving `sin_acceso=True` sealed with `_resuelto=True`, and the re-entry **I never asked again** (1 call, no 2) — session denied forever, with the opaque message R1/R4 disguised as legitimate denial (trapping) 43). **Ithom 5 — subsumption**: the rule of §4.4 has two sets and only the one in the scheme is automated; against the 27 of `video-audio-mcp` (13 particular cases of 2) the strict preaching catch **2/13** and the relaxed
> **13/13 with 1 false positive** (`trim_video`→`add_image_overlay`, same `start_time`/`end_time` with different meanings). **FileX: 0 couples with the two variants**, with hermetic test and two controls. **Ithom 3 is instrumented and PENDING** (`Raices.emisiones` + `FILEX_MCP_REGISTRO_ROOTS`;
> not manufacture an emission that does not occur) and **the item 1 remains out and declared**. They're left **two**: repeat §4 with another model and n≥10, and observe the actual emission.

### 8.2 Row `C28` — text §6.4, such as

### 8.3 Row `C16` — text §7.4, such as

### 8.4 Two new rows I propose to open

> **`Cxx` — root cache is not safe in the first concurrent call.** MEASURED (`bench/mcp-cabos-y-techos.md` §2.4): the `threading.Lock` of
> `Raices.asegurar()` let go **before** of the `await`, so N tools that enter at once with the cold cache make **N** `roots/list` — **2 of 2** measures, with negative control of harness to 1. It's not a correctional fault;
> is a linear cost in the parallelism of the model. **Not fixed on purpose**:
> the natural arrangement is to hold the lock through the `await`, and that changes the primitive by one of the `anyio` with risk of interlocking.

> **`Cxx` — Tasks (SEP-1686) exists integer in `mcp 2.0.0`, and `PLAN-ORQUESTADOR.md` §5.3 gives it by eliminated.** MEASURED: `tasks` it's field of `ClientCapabilities` and of `ServerCapabilities`, `mcp_types` export **30** task types, none of the five probes is prepped, and **`TaskStatus` =
> `working|input_required|completed|failed|cancelled`** — four out of five
> states are the ones who `job` invented by hand. **The nuance that prevents calling it refutation:** the seven probe docstrings say «(2025-11-25 only)”, which is just the version that Claude Code negotiates. **PENDING**: measure if `convert` long can be delivered as `Task` native, and what would cost in catalog.

### 8.5 Proposed correction to the pitfall 72 of `CLAUDE.md`

I don't propose a new pitfall for this: I propose **amending 72**, that today publishes a partition that does not add. Suggested text for the final parenthesis:

> *(**And the count of this pitfall is incomplete: the five classes add up 42, no 56.** The complete partition is of **eight** and it's in `firmas-cierre.md` §4.4 — missing **8 without classifying**, **4 that the engine does not know how to write** ((vips) and **2 `AVERROR_INVALIDDATA`**. This is pitfall 48 about another count, and survived a month because no one added the sums that the pitfall itself enumerates.)*

### 8.6 New pitfall I propose, if the master wants it

> **112. A `async def` without a single `await` inside DO NOT yield the event loop, so a contestant arne written with double measures its double and leaves green — MEASURE 04/09** (`bench/mcp-cabos-y-techos.md` §2.4). Two MCP tools released “at once” against a cold-rooted cache
> **1** back and forth, which is exactly the result that confirmed the comfortable hypothesis —*the cache holds the concurrence*—. It was the harness: the
> `list_roots` false didn't have a suspension point, so the two corrutins ran **serial**. With a `await` where a `roots/list` real—a round-trip cable—it would, they go out, they go out **2 of 2**, and the cache turns out **not be sure in the first concurrent call**. **The only thing that uncovered it was a simultaneous input counter inside the double itself**, that was worth 1 where
> the test needed 2: this is pitfall 38 —*if the condition you say reproduce was given*— moved from the processes to the corrutins, where the suspension point is invisible and **the absence of `await` it's no mistake**. **All arne of asynchronous concurrence needs a negative control without cession next to it: if the two cells give the same, the one above did not measure concurrence.**

---

## 8bis. The status of the suite and `ci/integridad.py`, with its four statements

**`ci/integridad.py` on this branch: 8 of 9 in green.** The one that fails is
`informes-registrados`, and failure **intentionally**: demands that this report be quoted in the table §1 of `ESTADO-Y-REPARTO.md`, and the order expressly prohibits touching that file because there is another worker in parallel. **It closes itself as soon as the teacher hits the row §8.1.** The other eight — girls (49 living, 0 dead), inventory, un-emoji-per-fila, pitfalls, manifests, secrets,
binary, en-curso—pass.

**The suite**, with the four statements that require the pitfalls 94 and 101:

| Declaration | Value |
|---|---|
| **Interpreter** | `.venv-mcp-filex\Scripts\python.exe`, **3.11.9, win32** |
| **Environment** | **Docker up** (`29.4.3`) |
| **Result** | **489 tests, 299,4 s, 2 failures, 3 jumped** |
| **What was left out of it** | 3 jumped, all declared before: the missing strester `salidas-hito6`, `FILEX_PRUEBAS_SIDECAR=1`, and one of the catalogue without `tiktoken` |
| **Machine state** | **Don't clear.** Another worker on the GPU lane |

**The two mistakes are not mine, and there's a trace to say it** (pitfall 111: *a motive is written with the trace of the subject ahead*):

1. **`test_bitrate_y_lock.test_la_guardia_no_se_repite_en_la_reentrada`** —
   `gpu.Lock("lote").tomar(espera=5)` returns `False`. Lock file says who has it: **`B3-sonda-vllm`, PID 20220, worktree
   `agent-aba8566b66697c12b`**, that's the other worker **pitfall 101 ((a) Verbatim**: *«It's not a mistake: it's C38 working»*.
2. **`test_watcher_n.test_proc_ve_al_escritor_y_replace_no`** — `rc=4294967295` with *«Error code: Wsl/Service/0x8007274c»*: **WSL2 he didn't start**. Machine status, no code.

**And control that pitfall 101 demands before blaming a change:** my diff touch **exactly two files**, `filex/mcp.py` and `pruebas/test_hito4.py`, and
**none of the two fallen tests mentions `mcp` not once** (`grep -c mcp` →
**0** in the two files). `pruebas/test_hito4.py` in the race **39 tests, 1 jumped, 0 failures**, and `test_sondeo` passes: **settlement `filex/mcp.py` no rigour**, because `mcp.py` does not enter the footprint of any engine.

---

## 9. Evidence Index

| File | Description |
|---|---|
| `salidas-mcp-cabos-techos/sonda_protocolo.py` → `protocolo.json` | §1. The SDK executed: versions, precations, FileX listings with its negative control, capabilities, Tasks |
| `salidas-mcp-cabos-techos/subsuncion.py` → `subsuncion.json` | §3. The verifier, FileX catalogue and positive control of the 27 of `video-audio-mcp`, with the two variants of the preacher |
| `salidas-mcp-cabos-techos/sonda_idempotencia.py` → `idempotencia.json` | §2. M0–M4 about the real handler, with negative control of harness in M4 |
| `salidas-mcp-cabos-techos/idempotencia_antes.json` | §2.3. Same probe **before** of the settlement: permanent refusal, measure |
| `filex/mcp.py` | The settlement M3 and the instrumentation of the item 3 |
| `pruebas/test_hito4.py` | Classes `Subsuncion` (3) and `RootsCacheYFallo` (5) |
