# Five open questions from the MCP evaluation

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/mcp-cabos-sueltos.md)

**Date:** 21 August 2026. Machine: Windows 10 Home 19045, 12 cores, Python 3.11.9, Node v22.23.2, WSL2 (Ubuntu, Python 3.14.4). **Without GPU.**

This report closes the five corporals `RESULTADOS-MCP.md` §13 and their three reports left open. Code and raw data: **`bench/salidas-mcp-cabos/`**.

> **Convention on the draft.** Each statement is marked **MEASURED** (there's a literal output in `bench/salidas-mcp-cabos/*.json`, `*.jsonl`, `*.log` or `*.txt` backing it) or
> **PENDING** (where the result contradicts a project document, the document is said and noted.

> **`.mcp.json`.** It made a copy in `bench/salidas-mcp-cabos/mcp.json.bak` before touching it, a test server was added **project only**, and it was restored after it was finished. `git status` the clean dam. **`~/.claude.json` it was not touched at any time.**

---

## 0. Executive summary

| Cape Verde | Verdict | What changes the most |
|---|---|---|
| **1 — `mcp 2.0.0` against real customers** | **Survive, and with soot** | Claude Code negotiates **2025-11-25, no 2026-07-28**. All machinery of the `NoBackChannelError` / `InputRequiredResult` **he doesn't get to work out today**. But **the annotations do not reach the model**: just cross `description` and `inputSchema` |
| **2 — The Probation Pattern of roots** | **CLOSED. Written and proven in the 4 cases** | The solution decides if you ask: return the marker `ListRoots()` shoot the `-32021`; return a `ListRootsResult` hand-built. **Never abort** |
| **3 — Suite `image-worker-mcp`** | **CLOSED. 117 tests, 6 files, 6,43 s, 0 failures** | Yours 2 HEIC tests **yes, they verify the output** (`sharp().metadata()`), that is just what is missing `ffmpeg-mcp-lite`. But **the anti-pattern of covert content is in a test** |
| **4 — The deadlock in the others 23** | **CLOSED, AND WORRIED TO BE THOUGHT** | 6 of 6 representatives hang with the pre-existing output **`-y` it's not enough**: as measured A/B, `stdin` inherited hang **2 of 5** with all the correct flags; with `stdin=DEVNULL`, **0 of 5** |
| **5 — The actual TOCTOU window** | **CLOSED. R8 CONFIRMADA, with the corrected mechanism** | The window is **the 99,6 % of conversion** (9.758 ms 9.794 ms). The vector that works **is not to replace the file** —they deny it Windows and POSIX by different channels—but they deny it **write on site**, that works in the two. Copying costs **0,12 %** of conversion... except in `inspect`, where it costs **1,32×** |

---

## 1. Cape Verde 1 — `mcp 2.0.0` against real customers

`bench/sdk-mcp-capacidades.md` recommended `mcp>=2.0.0` and its §1.4 he says the whole report is Python against Python **Claude Code 2.1.238**, a client written in TypeScript about Node's official SDK.

**Amount.** Minimum MCP server on `mcp 2.0.0` (`cabo1_srv_2x.py`, venv `.venv-mcp-sdk-2x`) with five tools, a resource and a prompt `cabo1_srv_log.jsonl` all you can know about the client `.mcp.json` **of the project** and exercised with
`claude -p … --mcp-config <fichero del proyecto> --strict-mcp-config`.

### 1.1 The server survives, and the protocol that is negotiated is NOT the modern

**MEASURED** (`cabo1_srv_log.jsonl`, event `llamada:filex_radiografia`):

```json
{"protocolo_negociado": "2025-11-25",
 "client_capabilities": {"elicitation": {}, "roots": {"list_changed": true}},
 "client_params": {"protocol_version": "2025-11-25",
                   "client_info": {"name": "claude-code", "title": "Claude Code",
                                   "version": "2.1.238",
                                   "description": "Anthropic's agentic coding tool",
                                   "website_url": "https://claude.com/claude-code"}},
 "request_meta": "{'progress_token': 4, 'claudecode/toolUseId': 'toolu_01GYYmsL3KyDz8r8RgVn8fn8'}",
 "sdk_mcp": "2.0.0"}
```

Five readings, all of the media:

1. **A server on `mcp 2.0.0` speaks without friction with the real client.** Zero errors, zero precation notices in exchange, tools respond. **Recommendation `bench/sdk-mcp-capacidades.md` §2.6 hold the fire test.**
2. **Negotiation `2025-11-25`, the classic era.** Claude Code 2.1.238 go **one was behind** of the `LATEST_PROTOCOL_VERSION` Python's SDK. This is the most important thing in the end, and see §1.5.
3. **The client declares `roots` with `listChanged: true` and `elicitation: {}`.** No
   `sampling`. The capacity of which it depends R13 **it's there**.
4. **Send a root, and it's the project directory**: `file:///D:/Work/research/FileX` (`llamada:filex_roots_efectivos`). Intersection with the server's unchanging list (`D:\Work\research\FileX\corpus`) returned `INTERSECADO → ["D:\\Work\\research\\FileX\\corpus"]`:
   the client is **wider** that the server, so win the server. **R13 working against a real client.**
5. **Manda `progress_token` in every call**, more an extension of its own
   `claudecode/toolUseId`. The progress channel is available without asking for it.

### 1.2 What is lost in the way: **the annotations do not reach the model**

It is the find of the corporal. Claude Code himself was asked what he saw in his catalogue (`cabo1_claude_run2.json`, verbatim response saved). **MEASURED:**

| What the server declares | Get to the model? |
|---|---|
| `description` | **Yes**, verbatim |
| `inputSchema` (`parameters`) | **Yes**, verbatim |
| `annotations.readOnlyHint` / `destructiveHint` / `idempotentHint` / `openWorldHint` | **No** |
| `annotations.title` and the `title` tool | **No** |
| `_meta` (`{"filex/marca": "cabo1", …}`) | **No** |
| `outputSchema` | **No** |
| `icons` | **No** |

Clean test is `filex_destructiva`, declared `destructiveHint=true, openWorldHint=true`.
The model knew it was destructive **only because the author wrote it within the description**. Words of the client:

> «The case of `filex_destructiva` it shows it without ambiguity. [...] If that phrase was not in the description, for me it would be indistinguishable from a single reading tool. **The annotations of the protocol do not cross to the model; it only crosses the description.**»

**And they don't change the permission either.** With default permission mode, `filex_radiografia` —marked `readOnlyHint=true, destructiveHint=false, idempotentHint=true, openWorldHint=false`— was **denied equal** (`cabo1_permisos.json`):

```json
"permission_denials": [{"tool_name": "mcp__filex-cabo1__filex_radiografia", "tool_input": {}}]
```

> **What changes in rules.** `RESULTADOS-MCP.md` §9.1 maintains “anotar” `readOnlyHint` /
> `destructiveHint`» as a confirmed rule, with the argument that **0 of 3** multimedia servers score and score would be “a real differential advantage». **That's what we need to kill:
> measured against the most likely actual customer, annoting does not produce any observable difference — nor in what the model sees, nor in the permission.** The rule is still worth (it is cheap, it is correct according to the specification, and other customers can use it), but **it can't be the place where a security warning lives**. What the model reads is the `description`; which prevents a forbidden operation is the core (R10).

### 1.3 `ImageContent` yes it is a different channel — and it costs by pixel, not by byte

**MEASURED.** `filex_imagen` returns a `ImageContent` native. Two observations:

- With a PNG **1×1**, the model received a vision API error marker (`invalid_request_error: Could not process image`) — **no** a base chain64. The block was ruined **as image**, and failed to be too small.
- With `corpus/imagen/tipico.png` (**42.855 B, 1920×1080**), model **saw the image**:
  described the blue degraded→yellow and text «FileX test» (`cabo1_claude_run3.json`).

**Cost, measured in A/B with the same prompt** (`cabo1_ab_imagen.json` /
`cabo1_ab_texto.json`, `usage.cache_creation_input_tokens`):

| Call | `cache_creation_input_tokens` |
|---|---:|
| `filex_imagen(tipico.png)` | **12.016** |
| `filex_estructurada` (text 58 B) | **9.202** |
| **difference attributable to `ImageContent`** | **≈ 2.814 tokens** |

Prediction for the cost model per pixel `w×h/750` gives **2.765** for 1920×1080. Coincide.

> **This kills a living figure of `RESULTADOS-MCP.md` §2 (question 6).** The **0,93 tokens by byte** there measured are the cost of **base64 inside text** — the pattern of *covert content* of §3. For the **`ImageContent` native through a real customer** the cost does not depend on the bytes but on the pixels:
>
> | Via | `tipico.png` (42.855 B, 1920×1080) |
> |---|---:|
> | base64 inside `TextContent` (0,93 tok/B) | ~39.855 tok |
> | **`ImageContent` native (measure)** | **~2.814 tok** |
> | asa (rut + metadata) | **32-72 tok** |
>
> **The conclusion does not change, it is reinforced in the right place.** The `ImageContent` native ×14 cheaper than the covert antipattern, and yet **×39 to ×88 more expensive than returning the route**. There is still no threshold that justifies returning the image. And it remains true that the operating criterion should be **response tokens**: it's the only thing that captures the two tracks.

### 1.4 `structuredContent` don't buy anything from the model side

**MEASURED.** `filex_estructurada` declares `structured_output=True` and a `outputSchema` what came to the model was a line of text:

```json
{"formato":"png","ancho":1,"alto":1,"ruta":"D:/tmp/x.png"}
```

Indistinguishable from a `TextContent` with the same JSON hand-series, and without the
`outputSchema` to the. **Confirms on another way the " uncomfortable data" `RESULTADOS-MCP.md` §4:** `outputSchema` present does not mean useful output contract; here does not even arrive.

### 1.5 The two operational consequences of the protocol `2025-11-25`

**MEASURED, and disable — for now — the main risk of `mcp 2.0.0`:**

1. **`session.list_roots()` works** against Claude Code, because in `2025-11-25` there's a channel back `NoBackChannelError` of `sdk-mcp-capacidades.md` §2.3 it's real, but **today you don't shoot with this client**.
2. **`Resolve(ListRoots)` use the classic track** (request server→half-call client), no `InputRequiredResult`. That is: **the body of the tool is NOT executed twice** with this client `sdk-mcp-capacidades.md` §2.4 remains necessary — the client will be updated — but **it's not urgent**.

> **The recommendation is strengthened, not weakened:** build on `mcp>=2.0.0` it's the right thing **precisely because** FileX is written once and works in the three eras. What needs to be removed from the plan is the urgency: the code
> `Resolve(ListRoots)` you have to write it, but the way that you exercise today is the classic.

### 1.6 An operating detail that FileX will suffer when distributing

**MEASURED** (`cabo1_claude_mcp_list.txt`). Adding the server to `.mcp.json`, `claude mcp list` responded:

```
filex-cabo1: … - ⏸ Pending approval (run `claude` to approve)
```

**Any change in the `.mcp.json` the project puts the server back in “approval dependent»**, and the approval is interactive. For FileX means that a `filex init` that writes the `.mcp.json` **does not leave the connected server**: a human step is needed. It should be said in the installation documentation instead of the user discovering it.

*(In the same execution, the two pre-existing servers —`markitdown` and `docling`— failed the health-check with `connection timed out after 30000ms`. They were checked by hand and started; timeout 30 s of the verifier is short for them. It does not affect this end.)*

### 1.7 What this end did not close — **two of them, closed the 22/08 in `bench/mcp-cabos-2.md`**

> **`resources` / `prompts` («zero readings, not asked for»: CLOSED, and the nuance matters.** The **client** the lists —`resources/list` and `prompts/list`, n=1 each, right after `tools/list`—; it wasn't that I didn't ask, it was that the model had not been asked to use them. **But the MODEL doesn't see them**: responds "NONE». **Declaring them is cost without return** (§3 of that report).
>
> **`notifications/roots/list_changed`: capacity.** Claude Code 2.1.238 declares `roots.listChanged: true` in its `initialize`, so FileX can **cachear the roots per session and invalidate with notification**. *Watch a real emission* still pending (§2 of that report).

- **PENDING:** if Claude Code issues `notifications/roots/list_changed`. There's no way to change the roots in the middle of a headless session.
- **PENDING:** if Claude Code exposes resources (`resources/list`) and prompts (`prompts/list`) the server declares and recorded **zero** readings, but he was not asked to use them either.
- **Observation with reservation:** in this version the MCP tools came to the model
  **deferred** (only the name; description and scheme to an explicit search). If that is the general behavior, the " catalog cost" of `RESULTADOS-MCP.md` §4 **not paid in advance** in this client. It is a one-session observation and depends on the configuration; **marked PENDING** of a dedicated measurement.

---

## 2. Cape Verde 2 — The Probation Pattern of roots

`bench/sdk-mcp-capacidades.md` §2.6 left **PENDING** the exact pattern: `Resolve(ListRoots)` as a hard dependency **abort the entire call** with `-32021` if the customer does not declare roots, it is the opposite of what it demands **R13**.

### 2.1 Where's the lever

Read in `mcp/server/mcpserver/resolve.py:568-575` SDK installed:

```python
if _is_marker(result):            # ListRoots() / Elicit() / Sample()
    outcome = await _fulfil(result, wire_key, res)   # <- aquí, y SOLO aquí, corre
else:                                                #    _require_capability -> -32021
    outcome = _accepted(result)   # <- un valor plano se acepta sin comprobar nada
```

**The solution decides if you ask.** And the solution can receive `Context`. That's the missing pattern, and they're **eight lines** (`cabo2_roots.py`):

```python
def roots_o_nada(ctx: Context) -> ListRoots | ListRootsResult:
    """Pide los roots SOLO si el cliente declaro la capacidad; si no, devuelve vacio."""
    caps = getattr(ctx, "client_capabilities", None)
    if caps is not None and getattr(caps, "roots", None) is not None:
        return ListRoots()              # marcador -> el framework lo cumple por el transporte
    return ListRootsResult(roots=[])    # valor plano -> ni marcador, ni -32021, ni aborto

RootsOpcionales = Annotated[ListRootsResult, Resolve(roots_o_nada)]
```

The tool consumes it just as the hard version:

```python
@server.tool()
def convert(roots: RootsOpcionales, ctx: Context) -> str:
    raices = raices_efectivas(RAICES_INMUTABLES, roots)   # interseca, o degrada
```

### 2.2 Demonstrated in the four cases

`cabo2_srv.py` exposes three identical tools except in how they ask for the roots, and `cabo2_cli.py` exercises in the two eras × (client with roots / without roots). **MEASURED** (`cabo2_resultados.json`):

| Protocol | Client declares roots | `t_dura` (hard dependence) | `t_condicional` (the new pattern) | `t_cuerpo` (`session.list_roots()`) | `t_ping_final` |
|---|---|---|---|---|---|
| **2026-07-28** | **yes** | ✔ INTERSECADO (343 ms) | ✔ INTERSECADO (7 ms) | ✘ `NoBackChannelError` | ✔ pong |
| **2026-07-28** | **no** | ✘ **`MCPError(-32021)` — abort** (2 ms) | ✔ **DEGRADED** (8 ms) | ✔ DEGRADED (3 ms) | ✔ pong |
| **2025-11-25** | **yes** | ✔ INTERSECADO (11 ms) | ✔ INTERSECADO (4 ms) | ✔ INTERSECADO (4 ms) | ✔ pong |
| **2025-11-25** | **no** | ✘ **`MCPError(-32021)` — abort** (3 ms) | ✔ **DEGRADED** (5 ms) | ✔ DEGRADED (2 ms) | ✔ pong |

The literal error of the way lasts, in the two eras:

```
MCPError(-32021, "Client did not declare the roots capability required by resolver
                  '__main__:pedir_roots_duro'", {'requiredCapabilities': {'roots': {}}})
```

And the intersection, identical in the four configurations:

```
servidor : ["…\salidas-mcp-cabos\raiz_srv"]
cliente  : ["file:///…/raiz_srv/sub", "file:///…/raiz_fuera"]
efectiva : ["…\salidas-mcp-cabos\raiz_srv\sub"]      <- raiz_fuera descartada
```

No customer roots: `efectiva == ["…\raiz_srv"]`, the unchanging list of the server **intact**.
That's it R13 verbatim.

**And it works against the real client**, not just Python's: §1.1, step
`llamada:filex_roots_efectivos`, with Claude Code sending its project root.

### 2.3 Three things to know when you're carrying it

**MEASURED, everything in `cabo2_resultados.json` and the `cabo2_stderr_*.txt`:**

1. **`t_cuerpo` confirms §2.3 of `sdk-mcp-capacidades.md`**: in 2026-07-28,
   `ctx.session.list_roots()` dies with `NoBackChannelError` even with the client declaring roots. **It is no alternative to solving in the modern era.** In 2025-11-25 it works.
2. **The session survives always.** `t_ping_final` responded `pong` in the four configurations, including the two in which `t_dura` he aborted `-32021` kills the call, not the process — unlike the `ValidationError` of `mcp 1.8.x` to a customer 2.0.0.
3. **The solution runs once for a tool that asks, not one per session.** In 2025-11-25 with roots, the client responded **3 times** to `roots/list` for 3 calls; 2026-07-28, **2 times** for the 2 calls that came to ask. If FileX asks for roots in
   `convert`, `inspect` and `batch`, every call pays your journey back and forth. **Catch them per session, invalidating `list_changed`, is the server's own work.**

### 2.4 A design detail: customer with roots but empty list

Implementation deals **«the customer declares the capacity but sends zero roots»** as
`DEGRADADO`, not as “empty intersection → is a decision, not a measurement: the alternative (to give up everything) would turn a misconfigured client into a useless server. It is explicit in `cabo2_roots.py::raices_efectivas` so that it can be revised.

> **Verdict: R13 from IMPLEMENTABLE to IMPLEMENTATION.** The "PENDING"
> `bench/sdk-mcp-capacidades.md` §2.6 and the `RESULTADOS-MCP.md` §10 (row R13) the reference code is closed `bench/salidas-mcp-cabos/cabo2_roots.py`, 120 lines with comments.

---

## 3. Cape Verde 3 — The suite `image-worker-mcp`

`bench/mcp-refs-multimedia.md` §8.1 left her unexecuted by the `npm install`.

### 3.1 What it took to get her started

**MEASURED** (`iwm_npm_install.log`):

- `npm install` **input failure**: `@rushstack/eslint-config@3.7.0` requests
  `eslint ^6 || ^7 || ^8` and the fixed project `eslint 9.25.1`. `ERESOLVE`. The repo is published
  with `pnpm-lock.yaml`, and npm doesn't forgive what pnpm does.
- With `--legacy-peer-deps`: **702 packages, 2 minutes, 177,3 MB 22.880 files.** Inside
  `repos/`, that's in `.gitignore`.

### 3.2 The suite

**MEASURED** (`iwm_vitest.log`): **117 tests 6 files, 6,43 s, `6 passed / 117 passed`, zero judgements.**

| File | Tests | What test |
|---|---:|---|
| `tests/services/gcloud.test.ts` | 27 | uploaded to Google Cloud Storage, **all with mocks** |
| `tests/services/cloudflare.test.ts` | 24 | up to R2, **all with mocks** |
| `tests/services/s3.test.ts` | 24 | up to S3, **all with mocks** |
| `tests/utils.test.ts` | 18 | pure validators, **without mocks** |
| `tests/tools/sharp.test.ts` | **13** | the conversion of truth — **here are the 2 of HEIC** |
| `tests/tools/upload.test.ts` | 11 | orchestration, **8 `vi.mock`** |

> **The first data is cast, and it's interesting:** **75 of 117 tests (64 %) test the three clouds**, that `RESULTADOS-MCP.md` §2 already identified as "uploadbackends, not conversion logic». **Only 13 tests test the conversion of images**, that is the only thing FileX cares about this repo `Test Files 6 passed` green says much less than it seems.

### 3.3 The two HEIC tests: the best lane assertion criterion

The fixture is `tests/assets/image1.heic`, **2.994.394 B**, a binary committed in the repo.
The two tests **deactivate the mocks** (`vi.doUnmock('sharp')`, `vi.doUnmock('libheif-js')`,
`vi.resetModules()`) and decoding the HEIC for real: **1.977 ms** and **1.461 ms**.

And check the output **opening it** (`tests/tools/sharp.test.ts:369-380`):

```ts
const writtenBuffer = nodeFs.readFileSync(outputJpegPath);
const metadata = await sharpActual(writtenBuffer).metadata();
expect(metadata.format).toBe('jpeg');
expect(metadata.width).toBe(60);
expect(metadata.height).toBe(40);
```

And the second one does the same thing **decoding the basis64 of the response**:

```ts
const outputBuffer = Buffer.from(base64Data, 'base64');
const metadata = await sharpActual(outputBuffer).metadata();
expect(metadata.format).toBe('png');
```

> **This is exactly the criterion that `bench/mcp-refs-multimedia.md` §8.1 and to
> `ffmpeg-mcp-lite` I'm missing.** There `test_convert.py:20-23` it is shaped with
> `"Converted successfully" in result` and `output_path.exists()`, and **a file 0 bytes would pass**. Here it does not happen: the test opens the written file and affirms actual format and geometry.

### 3.4 The contrast with the `ffmpeg-mcp-lite/tests/`, which is the candidate

**MEASURED** (against the `mcp-refs-multimedia.md` §8.1):

| | `ffmpeg-mcp-lite` | `image-worker-mcp` |
|---|---|---|
| Tests | 32 (**29 pass, 3 flaws**) | **117 (117 pass)** |
| Duration | **53,19 s** | **6,43 s** |
| Test files | **synthetic with `lavfi`**, zero binary in the repo | **a HEIC 2,99 MB committed** |
| Typical assertion | `exists()` + success subchain | **opens the output and affirms format and geometry** |
| Isolation | real process of FFmpeg | `vi.mock` of `fs` and `sharp`, **hand-off** in the 2 integration |
| `skip` environment | **yes** (`pytest.skip` if you're missing FFmpeg) | **no** |

> **Verdict for FileX Suite: There is no winner, you have to take a shaft from each.**
>
> - **De `ffmpeg-mcp-lite`, STRUCTURE:** synthetic fixtures (`conftest.py:17-61`), `skip` environment (`:37-38`), a `test_*.py` by tool **Copy verbatim** of `mcp-refs-multimedia.md` §8.
> - **De `image-worker-mcp`, the CRITERIO OF ASERTION:** every test ends by opening the output and affirming its real properties. It keeps the “correct the assertion criterion”, and
>   **now there is a concrete copy to copy** (`sharp.test.ts:369-380`), not just the idea.
> - **And his speed comes from mocking.** 117 tests 6,4 compared with 32 in 53,2 it's mostly that 104 of the 117 they don't play disks or codecs —**the vast majority of fast and isolated, a few of slow integration with real files**— is the right way, and it's the only one of the two suites that has it.

### 3.5 Three things the suite gave up the code, and they didn't come out of the reading

**MEASURED:**

1. **The covert antipattern is PROTECTED BY TESTS.** The two HEIC tests claim `resultContent.image.startsWith('data:image/jpeg;base64,')`. That is to say, return the entire image within the text **it's not a carelessness, it's contracted behavior**, and anyone who takes it breaks the suite `RESULTADOS-MCP.md` §3: the pattern is published, alive and defended.
2. **Shape Matiz on §3 of `RESULTADOS-MCP.md`:** base64 does not travel raw, travels with prefix **`data:image/…;base64,`**. A written detection rule on "base64" catches it the same (the detector) `_base64_dentro_del_texto()` of the harness seeks to streaks ≥512), but it is appropriate to know the exact form.
3. **Test verification is from the response and the buffer, not from the writing path.**
   `fs.writeFileSync` is mocked; the test captures the buffer, **he writes it himself** and then read it. A bug in how the tool writes on disk **I wouldn't catch him**. For FileX, whose doctrine is that the output on disk is the product, the assertion has to run on
   **the file that wrote the code under test**, not about a bufer rewritten by the test.

---

## 4. Cape Verde 4 — The deadlock in the others 23 — **FLAST CLOSED 22/08/2026**

> **The 20 that were “covered by the classification, not by execution” were executed** (`bench/mcp-cabos-2.md` §1): **26 of 26 hang up, zero exceptions.** From the first pass, 18 they hung directly and 3 responded <105 ms with the garbage output **intact** — failures *early* for harness inputs, no code defenses: two for a source without audio track and one for `target_format="mkv"`, that FFmpeg does not know (the valid name is `matroska`). Corrected the cause, **the three hang**. **And the nuance that delimits the masking: `_run_ffmpeg_with_fallback` convert the deadlock into SOLO error when FFmpeg fails before reaching the muxer.**

`bench/mcp-refs-multimedia.md` §4.1 reproduced the end-to-end block **a** of the 27 tools and left the other 23 in **PENDING**.

### 4.1 Method: grouping and testing a representative — and why it is legitimate

**He snarled and tested by groups, not one by one.** Justification has two legs, and the first one is exhaustive:

**((a) Classification of 27 is exhaustive and automatic, not samplel.**
`cabo4_clasificar.py` it's a tour of the **AST** of `server.py` (no `grep`), locates the 27
`@mcp.tool()`, and for each one counts the achievable invocations **following also the module helpers you call**. Result (`cabo4_clasificacion.json`), that **reproduces exactly** the manual count `mcp-refs-multimedia.md` §4.1:

| Group | n | Mechanism | `overwrite_output()` | `-y` | `stdin=` |
|---|---:|---|---:|---:|---:|
| **G1** — via `_run_ffmpeg_with_fallback` (`server.py:332-348`) | **9** | ffmpeg-python, 2 `.run()` by call | **0** | 0 | **0** |
| **G2** — FFmpeg-python in the body | **15** | 1 to 6 `.run()` according to the tool | **0** | 0 | **0** |
| **G3** — mixed (`concatenate_videos`, `add_b_roll`) | **2** | ffmpeg-python **and** `subprocess` | **0** | **7** | **0** |
| **G4** — don't play FFmpeg (`health_check`) | **1** | — | — | — | — |

**Zero `overwrite_output()` in the entire file `stdin=` in the entire file.** The 27 are covered by the classification; what is shown is only the *run*.

**((b) The shooting condition is a state property of the disk, not the tool.** All the invocations of G1, G2 and the FFmpeg-python branch of G3 build the process the same: without
`overwrite_output()` and without fixing `stdin`. The only thing that makes the difference is *what* FFmpeg execute.
That's why one representative can be tested by group **under the two conditions** —pre-existing output and new output—to isolate the variable.

**Defensive design of harness** (`cabo4_deadlock.py`, rule 4 of the order: JSON-RPC raw by stdio without SDK; reader `stdout` in thread **daemon** with tail; **hard timeout by call**;
`taskkill /F /T /PID` on the **tree** to beat; **a new session on a case-by-case basis**; and inventory `ffmpeg.exe` before and after each case to detect orphans.

### 4.2 Result: 6 of 6 hang up, and the controls respond in less than 700 ms

**MEASURED** (`cabo4_resultados.json`, timeout 40 s):

| Case | Group | Pre-existing output | Verdict | ms |
|---|---|---|---|---:|
| `health_check` | G4 | — | RESPONDS | 11,6 |
| `set_video_resolution` | G1 | **yes** | **DEADLOCK** | >40.000 |
| `set_video_codec` | G1 | **yes** | **DEADLOCK** | >40.000 |
| `set_video_resolution` | G1 | no | RESPONDS | **694,9** |
| `convert_video_properties` | G2 | **yes** | **DEADLOCK** | >40.000 |
| `trim_video` | G2 | **yes** | **DEADLOCK** | >40.000 |
| `convert_video_properties` | G2 | no | RESPONDS | **553,6** |
| `concatenate_videos` (2 videos → branch `subprocess`) | G3 | **yes** | **DEADLOCK** | >40.000 |
| `concatenate_videos` (1 video → branch FFmpeg-python `:851`) | G3 | **yes** | **DEADLOCK** | >40.000 |

> **The mechanism is confirmed and its scope is: 24 tools that arrive at FFmpeg only by FFmpeg-python (9 of G1 + 15 of G2) the entire MCP session hangs as soon as the output route already exists.** The contrast is of three orders of magnitude: 554-695 ms if the output is new, infinite if there is.
>
> It reproduced end-to-end in **5 different tools** (`set_video_resolution`,
> `set_video_codec`, `convert_video_properties`, `trim_video`, `concatenate_videos`), more
> `convert_video_format` of the previous report: **6 of the 26 that play FFmpeg**. The 20 remaining covered by the exhaustive classification §4.1(to), **not for implementation**;
> that's still **PENDING** in a strict sense, and so it is marked.

About the “orphaned success”: in a case (`trim_video`) survived **a `ffmpeg.exe` orphan** to the
`taskkill /F /T` the harness detected it by the inventory and killed it apart. That is the same phenomenon of `RESULTADOS-MCP.md` §8.1 —the 13 minutes `ffmpeg-mcp-lite`— and **confirms that killing the server tree doesn't always reach the grandson.**

### 4.3 The finding that was not sought: **`-y` It's not enough**

`concatenate_videos` with 2 videos take the branch of `subprocess`, and **his 7 invocations pass
`-y`** (`server.py:891, :908, :961, :994, :1016` and the two of xfade). According to the theory of §4.1 never should be hanged (`cabo4_g3_repeticiones.json`):

```
1  DEADLOCK  (60,2 s)
2  RESPONDE  ( 2,8 s)   "Videos concatenated successfully to …"
3  DEADLOCK  (60,2 s)
```

**Intermittent, 2 of 3.** The hot diagnosis (`cabo4_g3_diagnostico.py`) photographed the process tree each 10 s 71 s. The hanging process is literally:

```
ffmpeg -i …/trivial.mp4 -vf scale=640:480 -r 24.0 -c:v libx264 -c:a aac -y
       C:\Users\krato\AppData\Local\Temp\tmp5t42s7nw\norm_0.mp4
```

**With `-y`, and on a newly created temporary route that did not exist.** The overwriting prompt cannot be the cause. A clip 5 s and 552 KB that normally takes **~330 ms** I was wearing a car **71 s** without ending.

Variables with three controls were isolated:

**Control 1 — a single invocation of FFmpeg, outside of MCP** (`cabo4_ffmpeg_control.json`, 5 repeats per case, always pre-existing output, `stdout`/`stderr` drained with threads and
`stdin` **kept open and mute**):

| Case | Hanging | Median |
|---|---:|---:|
| **without `-y`**, `stdin` = open pipe | **5/5** | — |
| with `-y`, `stdin` = open pipe | 0/5 | 191 ms |
| with `-y -nostdin`, `stdin` = pipe | 0/5 | 184 ms |
| without `-y`, `stdin=DEVNULL` | 0/5 | 42 ms (sale with *«Not overwriting - successing»*) |
| with `-y`, `stdin=DEVNULL` | 0/5 | 185 ms |

*(Methodological Note: The first version of this control used `p.wait()` without draining the pipes and hanging in 4 of 5 cases — the blockade was harness, not FFmpeg. The second used
`communicate()`, that **closes `stdin`** and he made FFmpeg read EOF and decide alone. Both are documented because they are the exact pitfall in which the one who measures this falls.)*

**Control 2 — the complete sequence of `concatenate_videos`, outside MCP** (`cabo4_secuencia.json`): the same 3 invocations with `-y`, 5 repetitions, `stdin` = pipe mute **or** `DEVNULL`. **0 of 10 sequences hung in the two modes.** A pipe that is not enough to reproduce it.

**Control 3 — the A/B decisive, INSIDE of a real MCP session** (`cabo4_srv_stdin.py` +
`cabo4_stdin_ab.json`). A minimum MCP server written for this, with two identical tools except in a process building line, running the same sequence with `-y` everywhere and new output routes:

| Tool | Difference | Hanging | Detail |
|---|---|---:|---|
| `conv_heredado` | `stdin` **don't touch** → inherits the JSON-RPC pipe | **2/5** | `norm_0` hung up on the 20,3 and the 27,7 s |
| `conv_devnull` | **`stdin=subprocess.DEVNULL`** | **0/5** | 5/5 passed |

> **MEASURED, and is the most transferable result of the corporal:**
>
> **`-y` it is necessary but not enough `stdin` inherited hangs FFmpeg processes that have all the correct flags and write about routes that do not exist.**
>
> And the variable that shoots it is narrower than it seemed: it is not a pipe, it is **the pipe that the MCP server is reading at once**. The controls 1 and 2 use mute pipes and never hang; control 3, with the live JSON-RPC pipe, hang 2 of 5. The child and the server reading loop compete for the same descriptor.
>
> **This converts the order note `RESULTADOS-MCP.md` §8.1 —«the order matters:
> `stdin=DEVNULL` first, the flags later”—in a measured causal result, and changes the status: it is not a style preference, it is the only one of the two defenses that closes the entire flaw.** A review that conforms to “Does it go `-y`?» it's good for a code that hangs the session 40 % of the times.
>
> **AND `-nostdin` it's not enough for itself either.** In control 1 inexpensive with `-y`, but it is another flag more than to remember to put at each point of invocation — which is just what
> `video-audio-mcp` proves it doesn't happen. **Only `stdin=DEVNULL` in the process builder you can not forget at a point of invocation, because there are no points of invocation:
> there's one.**

### 4.4 What changes in rules

- **`RESULTADOS-MCP.md` §8.1 (new rule) and §9.5 of `mcp-refs-multimedia.md`: CONFIRMADAS AND REFORZADAS.** The “verified reach” passes from 1 tool to 6, and classification of 27 passes from manual count to reproducible AST.
- **Add the reason:** `stdin=DEVNULL` is not “in addition to” the flags, it is **the** the flags are hygiene. The order of the rule is justified with an A/B.
- **`taskkill /F /T` on the server does not guarantee to kill the grandson.** A `ffmpeg.exe` survived.
  FileX needs to need **explicit inventory of processes that launch** (job object in Windows, process group in POSIX), not trust in the parent-child relationship.

---

## 5. Cape Verde 5 — The actual TOCTOU window of FileX

**R8** («copy the input to a *staging* private before moving to an external motor”) was justified as follows: the window between validating the route and that FFmpeg finishes reading it are **minutes**, and who reads is **other process that does not know the white list**. Here it is measured.

### 5.1 The window: it's the 99,6 % of conversion

**Method** (`cabo5_toctou.py`): while FFmpeg converts, a probe tries `os.replace()` on the entrance 5 ms. While the engine is open, in Windows the renowned fails;
the first success marks liberation. Nothing touches `corpus/`: everything is copied before a work directory.

**MEASURED** (`cabo5_toctou.json`):

| Case | Bytes | Total conversion | The engine **open it** to the | Input **immobilized** | % of conversion |
|---|---:|---:|---:|---:|---:|
| `trivial.png` → webp | 316 | 63,6 ms | 31,0 ms | **28,5 ms** | 44,8 % |
| `tipico.mp4` → remux (`-c copy`) | 16.246.490 | 342,7 ms | 38,5 ms | **283,2 ms** | 82,6 % |
| `tipico.mp4` → x264 CPU (`preset medium`) | 16.246.490 | **9.794,5 ms** | 25,3 ms | **9.758,1 ms** | **99,6 %** |
| `fuente_4k.mp4` → remux (`-c copy`) | 127.932.819 | 401,9 ms | 52,7 ms | **329,5 ms** | 82,0 % |
| `fuente_4k.mp4` → 720p x264 CPU | 127.932.819 | 1.893,4 ms | 23,3 ms | **1.862,8 ms** | 98,4 % |

> **The window is, in practice, the entire conversion.** The engine opens the entrance to the
> **23-53 ms** and don't let it go until it's over. **The order of magnitude that R8 of course it's measured.**
>
> And there's a **second window, previous and more dangerous than it seems**: the **23-53 ms** between the process starts and opens the file. There is no blockage in any system.

### 5.2 But the classic vector does NOT work — and the one that works does

That the entrance is open for a long time doesn't say anything on its own: you have to know **what** can make a third party during that time. Four vectors were tested to the 3 of a x264 transcoding `tipico.mp4` (`cabo5_envenenamiento.py`), and the same four in
**Linux/WSL2** with a streaming reader (`cabo5_linux.py`).

**MEASURED. Windows** (`cabo5_envenenamiento.json`; clean reference conversion:
8.136 ms, 15.450.077 B, `sha 00084f42c41d40d2`):

| Vector | Allowed? | System Error | Changed the output? |
|---|---|---|---|
| (to) `os.replace(entrada, otro)` | **NO** | `PermissionError 5: Acceso denegado` | identical |
| (b) `os.remove(entrada)` | **NO** | `PermissionError 32: … utilizado por otro proceso` | identical |
| (c) **writing in SITE** (`r+b`, 64 KB from zero to zero 60 %) | **YES** | — | **`sha 5db86bacf3802092`, 15.502.924 B — Argument** |
| ((d) Rename the **directory father** | **NO** | `PermissionError 5: Acceso denegado` | identical |

**MEASURED. Linux / WSL2** (`cabo5_linux.json`, file for 8 MiB, reader who opens, reads half, sleeps 3 and finish reading):

| Vector | Allowed? | What read the engine |
|---|---|---|
| (to) `os.replace` | **YES** | `sha b16bd32b101132fd` — **the ORIGINAL** |
| (b) `os.remove` | **YES** | `sha b16bd32b101132fd` — **the ORIGINAL** |
| (c) **writing in SITE** | **YES** | **`sha 1e73901850ea8117` — THE SENT** |
| ((d) Rename the parent directory | **YES** | `sha b16bd32b101132fd` — **the ORIGINAL** |

> **The result is the same in both systems for two opposite reasons, and that's what gives it strength.**
>
> - In **Windows**, the mandatory system blockage **deniega** replace, delete and move.
> - In **POSIX** all three **allowable**, but the engine's open descriptor keeps pointing at the original inode, so **read the same thing anyway**.
> - **In both, the only vector that changes what the engine reads is to write EN SITE about the same inododo.** And both of them work.
>
> **This corrects the mechanism with which it was written R8, and reinforces it.** The justification reads, "to replace the entrance for something else while the engine reads"; measured, **that concrete vector doesn't work on either of the two platforms during the reading window**. What works is the modification on site: the route remains validated, the inodo remains validated, `realpath` keep giving the same, **and bytes are others**. No validation
> routes — as good as it is — detects it, because there is nothing to detect on the route.
>
> **And he went out with `returncode = 0`.** FFmpeg turned the poisoned file and declared success. A verifier that checks “the output is a MP4 valid with the expected duration" gives it good: the output is consistent with itself. It is the same type of failure as the expanded WebP ×9,75 of `RESULTADOS-MCP.md` §7, and reinforces the same point: **internal consistency of output does not prove that the entry was the one that was validated.**

**Where does the classic vector work:** in the **23-53 ms** before the engine opens the file (§5.1). There (a) and (d) do work, on both platforms. It is a short window, but the same R8 closes the same, and that's why staging should be made **immediately after validation**, not «at some point before calling the engine».

### 5.3 How much mitigation costs

**MEASURED** (`cabo5_toctou.json`, `shutil.copyfile`, median of 5):

| File | Bytes | Copy to staging | Speed |
|---|---:|---:|---:|
| `trivial.png` | 316 | **1,0 ms** | (below the useful resolution of the watch) |
| `tipico.mp4` | 16.246.490 | **10,0 ms** | 1.625 MB/s |
| `fuente_4k.mp4` | 127.932.819 | **78,6 ms** | 1.628 MB/s |

Compared with the operation:

| Operation | Cost of operation | Copy | **Copy / operation** | Reduction of the window |
|---|---:|---:|---:|---:|
| `trivial.png` → webp | 63,6 ms | 1,0 ms | **1,6 %** | 28,5 ms → ~1 ms (**×28**) |
| `tipico.mp4` → x264 CPU | 9.794,5 ms | 10,0 ms | **0,10 %** | 9.758 ms → 10 ms (**×976**) |
| `tipico.mp4` → remux `-c copy` | 342,7 ms | 10,0 ms | **2,9 %** | 283 ms → 10 ms (**×28**) |
| `fuente_4k.mp4` → 720p x264 | 1.893,4 ms | 78,6 ms | **4,2 %** | 1.863 ms → 79 ms (**×24**) |
| `fuente_4k.mp4` → remux `-c copy` | 401,9 ms | 78,6 ms | **19,6 %** | 330 ms → 79 ms (**×4,2**) |

> **The question of the order was: “If copying costs more than converting, R8 needs to be nuanced».
> To convert, it costs no more: the worst case measured is the 19,6 %, and the central case is the 0,10 %.** The copy goes to **1,6 GB/s**, faster than FFmpeg reads to remuxate (~300 MB/s). **R8 is confirmed, and its price is measured: between the 0,1 % and the 20 % in exchange for reducing the window between the ×4 and ×976.**

### 5.4 Where R8 **yes** needs an explicit exception: `inspect`

`inspect` does not run the file: lee headers. **MEASURED** (`cabo5_inspect.json`, median of 5):

| File | Bytes | `ffprobe` | Copy | **Copy / `inspect`** |
|---|---:|---:|---:|---:|
| `trivial.png` | 316 | 36,1 ms | 1,0 ms | 0,03 |
| `tipico.mp4` | 16.246.490 | 44,6 ms | 10,0 ms | 0,22 |
| `patologico_16bit.tif` | 72.001.016 | 70,2 ms | 45,6 ms | 0,65 |
| **`fuente_4k.mp4`** | **127.932.819** | **57,8 ms** | **76,1 ms** | **1,32** |

> **MEASURED: `inspect` about a file 122 MB, copying to the staging costs a 32 % MORE than the operation itself.** The crossing point is around the **90-100 MB** on this machine:
> `ffprobe` it's late 36-70 ms **almost regardless of size**, while copying grows linearly.
>
> **Proposed matrix R8**, that is the only one who comes out of this:
>
> > R8 applies to **any operation that delivers the route to an external engine that will read the content**. For `inspect`, where the engine only reads headers and the window is tens of ms, the staging **double the cost of the operation without reducing the window in the same ratio**. The alternative to that path is to read metadata **in process** —that `bench/coste-verificacion.md` already **145× cheaper** to invoke `ffprobe`— with him
> > that disappear at the same time the external motor, the window and the need for staging.
>
> Note that this **converged with a correctness already applied**: `RESULTADOS-MCP.md` §12 take it off «(`ffprobe`)» the contract for verification by cost. Here you arrive at the same site for security. **The way `inspect` you must not leave the process.**

### 5.5 Sir `O_NOFOLLOW`, `dir_fd=` and the descriptor opened instead of staging?

The note on the order pointed out that Python allows what Node does. **It was checked, and the answer is NO, for two independent reasons.**

**Reason 1 — in Windows do not exist** (`cabo5_toctou.json → alternativas_posix`, Python 3.11.9, `win32`):

| Primitive | Windows | WSL2 (Linux, Python 3.14.4) |
|---|---|---|
| `os.O_NOFOLLOW` | **does not exist** | yes |
| `os.O_PATH` | **does not exist** | yes |
| `os.supports_dir_fd` | **vacuum set** | 17 functions (`open`, `stat`, `rename`, `unlink`…) |
| `os.supports_fd` | only `stat` and `truncate` | comprehensive |
| `/proc/self/fd`, `/dev/fd` | **there are no** | yes |
| `st_dev` / `st_ino` no, no | **yes** (`553714096` / `562949955168582`) | yes |

FileX is delivered on Windows. **Half of the POSIX arsenal is not available there**, and a rule of confinement that only works on an operating system is not a rule.

**Reason 2 — and this is also worth in Linux: the descriptor does not close the vector that works.** Keep the fd open and check `st_dev`/`st_ino` against protection against **replace the file** — which is exactly the vector that §5.2 he measured it like **inoperating on both platforms**. It does not protect against **write on site**, that is the one that does work: the inodo is the same, `st_dev` and `st_ino` they don't change, and the bytes do.

**Reason 3 — there's no way to hand over a descriptor to an external motor.** FFmpeg, LibreOffice and ImageMagick receive **a route**. In Linux you could pass `/proc/self/fd/N`, but that is reopening by route (and LibreOffice does not accept it); in Windows there is no equivalent.

> **Verdict: the POSIX primitives are a validation COMPLEMENT, not a substitute for staging.**
>
> - **Where they are worth:** at the time of **validate**, to close the symlinks race (`O_NOFOLLOW` + `dir_fd` to the segment route
>   `realpath`. It's what R7 ask and in Linux you can do well.
> - **Where they're not worth:** to protect **read** that makes another process. There the only defense measure is **copy the bytes to a place where the attacker does not arrive**, which is R8 verbatim.

### 5.6 What changes in rules

| Rule | State after this |
|---|---|
| **R8** (staging private) | **CONFIRMADA**, with the corrected mechanism (show, non-replacement), the measured window (99,6 % of conversion) and the measured price (0,1 %-19,6 %). **Add the exception to `inspect`** (§5.4) |
| **R7** (resolve links in each call) | Confirmed, and **can be added** `O_NOFOLLOW` + `dir_fd` **on Linux**; in Windows there is no equivalent and you have to stay with `realpath` by call |
| Verification contract (`PLAN-ORQUESTADOR.md` §4.2) | **It opens a new gap:** a poisoned entry in place produces an output **in-house coherent** and `returncode 0`. The four points of the contract are good. The defense is not a fifth verification point, it is **make the hash of the entrance in the staging and never look again at the original** |

---

## 6. What changes, in a board

| # | Document and site | What do you say today | What's the status of this report |
|---|---|---|---|
| 1 | `RESULTADOS-MCP.md` §9.1, row «Encore `readOnlyHint`/`destructiveHint`» | Rule **confirmed**; annotation would be “a real differential advantage» | **MATIZAR.** Contra Claude Code 2.1.238 the annotations **they don't get to the model or change the permit** (§1.2). The rule is still correct, but **the security warning has to go on the `description`, and defense in the core** |
| 2 | `RESULTADOS-MCP.md` §2 (question 6): «0,93 tokens by byte» | Single Figure for “injecting content» | **PRECISAR.** 0,93 tok/B is the way **base64 inside text**. The road `ImageContent` native **by pixel**: 2.814 tok measured for 1920×1080 (§1.3). The conclusion—there is no threshold—does not change |
| 3 | `RESULTADOS-MCP.md` §10, row **R13** | «**PENDING:** verify `list_roots()` in the SDK Python» | **CLOSED.** Conditional pattern written and proven in 4 configurations + against the actual client (§2). Code: `cabo2_roots.py` |
| 4 | `bench/sdk-mcp-capacidades.md` §2.6, the two PENDING | Unwritten conditional pattern; actual customers without testing | **TWO** (§1 and §2) |
| 5 | `bench/sdk-mcp-capacidades.md` §2.4 (idempotence for double step `Resolve`) | Mandatory rule | **I'm still in need, but I'm not in the mood.** Claude Code negotiates 2025-11-25, where `Resolve` use the classic pathway and the body runs **a** time (§1.5) |
| 6 | `bench/mcp-refs-multimedia.md` §8.1, «PENDING: the suite was not executed `image-worker-mcp`» | Pending | **EJECUTADA.** 117 tests, 6,43 s, 0 failures; 2 HEIC checks the output opening it (§3) |
| 7 | `RESULTADOS-MCP.md` §8.1 / §11: `ffmpeg-mcp-lite/tests` as a template | «the structure as correcting the criterion of assertion» | **CONFIRMADO, and now there is the concrete copy** to copy for assertion (`sharp.test.ts:369-380`), more the correct cast: many fast with mocks, few slow integration (§3.4) |
| 8 | `RESULTADOS-MCP.md` §8.1: «Reproduced end-to-end in **a**; the rest of the PENDING» | 1 of 27 | **6 of 26 reproduced**, classification 27 by AST, and controls of the two conditions (§4.2) |
| 9 | `RESULTADOS-MCP.md` §8.1: «`stdin=DEVNULL` first, the flags later» | Note of order | **RESULT CAUSAL MEASURED.** With `-y` everywhere and new routes, `stdin` inherited hang **2/5**; `stdin=DEVNULL`, **0/5** (§4.3). `-y` necessary and **not enough** |
| 10 | `RESULTADOS-MCP.md` §10, **R8** | Justified by “replace the entrance while the engine reads» | **CONFIRMADA WITH THE REGARDED Mechanism.** Replace **it doesn't work** in Windows (lock) or Linux (fd remains in the old inodo); **write on site yes, in both** (§5.2). Window: **99,6 %** of conversion: **0,1 %-19,6 %** |
| 11 | `RESULTADOS-MCP.md` §10, **R8** (scope) | No exceptions | **ADD EXCEPTION.** For `inspect` about large files the staging costs **1,32×** the operation (§5.4). The right way out is to read metadata **in process**, what I already asked for `bench/coste-verificacion.md` cost |
| 12 | `RESULTADOS-MCP.md` §13, «Repeat phase B of TOCTOU in Linux/WSL» | Pending | **CLOSED PARCIALM** for the reading case by an external motor (§5.2, `cabo5_linux.json`). **Still pending** the race of symlinks against `filesystem` in Linux, which is something else |

---

## 7. What remains outstanding

| Pending | Why it matters | Where's she coming from |
|---|---|---|
| The **20 tools for `video-audio-mcp` not executed** | The AST classification covers them; the execution is not. It is exhaustive, no doubt about the mechanism | §4.2 |
| If Claude Code issues `notifications/roots/list_changed` | Decide if FileX can cache the roots by session | §1.7 |
| If Claude Code exposes **resources and prompts** to model | If you don't, declaring them is cost without return | §1.7 |
| If MCP tools arrive **deferred** in general | Change the cost model of catalog `RESULTADOS-MCP.md` §4 | §1.7 |
| The **effect of a large catalog on the choice** model | It remains unmeasured throughout the project | inherited |
| The race **symlinks in Linux** against `servers/filesystem` | In Windows the 79 % of attempts failed by file block | inherited |
| The exact crossing point **`inspect` vs staging** in other machines | Here it is in ~90-100 MB; depending on the disk | §5.4 |

---

## 8. Evidence Index

Everything in **`bench/salidas-mcp-cabos/`**.

| Path | Contents |
|---|---|
| `mcp.json.bak` | Copy of `.mcp.json` before touching it; the restoration was made from here |
| `cabo1_srv_2x.py` | MCP Server on `mcp 2.0.0` with annotations, `_meta`, `ImageContent`, structured output, resource and prompt |
| `cabo1_escribir_mcpjson.py` | High and low server on the `.mcp.json` **of the project** (`add` / `restore`) |
| `cabo1_solo.mcp.json` | Config of project used with `--mcp-config --strict-mcp-config` |
| `cabo1_srv_log.jsonl` | **The real client's X-ray**: protocol, `clientInfo`, abilities, roots, `request_meta` |
| `cabo1_claude_run1..3.json`, `cabo1_permisos.json` | Claude Code Sessions: roots, annotations, `ImageContent`, denial of leave |
| `cabo1_ab_imagen.json` / `cabo1_ab_texto.json` | A/B of the cost in tokens of `ImageContent` compared with text |
| `cabo1_claude_mcp_list.txt` | `claude mcp list` with the server in «» |
| **`cabo2_roots.py`** | **Conditional pattern + intersection R13. It's the Cape's handover 2** |
| `cabo2_srv.py` / `cabo2_cli.py` / `cabo2_resultados.json` | Contrast server (during/conditional/body) and matrix 2 eras × 2 clients |
| `cabo2_stderr_*.txt` | Server Traces in the Four Settings |
| `iwm_npm_install.log` / `iwm_vitest.log` | `npm install --legacy-peer-deps` (702 packages) and packages 117 tests |
| `cabo4_clasificar.py` / `cabo4_clasificacion.json` | Classification **comprehensive by AST** of the 27 tools |
| `cabo4_deadlock.py` / `cabo4_resultados.json` | Harnesses with hard timeout and tree death; 9 cases, 6 deadlocks |
| `cabo4_g3_repeticiones.*`, `cabo4_g3_diagnostico.*` | Intermitence 2/3 and the photography of the hanging process tree |
| `cabo4_ffmpeg_control.*`, `cabo4_secuencia.*` | Controls at FFmpeg level: `-y`, `-nostdin`, `stdin=DEVNULL` |
| **`cabo4_srv_stdin.py` / `cabo4_stdin_ab.json`** | **The A/B decisive within a MCP session: 2/5 compared with 0/5** |
| `cabo4_stderr_*.txt` | Traces of each session `video-audio-mcp` |
| `cabo5_toctou.py` / `cabo5_toctou.json` | Custom window, staging cost, availability of the POSIX primitives |
| **`cabo5_envenenamiento.py` / `.json`** | **The four vectors in Windows. (c) poisons the output with `returncode 0`** |
| **`cabo5_linux.py` / `.json`** | **Same four in WSL2. Same result for the opposite reason** |
| `cabo5_inspect.py` / `cabo5_inspect.json` | The only case you copy costs more than the operation |

**Cleaning.** Work directories (`cabo4_trabajo`, `cabo4_ffmpeg`, `cabo5_trabajo`,
`cabo5_env`, `cabo5_staging`) total **515 MB** and **they've been wiped out**; the output directory occupies **338 KB**. The `node_modules` of `image-worker-mcp` (**177,3 MB**, 22.880 files) is kept inside `repos/`, that's in `.gitignore`, so that the suite can be removed.
