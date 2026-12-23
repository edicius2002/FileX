# MCP Tasks (SEP-1686) and the FileX job identifier

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/tasks-protocolo.md)

**Row `C48`.** worker4, CPU lane, round 15, 04/09/2026.
Outputs and harnesses in `bench/salidas-tasks-protocolo/`.

**Task:** `bench/mcp-cabos-y-techos.md` §8 (worker2) measured that *«`Tasks` exists whole and without prepping `mcp 2.0.0`»* while `PLAN-ORQUESTADOR.md` §5.3 gives it by eliminated.
If the protocol brings the mechanism, the `job_id` of FileX **can be a re-implementation**.

---

## 0. The result in four lines

1. **`PLAN-ORQUESTADOR.md` §5.3 is right in what it decides, and its origin reproduces integer — MEASURED.** The Tasks Mechanism **does not exist** in `mcp 2.0.0`: zero
   `enable_tasks`, zero `TaskStore`, zero modules `experimental`.
2. **The worker2 finding was already written — and declared worthless — in the report that he believed to refute.** `bench/sdk-mcp-capacidades.md` §3.2 it says literally: *«are the types and there is no mechanism; one `hasattr(types,'CreateTaskResult')` gives `True` in 2.0.0 and it means nothing»*.
3. **But §5.3 the fact and the cause is closed (pitfall 58), and there's a new fact that neither of us measured:** the mechanism **can be rebuilt by hand** on
   `mcp 2.0.0` — `tasks/get`, `tasks/list` and `tasks/cancel` **served from tip to tip**,
   `rc=0`. What kills him is not the SDK: it is the **client**.
4. **Claude Code 2.1.260 DO NOT declare capacity `tasks` — ACTION against the actual client.** Declares `roots` and `elicitation`, and nothing else `Task` native would be **dead code**.

**Recommendation, with the number ahead: keep the `job_id` own.** Migrating saves
**153 tokens catalogue (9,27 %)** and buys a surface that **0 of 1 measured customers** can use; and half face — disk strength, kill the process tree, TTL— **you have to write it the same way**, because CLI, watcher and API don't speak MCP.

---

## 1. What it says §5.3, and why it says — origin, REPRODUCED

Before calling false an assertion of others, you have to reproduce your measure and probate your mechanism (pitfall 58). The text in force:

> **Tasks (SEP-1686) was ELIMINATE OF THE Specification** — SDK himself warned him `1.23.0`-`1.29.0` and it worked whole; it's gone.

The origin is **`bench/sdk-mcp-capacidades.md` §3.1 and §3.2**, and is not a reading of the specification: it is a notice that the SDK itself 1.29.0 issued when using the API (`r_tasks_129.json`, field `avisos`):

```
DeprecationWarning: The experimental tasks API is deprecated and will be removed in mcp 2.0:
tasks (SEP-1686) were removed from the MCP specification and are expected to return as a
separate MCP extension.
```

§3.2 accompanied the notice with four checks on the installed package. **The four are reproduced today on `mcp 2.0.0` — MEASURED** (`sonda_tasks.json`, section `S2_mecanismo`):

| Checking §3.2 | Today | How |
|---|---|---|
| `mcp/client/experimental/` | `ModuleNotFoundError` | `importlib.import_module` |
| `mcp/server/experimental/` | `ModuleNotFoundError` | same as above |
| `mcp/shared/experimental/tasks/` | `ModuleNotFoundError` | same as above |
| `grep -rn "tasks/" mcp/ --include=*.py` | **1 line**, and it's a *docstring* (`mcp/server/extension.py:59`) | `grep` |

AND **three more checks than §3.2 did not**, all MEASURED, all in the same direction:

- `grep -rn "enable_tasks\|TaskStore\|task_store" mcp/` → **0 lines**.
- `Server.experimental` → `False`; `Server.enable_tasks` → `False`.
- `[a for a in dir(Server) if "task" in a.lower()]` → **`[]`**, empty list.

**Verdict on §5.3: the fact that decides — there is no mechanism — is true and sustains.** It's not a text that's expired by leavenity.

---

## 2. Description `Tasks` exactly, probed in execution

