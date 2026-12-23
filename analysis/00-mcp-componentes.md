# 00 — MCP Components: Sources and implementation status

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-mcp-componentes.md)

**Consolidation `analysis/00-mcp-filesystem.md` (56 KB) and `analysis/00-mcp-multimedia.md` (90 KB)**, more than was already set `analysis/00-mcp-patrones.md`, `analysis/kordoc-y-mcps-menores.md` and `bench/mcp-ergonomia.md`.
Close the phase 1 of `PRUEBAS-MCP-REFS.md` §5.

The two origin analyses are 146 KB of prose. This document is what you read when you build: **a row per specific piece, with your appointment, your license and your verdict.** It does not repeat the reasoning — it is in the originals, and each row points to the section that holds it.

**Method.** Synthesis and reading. Nothing executed, nothing installed, without GPU. I have verified in the source code
`repos/mcp-refs/` a sample of the most valuable quotations (the 12 marked with ✔ in the master table); the rest is moved as the origin analysis left, keeping their marks `[no verificado]`. Where I found that an origin analysis was wrong, I didn't smooth it: it's in §3.

**The four veredicto tags**, and used exactly like that:

| Tag | It means |
|---|---|
| **Copy verbatim** | Permissive license and fits unadapted. It includes zero cost design patterns, where "copy" is to make the decision, not the text |
| **ADAPT** | The idea serves, the code must be rewrite it **he says that we have to change** |
| **REFERENCE** | It is read and reimplemented, never copied — by license, by language, or because the concrete behavior is disputeable |
| **REJECT** | For the reason, for no one to reconsider |

**License notice that corrects the entire project: `modelcontextprotocol/servers` it's not MIT in dry.** See §3.1.
In the license column appears as `MIT/Apache-2.0 (transición)`.

---

## 1. Master table: component → repo → verdict

Routes relating to `repos/mcp-refs/`, except the row marked `ai-engines`. ✔ = quote verified by me in the code.

### 1.A File System Reliance — `servers/src/filesystem`

It's the answer to the question 4 of §2, and correction `PLAN-ORQUESTADOR.md` §4.6.

| Component | Repo | File: line | License | Verdict | Adoption Cost | What solves in FileX |
|---|---|---|---|---|---|---|
| `isPathWithinAllowedDirectories` — preached pure containment, without E/S | `servers` | `filesystem/path-validation.ts:11-86` | MIT/Apache-2.0 (transition) | **ADAPT** | ~4 h | The core of the white root list. **Change:** `startsWith(dir+sep)` → `PurePath.is_relative_to`; `path.resolve` → `os.path.abspath` (**no** `Path.resolve()`, following links); add `os.path.normcase` to close the Windows Capital Hollow |
| `+ path.sep` against vulnerability of prefix ✔ | `servers` | `filesystem/path-validation.ts:84` | MIT/Apache-2.0 | **Copy verbatim** | 1 line | That `/home/u/proyecto_backup` don't fall inside `/home/u/proyecto`. Test that fixes it: `__tests__/path-validation.test.ts:63` |
| Rejection of null bytes on route and on allowlist | `servers` | `filesystem/path-validation.ts:23-25`, `:47-49` | MIT/Apache-2.0 | **Copy verbatim** | 2 lines | Truncation `foo.txt\x00.png` |
| Empty allowlist = deny all | `servers` | `filesystem/path-validation.ts:18-20` | MIT/Apache-2.0 | **Copy verbatim** | 1 line | Fail-closed. A configuration failure does not open the disk |
| Discipline «Lexicon Preached BEFORE touching the disk» ✔ | `servers` | `filesystem/lib.ts:107-111` | MIT/Apache-2.0 | **Copy verbatim** | zero (decision) | Attach the oracle of existence to the interior of the allowlist: for the outside, the disc is never consulted |
| Double validation: route requested **and** actual path ✔ | `servers` | `filesystem/lib.ts:108` and `:118` | MIT/Apache-2.0 | **Copy verbatim** | zero (pattern)) | Symbolic links that point out, including anaity chains |
| Always return the canonical route by calling you ✔ | `servers` | `filesystem/lib.ts:121` | MIT/Apache-2.0 | **Copy verbatim** | zero (pattern)) | That no later layer—or the FFmpeg subprocess—revises the path that the model wrote |
| ENOENT branch → validate the **directory real father** | `servers` | `filesystem/lib.ts:122-137` | MIT/Apache-2.0 | **ADAPT** | ~2 h | Imprescindible for files of **output**, that by definition do not exist. **Change:** `os.path.realpath(p, strict=True)` (with `strict=False` the whole branch is lost) |
| Save on the allowlist the original form **and** the resolute ✔ | `servers` | `filesystem/index.ts:41-67` | MIT/Apache-2.0 | **ADAPT** | ~2 h | Without this, a root linked (macOS) `/tmp`→`/private/tmp`, or any symlink of convenience) denies everything. **Change:** only the translation to Python |
| Inaccessible root filter + abort if there is no | `servers` | `filesystem/index.ts:70-88` | MIT/Apache-2.0 | **ADAPT** | ~1 h | Fail-closed at start |
| `expandHome` (`~`, `~/…`) | `servers` | `filesystem/path-utils.ts:119-124` | MIT/Apache-2.0 | **ADAPT** | 15 min | **Change:** `os.path.expanduser` of Python also expand `~usuario`, thing that the reference **no** the conservative is not to allow it |
| Windows drive root management (one case-insensitive point) | `servers` | `filesystem/path-validation.ts:77-82` | MIT/Apache-2.0 | **ADAPT** | ~1 h | **Change:** generalize with `normcase` instead of treating only the letter of unity |
| Scripture with flag `'wx'` + `rename` at the | `servers` | `filesystem/lib.ts:161-185` | MIT/Apache-2.0 | **ADAPT** | ~3 h | Do not write through a pre-existing link. **Change:** `os.open(O_EXCL)` + `os.replace`, and temporary **al staging private**, not by fate |
| TOCTOU test cases, as a catalog of gaps to close | `servers` | `filesystem/__tests__/path-validation.test.ts:679`, `:784`, `:932` | MIT/Apache-2.0 | **Copy verbatim** (cases, not the code) | ~4 h portar case | They are the three holes that the reference itself demonstrates and does not cover. FileX closes them with `O_NOFOLLOW` and `dir_fd`, node doesn't have and Python does |
| `getFileStats` | `servers` | `filesystem/lib.ts:144-155` | MIT/Apache-2.0 | **ADAPT** | 30 min | Pre-translated check-in. Trivial (`os.stat`) |
| Resolution of routes relative to each permitted root | `servers` | `filesystem/lib.ts:76-96` | MIT/Apache-2.0 | **REFERENCE** | — | Discussible behavior: chooses “the first root that fits”, ambiguous with several roots. **FileX demands absolute routes and rejects relative routes** |
| `normalizePath` (WSL, `/c/…`, UNC, wrapping quotes) | `servers` | `filesystem/path-utils.ts:39-112` | MIT/Apache-2.0 | **REFERENCE** | — | Almost everything is patches for `fs` node works within WSL. Porte only UNC and drive letter if FileX supports Windows |
| `list_allowed_directories` as a tool | `servers` | `filesystem/index.ts:702-717` | MIT/Apache-2.0 | **REFERENCE** | — | Policy Decision: to publish the roots to the model is comfortable and it is disclosure. To decide apart, not to inherit |
| `searchFilesWithValidation` | `servers` | `filesystem/lib.ts:374-415` | MIT/Apache-2.0 | **REFERENCE** | — | The pattern “value each entry during the tour» (`:390`) is good; it lacks depth and results limit, and silences errors (`:407-409`) |
| Detailed error messages (4 distinguished variants) | `servers` | `filesystem/lib.ts:110`, `:119`, `:131`, `:135` | MIT/Apache-2.0 | **REJECT** | — | Existence Oracle + Escape from the Full Allowlist + **run routes out of the sandbox** (`:119` print `realPath`, that by definition is out). A single constant opaque message; the detail to stderr |
| `read_multiple_files`: serializes the error **by route** instead of spreading it | `servers` | `filesystem/index.ts:345` | MIT/Apache-2.0 | **REJECT** | — | Convert the oracle into a batch consultation: a `tools/call` with N routes = N oracle responses |
| Temporals created next to the target file | `servers` | `filesystem/lib.ts:171`, `:269` | MIT/Apache-2.0 | **REJECT** | — | If the process dies there is garbage in the user directory. FileX produces large files with processes that can die: self-staying with guaranteed cleaning |
| `read_media_file` — MIME deducted from the **extension** | `servers` | `filesystem/index.ts:280-295` | MIT/Apache-2.0 | **REJECT** | — | Antipatron for a converter: the type determines which engine is invoked, and the extension is written by the agent `isHeif` in §1.F |
| `convertToWindowsPath` (`/c/…`, `/mnt/c/…`) | `servers` | `filesystem/path-utils.ts:9-32` | MIT/Apache-2.0 | **REJECT** | — | Fully unprofitable except that FileX accepts WSL-style routes from LLM. Bugs surface |
| `applyFileEdits` (edit by text coincidence), `tailFile`/`headFile` | `servers` | `filesystem/lib.ts:194-282`, `:285-372` | MIT/Apache-2.0 | **REJECT** | — | A converter does not edit files by text or page lines |

