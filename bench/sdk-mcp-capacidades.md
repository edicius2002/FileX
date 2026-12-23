# Capabilities of the MCP Python SDK

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/sdk-mcp-capacidades.md)

**Measured execution against three branches of the SDK installed in new venvs.** Date: 20 August 2026. Machine: Windows 10 Home 19045, Python 3.11.9. Without GPU.

Venvs created for this report (no one of the forbidden was touched):
`.venv-mcp-sdk-18` (`mcp==1.8.1`), `.venv-mcp-sdk-1x` (`mcp==1.29.0`), `.venv-mcp-sdk-2x` (`mcp==2.0.0`).

Code and raw data: `bench/salidas-sdk-mcp/`.
Method: minimum MCP servers and clients written for this report, released by stdio. SDK code has been read **only** where the execution did not give the answer.

> **Convention on the draft.** Each statement is marked **MEASURED** (there's a literal output in
> `bench/salidas-sdk-mcp/*.json` or `*.txt` backing it) or **PENDING** (not implemented).

---

## 0. Executive summary

| Question that blocked a decision | Response to measure |
|---|---|
| Exists `session.list_roots()` on the Python server? | **Yes, in all three branches.** But in `mcp 2.0.0` on the protocol **2026-07-28** with a coat `NoBackChannelError`. **MEASURED** |
| Arrives `notifications/roots/list_changed`? | **Yes, in 1.x and in 2.0.0-he's not coming in 2.0.0 on 2026-07-28.** In 1.x **there's no decorator**: you need to register the handler by hand. **MEASURED** |
| Can be **intersecting** the roots? | **Yes, without friction: the API returns a list and doesn't touch anything.** Nothing pushes to replace; replace is a programr decision, not SDK. **MEASURED** |
| What happens without customer roots support? | `McpError(-32600, 'List roots not supported')` **captureable**, the session is still alive `-32600` who wrote the Node server. **MEASURED** |
| **Is R13 implementable?** | **Yes. With `mcp>=1.9.4` on the classic road; with `mcp==2.0.0` only via `MCPServer` + `Resolve(ListRoots)`.** See §2.6 |
| There are Tasks (SEPs)-1686) in the SDK? | **In `1.23.0`–`1.29.0` yes, as `experimental`, and it works in full `2.0.0` I'm ELIMINATE.** The SDK itself says *«tasks (SEP-1686) were withdrawn from the specification»*. **MEASURED** |
| Progress keeps a long call alive? | **NO.** With 30 progress made, the call expired equally in the exact time frame (`anyio.fail_after`), progress doesn't push him. **MEASURED** |
| **We have to build the building `job_id`?** | **Yes, in full.** There's nothing in the stable protocol on what to support §3.6 |
| Accepts `ImageContent` base64 pure? | **Yes. The prefix also `data:`, and trash, and the empty chain.** The SDK **no base64 validation in any branch**: `data: str` and nothing more. **MEASURED** |

---

## 1. Table of versions: SDK → protocol → capacities

### 1.1 The three branches of action in implementation

| SDK | `LATEST_PROTOCOL_VERSION` | Protocol negotiated with itself | Server API | roots | progress | Tasks SEP-1686 |
|---|---|---|---|---|---|---|
| `mcp 1.8.1` | `2024-11-05` | **2024-11-05** | `Server` (decorators) + `FastMCP` | `session.list_roots()` **yes** | **customer can't ask** | does not exist |
| `mcp 1.29.0` | `2025-11-25` | **2025-11-25** | `Server` (decorators) + `FastMCP` | `session.list_roots()` **yes** | `call_tool(progress_callback=…)` **yes** | **yes, `experimental`, pre-trial** |
| `mcp 2.0.0` | `2026-07-28` | **2026-07-28** | `Server` (handlers by builder) + `MCPServer` | `session.list_roots()` **exists but dies** in the modern era | `ctx.session.report_progress()` **yes** | **deleted** |

**MEASURED** (`interop_*.json`, `r_129_*.json`, `r_200_*.json`).

In `mcp 2.0.0` the types are no longer defined in `mcp/types.py`: they care about the package **`mcp_types` 2.0.0**, a separate unit. `mcp.types` he's a reexporter. **MEASURED**

### 1.2 In which version each thing appears (set on wheels, without installing)

Script: `bench/salidas-sdk-mcp/sondear_wheels.py` (download with `pip download --no-deps` and inspect the `.whl` as ZIP).

| Version | Protocol | `progress_callback` in `call_tool` | Capability `roots` declared **only** if there's a callback | Pilot tasks |
|---|---|---|---|---|
| 1.8.1 | 2024-11-05 | **no** | **no** (she always declares) | no |
| 1.9.0 | 2025-03-26 | **yes** | **no** | no |
| 1.9.4 | 2025-03-26 | yes | **yes** | no |
| 1.12.4 / 1.16.0 / 1.20.0 | 2025-06-18 | yes | yes | no |
| 1.21.0 / 1.22.0 | 2025-06-18 | yes | yes | no |
| **1.23.0** | 2025-06-18 | yes | yes | **yes** ← here they go |
| 1.24.0 … 1.28.1 | 2025-11-25 | yes | yes | yes |
| 1.29.0 | 2025-11-25 | yes | yes | yes (**pre-trial**) |
| 2.0.0 | 2026-07-28 | yes (`progress_callback`) | yes | **no, eliminated** |