Sonda: `bench/salidas-tasks-protocolo/sonda_tasks.py` → `sonda_tasks.json`.
Environment: `mcp 2.0.0`, `mcp-types 2.0.0`, Python **3.11.9 win32**, `.venv-mcp-filex`.

### 2.1 The piece that separates the two readings: `Tasks` is from UNA era

`mcp_types 2.0.0` bring it in **two** era modules, and task types live in one — **MEASURED** (`S4_por_era`):

| | `_v2025_11_25` | `_v2026_07_28` |
|---|---:|---:|
| Types with `Task` in the name | **18** | **0** |
| `ServerCapabilities.tasks` is declared field | **yes** | **no** |
| `ClientCapabilities.tasks` is declared field | **yes** | **no** |
| New field of the era | — | **`extensions`** (SEP-2133) |

`LATEST_PROTOCOL_VERSION` = **`2026-07-28`**; `DEFAULT_NEGOTIATED_VERSION` = `2025-03-26`.

**Here's the misunderstanding, and it's an honest misunderstanding.** `mcp.types` does not reexport an era: reexport the module **aggregate** `mcp_types._types`, that's the one **union** of the two.
About the aggregate, `ServerCapabilities.model_fields` contains `tasks` **and** `extensions` at the same time — a state that was not real has **30** types counted by worker2 come from there. **MEASURED.**

### 2.2 «None is pre-empted" is not evidence — and there is positive control

worker2 probed five types and none brought a mark of precation. It is true, and does not mean what it seems, for two reasons MEASURED:

1. **The SDK does mark what it wants to mark.** Positive control of the same harness (`S6_control`):
   `ServerSession.list_roots.__deprecated__` → **`True`**. Where SDK removes some of the
   **API**, the mark. The types of task are not API retreat: they are **cable types of an earlier era**, that are preserved so that they can speak.
2. **Docstrings themselves say so, and worker2 quotes:** *«(2025-11-25 only)»* in 4 of the 5 the fifth, `TaskStatus`, it's not even a class:
   `typing.Literal['working','input_required','completed','failed','cancelled']`. **Ask if `Literal` it's pre-empted.**

**What is a real worker finding2, and confirmed:** four out of five states
`TaskStatus` it's exactly the ones that `job` he invented by hand **fifth, `input_required`, does not exist in `job`** — and he's the only one `convert` it might be necessary (a half-conversion elicitation). It is noted in §7.

### 2.3 What Claude Code HOY negotiates — the real client, not the SDK

worker2 measured `2025-11-25` against **Claude Code 2.1.238**. The customer of this machine today is
**2.1.260**, 22 later versions, so the measurement could be expired. **It's repeated.**

Test harness: `srv_sonda_initialize.py` — a MCP server **Raw JSON-RPC, without SDK on purpose**: with SDK through the SDK, not the client. Launched by a `claude -p` real with `--mcp-config` and `--strict-mcp-config`, cap 240 s **within the order**.

**Outcome — MEA** (`r_cliente_2_1_260.jsonl`, the full session are 6 lines):

```json
{"method":"initialize","params":{
  "protocolVersion":"2025-11-25",
  "capabilities":{"roots":{"listChanged":true},"elicitation":{}},
  "clientInfo":{"name":"claude-code","version":"2.1.260"}}}
```

- **Negocia `2025-11-25`** — reproduce a worker2 22 versions later. The measurement was not expired.
- **`tasks` It is NOT among the customer's capabilities.** Declares `roots` and `elicitation`.
  **This is the negative that decides the row.** By SEP-1686, a client who does not declare `tasks` no smiling tasks: I would never call `tasks/get`.
- **The server declared `tasks` intentionally** (`{"list":{},"cancel":{},"requests":{"tools":{"call":{}}}}`)
  **and the client tolerated it**: continued with `notifications/initialized` and `tools/list`.
  Declaring it is **harmless and useless**.

### 2.4 What if the customer doesn't support it — and a failure mode that he didn't expect

Cell B offers the era **new**: the server responds `protocolVersion: 2026-07-28` a client who asked `2025-11-25` (`cfg_sonda_2026.json` → `r_cliente_2026.jsonl`).