### 1.B MCP protocol surface — `servers/src/everything`, `filesystem`, `fetch`

FileX only contemplates `tools`. This is what the protocol already offers and is not using.

| Component | Repo | File: line | License | Verdict | Adoption Cost | What solves in FileX |
|---|---|---|---|---|---|---|
| Negotiation of **roots** (init + `notifications/roots/list_changed` + fail-closed if there is no) | `servers` | `filesystem/index.ts:723-773` | MIT/Apache-2.0 | **ADAPT** | ~1 day | The allowlist feeds on the client, without manual configuration. **It's protocol, not invention** — just what `PLAN-ORQUESTADOR.md:266-271` it's for inventing `session.list_roots()` in the SDK Python **[not verified]** |
| `getValidRootDirectories` — validation of each root (`file://`, `~`, `realpath`, to stderr) | `servers` | `filesystem/roots-utils.ts:13-77` | MIT/Apache-2.0 | **ADAPT** | ~4 h | **Change the policy:** reference **replaces** the allowlist of the server (`index.ts:181`); FileX must **intersecting** with an unchanging server allowlist, because it writes files and launches processes |
| Tool annotations (`readOnlyHint`/`destructiveHint`/`idempotentHint`/`openWorldHint`) | `servers` | `filesystem/index.ts:370,400,425,629`; `everything/tools/gzip-file-as-resource.ts:50-55` | MIT/Apache-2.0 | **Copy verbatim** | ~30 min | Zero cost, immediate value: the customer decides when to order confirmation. **The four conversion reposs have zero annotations** (§2, question 3) |
| `resource_link` + session resource as output of a tool ✔ | `servers` | `everything/tools/gzip-file-as-resource.ts:94-121`; `everything/resources/session.ts:32-80` | MIT/Apache-2.0 | **ADAPT** | ~1 day | Return the output without the client guessing how to read it. **Change — and it's critical:** the `outputType:"resource"` I'll get it `compressedBuffer.toString("base64")` **whole** in the result (`:96`, `:113-119`). For a MP4 that's unviable: `resource_link` yes, `resource` with blob **only below an explicit cap**. See §3.4 |
| Progress notifications (`progressToken` of the `_meta`) | `servers` | `everything/tools/trigger-long-running-operation.ts:50-64` | MIT/Apache-2.0 | **ADAPT** | ~4 h | A conversion with OCR or a H-recoding.265 it takes minutes. Without progress the customer does not distinguish “working” from “collective”». **None of the four conversion reposs has progress** |
| Elicitation (question to ask **user**, not the model; `accept`/`decline`/`cancel`) | `servers` | `everything/tools/trigger-elicitation-request.ts:56`, `:184`, `:213`, `:218` | MIT/Apache-2.0 | **ADAPT** | ~1 day | PDF Password, Overwriting Confirmation, "This uses the GPU 8 min, Is it?" It is the point of human consent that a writer with writing has a lack of |
| `structuredContent` + `outputSchema` | `servers` | `everything/docs/features.md:19` | CC-BY-4.0 (documentation) | **ADAPT** | ~4 h | The handle as a typical object, not as a prose that the model has to pars. Respect the rule 4 of `bench/mcp-ergonomia.md`: **one single channel**, never `content` and `structuredContent` with the same load |
| Structured Logging with Level Controlled by the Customer | `servers` | `everything/docs/features.md:53-57`; `everything/server/roots.ts:47-54` | CC-BY-4.0 / MIT-Apache | **ADAPT** | ~3 h | Send "what engine the orchestrator chose and why it fell to a failedback" to the customer, instead of stderr. It fits with the rule 15 (silence in stderr) |
| `fetchSafely` — bytes limit **actual**, no header, + timeout with `AbortController` | `servers` | `everything/tools/gzip-file-as-resource.ts:180-248` | MIT/Apache-2.0 | **ADAPT** | ~4 h | If FileX accepts URLs. The Comment `:200-201` it's the point: `content-length` it's good to abort soon, but you have to count the read bytes. **Add what you need:** locking of private ranges and **re-valuation in each redirect** |
| `validateDataURI` — allowlist of schema and domain | `servers` | `everything/tools/gzip-file-as-resource.ts:135-168` | MIT/Apache-2.0 | **ADAPT** | ~2 h | Same as above. **Change:** empty allowlist = all allowed is demo choice; in empty FileX = nothing allowed |
| `fetch` — robots.txt with different Protest + AU for autonomous fetch and manual | `servers` | `fetch/src/mcp_server_fetch/server.py:23-24`, `:66-108` | MIT/Apache-2.0 | **REFERENCE** | — | Good conceptual pattern: “There is human in the loop → another policy." It is not necessary except that FileX downloads on its own |
| Tasks (SEP-1686): `taskId`, chicking, `tasks.cancel` | `servers` | `everything/docs/features.md:59-105`; `everything/server/index.ts:65-73` | CC-BY-4.0 / MIT-Apache | **REFERENCE** | — | Structured alternative to progress for minutes. It is recent: **[not verified]** support on the SDK Python. Do not commit before checking it |
| Safety notice when bindear outside localhost | `ai-engines` | `markitdown/packages/markitdown-mcp/src/markitdown_mcp/__main__.py:117-128` | MIT | **Copy verbatim** | 10 min | If FileX offers HTTP transport. It is the only thing that the official markitdown does and no one else: notice that there is no authentication and the server reads with the privileges of the user |
| `fetch` — all other (SSRF, without bytes limit, without schema filter, redirects without revalidar) | `servers` | `fetch/src/mcp_server_fetch/server.py` complete | MIT/Apache-2.0 | **REJECT** | — | **The official reference supports SSRF in its own README** (`fetch/README.md:12`). `response.text` materializes the entire body before truncating; the request robots.txt it's the first shot of the SSRF and it's without timeout |
| Sampling (the server asks for customer inference) | `servers` | `everything/docs/features.md:27` | CC-BY-4.0 | **REJECT** | — | Uncoated and no case of clear use on a converter |
| Resource subscriptions, guided prompts, completions | `servers` | `everything/docs/features.md:32-51` | CC-BY-4.0 | **REJECT** | — | Out of reach of the milestone 4. The watcher of the milestone 7 covers the useful part of subscriptions without protocol |

### 1.C Server structure and catalog size

It's the answer to the questions 2 and 3 of §2.

