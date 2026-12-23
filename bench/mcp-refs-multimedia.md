# Multimedia MCP server responses after conversion

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/mcp-refs-multimedia.md)

**Agent F.** MEASURED on 2026-08-20 about Windows 10, 12 cores, Python 3.11.9, Node v22.23.2,
`ffmpeg` N-121159, ImageMagick 7.1.2 Q16-HDRI. No GPU.

Test harness: `bench/scripts/mcp_probe_bin.py` (raw data, specs, logs `stderr` and files converted into `bench/salidas-mcp-refs/multimedia/`.

All statements are marked **MEASURED** or **PENDING**.

---

## 0. The question and the answer in three lines

FileX's MCP rules (“back, never content”) come out of MCP measurement **documentary**, where the output is text. They had never been validated against the case **binary**. The three reference multimedia MCP have been prone.

> **Response (MEASURED):** none of the three returns the binary as `ImageContent` /
> `AudioContent` / `BlobResourceContents`. All three return **text with a route**. But
> `image-worker-mcp` **yes, you can return the entire image**, and he does **as base64 inside a JSON string in a `TextContent`** — a pattern that the current rule of FileX, written in terms of "contained», **does not explicitly prohibit and therefore does not cover**. With a single boolean (`outputImage: true`) the same conversion passes from **71 to 6.218 tokens: ×87**.

The rule "never content» **it is maintained**, but it was misreaded: you have to ban the binary
**in any encoding, including base64 in text**, not only in the binary content types of the protocol §3 and §8.

---

## 1. What was installed, where and how much he occupied

| Server | Environment created | Size | Packages | Result |
|---|---|---:|---:|---|
| `video-audio-mcp` | `.venv-mcp-vam/` | **158 MB** | 78 | Arrange **MEASURED** |
| `ffmpeg-mcp-lite` | `.venv-mcp-lite/` | **107 MB** | 42 | Arrange **after fixing `mcp<2`** **MEASURED** |
| `image-worker-mcp` | cache `npx` (`_npx/b831e9358f6afc5d`) | **64,5 MB** (6.991 files) | v0.0.6 | Arrange **only with credentials S3 fake** **MEASURED** |

**Total cost of the three integrations: 330 MB.** The cheapest is the npm (64,5 MB, no venv, no compilation: `npx -y @boomlinkai/image-worker-mcp` and it works), despite dragging `sharp` and
`libheif-js` natives **4 times more** that he.

No pre-existing venv was touched (`.venv-ai`, `.venv-paddle`, `.venv-mcp-md`, `.venv-marker`).
No file `repos/`, `corpus/`, `analysis/` nor the root was modified.

### 1.1 Integration failure not 1 — `ffmpeg-mcp-lite` does not start newly installed (MEASURED)

`repos/mcp-refs/ffmpeg-mcp-lite/pyproject.toml:28` declares dependence as:

```toml
dependencies = ["mcp>=1.0.0"]
```

A `pip install` clean solves today **`mcp 2.0.0`**, and `mcp` 2.x **removed `mcp.server.fastmcp`**.
The server dies when importing, before attending to anything:

```
File "…/ffmpeg-mcp-lite/src/ffmpeg_mcp_lite/server.py", line 3, in <module>
    from mcp.server.fastmcp import FastMCP
ModuleNotFoundError: No module named 'mcp.server.fastmcp'
```

A lower limit without a ceiling (`>=1.0.0`) about a package that has already broken greater compatibility.
**The package as it is published does not start.** It was solved with `pip install "mcp<2"` →
`mcp 1.29.0` (installation in the venv, without touching the clone code).

> **Lesson for FileX (MEASURED):** fixing larger roof in the MCP SDK dependencies (`mcp~=1.29`, no `mcp>=1.0`). This **confirms** what `bench/mcp-ergonomia.md:463` I already warned about the renamed API between `mcp` 1.x and 2.x; here you see the cost downstream: a repo of third parties that stops booting without anyone touching your code.

### 1.2 Integration failure not 2 — `image-worker-mcp` requires S3 to re-dimension in local (MEASURED)

`src/server.ts:18` builds the up service **in the builder and without condition**:

```ts
this.uploadService = UploadServiceFactory.create();
```

`src/services/factory.ts:10-20` validates then the scheme of S3 with Zod `S3_BUCKET` the process **abort before opening the stdio transport**:

```
McpError: MCP error -32602: S3 configuration validation failed: S3_BUCKET: Required
```

`resize_image` is 100 % local and offline (Sharp) and has nothing to do with S3, but **can not be used without setting up a cloud storage**. It was drawn with false credentials (`S3_BUCKET=filex-dummy-no-existe`, …): build the customer S3 does not make any network calls.

> **Lesson for FileX (MEASURED):** optional capabilities are built **lazy**, in the first call to the tool you need, never in the start of the server. A configuration failure of an unused capacity cannot prevent the start of all the others.

### 1.3 Customer incompatibility, already known and reconfirmed (MEASURED)

`mcp 2.0.0` as **client** it's not worth for harness either: it's not worth `MCPError: Connection closed`.
Is used **a single client** (`.venv-mcp-vam`, `mcp 1.29.0`) against the three servers; each server runs in its own interpreter. Confirm the project rule: **a venv per server**, and the customer does not have to share venv with the server (van by stdio, are different processes).

---

## 2. Comparison table of catalogues (Fase 1, MEASURED)

| Server | Tools. | `tokens_catalogo` | tok/herr. | Notified | `outputSchema` | Cold opening |
|---|---:|---:|---:|---:|---:|---:|
| **`video-audio-mcp`** | **27** | **7.964** | 295 | **0** | 27 | 1.202 ms |
| `ffmpeg-mcp-lite` | 8 | 2.322 | 290 | **0** | 8 | 6.689 ms (1.ª) / **817 ms** (warm) |
| `image-worker-mcp` | 2 | 1.177 | **589** | **0** | 0 | 2.620 ms |
| *`docling-mcp`* (already measured) | *19* | *5.280* | *278* | *yes* | — | *~6.000 ms* |
| *`docling-mcp --conversion`* | *3* | *880* | *293* | *yes* | — | *1.800 ms* |
| *`markitdown-mcp`* (already measured) | *1* | *79* | *79* | *0* | *0* | *3.413 ms* |

### 2.1 The roof of the sector: 7.964 tokens

**`video-audio-mcp` costs 7.964 fixed-ground tokens, a 51 % more than docling-mcp (5.280)** and
**×101 markitdown**. It is the most expensive catalog measured in the entire project. That cost is paid in each request, before calling anything.

To measure it: 7.964 tokens are **~4 % from a window 200 K** permanently consumed by a single server that has not yet done any work.

### 2.2 I find that it kills the rule 5 FileX: the cost **no** is proportional to non- tools

The cost per tool goes **79 tokens** (`markitdown.convert_to_markdown`) to **875 tokens** (`image-worker.resize_image`) — a factor **×11**. `resize_image`, **she's all alone**, costs **almost the same as the 3 group tools `conversion` of docling together** (875 vs 880), and **11 times more than the entire catalogue of markitdown**.

The cause is the **surface of parameters**, not the number of tools: `resize_image` declares
**25 parameters, the 25 with description in natural language** (MEASURED). `upload_image`, with 9 parameters, it costs 299 tokens. The cost follows the parameters described, not the tool.

> **Matiz (MEASURED):** «few tools» is an incomplete metric. What is paid is
> **total schema surface**. A tool `convert()` FileX with 20 documented parameters would cost more than the four tools planned with 4 parameters each.
> The budget should be set out in **tokens catalogue**, not in number of tools.

### 2.3 Zero annotations in the three (MEASURED)

**None** of the three servers declares `readOnlyHint` nor `destructiveHint`. None.
Assume as already measured: of the five MCP of conversion probed in the project, **only `docling-mcp` anota**. The 27 tools `video-audio-mcp` files and overwrite without warning, and the client has no protocol form of knowing.

This **confirms** the rule 2 of `analysis/00-mcp-patrones.md`, but with an uncomfortable reading: to score is a practice **minority** (1 of 5). If FileX scores, it will be a real differential advantage, not an alignment with the standard.

`video-audio-mcp` and `ffmpeg-mcp-lite` **yes** declare `outputSchema` in all its tools — but not by design: FastMCP automatically generates it from `-> str` the resulting scheme is, **checked one by one on the 35 and without one exception** (normalizing the `title`, that only repeats the name of the tool):

```json
{"properties":{"result":{"title":"Result","type":"string"}},
 "required":["result"],"title":"…Output","type":"object"}
```

That is: *«returns a chain»*. **It doesn't say the output format, the route, or if there was a mistake.** It is a price of catalog without information: a `outputSchema` present does not mean an output contract.
FileX must declare his **manually**, with `{ruta_salida, formato, bytes, duración_ms, motor_usado}` or not declare it.

---

## 3. The central question: what returns after converting a binary (Fase 2, MEASURED)

### 3.1 Table of results

`tokens_bin` = binary in binary content types of the protocol. `bytes_bin` = decoded bytes of these types. Both are **0 in all rows**: the binary
`image-worker` travel **inside the text**, and that's why he shows up in `tok_texto`.

| Server | Conversion | Royal pattern | `tok_texto` | `tok_bin` | `bytes_bin` | ms | `isError` |
|---|---|---|---:|---:|---:|---:|---|
| **vam** | `health_check` | PROSA | 4 | 0 | 0 | 5 | false |
| **vam** | mp4 → mkv | **ASA** | **37** | 0 | 0 | 49 | false |
| **vam** | wav → flac | **ASA** | **37** | 0 | 0 | 79 | false |
| **vam** | wav → mp3 | **ASA** | **37** | 0 | 0 | 97 | false |
| **vam** | `tipico.mp4` (15,5 MB) → mp3 | **ASA** | **32** | 0 | 0 | 161 | false |
| **vam** | `trivial.mp4` → mp3 *(without audio track)* | PROSA | **1.158** | 0 | 0 | 57 | **false ✗** |
| **vam** | mp4 → gif | *(not return: §4.1)* | — | — | — | **∞** | — |
| **lite** | `ffmpeg_get_info` | ASA/JSON | 153 | 0 | 0 | 54 | false |
| **lite** | mp4 → gif | **ASA** | **33** | 0 | 0 | 479 | false |
| **lite** | `tipico.mp4` (15,5 MB) → mp3 | **ASA** | **34** | 0 | 0 | 282 | false |
| **lite** | wav → flac | **ASA** | **34** | 0 | 0 | 109 | false |
| **lite** | mp4 → webm | **TIMEOUT** *(§4.2)* | 4 | 0 | 0 | **900.001** | *n/a* |
| **lite** | mp4 → mp3 *(without audio track)* | ASA | 1.173 | 0 | 0 | 59 | true ✓ |
| **lite** | `ffmpeg_extract_audio` *(without a track)* | ASA | 1.171 | 0 | 0 | 56 | true ✓ |
| **img** | jpg → png `outputImage=false` | **ASA** | **71** | 0 | 0 | 88 | false |
| **img** | jpg → webp `outputImage=false` | **ASA** | **72** | 0 | 0 | 65 | false |
| **img** | png 316 B → webp `outputImage=false` | **ASA** | **72** | 0 | 0 | 37 | false |
| **img** | png 316 B → webp **`outputImage=true`** | **CONTAINED INTO THE** | **1.213** | 0 | 0 | 35 | false |
| **img** | jpg → webp **`outputImage=true`** | **CONTAINED INTO THE** | **3.218** | 0 | 0 | 60 | false |
| **img** | jpg → png **`outputImage=true`** | **CONTAINED INTO THE** | **6.218** | 0 | 0 | 81 | false |
| **img** | png → webp, **without `outputPath`** | **CONTAINED INTO THE** | **1.186** | 0 | 0 | 42 | false |

### 3.2 Verdict 1 — default pattern is handle, and it's cheap

**MEASURED:** the asa costs between **32 and 72 tokens**, and **does not depend on the size of the file**.
`tipico.mp4` (15,5 MB) return **32 tokens** in vam and **34** in lite; `trivial.mp4` (552 KB) returns exactly the same. **The cost of the handle is constant and independent of the entrance.** That's exactly what FileX wants and had already assumed — now it's measured in the binary case.

Complete Asa Range in the 11 conversions that used it: **32-72 tokens**, with an entrance that goes **316 bytes a 15,5 MB** — five orders of magnitude of variation in the entrance, **×2,25 in the cost of the answer**, and that variation is due only to the length of the route and the phrase of success, not to the file. It is the property that makes the design of FileX viable.

It's consistent with what I said `analysis/00-mcp-patrones.md`: «for binary outputs the [returning content] pattern simply does not exist». **Almost.** See the next verdict.

### 3.3 Verdict 2 — the decisive case: `image-worker-mcp` yes returns the image, covert

`image-worker-mcp` has a parameter that **no document MCP had any** (`src/tools/sharp.ts:56`):

```ts
outputImage: z.boolean().optional().default(false)
  .describe("Whether to include the base64-encoded image in the output response"),
```

And in `src/tools/sharp.ts:262-283` the answer is thus built:

```ts
return { content: [{ type: 'text', text: JSON.stringify({
    ...(this.args.outputImage ? { image: outputBase64 } : {}),
    format, width, height, size, savedTo, source }, null, 2) }] };
```

**The binary doesn't travel as `ImageContent`. Travel as base64 embedded into a JSON string inside a `TextContent`.** Consequences measures:

| Input | Output file | `outputImage=false` | `outputImage=true` | Multiplicator |
|---|---:|---:|---:|---:|
| `trivial.png` (316 B) | 1.214 B | 72 tok | **1.213 tok** | **×16,8** |
| `tipico.jpg` (88 KB) → webp | 3.564 B | 72 tok | **3.218 tok** | **×44,7** |
| `tipico.jpg` (88 KB) → png | 7.008 B | 71 tok | **6.218 tok** | **×87,6** |

**Measured ratio: 0,887 - 0,999 tokens by byte depart, half 0,930** on the three samples (6.218/7.008 = 0,887 · 3.218/3.564 = 0,903 · 1.213/1.214 = 0,999). I mean, the mental rule is straightforward and it doesn't need to be refined anymore: **each byte of the converted file costs approximately a token.** Base64 expands ×1,33 and the tokenizer pulls out ~1,4 characters per token data
random; the product rounds 1.

This is the figure that was missing in the project. With it you can answer the question "Is there a threshold N below which it is appropriate to return the content?»:

Extrapolating 0,93 tok/byte over a window 200 K:

| Size of the binary | You take it if it's injected | % from a window 200 K | Viable? |
|---|---:|---:|---|
| 1 KB (iron)) | ~950 tok | 0,5 % | Caro but possible |
| 10 KB (PNG small) | ~9.500 tok | 4,8 % | One **alone** image is eaten 1/20 context |
| 100 KB (normal JPEG)) | ~95.000 tok | **48 %** | **Unbelievable** |
| 1 MB | ~950.000 tok | **475 %** | **Impossible** |
| 15,5 MB (`tipico.mp4`) | ~14.400.000 tok | **7.200 %** | **×72 the whole window** |