**The customer ABANDONA IN SILENCIO — MEASURED.** The meeting is adjourned 4 lines: the
`initialize`, is answered, and **he's not coming `notifications/initialized` nor `tools/list`**. There's no error on screen, and **`claude -p` answer `LISTO` equal**: the user gets a normal response and **zero tools**, without anything complaining.

Strengthen the conclusion of §5.3 —*build on `mcp>=2.0.0` it's right because it negotiates down*— and puts the price of the mistake: **the punishment for negotiating up is not a mistake, it is the silent disappearance of the server.** It's the form of the pitfall 25 about the protocol: two different causes (fallen server / discarded server) with the same paint.

---

## 3. You can deliver a `convert` long as `Task` native?

**Yes on the server, not on the client. And the “no” commands.**

### 3.1 On the server: the mechanism is rebuilt by hand — Point-to-point

This is a fact **new**: `sdk-mcp-capacidades.md` §3.2 he measured the mechanism is not, but he didn't measure if it can be rehabilitated.

`sonda_viabilidad_codigo.json`:

- The registration of methods of the `Server` low level is **open**:
  `add_request_handler(method: str, params_type: type, handler)`.
  Series only brings `ping` and `server/discover`.
- The four methods of the SEP **are recorded** with the parameters of the era 2025-11-25 (`GetTaskRequestParams`, `GetTaskPayloadRequestParams`,
  `PaginatedRequestParams`, `CancelTaskRequestParams`).
- The types **validan**: `Task` requires `taskId`, `status`, `createdAt`, `lastUpdatedAt`,
  `pollInterval`, `ttl`.

*(First failed and declared attempt: `add_request_handler` with two arguments and he gave
`TypeError`. The firm asks for three.)*

**And “registrational” is not “servant”, so it served** — `srv_tasks_20.py` (server
`mcp 2.0.0` with Handheld Drivers) against `cli_tasks_20.py` (raw JSON-RPC customer), top 30 inside the harness:

| Method | Answer | |
|---|---|---|
| `initialize` | `protocolVersion: 2025-11-25` | ok |
| `tools/list` | 1 tool | ok |
| `tasks/get` | `{taskId:"t-42", status:"working", pollInterval:1000, ttl:60000}` | **ok** |
| `tasks/list` | 1 task | **ok** |
| `tasks/cancel` | `{taskId:"t-42", status:"cancelled"}` | **ok** |

`rc=0` of the server, `stderr` empty. **MEASURED.**

### 3.2 The hole that makes it unfeelable even if it works

**The server serves `tasks/*` and not ANUNCIA —.** The `initialize` from that same server returns:

```json
"capabilities": {"experimental": {}, "tools": {"listChanged": false}}
```

`create_initialization_options()` derives the capabilities of the handlers that the SDK knows, and **`tasks` it's not between them**: on a `Server` alone emits
`{"experimental":{}, "extensions":{}}`. It would have to be **pee** the ability to hand so that a customer could discover them.

So the entire chain has three links and **two**:

| Link | Status |
|---|---|
| Serve `tasks/*` | **works** (measured) |
| Announce capacity | **you have to step on it** (measured: not issued) |
| The client asks for it | **it doesn't happen** — 2.1.260 does not declare `tasks` (measured) |

### 3.3 And the era of destiny wipes it out in silence

`ServerCapabilities` of `_v2026_07_28` **he's not in the field `tasks`**, and build it with `tasks`
**is accepted and the field is discarded without warning** (`V5_era_2026`:
`"ACEPTADO (campo ignorado o extra)"`). The day Claude Code passed from the era, a server that announced tasks **I would stop announcing them without a single mistake**. The path back declared by SDK is SEP-2133 (`extensions`, new field of that era). **PENDING:** if he gets here and when.

---

## 4. The cost, with the number

### 4.1 Catalogue — MEASURED, three scenarios in the SAME batch

Method identical to canonical `bench/salidas-hito4/h4_tokens_catalogo.py`:
`tiktoken`/`o200k_base` on the serialized catalog **as it travels by cable** (`model_dump(exclude_none=True, by_alias=True)`). Determinist, modelless: no noise to declare: `coste_catalogo_tasks.py` → `coste_catalogo_tasks.json`.