| Component | Repo | File: line | License | Verdict | Adoption Cost | What solves in FileX |
|---|---|---|---|---|---|---|
| Troceado `tools/<dominio>.py` + `server.py` that **only records** + `config.py` ✔ | `ffmpeg-mcp-lite` | `src/ffmpeg_mcp_lite/server.py:1-29` | MIT | **Copy verbatim** | ~2 h | The exact way FileX needs. 8 tools ≈ 811 estimated catalog tokens, within the budget ≈1 000 of the rule 5 |
| Tool functions **without decorator**, registered separately ✔ | `ffmpeg-mcp-lite` | `src/ffmpeg_mcp_lite/server.py:17-24` + `tools/*.py` (they don't matter `mcp`) | MIT | **Copy verbatim** | zero (discipline) | Core/surface separation `00-mcp-patrones.md` attributes to kordoc architecture, with two lines. The core is used by CLI, watcher, API and tests without touching anything |
| `Literal[...]` in the firm instead of validating in time of execution | `ffmpeg-mcp-lite` | `tools/compress.py:12-14`, `tools/audio.py:12`, `tools/frames.py:14` | MIT | **Copy verbatim** | ~1 h | It becomes `enum` JSON Schema: The model cannot be mistaken and **the error message that lists leftover alternatives**, because the catalogue already listed them |
| `config.py` — binary routes per environment variable, never `"ffmpeg"` literal in a tool ✔ | `ffmpeg-mcp-lite` | `src/ffmpeg_mcp_lite/config.py:10-21` | MIT | **ADAPT** | ~2 h | Parameterization of engines. **Add what you don't have:** timeouts, maximum input size, duration cap. `grep timeout\|max_\|limit` on its `src/` → **0 results** |
| Confined output to a configured directory + name derived from the input | `ffmpeg-mcp-lite` | `config.py:13-21` + `tools/convert.py:35-36` | MIT | **ADAPT** | ~4 h | **The model does not choose where to write.** It's a half-rule 12 free. **Change:** close the two leaks (`tools/merge.py:38-39` and `tools/subtitles.py:72-73` accept `output_path` arbitrary) and **add the infining**, that there is no: `resolve()` normalizes but does not compare to any root |
| `_run_ffmpeg_with_fallback` — primary attempt and degradation | `video-audio-mcp` | `server.py:332-348` | MIT | **ADAPT** | ~2 h | Automatic degradation (copiar co-decides → recodify) is correct and FileX needs it. **Change:** communicate with a **structured notice code**, not changing the word "primary" by "fallback" in a phrase (`:336`/`:340`) |
| Factory + Strategy for interchangeable backends | `image-worker-mcp` | `src/services/types.ts:49-57`, `src/services/factory.ts:8-71` | MIT | **REFERENCE** | — | Applicable to the FileX engine log, but in TypeScript and with a startup failure (Next row). The transmute reflection record (`PLAN-ORQUESTADOR.md` §4.3) you're already covering this better |
| Singleton module `config = Config()` captured by `from ..config import config` | `ffmpeg-mcp-lite` | `src/ffmpeg_mcp_lite/config.py:23` | MIT | **REFERENCE** | — | Is a **documented pitfall**: reassignment `config.config` does not affect the modules that have already captured the instance. FileX will have the same problem with the hot motor singleton (reglation 14). See the fixture §1.F |
| `RESEARCH.md`: decide the tool surface **before** to write it | `ffmpeg-mcp-lite` | `RESEARCH.md:150-334` (comparative 5 MCP FFmpeg, priority P0/P1 in §5.3) | MIT | **REFERENCE** | — | Practice, not code. It is the only one of the six repos that did it, and it is noted in the result |
| **27 flat tools, one per parameter of FFmpeg** | `video-audio-mcp` | `server.py` complete (grep `@mcp.tool` = 27 ✔) | MIT | **REJECT** | — | Rule 5 raped to the maximum. **Nine of the 27 are three lines of dictionary about the same helper** (`server.py:332-348`), and five names start by `set_video_audio_track_…`. All fit in optional arguments of 3 tools |
| Building services in the **builder** of the server | `image-worker-mcp` | `src/server.ts:18` | MIT | **REJECT** | — | If cloud credentials are missing the server **dies when it starts** even if the user only wanted to re-size, and `bin/image-worker-mcp.mjs:12` swallows the mistake `.catch(() => process.exit(1))`. A converter doesn't die for a capacity nobody asked |
| Single server **prompts**, without tools | `markitdown_mcp_server` | `server.py:48`, `:53` (there is no `@app.list_tools()` in 153 lines) | MIT | **REJECT** | — | **It's not automated**: a tool chooses the model, a prompt invokes it by the person. An agent that consults `tools/list` he sees nothing (`-32601 Method not found`, verified in execution) |
| `os.system("notify-send …")` when it starts | `markitdown_mcp_server` | `__init__.py:8` | MIT | **REJECT** | — | A stdio server does not run desktop commands when booting |
| `ls` that lists any directory of the disc, three times in the same chain | `markitdown_mcp_server` | `server.py:87-136` (grouping `:111-115`, without extension `:116-117`, numbered `:120-122`) | MIT | **REJECT** | — | Maximum cost in tokens for minimum value, and without confinement |

### 1.D Output Contract — what is returned after conversion

It's the answer to the questions 1 and 6 of §2.

| Component | Repo | File: line | License | Verdict | Adoption Cost | What solves in FileX |
|---|---|---|---|---|---|---|
| Recipe of the `ffprobe` to the fields that matter ✔ | `ffmpeg-mcp-lite` | `tools/info.py:46-88` (commentary `# Extract key information for a cleaner response`, `:48`) | MIT | **Copy verbatim** | ~2 h | The rule 3 (read acquitted) applied to the binary case: of thousands of tokens of `ffprobe` raw to a few hundred. 4 format and field 3–7 by stream. **Is the `inspect` of FileX, already written** |
| Response as **structured object** (`format`, `width`, `height`, `size`, `savedTo`, `source`) | `image-worker-mcp` | `src/tools/sharp.ts:278-297` | MIT | **ADAPT** | ~3 h | It's the only one of the four that doesn't return prose, and the fields are the right ones. **Change:** remove the base64 from the JSON (belower row) and add `duration_ms`, `motor_usado`, `camino_recorrido`, `warnings[]` — the fields `PLAN-ORQUESTADOR.md` §4.4 requires |
| Metrics of result in response (original / compressed / % reduction) | `ffmpeg-mcp-lite` | `tools/compress.py:71-81` | MIT | **ADAPT** | ~1 h | **The only tool of the four repos that tells the model if the operation got its target**, and it costs ~40 tokens. **Change:** issue it as an object, not as multiline prose |
| Extraction of frames as **projection** of a binary | `ffmpeg-mcp-lite` | `tools/frames.py:10-92` | MIT | **ADAPT** | ~3 h | A video of 10 min reads as 10 images: the closest a model can be to view the content. **Change:** the answer says how many frames and where, but **not the name pattern** (`frame_%04d.jpg` is in `frames.py:42` and never leaves the server, `:92`). The model has to guess or list the directory |
| Asa as **phrase in prose** with the route inside | `video-audio-mcp`, `ffmpeg-mcp-lite` | `video-audio-mcp/server.py:33`, `:59`, `:67`, `:336`, `:340`; `ffmpeg-mcp-lite/tools/convert.py:66` | MIT | **REJECT** | — | The three reposs arrived at the asa **by physical necessity**, and they built it wrong **changes according to the internal path** («codec copy» / «re-encoded» / «primary» / «fallback»: `ffmpeg-mcp-lite/tests/test_convert.py:22` does `Path(result.split(": ")[1])` — **parsing the route starting the message by two points.** If a test has to do that, an agent too |
| full base64 inside a text JSON, indented with `null, 2` | `image-worker-mcp` | `src/tools/sharp.ts:278-297` + `src/utils.ts:63-65` | MIT | **REJECT** | — | **The worst of the two worlds**: the model pays the cost in tokens of the image and does not obtain the multimodal capacity, because the prefix `data:` which he put before him `bufferToBase64` makes the chain **invalid** for the field `data` of a `ImageContent` MCP |
| `base64Image` as **input parameter** | `image-worker-mcp` | `src/tools/sharp.ts:22-26`, `src/tools/upload.ts:14-56` | MIT | **REJECT** | — | The binary does not cross the MCP channel in **none** address. Accepting it from the entrance cost the same as returning it |
| **Return an image to the model as `ImageContent`** | none | `grep "type: 'image'"` on `image-worker-mcp/src/` → **0 results** ✔ | — | **Download as a precedent** | — | **There is no precedent, it is a counterexample, not a reference.** FileX writes this rule from zero: `ImageContent` real, cap in constant bytes (not a boolean who decides the model, `sharp.ts:50`), and above the cap → asa with dimensions + `thumbnail` explicit |
| **Bytes threshold to decide content against handle** | none | `image-worker-mcp/src/constants.ts` are 11 lines and has no caps | — | **Download as a precedent** | — | Confirmed Egg: No repo of the six has a limit of output size. FileX's own work |

### 1.E Errors and Notices — What Message Gets to Model

It's the answer to the question 5 of §2.

| Component | Repo | File: line | License | Verdict | Adoption Cost | What solves in FileX |
|---|---|---|---|---|---|---|
| `describeError` — table `errno` → phrase, **only of the surface MCP**, and **without the route** ✔ | `kordoc` | `src/mcp.ts:84-100` | MIT | **Copy verbatim** (translating the texts) | ~1 h | **The best piece read in the entire lane.** 6 inputs, ~40 code tokens, and it is the explicit recognition that the model needs another text than the person. CLI imports `sanitizeError`/`classifyError` raw; the MCP has its own layer of tracks |
| `ParseWarning` + enum `WarningCode` of 17 codes, with `NEEDS_OCR` and explicit threshold | `kordoc` | `src/types.ts:249-277`; `src/pdf/parser.ts:257-263`; `src/pdf/quality.ts:156` (`DOC_NEEDS_OCR_PAGE_RATIO = 0.3`) | MIT | **Copy verbatim** | ~1 day | **Solve partial success and "empty success" (reglance) 9) better than nothing measured.** In binary the partial success is *more* frequent than in text: lost subtitle track, silent recodification, HEIC from which only the first burst image was read |
| Close the loop: the **description of the parameter** says what to do with the warning code | `kordoc` | `src/mcp.ts:160` («if the parseo has notice `NEEDS_OCR`, reintroduce with this option») | MIT | **Copy verbatim** | ~30 min | Auto-correction in an attempt, zero cost in execution. The output emits a coded signal and the catalog tells the model what to do with it |
| `raise` instead of `return` engine failure → `isError: true` | `ffmpeg-mcp-lite` | `tools/convert.py:63-64` (identical `compress.py:68`, `trim.py:64`, `audio.py:64`, `merge.py:70`, `frames.py:86`, `subtitles.py:104`, `info.py:43`) | MIT | **Copy verbatim** | zero (discipline) | Rule 9. **He's the only one in the four who's doing it right.** A bug is a failure |
| Previous validation messages: short, name the cause and say what to do | `ffmpeg-mcp-lite` | `tools/trim.py:28`, `tools/frames.py:30`, `tools/merge.py:25`, `tools/convert.py:31` | MIT | **Copy verbatim** | zero (silot)) | All below 20 tokens. Mutual exclusions say the way out (“use one or another”). It is the way that the rule 8 requests |
| List valid alternatives in the error message | `kordoc`, `video-audio-mcp` | `kordoc/src/mcp.ts:52` (extensions allowed); `video-audio-mcp/server.py:838` (37 effects `xfade`) | MIT | **ADAPT** | ~1 h | The pattern is the correct one (reglance) 8). **Change:** if the alternatives fit in `Literal`, the error left — the catalogue already listed them `video-audio-mcp` lists 37 effects **three times**: docstring (`:778-812`), validation (`:825-836`) and error (`:838`) |
| Along with an installation instruction, **an alternative that the model can now execute** | `kordoc` | `src/render/rasterize.ts:34-36` (`format: "svg"` + `output_path`) | MIT | **ADAPT** | ~2 h | The only good output seen before a missing unit. FileX rule: if a capacity is missing, **the message lists the destinations that are available**, and the installation instruction — if it is issued — goes behind, not in front |
| `KordocError` as a type marker for the heal | `kordoc` | `src/utils.ts:23-28` | MIT | **ADAPT** | ~2 h | The idea (allowlist **by type**, not by text pattern) is good. **Change:** add the fields `code`, `hint`, `path` instead of putting everything inside `message`, that is what forces the `classifyError` fragile below |
| `classifyError` by coincidence **message substrings** | `kordoc` | `src/utils.ts:166-181` | MIT | **REJECT** | — | Trail by construction: 9 branches over `err.message`, korean patterns, **don't look `err.code` of Node** (`ENOENT`/`EACCES`/`EISDIR` fall `PARSE_ERROR`), and a change in writing breaks the classification in silence. **FileX carries the code inside the exception** |
| `sanitizeError` binary: `KordocError` verbatim / anything else → constant | `kordoc` | `src/utils.ts:34-37` | MIT | **REJECT** | — | The two ends are bad: **filters absolute routes** when it is `KordocError` (`mcp.ts:45`, `:46`, `:71`, `:120`, `:129`) and **destroys all information** when it is not. The regime of healing depends on what kind it was instituted, not what information is safe |
| Download `result.code` when building the MCP response | `kordoc` | `src/mcp.ts:207` (uses `result.fileType` and `result.error`, drops `result.code`) | MIT | **REJECT** | — | **The machine surface exposes less structure than the human surface**: CLI does issue the codes in `--format json` (`cli.ts:176-183`). It's exactly the reverse of how it should be |
| Re-ship the `stderr` engine crude | the four | `video-audio-mcp/server.py:36` and `:344` (**two gears in the concatenated**, in 9 tools); `ffmpeg-mcp-lite/tools/convert.py:64`; `image-worker-mcp/src/tools/sharp.ts:310` | MIT | **REJECT** | — | Rule 8. **It's unanimous and unanimously wrong.** A `e.stderr` FFmpeg is banner + `configuration:` with ~50 flags + libav versions: 1,5–3 KB, 500–1 000 tokens due to failure |
| Return the error as a string with `isError: false` | `video-audio-mcp`, `markitdown_mcp_server` | the 27 tools for `video-audio-mcp`; `markitdown_mcp_server/server.py:40-41` | MIT | **REJECT** | — | Rule 9 in its purest form `markitdown_mcp_server` the exception **injected where the document would go**, preceded by «Here is the converted document in markdown format» (`server.py:72-82`). The only way the agent has to distinguish success from failure is to look for the word "Error" in an English phrase |
| Re-send `npm install` / `pip install` to model | `kordoc` | `src/index.ts:196-200`, `src/ocr/image-ocr.ts:86-89`, `src/render/rasterize.ts:34-36` | MIT | **REJECT** | — | The same sin as docling-mcp (`pip install openai-whisper`, measured on `bench/mcp-ergonomia.md` §4.2). The comment `image-ocr.ts:85` says the design **deliberately** that he may go through the healed, and inconsistency is real: four `tryImport` almost identical, **three lances `new Error` and lose track, one throws `KordocError` and preserves it** (`ocr/engine.ts:333-336`, `ocr/pdf-ocr.ts:184-187`, `pdf/formula/pipeline.ts:310-313`) |