> **The MP4 converted does not fit in the context or wanting, as it was suspected — but there is no common JPEG.** The threshold on which to "return content" ceases to be absurd is in the order of **1-2 KB**, i.e., files that are not useful images but icons.

### 3.4 A new pattern that the harness did not know how to name: **CONTAINED INTO THE**

The harness classified these answers as `PROSA` and `ASA`, **no** as `CONTENIDO`. It is not a harness failure: your binary detector searches `ImageContent`/`AudioContent`/`blob`, that's what the protocol says **inside the text**, so:

- `tokens_binario_si_se_inyecta` = **0** (correct according to the protocol)
- `bytes_binario` = **0** (correct according to the protocol)
- `tokens_texto` = **6.218** ← **here's the real cost, and the harness did count it well**

The tokens measure is correct; the **tag** of pattern is misleading. Worse still: the case
`jpg_a_png_CONTENIDO` he's got classified **ASA** because JSON includes `savedTo` with a Windows route, and the Ass Heuristics seeks `":\\"`. **A response from 6.218 tokens with an entire image inside it was labeled as the good pattern.**

> **Direct consequence for FileX (MEASURED):** a reviewer — human or automatic — that audits a MCP `ImageContent` **don't detect this antipatron**. FileX rule should be written about
> **response tokens**, which is observable and what is paid, not on the types of content of the protocol. See §8.

