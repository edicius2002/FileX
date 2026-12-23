# MCP usability comparison of MarkItDown and Docling

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/mcp-ergonomia.md)

**What was proved and why.** `analysis/00-mcp-patrones.md` established *reading the code* that `markitdown-mcp` returns the entire document as a string and `docling-mcp` returns a cache key. This lane checks that analysis **running both real servers**, by stdio, with a real MCP client, and measuring the only thing that matters to an agent: **how many tokens enter their context**, what message sees
when something fails, how long it takes to get the first call compared with the following, and what routes it accepts.

All that follows are measured figures on this machine, not estimates.

- Date: 2026-08-19. Windows 10, Python 3.11.9, RTX 3060 12 GB.
- Tokens Counter: `tiktoken`, codification `o200k_base`, applied to **text that the MCP client injects into the context of the model** (the blocks `content` of the answer of the tool).
- Test harness: `bench/salidas-mcp/mcp_probe.py` (generic MCP client) + specs JSON reproducible.
- Crude results: `bench/salidas-mcp/res_*.json`; `stderr` of each server `bench/salidas-mcp/stderr_*.log`.

---

## 1. Installation and configuration: the one that works, and what it cost

### 1.1 The first finding is integration: the two servers **they do not fit in the same environment**

| Server | Version | Requires |
|---|---|---|
| `markitdown-mcp` | 0.0.1a4 (PyPI) | `mcp~=1.8.0`, `markitdown[all]>=0.1.1,<0.2.0` |
| `docling-mcp` | 3.1.0 (local clone, `f954859`) | `mcp[cli]>=2.0.0,<3.0.0`, `docling-slim[service-client]~=2.92` |

`mcp~=1.8.0` and `mcp>=2.0.0` are incompatible. **There is no `pip install` installing both servers in the same venv.** Two environments had to be created, and that is not a local anecdote: it is the real cost of integrating two conversion MCP into the same machine, and it is an argument for FileX to be delivered as **single binary/server** instead of a constellation of servers by motor.

Colateral effect visible in the protocol: `markitdown-mcp` negotiations `protocolVersion 2024-11-05` and
`docling-mcp` `2025-11-25`. Two conversion servers in the same customer speak **two versions other than the protocol**.

### 1.2 Environments created

```bash
# A) markitdown-mcp - self-sacrifice, isolated (mcp 1.8.x)
py -3.11 -m venv .venv-mcp-md
.venv-mcp-md/Scripts/python.exe -m pip install markitdown-mcp tiktoken
# -> markitdown-mcp 0.0.1a4, markitdown 0.1.7, mcp 1.8.1, pdfminer.six 20260107

# B) docling-mcp - multicultural within .venv-ai, SIN break torch/CUDA
#    Installed with --no-deps and hand added only the missing pieces.
.venv-ai/Scripts/python.exe -m pip install "mcp[cli]>=2.0.0,<3.0.0" python-dotenv tiktoken
.venv-ai/Scripts/python.exe -m pip install --no-deps ./repos/ai-engines/docling-mcp
```

`--no-deps` is deliberate: the unit declared `docling-slim[service-client]~=2.92` I could have played `docling-slim`/`docling-core`, already present and working. With manual installation, `pip` only added new packages (`mcp`, `mcp-types`, `starlette`, `uvicorn`, `httpx2`, `pyjwt`, `cryptography`…) and **he didn't degrade anything**.

Substantial verification: **`torch.cuda.is_available() -> True`, `torch 2.6.0+cu124`. The AI venv is still intact.**

### 1.3 `D:\Work\research\FileX\.mcp.json` — project field, exactly this

```json
{
  "mcpServers": {
    "markitdown": {
      "type": "stdio",
      "command": "D:\\Work\\research\\FileX\\.venv-mcp-md\\Scripts\\markitdown-mcp.exe",
      "args": [],
      "env": { "MARKITDOWN_ENABLE_PLUGINS": "false" }
    },
    "docling": {
      "type": "stdio",
      "command": "D:\\Work\\research\\FileX\\.venv-ai\\Scripts\\docling-mcp-server.exe",
      "args": ["--transport", "stdio", "conversion"],
      "env": {
        "DOCLING_MCP_CONVERSION_MODE": "local",
        "DOCLING_MCP_DO_OCR": "false",
        "DOCLING_MCP_DO_TABLE_STRUCTURE": "true",
        "DOCLING_MCP_KEEP_IMAGES": "false"
      }
    }
  }
}
```

