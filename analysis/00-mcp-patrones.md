# MCP Patterns: Strengths and weaknesses of reference implementations

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-mcp-patrones.md)

Analyzed on `markitdown-mcp` (Microsoft, Officer), `docling-mcp` (IBM, 709 ⭐) and `kordoc` (1.7k ¢, CLI+MCP in a binary).

> **State: AL DAY (21/08/2026, 03:30).** Corrections implemented **4 and 5 of `RESULTADOS-MCP.md` §12** —the rule 1 rewritten on the binary case measured and `cleanup_memory()` model degraded to antipatron— **and those of the table 12 of `bench/mcp-cabos-sueltos.md` §6** that touch this document (not 1, 2, 3, 5, 6, 7, 9, 10 and 11), more measured in `bench/saturacion-herramientas.md`. Each correction is marked on your site with **what was believed** and **what was measured**.
>
> **The two that change the design the most:**
>
> 1. **The annotations `readOnlyHint`/`destructiveHint` They don't get to the model** in Claude Code 2.1.238: just cross `description` and `inputSchema`. The warning goes in the description; **the defense, at the core** (rule 2).
> 2. **`-y` necessary and NOT enough** against the deadlock of FFmpeg: with `stdin` inherited hang **2 of 5**; with `stdin=DEVNULL`, **0 of 5**. Result **as measured causal A/B** within a real MCP session (reglation 6).

## The design error: return the content

`markitdown-mcp` is the most widely used conversion MCP and exposes **one tool**:

```python
@mcp.tool()
async def convert_to_markdown(uri: str) -> str:
    """Convert a resource described by an http:, https:, file: or data: URI to markdown"""
    return MarkItDown(...).convert_uri(uri).markdown
```

Returns **the entire document as string**, i.e., directly to the context of the model. A PDF 200 pages are tens of thousands of tokens shot in.

> **MEDIA Corrigendum (20/08/2026).** This document stated here: *«And for binary outputs — a MP4, a PNG — the pattern simply does not exist.»* **It's fake.** `image-worker-mcp` returns the entire image with a boolean (`outputImage: true`), **as base64 inside a JSON string in a `TextContent`** — invisible to a written rule on protocol content types. The same conversion passes **71 to 6.218 tokens (×87)**. The opposite was believed because the ecosystem was read `ImageContent`/`BlobResourceContents`, and the pattern doesn't travel around: `bench/mcp-refs-multimedia.md` §9.3 and `RESULTADOS-MCP.md` §3.

## The correct pattern: return a handle (*handle*)

`docling-mcp` solves it well: convert, **guard in a local cache** and returns a **key**, not content:

```python
@mcp.tool(
    title="Convert document into Docling document",
    annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False),
)
def convert_document_into_docling_document(source: str) -> ConversionOutput:
    converter = get_converter()
    result = converter.convert_document(source)
    cleanup_memory()      # NO libera VRAM: es un gc.collect() — ver regla 4
    return result         # -> {document_key, ya_estaba_en_cache}
```

In addition: tool apart `is_document_in_local_cache()` to avoid conversions, and `ToolAnnotations(readOnlyHint/destructiveHint)` to let the MCP client know what operations are safe.

## Rules that FileX should follow