### 3.5 Duplication between `content` and `structuredContent`

**MEASURED:** none of the three returns `structuredContent`. The three pay once.
`video-audio-mcp` and `ffmpeg-mcp-lite` declare `outputSchema` autogenerate (`{"type":"string"}`) but do not issue the corresponding structured field. **There is no duplication in any case.**

---

## 4. Two operating flaws that took the measurements ahead

### 4.1 `video-audio-mcp` **block the MCP session** in the conversions that reencode by the way `ffmpeg-python` (MEASURED)

It is the most serious finding of the report and was not wanted: it appeared when trying to measure mp4 → gif with
`convert_video_format`, one of the **9** tools that delegate to `_run_ffmpeg_with_fallback`.

**Causal chain, each verified link:**

1. `server.py:332-348`, `_run_ffmpeg_with_fallback()`: try first `-c:v copy -c:a copy`, and if FFmpeg fails reencoding **to the same route of output**. Both attempts go for
   `ffmpeg.input(…).output(…).run(…)`, without `.overwrite_output()`.
2. The primary attempt **already created the output file** (0 bytes) before failing.
   *Verified:* `ffmpeg -i trivial.mp4 -c:v copy -c:a copy -f gif t.gif` →
   `gif muxer supports only codec gif for type video`, and leave `t.gif` of **0 bytes**.
