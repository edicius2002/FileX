# MCP reference server evaluation

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/RESULTADOS-MCP.md)

20 August 2026, revised at 03:30 on 21 August. This evaluation answers the six questions in the [original test plan](PRUEBAS-MCP-REFS.md). The code review and execution phases are complete. [Integration checks](bench/mcp-cabos-sueltos.md) and [tool saturation tests](bench/saturacion-herramientas.md) cover the third phase. They resolve five of the six items from §13 and add §§9.4 and 12.1.

**Evidence.** MEASURED findings have data in `bench/salidas-mcp-refs/`. PENDING items still require verification.

**Historical references.** The reports refer to the original test plan where they correct its claims. Its old revision `23b8d3c` became unreachable after the `ccb/w1..w3` branches were removed. It does not appear in the 31 August history rewrite map. See pitfall 115 in [the engineering notes](CLAUDE.md). To retrieve the earliest surviving version, run `git show dcd4057:PRUEBAS-MCP-REFS.md`. Corrections appear in §12.7 and [the MCP component review](analysis/00-mcp-componentes.md) §3.6.

## 0. Procedure

Six repositories, three work lanes, three reports:

| Lane | What | Delivery |
|---|---|---|
| **Consolidation** | The 146 KB of `00-mcp-filesystem.md` and `00-mcp-multimedia.md` reduced to one table per piece | `analysis/00-mcp-componentes.md` |
| **Multimedia** | `video-audio-mcp`, `ffmpeg-mcp-lite`, `image-worker-mcp` of the corpus | `bench/mcp-refs-multimedia.md` |
| **Confidence** | `servers/src/filesystem` and `kordoc` attacked and measured | `bench/mcp-refs-confinamiento.md` |

**Test harness:** `bench/scripts/mcp_probe_bin.py`, derivatives `bench/salidas-mcp/mcp_probe.py` (which is preserved intact as evidence of what is measured in the documentary phase). It measures cold start, catalog cost in tokens, and by call: latency, `isError`, and the breakdown of the answer in text / binary / bytes, with a pattern verdict.

**Cross Validation of harness (MEASURED):** # Smiling # `markitdown-mcp` with `corpus/pdf/tipico_texto.pdf` returns **56 tokens**, the same number recorded in `bench/mcp-ergonomia.md` §2.1 in the previous phase. New figures are comparable to old ones.

---

## 1. The short answer

> **The handle wins, and now it's measured in binary.** Costs **32-72 tokens, regardless of file size**: a MP4 of 15,5 MB returns 32 tokens, just like a PNG 316 bytes.
>
> **But the opposite pattern exists and no one was watching it.** `image-worker-mcp` returns the entire image with a boolean, **as base64 inside a `TextContent`** — invisible for any written rule on protocol content types.
>
> **And the official reference of confinement resists**: 28 of 29 denegated vectors. Your virtue is a detail of order that is copied on one line; your failures are fixed on another.

---

## 2. The six cross-cutting questions, answered

### Question 1 — What is returned after converting a binary? · **CLOSED**

**MEASURED.** None of the three emits `ImageContent`, `AudioContent` nor `BlobResourceContents`. All three return text with a route.

**The asa is cheap and constant:**

| Input | Server | Answer |
|---|---|---:|
| `tipico.mp4` — 15,5 MB | `video-audio-mcp` | **32 tokens** |
| `tipico.mp4` — 15,5 MB | `ffmpeg-mcp-lite` | **34 tokens** |
| `trivial.png` — 316 B | `image-worker-mcp` | **72 tokens** |

Five orders of magnitude of variation in the input produce **×2,25** in the cost of the answer, and that variation is due to the length of the route, not to the file. **It is the property that makes FileX design viable.**

### Question 2 — How many tools saturate the model? · **CLOSED on 21/08/2026, and the answer is “nothing, in this range»**

**MEASURED** with **540 independent executions** (`bench/saturacion-herramientas.md`): Haiku 4.5 ×10 repetitions and Sonnet 4.5 ×5, on 12 tasks in four strata and three catalogues, with `claude -p` in the new process, `--tools ""` (no internal tool) and a probe server that serves the catalogs **exact** captured from real and **no running FFmpeg**.

| | **A · 27 tools.** (7.886 tok) | **C · 14 tools.** (4.749 tok) | **B · 8 tools.** (2.306 tok) |
|---|---:|---:|---:|
| Haiku — strict / permissive success | 93 % / **100 %** | 100 % / 100 % | 82 % / **85 %** |
| Haiku — **choice pitfall** | **0 %** | 0 % | **15 %** |
| Sonnet — strict / permissive right | 90 % / **98 %** | 93 % / 93 % | 68 % / **77 %** |
| Sonnet — **choice pitfall** | **2 %** | 7 % | **17 %** |

> **The catalogue of 27 he didn't choose worse than the one he chose 8. He chose better**, p < 0,001 in the two models (exact bilateral, permissive match). And the clean contrast **A (27) vs. C (14 = Unless 13 subsumed, same author and same style)** does not show any difference once the only task whose correction key was a disputed trial of the author is removed: **100 % vs 100 %** in the two models.

**Three consequences, all MDDs:**

1. **FileX's four tool target is supported, but SOLO for cost.** The second independent argument that was sought — the behavioral— **does not exist**.
2. **The catalogue is paid in each turn: ×2,0–2,6.** 7.886 tokens catalogue → **≈19.000–23.600 tokens of entry on request** simple; 2.306 → ≈8.800. The typical exchange was **2,1 shifts**. **The budget ≤1.200 tokens of §4 are ≈2.400–3.100 on request.**
3. **The risk goes in the opposite direction: a too spity catalog produces SILENT SILENCES.** See §3.5 of the report and §13 of this document.

**The strongest structural prediction of the project was not fulfilled.** `bench/mcp-refs-multimedia.md` §5.2 declared `set_audio_bitrate` / `set_video_audio_track_bitrate` «the worst pair of the catalogue — almost identical names, similar descriptions 0,88, and the wrongness is not mistaken—. **Matched 30 of 30**, with track and without it. **The lexic ambiguity of a catalog is an indicator of poor interface hygiene, not a predictor of choice errors**, and this report is the evidence that we must not confuse both things.

**What does NOT prove, said by the report itself (§6.3, §8):** nothing about it 60 or 200 tools, or on several MCP servers at the same time, or on models of other families or small premises=120 per cell **does not detect falls 2-3 points**: «no difference was detected with this power” is not “no difference”. And it is not “no different” **temperature is not fixed from CLI**: is the most serious limitation of the instrument and only is arranged with an API key, which does not exist in this machine. **PENDING.**

### Question 3 — How the domain is grouped? · **CLOSED, with the winner**

**MEASURED.** `ffmpeg-mcp-lite` covers the same domain with **8 tools in 2.322 tokens** compared with the **27 in 7.964** of `video-audio-mcp`. A file by low tool `tools/`, explicit record in an `server.py` of 29 lines, grouped **by intention of the user** (convert, compress, trim, extract, unite) and not by FFmpeg parameter. **It's the way FileX needs.**

Separation `services/` compared with `tools/` of `image-worker-mcp` **it wasn't what it looked like**: `services/` are backends up to the cloud, not logic of conversion.

### Question 4 — How the file system is confined? · **CLOSED** — see §5

### Question 5 — What error message arrives at the model? · **CLOSED, and the result is unanimous and bad** — see §6

### Question 6 — You can return an image as a content? · **CLOSED: There is no threshold worthwhile**

It was the only one unprecedented in code reading, and the reason for the commission. **MEASURED: 0,93 tokens by byte depart** (average of three samples: 0,887 · 0,903 · 0,999).

| Size | You take it if it's injected | % from a window 200 K |
|---|---:|---:|
| 1 KB (iron)) | ~950 tok | 0,5 % |
| 10 KB (PNG small) | ~9.500 tok | 4,8 % |
| 100 KB (normal JPEG)) | ~95.000 tok | **48 %** |
| 15,5 MB (`tipico.mp4`) | ~14.400.000 tok | **×72 the whole window** |

**The profitability point is in 1-2 KB** — below the size of an icon. A miniature of 10 KB costs **132 times** more than return your route.

> **There is no “except images below N KB”. FileX tools signature does not change.**

#### Precision 21/08/2026: the 0,93 tok/B are from UNA of the two tracks — MEASURED

`bench/mcp-cabos-sueltos.md` §1.3 measured the other against the real client. **A `ImageContent` native does not cost byte: it costs by pixel.**

| Via | `tipico.png` (42.855 B, 1920×1080) |
|---|---:|
| base64 inside a `TextContent` (0,93 tok/B) — the **covert content** of §3 | ~39.855 tok |
| **`ImageContent` native (MEASURED en A/B, `cache_creation_input_tokens`)** | **~2.814 tok** |
| asa (rut + metadata) | **32-72 tok** |