### 1.F Format, Test and Use Detection

| Component | Repo | File: line | License | Verdict | Adoption Cost | What solves in FileX |
|---|---|---|---|---|---|---|
| `isHeif` — detection **magic bytes** of the box `ftyp` ISO-BMFF, not by extension ✔ | `image-worker-mcp` | `src/tools/sharp.ts:96-99` | MIT | **Copy verbatim** | 15 min | The file name is written by an agent: you can't trust the extension. Six signatures (`ftypheic`, `ftypheix`, `ftyphevc`, `ftyphevx`, `ftypmif1`, `ftypmsf1`) in offset 4..12. It's the exact antidote to the antipatron `filesystem/index.ts:280-295` |
| `conftest.py` that **generates the test material with the motor itself** + `pytest.skip` if you're missing ✔ | `ffmpeg-mcp-lite` | `tests/conftest.py:17-40` | MIT | **Copy verbatim** | ~2 h | Three right decisions at once: **zero binary versioned** (`video-audio-mcp` versiona `sample.mp4` of 10 MB), **known properties** against those who truly assert (320×240, 2 s, 440 Hz), and an honest suite in IC without dependencies |
| A test file by tool ✔ | `ffmpeg-mcp-lite` | `tests/test_{audio,compress,convert,frames,info,merge,subtitles,trim}.py` | MIT | **Copy verbatim** | zero (discipline) | Coverage disciplining. **~10 of ~31 tests are expected error (`pytest.raises`)**, almost a third: it is the proportion to imitate |
| Fixture that makes `monkeypatch` of the **living** of the config, not of the module | `ffmpeg-mcp-lite` | `tests/test_frames.py:10-20` | MIT | **Copy verbatim** | 15 min | Written by someone who ate the bug: `monkeypatch.setenv` + reassignment `config.config` **it doesn't work** for a module you made `from ..config import config`. FileX will have this identical with the hot motor singleton |
| Tests that verify **property of the artifact** with `ffprobe` (durations, sums of concatenation) | `video-audio-mcp` | `tests/test_video_functions.py:471-495`, `:530`, `:553`, `:582`, `:628`, `:680-700` | MIT | **ADAPT** | ~1 day | **It's the depth of asserting that a `ffmpeg-mcp-lite` I'm missing**: there alone `test_info.py:15-29` look inside the result. **Combine:** the `conftest.py` one with the asserts of the other. Without that, a suite does not distinguish “converted” from “write a file of 0 bytes» |
| Shim `.d.ts` minimum for WASM subpath `libheif-js` | `image-worker-mcp` | `src/libheif-js.d.ts:1-11` | MIT | **REFERENCE** | — | FileX is Python; the technique does not apply. What does it move: `sharp` prebuilt **does not bring libheif by the HEVC license**, so HEIC needs a separate decoder. Planning data for the format matrix |
| Libheif bridge → sharp by crude pixels | `image-worker-mcp` | `src/tools/sharp.ts:102-141` | MIT | **REFERENCE** | — | The `channels: 4` is **hardcoded with the comment admitting the assumption** (`:133`: `// Assuming RGBA, common for HEIF decoders`). It reads to understand the way, it does not copy |
| Processing alone `decodedImages[0]` of a HEIC | `image-worker-mcp` | `src/tools/sharp.ts:110` | MIT | **REJECT** | — | Ignora bursts and Live Photos, which is **precisely what an iPhone HEIC usually contains**. And there's a bug in chains: when fixing `inputFormat = 'heic'` (`:127`), without `format` explicit `outputFormat` falls `'heic'`, that doesn't match any `case` (`:226-243`) → **converting a HEIC without specifying output always fails** (`:244-245`) |
| Test binaries versioned in the repo | `video-audio-mcp` | `tests/sample.mp4` (10 498 677 bytes) | MIT | **REJECT** | — | And above reference a `SAMPLE_VIDEO_2 = "sample2.mp4"` (`tests/test_video_functions.py:45`) **that does not exist in the repo**, with the `shutil.rmtree` of the commented teardown (`:114-118`): the suite leaves trash |
| `upload_image` — read an arbitrary route **get her up to a bucket** without checking it to be an image | `image-worker-mcp` | `src/tools/upload.ts:69-99`, `:129` | MIT | **REJECT** | — | A `imagePath: '~/.aws/credentials'` reads and goes up. **Arbitrary reading in the text case is a leak to the context; here is a leak out of the machine.** Irony to learn: the cloud backends **yes** have overwrite guard (`s3.ts:56-74`), and the local user disk has none |
| `normalizeFilePath` presented as healed of routes | `image-worker-mcp` | `src/utils.ts:72-89` | MIT | **REJECT** | — | **It's not a security function**: only de-scap shell characters, a patch for when the model hits a copied route from a terminal **corrupt legitimate routes with backslash**. The module `path` node doesn't care about everything `src/` |
| `fetchImageFromUrl` without `AbortController`, without bytes limit, without blocking private ranges | `image-worker-mcp` | `src/utils.ts:94-127` (`:116-117` does `arrayBuffer()` of whatever) | MIT | **REJECT** | — | The same SSRF markitdown-mcp measured in `bench/mcp-ergonomia.md` §6, and in a tool also without `openWorldHint` |