3. **The road `ffmpeg-python` never disable interactivity.** `server.py` invoca FFmpeg **two different pathways**, and separate them (MEASURED, count by tool):

   | Via | Invocations | Tools | Turn off the prompt? |
   |---|---:|---:|---|
   | `ffmpeg.input(…).output(…).run()` (ffmpeg-python) | **32** | **24 exclusive** + 2 mixed | **No: `overwrite_output()` = 0 applications throughout the file** |
   | `subprocess.run(['ffmpeg', …])` | **7** | only 2 (`concatenate_videos`, `add_b_roll`) | **Yes: the 7 `-y` literal, one by invocation** (`:898, :915, :956, :1001, :1022, :1434, :1547`) |

   The correspondence is accurate: **7 calls `subprocess`, 7 `-y`; 32 invocations by FFmpeg-python, 0 `overwrite_output()`.** *(Methodological Note: the invocation counter is
   `.run(`, no `ffmpeg.input(` — the last one appears 28 sometimes but also as a filter graph input, so it's not good for executions.)*

   Of the 27 tools: 1 don't play FFmpeg (`health_check`), **24 use exclusively FFmpeg-python** — 15 in his own body and 9 delegating in `_run_ffmpeg_with_fallback` (`:362, :383, :397, :411, :425, :439, :453, :467, :481`) — and **2 use both tracks**, passing `-y`
   *only* in his branch of `subprocess`.

   > The nuance **reinforcement** the conclusion instead of weakening it: **the same file knows how to pass `-y` on one track and forgets on the other**. If you can't trust that each invocation point remembers to deactivate the interactivity within a single file 1.600 lines, the problem is not arranged with argument discipline: we have to close it **at the level of the process** (`stdin=DEVNULL`). See §9.5.
4. `ffmpeg-python` (`_run.py`) does `stdin_stream = subprocess.PIPE if pipe_stdin else None`, and
   `.run()` uses `pipe_stdin=False`. **`stdin=None` means inherited**: FFmpeg inherits the `stdin` of the MCP server, **is the JSON-RPC pipe of the customer**.
5. The retry finds the existing file and asks `File 'X' already exists. Overwrite?
   [y/N]` and **is read the MCP protocol pipe**, that he will never answer.

**Reproduction controlled** (`bench/salidas-mcp-refs/multimedia/repro/`):

| Case | Result |
|---|---|
| `-f gif` **with `-y`**, stdin=pipe | ends **1,4 s**, output 2.290.244 B |
| `-f gif` **without `-y`**, stdin=open and muda | **blocked >45 s** → deadlock |

**Reproduction through the MCP protocol** (`deadlock_vam.spec.json` + `deadlock_vam.stderr.log`):
the call does not return; the timeout 90 the customer steps, the session dies with
`anyio.BrokenResourceError`, and on disk `vam_dead.gif` of **0 bytes**.

**The cleanest test is that there is no results file.** The harness writes his JSON when he closes the session, and here he never closed it: **`deadlock_vam.json` does not exist**. The `stderr` the server ends exactly like this, and it does not record anything else:

```
[21:36:41] INFO  Processing request of type  ListToolsRequest
           INFO  Processing request of type  ListPromptsRequest
           INFO  Processing request of type  ListResourcesRequest
           INFO  Processing request of type  CallToolRequest      <- entra y no sale nunca
```

> **Impact, tied:** «converting to a format that does not support copying of codecs» is *the most common conversion request that exists*, and in `video-audio-mcp` **hang the server and kill the session**.
> **Verified scope:** the mechanism affects the tools that arrive to FFmpeg via the
> `ffmpeg-python` without `overwrite_output()` — **24 of 27 exclusive**, plus the two mixed in his branch of FFmpeg-python **a** of them (`convert_video_format`).
>
> **PENDING:** the blockade has not been reproduced in the others 23; the mechanism is common (mism pattern of invocation, same `stdin` inherited, same absence of `overwrite_output()`), but only the prompt is triggered **write about a route that already exists** — guaranteed in 9 helper for re-intento, and dependent on the condition of the disk on the others.
>
> **Three lessons for FileX (MEASURED):**
> 1. **`stdin` of all subprocesses `DEVNULL`, always.** A child who inherits the MCP server stdin may be blocked against the protocol or worse, **commit bytes of the protocol**.
> 2. **`-y` / `-nostdin` explicit.** Never leave a subprocess the possibility of asking.
> 3. **Timeout on the server side**, not just the client. Here the customer timeout did not save the session: it broke it.

### 4.2 `ffmpeg-mcp-lite`: the "orphaned success" — conversion goes well and the model never finds out (MEASURED)

Clean measurement, single execution, no overlapping probes:

`ffmpeg_convert(trivial.mp4, output_format="webm")` on a clip **5 s a 640×480**
**he didn't twist in 900 s**. The harness aborted exactly in `900.000,8 ms` with `TimeoutError`, and the model received that: a timeout, 4 tokens, without `isError` even (`ok=False`, `isError=None`).

**And yet conversion went well.** Shortly after the abandonment, FFmpeg finished and wrote the file. Verified on disk:

```
trivial_converted.webm   559.046 B   EBML 1a 45 df a3   vp9  640x480  5,000 s
```

A WebM **perfectly valid**, with the exact geometry and duration of the original.

> **The result existed, it was correct, and the model stayed with a `TimeoutError`.** An agent in this situation would reinvent — and wait again 15 minutes to play a file that was already on disk. It is a mode of error worse than the clean error: **wastes the work already done and repeats it.**

Two cases, both verified:

1. **The codec by default is a pitfall.** `tools/convert.py:52` just add `-c:v` if the model asks for it; if not, FFmpeg chooses for extension and `.webm` uses **VP9 in one thread**. Same clip, same server: **GIF 0,48 s** compared with **WebM >900 s**. A factor **>1.800**.
2. **No process tree cleaning.** `taskkill /F /T` he literally showed it —
   `el proceso con PID 26900 (proceso secundario de PID 34680)`—: the client died, the server
   `ffmpeg_mcp_lite` it ends **his son `ffmpeg` survive**. One was observed encoding VP9
   **13 minutes later** that his server had disappeared, burning CPU without owner.

> **Three lessons for FileX (MEASURED):**
> 1. **Explicitly fix the codec profile.** `webm` can't be solved by leaving FFmpeg to be chosen: you have to put `-c:v libvpx-vp9 -row-mt 1 -cpu-used 4` (or VP8, or AV1 with `svt-av1`) and
>    **documenting the profile**. A default value 1.800 times slower than the alternative is not a default value, it is a pitfall.
> 2. **Long conversions need a asynchronous handle**, not a blocking call: return a work identifier and ask the model for its status. With the blocking pattern, any conversion that exceeds the timeout of the customer **throws the trash work already finished**.
> 3. **Kill the process tree**, not the process.

---

## 5. Suppment Analysis of Suppment 27 tools (Fase 3)

**It's a structural, non-behavioral analysis.** No experiments have been performed with a LLM by choosing tools; signatures, names and descriptions are compared. **PENDING:** the behavioral measure (to give the same ambiguous request to a model with this catalog and to have successes).

### 5.1 Strict subsumption: 39,7 % of the catalogue is redundant (MEASURED)

`convert_audio_properties(input, output, target_format, bitrate, sample_rate, channels)`
**contains completely** to these 4:

| Subsumed tool | tok |
|---|---:|
| `convert_audio_format` | 234 |
| `set_audio_bitrate` | 237 |
| `set_audio_sample_rate` | 238 |
| `set_audio_channels` | 237 |
| **subtotal** | **946** |

`convert_video_properties(input, output, target_format, resolution, video_codec, video_bitrate, frame_rate, audio_codec, audio_bitrate, audio_sample_rate, audio_channels)` **contains completely** to these 9:

| Subsumed tool | tok |
|---|---:|
| `convert_video_format` | 240 |
| `set_video_resolution` | 243 |
| `set_video_codec` | 244 |
| `set_video_bitrate` | 246 |
| `set_video_frame_rate` | 242 |
| `set_video_audio_track_codec` | 245 |
| `set_video_audio_track_bitrate` | 253 |
| `set_video_audio_track_sample_rate` | 257 |
| `set_video_audio_track_channels` | 247 |
| **subtotal** | **2.217** |

**Total strictly redundant: 13 tools / 3.163 tokens = 39,7 % of the catalogue.** An equivalent catalog of capacity fits into **4.801 tokens and 14 tools** without losing anything. **MEASURED.**

Each of those 13 is a particular case of the general with all other parameters to `None`.
They don't add capacity: add **ambiguity and cost**.

### 5.2 Name ambiguities that a model would confuse

Typical request → tools competing (**structural analysis**):

| Request of the user | Plausible songs | Correct | Why is it ambiguous |
|---|---|---|---|
| «pass this mp4 to mp3» | `extract_audio_from_video`, `convert_audio_format`, `convert_audio_properties`, `convert_video_properties(target_format='mp3')` | `extract_audio_from_video` | 3 of the 4 accept a `target_format='mp3'`; only the parameter names (`input_audio_path` vs `video_path`) they're unchanged, and they don't say it |
| «the resolution» | `set_video_resolution`, `convert_video_properties`, `change_aspect_ratio` | anyone | `change_aspect_ratio` also re-scald, with `resize_mode='pad'\|'crop'` |
| «changes the bitrate of the video audio» | `set_audio_bitrate`, `set_video_audio_track_bitrate`, `convert_video_properties` | `set_video_audio_track_bitrate` | `set_audio_bitrate` **looks like it looks like it looks like** the right and the right **it's not** (operates on audio files, not on the track of a video) |
| «together these clips with a cast» | `concatenate_videos(transition_effect=…)`, `add_basic_transitions` | `concatenate_videos` | both make transitions; `add_basic_transitions` only at the beginning/end of **a** video |
| «put this clip on top of the video» | `add_b_roll`, `add_image_overlay`, `concatenate_videos` | `add_b_roll` | the three “insert media in a video» |

The pair **`set_audio_bitrate` / `set_video_audio_track_bitrate`** is the worst: almost identical names, almost identical descriptions, and mistake **it's not a mistake** — produces an incorrect file.

### 5.3 Three tools whose description points to documents that the model cannot see (MEASURED)

| Tool | Verbatim description |
|---|---|
| `convert_video_properties` | «… **Args listed in PRD.** Returns: A status message…» |
| `change_aspect_ratio` | «… **Args listed in PRD.** Returns: A status message…» |
| `add_b_roll` | «Embeds B-roll clips into a main video as overlays. **Args listed in previous messages (docstring unchanged for brevity here)**» |

`convert_video_properties` is **the most capable tool of the server** (11 parameters, which subsumes to other 9) and its documentation for the model is *«the arguments are in the PRD»*.

The case of `add_b_roll` it's even worse, because the scheme doesn't rescue anything
`inputSchema` real of your parameter **compulsory** (MEASURED, `cat_vam.json`):

```json
"broll_clips": { "items": { "additionalProperties": true, "type": "object" },
                 "title": "Broll Clips", "type": "array" }
```

An array of arbitrary objects, without a single declared key, whose description refers to "previous measurements». **Between description and scheme, the information available to build the call is zero.** The model can't be successful; just guess.

> **Lesson for FileX (MEASURED):** the description of a MCP tool is **program interface**, no comment. It must be self-sufficient. An automatic test should reject any description containing «see», «PRD», «above», «previous», «TODO» or «for brevity»».

### 5.4 Domain-grouping

| Dominion | n | Tools |
|---|---:|---|
| Diagnosis | 1 | `health_check` |
| Audio conversion | 5 | `convert_audio_properties` + **4 subsumed** |
| Video conversion | 6 | `convert_video_properties` + **5 subsumed** |
| Audio track of a video | 4 | **the 4 subsumed** `set_video_audio_track_*` |
| Extraction | 1 | `extract_audio_from_video` |
| Recreate / time | 3 | `trim_video`, `change_video_speed`, `remove_silence` |
| Composition | 5 | `add_subtitles`, `add_text_overlay`, `add_image_overlay`, `add_b_roll`, `concatenate_videos` |
| Geometry | 1 | `change_aspect_ratio` |
| Transactions | 1 | `add_basic_transitions` |

**The three domains of conversion (15 tools, 55 % of the catalogue) collapse in 2.**

---

## 6. Verification of the outputs on disk (magic bells + `ffprobe`/`identify`)

Script: `bench/salidas-mcp-refs/multimedia/verificar_salidas.py`. Complete result in
`verificacion.json`.

| File | Bytes | Magic | Sonda | Verdict |
|---|---:|---|---|---|
| `vam_trivial.mkv` | 552.079 | matroska | matroska,webm | **OK** |
| `vam_trivial.flac` | 104.318 | flac | flac | **OK** |
| `vam_wav.mp3` | 64.591 | mp3 | mp3 | **OK** |
| `vam_tipico.mp3` | 160.825 | mp3 | mp3 | **OK** |
| `img_tipico.png` / `_c.png` | 7.008 | png | png | **OK** (format) |
| `img_tipico.webp` / `_c.webp` | 3.564 | webp | webp | **OK** (format) |
| `img_trivial.webp` / `_c.webp` | 1.214 | webp | webp | **OK** (format) |
| `lite/trivial_converted.gif` | 2.290.244 | gif | gif | **OK** |
| `lite/tipico_converted.mp3` | 160.825 | mp3 | mp3 | **OK** |
| `lite/trivial_converted.flac` | 104.318 | flac | flac | **OK** |
| `lite/trivial_converted.webm` | 559.046 | matroska | matroska,webm | **OK**, but **he's late** (§4.2) |
| **`vam_dead.gif`** | **0** | DESCONOCIDO | ERROR | **NO ABRE** ← the residue of the deadlock §4.1 |

**Final count: 14 correct outputs, 1 I.I** (the file 0 bytes that leaves the deadlock
`video-audio-mcp`).

### 6.0 Direct contrast of fidelity (MEASURED)

The same question — "What's on disk is what was asked for?"—cleans the servers cleanly:

| Server | Input | Departure on disk | Maintains geometry and duration? |
|---|---|---|---|
| `ffmpeg-mcp-lite` | `trivial.mp4` 640×480, 5,000 s | GIF **640×480, 5,000 s**, 120 frames | **Yes, exactly** |
| `video-audio-mcp` | `trivial.wav` 8,000 s | FLAC **8,000 s**, MD5 identical to the reference | **Yes, exactly** |
| `image-worker-mcp` | `tipico.jpg` **1920×1080** | PNG **800×600** (contents 800×450 + bars) | **No** (§6.2) |

### 6.1 He lied about it **format**? No.

**MEASURED:** no server delivered a file with a fake extension. The ConvertX case was not reproduced (PNG with extension) `.avif` and state "Done"). Magic bytes match the extension in the
**14** outputs that were correctly written.