**MEASURED.** Precise thresholds: `progress_callback` **from 1.9.0**; capacity-building `roots`
**between 1.9.0 and 1.9.4**; Tasks **from 1.23.0**; Deleted tasks **in 2.0.0**.

### 1.3 The failure `1.8.1` which explains the measurement of Node

`mcp 1.8.1` declares capacity `roots` **always**, there's callback or no (`client/session.py:118-124`, with a `# TODO` of the authors themselves admitting it `r_181_sin_roots.json`:

```
t_roots_cap  -> {"roots": true, "roots.listChanged": true, ...}       <- MIENTE
t_roots      -> McpError(-32600, "List roots not supported")          <- la verdad
```

`check_client_capability()` returns **`true`** and the actual call fails act followed. **MEASURED.**

**This closes a loose end of `bench/mcp-refs-confinamiento.md` §1.1**: the
`Failed to request initial roots from client: MCP error -32600: List roots not supported` that Node's server wrote to stderr **it wasn't a Node server failure, it was a false positive of the harness client** (`.venv-mcp-md`, `mcp 1.8.1`). The server asked why the client had said he knew how to respond `mcp>=1.9.4` the client no longer declares it and the server **not even
question**. **MEASURED.**

### 1.4 Interoperability between processes (client in one venv, server in another)

It is the restriction that truly inherits FileX: FileX delivers a **server**; the customer brings **his own** version of SDK. Full Matrix, `t_ping` in each cell (`interop_*.json`):

| ↓ client \ server → | srv `1.8.1` | srv `1.29.0` | srv `2.0.0` |
|---|---|---|---|
| cli `1.8.1` | 2024-11-05 ✔ | 2024-11-05 ✔ | **2024-11-05 ✔** |
| cli `1.29.0` | 2024-11-05 ✔ | 2025-11-25 ✔ | **2025-11-25 ✔** |
| cli `2.0.0` | **✘ the server** | 2025-11-25 ✔ | 2026-07-28 ✔ |

**MEASURED.** Two readings, both important for FileX:

1. **A server on `mcp 2.0.0` is back-up compatible with old customers.** Negocia 2024-11-05 with a client 1.8.1 and 2025-11-25 with one 1.29.0, and the tools respond.
   Building on 2.0.0 **no** leave out old customers.
2. **A server on `mcp 1.8.x` dies before a client `2.0.0`.** The modern client sondea
   `server/discover` before handshake; the server 1.8.1 he doesn't know the method, `ValidationError` pydantic against the union of petitions **he's not captured**, the process falls and the customer sees
   `MCPError(-32000, 'Connection closed')`. Verbatim Trace `stderr_interop_cli200_srv18.txt`:

   ```
   ListToolsRequest.method
     Input should be 'tools/list' [type=literal_error, input_value='server/discover', input_type=str]
   ```

   **It is not an elegant degradation: it is the fall of the server process.** **MEASURED.**

> This **reinforcement** the already known fact that `mcp~=1.8.0` and `mcp>=2.0.0` do not coexist in a venv, but move it: FileX problem is not packing both, is that **fixing the old branch is a time bomb**. `mcp~=1.8.0` is discarded for FileX for incompatibility forward, not just for lack of capacity.

---

## 2. `roots` — verdict on R13

Code: `srv_1x.py` / `cli_1x.py`, `srv_2x.py` / `cli_2x.py`, `srv_2x_resolve.py` / `cli_2x_resolve.py`.

### 2.1 ¿IPR exists? What signature?

**Yes, in all three branches** (read in the SDK installed and exercised in execution):

```python
# mcp 1.8.1  — mcp/server/session.py:258
async def list_roots(self) -> types.ListRootsResult

# mcp 1.29.0 — mcp/server/session.py:362
async def list_roots(self) -> types.ListRootsResult

# mcp 2.0.0  — mcp/server/session.py:317   (decorated @deprecated)
@deprecated("The roots capability is deprecated as of 2026-07-28 (SEP-2577).",
            category=MCPDeprecationWarning)
async def list_roots(self) -> types.ListRootsResult
    # Raises: NoBackChannelError
```

It is called from within a tool handler: `server.request_context.session.list_roots()`.
`ListRootsResult.roots` it's a list of `Root(uri, name)`, with `uri` in form `file:///D:/…`.
**MEASURED** (`r_129_con_roots.json`, step `t_roots`).

**No hook `oninitialized` in the SDK Python.** The TS reference asks for roots in `oninitialized` (`servers/src/filesystem/index.ts`); on Python **there's no such hooking point** in the `Server` low level: `InitializedNotification` just move an internal state machine (`mcp/server/session.py:211`). Design Consequences for FileX: **roots are asked lazyly, in the first call that needs them**, not when it starts. **MEASURED.**

### 2.2 The notification of change

**In 1.x arrives, but there is no decorator.** The `Server` low level exposure `@server.list_tools()`,
`@server.call_tool()`, `@server.progress_notification()`… and **none** for
`notifications/roots/list_changed`. You have to write on the map by hand:

```python
server.notification_handlers[types.RootsListChangedNotification] = on_roots_changed
```

Works. Verbatim server trait (`stderr_129_con_roots.txt`):

```
[srv +  0.047s] RECIBIDA notifications/roots/list_changed: RootsListChangedNotification(
                  method='notifications/roots/list_changed', params=None, jsonrpc='2.0')
```

And the rereading back returned the list **new** (`r_129_con_roots.json`, step
`t_roots_tras_cambio`): the client changed `raiz_srv/sub;raiz_fuera` to `raiz_srv` and the server saw it. **MEASURED.**

**In `mcp 2.0.0` on 2026-07-28 notification is not reached.** The client sends it without error, the server has the registered handler, and the server event log is released **empty** (`r_200_con_roots.json`, step `t_eventos_tras_list_changed` → `{"eventos": []}`). In the same version with `mode="legacy"` (protocol 2025-11-25) **yes** arrives (`r_200_legacy.json` →
`{"eventos": [{"t": 0.328, "evento": "roots/list_changed"}]}`). **MEASURED.**

Plus, pass `on_roots_list_changed` to the builder of `Server` of 2.0.0 emits on the start:

```
MCPDeprecationWarning: The roots capability is deprecated as of 2026-07-28 (SEP-2577).
```

**MEASURED** (`stderr_200_con_roots.txt`, first line).

### 2.3 What happens when the customer does NOT support roots

**Branch 1.x — clean and captureable error, the session survives** (`r_129_sin_roots.json`, `r_181_sin_roots.json`):

```json
{"ok": false,
 "excepcion": "mcp.shared.exceptions.McpError",
 "repr": "McpError('List roots not supported')",
 "code": -32600,
 "message": "List roots not supported"}
```

**It's the same `-32600` and the same text that Node's server wrote.** The Python server does exactly the same as Node's: try, fail, and you can follow with your list of arguments.
The difference is that in Python **error comes as exception to FileX code**, not as a log line of a bookstore: FileX decides what to do with it and **don't filter it to the model if you don't want to**.
This fits with R4 (opaque message): the detail stays on the server.

**Branch 2.0.0, was modern — fails for a different and worse reason** (`r_200_con_roots.json`), and the client **yes** declared roots:

```json
{"ok": false,
 "excepcion": "mcp.shared.exceptions.NoBackChannelError",
 "code": -32600,
 "message": "Cannot send 'roots/list': this transport context has no back-channel for server-initiated requests."}
```

I mean, in the protocol 2026-07-28 **no channel back server→client during a tool call**. `session.list_roots()` is unusable there, with customer support or without it.

### 2.4 The road that does work on 2.0.0: `Resolve(ListRoots)`

The modern era replaces the channel back by **`InputRequiredResult`**: the server returns “I need this” instead of the result, the client solves it and **reintenta** the call carrying
`input_responses` + `request_state`. `ListRootsRequest` it's one of three `InputRequest` possible (the other two are sampling and elicitation).

`MCPServer` encapsulate it: a parameter `Annotated[ListRootsResult, Resolve(fn)]` the solution returns the marker `ListRoots()`. The framework translates **only** according to the protocol negotiated (`mcp/server/mcpserver/resolve.py`, header docstring):

> «>= 2026-07-28 batches the requests into an `InputRequiredResult` and resumes when the client retries […]; <= 2025-11-25 each standalone server-to-client request mid-call.»

**Measured in the two eras against the same server** (`r_2x_resolve.json`):

| mode | protocol | `t_roots_resolve` | roots received | intersection |
|---|---|---|---|---|
| `auto` | **2026-07-28** | 14,0 ms | 2 | correct |
| `legacy` | **2025-11-25** | 12,0 ms | 2 | correct |

**The cost of the modern era is despicable (14 ms vs 12 ms), but the solution is executed TWO times by call** — one to issue `InputRequiredResult` and another after the re-entry (`stderr_2x_resolve_auto.txt`: four `resolver pedir_roots()` for two calls). **MEASURED.**

> **Rule that inherits FileX from this:** in `mcp 2.0.0`, the body of a tool that asks for roots
> **can run more than once by model call**. All FileX tool you use
> `Resolve` it must be **idempotent to the point where the roots are**: no file creation, process release or consumption before that line.

### 2.5 Intersecting: the API does not push anything

**The SDK returns a list and gets unintentioned.** There is no `applyRoots()`, there is no internal state that overwrites, there is nothing equal to the line `index.ts:181` replace the list is a decision that the programmer makes by writing an assignment; intersecting costs the same effort. **The concern that “the API pushes to replace” is refuted.**

The intersection implemented in `srv_1x.py::t_roots_interseca` (16 lines) and measure:

```
servidor : ["D:\...\raiz_srv"]
cliente  : ["file:///D:/.../raiz_srv/sub", "file:///D:/.../raiz_fuera"]
efectiva : ["D:\...\raiz_srv\sub"]
```

`raiz_fuera` **discarded**, `raiz_srv/sub` **preserved**. The customer can only **close**.
Identical result in the three setups tested (1.29 classic, 2.0.0 modern, 2.0.0 legacy).
**MEASURED** (`r_129_con_roots.json`, `r_2x_resolve.json`).