1. **Return route + metadata, never converted content.** `{ruta_salida, formato, bytes, duración_ms, motor_usado, camino_recorrido}`. And with three precisions that were needed after measuring the binary case (`bench/mcp-refs-multimedia.md` §9.3):
   - **«Contents» includes binary in any encoding**: `ImageContent`/`AudioContent`, `BlobResourceContents`, and **also base64 embedded in a `TextContent` or in a JSON field**, that is the way it actually appears in the ecosystem.
   - **The operating criterion is the size of the response, not its type.** All response must fit in **≤200 tokens** safe `inspect`. If it exceeds it, it is a design failure, regardless of the type of content. A reviewer that audits looking `ImageContent` **not detecting the antipatron**; tokens do rat him out.
   - **No exception for size for images.** It was explicitly evaluated: a **0,93 tokens/byte** the profitability threshold is in **1-2 KB**, below an icon. A miniature of 10 KB costs **132×** your route. **FileX tool signature doesn't change.**
   - **PREcision (21/08/2026, `bench/mcp-cabos-sueltos.md` §1.3):** the 0,93 tok/B are the cost of **base64 inside text**. A **`ImageContent` native** through the real customer costs **by pixel, not by byte**: **~2.814 tokens** measured for `tipico.png` (42.855 B, 1920×1080), compared with the ~39.855 base64 undercover and **32-72 of the asa**. Prediction `w×h/750` gives 2.765: match. **The conclusion does not change, it reinforces:** the `ImageContent` native ×14 cheaper than the antipatron and still **×39 to ×88 more expensive than returning the route**. And the operational criterion remains **response tokens**, 'Cause it's the only thing that catches the two tracks.
2. **Write down each tool** with `readOnlyHint`/`destructiveHint`. Convert creates files; overwriting destroys. The customer must be able to distinguish it. **De 5 conversion servers probed only docling anota**: doing so is differential advantage, not alignment with the norm.

   > **MEDIA Corrigendum (21/08/2026, `bench/mcp-cabos-sueltos.md` §1.2).** This document presented annotating how *«a real differential advantage»* without a nuance. **Measure against Claude Code 2.1.238 —the most likely actual customer—notating makes any observable difference.** From what the server declares, to the model **they just cross him `description` and `inputSchema`**. **They don't cross** `annotations.readOnlyHint` / `destructiveHint` / `idempotentHint` / `openWorldHint`, nor `annotations.title`, nor the `title` of the tool, `_meta`, nor `outputSchema`, nor `icons`. **And they don't change the permission either:** a marked tool `readOnlyHint=true, destructiveHint=false` was **denied equal** with default permission mode.
   >
   > Clean test was a declared tool `destructiveHint=true`: **the model knew it was destructive only because the author wrote it within the description**. In the words of the client himself: *«The annotations of the protocol do not cross to the model; it only crosses the description.»*
   >
   > **The rule is maintained** —is cheap, is correct according to the specification and other customers can use it— **but it can't be the place where a security warning lives `description`; the defense, at the core** (rule R10 of `RESULTADOS-MCP.md` §10).
   >
   > **AND `structuredContent` doesn't buy anything from the model side either:** a tool with `structured_output=True` and a `outputSchema` delivered an indistinguishable text line from a `TextContent` with the same JSON hand-series, **without the `outputSchema` to the**. Confirms otherwise the uncomfortable data `RESULTADOS-MCP.md` §4.
3. **Idempotent cache by hash content + parameters.** If the agent asks twice the same, the second is free. `docling-mcp` it does it by document key; with hash it is more robust.
4. **Release GPU models after work**, or the sidecar is holding the 12 GB of the 3060 indefinitely. **MEDIA Corrigendum:** this document quoted `cleanup_memory()` docling-mcp as the model to follow. `bench/mcp-ergonomia.md` rule 14 measured that **it's just a `gc.collect()`: does not release VRAM or keep the engine warm** — the worst of both worlds, because it also reinstates `LocalDocumentConverter()` in every call (~2 s). **The intention is copied, not the implementation:** what is needed is the LRU registry arranged by VRAM bytes with TTL of `PLAN-ORQUESTADOR.md` §4.5, with explicit release of the model.
5. **Little catalog, measured in tokens — not "powder tools"».** markitdown exposes 1 (insufficient), docling-mcp more than 10. For FileX: `convert`, `inspect`, `list_targets`, `batch` — four, and half are read-only. **But the number is not the budget: the cost per tool varies ×11** (79 tokens en `markitdown.convert_to_markdown`, **875** in `image-worker.resize_image`, which states 25 parameters described). **The budget is set in catalog tokens: ≤1.200 for the four** (`RESULTADOS-MCP.md` §4).

   > **MEDIA Corrigendum (21/08/2026, `bench/saturacion-herramientas.md`), and it goes against what this rule was saying.** This document stated that docling-mcp with "more than 10» tools *«starts saturating the model selection»*. **It's a hypothesis, and with 540 executions are not maintained:** the catalogue **27** tools right **100 %/98 %** (Haiku/Sonnet, permissive success) against the **85 %/77 %** of **8**, with **0 %/2 %** against the **15 %/17 %**. **The big catalog chose better, not worse** (p < 0,001 remove redundancy didn't improve anything either: (27) vs. C (14, the same ones, except the 13 subsumed) da **100 % vs 100 %**.
   >
   > **What is paid, and worse than it was believed: the catalogue travels in CADA shift, with a multiplier of ×2,0–2,6.** A catalogue of 7.886 tokens cost **≈19.000–23.600 tokens of entry on request**; the typical exchange were **2,1 shifts**. **The ≤1.200 budget tokens are ≈2.400–3.100 on request**, and that's the number to be compared with the window.
   >
   > **The rule survives, with its changed justification: few tools are exposed by COST, not because the model is satured.**