The prediction of the cost model per pixel `w×h/750` gives **2.765** for 1920×1080: and a PNG of **1×1** the model received a vision API error marker (`invalid_request_error: Could not process image`), **no** a base chain64: the block was routed **as image**.

> **The conclusion does not change, it is reinforced in the right place.** The `ImageContent` native **×14 cheaper** that the undercover antipatron and yet **×39 to ×88 more expensive than returning the route**. **There is still no threshold that justifies returning the image**, and it remains true that the operational criterion should be **response tokens**: it's the only thing that captures the two tracks.

---

## 3. The main finding: CONTAINED

`image-worker-mcp` has a parameter that no MCP documentary had (`src/tools/sharp.ts:56`):

```ts
outputImage: z.boolean().optional().default(false)
  .describe("Whether to include the base64-encoded image in the output response"),
```

And the answer is built like this (`sharp.ts:262-283`):

```ts
return { content: [{ type: 'text', text: JSON.stringify({
    ...(this.args.outputImage ? { image: outputBase64 } : {}),
    format, width, height, size, savedTo, source }, null, 2) }] };
```

**The binary doesn't travel as `ImageContent`. Travel as base64 within a JSON string within a `TextContent`.**

| Input | Output | `outputImage=false` | `outputImage=true` | Multiplicator |
|---|---:|---:|---:|---:|
| `trivial.png` (316 B) | 1.214 B | 72 tok | **1.213 tok** | ×16,8 |
| `tipico.jpg` → webp | 3.564 B | 72 tok | **3.218 tok** | ×44,7 |
| `tipico.jpg` → png | 7.008 B | 71 tok | **6.218 tok** | **×87,6** |

### Why this matters more than the number

The harness classified these answers as `PROSA` and — in one case—as **`ASA`**, the pattern that FileX considers *correct*, because JSON includes a field `savedTo` with a route. `tokens_binario` and `bytes_binario` they're out **0**, that is the right thing according to the protocol `tokens_texto = 6.218` delated what happened.

> **A response from 6.218 tokens with an entire image inside it was labeled as the good pattern.**

**Consequences for FileX (MEASURED):** a reviewer — human or automatic — that audits a MCP `ImageContent` **don't detect this antipatron**. The rule should be drafted **response tokens**, which is observable and what is paid, not on the types of content of the protocol.

*(The harness corrected the 20/08 at 22:03: `_base64_dentro_del_texto()` detects base-strips64 ≥512 characters within text and separate account. It is after all measurements of this document and does not affect any number.)*

---

## 4. Catalogs: what a server costs before doing anything

**MEASURED** with `tiktoken`/`o200k_base`:

| Server | Tools. | `tokens_catalogo` | tok/herr. | Notified | Cold opening |
|---|---:|---:|---:|---:|---:|
| **`video-audio-mcp`** | **27** | **7.964** | 295 | **0** | 1.202 ms |
| `kordoc` | 15 | 7.759 | 517 | **0** | — |
| *`docling-mcp`* (already measured) | *19* | *5.280* | *278* | *yes* | *~6.000 ms* |
| `servers/filesystem` | 14 | 3.360 | 240 | **14/14** | — |
| `ffmpeg-mcp-lite` | 8 | 2.322 | 290 | **0** | 6.689 / **817** ms |
| `image-worker-mcp` | 2 | 1.177 | **589** | **0** | 2.620 ms |
| *`docling-mcp --conversion`* | *3* | *880* | *293* | *yes* | *1.800 ms* |
| *`markitdown-mcp`* (already measured) | *1* | *79* | *79* | *0* | *3.413 ms* |

**The roof of the sector are 7.964 tokens** — a 51 % more than docling-mcp and ×101 markitdown ~4 % from a window 200 K consumed permanently by a server that has not yet done anything.

### What kills the rule of "pouch tools"»

**MEASURED: the cost per tool varies ×11**, of 79 tokens (`markitdown.convert_to_markdown`) to **875** (`image-worker.resize_image`). That tool, **she's all alone**, cost almost the same as the three of the group `conversion` of docling together (875 compared with 880).

The cause is the **surface of parameters**, not the number of tools: `resize_image` declares **25 parameters, the 25 with description**.

> The four tools planned for FileX (`convert`, `inspect`, `list_targets`, `batch`) can cost **300 or 3.500 tokens** according to how their parameters are declared. **The budget is set in catalog tokens, not in number of tools.** Proposal: ≤1.200 tokens for four.

### The multiplier that was missing from the budget: ×2,0–2,6 — MEASURED (21/08/2026), **RE-Outdoor 22/08/2026**

`bench/saturacion-herramientas.md` §3.6 he measured what really cost a catalog, and **is not its size: it is its size per turn.**

| Model | Registry | `tokens_catalogo` | **Tokens of entry on request** | Middle shifts |
|---|---|---:|---:|---:|
| Sonnet | A (27) | 7.886 | **23.583** | 2,12 |
| Sonnet | C (14) | 4.749 | **15.734** | 2,18 |
| Sonnet | B (8) | 2.306 | **8.826** | 2,23 |
| Haiku | A (27) | 7.886 | **19.182** | 2,08 |
| Haiku | C (14) | 4.749 | **12.869** | 2,08 |
| Haiku | B (8) | 2.306 | **8.264** | 2,17 |