Additional verification **contents**, not only formatting:

| Output | Duration of origin | Duration of output | Verdict |
|---|---|---|---|
| `vam_tipico.mp3` | 20,000 s | 20,016 s | correct (small filler MP3) |
| `vam_trivial.flac` | 8,000 s | 8,000 s | correct |
| `vam_wav.mp3` | 8,000 s | 8,000 s | correct |
| `vam_trivial.mkv` | 5,000 s | 5,000 s | correct |

`vam_trivial.flac` and `vam_wav.mp3` it turns out to be **byte a byte identical** (same MD5) to
`corpus/audio/tipico.flac` and `corpus/audio/tipico.mp3`. It is not a mistake: the corpus was generated from
`trivial.wav` with the same parameters, so the exact reproduction **confirms** that conversion is correct and deterministic.

### 6.2 He lied about one, but about another thing: `image-worker-mcp` redimension without being asked (MEASURED)

Request **only a change in format** (`format: 'png'`). It was received without notice:

| Input | Original dimension | Canvas delivered | **Actual Contents** | What really happened |
|---|---|---|---|---|
| `tipico.jpg` | **1920×1080** | 800×600 | **800×450** | reduced ×2,4 **+ black bars** of 75 px up and down |
| `tipico.jpg` → webp | 1920×1080 | 800×600 | 800×472 | same as above |
| `trivial.png` | **64×64** | 800×600 | **624×600** | **expanded ×9,75** + sidebars of 96 px |

The answer to the model says `"width": 800, "height": 600`. That's it **the canvas**, not the image: the actual content occupies 800×450 and the rest are **added black bars**. Verified with
`magick identify -format '%wx%h'` compared with `magick … -trim`:
`img_tipico.png PNG 800x450 800x600+0+75` — 450 high, displaced 75 px.

Cause: `src/tools/sharp.ts:157-170`. If they don't pass `width` nor `height`, **no** the redimension is omitted; `DEFAULT_WIDTH=800`, `DEFAULT_HEIGHT=600` and `fit='contain'` (`src/constants.ts:4-6`).

> A file **316 bytes and 64×64** it's back as **1.214 bytes and 800×600**, with the 40 % of the surface in black bars, presented as a correct format conversion. FileX verification **I wouldn't have detected this** checking only magical bytes: the WebP is a valid WebP.
>
> **Lesson for FileX (MEASURED):** the output verification should compare **dimensions and duration against entry**, not only validate the container. And no unsolicited transformation can be applied by default: if not requested dimensions, **not redimension**.

---

## 7. Table of Errors (Fase 4, MEASURED)

Contrast with the antipatrons already documented: `docling-mcp` flood `stderr` (Reponsed
`pip install openai-whisper` an agent) and `markitdown-mcp` returned empty chain
`isError: false` before a scanned PDF.