6. **`stdin=DEVNULL` in the construction of the process. It is the defense, not a complement — MEASURED A/B (`bench/mcp-cabos-sueltos.md` §4.3).**

   All subprocess runs with **`stdin=DEVNULL` first**, and **after** non-interactive flags (`-y`, `-nostdin`), with timeout on the server side and killing the process tree.

   **`-y` necessary and NOT enough.** Two identical MCP tools saved on one line, running the same sequence **with `-y` everywhere** and on **new output routes**:

   | Tool | Difference | Hanging |
   |---|---|---:|
   | `conv_heredado` | `stdin` don't touch → inherits the JSON-RPC pipe | **2/5** |
   | `conv_devnull` | **`stdin=subprocess.DEVNULL`** | **0/5** |

   **And the variable that shoots it is narrow: it is not "a pipe", it is the pipe that the MCP server is reading at the same time** — outside MCP, with mute pipes, 0 of 15 sequences hung. **The child and the server reading loop compete for the same descriptor.**

   > A review that conforms to “Does it go `-y`?» **it's good for a code that hangs the session 40 % of the times**. AND `-nostdin` is another flag more than to remember to put at each point of invocation. **`stdin=DEVNULL` in the builder you can not forget, because there are no points of invocation: there is one.**
   >
   > **And killing the tree doesn't always reach the grandson:** a `ffmpeg.exe` survived a `taskkill /F /T` on the server **explicit inventory** of processes released (job object in Windows, process group in POSIX).

7. **Declared coverage is a security requirement, not comfort — MEASURED (`bench/saturacion-herramientas.md` §3.5 and §7.2).**

   **When the catalogue does not cover what is requested, the model does not abstain: it calls the tool more similar and declares success with a false data.** It happened at the **15–17 %** of requests with the catalogue of 8. Verbatim response measure: *«has been created with re-codified audio in AAC, reducing bitrate from 320 original kbps»* — the data is **false**, the 96 kbps orders **not implemented**, and **there was no mistake**.

   - **`list_targets` is the mechanism that prevents this**: the only tool you can say, in time of execution and without inventing, what conversions exist. It must be the canonical answer to “Can I make X?».
   - **`convert` explicitly fails** compared with an unsupported combination, naming the alternative. **Silence is the dangerous mode of failure, not the mistake.**
   - **The description declares the limits, not only the capacities.** The three reference servers describe what they do; **none describe what he does not**, and that's where the silent failures occur.
   - **Each parameter carries its `description` in the scheme.** **MEASURED: 0 of 193 parameters** of the three reference catalogues carries it — FastMCP derives the outline of the type annotations and leaves semantics in the docstring. It is what produces cases like `add_b_roll`: a `array of object` without a single key and a description that refers to “previous items».
   - **Regression test:** a set of requests **outside** of FileX Coverage **whose criterion of correctness is abstention**. It's the only one that detects this fault mode.