The rule implemented, which must be:

- customer root **contained in the** on one of the servers → stays **of the client** (close);
- customer root **wider** that one of the server → stays **of the server** (not expand);
- customer root **disjunta** → it **discards**;
- **without customer roots** → unchanging list of the server, such as.

Segment comparison `os.path.normcase` on both sides and `+ os.sep`, which is R2 + R3 already measures `mcp-refs-confinamiento.md`. Conversion `file:///D:/…` → `D:\…` you have to write it by hand (removing the left bar before the letter of the unit); they are 6 lines and they're already in the code.

### 2.6 Verdict on R13

> **R13 intersection has no technical obstacle.** What changes with the version is not *if* it can be intersected, but *why APIs are asked for roots*.

**Minimum version and form, by branch:**

| If FileX fixes… | ¿R13? | How | Risk |
|---|---|---|---|
| `mcp~=1.8.0` | Technically yes | `session.list_roots()` | **REJECT.** The server **dies** to a customer 2.0.0 (§1.4). In addition to the `check_client_capability` lying (§1.3) |
| **`mcp>=1.9.4,<2`** | **Yes, without qualifications** | `session.list_roots()` + manual handler `list_changed` | Branch that will be obsolete |
| **`mcp>=2.0.0`** | **Yes, but only because of `MCPServer` + `Resolve(ListRoots)`** | `Annotated[ListRootsResult, Resolve(fn)]` | `session.list_roots()` **it's no use** in 2026-07-28; the body is executed 2 times |

**Recommendation: `mcp>=2.0.0`, with roots ordered by `Resolve(ListRoots)`.** It is the only combination that works in the three eras of the protocol at once (measure: negotiable 2024-11-05, 2025-11-25 and 2026-07-28 according to the client, §1.4) and the only one who is not dead when customers update.

**A measured caveat that compels you to write extra code.** `Resolve(ListRoots)` **abort the entire call** if the client did not declare roots, in the two eras (`r_2x_resolve_sin_roots.json`):

```
MCPError(-32021, "Client did not declare the roots capability required by resolver
                  '__main__:pedir_roots'", {'requiredCapabilities': {'roots': {}}})
```

**That's exactly the opposite of what R13 requires.** R13 says that without customer roots is followed with the unchanging list of the server; `Resolve` says that without customer roots there is no tool.
So FileX **he can't testify `Resolve(ListRoots)` as a hard dependence on their tools**.
The right way:

```python
@server.tool()
async def convert(origen: str, destino: str, ctx: Context) -> str:
    caps = ctx.client_capabilities                  # None o ClientCapabilities
    if caps is not None and caps.roots is not None:
        roots = await pedir_roots_via_resolve(...)  # o el camino perezoso
        raices = intersecar(RAICES_INMUTABLES, roots)
    else:
        raices = RAICES_INMUTABLES                  # R13: degradar, no fallar
    ...
```

`ctx.client_capabilities` exists in `mcp 2.0.0` (`mcp/server/mcpserver/context.py:315`) and on the low-level server is `session.check_client_capability()`. **MEASURED** that both return
`True`/the correct capacity in 2.0.0 (`r_200_con_roots.json`, step `t_roots_cap`).

**PENDING:** the exact pattern to ask for roots **conditionally** with `MCPServer` without that
`Resolve` the measured is that the hard way is not good; the alternative way (to call the mechanism from the body) has not been exercised.

**PENDING:** how real customers behave (Claude Desktop, Claude Code, IDEs) — what they say, what roots they send and if they emit `list_changed`. Here only client-Python has been measured against server-Pythons.

---

## 3. Tasks (SEP-1686) and progress — the rule of `job_id`

Code: `srv_tasks_129.py` / `cli_tasks_129.py`, `prueba_progreso.py`, `srv_2x.py`, `cli_1x.py`.

### 3.1 SEP-1686 exists in `1.23.0`–`1.29.0`, and it works whole

`server.experimental.enable_tasks()` complete infrastructure and **authorregistra**
`tasks/get`, `tasks/result`, `tasks/list` and `tasks/cancel`, with `InMemoryTaskStore` by default and extension points for Redis. Measured flow from point to end (`r_tasks_129.json`), a job
**20 s** with a customer timeout **8 s**:

| Step | Result |
|---|---|
| Call **blocker** normal | `McpError('Timed out … Waited 8.0 seconds.')` to the 8 002,5 ms. **The result is lost** |
| The **same** tool as a task | asa returned in **5,1 ms**: `taskId`, `status="working"`, `pollInterval=500` |
| Probe `tasks/get` | `working` → … → `completed` |
| `tasks/result` | **`"convertido en 20.0s"`, `isError=false`** — the result **he's not lost** |
| `tasks/cancel` on another task | `status="cancelled"` |
| `tasks/list` | returns only the tasks of the session itself |

Capacity announced by the server:
`tasks: {list: {}, cancel: {}, requests: {tools: {call: {}}}}`.
The tool is noted `execution: {taskSupport: "optional"}`. **MEASURED.**

**It's literally the rule 9.4 working.** And that's why it matters so much what's coming now.

### 3.2 SEP-1686 is ELIMINATE IN `mcp 2.0.0`