### 1.G Account

| Verdict | Rows |
|---|---:|
| **Copy verbatim** | 22 |
| **ADAPT** | 27 |
| **REFERENCE** | 11 |
| **REJECT** | 30 |
| **Total catalogued** | **90** |

Cast by source: `servers` (filesystem + everything + fetch) **40**, `ffmpeg-mcp-lite` **15**,
`image-worker-mcp` **12**, `kordoc` **9**, `video-audio-mcp` **4**, `markitdown_mcp_server` **3**, `markitdown` microsoft Officer **1**, rows shared by several reposses **4**, without precedent **2**.

Two rows from the section 1.D (“return the image as `ImageContent`» and "umbral content/asa") are counted as DISCARTAR because the precedent is discarded, but **they're hollow, not pieces**: there's nothing to take and the job is FileX's own.

---

## 2. The 6 cross-cutting questions `PRUEBAS-MCP-REFS.md` §4

Each statement is marked **Read** (there is data in code analysis, with quote) or **PENDING** (you need to run, and you go to the delivery `bench/mcp-refs-ejecucion.md`).

### Question 1 — What is returned after converting a binary?

**Answered by reading, it's the question that has been best closed.**

- **Read** — The three multimedia reposs return **the asa, not the content**, and they came there **for physical necessity, not for design**: `video-audio-mcp/server.py:33` and the other 26, `ffmpeg-mcp-lite/tools/convert.py:66`,
  `image-worker-mcp/src/tools/sharp.ts:278-297`.
- **Read** — The rule 1 of FileX **you don't need to defend yourself in the binary case**: `tests/sample.mp4` are 10 498 677 bytes → ~14 M of characters in base64 → millions of tokens. Two orders of magnitude above any window. In text the handle was an optimization of 2 368×; in binary is the only option.
- **Read** — The rule 2 («asa is a disk route, not a memory key”) is confirmed unanimously:
  **none of the four repos has a cache of asses in memory**, and the device already exists on disk as a product of conversion. In binary the asa is free.
- **Read** — **None of them build it well.** It is prose, with the wording changing according to the internal way; the only structured object is that of `image-worker-mcp` (`sharp.ts:278-297`) and it carries base64 inside; only
  `ffmpeg-mcp-lite/tools/compress.py:71-81` measure something **file produced**.
- **PENDING** — Measure with `tiktoken` how many tokens actually returns each tool after converting a video of the corpus, to compare with the 85 259 of markitdown and 36 of docling already measured.
- **PENDING** — Confirm the inferred bug `overwrite_output`: `video-audio-mcp` fails `-y` on the road calls `ffmpeg-python` and yes in the seven `subprocess` raw (`server.py:898`, `:915`, `:956`, `:1001`, `:1022`,
  `:1434`, `:1547`). **Repeating the same conversion to the same route should fail.** Inferred code, not executed.

### Question 2 — How many tools saturate the model?

**Responded to averages: the cost is estimated, the effect on the choice of the model has not been proven.**

- **Read** — The extreme case exists and are **27 flat tools** (`grep @mcp.tool` = 27 ✔). Catalogue Cost
  **estimated by characters ≈3 610 tokens**, compared with **≈811 of the 8 of `ffmpeg-mcp-lite`** covering the 80 % of the same domain. **4,5× cheaper.**
  > ⚠️ **MEASURED LATER, AND THE STORIES WERE STEPS BY MORE TWO.** `RESULTADOS-MCP.md` §4 sounded real catalogs with `tiktoken`/`o200k_base`: **7.964 tokens** the 27 and **2.322** the 8. The reason the estimate failed is in the following line's own notice: it did not count the JSON Schema wrapper.
  > **The current figures are those of `RESULTADOS-MCP.md` §4.** The proportion, however, stands: 3,4× instead of 4,5×.
- **LEIDO, with reserve** — These two figures are **character estimates (name + signature + docstring ÷ 4)**, declared as such in the analysis of origin, and are **lower**: the actual catalogue adds the JSON Schema wrapper. Contrast figures (5 280 tokens / 19 docling tools) yes are measures.
- **Read** — Saturation is not just tokens: **five names start by `set_video_audio_track_…`** and compete in the model's decision space, when `convert_video_properties` (`server.py:114`) already covers them all with 11 arguments.
- **Read** — The most expensive tool in the catalog is `concatenate_videos`: **≈480 tokens only docstring** (`server.py:778-812`), because he lists the 37 effects `xfade` one to one — and repeats them twice more.
- **PENDING, and that's what the phase 1 he can't answer** — **The effect on the *election* model.** No reading data says if with 27 tools the model chooses worse. It requires running the server and giving it ambiguous tasks. It is the measure that justifies or refutes the goal of 4 rule tools 5.
- **PENDING** — Measure the actual catalog of the two servers with `tiktoken` to convert estimates into figures.

### Question 3 — How the domain is grouped?

**Responded by reading, and with clear winner.**

- **Read** — `video-audio-mcp`: **plain**. The 27 in the space of global names of a `FastMCP` (`server.py:10`).
  Section comments (`:245`, `:330`, `:483`, `:773`, `:1221`) and the four categories of the README
  **they don't get to the protocol**: the client receives the 27 or none.
- **Read** — `ffmpeg-mcp-lite`: **a file by tool under `tools/`, explicit record in an `server.py` of 29 lines** ✔. Glug by **intention of the user** (convert, compress, trim, extract, unite), not by FFmpeg parameter. **It's the way FileX needs.**
- **Read** — None of the four have **loadable groups** as the argument `conversion` of docling-mcp, which in
  `bench/mcp-ergonomia.md` §3.2 he cut the catalog 83 % (5 280 → 880 tokens) and startup 6,0 s a 1,8 s.
- **Read** — Separation `services/` compared with `tools/` of `image-worker-mcp` **it's not the one that looked like**:
  `services/` are cloud-high backends, not conversion logic. `resize_image` it's got no seam —
  `ImageProcessor` (`sharp.ts:60-315`) E/S mix, decoding, transformation and **serialization of the MCP response** (`:278-297`), and is not removable without dragging the SDK.
- **PENDING** — If the loadable groups deserve to be worth at FileX depends on whether the actual catalog of 4 tools approaching the ≈1 000 budgeted tokens, it will be known when measuring.

### Question 4 — How the file system is confined?

**Responded by reading, and is the greatest find of the lane.**