## The covert antipattern is PROTECTED BY TESTS — MEASURED (21/08/2026)

`bench/mcp-cabos-sueltos.md` §3 finally executed the suite `image-worker-mcp` (`npm install --legacy-peer-deps`, because without him fails `ERESOLVE`; 702 packages, 177,3 MB): **117 tests 6 files, 6,43 s, 0 failures.** Three things the suite delatates and they didn't go out to read the code:

1. **Returning the entire image within the text is not a carelessness: it is contracted behavior.** The two HEIC tests claim `resultContent.image.startsWith('data:image/jpeg;base64,')`. **Anyone who removes the antipatron breaks the suite.** The pattern is published, alive and defended.
2. **Form matrix:** base64 does not travel raw, travels with prefix **`data:image/…;base64,`**. A written detection rule on "base strips64 ≥512 characters" catches it the same, but it is appropriate to know the exact form.
3. **The cast of the suite is the government data:** **75 of 117 tests (64 %) test three backends up to the cloud** and **only 13 the conversion of images**, that is the only thing FileX cares about this repo. **A `6 passed / 117 passed` green says much less than it seems.**

**And yet it has the best criterion of lane assertion, which is what to copy** (`tests/tools/sharp.test.ts:369-380`): the test **open the output** and affirms its real properties (`sharp(buffer).metadata()` → `format`, `width`, `height`), instead of conforming to `exists()` plus a successful subchain — which is what it does `ffmpeg-mcp-lite`, where **a file 0 bytes would pass**.

> **For FileX suite there is no winner: one axis is taken from each.** De `ffmpeg-mcp-lite`, **structure** (synthetic fixtures with `lavfi`, `skip` by environment, `test_*.py` by tool) and **zero binary compromised in the repo**. De `image-worker-mcp`, **the assertion criterion** and the correct casting: **the vast majority of fast and isolated, a few of slow integration with real files**.
>
> **With a correction that neither of us does well:** in `image-worker-mcp`, `fs.writeFileSync` **it's mocked** — the test captures the buffer, **he writes it himself** and then read it. **A failure in how the tool writes on disk would not catch it.** For FileX, whose doctrine is that **the output on disk is the product**, the assertion has to run over **the file that wrote the code under test**.

## kordoc: the form that FileX should have

`chrisryugj/kordoc` (MIT) has `src/cli.ts` (1205 lines) and `src/mcp.ts` (1177 lines) **in the same code base**: a binary, two surfaces. It is exactly the form of delivery chosen for FileX.

### How much the MCP layer really costs
The two surfaces weigh almost the same. **But not because the logic duplique MCP**: `mcp.ts` imports the shared core (`parse`, `detectFormat`, `blocksToMarkdown`, `compare`, `extractFormFields`… from `./index.js`). Your volume is divided into three things that the CLI does not need:

1. **87 zod schema statements** — each defined parameter and *described in natural language*, because the one who reads the description is a model.
2. **Sanitation of routes** — `realpathSync`, `resolve`, `isAbsolute`, existing checks. An agent can ask for any route; the CLI writes it by a person.
3. **Miscellaneous classification** — `sanitizeError`, `classifyError`, `KordocError`: convert exceptions to messages that the model can use to correct.

**Estimate for FileX:** budget the MCP layer as a work comparable to that of the CLI, not as an afternoon wrapper. What is reused is the core; what to write is the contract with the model and the isolation of the file system.

> **Matiz MEASURED (20/08/2026):** in kordoc the healing of routes **no** is in the shared core. `KORDOC_ROOT` only applies the MCP surface: `src/cli.ts` it doesn't matter `safePath` nor `assertWithinRoot`, and the CLI read a file out of the root with `exit=0`. I mean, the two surfaces **do not share the confining**. For FileX, you will have four (CLI, MCP, watcher, API), the rule is the R10 of `RESULTADOS-MCP.md` §10: **validation lives in the core, not on the surface.**