| Scenario | Tools | Tokens | Δ |
|---|---:|---:|---:|
| **E0 — today** (`job` including) | 5 | **1 650** | — |
| **E1 — migrate** (withdrew `job`) | 4 | **1 497** | **−153 (−9,27 %)** |
| **E2 — to stand both of you** (`job` + `execution.taskSupport` in `convert` and `batch`) | 5 | **1 672** | **+22 (+1,33 %)** |

Breakdown E0: `convert` 669 · `batch` 375 · `list_targets` 322 · `job` **153** ·
`inspect` 129. Insulated control (pitfall 36: the piece is measured, not the difference between two totals containing it): `"execution": {"taskSupport": "optional"}` = **10 tokens**.

**Forced balance (tramp 59).** The order quotes **1 605 tokens with 215 edges** (`bench/gotenberg-y-mcp.md`), and me E0 gives **1 650**. **The difference is attributed, not excused:** my record has **232 edges, 34 origin, 34 targets, 6 engines** compared with 215/30/29/6. The catalogue generates its `enum` the record, so **+17 edges → +45 tokens** (≈ 2,6 tokens per edge). It is not a discrepancy of method, and the three scenarios above
are **of the same batch**, so the deltas (−153, +22) they are comparable to each other.

*(Pro tip, and it's not from this row: the budget **≤1 200 tokens** of `CLAUDE.md` §5 it's over 450 and **grows with the record**. It's not constant.)*

### 4.2 Code

What you would have to write about `mcp 2.0.0`, all MEASURED as viable §3.1:

1. Four handlers (`tasks/get`, `tasks/result`, `tasks/list`, `tasks/cancel`).
2. A task store with TTL.
3. **Stepping down capacities** to announce `tasks`, that the SDK does not emit.
4. One branch by age: in `2026-07-28` none of this exists and is discarded in silence (§3.3).

**And what is NOT saved, which is the half-sided.** §5.3 further requests that *«the state of work persists in disk, not in memory of the session»*, and that *«`job_cancel` kill the process tree»*, and that **the four fronts see the same work**. `Tasks` replace the
**transport** the handle, not the storeroom: the CLI, the watcher and the API **they don't speak MCP**, so JSON for album work should write it the same. **Migrating does not erase a piece; adds a.**

### 4.3 Units — the line that would allow it (trapping 80)

*Before you propose anything you have to write the line `pyproject.toml` or of `CLAUDE.md` that would allow it; if it does not exist, what is measured is a decision of architecture.*

**There's no need for any new line here, and it's checked:**

- `pyproject.toml` declares **`dependencies = []`**. Literally zero.
- `filex/mcp.py` it matters `mcp` **lazy form, inside `construir()`** (`import mcp.types as t`, line 546), not on the module header. The MCP surface is optional by construction.
- The types of task **they're not a packet apart**: `mcp-types==2.0.0` dependency
  **fixed** of `mcp` (`Requires-Dist`), so they come with him.

**Conclusion of the pitfall 80: the escribable proposal without touching `pyproject.toml`.** It's not a decision of architecture disguised as a measure. *(Which, if perhaps, makes the "no" more honest: I do not reject Tasks because it does not burn, I reject it because it is not good.)*

---

## 5. The recommendation, with the number ahead

> ### **Keep the `job_id` not migrate, and not stand the two yet.**

| Option | What's up | What a purchase | |
|---|---|---|---|
| **Preserve `job`** | 153 tokens (9,27 % of the catalogue) | Works in the three eras and on the four surfaces | ✅ |
| **Migrate to `Task` native** | **−153 tokens**, and 4 handlers + warehouse + standoff capabilities | **Nothing today**: 0 of 1 clients measured declares `tasks` | ❌ |
| **Hold the two of us** | **+22 tokens (+1,33 %)** and the whole code above | A route that **0 clients** exercise | ❌ *still* |

**The number you decide is not tokens: it is the `0` of `capabilities`.** Save 153 tokens withdrawing `job` leaves FileX unsaved for long jobs compared with the only client measured, which is exactly the fault that §5.2 documents with evidence (a clip of 5 that's what he's over 900 timeout and lost a result that was made on disk).

**What is preserved from SEP-1686, and it is already done: the VOCABULAR.** §5.3 he prescribed it and
`job` he's got it 4 of 5 states. It is the right and cheap decision: to copy the form without relying on the mechanism.

**When to look at him again.** When a client declares `tasks` in its `initialize`. **The check costs an execution of ~7 s** and is written:

```sh
claude -p "Responde solo con la palabra LISTO." \
  --mcp-config bench/salidas-tasks-protocolo/cfg_sonda.json --strict-mcp-config --max-turns 1
```

and read it `capabilities` of the `initialize` in the `.jsonl`. **No need to touch `filex/` to monitor.**

---

## 6. What's left of you, and of whom

**De worker2 (`bench/mcp-cabos-y-techos.md` §8.4), partially:**

- *«`Tasks` exists **whole** and without prepping `mcp 2.0.0`»* → **the word “entero” is false.** There are **cable types of an era**; the **mechanism** gives 0 in the seven checks §1. And worker2 had the lead on — he turned the docstrings
  *«(2025-11-25 only)»*— and he didn't take it to the end.
- *«none of the five probes are prepped»* → **true and without probative value**, with positive control: the SDK **yes** marks `ServerSession.list_roots` and one of the five is a `typing.Literal`.
- **worker2 did the right thing by not calling it refutation** («the matiz that prevents calling it refutation” `C48` it opened well; what was left was the word “enterority”».

**De `PLAN-ORQUESTADOR.md` §5.3 — the fact holds, the cause is short (pitfall 58):**

- *«was removed from the specification»* is **true to `2026-07-28`** and **fake
  `2025-11-25`**, which is **just the era that Claude Code negotiates**. The text does not declare his era, and therefore worker2 could read it as false without making a mistake at all.
- And the operating motive that FileX can't use today **it's not the one §5.3**: it's not that the specification took it off, it's that **SDK does not bring the machinery** *and* **the client does not declare the capacity**. Two stronger and more proof reasons than the plan gives.

**From myself, in case you serve as a warning:** I came in waiting to refute §5.3 —the order suggested it—and what the probe reproduced was the report two weeks ago, word by word. **The material that saved the most work was `sdk-mcp-capacidades.md` §3.2, I had already declared useless the measure I had come to do.**

---

## 7. PENDING, declared

| What | Why didn't he close |
|---|---|
| **If any client declares `tasks`** | n=1 (Claude Code) 2.1.260, no other MCP client installed on this machine |
| **Serve a task to a client who does ask** | There is no such client here. The server end is MEASURE; the full cycle, not |
| **Yes, yes-2133 (`extensions`) bring Tasks back, and when** | It's a future; `_v2026_07_28` he's got the field `extensions` and no task |
| **The fifth state, `input_required`** | `job` has 4 of the 5 of `TaskStatus`. If FileX was to elicit in half of conversion, it would be necessary |
| **If `srv.run()` validates the method against the negotiated era** | It was measured that **returns** with a raw customer, with a strict client, he could refuse before he reached the handler |

---

## 8. What I propose to the teacher — I have not written it

**I haven't touched it `filex/`, `ESTADO-Y-REPARTO.md`, `CLAUDE.md` nor `PLAN-ORQUESTADOR.md`.**
`filex/mcp.py` is a worker3 in this round and I have opened it only to read it.

### 8.1 Corrected text for `PLAN-ORQUESTADOR.md` §5.3, first point

Replaces the *bullet* that today begins with «**Tasks (SEP-1686) was ELIMINATE…**»:

> - **Tasks (SEP-1686) cannot be used today, and for DOS stronger reasons than "they removed it from the specification" — 04/09/2026** (`bench/tasks-protocolo.md`). **((a) SDK does not bring the mechanism:** in `mcp 2.0.0` there are no `mcp/{client,server,shared}/experimental`,
>   `grep -rn "enable_tasks\|TaskStore"` gives **0 lines** and `dir(Server)` he doesn't have a single attribute `task`. **((b) The client does not declare the capacity:** Claude Code **2.1.260** announces `roots` and `elicitation`, and **`tasks` it's not** — a `Task` native would be code dead. **What does still exist are the cable TIPOS, and only the era
>   `2025-11-25`:** 18 types of task in `_v2025_11_25` and **0** in `_v2026_07_28`, where
>   `ServerCapabilities` he's not even got the field `tasks` —and build it with him **he discards it in silence**—. `mcp.types` reexport the module **aggregate** of the two eras, so
>   `hasattr(types, 'CreateTaskResult')` gives `True` and **it means nothing**: is the union, not the current era. **So the `job_id` you have to build it whole:** `job_status` /
>   `job_result` / `job_cancel`, with the SEP state vocabulary-1686 (`working`/`completed`/`failed`/`cancelled`; the fifth, `input_required`, does not apply while FileX does not choose), a probe interval suggested by the server (~1.000 ms for conversions) and a TTL. **And it's not a preventable re-implementation:** the mechanism **can be** hand-to-hand remake — the four `tasks/*` are recorded with `add_request_handler` and
>   **respond from tip to tip, `rc=0`**—, but the SDK **no, no** capacity and customer **she doesn't ask**; and half face — to persist on disk, to kill the process tree, TTL — you have to write it the same way, because the CLI, the watcher and the API **they don't speak MCP**.
>   **Cost measured from the three outputs:** withdrew `job` save **153 tokens catalogue (9,27 %)**; to stand the two costs **+22 (+1,33 %)**; keep it up 0 and it's recommended. **Check when a client declares `tasks`** — the check is an execution ~7 and is written in `bench/salidas-tasks-protocolo/`.

### 8.2 Row `C48` — text to close

> **CLOSED on 04/09/2026 per worker4** (`bench/tasks-protocolo.md`). **Keeps the
> `job_id` own.** `PLAN-ORQUESTADOR.md` §5.3 it is true and it is short in the cause (pitfall 58): the Tasks mechanism **does not exist** in `mcp 2.0.0` —zero `enable_tasks`, zero
> `TaskStore`, zero modules `experimental`—, and what worker2 measured are the **types of Wire of the Era `2025-11-25`** (18 types there, **0** in `_v2026_07_28`), re-exported from the module **aggregate** of the two ages, his *«none of them are prepped»* it doesn't prove anything, with positive control: the SDK **yes** marks `ServerSession.list_roots`. **The negative you decide is from the CLIENTE: Claude Code 2.1.260 —22 after the worker2 measurement, and
> negotiating the same `2025-11-25`— DO NOT declare capacity `tasks`**, so a `Task` native would be code dead. **New Made, Point-to-Edge MEANING:** the mechanism **yes, you can redo by hand** (the four `tasks/*` registered with `add_request_handler` respond with `rc=0`), but the SDK **no, no** the capacity and the half face — strength, killing the tree, TTL — you have to write it the same because CLI, watcher and API don't speak MCP. **Cost:
> migrate saves 153 tokens (9,27 %) and buy nothing; bear the two costs +22 (+1,33 %).**
> **No touching `filex/` nor `pyproject.toml`** (pitfall 80: `dependencies = []`, `mcp` it cares lazyly and `mcp-types` is fixed with him
> `tasks`, and yes-2133 return it.

### 8.3 New pitfall I propose, if the master wants it

*(It's going in the end, never in the middle `README.md` and in §10 of `ESTADO-Y-REPARTO.md`; I haven't done it because I can't touch those files.)*

> **116. A MCP client can download a server in silence, and the user receives a normal response with zero tools — 04/09** (`bench/tasks-protocolo.md` §2.4). Responding to the `initialize` with `protocolVersion: 2026-07-28` a Claude Code 2.1.260 that he had asked `2025-11-25`, the meeting **it is cut after `initialize`**: he's not coming `notifications/initialized` nor `tools/list`, there's no error on screen, and **`claude -p`
> answers equally well** — only with no tools. With the correct era, the same probe completes the six steps. **This is pitfall 25 on the protocol**: «fallen server, “slowserver” and “discardedserver” have exactly the same paint from the outside, and only a record **on the server side** the two of them. Corolary that extends the already written rule *«build on `mcp>=2.0.0` because it negotiates down»*: **punishment
> negotiating towards ARRIBA is not a mistake, it is the silent disappearance of the server** — so a MCP server must **echo the version that the client asks**, never offer yours, and
> **register your own `initialize`**, that is the only thing that distinguishes the three causes.

### 8.4 Minor amendment to `CLAUDE.md` §5, if you want

The line *«The MCP catalog comes in DIFERIDO ≤1.200 tokens still worth the name hygiene»* convive with a catalog measured today in **1 650 tokens**, that **grows with the record** (≈2,6 tokens by edge: 215→232 edges moved 1 605→1 650). I don't propose to change the rule—it's hygiene, not budget—but **the number next door is no longer today**.

---

## 9. Evidence Index

| File | Description |
|---|---|
| `salidas-tasks-protocolo/sonda_tasks.py` / `.json` | Types vs mechanism vs. Sections S0–S6 |
| `salidas-tasks-protocolo/srv_sonda_initialize.py` | Raw JSON-RPC MCP server that records the `initialize` of the client |
| `salidas-tasks-protocolo/cfg_sonda.json` → `r_cliente_2_1_260.jsonl` | Cell A: What Claude Code negotiates 2.1.260 |
| `salidas-tasks-protocolo/cfg_sonda_2026.json` → `r_cliente_2026.jsonl` | Cell B: silent abandonment by offering `2026-07-28` |
| `salidas-tasks-protocolo/sonda_viabilidad_codigo.py` / `.json` | If the registration of methods is open and the capabilities are issued |
| `salidas-tasks-protocolo/srv_tasks_20.py` + `cli_tasks_20.py` → `r_tasks_20.json` | `tasks/*` served from tip to tip over `mcp 2.0.0` |
| `salidas-tasks-protocolo/coste_catalogo_tasks.py` / `.json` | E0/E1/E2 in tokens `o200k_base` |
| `salidas-tasks-protocolo/MANIFIESTO.md` | `sha256`, size and exact order of each |

**Evidence of others reproduced:** `bench/sdk-mcp-capacidades.md` §3.1, §3.2 ·
`bench/mcp-cabos-y-techos.md` §8.4 · `bench/gotenberg-y-mcp.md` (the 1 605 tokens) ·
`PLAN-ORQUESTADOR.md` §5.2, §5.3.

---

## 10. The four statements from the environment

*(I didn't run the suite: my commission is measurement and design, and I didn't touch `filex/`. I declare the environment of measurements, which is what is needed to repeat them.)*

| Declaration | Value |
|---|---|
| **Interpreter** | `.venv-mcp-filex\Scripts\python.exe` — **3.11.9, win32** |
| **Environment** | `mcp 2.0.0` · `mcp-types 2.0.0` · `tiktoken 0.14.0` · Claude Code **2.1.260**. Docker **no need** for any of these measures |
| **What was left out of it** | The complete suite (I did not touch product code) and listed in §7 |
| **Machine state** | No clearing: other workers in the round 15. **No measure here is time** — are determinists (token count, presence of symbols, content of a `initialize`), so the noise doesn't move them |

**`ci/integridad.py` on this branch: 9 of 9 in green** — appointments (50 living, 1 of the, 0 stock, un-emoji-per-fila, pitfalls (115, without gaps), reports-registered, manifests (**0 new ones without manifest**), secrets, binary, en-curso.

*(And the way to that green deserves a line, because I almost tell it wrong.* **It was in 8 of 9 almost all the time**, failing `informes-registrados`, which requires this report quoted in
`ESTADO-Y-REPARTO.md` — a file that the order prohibits touching. I was going to hand it over, declared **a draft of a line on
`ESTADO-Y-REPARTO.md` I hadn't done that**, and control of the pitfall 101 he solved it in a warrant: `git log main..HEAD -- ESTADO-Y-REPARTO.md` returns **empty**, so it wasn't mine — **`main` progress** while I was in, and the teacher had already recorded the report when he had dispatched the round `main` to the branch, the ninth gets green alone. **The "brought" was my branch being old, not a change; and the red one that was to declare as
inevitable for half an hour to be fixed in another branch.**)*

*(Machine detail, if you'll get another one: `ci/integridad.py` **revitalize** on this console without `PYTHONIOENCODING=utf-8`, with `UnicodeEncodeError: 'charmap' codec can't encode character '⚫'` when printing `⚫` it's from the terminal `cp1252`, **no of the script**, and it's not a check failure: it's the pitfall 25 in console version — an exception that looks a lot like “the check is broken»—.)*

**I don't quote any commits from my own branch** (pitfall 115): the only references in this report are to files and sections of reports, which survive the `--squash`.