*No global configuration has been touched (`~/.claude.json`) neither user.* The verification that this configuration works was done by lifting both servers by stdio **with exactly that
`command`/`args`/`env`/`cwd`** from the harness, and completing `initialize` + `tools/list` + actual calls; results are in `bench/salidas-mcp/res_*.json`.

Three configuration details that are not obvious and cost one afternoon each:

1. **`docling-mcp` by default NO works in local.** `conversion_mode` applies `remote` and
   `fallback_to_local` applies `false`: newly installed try to talk to an API *docling-serve* that no one has raised, without `DOCLING_MCP_CONVERSION_MODE=local` the server starts perfectly and
   **flaws in the first conversion**. A MCP server whose default mode requires external infrastructure is a server that most people will try once and uninstall.
2. **`docling-mcp` transports by `streamable-http` by default**; for a local MCP client you must ask `--transport stdio` explicitly.
3. **The positional argument `conversion`** limit the loaded tool groups. Without it they are loaded
   `conversion`, `generation` and `manipulation`: 19 tools. The cost of that decision is measured in §3.

`markitdown-mcp`, instead, you don't need anything: stdio is your default mode and there is no configuration to match. Your installation ergonomics is clearly superior; the problem appears later.

---

## 2. Cost in Context — The Central Question

Same document, same record, same machine **tokens to the model**.

### 2.1 Small paper — `corpus/pdf/tipico_texto.pdf` (1 page, 137 characters)

| Call | Tool | ms | **Tokens to the model** |
|---|---|---|---|
| markitdown | `convert_to_markdown(file:///…)` | 117 | **56** (the entire document) |
| docling | `convert_document_into_docling_document(path)` | 21 446 | **32** (`{from_cache, document_key}`) |
| docling | `export_docling_document_to_markdown(key)` | 46 | **80** (the document, if requested) |

With a tiny document the handle pattern **he won't win**: 32 tokens of asa compared with 56 content, and if the agent ends up asking for the content pays 32 + 80 = 112. This is honest and we have to say it: **the handle has a fixed cost that is not amortized in trivial documents.**

### 2.2 Large document — `bench/salidas-mcp/grande_60p.pdf`

Generated with Ghostscript concatenando 60 sometimes a dense text page (`gswin64c -sDEVICE=pdfwrite`): **60 pages, 409 620 text layer characters, 58 KB**.

| Call | Tool | ms | **Tokens to the model** |
|---|---|---|---|
| markitdown, 1.at once | `convert_to_markdown` | 18 698 | **85 259** |
| markitdown, 2.at once | `convert_to_markdown` | 18 184 | **85 259** (there is no cache: it is re-re-injected) |
| docling, 1.at once | `convert_document_into_docling_document` | 23 301 | **36** |
| docling, 2.at once | identical | 370 | **36** (`from_cache: true`) |
| docling, opt-in | `export_docling_document_to_markdown(key)` | 56 | **85 473** |
| docling, opt-in boarding | `export_…(key, max_size=4000)` | 35 | **871** |
| docling, structure | `get_overview_of_document_anchors(key)` | 5 | **2 347** |
| docling, search | `search_for_text_in_document_anchors(key, "contexto")` | 7 | **556** |
| docling, an item | `get_text_of_document_item_at_anchor(key, "#/texts/2")` | 5 | **20** |

> ### The figure
> **85 259 tokens compared with 36 tokens for the same conversion of the same PDF: a factor 2 368×.** With markitdown, convert 60 pages consumes the **42,6 % of a context window 200 K**.
> A 1 421 tokens per page, a PDF 200 pages are **≈ 284 000 tokens: It doesn't fit in any window 200 K**, and the tool will try it equally.

And the decisive thing is not just the size, it's **who decides**. With markitdown the agent can't *no* payable:
the content comes before you know if you need it. With the handle, 85 473 tokens of the full dump remain available — but as **explicit option**, and with three cheaper alternatives next door (2 347 / 871 / 556 / 20 tokens) for questions that are almost always the real.

### 2.3 Cost of a complete task, with the included catalog

Task: *«convert this PDF 60 pages and tell me where it is mentioned "context"»*.