| Server | Bad ticket | `isError` | tok | Message that sees the model | Verdict |
|---|---|---|---:|---|---|
| **vam** | non-existent file | **false ✗** | **884** | `Error converting audio format: ffmpeg version N-121159… configuration: --prefix=/ffbuild/prefix --pkg-config-flags…` | **Poor** |
| **vam** | impossible format (`xyzzy`) | **false ✗** | **1.075** | FFmpeg banner, full banner | **Poor** |
| **vam** | file truncated | **false ✗** | **929** | same as above | **Poor** |
| **vam** | mp4 without audio track | **false ✗** | **1.158** | same as above | **Poor** |
| **lite** | non-existent file | **true ✓** | **30** | `Error executing tool ffmpeg_convert: File not found: D:/…/NO_EXISTE_12345.mp4` | **BUENO** |
| **lite** | impossible format (`xyzzy`) | true ✓ | **1.228** | `…ffmpeg convert failed: ffmpeg version N-121159… configuration: --prefix=…` | **MALO** (escape of stderr) |
| **lite** | file truncated | true ✓ | **938** | same as above | **MALO** (escape of stderr) |
| **img** | non-existent file | true ✓ | **67** | `MCP error -32602: Failed to read image from path: …. ENOENT: no such file or directory` | **BUENO** |
| **img** | impossible format (`xyzzy`) | *n/a: protocol error* | **108** | `Invalid enum value. Expected 'jpeg' \| 'png' \| 'webp' \| 'avif', received 'xyzzy'` | **EXCELENTE** |
| **img** | PNG truncated | true ✓ | **17** | `Error processing image: Input buffer has corrupt header: pngload_buffer: end of stream` | **EXCELENTE** |

### 7.1 `video-audio-mcp` combines the two antipatrons at once

It's the worst result of the project in bug management, and it's **worse than any of the two separate anti-patterns**, because the boards:

- **Like markitdown:** returns `isError: false` in a failure, and is not a neglect of a loose tool but the entire file pattern. **Comprehensive tool count (MEASURED):** of the 27, **17 return the error as a string in the body** (`except … : return f"Error …"`,
  `server.py:33-41` and equivalents; between 3 and 18 return points of error each), **9 they do it through `_run_ffmpeg_with_fallback`** (`:342-348`, that also returns the chain), and
  `health_check` he's not on the wrong path. **Total: 26 of 26 tools with possibility of failure return error as normal value, and `raise` it doesn't appear once in the 27.**
  **A function that returns the error as normal return value can never produce
  `isError: true` in FastMCP.**
- **Like docling:** the text that returns is **the `stderr` FFmpeg raw**, 884-1.158 tokens, of which ~800 are the compilation banner (`--enable-libaom --enable-libaribb24 …`).

The model receives **~1.000 tokens of rubbish marked as success**. The real cause (“the file has no audio track”, “unknown format”) is buried at the end of the dump.

**How much of that leak is waste, measured** (`repro/stderr_ffmpeg_tipico.txt`): the `stderr` complete of a FFmpeg that rejects a format are **1.037 tokens en 20 lines**. The lines containing the cause are **three, 73 tokens**:

```
[AVFormatContext @ …] Requested output format 'xyzzy' is not known.      <- 27 tokens
[out#0 @ …] Error initializing the muxer for …: Invalid argument         <- 39 tokens
Error opening output files: Invalid argument                             <-  7 tokens
```

> **The 93 % of the dump is waste (964 of 1.037 tokens).** Filter the `stderr` of FFmpeg to the lines with `Unknown` / `Invalid` / `not found` / `Requested` reduces cost **×14** without losing anything useful. It is a function of ten lines and is mandatory in FileX.

### 7.2 `image-worker-mcp` gives the best lesson in the report: the actionable error

```
Invalid enum value. Expected 'jpeg' | 'png' | 'webp' | 'avif', received 'xyzzy'
```