> **The rule of ≤1.200 tokens is confirmed and added the missing figure: a catalogue of 1.200 tokens will cost ≈2.400–3.100 tokens of entry on simple request.** That one, and not 1.200, is the number to be compared to the rest of the context budget.
>
> **⚠ Update of the 04/09/2026: the actual catalogue is already passed from the limit, and the limit survives as hygiene, not as a budget.** FileX catalogue goes by **1 650 tokens** and **grows with the record** —≈2,6 tokens by edge: 215 to 232 edges moved him from 1 605 to 1 650—, so a fixed roof 1.200 is not a restriction that the project can meet while continuing to add conversions. **What is retained from the rule is the discipline of short names and descriptions; what is withdrawn is to treat it as a budget.** See `CLAUDE.md` §5.
>
> *(Haiku's figures for B are affected by an unequal cast of cache successes between concurrent executions; Sonnet's are clean. The report's own account gives 7.886 and 2.306 compared with the 7.964 and 2.322 published here: **1 % below**, for a serialization detail, and **the ratio between catalogues is the same**.)*

> ### ⚠️ Re-accused: that one ×2,0–2,6 it's from the **regimen anxious**, and the actual deployment of FileX is not on it — MEASURED (`bench/mcp-cabos-2.md` §4)
>
> The figures above were measured with `--tools ""` and few tools. **In a normal session of Claude Code, where the FileX server coexists with the ~15 internal tools, the catalogue comes DIFERIDO: only the names.**
>
> Two catalogues with **the same 6 names and schemes** and descriptions that differ in ~3.300 tokens:
>
> | Status | Internal tools | Registry | **Total inbound (tok)** |
> |---|---|---|---:|
> | `pmin_pesado_deftools` | **yes** (real session) | heavy | **26.941** |
> | `pmin_ligero_deftools` | **yes** (real session) | light | **26.941** |
> | `pmin_pesado_notools` | no (`--tools ""`) | heavy | 11.188 |
> | `pmin_ligero_notools` | no (`--tools ""`) | light | 7.890 |
>
> **26.941 = 26.941.** The ~3.300 tokens of descriptions **they don't get to the context**. And the model says it with all the letters: *«system-reminder explicitly indicates that "Their schemas are NOT loaded", so I only see the names»*. With `--tools ""` yes, it hits the entire heavy description.
>
> **Three nuances for not over-cut:**
> - **Cost is not zero.** The **names** they inject in every shift, and there's a `tools/list` what comes out of the hot road is the **body** —descriptions and schemes—which is just what the budget was about. **The ≤ 1.200 tokens is still worth as a NOMBRES hygiene**, not as multiplier per turn.
> - **It's UNA version behavior** (Claude Code 2.1.238) and depends on the number **total** session tools, not just FileX tools. With **40** tools and tools `--tools ""` the catalogue already comes out **truncated**, not deferred. **The anxious burden is a small catalog regime.** If someone connects only FileX with `--tools ""`, I'd go back to him: **design should not bet everything to the differentiation**.
> - **The other face doesn't change:** a catalog too much spit produces **silent failures (15–17 %)**. The difference abarates the large catalog; **no** rehabilitates cut the coverage `convert`.

### The third uncomfortable data, and it's new: **0 of 193 parameters bears description** — MEASURED

`bench/saturacion-herramientas.md` §5.4, determinist and modelless: **102 parameters `video-audio-mcp`, the 63 of its reduced version and 28 of `ffmpeg-mcp-lite`, none of them `description` in his JSON Schema.** Just one `title` autogenerate (`"input_audio_path"` → `"Input Audio Path"`), that adds nothing. **FastMCP derives the outline of the type annotations and leaves all semantics in the prose of docstring.**

That makes a partial defect in total: `add_b_roll` declares as a compulsory `array` of `object` with `additionalProperties: true` **without a single key**, and his description says *«Args listed in previous messages»*. **Between schema and description, the information available to build the call is zero.**

> **For FileX is undeniable: each parameter carries its `description` in the scheme** (`Field(description=…)` or equivalent), including `enum` generated from the registry.

### Two uncomfortable data

- **Zero annotations on the three multimedia servers.** Of the five MCP conversion probes throughout the project, **just docling anota**. If FileX scores, it is a real differential advantage, not an alignment with the standard.
- **`outputSchema` present does not mean output contract.** `video-audio-mcp` and `ffmpeg-mcp-lite` declare them in the 35 tools, but it generates them FastMCP from `-> str` of the firm **one by one 35, without a single exception**, everybody says the same thing: *«returns a chain»*. No format, no route, no mistake. **Catalogue Cost without information.**

### Subsumption: the 39,7 % of the left catalogue

**MEASURED.** Of the 27 tools for `video-audio-mcp`, **13 are particular cases of 2**. Five names start by `set_video_audio_track_…` and compete in the model's decision space when `convert_video_properties` (`server.py:114`) it's all covered.

Three tools describe their arguments as *«Args listed in PRD»* or *«previous messages»* — documents that the model cannot see.

> **Automatic Proposing Test for FileX:** if the A tool scheme is a strict B subset with the same semantics, A leftover.

---

## 5. Confinement: The official reference resists

### The result

**MEASURED. 28 of 29 vectors denied** against `servers/src/filesystem`: the 8 of relative journey, the 6 absolute route, the 3 deceptive prefix and 4 of symlink/junction.

**The only one granted: alternative data flows.** `«raíz»\dentro.txt:oculto` back `ADS_OCULTO_DENTRO_777` with `isError=false`. Are **bytes other than those of the file that was validated**, inside the allowed root. In a converter that means to convert something that is not what the user believes.

**Five false negatives** denying legitimate routes: tiny, prefixed `\\?\`, short name 8.3, `/d/…` and `/mnt/d/…`. The last two show that `convertToWindowsPath` and `normalizePath` are **dead code** — `validatePath` decide `isAbsolute` before I call them.

### The oracle of existence: refuted outside, confirmed inside

**MEASURED.** Outside the root, “there is but forbidden” and “not exists” give **same message word by word** and the same latency (1,4 compared with 1,9 ms). `D:\Windows\win.ini` (which does not exist in this machine) returns a message identical to that of `C:\Windows\win.ini` (that does exist). **Zero bits of new information.**

The reason is design, and it's the best thing that you have the reference (`lib.ts:107-111`):

```js
// Security: Check if path is within allowed directories before any file operations
const isAllowed = isPathWithinAllowedDirectories(normalizedRequested, allowedDirectories);
```

**The preached is lexicon and runs before playing the album.** If the route falls out, the server never asks the file system, so it can't filter what it doesn't know.

**Inside** of the root is an oracle: content / `ENOENT` / `Parent directory does not exist` / `EISDIR` four distinguished answers `filesystem` it makes no difference —`list_directory` it's free—; **for FileX may not give**, because it does not list and the error would become the list.

This **partially refute** `analysis/00-mcp-filesystem.md` §A.4, that gave him by oracle without a nuance.

### What does leak

1. **The complete white list**, in the three messages of denial (`lib.ts:110,119,131`).
2. **The route solved from outside the sandbox** when there's a link: `… symlink target outside allowed directories: C:\Windows\win.ini not in «raíz»`. The agent learns **geography of the host's disk** that's the worst of the three and the easiest to fix.
3. **Lots amplification:** `read_multiple_files` with 6 routes back `isError=false` and **six** messages of denial with repeated white list six times — **419 tokens to say nothing**.

### TOCTOU: not reproduced

**MEASURED, and correct the code analysis:**

- **Refuted custom vector.** A link created *after* from the start of the server is detected: `realpath` in the race **every call**. What is solved when booting is the white list, and for usability, not for security.
- **The real race: 0 leaks in 52.800 calls**, and not with the window on purpose (`UV_THREADPOOL_SIZE=1`, 96 is not “only wins forcing it”: it does not win.
- **The tests of the repo that "demonstrate" the race don't call `validatePath`** — use the lexicon preaching and read the original route. It is the reason why code reading believed the opposite.

**PENDING in Linux.** In Windows the 79 % of the `symlink` the attacker failed by file block, which sessages the result in favor of the server.

### `kordoc`: the same problem solved backwards

**MEASURED.** Is a **oracle complete above all the disk**: ((b) and (c) give different messages even outside `KORDOC_ROOT`, because `safePath` does `realpathSync` **before** of `assertWithinRoot` — the reverse order to `filesystem`.

> The two implementations exist, the experiment confronted them, and **the order is the only difference**.

### And the most transferable finding: CLI and MCP divergen in security

**MEASURED.** `KORDOC_ROOT` **only applies the MCP surface**. `src/cli.ts` it doesn't matter `safePath` nor `assertWithinRoot`, and the CLI read a file completely out of the root with `exit=0`.

**FileX is going to have four surfaces** — CLI, MCP, watcher and API HTTP — on the same core. And watcher follows external routes, so it is as exposed as the MCP.

By the way, this **kills an optimistic estimate**: the figure that “the MCP layer costs like the CLI because they share core” came out of kordoc, and here **they don't share it**.

---

## 6. Errors: What message comes to the model

**The result is unanimous and bad.**

| Antipatron | Where | Cost |
|---|---|---|
| `stderr` FFmpeg raw resented to the model | `ffmpeg-mcp-lite`, `video-audio-mcp` | 884-1.228 tokens, almost all compilation banner |
| **`isError: false` in all judgements** | `video-audio-mcp`, the 4 cases | The agent only distinguishes success from failure by seeking the word "Error" within a sentence |
| The error names the command that installs it | `kordoc` (3 sites), `docling-mcp` | Directs the following action of the agent |

### The best lesson in the lane, and it's positive

**MEASURED:** the best mistake of the whole project is produced by the `enum` of Zod `image-worker-mcp`: **108 tokens that list the 4 valid formats**, compared with the **1.228 tokens** of `ffmpeg-mcp-lite` for the same failure, which do not say which are accepted.

Confirms the rule of the second time and in another ecosystem `mcp-ergonomia.md` §4.1: **the error must list valid alternatives.**

And the way to copy for the rest is `describeError` of kordoc (`src/mcp.ts:84-100`): map **error code → fixed and actionable phrase, without the route**, with the code traveling **inside** of the exception.

> **Warning:** your messages are written **in Korean**, and its `classifyError` (`utils.ts:166-181`) by comparing Korean message subchains instead of looking `err.code`. **The form is copied, not the content**, and the code goes within the exception, not deduced from the text.

---

## 7. What expands the verification contract

**MEASURED, and that's what changes the plan most.** 14 of 15 the magic bytes checks passed through `image-worker-mcp` he lied about something else: **only a change in format**, redimensioned in silence.

| Input | Original | Canvas delivered | **Actual Contents** | What happened |
|---|---|---|---|---|
| `tipico.jpg` | 1920×1080 | 800×600 | **800×450** | reduced ×2,4 **+ black bars** of 75 px |
| `trivial.png` | 64×64 | 800×600 | **624×600** | **expanded ×9,75** + sidebars |

The answer says `"width": 800, "height": 600`. That's it **the canvas**, not the image: `sharp.ts:157-170` — if they don't pass `width` nor `height`, the redimension is not omitted; they are applied `DEFAULT_WIDTH=800`, `DEFAULT_HEIGHT=600` and `fit='contain'`.

**A file 316 bytes and 64×64 it's back as 1.214 bytes and 800×600, with the 40 % of the surface in black bars, presented as a correct format conversion.**

> The contract `PLAN-ORQUESTADOR.md` §4.2 checks actual signature, expected flows, and **properties declared against measures**. This case **passes all three**: the WebP is a valid WebP and its declared properties match the delivered.
>
> **A fourth point is missing: properties requested compared with obtained.** «I did not ask you to re-dimensionate" is a different condition of "the file is coherent with itself." And no unsolicited transformation can be applied by default.

He also stayed **a file 0 bytes per** (`vam_dead.gif`) that a verifier based on `exists()` I would have given it for good.

> ### A QUINTO point, measured from another lane 21/08 (`bench/aristas-nominales.md` §5.2)
>
> **There are engines that write out of fate, and one of them writes in `cwd` of the process.** Reproduced in a controlled manner with the exact invocation of ConvertX:
>
> | Command | Write in fate | Write down **also** |
> |---|---|---|
> | `ffmpeg -i trivial.mp4 DEST/t.mpd` | `t.mpd` (**1 234 B**) | **`init-stream0.m4s` (814 (b) and `chunk-stream0-00001.m4s` (528 447 B) at the WORKING DIRECTORY** |
> | `magick trivial.png -auto-orient DEST/u.html` | `u.html` (506 B) **and `u.png` (329 B)** | **`u_map.shtml` (98 B) at the WORKING DIRECTORY** |
>
> **The Arista `vídeo → mpd` delivery of a valid DASH manifest 1,2 KB that does not carry the content and passes the four points of the contract.** AND **an output can be several files**: return only the declared delivery a broken document, and a probe that judges **a** file can't see.
>
> **Fifth point: “Did the engine write anything out of the statement?»** It is implemented by listing the work directory before and after. **And it has a consequence of confinement, not just verification:** `RESULTADOS-MCP.md` §10 (R8, R16) and `PLAN-ORQUESTADOR.md` §4.6 design the staging **assuming the engine writes where it is told**. These two are not. → **rule R18: own and disposable work directory by conversion** (§10).

> ### The fifth point, IMPLEMENTED AND MEDIDED 21/08 at 14:00 (`bench/contrato-quinto-punto.md` §2, §3)
>
> **Costs 0,047 ms — the +11,0 % of the contract, which passes from the 0,032 % to the 0,036 % to convert—and enter the hot road. But only with R18:** without disposable work directory, about a real directory **1 000 files**, to think before and after it costs **3,66 ms, ×8,6 the entire contract**. **That makes it R18 hygiene requirement at cost** (§10).
>
> **Positive False on the gold standard: CERO** (39 orders removed in disposable directory). **AND 0 notices on the three legitimately multi-fichero outputs** —HLS, two sequences `%d`—, with the **failure maintained in the DASH even declaring `multifichero: true` on the order**, 'Cause their segments go to the `cwd` and not with the manifesto. **Declaring that an output is several files does not allow to write where it is.**
>
> **The trigger is the BICATION, not the casting of bytes:** a legitimate HLS manifest carries **the 0,0 % of the bytes** like the one `.mpd` broken, so a sized detector **would mark all streaming output as a failure**. The cast only decides the **severity**.
>
> > **And its honest cost is a change of nature, not of price: without census, 49 of the 53 outputs come down from `ok` to `ok_parcial`.** It's not a false positive: **point 5 is the first contract that is NOT verifiable after**, and that's an architectural argument — **verification has to live within the conversion.**
>
> **Cross-checking, from the rail of the edges: 0 leaks in 118 edges** with `cwd` disposable and listed before/after (`bench/invocacion-aristas.md` §7.4). **Do not refute the finding: confirms that it was specific.** The two cases of escape have destinations —`mpd`, `html`— that **do not appear among the nominal edges of that sample**, because they didn't fail: **they delivered an incomplete file**. **Fugue and failure are disjoined populations**, and that's why the four points and the judge of the edges don't see them.

> ### And a case that **none** point of contract catches — MEASURE (`bench/aristas-nominales.md` §8.2)
>
> **`resvg 0.46.0` returns `rc=0`, a valid signature PNG and exact geometry, and without a single letter** by rasterization a SVG with two text blocks: **0,00 % ink in the text band** compared with the 14,02 % of Inkscape and 15,07 % of `magick`. The only thing that can tell is in `stderr`. **It's the eighth verification fault of the catalog of `HUECOS.md` §1 and the first one that the contract does not catch:** the contract judges the **declaration** from the output, and **the content that disappears without leaving trace on any declared property is only seen comparing the output to the entrance** — I mean, in fidelity, not in the contract. **Delimits the differential 1; it doesn't invalidate.**
>
> **Update of the 21/08 at 14:00 (`bench/contrato-quinto-punto.md` §4, §5): the rule that catches him exists and `resvg` It was NOT an isolated case.**
>
> - **I9** —*if the GS of origin has `<text>`, the rastered output must have ink where they were*— **discrimination 6 of 6 with binary margin**: 0,00 % compared with 20,01 % (Inkscape) and 23,61 % (`magick`), without a false positive in three controls. **But it's hard 32–59 ms to 400×200 and 2 454 ms to 1920×960: the estimate of “the order of 26 ms” was short ×94, and confirms that the rule lives in group C and not in the contract.**
> - **The family has at least five members** in five modes: SVG without fonts, video with correct packaging and all black (**5,39 dB**, and alone `aviso`), PDF of rastered text, CSV→JSON losing a column, and audio with a silenced channel. **The contract catches one, I9 another, and one still doesn't cover**: the silenced channel towards a destination **with loss** (the same failure to FLAC does catch him A4). **PENDING.**
> - **And the binding that this document wrote is CONFIRMADO, with precise formulation:** *the contract catches the loss when the lost content is **declared in metadata**, because the probe reads them for points 2, 3 and 4; needs fidelity when the content only exists as **pixels or samples**.* The test in the other sense is measured: **the member whose content is declared — the CSV — is caught by the CONTRACT, not fidelity.** **It was raised as a possible excuse and the measurement confirmed it as architecture.**
> - **A sixth candidate, on an independent path** (`bench/invocacion-aristas.md` §4.1): this ImageMagick is **Q16-HDRI and write the crudes to 16 bits/channel**; reread them with `-depth 8` **no fault**, delivers the correct geometry and **pixels rubbish**, and **pass the four points**. **Two independent tracks reaching the same pattern.**

> **And a contract gap that the four points do not cover — IMMED THE 21/08 (`bench/mcp-cabos-sueltos.md` §5.2 and §5.6).** If a third **writes on site** on the entrance while the engine reads it, FFmpeg produces an output **in-house coherent** and return **`returncode 0`**: the route remains validated, the inodo also, `realpath` keep giving the same, **and bytes are others**. A verifier who checks “is a MP4 valid with the expected duration" gives it for good. **It is the same type of failure as the expanded WebP ×9,75 of §7, and reinforces the same point: the internal coherence of the output does not prove that the entry was the one that was validated.** The defense **it's not a fifth verification point**: is **make the hash of the entrance in the staging (R8) and never look at the original again**.

---

## 8. Two operating flaws and rules that come out of them

### 8.1 `video-audio-mcp` block the entire MCP session

**MEASURED.** In the most common conversion that exists — a reencoding format change — FFmpeg inherits the JSON-RPC pipe as `stdin` and he's waiting for someone to answer `Overwrite? [y/N]`.

**1,4 s with `-y`. Infinite without him.**

The breakdown by invocation (verified in the code)):

| Via | Invocations | `-y` / `overwrite_output()` |
|---|---:|---|
| `ffmpeg-python` | 32 | **0** |
| `subprocess` direct | 7 | **7** (`:898, :915, :956, :1001, :1022, :1434, :1547`) |

Of the 27 tools: 1 don't play FFmpeg, **24 they use only `ffmpeg-python`** (15 in his body + 9 delegating in `_run_ffmpeg_with_fallback`) and 2 mixed. ~~Reproduced end-to-end in **a**; the rest is the same mechanism, marked **PENDING**.~~ **Updated 21/08/2026 (`bench/mcp-cabos-sueltos.md` §4): reproduced in 6 of the 26 that play FFmpeg**, and classification of 27 passes from manual to **AST reproducible** (`cabo4_clasificar.py`, confirming **zero `overwrite_output()` and zero `stdin=` in the entire file**). The contrast is of three orders of magnitude: **554-695 ms if the route of output is new, infinite if already exists.** ~~The 20 remaining covered by the classification, **not for implementation**: that's still a PENDING.~~ **CLOSED on 22/08/2026 (`bench/mcp-cabos-2.md` §1): 26 of 26 for Execution, zero exceptions.** The 20 remaining one was executed at one with the pre-existing output and hard timeout 18 s: **18 they hung directly and 3 responded <105 with the trash intact** — failures *early* by inputs, not code defenses. Corrected the cause (source without audio track in two; `target_format="mkv"`, that FFmpeg does not know — the valid name is `matroska`— in the third), **the three hang, too**. **And the tape that delimits where the `_run_ffmpeg_with_fallback` mask it: convert the deadlock into SOLO error when FFmpeg fails before reaching the muxer.** As soon as the format is valid and the graph writes, the deadlock reappears.

> **The same file can pass `-y` on one track and forgets on the other.** It's not that his authors ignored the problem: they solved it in one place and forgot it in another.
>
> **New rule:** all subprocess runs with **`stdin=DEVNULL`**, with non-interactive flags (`-y`, `-nostdin`), with timeout on the server side, and killing the **tree** processes. **Order matters: `stdin=DEVNULL` first, the flags later** — a discipline that must be remembered at each point of invocation is not a defense; it must be closed in the construction of the process, where no way can step it.

#### The order note is a CAUSL MEASURED RESULTS: `-y` necessary and **Not enough** (21/08/2026)

`bench/mcp-cabos-sueltos.md` §4.3. The branch of the `subprocess` of `concatenate_videos` passes `-y` in its 7 invocations and **still hung up 2 of 3 times**, on a newly created temporary route **there was no**: the overwriting prompt could not be the cause. The decisive A/B, **within a real MCP session**, with two identical tools except in one line, `-y` everywhere and new output routes:

| Tool | Difference | Hanging |
|---|---|---:|
| `conv_heredado` | `stdin` **don't touch** → inherits the JSON-RPC pipe | **2/5** |
| `conv_devnull` | **`stdin=subprocess.DEVNULL`** | **0/5** |

**And the variable that shoots it is narrower than it seemed: it is not “a pipe”, it is the pipe that the MCP server is reading at once.** Out of MCP, with mute pipes, 0 of 15 sequences hung. **The child and the server reading loop compete for the same descriptor.**

> **Change the status of the rule: `stdin=DEVNULL` is not “in addition to” the flags, it is LA defensa; the flags are hygiene.** A review that conforms to “Does it go `-y`?» it's good for a code that hangs the session 40 % and the times **`-nostdin` it's not enough for itself either**: inexpensive with `-y` in the controls, but it's **another flag to be remembered to put at each point of invocation**. `stdin=DEVNULL` in the process builder can not be forgotten, **because there are no points of invocation: there is one**.

**And killing the tree doesn't always reach the grandson —:** a `ffmpeg.exe` survived a `taskkill /F /T` on the server and had to be killed by inventory. **FileX needs explicit inventory of the processes it launches** (job object in Windows, process group in POSIX), not trust in the parent-child relationship.

`ffmpeg-mcp-lite`, for his part, he left processes `ffmpeg` orphans alive **13 minutes** after his server died.

### 8.2 The “orphaned success»

**MEASURED.** `ffmpeg_convert(… "webm")` on a clip **5 seconds** he overtakes the 900 the model received `TimeoutError` (4 tokens, without `isError`). **But conversion ended well**: on disk, a WebM was left VP9 valid 559.046 B, with exact duration and geometry.

The job was done and the model could not know. An agent would reinvent and repeat computing already done.

> **New rule:** any operation that can overcome the timeout of the client returns a **`job_id` immediately**, it's a faulty way that the handle pattern solves, but **only if the handle is delivered when it starts, not when it ends**. With a `convert()` FileX would inherit this fault as.

---

## 9. The rules, revised

### 9.1 Confirmed

| Rule | New evidence |
|---|---|
| Return route + metadata, never content | The asa costs 32-72 tok e **independent size**; injection costs **0,93 tok/byte** in base64 in text and **~2.814 tok** by `ImageContent` native 1920×1080 (§2, question 6) |
| Write down `readOnlyHint` / `destructiveHint` — **MATIZED THE 21/08** | **0 of 3** they're just docling, 5 servers probed. **But I'm taking action against Claude Code 2.1.238: the annotations DO NOT reach the model nor change the permission** (§9.4). The rule is still worth; **the security warning goes on `description` and defense in the core (R10)** |
| `isError: true` I really do | `video-audio-mcp` gives `false` in the 4 flaws, with ~1.000 tokens of garbage |
| Never filter `stderr` raw | Reproduced in 2 of 3 |
| **Mandatory verification of output** | A WebP **valid** that was an enlarged image ×9,75 with black bars |
| The error lists valid alternatives | 108 tok (Zad enum) compared with 1.228 tok for the same fault |

### 9.2 Entry

**((a) «Power tools» → «little catalog, measured in tokens».** The cost per tool varies ×11. The budget is set tokens.

**((b) "Never content» → «never binary in any encoding, including base64 in text».** See §3.

**((c) Cold start-up is even less than what was believed to be.** 27 tools start 1,2 s; `ffmpeg-mcp-lite` in 0,82 s hot. **It does not correlate with the size of the catalog, but with what the server imports.** A FileX that delegates in FFmpeg and ImageMagick natives will start in ~1 s.

**((d) The oracle of existence of the official reference** is only inside the white list, not general.

### 9.3 Refuted

`analysis/00-mcp-patrones.md` literally:

> «And for binary outputs — a MP4, a PNG — the pattern simply does not exist.»

**It's fake.** It exists, is published in npm, and is at a distance boolean. See §3.

**Proposed rule of law 1:**

1. **Return route + metadata, never converted content.** «Contents» includes binary **in any encoding**: `ImageContent`/`AudioContent`, `BlobResourceContents`, and **also base64 embedded in a `TextContent` or in a JSON field**, that is the way it actually appears in the ecosystem.
2. **The operating criterion is the size of the response, not its type.** All response must fit in **≤200 tokens** safe `inspect`. If you exceed that budget, it is a design failure, regardless of the type of content.
3. **No exception for size for images.** It was explicitly evaluated 0,93 tok/byte the threshold is on 1-2 KB.

*(Applied on `analysis/00-mcp-patrones.md` the 20/08 and expanded 21/08 with the cost per pixel `ImageContent` native.)*

### 9.4 What the real customer does NOT pass to the model — 21/08/2026

`bench/mcp-cabos-sueltos.md` §1.2, asking Claude Code himself 2.1.238 what I saw in his catalog:

| What the server declares | Get to the model? |
|---|---|
| `description` | **Yes**, verbatim |
| `inputSchema` (`parameters`) | **Yes**, verbatim |
| `annotations.readOnlyHint` / `destructiveHint` / `idempotentHint` / `openWorldHint` | **No** |
| `annotations.title` and the `title` tool | **No** |
| `_meta` | **No** |
| `outputSchema` | **No** |
| `icons` | **No** |
| **The `resources` and the `prompts` declared** | **No** — MEASURED on 22/08 |

Clean test is a declared tool `destructiveHint=true`: **the model knew it was destructive only because the author wrote it within the description.** In the words of the client himself: *«The annotations of the protocol do not cross to the model; it only crosses the description.»* AND **neither do they change the permission**: a tool `readOnlyHint=true, destructiveHint=false` was **denied equal** with default permission mode.

This confirms otherwise the uncomfortable data of §4: **`structuredContent` doesn't buy anything from the model side either.** A tool with `structured_output=True` and a `outputSchema` delivered an indistinguishable text line from a `TextContent` with the same JSON hand-series, **and without him `outputSchema` to the**.

> **What changes:** the score rule is still correct and cheap, and other customers can use it. **But it can't be the place where a security warning lives.** What the model reads is the `description`; which prevents a forbidden operation is the core (R10).

#### The list grows: the **resources** and the **prompts** neither crosses — MEASURE 22/08/2026

`bench/mcp-cabos-2.md` §3, with a probe server that declares `capabilities.resources` and `capabilities.prompts`, **a remedy** (`filex://probe/nota`) and **a prompt** (`filex_probe_prompt`), and records all readings. **You have to separate two facts:**

1. **The CLIENT does list them.** Each session shows `resources/list` (n=1) and `prompts/list` (n=1) right after `tools/list`. This **update** observation `mcp-cabos-sueltos.md` §1.7 («recorded zero readings»): *it wasn't that the client didn't ask; it was that the model had not been asked to use them*.
2. **But the MODEL doesn't see them.** In both conditions—with and without internal tools—the literal answer was **«NONE — I don't see MCP resources or MCP prompts available in my current context»**.

> **Declaring resources and prompts is COST SIN RETORNE**, exactly like the annotations. **FileX doesn't spend catalog on them** with Claude Code as a target client. If you want to offer data "drawn by the server" one day, you will have to do so **as a tool**, that is the only channel the model sees.

---

## 10. The 15 rules of confinement, **plus a sixteenth measure 21/08**

**This list replaces `PLAN-ORQUESTADOR.md` §4.6.** The detail and evidence of each one are in `bench/mcp-refs-confinamiento.md` §8. *(Numbering R16/R17/R18 of `PLAN-ORQUESTADOR.md` §4.6 also includes the two of `bench/confinamiento-multimedia.md` §6; here is added only the new.)*

| # | Rule | Evidence |
|---|---|---|
| **R1** | **Preached lexicon before playing the disc. No exceptions** | It's the only thing that separates `filesystem` (is not an oracle outside) of `kordoc` (lists the disk) |
| R2 | Compare by **segments**, never by chain prefix | `permitido_secreto` denyed with root `permitido`, thanks to the `+ path.sep` |
| R3 | Apply `normcase`; reject roots that normalize at the root of a unit | 5 false negatives measured in Windows |
| **R4** | **An opaque and constant message** for refusal and non-exist: no route, no route solved, no white list | Three different leaks measures. **And keep the equivalence in the latency** |
| R5 | The same opacity **by element** batch operations | 6 paths → 6 messages → 419 tokens |
| R6 | Deny by default; no accessible root = not to boot | `kordoc` without `KORDOC_ROOT` don't confine anything |
| R7 | Resolve links **in every call** and validate the route resolved. **In Linux, plus, `O_NOFOLLOW` + `dir_fd` segment to segment** | The vector of the order was refuted by this. **MEASURED (21/08):** on Windows **there are no** `O_NOFOLLOW`, `O_PATH`, `dir_fd` nor `/proc/self/fd`. Validation supplement, **never substitute for staging** |
| R8 | Copy the entry to a **staging private** after validating it, **immediately**; to the external motor only the staging route. **Express exclusion: `inspect`, which is also exempt from R18** | **MEASURED (21/08):** the window is the **99,6 % of conversion**; the vector that works **it's not a substitute but a place to write**; the price is **0,1 %-19,6 %**. **And the exception, with number (22/08, `bench/mcp-cabos-2.md` §5.2-5.3):** the `inspect` in process costs **0,21–0,59 ms** *(FIXED on 22/08 by `bench/hito4-mcp.md` §6.4: ~~0,04–0,06 ms~~ med «Open + read 64 KiB header”, not a `inspect`, which also classifies the format and runs through the boxes of an ISOBMFF)* and the staging that R8 I'd impose, **1,7 ms (1 (b) to 166 ms (256 MB)** — of **2,0× to 284× the operation, in exchange for zero security**, because a reading of headers in process never gives the route to a foreign reader. **The cross-referencing == `ffprobe` it's not a constant: `cruce_MB ≈ ffprobe_ms × copia_MBps / 1000`**, and with `ffprobe` ≈ 57 ms goes between **~70 MB** (disk contendido a 1,2 GB/s) and **~95 MB** (ample at 1,6 GB/s). El **1,32×** of `cabo5` was the quick end of that same formula |
| R9 | Reading root tyrase of writing; not overwrite in silence | Just a list for the 14 tools; `write_file` destroyed the file and its ADS |
| **R10** | **Validation lives in the core, not on the surface** | The Kordoc CLI ignores `KORDOC_ROOT`. FileX has four surfaces |
| R11 | The real guy decides by **contents**, not by extension | In a converter the extension **choose the engine** |
| R12 | Normalize the output name; ban ADS, reserved names, end points and spaces | **W9 granted access to an ADS.** Renamed opaque in the staging also closes the injection of options |
| R13 | The *roots* of the client **intersect** with the server list, they don't replace it | `index.ts:181` replace. ~~**PENDING:** verify `list_roots()` in the SDK Python~~ **CLOSED on 21/08: IMPLEMENTADA**, eight lines (`cabo2_roots.py`), demonstrated in 4 configurations and against the actual client. **And the 22/08 added the capacity to cache them:** Claude Code 2.1.238 declares `roots.listChanged: true` in its `initialize` (`bench/mcp-cabos-2.md` §2), that is **commits to informing when your root list changes**. FileX can cachear the roots by session and invalidate with `notifications/roots/list_changed` instead of calling `roots/list` in each operation. **Observing a real emission is still PENDING** —in headless there is no way to change the roots at half-session, but for the design it is enough: if the client never emits, the cache is not invalid until the end of the session, which is the correct default behavior |
| R14 | The mistake name the **capability** that is missing, never the **command** that installs | kordoc responds with its own CLI; docling with `pip install` |
| R15 | Describe `path` like the model didn't know anything | The 14 tools declare `"path": {"type":"string"}` without description |
| **R18** | **Exempt for `inspect`, that he writes nothing and therefore has no census to do.** For everything else: **a self-employment and DESECHABLE work directory per conversion, with the `cwd` validating the output route is not enough.** List it when finished, compare with the declared, collect what is output and delete it whole. **⚠ A measured cost requirement, verified on 21/08 at 14:00.** With R18 point 5 costs **+11,0 %** of the contract; **without it, about a directory 1 000 files, ×8,6 the entire contract** (`bench/contrato-quinto-punto.md` §2.2). **R18 is what makes the fifth point viable** | **MEASURED on 21/08** (`bench/aristas-nominales.md` §5.2). **`ffmpeg -i x out.mpd` let go 528 DS segment KB in the `cwd`** and delivery 1,2 KB useless; **`magick … out.html` produces two files in the destination and a third in the `cwd`**. They showed up like **33 files not ordered in the root of the repository**. **R8 and R16 assume the engine writes where it is said: these two do not** |

---

## 11. What's up with FileX

**90 catalogued components** in `analysis/00-mcp-componentes.md`, with `fichero:línea`:

| Verdict | Rows |
|---|---:|
| Copy verbatim | 22 |
| ADAPT | 27 |
| REFERENCE | 11 |
| REJECT | 30 |

For repo: `servers` 40 · `ffmpeg-mcp-lite` 15 · `image-worker-mcp` 12 · `kordoc` 9 · `video-audio-mcp` 4 · `markitdown_mcp_server` 3.

### The three of greater value

1. **The complete confinement of `filesystem`** — `path-validation.ts:11-86` + `lib.ts:99-140` + `index.ts:41-88`, with ~1.000 test lines ~1 day that replaces a design from zero.
2. **`describeError` of kordoc** (`src/mcp.ts:84-100`) — the only piece of the lane that recognizes that the model needs a different text than that needed a person.
3. **The structure `tools/<dominio>.py` of `ffmpeg-mcp-lite`** — 8 tools in 2.322 tokens compared with 27 in 7.964 covering the same domain.

And its `tests/` remains a valid template, though **the claim that he was the only one with a test suite is false**: `video-audio-mcp/tests/test_video_functions.py` has 763 lines and 29 tests.

> **Precisely 21/08 with the suite `image-worker-mcp` already executed (`bench/mcp-cabos-sueltos.md` §3): there's no winner, we have to take a shaft of each one.**
>
> - **De `ffmpeg-mcp-lite`, STRUCTURE:** synthetic fixtures with `lavfi` (`conftest.py:17-61`), `skip` environment (`:37-38`), a `test_*.py` by tool, and **zero binary compromised in the repo**. Keeps the **Copy verbatim**.
> - **De `image-worker-mcp`, the CRITERY OF ASERTION, and now there is a concrete copy to copy** (`tests/tools/sharp.test.ts:369-380`): the test **opens the written file** and affirms `format`, `width` and `height` real `ffmpeg-mcp-lite`, `test_convert.py:20-23` it is shaped with `exists()` plus a successful subchain — **a file 0 bytes would pass**.
> - **And his cast:** 117 tests 6,43 compared with 32 in 53,19 it's mostly that **104 of the 117 they don't play disk or codecs**. **The vast majority of fast and isolated, a few slow integration with real files** is the right way, and it's the only one of the two suites that has it. *(With a caveat: in `image-worker-mcp` `fs.writeFileSync` is **mocked** and the test writes the buffer himself, so **a failure on how the tool writes on disk would not catch him**. For FileX the assertion must run over **the file that wrote the code under test**.)*
> - **Governmental data, not quality:** **75 of the 117 tests (64 %) test the three clouds** —upwards, not conversion logic—and **only 13 test the conversion of images**. A `117 passed` green says much less than it seems.

---

## 12. Corrections to master documents

The first three affect decisions, not writing. **The seven are APPLIED from the 21/08/2026** (except for the parts that depend on files that are not from this lane; it is said which).

| # | What | State and where it stayed |
|---|---|---|
| 1 | **`modelcontextprotocol/servers` It's not MIT.** Your `LICENSE` declares transition MIT→Apache-2.0; contributions without consent remain under MIT. **Apache-2.0 to preserve notices and attach `NOTICE`** | ✅ **APPLIED.** `analysis/00-licencias.md` (new row + note; **I wasn't listed**), `ANALISIS-COMPLETO.md` §2.3, §3.2 and §4.3. **Open items `analysis/00-mcp-filesystem.md`**, which is an analysis of origin and is not touched |
| 2 | **The white root list NO "must invent it»** — demented twice and still not corrected in the document read when implementing. Correction is **partial**: the opaque message and all about external processes and hostile content is self-employment | ✅ **APPLIED.** `PLAN-ORQUESTADOR.md` §4.6 replaced by a table **18 rules** (the 15 of §10, more **R16 and R17** of `bench/confinamiento-multimedia.md` §6, more **R18** of `bench/aristas-nominales.md` §5.2), with explicit bias and the list of what remains self-employment. Also corrected `ANALISIS-COMPLETO.md` §6.3, that said the same thing |
| 3 | **The verification contract needs a fourth point**: properties **requested** against obtained | ✅ **APPLIED.** `PLAN-ORQUESTADOR.md` §4.2 (four points + the rule "no transformation not requested by default") and `HUECOS.md` §1. **And confirmed by a third party:** `bench/coste-verificacion.md` measured the point 4 are 187 of the 333 contract lines and it's the only thing that catches the case |
| 4 | **The rule 1 of patterns is misreaded** (§9.3) | ✅ **APPLIED.** `analysis/00-mcp-patrones.md`: original phrase marked as false with what was believed and what was measured, and rule 1 rewritten with the three points (binary in any encoding · ≤200 tokens as operating criterion · without exception by size for images) |
| 5 | **`cleanup_memory()` of docling-mcp is quoted as a modellic** and `bench/mcp-ergonomia.md` rule 14 he's already measured it's a `gc.collect()` that does not release VRAM | ✅ **APPLIED.** `analysis/00-mcp-patrones.md` rule 4 and the code block comment |
| 6 | **§4.4 contradicts himself**: «a new engine = a tool» compared with “four tools”. The first is the mechanism that produces the 27 flats of `video-audio-mcp`. Proposed resolution: the registration is generated **`enum`**, not tools | ✅ **APPLIED.** `PLAN-ORQUESTADOR.md` §4.4, with the budget measured (**cost per tool ×11**, of 79 to 875 tokens; **≤1.200 tokens for four**). Also in `ANALISIS-COMPLETO.md` §7.3 and §7.4 |
| 7 | Minor: `ffmpeg-mcp-lite` has 8 tools (no 6); he's not the only one with tests | ✅ **APPLIED.** This document is already corrected; no master document repeated the mistakes |

**Five more corrections, from other lanes, applied in the same past** (they don't leave this document, but they play the same files and that's why they're here):

| What | Where |
|---|---|
| **The Differder No 2 from «reformed» to REFUTED** in its multi-step part (`bench/fidelidad-caminos.md`) | `HUECOS.md` §2, `ANALISIS-COMPLETO.md` §1 and §3.4, `PLAN-ORQUESTADOR.md` §1, §4.1 and §7 |
| **Remove «(`ffprobe`)» of the contract**: verifying in process costs 145× less (`bench/coste-verificacion.md`) | `PLAN-ORQUESTADOR.md` §4.2 and §6, `HUECOS.md` §1 |
| **The d2/d3 OCR marks are a harness device** (`bench/ocrmypdf.md`) | Notice in `bench/gpu-fase2.md` (without touching your figures), correction `HUECOS.md` §5 and `ANALISIS-COMPLETO.md` §5.5, rule and pitfall `PLAN-ORQUESTADOR.md` §5 and §6 |
| **Tesseract: not invocable, but embedded in Ghostscript without language data** (`bench/fidelidad-caminos.md` §0.1) | `PLAN-ORQUESTADOR.md` §2, `HUECOS.md` §5 |
| **`stdin=DEVNULL`, `job_id` when you start and `mcp>=2.0.0`** (§8 of this document + `bench/sdk-mcp-capacidades.md`) | `PLAN-ORQUESTADOR.md` §5.1, §5.2 and §5.3 |

**Sheets `analysis/` that were disfased — already corrected (21/08/2026):**

- `analysis/00-mcp-filesystem.md` — I was `servers` by MIT. Now you have header warning with the transition to Apache-2.0 and the obligation `NOTICE`.
- `analysis/OCRmyPDF.md` — he called his preprocessed “the reference to imitate”. He now carries a section of **revocation** with the measured: its preprocessing produces identical bit to bit outputs, `--remove-background` starts `NotImplementedError` and go through your cycle **degraded** the CER 1,3 % to 44,3 %.
- `analysis/00-mcp-componentes.md` — his §2 and §3.5 estimated the catalogue in ≈3 610 / ≈811 tokens by count of characters. Both now refer to the measured figures §4 (**7.964 / 2.322**); the ratio of the (3,4× instead of 4,5×), the magnitude not.

In all three cases **retained the original text** and the correction was added, not to erase the intellectual history: what was believed by code reading, what was measured when executed, and why it changed.

> **Open contradiction, which has not been solved because it plays files of another agent:** `analysis/00-mcp-componentes.md` §3.5 date **27 tools ≈3.610 tokens compared with 8 ≈811**, while the §4 of this document measures **7.964 compared with 2.322** with `tiktoken`/`o200k_base`. **The current figures are those of §4.** Components measure something else (or another tokenizer) and their §3.5 should refer to §4.
>
> *(Added the 21/08: `bench/saturacion-herramientas.md` §2.2 it recognized the same catalogs with the same tokenizer and obtained **7.886 and 2.306** — **1 % below** of figures §4, by a serialization detail. **The discrepancy with `00-mcp-componentes.md` is not tokenizer or serialization: it is of order of magnitude, and it is still open.**)*
>
> *(Checked the 21/08 at 14:00 in the third past: **I'm still ABIERTA, and none of the three reports that happened to touch her** — dpi, engine invocation and verification contract. **Current figures remain those of §4.** What would be necessary to close it has not changed.)*
>
> *(Checked the 21/08 at 10:00 in the second consolidation: **it's still open**. The new count (7.886/2.306) **he doesn't explain** factor **2,2** compared with the ≈3.610/≈811 only confirms that the two figures in this document measure the same. Close it requires redoing the count of `00-mcp-componentes.md` §3.5 with `tiktoken`/`o200k_base` about the serialized catalog, and that file is from another lane.)*

### 12.1 The twelve corrections `bench/mcp-cabos-sueltos.md` §6 — status

**Applied 21/08/2026 at 03:30.** The source report left them in a table; here is where each one was applied.

| # | That's correct | State and where |
|---|---|---|
| 1 | §9.1, «score `readOnlyHint`/`destructiveHint`» was a differential advantage without a nuance | ✅ **APPLIED.** §9.1 (row nuanced) + **§9.4 new** with the table of what crosses and what not. Also in `analysis/00-mcp-patrones.md` rule 2 and in `PLAN-ORQUESTADOR.md` §4.4 |
| 2 | §2 question 6, «0,93 tokens by byte» as a single figure | ✅ **APPLIED.** §2, block «Precision of 21/08»: 0,93 tok/B is base64 in text; the `ImageContent` native **by pixel** (2.814 tok measured). **The conclusion does not change** |
| 3 | §10, row **R13**: «PENDING to verify `list_roots()`» | ✅ **APPLIED.** §10 R13 → **CERRADA/IMPLEMENTADA**; `PLAN-ORQUESTADOR.md` §4.6 R13 with the mechanism (the resolution decides if you ask) |
| 4 | `bench/sdk-mcp-capacidades.md` §2.6, his two PENDING | ✅ **TWO** by the report of origin §13 |
| 5 | `bench/sdk-mcp-capacidades.md` §2.4, idempotence for double step `Resolve` | ✅ **APPLIED.** `PLAN-ORQUESTADOR.md` §5.3: **remains necessary, no longer urgent** — Claude Code negotiates 2025-11-25 and the body runs **a** time |
| 6 | `bench/mcp-refs-multimedia.md` §8.1, suite `image-worker-mcp` without running | ✅ **EJECUTADA** by the report of origin: 117 tests, 6,43 s, 0 faults. Reflected in §11 and §13 |
| 7 | §8.1/§11, `ffmpeg-mcp-lite/tests` as a template | ✅ **CONFIRMED AND ENlarged.** Copy **structure** of `ffmpeg-mcp-lite` and **the assertion criterion** of `image-worker-mcp` (`sharp.test.ts:369-380`, which opens the output and affirms format and geometry. See §11 |
| 8 | §8.1, «reproduced end-to-end in one; the rest of the PENDING» | ✅ **APPLIED.** §8.1: **6 of 26** reproduced and classification of 27 **by AST** |
| 9 | §8.1, «`stdin=DEVNULL` first, the flags later» was a note of order | ✅ **APPLIED.** §8.1, new block: **causal outcome A/B**, 2/5 compared with 0/5. `PLAN-ORQUESTADOR.md` §5.1 |
| 10 | §10 **R8**, justified by “replace the entrance while the engine reads» | ✅ **APPLIED.** §10 R8 and `PLAN-ORQUESTADOR.md` §4.6: **the correct vector is to write EN SITE**; replacement does not work on either of the platforms |
| 11 | §10 **R8** (scope), without exceptions | ✅ **APPLIED.** Express exception for **`inspect`** in `PLAN-ORQUESTADOR.md` §4.6, with the right output: read metadata **in process** |
| 12 | §13, «repeat phase B of TOCTOU in Linux/WSL» | ✅ **CLOSED PARCIALM** for the reading case by an external motor; **the symlinks race in Linux remains open**, that's another thing §13 |

**And one more correction, from another report of the same day:** the verification contract (`PLAN-ORQUESTADOR.md` §4.2) reorganizes in **three groups — contract, characterization of the entrance and fidelity—** because `bench/verificador-fidelidad.md` measured that fidelity cost **×1.106 contract** and the **38,5 % to convert**. Applied on `PLAN-ORQUESTADOR.md` §4.2 and `HUECOS.md` §1.

---

## 13. What remains outstanding

**Checked the 21/08/2026 (03:30): of the six open items that had this section, five are closed.** They leave here with their closure, not to lose the trace, and below goes what is really open.

### 13.1 The five closed

| Pending | Closed by | Result |
|---|---|---|
| ~~The effect of a large catalog on the **election** model~~ | `bench/saturacion-herramientas.md` | **REFUTED the hypothesis.** 540 executions, two models: 27 tools have been successful **100 %/98 %** and 8 right **85 %/77 %**; pitfalls **0 %/2 %** compared with **15 %/17 %**. **The big catalog chose better.** See §2, question 2 |
| ~~Verify `list_roots()` in the SDK Python~~ | `bench/mcp-cabos-sueltos.md` §2 | **R13 IMPLEMENTADA.** The conditional pattern is eight lines and works on the 4 settings (2 were × client with/without roots) and against Claude Code |
| ~~Measure the actual TOCTOU window of FileX~~ | same as above §5.1 | **Is the 99,6 % of conversion** (9 758 ms 9 794 in x264). The engine opens the entrance to the **23-53 ms** and don't let her go. **R8 confirmed, with its price: 0,1 %-19,6 %** |
| ~~Repeat phase B of TOCTOU in Linux/WSL~~ | same as above §5.2 | **PARCIALMENTE**, and with a mechanism correction: **replace the file does not work on either of the two platforms**, for opposing reasons; **write on site yes, in both**, and FFmpeg makes it with `returncode 0` |
| ~~The suite `image-worker-mcp`~~ | same as above §3 | **EJECUTADA.** `npm install --legacy-peer-deps` (fails without him: `ERESOLVE`), 702 packages, 177,3 MB. **117 tests, 6,43 s, 0 failures** — but **75 of 117 (64 %) test the three clouds and only 13 conversion** |

### 13.2 What's still really open

| Pending | Why it matters | Where's she coming from |
|---|---|---|
| **The race of symlinks in Linux** against `servers/filesystem` | In Windows the **79 %** of the attacker's attempts failed by file block, so the Windows measurement does not conclude. **It's a different career** of reading by an external motor, which is closed | §5 · `mcp-cabos-sueltos.md` §7 |
| The **20 tools for `video-audio-mcp` not executed** | AST ranking covers them; the **run** no. It is exhaustive, he does not doubt about the mechanism: 6 of 6 representatives hang and the mechanism is proven A/B | `mcp-cabos-sueltos.md` §4.2 |
| If Claude Code issues **`notifications/roots/list_changed`** | Decide if FileX can **cachear the roots by session** or you have to ask them in every call you ask — and the resolution runs **once per tool**, not one per session | same as above §1.7 |
| If Claude Code exposes **resources and prompts** to model | If you don't, declaring them is **cost without return**. The probe server declared them and recorded **zero** readings, but he was not asked to use them either | same as above §1.7 |
| If MCP tools arrive **deferred** in general | **Observation of one meeting**, marked PENDING by his own report: he only got the names, with description and schema until an explicit search. If it is the general behavior, **the cost of catalog of §4 not paid in advance** in this client, and the multiplier ×2,0–2,6 of `saturacion-herramientas.md` §3.6 change | same as above §1.7 |
| The **exact crossing point `inspect` vs staging** in other machines | Here it is in **~90-100 MB** and depends on the disk. Below, copying is despicable; above, R8 needs his exception | same as above §5.4 |
| Replicate saturation in **domain documentary** (docling-mcp, 19 tools), with **API and `temperature` fixed**, and models of other families or small premises | The temperature **is not fixed from the CLI** and it is the limitation not 1 declared of the experiment. **There is no API key in this machine** | `saturacion-herramientas.md` §8 |
| The cost of validation in Python on routes 1.000 components | — | inherited |
| ~~**Implement and measure the fifth point of the contract R18**~~ | **CLOSED on 21/08 at 14:00.** **+0,047 ms (+11,0 % contract) with R18 and ×8,6 without him; 0 false positives on the gold standard; 0 notices in three legitimate multi-ficher outputs.** **And the finding that was not expected: without census, 49 of the 53 outputs go down to `ok_parcial`, 'Cause the point 5 it's not verifiable to posteriori** | **`contrato-quinto-punto.md` §2, §3** |
| ~~**The rule of fidelity that would catch the case `resvg`**~~ | **CLOSED: I9 discrimination 6/6** with binary margin. **And its real cost is 32–59 ms to 400×200 and 2 454 ms to 1920×960 — estimate 26 ms was short ×94.** It's open **the family member who nothing catches** (silenced audio channel to destination with loss) | **same as above §4, §5** |
| ~~**`qpdf` and `tesseract` they're still without engine in any image up**~~ | **CLOSED: 8 Dockerfile lines, 28,1 s, +50 MB (+0,9 %).** `qpdf 12.4.0` resolves **7 of 7** operations and `Tesseract 5.5.0` **bring it in `spa` included**. **The actual integration cost of the seven `no_evaluable` was two engines, 50 MB and 28 seconds** | **`invocacion-aristas.md` §9** |
| **The discovered member of the family of `resvg`** | Audio with **a silenced channel to a lost destination**: the contract sees 2 channels and the correct duration, and A4/A5 do not apply because there are no PCMs to compare. **Coverage depends on destination, not failure.** Non-measure proposal: channel energy `ffmpeg -af astats` | **`contrato-quinto-punto.md` §5, §10** |
| **Validate the substitute `P9` scale** | `P9` stayed **REFUTED** (8,3 % sensitivity, 36 % of false positives) and their substitute —**the agreement between two OCR passes with different languages, 16/16**— it's measured over **16 pairs and one single motor**. **Two languages of the same engine could agree on their own error** | same as above §6 |
| **Extend the gold standard with a multi-ficher output** | `referencia.json` **she doesn't have a**, so the «0 false positives” of the point 5 supported in four cases manufactured on purpose | same as above §3.3 |
| **The “external process / probe” cross point for pixels** | Measured in three sizes (0,08 / 0,32 / 1,84 Mpx) and **the crossing is at ~0,1 Mpx**; the fine curve and the exact threshold, without measuring. **Decide on which regime each rule of fidelity is in** | same as above §4.3 |

> **An operating notice that is not a slope, but affects the distribution of FileX — MEASURED:** any change in the `.mcp.json` the project leaves the server on **`⏸ Pending approval`**, and approval is **interactive**. A `filex init` that writes the `.mcp.json` **does not leave the connected server** (`mcp-cabos-sueltos.md` §1.6).

---

## 14. Evidence Index

| Path | Contents |
|---|---|
| `analysis/00-mcp-componentes.md` | 90 components → verdict, with `fichero:línea` |
| `bench/mcp-refs-multimedia.md` | Catalogs, binary case, overlap, errors, output verification |
| `bench/mcp-refs-confinamiento.md` | Attacks, oracle, TOCTOU, kordoc, and the 15 rules with your evidence |
| `bench/salidas-mcp-refs/multimedia/` | Specs, JSON results, converted outputs |
| `bench/salidas-mcp-refs/confinamiento/` | Sandbox, 7 test blocks, race logs |
| `bench/scripts/mcp_probe_bin.py` | The harness of the binary case |
| `bench/salidas-mcp/mcp_probe.py` | The documentary harness, intact |
| `bench/mcp-ergonomia.md` | The pre-documentary phase: markitdown-mcp and docling-mcp, 16 rules |
| `analysis/00-mcp-filesystem.md`, `00-mcp-multimedia.md` | The analysis of source code (146 KB) |
| **`bench/mcp-cabos-sueltos.md`** | **The five closed ends (21/08):** what the real client really sees, the conditional pattern of roots, the suite `image-worker-mcp`, the A/B of the deadlock and the TOCTOU window with its four vectors |
| **`bench/saturacion-herramientas.md`** | **540 runs (21/08):** the large catalog does not degrade the choice, the multiplier ×2,0–2,6, and silent failures due to lack of coverage |
| `bench/salidas-mcp-cabos/`, `bench/salidas-saturacion/` | Arnes and raw data from the previous two |
| **`bench/aristas-nominales.md`** | **The fifth point of the contract and the rule R18 (21/08):** the engines that write out of the destination, the case of `resvg` that no point catches, and the 50,5 % of nominal edges with its method |
| **`bench/contrato-quinto-punto.md`** | **The fifth point implemented and measured (21/08, 14:00):** their cost with and without R18, the 0 false positives, **the rule I9**, **the family of five members**, **`P9` and its substitute**, the switch V2 and **the failure of the probe `_gs_texto`** |
| **`bench/invocacion-aristas.md`** | **The 18,8 % of the 50,5 % that was invocation (21/08, 14:00):** the three categories, the crudes with their four data, the **complete census of Ghostscript and Gotenberg 3,1 %**, and the **cost of integrating `qpdf` and `tesseract`** |
| `bench/salidas-quinto-punto/`, `bench/salidas-invocacion/` | Arnes and raw data from the previous two |
| `analysis/00-mcp-patrones.md` | Current MCP rules — **daily: corrections §12 and §12.1 are applied (21/08/2026)** |