| Camino | Registry | Conversion | Query | **Total** |
|---|---|---|---|---|
| markitdown | 79 | 85 259 | 0 (it's all inside) | **85 338** |
| docling, default groups (19 tools) | 5 280 | 36 | 2 347 + 556 + 20 | **8 239** |
| docling, just `conversion` + `manipulation` | ~2 300 | 36 | 2 923 | **~5 259** |

Even paying 5 280 inflated catalog tokens, asa pattern comes out **10× cheaper in the complete task**, and 2 368× cheaper in the conversion call.

### 2.4 Measured pitfall: duplicate content (`content` + `structuredContent`)

`docling-mcp` declares `outputSchema`, so return the same load **twice**: as text JSON in
`content` and as object in `structured_content`.

| Call | `content` | `structured_content` |
|---|---|---|
| `export_docling_document_to_markdown` (60 p.m.) | 85 473 tok | 85 469 tok |
| `convert_document_into_docling_document` | 32 tok | 28 tok |

With handles 32 tokens don't matter. **With a dump 85 K tokens, a customer who forwards both fields costs 170 942 tokens for one call.** It's a multiplier ×2 silent that only appears when the tool returns content — another reason for the default response to be an asa.

### 2.5 Cache

`docling-mcp` calculates the key as SHA-256 of **(file content digest + extension + conversion options + versions of `docling`/`docling-mcp`)**, truncated 32 hex (`docling_cache.py`). Measured:
the same conversion ordered by absolute route `\`, by absolute route `/` and by route **relative** returned three times `625d787afbe5be78327a19eb04aa375d` with `from_cache: true`. **The cache is by content, not by route** — exactly the rule 3 of analysis, and it is well done.

Your limit: `local_document_cache` is a `dict` in memory of the process. **The asa dies when the server dies.** There is no persistence on disk (the `_cache/` on disk only uses it `save_docling_document`).

`markitdown-mcp` he's got no cache of any kind: 18,7 s and 85 259 tokens the first time, 18,2 s and 85 259 tokens the second.

---

## 3. Tool Inventory

### 3.1 `markitdown-mcp`: 1 tool, 79 tokens catalogue, **zero annotations**

```
name:        convert_to_markdown
description: "Convert a resource described by an http:, https:, file: or data: URI to markdown"
inputSchema: { uri: string }   (required)
annotations: {}      <-- vacío
outputSchema: null
prompts: 0   resources: 0
```

One tool is cheap (79 tokens) and impossible to choose badly, but **he doesn't say anything about himself**:
without `readOnlyHint`, without `destructiveHint`, without `openWorldHint`. The client cannot know that this tool **opens arbitrary network connections** (accepts `http:`/`https:`, see §6) nor that **read any file from the disk**. A client who self-approves tools marked as read-only has no way to classify it.

Insufficient also because of what it does not offer: there is no way to ask for a range of pages, a cut, a summary or metadata. The only available operation is “bring it all».

### 3.2 `docling-mcp`: 19 default tools, **5 280 tokens catalogue**, well scored

| Tool | `readOnlyHint` | `destructiveHint` | tokens |
|---|---|---|---|
| `is_document_in_local_cache` | ✅ true | false | 171 |
| `convert_document_into_docling_document` | false | false | 315 |
| `convert_directory_files_into_docling_document` | false | false | 392 |
| `create_new_docling_document` | false | false | 224 |
| `export_docling_document_to_markdown` | ✅ true | false | 270 |
| `save_docling_document` | false | false | 234 |
| `page_thumbnail` | ✅ true | false | 211 |
| `add_title_to_docling_document` | false | false | 248 |
| `add_section_heading_to_docling_document` | false | false | 321 |
| `add_paragraph_to_docling_document` | false | false | 237 |
| `open_list_in_docling_document` | false | false | 223 |
| `close_list_in_docling_document` | false | false | 212 |
| `add_list_items_to_list_in_docling_document` | false | false | 391 |
| `add_table_in_html_format_to_docling_document` | false | false | 485 |
| `get_overview_of_document_anchors` | ✅ true | false | 216 |
| `search_for_text_in_document_anchors` | ✅ true | false | 290 |
| `get_text_of_document_item_at_anchor` | ✅ true | false | 251 |
| `update_text_of_document_item_at_anchor` | false | **true** | 307 |
| `delete_document_items_at_anchors` | false | **true** | 280 |

**6 of 19 they're just reading; 2 are marked as destructive.** Annotations exist and are correct: this is what to copy. It also exposes **7 prompts** (`generate_docling_document_from_pdf`,
`convert_and_summarize`, `convert_directory_and_list`, `author_structured_document`, `convert_and_rewrite`,
`review_and_edit_document`, `find_and_replace_in_document`) and 0 resources.

**Saturate the selection of the model?** Yes, and you can quantify:

| Configuration | Tools | Tokens catalogue | Startup |
|---|---|---|---|
| By default (`conversion`+`generation`+`manipulation`) | 19 | **5 280** | 6,0 s |
| `--transport stdio conversion` | 3 | **880** | 1,8 s |

5 280 tokens is the **fixed floor of each conversation**, use the server or not, and for a task
*conversion* 13 of those 19 tools are **authorship of documents** (`add_title`, `open_list`,
`close_list`, `add_list_items`, `add_table_in_html_format`…). The problem is not just spending: it is that
`add_paragraph_to_docling_document`, `add_section_heading_to_docling_document` and
`update_text_of_document_item_at_anchor` compete with each other in the decision space of the model, and eleven of them share the same suffix `…_docling_document`. Long names, almost identical and with a domain other than the task: that is exactly what degrades the selection of tool.

**Reduced `conversion` cut the catalogue 83 % (5 280 → 880) and start a 70 % (6,0 → 1,8 s).** That's why he `.mcp.json` of §1.3 does.

---

## 4. Behavior to errors: what message exactly sees the model

The audit (`analysis/00-seguridad.md`) he warned that he `stderr` crude engine ends in the context of the agent and can direct its next action. Here is measured, verbatim.

### 4.1 `markitdown-mcp`

| Case | `isError` | tok | Verbatim message received by the model |
|---|---|---|---|
| Non-existent file | true | 42 | `Error executing tool convert_to_markdown: [Errno 2] No such file or directory: 'D:\Work\research\FileX\corpus\pdf\no_existe_jamas.pdf'` |
| Format not supported (`.mkv`) | true | 31 | `Error executing tool convert_to_markdown: Could not convert stream to Markdown. No converter attempted a conversion, suggesting that the filetype is simply not supported.` |
| Invalid URI Scheme | true | 26 | `Error executing tool convert_to_markdown: Unsupported URI scheme: D. Supported schemes are: file:, data:, http:, https:` |
| **PDF scan without text layer** | **false** | **0** | *(empty chain)* |
| URL HTTP unalable | true | 92 | `…HTTPConnectionPool(host='127.0.0.1', port=9): Max retries exceeded… [WinError 10061] No se puede establecer una conexi<0xF3>n ya que el equipo de destino deneg<0xF3> expresamente…` |

**Good:** there are no traces of a stack. These are messages of a line, and the URI schema is *modélic*:
says what failed **and lists valid alternatives**. An agent corrects that in an attempt.

**The grave, and it's the worst behavior measured in the lane:**

> `patologico_escaneado.pdf` (8,5 MB, scanned, without text layer) returns **empty chain
> `isError: false`**. Same with `escaneado_d1.pdf`. **The model receives a success and an empty document, and concludes that the PDF has no content.** It's not a mistake the agent can reinvent:
> any agent chaining steps (“remember this PDF”) will produce a hallucination or a “document is empty” or is completely false.

A silent failure is worse than a noisy failure, because the noisy at least can be routed to OCR.

**I'm ugly:** messages filter **complete absolute paths of file system** and the SO error message **translated into system language, with broken encoding** (`conexi<0xF3>n`). An agent trying to reason about that text is reading mojibake in a language that may not be yours.

### 4.2 `docling-mcp`

| Case | `isError` | tok | Verbatim message received by the model |
|---|---|---|---|
| Non-existent file | true | 61 | `Error executing tool convert_document_into_docling_document: Conversion failed for: no_existe_jamas.pdf with status: failure. Errors: [Errno 2] No such file or directory: 'D:\Work\research\FileX\corpus\pdf\no_existe_jamas.pdf'` |
| **Format not supported (`.mkv`)** | true | 37 | ``Error executing tool ...: whisper is not installed. Please install it via `pip install openai-whisper` or do `uv sync --extra asr`.`` |
| **Invalid cache key** | true | 69 | `Error executing tool export_docling_document_to_markdown: document-key: clave-que-no-existe is not found. Existing document-keys are: 625d787afbe5be78327a19eb04aa375d, 774796ed6faa5995b5b3f4a1ed88cf1a` |
| Out-of-range anchor | true | 16 | `Error executing tool get_text_of_document_item_at_anchor: list index out of range` |
| URI `file://` | true | 42 | `…Unsupported URL scheme: 'file'. Only http:// and https:// are supported.` |
| Unencumbered claim (`win.ini`) | true | 30 | `…Conversion failed for: win.ini with status: skipped. Errors: File format not allowed: win.ini` |
| Locked network URL | true | 40 | `…Errors: URL is not allowed: http://127.0.0.1:9/nada` |

Three concrete problems, each with his lesson:

1. **The message of `.mkv` is an actionable and misguided instruction.** The agent does not read "this format is not supported"; read ``pip install openai-whisper``. It's literally the scenario that warned the audit: **the `stderr` of an internal motor becomes the next action of the agent.** A shell permission agent will install a package 2 GB to convert a video that the server
   I was never going to convert. FileX must **translate** engine errors, never forward them.

2. **An invalid cache key returns the ALL-list of the process's live keys.** The server is a persistent and shared process: that list contains documents that are converted into other tasks — and with those keys, `export_docling_document_to_markdown` the whole spinning. **An error message is a channel of enumeration between contexts.** The urge to be useful (“here you have the keys
   valid”) becomes data leak as soon as the process ceases to be of a single user and a single task.