**108 tokens containing the full list of valid values.** The model can be corrected only, in one turn, without more calls. It comes out for free: it is Zod validating the scheme before running anything (1,8 ms. Share with the **1.228 tokens** of lite for the same error, **no** say what formats are accepted.

Honest Matiz: Comes as **JSON-RPC protocol error** (`-32602`), not as a tool result, so the harness sees it as an exception and `isError` to `None`. For FileX it is preferable **the same message** but as a result `isError: true`, which is easier to treat for the customer.

**Cross-confirmation, independent:** `bench/mcp-ergonomia.md` §4.1 I had already indicated as
*«modélic»* the only good markitdown error, for exactly the same reason —
`Unsupported URI scheme: D. Supported schemes are: file:, data:, http:, https:` (26 tokens). Two servers without any relationship, two different languages, and the same trait:

> **A good MCP error does not describe the failure: it lists valid outputs.** It is the property that allows the model to be corrected in one shift. Measured twice, in 26 and in 108 tokens. It is cheap and is the most profitable one for token spent.

---

## 8. What is carried FileX of each row, piece by piece

| Piece | File: line | Description | Verdict |
|---|---|---|---|
| Synthetic fixtures with FFmpeg | `ffmpeg-mcp-lite/tests/conftest.py:17-61` | generates video and test audio with `lavfi testsrc`/`sine`; **zero binary in the repo** | **Copy verbatim** |
| `pytest.skip` if you're missing FFmpeg | `ffmpeg-mcp-lite/tests/conftest.py:37-38` | the suite steps, doesn't fail, if the environment doesn't have FFmpeg | **Copy verbatim** |
| Patch of the `config` live | `ffmpeg-mcp-lite/tests/test_frames.py:10-20` | `monkeypatch.setattr(frames_mod.config, …)` with comment explaining why to reassign `config.config` it's not enough | **Copy verbatim** |
| Troceado de `tools/` by domain | `ffmpeg-mcp-lite/src/ffmpeg_mcp_lite/tools/` | a file by domain, a `test_*.py` by file | **Copy verbatim** |
| Centralized registry | `ffmpeg-mcp-lite/src/ffmpeg_mcp_lite/server.py:14-22` | `mcp.tool()(fn)` in one place; tools are pure functions without decorators | **Copy verbatim** (facilitates testing without MCP) |
| Departure from `info` cut | `ffmpeg-mcp-lite/src/…/tools/info.py:48-88` | filter `ffprobe` to the useful fields: **153 tokens** instead of the full JSON | **ADAPT** (add the hash of the content) |
| `config.py` by environment variables | `ffmpeg-mcp-lite/src/…/config.py` | `FFMPEG_PATH`, `FFPROBE_PATH`, `FFMPEG_OUTPUT_DIR` | **ADAPT** (missing validate that the directory is type) |
| Output directory decided by the server | `ffmpeg-mcp-lite/src/…/convert.py:41-42` | model **no** choose the route; the server derives from the input name | **ADAPT** — good idea of security, but `~/Downloads` by default is bad choice, and collision: `{stem}_converted.{ext}` overwrite without warning |
| `crf_map` name | `ffmpeg-mcp-lite/src/…/compress.py:34-38` | `low/medium/high` → CRF 28/23/18, instead of expose CRF to the model | **Copy verbatim** — the best reason model with labels than with codec numbers |
| Eslayerd routes for `subtitles` | `ffmpeg-mcp-lite/src/…/subtitles.py:82` | **ROTO in Windows**: eslayer `'` and `:` but **no `\`** | **REJECT** and rewrite (§9.1) |
| Enum Zod of formats | `image-worker-mcp/src/tools/sharp.ts:30` + `constants.ts:1-2` | validates the format **before** to run and the error lists the valid | **Copy verbatim** — origin of the best error measured (§7.2) |
| HEIF detection by signature | `image-worker-mcp/src/tools/sharp.ts:105-108` | look at the bytes 4-12 (`ftypheic`, `ftypmif1`…), **not the extension** | **Copy verbatim** — is the doctrine of FileX (the bytes command) |
| Sharp Error Messages | `image-worker-mcp/src/tools/sharp.ts:288-291` | `Input buffer has corrupt header…` → **17 tokens** precise | **Copy verbatim** |
| `outputImage` as a boolean | `image-worker-mcp/src/tools/sharp.ts:56` | injects base64 into the response text | **REJECT** — is the anti-pattern that this report quantifies (§3.3) |
| Redimension by default | `image-worker-mcp/src/tools/sharp.ts:157-170`, `constants.ts:4-6` | 800×600 `contain` when no dimensions are requested | **REJECT** — unsolicited destructive transformation (§6.2) |
| `normalizeFilePath` | `image-worker-mcp/src/utils.ts:72-89` | removes escape bars from routes in the shell style | **REFERENCE** — latent risk in Windows if a directory has `\` followed by space |
| Construction of the service in the construction company | `image-worker-mcp/src/server.ts:18` | prevents the removal of the S3 | **REJECT** — anti-pattern (§1.2) |
| `_run_ffmpeg_with_fallback` | `video-audio-mcp/server.py:332-348` | copy codecs and if it fails to reencodify; they use it **9** of the 27 tools | **ADAPT** — the **idea** is good (copiar is ×100 faster); implementation **hang the server** (§4.1) because he restates on the route that the first attempt already created, by `ffmpeg-python` and without `overwrite_output()`. With `stdin=DEVNULL`, `-y` and **alternative time route by attempt**, it's correct |
| Two invocation paths in the same file | `video-audio-mcp/server.py` (ffmpeg-python ×32 vs `subprocess` ×7) | `-y` only in the minority track | **REJECT** — is the argument of §9.5: a single way to launch subprocesses, wrapped in a helper that fixes `stdin`, timeout and cleaning |
| The 27 tools | `video-audio-mcp/server.py` | catalogue of operations | **Download as a model** — 39,7 % redundant, 0 annotations, 7.964 tokens |
| `errores como valor de retorno` | `video-audio-mcp/server.py:33-41` | `except: return f"Error …"` | **REJECT** — guarantees `isError: false` in all judgements (§7.1) |

### 8.1 On `ffmpeg-mcp-lite/tests/` as a template (Fase 5, MEASURED)

**Executed:** `29 pasaron, 3 fallaron` in **53,19 s** with `pytest` 9.1.1 + `pytest-asyncio` 1.4.0.

**How it generates its test files?** Synthetically, with FFmpeg and `lavfi` (`testsrc=duration=2:size=320x240:rate=30` + `sine=frequency=440`). **The repository does not contain a single test binary.** It is the right decision and FileX must copy it: today `corpus/` weighing
**>200 MB** (`fuente_4k.mp4` are 128 MB, `patologico_16bit.tif` 72 MB **suite** (other than the performance test bank) it is enough to generate the files to the flight.

**Check the output or only there is no exception?** **Verifies existence, almost never format.** It's exactly the gap FileX says it's covering:

- `test_convert.py:20-23` check `"Converted successfully" in result` and `output_path.exists()`.
  **Never checks that he `.mkv` it's really Matroska.** A file 0 bytes with the right name would pass the test — and §4/§6 show that the files of 0 bytes **they really happen**.
- `test_convert.py:33-35` (`test_convert_with_scale`) **only** check the success chain: do not look at the file, nor verify that the scale was applied.
- `test_info.py:26-29` is the exception and the model to follow: he says `width == 320` and `height == 240`, actual content and non-metadata.
- `test_frames.py:30-31` check `any(output_dir.glob("*.jpg"))` — existence **some** file, without counting or opening them.

> **What's up with FileX:** the **structure** (synthetic fixtures, a test by tool,
> `conftest.py` with `skip` environment) **such as**; and **corrects the assertion criterion**: each test must end in `verificar_salida(ruta, formato_esperado, duracion_esperada)` with magical and probe bytes, not in `exists()`.

**The 3 bugs are a real bug in Windows, not the environment:** `test_subtitles.py` complete,
`subtitles.py:82`:

```python
sub_path_escaped = str(sub_path).replace("'", "'\\''").replace(":", "\\:")
```

Scan the grid and the two points, but **not the bar inverted**. libass receives
`C\:\Users\krato\…` and eat `\U`, `\k`… The literal error is
`Unable to open C:UserskratoAppDataLocalTemptmp1jjejt4bsample.srt` — the route without any bar.
**`ffmpeg-mcp-lite` can't burn subtitles on Windows.** The correct eslayer must replace
`\` → `\\\\` **before** that `:` → `\:`.

**PENDING:** the suite was not executed `image-worker-mcp` (`tests/utils.test.ts`, `tests/tools/`,
`tests/services/`). Requires `npm install` complete clone (includes `sharp` and `libheif-js` natives) and preferred not to compete for CPU with current conversion measurements. The server was executed, via `npx @boomlinkai/image-worker-mcp` (package published, v0.0.6), that is how a real user would use it.

---

## 9. What rules are confirmed, nuanced and refuted

### 9.1 CONFIRMADAS

| Rule | Source | New evidence (MEDIATE) |
|---|---|---|
| **Return route + metadata, never content** | `00-mcp-patrones.md` rule 1 | The asa costs **32-72 tokens and is independent of size** (15,5 MB → 32 tok). Injecting the binary costs **0,93 tok/byte**: a JPEG 100 KB would be ~95.000 tokens, the **48 %** from a window 200 K |
| **Write down `readOnlyHint`/`destructiveHint`** | rule 2 | **0 of 3** servers write down 5 MCP conversion probe in the project, only docling does |
| **`isError: true` in the truth of the faults** | `mcp-ergonomia.md` §7 | `video-audio-mcp` returns **`isError: false` in the 4 error cases**, with ~1.000 tokens of garbage, ×1.000 at cost |
| **Never filter `stderr` raw to model** | `mcp-ergonomia.md` §7 | Reproduced in 2 of 3 servers: lite 938-1.228 tok, vam 884-1.158 tok, almost all FFmpeg compilation banner |
| **Mandatory verification of output** | non-differentiator 1 | Stay **1 file for 0 bytes** permanent (`vam_dead.gif`) that a verifier based on `exists()` I'd give for good `image-worker` delivered a WebP **valid** that was an image **expanded ×9,75 with black bars**: check the container is not enough, we must compare geometry and duration with the entry |
| **Error should list valid alternatives** | `mcp-ergonomia.md` §4.1 | Confirmed for the second time and in another ecosystem: the Zod enum `image-worker` produces the best measured error (108 tok, list the 4 valid formats) versus the 1.228 lite tok for the same fault, **no** say what they accept |

### 9.2 MATIZADAS

**(a) «Power tools, well-named» → «little catalog, measured in tokens».**
`00-mcp-patrones.md` rule 5 toolkit. **MEASURED:** cost per tool varies **×11** (79 → 875 tokens). `resize_image`, **one tool**, costs 875 tokens: more than the 3 group tools `conversion` of docling (880 for three) and **11 sometimes the entire catalogue of markitdown**. The 4 tools planned for FileX (`convert`, `inspect`, `list_targets`,
`batch`) can cost 300 or 3.500 tokens according to how their parameters are declared.
→ **The rule should set a budget in catalog tokens** (proposed: ≤1.200 tokens for four), not a number of tools.

**((b) "Never content» → «never binary, in any encoding, including base64 within text».** See §9.3, is the main finding.

**((c) Cold start-up is even less than what was believed to be.**
`video-audio-mcp` start **1,2 s** with **27 tools**, and `ffmpeg-mcp-lite` in **0,82 s** warm (6,7 s the first time, import cost of Python in cold ~6 s de docling. **The startup does not correlate with the size of the catalog, but with what the server imports** (docling loads models; these only involve an external binary). A FileX that delegates in
native FFmpeg/ImageMagick will start in ~1 s.
→ Reinforced `mcp-ergonomia.md:402`: the expensive is the **engine**, not the MCP layer.

**((d) Subsumption of tools is measurable and enormous.** New data: **39,7 % of the vam catalog is strictly redundant**. It's not an impression: 13 tools are particular cases of 2. A proposal **automatic Test for FileX**: if the A tool scheme is a strict B subset with the same semantics, A leftover.

### 9.3 REFUTED (partially): "for binary outputs the pattern of return content simply does not exist»

`analysis/00-mcp-patrones.md`, §«The design error”, literally affirms:

> «And for binary outputs — a MP4, a PNG — the pattern simply does not exist.»

**It's fake.** `image-worker-mcp` **yes** return the entire PNG, and enough to put a boolean to `true`. Same call, same file, same server:

```
resize_image(imagePath=tipico.jpg, format='png')                     ->     71 tokens
resize_image(imagePath=tipico.jpg, format='png', outputImage=true)   ->  6.218 tokens
```

The pattern exists, is published in npm and **is a distance boolean**.

And the really uncomfortable: **does not do it the way the FileX rule watches.** He doesn't use
`ImageContent`. Put the base64 into a JSON string inside a `TextContent`. That's why:

- the harness labeled it `PROSA` and, in one case, **`ASA`** — the pattern that FileX considers *correct*;
- `tokens_binario_si_se_inyecta` and `bytes_binario` they're out **0**;
- only `tokens_texto = 6.218` it tells what happened.

> **Proposed rule of law 1 of `analysis/00-mcp-patrones.md`:**
>
> 1. **Return route + metadata, never converted content.** «Contents» includes binary
>    **in any encoding**: `ImageContent`/`AudioContent`, `BlobResourceContents`, and
>    **also base64 embedded in a `TextContent` or in a JSON field**, that is the way it actually appears in the ecosystem (measured in `image-worker-mcp`).
> 2. **The operating criterion is the size of the response, not its type.** All response from a FileX tool should fit in **≤200 tokens** safe `inspect`. If an answer exceeds that budget, it is a design failure, regardless of what content you use.
> 3. **No exception for size for images.** It was explicitly assessed, that it was the order **0,93 tokens by byte**, the profitability threshold is in **1-2 KB**: below the size of an icon. There is no “except images below N KB” worthwhile: a miniature of 10 KB already costs **~9.500 tokens**, **132 times** more than return your route (72).
>    **FileX tool signature doesn't change.**

### 9.4 New rule: a long conversion cannot be a blocker call

**MEASURED** in §4.2, and was not contemplated in any previous rule:

> **Any operation that can overcome the timeout of the customer must return a work handle (`job_id`) immediately, not block.**
>
> Evidence: `ffmpeg_convert(… "webm")` on a clip **5 seconds** he overtakes the **900 s** the model received `TimeoutError` (4 tokens, without `isError`). **But conversion ended well**: on disk, a WebM was left VP9 valid 559.046 B with the exact duration and geometry. The work was done and the model could not know; an agent would reinvent and repeat 15 minutes of computing already made.
>
> It's a failure mode that the handle pattern **yes** solves, but only if the handle is delivered **when you start**, not when it's over `convert()` FileX would inherit this fault as.

### 9.5 New rule that comes out of this report: isolate the subprocesses

I wasn't in `00-mcp-patrones.md` nor in `mcp-ergonomia.md`. **MEASURED** in §4:

> **All subprocess released by the MCP server must run with `stdin=DEVNULL`, with the non-interactive flags of the program (`-y`, `-nostdin`), with a timeout on the server side and killing
> **tree** processes at the end of the.**
>
> **Order matters: `stdin=DEVNULL` first, the flags later.** `video-audio-mcp` proves why **yes** passes `-y` in its 7 calls `subprocess` and **no** it happens in none of his 32 invocations for `ffmpeg-python` (§4.1). It's not that his authors ignored the problem: they solved it in one way and forgot it in the other. **A discipline to be remembered at each point of invocation is not a defense**; we have to close it once, in the
> construction of the process, where no way can skip it.
>
> Evidence: `video-audio-mcp` **the MCP session hangs** in the most common conversion (recoding format change), because FFmpeg inherits the JSON-RPC pipe as `stdin` and he's waiting for someone to answer him `Overwrite? [y/N]`. Measured: **1,4 s with `-y`, infinite `-y`.** AND `ffmpeg-mcp-lite` let go `ffmpeg` orphans alive **13 minutes** after his server died.

---

## 10. Raw data index

In `bench/salidas-mcp-refs/multimedia/`:

| File | Contents |
|---|---|
| `gen_specs.py` | generates all `*.spec.json` (with Windows routes in normal bar) |
| `verificar_salidas.py` | disc verification: magical bytes + `ffprobe`/`magick` |
| `cat_vam.json`, `cat_lite.json`, `cat_img.json` | Phase 1, complete catalogs with schemes |
| `conv_vam.json`, `conv_lite.json`, `conv_img.json` | Phase 2, conversions |
| `deadlock_vam.spec.json` + `.stderr.log` | Phase 2b, blocking by MCP. **There is no `.json` the session died before it could write — that absence is evidence** |
| `err_vam.json`, `err_lite.json`, `err_img.json` | Phase 4, errors |
| `verificacion.json` | Phase 2c, Exit Verification |
| `*.spec.json`, `*.stderr.log` | inputs `stderr` of each probe |
| `salidas/`, `salidas_lite/` | files converted |
| `corrupto/` | truncated files for the phase of errors |
| `repro/` | isolated reproduction of the deadlock §4.1: `t.gif` and `dead.gif` (**0 bytes**, which leaves the primary attempt and triggers the blockage) and `stderr_ffmpeg_tipico.txt` (the dumping 1.037 tokens of §7.1) |

Total weight of raw data: **4,3 MB**. The large duplicates of the reproduction (a copy of the GIF and the MKV that are already in place) have been discarded `salidas*/`); files are kept
**0 bytes**, that are evidence and not residue.

**This agent didn't change** `bench/scripts/mcp_probe_bin.py` nor `bench/salidas-mcp/mcp_probe.py`, and no variant of the harness was needed.

**Traceability Note (MEASURED):** all measurements of this report were taken with the version of the harness **13.632 bytes** in force until 21:57 (last written result: `conv_lite.json`, at 21:56:59). At **22:03** the file went to 15.482 bytes when adding `UMBRAL_B64_CHARS = 512` and function `_base64_dentro_del_texto()` — that is, **exactly the detector whose absence
argues in §3.4**. The change is after the last measurement and **does not affect any figure in this report**; is recorded so that the one who reproduces the probes knows that with the current harness the pattern `CONTENIDO ENCUBIERTO` **it should be detected only**, and responses
`image-worker-mcp` with `outputImage=true` they'd stop labeling like `PROSA`/`ASA`.