- **Read** — The white list of roots with defect denial and canonical resolution **exists, is tested and is reusable**: `path-validation.ts:11-86` (86 lines of pure logic) + `lib.ts:99-140`, with ~1 000 test lines. **Don't have to design it from scratch** (§3.2).
- **Read** — The order matters and is copyable: **preached lexicon before playing the album** (`lib.ts:107-111` ✔), later `realpath` and **second application of the preacher on the royal route** (`:116`, `:118`), and **return the canonical route**, not asked (`:121`).
- **Read** — The reference **documents your own gaps as tests**: TOCTOU on reading (`__tests__/path-validation.test.ts:932` — validated `readable.txt`, replaced by a link to an outside file, and the reading returns `SECRET CONTENT`), linked parents (`:784`) and writing (`:679`). Mitiga in writing `'wx'` + `rename` at the; **there is no equivalent mitigation for reading**.
- **Read** — **FileX has the TOCTOU worse than the reference.** There the window is microseconds; in FileX, between validating the route and that FFmpeg finishes reading it pass **minutes**, and the reading makes it **another process that knows nothing about the allowlist**. Strategy: copy the entry to the private staging after validating it and pass to the external binary only the staging route.
- **Read** — Of the four reposses of conversion, **three have no confinement of any kind**. The only one who has something is `ffmpeg-mcp-lite`, and **only at the output and only at 5 of 8 tools**, with escape
  `merge.py:38-39` and `subtitles.py:72-73`; **the entrance is not confined to any of the eight**.
- **Read** — Three Windows Hollows That Reference **no** covers: case-sensitive comparison (negative phony, not bypass), reserved device names (`CON`, `NUL`, `AUX`, `COM1-9`, `LPT1-9` — zero appearances across the directory) and ADS (`fichero.txt:oculto`).
- **PENDING** — Try `../../` and absolute routes against each multimedia server and contrast with what it does
  `filesystem`. Reading predicts that the three of the media fall; it is not confirmed.
- **PENDING, already marked in origin** — That the MCP SDK Python exposes `session.list_roots()` and the equivalent notification is **[not verified]** in the two analyses. It is a blocker of the design of roots.

### Question 5 — What error message arrives at the model?

**Responded by reading, and the result is unanimous and bad.**

- **Read** — **The four reposses forwarded the `stderr` engine crude.** `video-audio-mcp` reaches **to fit two full FFmpeg dumps** in a single chain (`server.py:344`), in nine tools. 1,5–3 KB by default, 500–1 000 tokens.
- **Read** — **`video-audio-mcp` returns `isError: false` in all his faults, always**, 'Cause he's got a thing
  `Exception` and returns a chain that begins with “Error”. No exception ever propagates. The only way the agent has to distinguish success from failure is to **to search for an English word in a sentence**.
- **Read** — **`ffmpeg-mcp-lite` does well in the way** (`raise` → `isError: true`, `convert.py:63-64`) and bad in the content (`stderr.decode()` in the whole).
- **Read** — **The best piece of the lane is kordoc and is exclusive of the MCP**: `describeError` (`mcp.ts:84-100` ✔), table `errno` → phrase in natural language **without the route**. The CLI does not have it. It is the practical confirmation that the model needs another text than the person.
- **Read** — The sin of docling-mcp (`pip install openai-whisper`) **has precedent in kordoc, three times** (`index.ts:198`, `image-ocr.ts:88`, `rasterize.ts:35`), and the commentary `image-ocr.ts:85` he says he's deliberate, but **one of the three points to the solution**: `rasterize.ts:34-36` accompany the installation instruction with an unbanded alternative that the model can execute right now.
- **Read** — Messages from the official reference **neither can they be copied**: distinguish «prohibited» from «no exists»» (`lib.ts:131` vs `:135`), publish the full allowlist and filter resolute routes from outside the sandbox (`:119`).
- **PENDING** — The exact texts of kordoc (§E.5 of the multimedia analysis **reconstructed from the code, with lengths per count of characters, not measures in execution**. Marked thus in origin.
- **PENDING** — The actual volume in tokens of a resented FFmpeg failure (the 500–1 000 estimates).

### Question 6 — You can return an image as a content?

**It's the only one in six that the reading has not been able to answer.**

- **Read** — `image-worker-mcp` was the only candidate and **no emit `ImageContent`**: `grep "type: 'image'"` on
  `src/` → **0 results** ✔. Returns base64 as **plain text inside a JSON**, with the prefix
  `data:${mimeType};base64,` that `bufferToBase64` before (`utils.ts:63-65`) and that makes the chain **invalid** for the field `data` of a `ImageContent` MCP.
- **Read** — **The worst of the two worlds**: the model pays the cost in tokens of the image and does not obtain the multimodal capacity. The contract is fixed by its own tests (`tests/tools/sharp.test.ts:364` asserta
  `startsWith('data:image/jpeg;base64,')`).
- **Read** — **There is no size limit in the entire repo.** Verified in negative: without `maxSize`, without a doorway, without truncated, without failureback. `constants.ts` are 11 lines and no cap. The only brake is a boolean `outputImage` with default `false` (`sharp.ts:50`) that **decide the model**: post to `true` about a PNG 5 MB, the serialization is 100 % of the base64 —**also indented with `null, 2`** (`:293`)— and it's sent by stdio.
- **Read** — The only thing that keeps the output small in practice is an accident: the defaults
  `DEFAULT_WIDTH = 800` / `DEFAULT_HEIGHT = 600`. And that's not reliable: if the model goes by itself `width`, `height` remains
  `undefined` and the default does not apply (`sharp.ts:159-165`).
- **PENDING, and it is the only new measure that needs to be** — **Calculate the border.** A thumbnail of 800×600 JPEG q80 rounds 60 KB → ~80 KB base64 → **tens of thousands of tokens**. Even the “good” case is expensive. It should be measured with `tiktoken` about actual images of the corpus to fix the cap in constants, and compare the cost of a
  `ImageContent` against the same image as native image block of the client.
- **PENDING** — Confirm in execution that the SDK Python accepts `ImageContent` with pure base64 and what does the customer do with it.

---

## 3. Contradictions and Corrections

Six. No softness, the first three affect decisions, not writing.

### 3.1 `modelcontextprotocol/servers` It is NOT MIT — and the whole project gives it for MIT

**Contradiction with `PRUEBAS-MCP-REFS.md` §2 and §3.1, with `analysis/00-mcp-filesystem.md` §0 and with
`analysis/00-licencias.md`.**

The three documents claim that the official reference to the protocol is **MIT**. `PRUEBAS-MCP-REFS.md` §2 he repeats it three times ('it's MIT, and he was at one `ls` “It is MIT, it is the official reference”). The filesystem analysis uses it as the basis of all its copy verdicts.

**The clone's license file says something else** (`repos/mcp-refs/servers/LICENSE:1-5`, verified):

> *The MCP project is undergoing a licensing transition from the MIT License to the Apache License, Version 2.0 ("Apache-2.0"). All new code and specification contributions to the project are licensed under Apache-2.0.
> Documentation contributions (excluding specifications) are licensed under CC-BY-4.0. Contributions for which relicensing consent has been obtained are licensed under Apache-2.0. Contributions made by authors who originally licensed their work under the MIT License and who have not yet granted explicit permission to relicense remain licensed under the MIT license.*

And the `package.json` do not declare license: `"license": "SEE LICENSE IN LICENSE"` in the root, in `src/filesystem/` and in `src/everything/` (verified).

**Practical consequences, which are minor but real:**

1. **Does not invalidate any verdicts of this table.** Apache-2.0 is permissive and compatible with what FileX wants to do, just like MIT.
2. **Yes, it changes obligations.** Apache-2.0 requires the retention of the license notice, the marking of the modified files and the propagation of the license `NOTICE` if it exists; MIT only requires copyright notice. **The license per file is ambiguous** (depends on whether the original author consented to relict), so it is safe to do so **treat everything taken from
   `servers/` like Apache-2.0**, whose obligations are a super-set of MIT.
3. **`analysis/00-licencias.md` don't list `modelcontextprotocol/servers` at all.** It is the repo of which this document proposes to copy more pieces. **You have to add it to that table** — I don't do it because this job writes a single file.
4. **Documentation `everything/docs/features.md` it's CC-BY-4.0**, no code. The rows of the master table that quote `docs/features.md` describe protocol capabilities, not reusable text; no copy implies.

### 3.2 `PLAN-ORQUESTADOR.md` §4.6 he continues to say that the white list "must invent it", and it is false

**Living contradiction, not corrected in the target document.**

`PLAN-ORQUESTADOR.md:266-271`, under the heading **«Security — what needs to be invented»**, claims: *«None of the six orchestrators receive a file system path... There is no where to copy this: white root list, deny by default, canonical resolution (`realpath`) before deciding»*. Same in `ANALISIS-COMPLETO.md:593`.

Is **denyed twice** (`PRUEBAS-MCP-REFS.md` §2 and `analysis/00-mcp-filesystem.md` §0) and **remains on the construction plan**, that is the document read when implementing the milestone 4. The claim that “no one of the six orchestrators” solves it is true and remains true—the error is the conclusion: the reference was not among the orchestrators, it was in `mcp-refs/`.

**Precision that neither of the two demented makes of the whole:** the correction is **partial, not total**.

- **False** that the white list should be invented: `path-validation.ts:11-86` + `lib.ts:99-140` they solve it, with ~1 000 test lines.
- **True** that we must invent the **indistinguishable error between «prohibited» and «there is no»**: the official reference does the opposite, with four distinguishable messages, the full allowlist interpolated and the out-of-the-print sandbox routes (`lib.ts:110`, `:119`, `:131`, `:135`).
- **True**, and that's what neither of the documents says, **FileX's genuinely new is not the confinement but what's behind**: choose writing routes, **launch external processes** about them (option injection with names like `--outdir=/etc`, limits of the child's resources, isolation of LibreOffice and Ghostscript) and **process hostile content** (zip bombs in `.docx`/`.xlsx`/`.epub`, zip slip, XXE in SVG/OOXML).
  There is nothing to copy from any row of the six, and it is a different and smaller problem than "designing the white list from zero».