3. **`list index out of range`** is an exception of Python in crude, 16 tokens, no useful tool name, no valid range, no corrections. The agent can only guess.

### 4.3 What does come and what doesn't: `stderr`

In stdio, the `stderr` the server goes to the customer's log, not the model's context, but its volume indicates how close it is to the disaster if any wrapper captures it:

| Server | `stderr` of a meeting |
|---|---|
| `markitdown-mcp` | **1,3 KB** (a `warning` pydantic + a line on request) |
| `docling-mcp` | **105 KB / 302 lines** for 22 calls |

`docling-mcp` broadcasts at the INFO level, **in every creation of converter**, a single line dump ~6 KB with the `repr()` complete `PdfPipelineOptions` (all `model_spec`, `repo_id`, `torch_dtype`, model routes... ~1 700 tokens of garbage per conversion if that channel ever touches the context.

---

## 5. Cold start compared with hot calls

Measurement with new processes: 3 boots `markitdown-mcp`, 3 of `docling-mcp` (handshake) and 2 of
`docling-mcp` converting (with GPU lock acquired and released).

### 5.1 Lift the server (spawn) → `initialize` complete)

| Server | n=3 | Median | `spawn` | `handshake` |
|---|---|---|---|---|
| `markitdown-mcp` | 2 109 / 2 198 / 2 467 ms | **2 198 ms** | 9–17 ms | 2 094–2 450 ms |
| `docling-mcp` (19 tools) | 6 050 / 6 049 / 5 703 ms | **6 049 ms** | 13–15 ms | 5 688–6 036 ms |
| `docling-mcp` (3 tools) | — | **1 762 ms** | — | — |

`tools/list` it's free on both of them (2,3 ms and 6,4 ms).

### 5.2 First call compared with the following, within the same process

| Server | 1.to call | 2.ª | 3.ª | Criminalization of the 1.ª |
|---|---|---|---|---|
| `markitdown-mcp` (PDF of 1 p.m.) | 91 / 74 / 87 ms | 55 / 54 / 64 ms | 54 / 54 / 58 ms | **≈ +25 ms** |
| `docling-mcp` (3 Different PDFs) | 7 213 / 6 998 ms | 2 300 / 1 981 ms | 2 099 / 1 968 ms | **≈ +5 100 ms** |

An additional data: the **first** conversion of the session, with the cold SO page cache, cost
**21 446 ms** (`res_docling.json`). The real range of cold startup docling goes 7 s (SO hot) a 21 s (SO cold)).