Verbatim notice issued by SDK itself 1.29.0 using the API (`r_tasks_129.json`, field `avisos`):

```
DeprecationWarning: The experimental tasks API is deprecated and will be removed in mcp 2.0:
tasks (SEP-1686) were removed from the MCP specification and are expected to return as a
separate MCP extension.
```

Verified in the installed package `mcp 2.0.0`:

- `mcp/client/experimental/` — **does not exist**;
- `mcp/server/experimental/` — **does not exist**;
- `mcp/shared/experimental/tasks/` — **does not exist**;
- `grep -rn "tasks/" mcp/ --include=*.py` → **one line**, and it's a *docstring*:
  `mcp/server/extension.py:59: """A new request method an extension serves, e.g. `tasks/get`."""`

**MEASURED.** Matiz you have to know: **the types still exist** (`CreateTaskResult`, `Task`,
`GetTaskRequest`, `ServerTasksCapability`… the 30) because they live in the package `mcp_types` 2.0.0 and
`mcp.types` the reexporta. **The types are present but the mechanism is missing.** A `hasattr(types, 'CreateTaskResult')` gives `True` in 2.0.0 and **it means nothing**. **MEASURED.**

The announced return road is SEP-2133 (`Extension` + `MethodBinding`), and the example that SDK itself puts of extension method is `tasks/get`. **PENDING:** if that extension comes and when.

### 3.3 Progress does not keep a long call alive

It's the question I decided if progress could replace `job_id`. **The answer is no, in the two branches.**

**`mcp 1.29.0`** (`r_129_slow.json`), work **60 s** progress every second:

| Phase | Timeout | Result |
|---|---|---|
| A | 90 s | **OK to the 60 666 ms**, 60 notifications of progress received |
| B | **20 s** | **`McpError('Timed out … Waited 20.0 seconds.')` to the 20 027,9 ms**, with **19 progress already delivered** |

**`mcp 2.0.0`, modern 2026-07-28** (`r_progreso_2x_auto.json`), work **30 s**:

| Phase | Timeout | Result |
|---|---|---|
| A | 45 s | **OK to the 30 291,7 ms**, **30** notifications received |
| B | **10 s** | **`MCPError(-32001, "Request 'tools/call' timed out")` to the 10 013,9 ms**, with **9 progress already delivered** |

**Progress came, was being delivered at the same time, and the deadline expired the same.** The cause is in the code: `mcp/shared/session.py:291` uses `anyio.fail_after(timeout)`, a **absolute deadline** before sending the request; no incoming notification rearma. **MEDIDE + read.**

After the expiration, in the two branches:

- **the session survives** — the `t_ping` next responded in 3,5 ms (1.29) and 5,0 ms (2.0.0);
- **the server is still working** in the abandoned call — to `t=+99,6 s` continued to emit the passage 19/60 of a job that the client had already given for dead (`r_129_slow.json`);
- **there's no way to get the result back.** In 2.0.0 explicitly verified:
  `metodos_client_con_task_o_resume: []`. **MEASURED.**

> **It's the fault `bench/mcp-refs-multimedia.md` §9.4 reproduced in Python, in 20 lines, no FFmpeg.** The work is completed, the album is fine, and the model receives a timeout
> **he doesn't fix it**: just makes the model see how something is going to lose anyway.

### 3.4 What is the use of progress

For the only thing that the name says: that the client distinguishes “working” from “collecting”» **inside** the time frame, and for the interface to show a bar **valuable cosmetics, not a life control mechanism**. It's worth implementing, but **no** counts as response to 9.4.

Measured implementation details:

- **`mcp 1.8.1`: the customer CAN'T ask for progress.**
  `TypeError("ClientSession.call_tool() got an unexpected keyword argument 'progress_callback'")`.
  **MEASURED** (`r_181_slow.json`). Without `progressToken` in the `_meta`, the server has no to issue.
- **`mcp>=1.9.0`**: `call_tool(..., progress_callback=cb)` and SDK uses the `request_id` as
  `progressToken`. On the server, `ctx.session.send_progress_notification(progress_token=…)` with the token taken from `ctx.meta.progressToken`. **MEASURED**.
- **`mcp 2.0.0`, was modern: the pattern of 1.x stops running in silence.** `ctx.meta` **no
  `progressToken`** — bring the new keys `io.modelcontextprotocol/protocolVersion`,
  `…/clientInfo`, `…/clientCapabilities`. A ported server that measures `progress_token=None`, he doesn't emit anything, and **it's no mistake**: the client simply receives **zero** progress (measured: first pass, `n_progresos: 0` in the two phases). The correct API is
  **`ctx.session.report_progress(progress, total, message)`**, that doesn't need token and it's *no-op* if the caller asked for no progress, with her, 30/30 notifications. **MEASURED** — this failure was committed and corrected during measurement; the two results are in the historical of `srv_2x.py`.
- In 2.0.0, progress **client→server** is deprecated (SEP)-2577); the **server→client**, that's the one who cares about FileX, he's still alive. **MEASURED** (verbatim notice `mcp/client/client.py:530`).

### 3.5 So the protocol solves the `job_id`?

> **FileX has to build it whole.** **MEASURED.**

The reasoning, closed:

1. The **progress** does not prevent timeout or recover the result (§3.3). Discarded as an alternative.
2. **Tasks (SEP-1686)** solve the real problem (§3.1) but **was removed from the specification** and **removed from SDK in 2.0.0** (§3.2). Supporting him compels to fix
   `mcp>=1.23,<2` — I mean, to give up the protocol 2026-07-28 and to stay in an API that their own authors brand as precada and already erased in the following version.
3. The **extension SEP-2133** that would bring the chores back **there is no such thing as yet**.

### 3.6 What FileX has to build, and how

**Specific recommendation for the milestone 4: `job_id` own on the level of the tool, not the protocol, with THREE tools and `job_id` back when you start.**

```
convert(origen, destino, formato, …)  ->  { "job_id": "…", "estado": "en_curso",
                                            "sondear_en_ms": 1000 }        <- SIEMPRE, ~30 tokens
job_status(job_id)                    ->  { "estado": "en_curso"|"hecho"|"error"|"cancelado",
                                            "avance": 0.42, "mensaje": "…" }
job_result(job_id)                    ->  { "ruta": "…", "bytes": …, "duracion_s": … }  (R1 de patrones)
job_cancel(job_id)                    ->  { "estado": "cancelado" }
```

**The concrete decisions, each with its measured reason:**

1. **The handle is delivered ALWAYS at first, never at the end, and never conditioned to a boolean.** It's the only way that 9.4 the measurement of the `run_task` the number equals:
   **5,1 ms to the handle** for a job 20 s (§3.1).
2. **Without fork « fast block / slow returns asa».** You can't know in advance: in the original measurement a clip **5 seconds** over **900 s**. A signature, a behavior.
3. **Separate tools, not a `job_id` optional in the response `convert`.** The catalogue costs tokens (`mcp-refs-multimedia.md` §2.1: the roof of the sector are 7.964), but three minimum schema tools are ~200 tokens (**estimate, PENDING to measure**) and **the model doesn't have to guess** if what you received is a result or a handle.
4. **Copy the form of `Task` of the-1686 even if the mechanism is not used**: `estado` with the same vocabulary (`working`/`completed`/`failed`/`cancelled`), a `pollInterval` that the server suggests, and a **TTL**. If the extension SEP-2133 come, migrating is changing the transport and not the data model. `run_task` back `pollInterval=500`; for minutes conversions, **1.000 ms is a more reasonable starting point** — **PENDING** measure the cost in probe tokens.
5. **The state of work lives outside the session process.** The failure 9.4 it's that the job was completed and no one could know: if the `job_id` only lives in memory of the MCP server, a fall or a customer reconnection reproduces the exact error that is being attempted to fix. A JSON file for work in the FileX status directory is enough and also serves the CLI, the watcher and the
   HTTP API — the four fronts see the same work. **This is what justifies the `job_id` even if Tasks returned**: `InMemoryTaskStore` is session; FileX handle has to survive the session.
6. **`job_cancel` must kill the process tree**, not only marking the state — it is R of
   `mcp-refs-multimedia.md` §9.5 (`ffmpeg-mcp-lite` left orphans alive 13 minutes).
7. **Progress is also implemented, not at the same time.** `ctx.session.report_progress()` in 2.0.0 during the window in which `convert` he hasn't returned yet, and `job_status` for everything else.

**Estimated cost:** the `TaskStore` + `run_task` of the SDK 1.29 are ~600 lines including the store, the message queue and the scope per session. FileX version is smaller because it does not need the eicitation or sampling inside the job, but **yes** needs persistence on disk, that SDK does not bring. **PENDING:** firm estimate.

---

## 4. `ImageContent` — what accepts the SDK

Code: `prueba_imagecontent.py`, more the real round and round by stdio in `srv_1x.py::t_img`.

### 4.1 Result: SDK does not validate base64. In no branch.

Identic in `1.8.1`, `1.29.0` and `2.0.0` (`r_imagecontent_*.json`):

| Case | Construction | Round and round the wire | Verbatim error |
|---|---|---|---|
| base64 pure (96 car.) | **accepts** | intact | — |
| **`data:image/png;base64,…`** (118 car.) | **accepts** | **intact** | — |
| `"esto no es base64 !!!! @@@@"` | **accepts** | intact | — |
| empty chain `""` | **accepts** | intact | — |
| padding `=` deleted | **accepts** | intact | — |
| base64 with `\n` in the middle | **accepts** | intact | — |
| `bytes` instead of `str` | **rejects** | — | `Input should be a valid string, unable to parse raw data as a unicode string [type=string_unicode]` |
| `int` | **rejects** | — | `Input should be a valid string [type=string_type, input_value=12345, input_type=int]` |
| `None` | **rejects** | — | `Input should be a valid string [type=string_type, input_value=None, input_type=NoneType]` |

**The only validator is the type `str` pydantic.** The field is declared thus, without annotations or validators, in the three branches:

```python
class ImageContent(BaseModel):        # 1.8.1 / 1.29.0
    type: Literal["image"]
    data: str                          # """The base64-encoded image data."""
    mimeType: str
```
```python
class ImageContent(MCPModel):         # 2.0.0 (mcp_types._types)
    type: Literal["image"] = "image"
    data: str
    mime_type: str                     # <- ATENCIÓN: snake_case en 2.0.0
```

