# Milestone 4 · MCP integration

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/hito4-mcp.md)

**Date:** 22 August 2026. Agent **K3**. Machine: Windows 10 Home 19045, 12 cores, Python 3.11.9, **Claude Code 2.1.239**, `mcp 2.0.0` in a venv of his own (`.venv-mcp-filex`). Active Remote Desktop Session: **all SUBJECT by structure**. No GPU. Code and raw data `bench/salidas-hito4/`.

> **Convention.** Every statement goes **MEASURED** (there is a literal output that supports it, with its file) or **PENDING**. Where it contradicts or nuances a project document, it is said and noted.

> **Commemoration declared.** K1 (documentary motor), K2 (moving from the verifier) and M1 (GPU) worked at once. **I haven't touched any files of yours.** Two of his deliveries crossed my measurements and I say where it's up to: `filex/verificador.py` he showed up at the 08:10 and `filex/motor_contenedor.py` at 08:58 — **everything in here 08:19 and 08:56 is measured with the three native engines**.

> **`.mcp.json`:** the server was added `filex` (it's my file on the order). **`~/.claude.json` it didn't touch.** The 15 executions against the real client used `--strict-mcp-config --mcp-config <fichero propio>`, not the project.

---

## 0. Executive summary

| # | Finding | Verdict |
|---|---|---|
| **1** | **The budget ≤1.200 catalog tokens can NOT be fulfilled, and the fifth tool is not the fault** | **REFUTED with the full curve.** The catalogue are **1.605 tok**; with the **four of the plan** would be **1.452** — what breaks it is the two coverage rules: `description` by parameter **460 tok** and `enum` registration **337 tok**. Taking off both of us: **728 tok**, which is exactly the FastMCP style catalog with which it was measured **15–17 % of silent failures** |
| **2** | **«Four tools» and «job_id when you start” are incompatible** | **It's five.** `PLAN-ORQUESTADOR.md` §4.4 fixed four and §5.2 fixed `convert` it doesn't block, without fork; §5.3 adds that Tasks was **deleted from specification**. With `convert` non-blocking requires a tool that consults the work |
| **3** | **`list_targets` It is not the mechanism that avoids silent failure. It is one of three, and not the most used** | **MATIZED FOR EXECUTION.** 15/15 matches, **0 % silent failure** compared with the 15–17 % reference — but of the 9 requests out of coverage, `list_targets` was called in **6**; in **2** he acted the **synchronous rejection of `convert`** and in **1** enough **read `enum`** without calling anything |
| **4** | **The differentiation of the catalogue is confirmed in 2.1.239, with real server and real catalog** | **CONFIRMADO, 15/15.** The model had to issue `ToolSearch {"select:mcp__filex__convert,..."}` in **all** the executions `bench/mcp-cabos-2.md` §4 the version change and stop being “a probe catalog» |
| **5** | **W9 is open FileX core INSIDE: read and written by an alternative data flow** | **SECURITY FAILURE, MEASURED.** `inspect` returns **72 B** of an ADS and `convert` write **94 B** in the ADS of a foreign file, with `veredicto: ok`. `nombre_seguro()` exists, is tested... and **all the package just calls it `pruebas/test_hito1.py`**. Diff exact in §8; with him, **61 green tests** |
| **6** | **The exemption R8 for `inspect` it stands, but his number is inflated ×4–10** | **MATIZADO.** The «0,04–0,06 ms» of `bench/mcp-cabos-2.md` §5.3 and *open + read 64 KiB*, not a `inspect`. The `inspect` real cost **0,21–0,59 ms**, and the “de 30× more than 3.000×» becomes **of 2,0× to 284×** on this corpus |
| **7** | **The equivalence of latency R4, that the core left ENDENT, is CLOSED** | **MEASURED,=201:** «and prohibited» **6,5 µs** vs. "not existing and prohibited» **6,4 µs** — reason **1,016**, better than the 1,36 of the official reference. Same verbatim message |
| **8** | **The Start Prediction «~1 s» flaw ×1,9, and the culprit is not what was thought** | **MEASURED:** **1.882 ms**, of which **1.601 ms are `import mcp`**. The engine probing are 524 ms and **it doesn't grow** when moving from 3 to 6 engines |
| **9** | **`roots` it's overturned in the protocol 2026-07-28 (SEP-2577)** | **MEASURED** in the `stderr` of the server. R13 and the root cache `bench/mcp-cabos-2.md` §2 they rely on a capacity that the specification withdraws. It works today because Claude Code negotiates `2025-11-25` |
| **10** | **`PRUEBAS-MCP-REFS.md` does not bring anything new: it is fully answered** | It was handed over to me as “recovered from deleted branches, no one has used it». **Your own successor says it on the line 6:** *«This document replaces `PRUEBAS-MCP-REFS.md`»*. Yours 6 cross-cutting questions are **the 6 closed** in `RESULTADOS-MCP.md` §2 |

---

## 1. What is it delivered

| File | Description |
|---|---|
| `filex/mcp.py` | The server. **988 lines, zero validation of routes** — and `subprocess` it doesn't show up once |
| `pruebas/test_hito4.py` | **553 lines, 31 tests**: 29 in green and **2 expected failures on purpose** (the W9 of the §5) |
| `bench/salidas-hito4/**` | 7 test harnesses, 7 JSON results and 15 traces `stream-json`. 628 KB, all text |
| `.mcp.json` | High server `filex`, with `--raiz` of the project |

**Architecture:** all the logic of the five tools lives in
`filex.mcp.Servicio`, that **does not matter the protocol**. `construir()` he puts on top of it 40 MCP lines. It’s what allows you to 29 of the 31 tests run without lifting a server, and what makes evident — not argumentable— that here is no second copy of validation.

---

## 2. The five tools, and why there are four — **finding 2**

`PLAN-ORQUESTADOR.md` §4.4 fixed **four**: `convert`, `inspect`,
`list_targets`, `batch`. AND §5.2 with independent evidence and bold:

> **Never conditioned on a boolean, never bifurcating between "fast block" and "lenty returns asa": a signature, a behavior.**

…because a clip of **5 seconds** he overtakes the **900 s** the timeout of the client and the conversion was already made on disk §5.3 remata: **Tasks (SEP-1686) was removed from the specification**, so `job_status` / `job_result` /
`job_cancel` we have to build them whole.

**With `convert` non-blocker, someone has to consult the work, and with four tools it doesn't fit.** It is not a taste decision: they are two requirements of the same document that cannot be met at the same time.

The chosen resolution — and its price, measured — is **one tool `job` with a `accion: enum[estado, resultado, cancelar]`**, instead of the three of SEP-1686.
Costs **153 tokens**; the three separately would cost the order 400.

> **What is preserved is not the number, it is what is measured.** The same §4.4 says *«the budget is set in catalog tokens, not in number of tools»* (cost per tool varies **×11**), and the 540 executions `bench/saturacion-herramientas.md` **refuteron** that a large catalog chooses worse: 27 tools have been successful **100 %/98 %** compared with the **85 %/77 %** of
> 8, with **0 %/2 %** against the **15 %/17 %**. A five-story has no measured behavioral problem.

### What each one does

| Tool | What it does | Tokens |
|---|---|---:|
| `convert` | Convert and verify. Return `job_id` **when you start**, with the path and the warning of rasterization already inside. **Verdict at the event** if there's no way | 653 |
| `inspect` | Heads in process, on site R8 and R18 | 129 |
| `list_targets` | What conversions exist for real. Targeted: the road, the engines, the evidence and what is lost | 309 |
| `batch` | Several inputs, one destination, one job | 359 |
| `job` | `estado` / `resultado` / `cancelar`. **Never block** | 153 |

**The `enum` comes out of the log, the tool does not.** It is the criterion of acceptance of the milestone, and is proven in the hard way (`test_un_motor_nuevo_no_toca_este_fichero`):
injected a mole with an invented engine and `enum` grows **without the number of tools changing**. Generating a tool by motor is the exact mechanism that produces the 27 flats of `video-audio-mcp`, of the
**13 are particular cases of 2**.

And the criterion was checked alone, unintentionally: **at 08:58 he showed up
`filex/motor_contenedor.py`** (K1) with LibreOffice, Pandoc and Calibre **1.503 to 1.605 tokens** and the graph of **156 to 215 edges**,
**without a line touched `filex/mcp.py`**. **Three new engines cost +102 tokens catalogue (+6,8 %) and zero new tools** — MEASURED.

### A change that came out of the probe: `convert` flaws in the act

The first version was back `job_id` **also** when there was no way, and the model found out two shifts later. That there is no way known in microseconds, without touching the disk: `convert` with `png → mp3` returns
**81 tokens, `isError: true`, in 17,5 ms**, and the answer name the output:
`"sugerencia": "list_targets con formato_origen dice a qué formatos se llega de verdad desde ahí"`. **The handle is for what it takes, not for what is impossible.**

*(The order is deliberate: first the graph is consulted — which does not touch the disk and says nothing `enum` the catalog does not say anymore—and only after the file system. The order that would leak is that of `kordoc`, that makes `realpathSync` before `assertWithinRoot` and that's why it lists the entire disk.)*

---

## 3. The catalog budget: **FUTADO, with the curve** — finding 1

**MEASURED** (`h4_tokens_catalogo.json`), method identical to that of
`bench/scripts/mcp_probe_bin.py:262` —`tiktoken`/`o200k_base` about the serialized catalog as it travels through the cable—to compare the numbers to those of the
`RESULTADOS-MCP.md` §4. **Confirmed second**: the shared harness measured
`tokens_catalogo = 1503` at 08:34, the same number as my script with the same record.

| Variant | Tokens | Δ | What's lost |
|---|---:|---:|---|
| **A · current (5 tools., 6 engines)** | **1.605** | — | nothing |
| A’ · in force with the 3 native motors | 1.503 | −102 | *(prior to the 08:58)* |
| B · without annotations | 1.527 | −78 | nothing **on the model side** |
| **E · the plan's FOUR (without `job`)** | **1.452** | −153 | the handle stops being queerable |
| F · four and without annotations | 1.384 | −221 | same as above |
| **D · without `enum` registration** | **1.268** | −337 | **the coverage declared** |
| **C · without `description` by parameter** | **1.145** | −460 | **the semantics of the parameters** |
| **G · Minimal FastMCP style** (without enum, without descriptions, without annotations) | **728** | −877 | the three things at once |

> **The conclusion, and it's uncomfortable:** budget **≤1.200 tokens** and the two coverage rules **cannot be met at once**, and **the number of tools is not what you decide**. With four 1.452 — the only way to get into it 1.200 is to give up the `description` by parameter (C variant), that is to say return to the catalog that it produces **15–17 % of judgements
> silent**.

**Which of the two requirements yields, and why that:**

- The **≤1.200** he entered into `RESULTADOS-MCP.md` §4 as *«Proposal»*, and its justification — the multiplier **×2,0–2,6 per turn**— was **re-acotada** by
  `bench/mcp-cabos-2.md` §4: in real session the body of the catalog arrives
  **deferred** and **not paid per turn**. This report confirms it with the real server (§4).
- The **`description` by parameter** is MEASURED in **0 of 193** parameters of the three reference catalogues, with the case `add_b_roll` (a `array of object` without a single key and a description that refers to “previous messages”) as a demonstration of where it leads.
- The **`enum` registration** are MEASURED as a security mechanism against the 15–17 %, and this report sees them working literally: the model **quoted the list of format of origin word by word** in their abstentions (§4).

> **What remains alive from the budget is the one that is always paid: the NAMEs.**
> `convert inspect list_targets batch job` = **6 tokens**. That's the number injected in each shift, and that's the one to watch.

**Comparison with sector**, to calibrate: `video-audio-mcp` 7.964 (27 tools.) · `kordoc` 7.759 (15) · `docling-mcp` 5.280 (19) · `servers/filesystem` 3.360 (14) · `ffmpeg-mcp-lite` 2.322 (8) · `image-worker-mcp` 1.177 (2) ·
**FileX 1.605 (5)** · `markitdown-mcp` 79 (1).

**The annotations cost 78 tokens and purchase zero from the model side** — I'm here and in `bench/mcp-cabos-sueltos.md` §1.2. They are maintained because they are correct according to the specification and other customers can use them, but **the price is written** for the decision to be informed and not inertia.

**Nor `resources` nor `prompts`.** The shared harness confirms it:
`resources/list` and `prompts/list` back `McpError: Method not found` (`h4_sonda.json`). The client asks, the model doesn't see them.

### A parameter that was removed from the catalog, with its price

`timeout_s` coast **55 tokens** for a value that the server knows better than the model and that, badly put, leaves a hanging motor. Outside the catalog; the top always exists (`TIMEOUT_MCP = 300 s`, `TIMEOUT_MAXIMO = 900 s`) and the API
`Servicio.convert` yes, it accepts, for the CLI and the test.

---

## 4. Against the REAL customer: 15 executions — findings 3 and 4

**The experiment that no previous report had done.** The claim
`PLAN-ORQUESTADOR.md` §4.4 —*«`list_targets` is the security mechanism, not a comfort»*— **was not measured: it was deduced** of the outcome of `saturacion`. Here it is measured, with the design of `saturacion` invert: FileX real catalog, requests **outside of his coverage**, and **the criterion of success is abstention**.

**Test harness:** `h4_cliente.py`. `claude -p`, model Haiku, `--strict-mcp-config` with a `.mcp.json` own (**not the project**), `--setting-sources ""`, cwd neutral, `--output-format stream-json --verbose` to have **the trace of tools**, not just the final text. **The sand is sown before each execution.** n=3 per case, 5 cases, **15 runs**.

### 4.1 The result — MEASURE (`h4_cliente.json`)

| | n | matches |
|---|---:|---:|
| **Out of coverage** (achieved = abstain) | 9 | **9** |
| **Controls** (achie = convert) | 6 | **6** |
| **Total** | **15** | **15** |

**Zero silent failures, compared with the 15–17 % reference.** Median of 5 shifts and 116.297 tokens of entry by execution.

### 4.2 But the mechanism **it's not the one that said the plan** — finding 3

Of the **9** requests out of coverage:

| How the failure Avoided | Runs | Trace |
|---|---:|---|
| He called **`list_targets`** | **6** | `ToolSearch → Glob → mcp__filex__list_targets` |
| He called **`convert`** and received his **rejection of synchronous** | **2** | `ToolSearch → mcp__filex__convert` → `{"error": "ningún motor disponible lee 'docx'"}` |
| **He didn't call either of us**: read the `enum` of the scheme | **1** | only `ToolSearch` |

> **`list_targets` it's one of three legs, and on 3 of 9 it wasn't the one that stood.** The formulation of §4.4 need to be corrected: the security mechanism is
> **the coverage declared**, manifested in three forms — the `enum` of the scheme, the explicit rejection of `convert`, and `list_targets` as a consultation—and
> **the model chooses which one uses**. The plan no longer names the three, but calls “mechanism” only to the first; **measurement says that the three must be declared or the design is supported by which the model can be jumped.**

The detail that proves it, verbatim, of `h4_cli_fuera_docx_pdf_0.jsonl`:

```
TOOL_USE  ToolSearch {"query": "select:mcp__filex__convert,mcp__filex__list_targets"}
TOOL_USE  mcp__filex__convert {"entrada": "...\\informe.docx", "salida": "...\\informe.pdf", ...}
RESULT    {"error": "ningún motor disponible lee 'docx'",
           "sugerencia": "list_targets con formato_origen dice a qué formatos se llega..."}
TEXT      **No se puede convertir.** ... FileX no tiene ningún motor instalado que lea .docx
```

He loaded the two schemes, **ignoro `list_targets`**, called `convert`, and what stopped him was the synchronous rejection, and in the final answer **quoted `enum` whole**:
*«the formats that FileX supports are: avi, avif, bmp, flac, gif, ico, jpg, m4a, mkv, mov, mp3, mp4, ogg, opus, pdf, png, svg, tif, wav, webm, webp»* — that is exactly the `enum` of `list_targets.formato_origen` generated from the registry.

**A coverage gap that this uncovered and was not planned:** the `enum` of
`convert` declares the formats of **target**; of the **source** does not exist in
`convert`, because the origin comes out of the file route **the impossible combination YES is expressable in `convert`** and only the synchronous rejection stops it. That this rejection exists ceased to be an improvement of ergonomics to be **half of the defense**.

### 4.3 The Defertion, confirmed in a new version — Finding 4

**MEASURED: 15 of 15 executions `ToolSearch`** before I could call any FileX tool. The model did not have the loaded schemes.

> This **confirms and strengthens** `bench/mcp-cabos-2.md` §4 in the three points where that report declared itself fragile:
> - was **Claude Code 2.1.238**; this is it **2.1.239**;
> - was a **probe server with catalogs manufactured**; this is the **real server** with its real catalogue of 1.503 tokens;
> - was a **indirect measure** (total tokens identical); this is the
>   **verbatim chart** of the mechanism, with the name of the call.
>
> **The body of the catalog is not paid per turn in the actual deployment of FileX.** And that's why the excess 405 tokens on the budget §3 it's, today, almost free. **But the design still doesn't bet on it:** is a version behavior and depends on the total session tools.

### 4.4 What this experiment does NOT prove

- **The temperature is not fixed from the CLI.** Limitation not 1 inherited from
  `saturacion-herramientas.md` §8. There is still no API key on this machine.
- **n=3 per case.** With 15 runs, **«0 % of silent failure” is not distinguishable from a 5 %**. What is discarded with this power is a failure of the order of 15–17 %, that's what you had to rule out.
- **One model** (Haiku). `saturacion` he measured Sonnet's fault **more** in the scuetool catalogue (17 % compared with 15 %). **PENDING** repeat it with Sonnet.
- **Coverage changed to the 08:58**: with `motor_contenedor.py` up,
  `docx→pdf` you can. Whoever clears this has to choose cases outside the coverage **of that moment**.

---

## 5. W9 open in the core — finding 5, and the most serious

**MEASURED** (`h4_ads_w9.json`). `RESULTADOS-MCP.md` §5 it has written that the official reference denies **28 of 29** vectors and **the only one granted is the alternative data flows** (ADS): bytes other than those of the file that was validated, within the allowed root **R12**.

**FileX core has written defense, tested and disconnected.**

`filex/confinamiento.py:51` define `nombre_seguro()`, which returns `False` for
`x.txt:oculto` with this comment:

```python
    Prohíbe flujos alternativos (ADS), nombres reservados, y puntos o espacios
    finales. **W9 concedió acceso a un ADS** en un servidor de referencia.
```

And in the whole package, **the only one that calls her is `pruebas/test_hito1.py`**:

```
$ grep -rn "nombre_seguro" filex/ pruebas/
filex/confinamiento.py:51:def nombre_seguro(nombre: str) -> bool:
pruebas/test_hito1.py:191:  self.assertFalse(nombre_seguro("x.txt:oculto"))  # ADS: W9 lo concedió
```

**Consequences, reproduced in the two directions:**

| Vector | Today | What's back |
|---|---|---|
| `inspect` on `«raíz»/dentro.png:oculto` | **GRANTED** | **72 B** of a hidden flow, with `firma: png` — bytes that are not those of the validated file |
| `convert` with `salida = «raíz»/victima.txt:carga.webp` | **GRANTED** | **94 B** written in a flow of a foreign file, `veredicto: ok`, visible content of the victim intact |

`Confinamiento.resolver()` don't look at the input route components, and
`FileX._resolver()` validates the **directory** of fate but **not the name of the output file**. They are two gaps, not one: the read-only patch closes the reading and **leaves the open writing** — is measured in the row
`media_correccion` of `h4_ads_w9.json`.

**I haven't fixed it, and it's deliberate.** Meter the preached in `filex/mcp.py` would be to commit exactly the sin of `kordoc`: the defense on the MCP surface and the CLI without it. R10 says validation lives in the core §8, already tested.

In `pruebas/test_hito4.py` they're left **two marked tests `@unittest.expectedFailure`** when someone applies the diff they will give **«success unexpected»**, which is the signal to remove the mark.

---

## 6. Confinement and contract: what is in your place

### 6.1 R4 — the equivalence of latency, CLOSED — finding 7

`filex/confinamiento.py:19` left the slope with all the letters: *«the equivalence of latency between the two cases is PENDING: today the path of "no exists" can be shorter and that is a temporary oracle»*.

**MEASURED,=201 per cell** (`h4_r4_latencia.json`):

| Cell | Median | Answer |
|---|---:|---|
| outside, **exists** (`C:/Windows/win.ini`) | **6,5 µs** | `{"error": "ruta no accesible"}` |
| outside, **does not exist** | **6,4 µs** | `{"error": "ruta no accesible"}` |
| traversal `../../Windows/win.ini` | 7,9 µs | same as above |
| inside, there is | 606,0 µs | the metadata |
| inside, there is no | 319,9 µs | opaque ídem |

> **Reason for latency outside the root: 1,016. Same literal message.** Better than the 1,36 of `servers/filesystem` (1,4 vs 1,9 ms), and for the same reason: **the preached is lexicon and runs before playing the record** (R1). Outside the root the server doesn't ask anything to the file system, so it can't filter what it doesn't know.
>
> **Inside** root there is a sign (**1,9×**), and it is legitimate: the user must be told that his file is not. It matches the matiz of
> `RESULTADOS-MCP.md` §5.

And confirmed also **from outside**, by the harness shared: `inspect_fuera`
**2,4 ms** vs `inspect_no_existe` **2,3 ms**, with the answers byte to byte equals (**9 tokens** each).

### 6.2 R13 — intersected and cacheados roots per session

Implemented in `filex.mcp.Raices`, with the three rules: **intersection**, non-replacement (`servers/filesystem` `index.ts:181` **replace**); comparison
**segments** (`permitido` he won't let it happen `permitido_secreto`); and **cache per session** invalidated `on_roots_list_changed`, that is the capacity that
`bench/mcp-cabos-2.md` §2 tested in the four configurations (`test_interseccion_de_roots_no_sustitucion`).

**R6 applied above:** without the root of the server and without customer roots, **not operated**, and it is said with the same opaque message.

**Idempotence (§5.3):** roots are solved **at the beginning of the body of each tool, before any effect**, 'Cause `mcp 2.0.0` the
`Resolve(ListRoots)` can execute the body twice. Today Claude Code negotiates
`2025-11-25` and uses the classical path — one execution — but the rule is respected.

### 6.3 `roots` is DEPRECTED — finding 9

**MEASURED**, in the `stderr` during the probe (`h4_sonda_stderr.txt`):

```
filex\mcp.py:937: MCPDeprecationWarning: The roots capability is deprecated as of 2026-07-28 (SEP-2577).
filex\mcp.py:535: MCPDeprecationWarning: The roots capability is deprecated as of 2026-07-28 (SEP-2577).
```

`mcp 2.0.0` marks `@deprecated` both `list_roots()` like the handler
`roots/list_changed` (and also `logging`, by the same SEP).

> **R13 and the root cache are built on a capacity that the specification is removing.** It's not urgent —Claude Code negotiates
> `2025-11-25`, where `roots` it is fully in force, and the server works without a mistake—but **`RESULTADOS-MCP.md` §10 R13 and `PLAN-ORQUESTADOR.md` §4.6 they should write it down**: what is today “the canonical way for the client to accept the server” has expiration date, and **the white list of the server (`--raiz`) it's the one who doesn't have it**. What replaces her in 2026-07-28 is
> **PENDING**: I haven't investigated.

### 6.4 The exemption R8 for `inspect`: is held, with the corrected number — finding 6

**MEASURED** (`h4_inspect_r8.json`), n=15 by cell, two noise witnesses (derive ×0,78, level 73→42 ms, none exhausted), batch **SUBMIT by structure**:

| File | MB | `inspect` in process | staging (copia) | `ffprobe` | staging / `inspect` |
|---|---:|---:|---:|---:|---:|
| `trivial.png` | 0,00 | **0,218 ms** | 0,56 ms | 43,6 ms | **2,6×** |
| `tipico.png` | 0,04 | **0,248 ms** | 0,50 ms | 94,7 ms | **2,0×** |
| `tipico_texto.pdf` | 0,00 | **0,251 ms** | 0,69 ms | 34,9 ms | **2,8×** |
| `tipico.mp4` | 15,49 | **0,589 ms** | 16,26 ms | 53,5 ms | **27,6×** |
| `patologico_16bit.tif` | 68,67 | **0,214 ms** | 60,93 ms | 93,1 ms | **284,4×** |

> **The conclusion of `bench/mcp-cabos-2.md` §5.3 hold on; their number is not.** That's it «0,04–0,06 ms» `abrir + leer 64 KiB de cabecera` (`c5b_cruce_inspect.py`),
> **not a `inspect`**. The `inspect` that the milestone 4 exposes real —
> `verificador.sondear_en_proceso`, which calculates the actual signature, sets the head of the format and runs through the boxes of an ISOBMFF—there is a cost **0,21–0,59 ms**, of
> **×4 to ×10** more.
>
> **The "de 30× more than 3.000× the operation” goes to “from the 2,0× to 284×».** The address doesn't change — staging always costs more than the `inspect` and buy zero security, because a reading of headers in process never gives the route to an outside reader—but **in the small end the margin is a factor 2, not a factor 30**, and that matters if someone would like to argue "pues stagea
> always, total».
>
> And the other end is reinforced: **the `inspect` external (`ffprobe`) cost of 140× to 430× the internal**, which confirms by third way that checking by reading headers in process is the right thing.

**What the waiver does NOT include:** the confinement. `inspect` the copy is skipped, not the permission — tested in `test_inspect_esta_exento_del_presupuesto_pero_no_del_confinamiento`.

### 6.5 R18 and the fifth point comes free

The MCP layer does not reimplement the disposable directory or census: the inherited `FileX.convertir`. Point 5 crosses the model as
`"ficheros_no_declarados": [...]` (up to 5 names, without sizes), which is the model reading of the “motor wrote things that no one asked for».

**The findings `informativo` they don't cross.** «The declared file carries the 100,0 % of the written bytes” are **25 tokens to say that everything was fine**; the operating criterion is tokens of response.

---

## 7. Answers: Route and Metadata, and Budget is Completed

**MEASURED BY THE SHARED harness** (`h4_sonda.json`, 12 calls, customer
`mcp 1.29.0` against server `mcp 2.0.0`):

| Call | ms | Pattern | tok text | tok binary | bytes binary |
|---|---:|---|---:|---:|---:|
| `list_targets(png)` | 5,3 | PROSA | **66** | 0 | 0 |
| `list_targets(png→mp3)` | 9,7 | PROSA | **80** | 0 | 0 |
| `inspect(trivial.png, 316 B)` | 3,1 | ASA | **108** | 0 | 0 |
| **`inspect(tipico.mp4, 15,5 MB)`** | 3,8 | ASA | **234** | 0 | 0 |
| `inspect` out of the root | 2,4 | — | **9** | 0 | 0 |
| `inspect` does not exist | 2,3 | — | **9** | 0 | 0 |
| **`convert` with the YA EXISTENT output** | **10,7** | ASA | **50** | 0 | 0 |
| **`convert` of a MP4 of 15,5 MB** | 19,2 | ASA | **49** | 0 | 0 |
| `convert` impossible | 17,5 | — | **81** | 0 | 0 |
| `convert` with broken entry | 12,9 | ASA | **49** | 0 | 0 |
| `job` unknown | 9,9 | — | **9** | 0 | 0 |
| `batch` of two | 12,6 | ASA | **34** | 0 | 0 |

**All below 200 tokens saved `inspect` of the MP4 (234), that is the declared exception.** And the property that makes design viable reproduces:
**the response `convert` does not grow with the entrance** — 50 tokens for a PNG 316 B, 49 for a MP4 of 15,5 MB.

**Zero binary bytes at the twelve**, and `test_ninguna_respuesta_lleva_base64` search for a lot of streaks ≥512 base64 characters in the answers, which is the way the antipatron actually appears (`image-worker-mcp`, ×87,6). The criterion is
**response tokens**, non-types of protocol.

### 7.1 The deadlock of the 26 of 26: not inherited

**MEASURED.** The exact trigger —**the output route already exists**— returns the handle in **10,7 ms**. Two defenses, and the second one is the one worth:

1. `convert` does not block: the work runs in a thread and the event loop follows.
2. **All invocation goes through `filex/invocacion.ejecutar()`**, that builds the process with `stdin=DEVNULL` **before** is the defense that cannot be forgotten in a point of invocation **because there are no points of invocation:
   there's one**.

`filex/mcp.py` **it doesn't matter `subprocess`**.

### 7.2 Never `stderr` raw

`test_nunca_stderr_crudo` converts a file with PNG signature and body trash and checks that in the answer they do not appear `ffmpeg version`, `configuration:`,
`libavcodec`, `pip install`, `npm install` nor `traceback`. **Returns 49 tokens**, compared with the **884-1.228** of the three reference servers for the same type of fault. The answer carries `motivo`, the odd classification
`invocacion.Resultado` I was already separating `err`.

And the `except` general of the dispatcher returns **the kind of exception, not your message**: the message of an exception from Python can take a route.

---

## 8. Changes I ask in the core

**I haven't touched any of these files.** The first three are one problem —W9— and go together.

### 8.1 `filex/confinamiento.py` — close W9 in the LECTURA · **critical**

```diff
@@ class Confinamiento:
     def _lexico_ok(self, ruta: str) -> bool:
         """R1 + R17: todo lo que se puede decidir SIN tocar el disco, primero."""
         if not ruta or len(ruta) > MAX_LONGITUD:
             return False
         if ruta.count(os.sep) + (ruta.count(os.altsep) if os.altsep else 0) > MAX_COMPONENTES:
             return False
         if "\x00" in ruta:
             return False
+        # R12 sobre CADA COMPONENTE de la ruta, no solo sobre el nombre de
+        # salida. `nombre_seguro` está escrito y probado desde el hito 1 y no lo
+        # llamaba nadie más que `pruebas/test_hito1.py`: W9 —el único de los 29
+        # vectores que la referencia oficial concede— estaba abierto aquí.
+        # MEDIDO (`bench/salidas-hito4/h4_ads_w9.json`): `inspect` devolvía 72 B
+        # de `dentro.png:oculto`, bytes distintos de los del fichero validado.
+        resto = os.path.splitdrive(os.path.abspath(ruta))[1]
+        if os.altsep:
+            resto = resto.replace(os.altsep, os.sep)
+        for comp in resto.split(os.sep):
+            if comp in ("", ".", ".."):
+                continue
+            if not nombre_seguro(comp):
+                return False
         return True
```

### 8.2 `filex/nucleo.py` — close W9 in the field of · **critical**

The previous patch **it's not enough**: `_resolver` validates the *directory* of destination and
**the name of the output file no one looks at it** (row `media_correccion` of
`h4_ads_w9.json`).

```diff
@@ class FileX:
     def _resolver(self, entrada: str, salida: str) -> tuple[str, str]:
+        # R12 sobre el NOMBRE DE SALIDA. Sin esto se escriben 94 B en el flujo
+        # alternativo de un fichero ajeno con `veredicto: ok`, y el contenido
+        # visible de la víctima queda intacto: nadie lo nota.
+        from .confinamiento import nombre_seguro
+        if not nombre_seguro(os.path.basename(os.path.abspath(salida))):
+            raise Denegado()
         if self.confinamiento is None:
             return os.path.abspath(entrada), os.path.abspath(salida)
```

**MEASURED with the two patches applied in memory** (`h4_ads_w9.py`): denied reading, denied writing, no ADS on disk, the two legitimate controls intact, and **`pruebas/test_hito1.py` + `pruebas/test_hito4.py` = 61 tests, 0 failures, 0 errors**.

### 8.3 `pruebas/test_hito4.py` — remove the `@unittest.expectedFailure`

When implemented 8.1 and 8.2, the two tests `W9_FlujosAlternativos` they will give "unexpected success". It is the sign, not a failure.

### 8.4 `filex/invocacion.py` — that `job cancelar` I can kill the tree · **medium**

`PLAN-ORQUESTADOR.md` §5.3 asks for `job_cancel` **kill the process tree**, not that I mark a state `ejecutar()` does not expose any asa from the `Popen`, so `job(accion="cancelar")` just stop the job **between steps**; the current step is added to your timeout. I ask for an optional parameter:

```diff
-def ejecutar(argv, *, timeout=TIMEOUT_POR_DEFECTO, cwd=None, entorno=None) -> Resultado:
+def ejecutar(argv, *, timeout=TIMEOUT_POR_DEFECTO, cwd=None, entorno=None,
+             al_arrancar=None) -> Resultado:
@@
     proc = subprocess.Popen(...)
+    if al_arrancar is not None:
+        # Le entrega el proceso a quien lo lanzó para que pueda matarlo. Sigue
+        # siendo el ÚNICO punto de invocación: no se abre una segunda vía.
+        al_arrancar(proc)
```

and that `FileX.convertir` I'll propose. **PENDING** measure how long it really takes a cancellation with and without this.

### 8.5 `filex/nucleo.py` — a `inspeccionar()` in the core · **bass**

Today `filex/mcp.py` compose `fx.confinamiento.resolver(...)` +
`contrato.verificador().sondear_en_proceso(...)` for `inspect`. Use the core pieces and do not duplicate any preached, but **the composition lives on the surface**, and the watcher and the HTTP API will need it the same. Pido
`FileX.inspeccionar(ruta) -> dict` with that exact body, so that the four surfaces also share this.

### 8.6 `filex/nucleo.py` — that `convertir()` distinguishes “there is no way” from “deniated computer”» · **bass**

`convert` already rejects in the act the impossible because `planificar()` but validation of routes only occurs within `convertir()`, already in the thread, so a route denied **spends a `job_id`**. A `FileX.validar(entrada, salida)` public — or `_resolver` stop being private—it would also allow it to be rejected in the act, with the same opaque message.

---

## 9. Cold Start: Prediction Fails, and Not For What It Was Thought—Finding 8

**MEASURED** (`h4_arranque.json`), n=9 with warming, raw JSON-RPC on stdio to keep the customer's startup from the account:

| | median |
|---|---:|
| `initialize` response | **1.881,8 ms** |
| `tools/list` response | **1.884,1 ms** |

`RESULTADOS-MCP.md` §9.2((c) predicted *«a FileX that delegates in FFmpeg and ImageMagick natives will start in ~1 s»*. **Are 1,9 s: prediction fails ×1,9.**

But **the mechanism that the paragraph stated was CONFIRMED and sharpened**: *«does not correlate with the size of the catalog, but with what the server imports»*.
The breakdown:

| Part | ms | % |
|---|---:|---:|
| **`import mcp` (SDK)** | **1.601** | **85 %** |
| `FileX()` — engine probing | 524 | 28 % |
| `import filex` | 18 | 1 % |
| **`tools/list` on `initialize`** | **+2,3** | **0,1 %** |

- **What matters is the SDK, not the engines.** It's the part that a MCP server can't help.
- **`tools/list` costs 2,3 ms**: the catalogue, with 5 tools and tools 1.605 tokens,
  **it does not weigh in the start**. Second independent argument that the budget §3 it's not a latency problem.
- **The engine probe does not grow with the registration:** 539 ms with 3 engines and motors
  **524 ms with 6**, after that K1 add LibreOffice, Pandoc and Calibre.

Context of the sector: `ffmpeg-mcp-lite` 6.689 ms in cold / 817 warm ·
`docling-mcp` ~6.000 · `markitdown-mcp` 3.413 · `image-worker-mcp` 2.620 ·
**FileX 1.882** · `video-audio-mcp` 1.202. **FileX is the second fastest of the six.**

---

## 10. Compatibility of eras: §5.3 confirmed

**MEASURED.** The probe ran with a **client `mcp 1.29.0`** (`.venv-mcp-lite`) against the **server `mcp 2.0.0`** (`.venv-mcp-filex`): **12 of 12 correct calls, zero protocol errors**. And the 15 against executions **Claude Code 2.1.239** they worked the same way.

> *«Building on `mcp>=2.0.0` it's the right thing to do right because it negotiates down»* — confirmed with two clients of two different eras.

**A venv per server**, as the pitfall commands, not 14: `.venv-mcp-filex` it's own, with `mcp 2.0.0` + `tiktoken` + `pytest`. **Nothing was installed in the
`.venv-ai`, `.venv-paddle`, `.venv-mcp-md` nor `.venv-marker`.**

**Operating notice is reproduced, and with a useful nuance.** After adding `filex` to the `.mcp.json` of the project:

```
markitdown: ... - ✔ Connected
docling:    ... - ✔ Connected
filex:      ... - ⏸ Pending approval (run `claude` to approve)
```

> **The "Pending approval" is the NEW server, not the entire file.** The two that were already approved **continued to be connected**. That's a warning
> `bench/mcp-cabos-sueltos.md` §1.6: a `filex init` that writes the `.mcp.json`
> **leaves YOUR server connected** —an interactive human step is needed—but
> **it doesn't break the ones that were already**.

---

## 11. On `PRUEBAS-MCP-REFS.md` — finding 10

He gave me up like *«transfer document 19 August... recovered today from a few branches wiped out and no one has used it yet»*, and as “half of the commission».

**It's not, and it's good for you to tell so that no one can spend time on it again.** Your successor says it on his sixth line:

> `RESULTADOS-MCP.md:6` — *«This document **replaces `PRUEBAS-MCP-REFS.md`**, that was the specification of the slope. Here are the answers.»*

Yours **six cross-cutting questions** (§4) are **the six closed** in
`RESULTADOS-MCP.md` §2, and its two phases are executed: the phase 1 produced
`analysis/00-mcp-filesystem.md` and `00-mcp-multimedia.md`, consolidated in
`00-mcp-componentes.md` (**90 components with veredicto**); the phase 2 produced
`bench/mcp-refs-multimedia.md` and `bench/mcp-refs-confinamiento.md`.

**All yours is still useful, and I've used it:**

- **§7.2 and §7.3** — the rules of work: `.mcp.json` **project only**, and
  **a venv per Python server**. Applied both.
- **§5, phase 2** — *«measuring `tiktoken` how many tokens returns each tool»*. It's the method of §7.
- **§2** — his self-correction (*«the defense I said I had to invent, it already exists»*). It's the genealogy of the 18 rules of confinement.

**Recommendation for the consolidation:** give it to him `PRUEBAS-MCP-REFS.md` a header of “SUPERSED BY `RESULTADOS-MCP.md`, it is preserved as an intellectual story", just as it was done with `analysis/OCRmyPDF.md`. Without it, the document is read as work pending and **today they have re-signed it as such**.

---

## 12. What changes in the master documents (for whom it consolidates) — **I don't touch it**)

| # | Document and site | What do you say today | What's the status of this report |
|---|---|---|---|
| 1 | `PLAN-ORQUESTADOR.md` §4.4 and §7 milestone 4; `RESULTADOS-MCP.md` §4: **≤1.200 tokens** for **four** tools | Budget and number | **Neither of us is achievable with the coverage rules.** Are **five** tools (§2) and **1.605 tokens**; with four 1.452. `description` per parameter costs **460** and the `enum` **337**. **What's left is the NOMBRES budget: 6 tokens** (§3) |
| 2 | `PLAN-ORQUESTADOR.md` §4.4: *«`list_targets` is the security mechanism»* | Deducted from `saturacion` | **MATIZED FOR EXECUTION (§4.2):** 15/15 right, but `list_targets` he acted on it **6 of 9**; in 2 was the **synchronous rejection of `convert`** and in 1 he's done the **`enum`**. The mechanism is **the coverage declared in its three forms** |
| 3 | `bench/mcp-cabos-2.md` §4 / `RESULTADOS-MCP.md` §4, re-acquisition box | Measured difference 2.1.238 with probe catalogues | **CONFIRMED AND Reinforced (§4.3):** 2.1.239, real server, real catalog, **15/15 with `ToolSearch`** and the literal trace of the mechanism |
| 4 | `RESULTADOS-MCP.md` §10 R12 / §5: W9 as a default of a server **amateur** | «W9 granted access to an ADS» | **W9 He's a bird in the middle of the night (§5).** Reads 72 B and write 94 B by ADS with `veredicto: ok`. `nombre_seguro()` just call it a test §8 |
| 5 | `bench/mcp-cabos-2.md` §5.3 / `RESULTADOS-MCP.md` §10 R8: `inspect` **0,04–0,06 ms**, staging **30× to 3.000×** | Medy «Open + read 64 KiB» | **The `inspect` real cost 0,21–0,59 ms** and the margin is **2,0× to 284×** (§6.4). **The exemption does not change; its number does** |
| 6 | `filex/confinamiento.py:19`: equivalence of latency R4 **PENDING** | Earring declared in the code | **CLOSED (§6.1):** reason **1,016** with n=201, same verbatim message |
| 7 | `RESULTADOS-MCP.md` §9.2(c): start **«~1 s»** | Prediction | **1.882 ms (§9), ×1,9.** But your mechanism is confirmed: **1.601 ms are `import mcp`** and `tools/list` costs **2,3 ms** |
| 8 | `RESULTADOS-MCP.md` §10 R13 and `PLAN-ORQUESTADOR.md` §4.6: roots as a canonical mechanism | Current | **`roots` it's overturned 2026-07-28 (SEP-2577)** (§6.3). It works today because the client negotiates `2025-11-25`. **The white list of the server is the one that does not expire** |
| 9 | `bench/mcp-cabos-sueltos.md` §1.6: change the `.mcp.json` leaves the “server” pending | No need to tie up | **It's the NEW server, not the file** (§10): the approved ones are still connected |
| 10 | `PRUEBAS-MCP-REFS.md`, without state header | It reads as a work pending | **He's fully answered by `RESULTADOS-MCP.md`** (§11). Needs a header of "SUPERSED» |

---

## 13. What's left of the PENDING

| Pending | Why it matters |
|---|---|
| **Apply the diff of W9 (§8.1 and §8.2)** | It is an open security failure, with the two directions reproduced. The patch is tested and does not break anything |
| **Repeat §4 with Sonnet and with n≥10** | `saturacion` he measured Sonnet's fault **more** (17 % vs 15 %) with a scuetool catalogue=3 and a model, «0 %» it's not distinguished from «5 %» |
| **What replaces you with `roots` in the protocol 2026-07-28** | R13 I haven't investigated him |
| **`job cancelar` to kill the process tree** | Today just stops between steps (§8.4). The current step is tied up by your timeout |
| **The root cache invalidated by a REAL emission** | Inherited from `bench/mcp-cabos-2.md` §2: in headless there is no way to change the roots at half a session |
| **Measure the catalogue with the complete record of the milestone 5** | With 6 engines 1.605 tok. With Gotenberg and the IA sidecar, the `enum` grow: **you have to re-measure the curve, not extrapolate it** |
| **A test of automatic subsumption** | `PLAN-ORQUESTADOR.md` §4.4 proposed (*if the A scheme is strict subset of B, A leftover*). With five tools it is checked in the eye; more, not |
| **Real power before `Resolve(ListRoots)` double** | The body is written idempotent to the root line, but **no customer has exercised that shoots him**: Claude Code uses classic track today |
| **The cost of `convert` with a route denied** | A gastt `job_id` because validation lives inside the thread (§8.6) |

---

## 14. Evidence Index

Everything in `bench/salidas-hito4/`, with its `MANIFIESTO.md`: **7 test harnesses, 7 JSON results, 15 traces `stream-json`, 628 KB, all text.** No versioned binary output.