### 3.3 `00-mcp-patrones.md` presents as a modélic a `cleanup_memory()` that `bench/mcp-ergonomia.md` he's got a broken-up

**Direct contradiction between two existing FileX documents.**

`analysis/00-mcp-patrones.md` puts docling-mcp as the example to follow and includes in the code block:

```python
cleanup_memory()      # libera los modelos tras convertir
```

and raises it to rule: *«**4.** Release GPU models after work (`cleanup_memory()`), or the sidecar is holding the 12 GB of the 3060 indefinitely.»*

`bench/mcp-ergonomia.md`, rule 14, **he measured it and says otherwise**: *«docling-mcp instance
`LocalDocumentConverter()` in **each** call (3 conversions → 3 × `Creating DocumentConverter` in `stderr`), paying ~2 s of reconstruction of the pipeline by conversion, while its `cleanup_memory()` is a `gc.collect()` that does not release the VRAM. The worst of both worlds.»*

**Resolution: Send the measure.** The rule 4 of `00-mcp-patrones.md` it's correct **objective** and false as
**date**: `cleanup_memory()` docling-mcp is not the implementation of reference, it is the counterexample. The correct form is in the rule 14 measurement: module level motor, reused, and **download by explicit timer**, not a `gc.collect()` after every call.

The same, to a lesser degree, with the rest of the docling-mcp presentation in `00-mcp-patrones.md` as “it solves it well”: his asa is a `dict` the process that dies with the server (regla 2), and invalid key **returns the full list of live keys** (rule 10). It is the best of the measured in the ase axis and not a global model.

**New matrix that brings the binary lane, and that `00-mcp-patrones.md` he can't know:** the rule 14 **does not apply to the binary half of the catalog**. FFmpeg is an external process by call, without hot status or VRAM to release.
The hot engine regimen is **by motor, not by server**: applies to OCR, ASR and superresolution; not to FFmpeg or ImageMagick.

### 3.4 The two analyses give answers incompatible to "how the output is returned»

**Contradiction between `00-mcp-filesystem.md` §B.4 and `00-mcp-multimedia.md` §"Rule 2".** He doesn't see it either of us, because each one read a lane.

- **`00-mcp-filesystem.md` §B.4** classifies `resource_link` as *«**the correct answer** instead of returning 40 MB in base64 inside `CallToolResult` (or a route that the client may not read), a link to a resource is returned»*, with priority **High**, and he calls it *«literally the case of use of FileX with gzip instead of a conversion»*.
- **`00-mcp-multimedia.md`** concludes otherwise: *«The handle must be a disc route... confirmed unanimously and without exceptions»*, and as an added argument that in binary the artifact **already exists on disk**.

**The code solves the contradiction, and in favor of the second.** Verified in
`everything/tools/gzip-file-as-resource.ts:94-121`: the sessional appeal is recorded with
`const blob = compressedBuffer.toString("base64")` (`:96`), and with `outputType:"resource"` that blob **it's all in `CallToolResult`** (`:113-119`). I mean, the pattern that §B.4 proposes not to return 40 MB in base64
**returns 40 MB in base64** in one of his two branches, and in the other (`resourceLink`) leave the full blob in memory of the server waiting for the client to read it — when it will also read it as base64.

**Resolution for FileX:**

1. **By default, and for all binary artefacts: asa = route on disk.** Not negotiable, by the physical argument of the question 1.
2. **`resource_link` yes, as an additional layer and without blob**, pointing to a resource that the client reads on demand,
   **only below an explicit byte cap** — and that cap is the same as missing the question 6.
3. **`resource` with blobs embedded: never** for binary outputs.

The value of §B.4 it is not lost: what it really brings is **meeting resources** (`resources/session.ts:32-80`) as a way of not getting the user's disk dirty or forcing the LLM to choose a writing route. That part is still standing and is on the table as **ADAPT**.

### 3.5 `PLAN-ORQUESTADOR.md` §4.4 contradicts itself: catalog generated compared with four tools

In the same section, two vineyards:

> - **Generated from the registry**, not handwritten — pattern of `McpToolCatalog` stirling-PDF, which scans its endpoints and publishes them as tools. A new engine appears as a tool without touching the MCP layer.
> - **Few tools**: `convert`, `inspect`, `list_targets`, `batch`.

**They are incompatible as they are written.** «A new engine appears as a tool» is exactly the mechanism that produces the 27 flat tools of `video-audio-mcp`, and the criterion for acceptance of the milestone 4 («add an engine does not touch the MCP layer”) press in the same direction. The binary lane is the evidence of where that ends: 27 tools **7.964 tokens measured** compared with 8 with **2.322** covering the same domain, **'Cause one group by one
motor parameter and the other per user intention**. (Figures `RESULTADOS-MCP.md` §4, measures with `tiktoken`;
the ≈3 610 / ≈811 which were estimated by characters in the reading phase were lower.)

**Resolution, and it's a design decision to be made before the milestone 4:** of the registry is generated **the content of the schemes** —the `Literal`/`enum` of source and destination formats, the list of available engines, the conversion matrix—, **not the number of tools**. The tools remain four, handwritten; a new engine appears as a value in a `enum`, not as a tool. That satisfies the two vineyards and the criterion of
acceptance of the milestone 4 without violating the rule 5.

Reinforcement from the code: `ffmpeg-mcp-lite` tilt the space with `Literal` at the firm (`compress.py:12-14`, `audio.py:12`, `frames.py:14`) and with that **the error message that lists leftover alternatives**.
A `enum` generated from the record is the FileX version of that.

### 3.6 In fact, errors in the source documents (menors, but do not repeat as facts)

No one changes a verdict.

| Document | Says | Is | Evidence |
|---|---|---|---|
| `PRUEBAS-MCP-REFS.md` §3.3 | `ffmpeg-mcp-lite/tools/` has 6 files (`audio, compress, convert, frames, info, merge`) and `tests/` 6 | **8 tools and tools 8 test files**: missing `trim.py`/`test_trim.py` and `subtitles.py`/`test_subtitles.py` | `ls` of the clone; `server.py:5-24` registers 8 ✔ |
| `PRUEBAS-MCP-REFS.md` §3.3 | *«`tests/` … **None of the other conversion MCP have test suite.**»* | **False.** `video-audio-mcp/tests/test_video_functions.py` are **763 lines and 29 tests**, and `image-worker-mcp` has `tests/` with 6 files, including **2 integration with a `.heic` actual**. The analysis of multimedia already disproves it in its §A.7 («If you have tests, and the statement of this task said no») | `00-mcp-multimedia.md` §A.7, §B.2 |
| `PRUEBAS-MCP-REFS.md` §3.3 | It's still true that he `tests/` of `ffmpeg-mcp-lite` is “the most valuable asset of the repo» | **Matized.** The valuable is your `conftest.py`; **the depth of their asserts is worse** that I should `video-audio-mcp`: only `test_info.py:15-29` looks inside the result, while `video-audio-mcp` verifies durations with `ffprobe`. The copy is the **combination** of the two | table §1.F |
| `00-mcp-multimedia.md` header §B | *«470 lines `src/`, 8 tools, 9 files»* | **710 lines and 13 files** in `src/` (8 tools = 644 lines; + `config.py` 23, `server.py` 29, three `__init__`/`__main__`) | `wc -l` about the clone ✔ |
| `00-mcp-multimedia.md` §A.5 | *«Valid existence with `os.path.exists()` in 8 sites»* and then **list 11 lines** | **11 apparitions**, distributed in 9 tools. The number «8» the text is a slip; quotations are correct | `grep -c` = 11 ✔ |
| `PRUEBAS-MCP-REFS.md` §1 and `00-mcp-multimedia.md` | Volumes: 2 494 / 1 204 / 3 400 lines compared with «`server.py` 1 649» and «`src/` 470» | **Don't contradict, measure different things**: the first are total repo (verified: 2 494, 1 204, 3 400, 1 501 ✔), the seconds are from the core. It is important not to mix them when quoting | `wc -l` ✔ |