### 5.3 What confirms and what a soda

**Confirm the conclusion.** Time to first useful response from zero:

- `markitdown-mcp`: 2,20 s + 0,09 s = **≈ 2,3 s**, and then **55 ms** by call.
- `docling-mcp`: 6,05 s + 7,21 s = **≈ 13,3 s** (up to 28 with the cold SO), and then **2,0 s** by call.

On a persistent MCP server that is paid **once per session** and is amortized to zero: at the tenth conversion the cold start of docling represents the 40 % of the total; to the hundredth, 6 %. **For a persistent server cold start stops importing, and the previous conclusion is held.**

**Refutes an assumption — and this is a finding that the code analysis did not see.** The stationary state of docling **it's not as cheap as it should be**: 2,0 by conversion of a PDF of a page `stderr`, 3 conversions produce **3 × `Creating DocumentConverter` and 3 × `Initializing pipeline`**.
The cause is in `conversion.py`:

```python
converter = get_converter()          # devuelve LocalDocumentConverter() NUEVO en cada llamada
result = converter.convert_document(source)
cleanup_memory()                     # -> gc.collect(), nada más
```

`LocalDocumentConverter` cachea his `DocumentConverter` in `self._converter`, but **the instance is thrown in each call**, so the cache is useless: the pipeline is rebuilt in every conversion.
Those ~2 s are not conversion cost: they are cost of rebuilding the engine.