`mimeType` / `mime_type` is **compulsory**, but **the empty chain passes**: `mimeType=""` traveled back and forth without a complaint (`r_129_con_roots.json`, step `t_img_nomime`). **MEASURED.**

### 4.2 Answer to the question 6 of `analysis/00-mcp-componentes.md` §2

> *«Confirm in execution that the SDK Python accepts `ImageContent` with pure base64 and what does the customer do with it.»*

- **The SDK Python accepts pure base64**, back and forth by stdio with a PNG 1×1 valid.
- **The SDK Python also accepts the prefix `data:` without rechishing.** The antipatron
  `image-worker-mcp` **it doesn't stop the protocol or the SDK**: the chain `data:image/png;base64,…` arrives to the client intact in the field `data` of a `ImageContent` well formed, and whoever receives it as base64 will get garbage by decoding it. **Validation has to do FileX.**
- **What does the customer do with him:.** Here the “client” was a Python laboratory client that only discourages the model. What does a real client — if it decodes, if valid, if it happens as a native image block to the model— **it has not been measured and cannot be measured with this harness.**

### 4.3 What is a usable reference

Helpers `Image` of SDK itself do the right thing in the two branches (`mcp/server/fastmcp/utilities/types.py` in 1.29, `mcp/server/mcpserver/utilities/types.py` in 2.0.0):

```python
data = base64.b64encode(f.read()).decode()
return ImageContent(type="image", data=data, mimeType=self._mime_type)
```

**Pure base64, without prefix, in both.** The prefix of `image-worker-mcp` it is not induced by the SDK: it is a mistake of that project. **MEASURED** (read in the package installed).

### 4.4 This does NOT reopen the product decision

`bench/mcp-refs-multimedia.md` §9.3 myself **0,93 tokens by byte** and placed the threshold of profitability in **1-2 KB**. Nothing measured here touches that number: it just says **what allows the SDK**, not what FileX should do. **FileX tool signature doesn't change and there is no exception for size for images.** The only thing this report adds to the design is a **defensive rule**:

> If FileX ever came to issue a `ImageContent`, must validate himself that `data` is canonical base64 — no prefix `data:`, without line steps, with the right padding—because **SDK does not check and the client will receive what is sent to him.**

---

## 5. Restrictions on version that inherits FileX