---

## 4. Recommended adoption order

Linked to `PLAN-ORQUESTADOR.md` §7. The milestone 4 it's the MCP layer, but **three of these pieces must be taken away before**, because they are structural and rewrite them afterwards costs more.

### Before the milestone 4 — decisions that condition the core

| # | What | From where | Why now |
|---:|---|---|---|
| 1 | **Troceado `tools/<dominio>.py` + explicit record, functions without decorators** | `ffmpeg-mcp-lite/server.py:1-29` | It is the form of the core, not the MCP layer. Adopt it in the **milestone 1** makes CLI, watcher and API share the same functions without refactor ~2 h now; days if postponed |
| 2 | **`isHeif` and, in general, detection by magic bytes** | `image-worker-mcp/src/tools/sharp.ts:96-99` | The **milestone 3** (verification contract) demands "real file signature, not extension". This is the literal piece, and also the need for the file **input** to choose engine |
| 3 | **`conftest.py` with fixtures generated by the engine + a test file by tool + asserts with `ffprobe`** | `ffmpeg-mcp-lite/tests/conftest.py:17-40` combined with `video-audio-mcp/tests/test_video_functions.py:471-495` | The **milestone 3** is “reproduce the three faults of the competitors and detect them”. Without asserts about artefact properties you can’t. The suite is mounted before you have to try |
| 4 | **`ParseWarning` + enum of warning codes** | `kordoc/src/types.ts:249-277`, `pdf/parser.ts:257-263` | The channel of warnings must exist **in the core** for the milestone 3 I can issue “it turned, but lost the subtitle track”. If added to the milestone 4 you have to touch all the engines |

### Milestone 4 — the MCP layer, in this order

| # | What | From where | Why in this position |
|---:|---|---|---|
| 5 | **The complete confinement**: preached pure, lexico-ante-that-E/S, double validation, canon route, ENOENT branch, allowlist with original and resolute, fail-closed when booting | `filesystem/path-validation.ts:11-86`, `lib.ts:99-140`, `index.ts:41-88` | **First, and it's the first thing in the whole milestone.** The criterion of acceptance of the milestone 4 it demands it explicitly ~1 Python Day, not a design from scratch (§3.2). Everything else assumes that there is |
| 6 | **Unique opaque error message** + the detail to stderr | work; **the opposite** of `lib.ts:110,119,131,135` | It's stuck to the point 5: if the confinement is implemented with the messages of the reference, the oracle is inherited **if it is done at once**; an audit if done later |
| 7 | **Private Staging and Copying of the Entrance after Validating** | own work; the TOCTOU is listed in `__tests__/path-validation.test.ts:679,784,932` | It's what closes the minutes window that FileX has and the reference no. The external binary never sees a route that the agent controls |
| 8 | **The 4 tools with `Literal`/`enum` generated from the registry** (§3.5) and confined output with derivative name | `ffmpeg-mcp-lite/tools/compress.py:12-14`, `config.py:13-21`, `convert.py:35-36` | Solve the two contradictory vineyards of `PLAN-ORQUESTADOR.md` §4.4. And with `output_path` optional: if missing, it is derived within the output root and **the answer always says what was used** |
| 9 | **Asa as a structured object** with `structuredContent`, including measurement properties **of the produced file** | `image-worker-mcp/sharp.ts:278-297` (fields) + `ffmpeg-mcp-lite/compress.py:71-81` (metrics) + `everything/docs/features.md:19` (channel) | A MP4 of 0 bytes, one without audio track and one correct one are three "exitos" indistinguishable with the contract of the four reposses. **One channel**, never `content` and `structuredContent` with the same load |
| 10 | **`inspect` = `ffprobe` cut** | `ffmpeg-mcp-lite/tools/info.py:46-88` | It's the rule 3 applied to the binary and is practically written, from thousands of tokens to hundreds |
| 11 | **`describeError` + tool annotations** | `kordoc/src/mcp.ts:84-100`; `filesystem/index.ts:370,400,425,629` | The two pieces of best value/cost ratio of the entire catalog: ~1 h and ~30 min. They close the acceptance criterion “a motor error arrives as an actionable message, never as `stderr` raw» |
| 12 | **`raise` always**, with previous validation of short messages | `ffmpeg-mcp-lite/tools/convert.py:63-64`, `trim.py:28` | Discipline, cost zero. It is the only thing that three of the four reposs do wrong systematically |

### After the milestone 4 — which depends on measuring or another milestone

| # | What | When | Why not before |
|---:|---|---|---|
| 13 | **Protocol Roots**, intersecting with an unchanging server allowlist | Milestone 4 late or milestone 7 | Blocked by a **PENDING**: you have to confirm `session.list_roots()` up to then, the allowlist is hand-set |
| 14 | **Progress notifications and/or Tasks** | Milestone 6 (sidecar), where conversions pass from seconds to minutes | In the milestones 1–4 FFmpeg and ImageMagick respond in seconds. The dominant cost becomes time when OCR and ASR enters |
| 15 | **Elicitation** (PDF password, overwriting confirmation, GPU cost) | Milestone 6 | It needs real cases of ambiguity. It is previously unused infrastructure |
| 16 | **`ImageContent` with bytes cap** | After measuring the question 6 | **There is no precedent and no number.** Implementing it without the measured cap is repeating the failure `image-worker-mcp` |
| 17 | **`resource_link` without blob, under the same cap** | After the point 16 | Depends on the same measure (§3.4) |
| 18 | **`fetchSafely` + `validateDataURI` + private range lock and redirect revalidation** | Only if FileX accepts URLs | The rule 13 says network deactivated by default. If not activated, it is not necessary |
| 19 | **I'm the one who's got a gun** | Milestone 4 late | **No row of the six has any cache of any kind**: we have to design it from scratch. And the binary matt matters: to have a MP4 of 4 GB costs seconds of E/S, so the key is `(tamaño + mtime + inode) + parámetros + versión del motor`, with the hash of content only below a threshold — **corrects `PLAN-ORQUESTADOR.md` §4.4 and the rule 3 of `00-mcp-patrones.md`, that ask for hash of content without condition** |

### If only three things are done

1. **Portar the confinement `filesystem` Python** (points 5, 6, 7). It is the only lane work that was budgeted as "designing from scratch" and turns out to be a porte.
2. **Adopting the structure of `ffmpeg-mcp-lite`** (point 1). It is the form of the entire project, not just the MCP layer, and it costs two hours if done in the milestone 1.
3. **Copy `describeError` and the channel of kordoc warnings** (points 4 and 11). They are the two pieces that solve what the four reposses of conversion, without exception, solve badly.

---

## 5. What remains to be implemented

Summary of **PENDING** of §2, for the delivery `bench/mcp-refs-ejecucion.md` (phase 2). They're all Python or Node, light, **without GPU**.

| # | Measured | Against what | Answer to |
|---:|---|---|---|
| 1 | Real catalogue with `tiktoken` of `video-audio-mcp` (27) and `ffmpeg-mcp-lite` (8) | Converts estimates ≈3 610 / ≈811 in figures | Question 2 |
| 2 | Tokens returned after converting a corpus video | Compare with 85 259 of markitdown and 36 of docling | Question 1 |
| 3 | **Effect of 27 tools in the *election* model** to ambiguous tasks | It's the only thing reading can't answer | Question 2 |
| 4 | `../../` and absolute routes against the three multimedia servers | Reading predicts the three fall | Question 4 |
| 5 | Repeat the same conversion to the same route `video-audio-mcp` | Confirm the bug `overwrite_output` inferred | Question 1 |
| 6 | Cost in tokens of a `ImageContent` compared with the handle, on images of the corpus | **Fix the bytes cap.** There is no precedent or number | Question 6 |
| 7 | `session.list_roots()` and `notifications/roots/list_changed` in the SDK Python | Loading of the roots design | Question 4 |
| 8 | Tasks Support (SEP)-1686) in the SDK Python | Before committing to capacity | §1.B |

Rules of containment `PRUEBAS-MCP-REFS.md` §5 which remain in force for that phase: `.mcp.json` **project**, never the global; **a venv per Python server** (`mcp~=1.8.0` and `mcp>=2.0.0` do not coexist; do not touch `.venv-ai`,
`.venv-paddle` nor `.venv-mcp-md`.