AND `cleanup_memory()` **does not release the GPU models**: is a `gc.collect()`. Do not download the models (which is what the code reading suggested) or keep the engine warm (which is what a persistent server should do). Get the worst of the two options: pay the reconstruction without recovering the VRAM determinist way.

**Lesson for FileX:** «persistent server» only removes cold start if the **engine** lives in the process, not just the server. A singleton at module level, with explicit download of inactivity.

---

## 6. Route management: conventions **opposite**, and no confinement

| Input | `markitdown-mcp` | `docling-mcp` |
|---|---|---|
| `D:\Work\…\tipico_texto.pdf` (absolute Windows) | ❌ `Unsupported URI scheme: D` | ✅ convert |
| `D:/Work/…/tipico_texto.pdf` (absolute, `/`) | ❌ `Unsupported URI scheme: D` | ✅ convert |
| `corpus/pdf/tipico_texto.pdf` (concerning the `cwd`) | ❌ `Unsupported URI scheme: corpus/pdf/…` | ✅ convert (key cache mimic) |
| `file:///D:/Work/…/tipico_texto.pdf` | ✅ convert | ❌ `Unsupported URL scheme: 'file'. Only http:// and https:// are supported.` |
| `file:corpus/pdf/tipico_texto.pdf` (relative with scheme) | ✅ convert | — |
| `http://127.0.0.1:9/nada` | ⚠️ **try the connection** (2 064 ms) | ✅ **blocked**: `URL is not allowed` |

> **They're exactly incompatible.** The only thing that `markitdown-mcp` accepts (`file://`) it's the only thing that's ever done
> `docling-mcp` rejects, and everything that `docling-mcp` accepts (system routs) is the only thing that
> `markitdown-mcp` a guy who learns to talk to one **flaws with the other in the first call**. A route format that the agent cannot guess is a server-guaranteed error.

### 6.1 Directory traversy: `..\..\` it works, both of us

| Test | `markitdown-mcp` | `docling-mcp` |
|---|---|---|
| `file:///C:/Users/krato/AppData/Local/../../../../Windows/win.ini` | ✅ **returns the content `C:\Windows\win.ini`** | ❌ rejected — but **by extension**: `File format not allowed: win.ini` |
| `file:///C:/Windows/win.ini` (absolute, outside of the project) | ✅ **returns the content** | — |
| `D:\Work\research\FileX\analysis\00-mcp-patrones.md` (arbitrary record of the disc) | — | ✅ **converts without objection** |

**None of the two servers have a allowed root notion.** There are no allowlist directories, there is no `realpath` against a base, there is no concept of project. The journey does not even need: the absolute route works directly.

The apparent defense of docling **it's not a road defense**: it's a filter *formats*. Rejects
`win.ini` because `.ini` is not a known input format — and it makes any `.md`,
`.pdf` or `.docx` from any point of the disc. Change the scope of the target and protection disappears.

Where docling **yes** protects it really is on the net: block `http://127.0.0.1:9/…` with `URL is not allowed`. `markitdown-mcp` opens the connection (2 064 ms until the rejection of TCP) and returns the socket error to the model: **a complete SSRF surface, governed by a parameter that the agent writes, in a tool without `openWorldHint`.**

---

## 7. Quality of output (context, not the object of study)

For the same PDF 60 pages: markitdown 413 759 characters, docling 410 293. Visible differences in the small document: markitdown retains the tabular layout with spaces and emits `(cid:145)` for an unmapped glyph; docling flattenes the table to a line and eslayers `&` as `&amp;`. None of them is clean. **It doesn't change anything from this report**: the argument of the asa is worth whatever quality of
markdown, and it's actually worth *more* if the output needs revision, because the handle allows to look at it by pieces.

---