| Capability | Minimum version | Evidence |
|---|---|---|
| `session.list_roots()` functional | `1.8.1` | §2.1 **MEASURED** |
| Capability `roots` of the client **reliable** (`check_client_capability` he's not lying) | **`1.9.4`** | §1.2, §1.3 **MEASURED** |
| `progress_callback` in `call_tool` (client) | **`1.9.0`** | §1.2 **MEASURED** |
| Protocol `2025-11-25` | `1.24.0` | §1.2 **MEASURED** |
| Tasks SEP-1686 | `1.23.0` … **`1.29.0` (last)** | §1.2, §3.1 **MEASURED** |
| Protocol `2026-07-28` | **`2.0.0`** | §1.1 **MEASURED** |
| Roots on the protocol `2026-07-28` | **`2.0.0` + `MCPServer` + `Resolve(ListRoots)`** | §2.4 **MEASURED** |
| Not to die before a client `2.0.0` | **`>=1.29.0`** (tested); `1.8.1` **dies** | §1.4 **MEASURED** |

### 5.1 Contrast with the incompatibility already measured

The starting point was: **`mcp~=1.8.0` and `mcp>=2.0.0` do not coexist in a venv** — negotiate 2024-11-05 compared with 2025-11-25, and that's why the project has three separate environments.

Measuring it here **it doesn't contradict him, it aggravates him and moves him**:

1. **The figure was another.** `mcp 2.0.0` no negotiable 2025-11-25 but it's not a problem **2026-07-28**. There are **three** you were protocol at stake, not two: 2024-11-05, 2025-11-25 and 2026-07-28. **MEASURED.**
2. **The real problem is not the venv, it is the direction of incompatibility.** A server on
   `mcp 2.0.0` talk to customers 1.8.1 and 1.29.0 no problem (§1.4). A server on `mcp 1.8.x`
   **she dies** to a customer 2.0.0, with process down, not with a protocol error.
   **Compatibility is asymmetric and favors the new branch.**
3. **FileX doesn't need to live with both of us.** Separate venvs exist because `docling-mcp` and
   `markitdown-mcp` are **third party servers** that FileX consumes; the server **of FileX** is a different process with its own environment `mcp>=2.0.0` for FileX does not force the sidecars: each one in his venv, speaking by stdio, is exactly the isolation that already exists.

### 5.2 Recommended restriction

```
mcp>=2.0.0
```

**Reasons, all measures:**

- is the only branch that negotiates the three eras of the protocol according to the client (§1.4);
- is the only one that the roots work on 2026-07-28 (§2.4);
- not losing Tasks is nothing, because **Tasks is no longer in the specification** (§3.2) and FileX has to build his `job_id` own anyway (§3.6);
- fix `<2` would mean writing the server against `session.list_roots()` and `FastMCP`, and
  **rewrite the root layer and the whole progress layer** when you touch migrate (§2.4, §3.4).

**The three prices of that choice, to hold:**

1. `mimeType` becomes `mime_type`, `isError` to `is_error`, `inputSchema` to `input_schema`. Mechanical but total migration. **MEASURED.**
2. `ctx.meta` no, no `progressToken`: you have to use `session.report_progress()`, and **the old pattern fails in silence** (§3.4).
3. The body of a tool that asks for roots runs **twice** by call (§2.4). You have to write them down to that line.

**PENDING:** measure `mcp 2.0.0` with real customers before fixing the dependency §1.4 are Python laboratory customers; if Claude Desktop or Claude Code still sound only with classic handshake, a server 2.0.0 he'll talk to you in 2025-11-25 (measured that he knows how to do it) and the roots will go along the classic path — but that's what to see, not suppose it.

---

## 6. Code and data index

Everything in `bench/salidas-sdk-mcp/`. Each script is autonomous and runs with the corresponding venv python.

### 6.1 Test banks

| File | Description |
|---|---|
| `srv_1x.py` | minimum branch 1.x: `t_ping`, `t_roots`, `t_roots_cap`, `t_roots_interseca`, `t_slow`, `t_img`, `t_eventos`. Includes registration **manually** of the handler `roots/list_changed` |
| `cli_1x.py` | client branch 1.x. `--roots` / without `--roots`, `--roots-2` to provoke `list_changed`, `--slow` and `--slow-timeout` for long operation |
| `srv_2x.py` | the same server by `mcp 2.0.0` (handlers by builder, `mime_type`, `report_progress`) |
| `cli_2x.py` | client 2.x. `--modo auto|legacy|2026-07-28` |
| `srv_2x_resolve.py` | server 2.x with `MCPServer` + `Resolve(ListRoots)` — **the only path of roots that works on 2026-07-28** |
| `cli_2x_resolve.py` | exercise the previous in the two eras. `FILEX_SIN_ROOTS_CLIENTE=1` for case without support |
| `srv_tasks_129.py` / `cli_tasks_129.py` | SEP-1686 complete: `run_task`, probe, `tasks/result`, `tasks/cancel`, `tasks/list` |
| `prueba_progreso.py` | phases A (long timeout) and B (short timeout) on the same work, with progress |
| `prueba_imagecontent.py` | 9 cases `data` × construction + round-trip JSON. Runs in any of the 3 branches |
| `interop.py` | a cell of the client-venv × server-venv matrix |
| `sondear_wheels.py` | accompanies in which version each capacity appears **without installation**: `pip download --no-deps` + reading `.whl` as ZIP |

### 6.2 Raw data

| File | Contents |
|---|---|
| `r_129_con_roots.json` / `r_129_sin_roots.json` | roots 1.29.0, with and without customer support |
| `r_181_sin_roots.json` | roots 1.8.1 — the false positive `check_client_capability` |
| `r_129_slow.json` | work 60 s: progress with long timeout and short timeout |
| `r_181_slow.json` | the `TypeError` of `progress_callback` in 1.8.1 |
| `r_200_con_roots.json` | 2.0.0 modern: `NoBackChannelError` and `list_changed` that doesn't come |
| `r_200_legacy.json` | 2.0.0 with `mode="legacy"`: roots working on 2025-11-25 |
| `r_2x_resolve.json` | `Resolve(ListRoots)` in the two eras |
| `r_2x_resolve_sin_roots.json` | the `-32021` that aborts the entire call |
| `r_progreso_2x_auto.json` | progress 2.0.0 on 2026-07-28, phases A and B |
| `r_tasks_129.json` | SEP-1686 complete, with the literal withdrawal notice |
| `r_imagecontent_.venv-mcp-sdk-{18,1x,2x}.json` | the 9 cases `data` in the three branches |
| `interop_cli*_srv*.json` | the 9 cells of the matrix §1.4 |
| `stderr_*.txt` | `stderr` of each server: is where the traces of `roots/list_changed`, the `MCPDeprecationWarning` and the fall of the server 1.8.1 |
| `pip_{18,1x,2x}.log` | installation of the three venvs |

---

## 7. What's left of the

1. **Real customers.** The entire report is Python against Python. What protocol Claude Desktop / Claude Code / IDEs negotiate with a server `mcp 2.0.0`, what roots they declare and if they emit
   `list_changed` — without measuring. It is the first thing to check before fixing the unit.
2. **The pattern of conditional roots in `MCPServer`.** Measured that `Resolve(ListRoots)` as a hard dependency **it's no use** for R13 (abort instead of degrading). The alternative has not been exercised.
3. **If the extension SEP-2133 of tasks arrives**, and when §3.6 from “constructing it whole” to “build it with a migrable transport”».
4. **`pollInterval` and cost in probe tokens.** Each `job_status` it's a call from the model;
   500 ms (what the SDK suggests) would be ruinous for a conversion of minutes.
5. **Real Cost of Porting to API 2.0.0** (`mime_type`, `is_error`, `input_schema`,
   `report_progress`, handlers per builder). Here only one server was provided 7 trivial tools.
6. **What makes a real customer with a `ImageContent` whose `data` take the prefix `data:`** — if he decodes it as a garbage, if he detects it, if he tolerates it.