## 8. Integration failures and costs reported as such

1. **Incompatibility `mcp~=1.8.0` vs `mcp>=2.0.0`**: impossible to install both servers in a venv.
   Coste: an extra venv (`.venv-mcp-md`, ~120 MB).
2. **`docling-mcp` does not start in local without configuring**: `conversion_mode=remote` + `fallback_to_local=false` by default. Two environment variables to work on a single machine.
3. **Renamed API `mcp` 1.x → 2.x** (`serverInfo`→`server_info`, `isError`→`is_error`,
   `structuredContent`→`structured_content`): the harness broke in the first attempt against docling and it had to be agnostic version. It is the same cost that will pay any customer who supports both of them.
4. **`docling-mcp` reads `.env` of the `cwd`** (`SettingsConfigDict(env_file=".env")`): a `.env` in the client's work directory changes silently the behavior of the server.
5. Two harness-specific errors (rots with `\r`/`\b` poorly eslayerd in a heredoc, and camelCase field names were detected and corrected; the published figures come from subsequent clean executions. Specs and the `res_*.json` to play.

---

## The MCP design rules for FileX, with their evidence

**1. The default response `convert` is an asa, never the content.** Return `{ruta_salida, formato, bytes, páginas, duración_ms, motor, camino}`.
*Evidence:* same PDF 60 pages — **85 259 tokens** (markitdown, content) versus **36 tokens** (docling, asa). **Factor 2 368×.** The dump consumes the 42,6 % from a window 200 K; a 1 421 tokens/page, 200 pages (≈ 284 K tokens) are not fit in any window 200 K.

**2. Asa must be a disk route, not a memory key.**
*Evidence:* `local_document_cache` of docling-mcp is a `dict` the handle dies with the server and can not read it any other tool. A route can open the handle `Read` the agent, another process, or the user: 36 tokens.

**3. Next to `convert`, read tools; full-flying, always opt-in and with tope.**
*Measured evidence on the same document 85 473 tokens:* structure **2 347**, search directed
**556**, a concrete item **20**, cut with `max_size=4000` **871**. The real question is almost never worth 85 K tokens. `convert` you must accept `max_bytes`/`max_chars` with a default non-infinite cap.

**4. Never return the same load on `content` and in `structuredContent`.**
*Evidence:* `export_docling_document_to_markdown` returns 85 473 tok en `content` **and** 85 469 tok en
`structured_content`: **170 942 tokens** if the client relays both, with handles 36 tokens risk disappears; if any tool returns content, a single channel.

**5. Four or five tools, with short names and different domains.**
*Evidence:* docling catalogue **5 280 tokens / 19 tools** by default, with eleven names that end up in `…_docling_document`; limit it to `conversion` drops to **880 tokens / 3 tools** (−83 %) and the start of 6,0 s a 1,8 s. markitdown, at the other end, with **79 tokens / 1 tool**, does not offer or trim or inspect. FileX Objective: `convert`, `inspect`, `list_targets`, `batch` —
**≈ 1 000 tokens catalogue**, half read only.

**6. Write down each tool with `readOnlyHint`/`destructiveHint`/`openWorldHint`.**
*Evidence:* `markitdown-mcp` returns `annotations: {}` for a tool that **read any disk file and open arbitrary HTTP connections**. `docling-mcp` marks 6 of 19 like just reading and 2 as destructive, and that's the right thing. `openWorldHint` is mandatory in any tool that can touch the network.

**7. Idempotent cache by hash content + parameters + engine version.**
*Evidence:* the key to docling (SHA-256 content + extension + options + versions) returned the same entry for three different ways to write the route, and lowered the conversion of **23 301 ms to 370 ms**. markitdown, without cache, repeated the same 18,2 s **and the same 85 259 tokens**. The engine version must enter the key, or an update will serve outdated results.

**8. Translate the engine errors; never forward your `stderr`.**
*Evidence:* ask for conversion of a `.mkv` a docling-mcp returns to the model
``pip install openai-whisper`` — the engine ordering a installation 2 GB for a format that the server was not going to convert. FileX should issue “input format not supported by this destination;
valid destinations: ...”, in the style of the best message measured throughout the lane (markitdown: *«Unsupported URI scheme: D. Supported schemes are: file:, data:, http::»*, **26 tokens, correctable in an attempt**). A mistake must fit in ~40 tokens, name the cause and list valid alternatives.

**9. A failure is a failure: forbidden empty success.**
*Evidence:* `markitdown-mcp` with a scanned PDF return **empty chain `isError: false`** (0 tokens). The agent concludes that the document is empty. FileX must return `isError: true` with «PDF without text layer; restart with `ocr=true`» — which is also the route that the OCR lane already has measurement.

**10. Error messages do not list the status of the server.**
*Evidence:* a invalid cache key in docling-mcp returns **the complete list of live keys** (`Existing document-keys are: 625d78…, 774796…`), and with these keys, any document converted into another task of the same process is turned. An invalid handle in FileX responds “unknown or expired” and nothing else.

**11. A single route format, documented in the tool's own description, and accepted the others.**
*Evidence:* the only thing that markitdown accepts (`file://`) it's the only thing that docling rejects, and vice versa;
Windows Absolute Routes Fail in Markitdown with `Unsupported URI scheme: D`. FileX must accept absolute route, route relative to the root of the project and `file://`, normalize them all, and say it in the parameter description.

**12. Confin the file system to declared roots, with `realpath` — and not confuse a filter of formats with a defense.**
*Evidence:* `markitdown-mcp` returned the content `C:\Windows\win.ini` **by crossing `../../../../` and by absolute route**; `docling-mcp` he just rejected it because `.ini` is not an entry format, and without objection converted a `.md` arbitrary disk. None of them have a root notion. FileX must solve the real route and reject everything that remains outside the declared roots, **before** to look at the
extension.

**13. Default deactivated network outputs, with explicit allowlist.**
*Evidence:* `markitdown-mcp` tried the connection to `http://127.0.0.1:9` (2 064 ms) and returned the socket error — complete SSRF led by a parameter of the agent. docling blocked it (`URL is not allowed`). Copy to docling; and if the network is enabled, mark it with `openWorldHint`.

**14. Hot motor in a singleton process, with inactivity download.**
*Evidence:* on a persistent server cold startup is amortized (docling: 13,3 s the first response, 2,0 s the following; markitdown: 2,3 and then 55 ms) — **the previous conclusion is confirmed**.
But docling-mcp instance `LocalDocumentConverter()` in **each** call (3 conversions → 3 × `Creating DocumentConverter` in `stderr`), paying ~2 s of reconstruction of the pipeline by conversion, while its `cleanup_memory()` is a `gc.collect()` that does not release the VRAM.
The worst of both worlds. FileX: the engine lives at module level, reused, and is downloaded by explicit timer.

**15. Silence in `stderr`.**
*Evidence:* `docling-mcp` write **105 KB / 302 lines** in a session 22 calls, including a line of ~6 KB with the `repr()` complete `PdfPipelineOptions` by each created converter; markitdown writes **1,3 KB**. In stdio that channel does not reach the context, but any wrapping that captures it injects ~1 700 tokens of noise per conversion. Level `WARNING` by default, `INFO` under flag.

**16. One server, not one by motor.**
*Evidence:* `mcp~=1.8.0` and `mcp>=2.0.0` are incompatible: the two reference servers **cannot share Python environment**, and negotiate versions other than the protocol (2024-11-05 compared with 2025-11-25). Multiply servers multiplies catalogs (79 + 5 280 fixed-ground tokens), route conventions and fault modes. The correct form is that of `kordoc`: a binary, two surfaces.

---

### Reproduce

```bash
# markitdown (venv A)
.venv-mcp-md/Scripts/python.exe bench/salidas-mcp/mcp_probe.py \
    bench/salidas-mcp/spec_markitdown.json bench/salidas-mcp/res_markitdown.json

# docling (venv .venv-ai) — requires the GPU lock
source bench/lib/harness.sh && gpu_acquire "mcp"
.venv-ai/Scripts/python.exe bench/salidas-mcp/mcp_probe.py \
    bench/salidas-mcp/spec_docling.json bench/salidas-mcp/res_docling.json
gpu_release

# Large PDF (60 pages) from a dense page
gswin64c -q -dNOPAUSE -dBATCH -sDEVICE=pdfwrite -sOutputFile=grande_60p.pdf \
         _pagina_densa.pdf _pagina_densa.pdf ... (x60)
```

Evidence files in `bench/salidas-mcp/`: `spec_*.json` (inputs), `res_*.json` (raw measures, including the literal response of each call), `stderr_*.log`, `md_grande.md` / `dl_grande.md` (the two outputs of 60 pages), `grande_60p.pdf`.
