# MCP reference test plan (superseded)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/PRUEBAS-MCP-REFS.md)

**Superseded on 22 August 2026.** The [MCP evaluation](RESULTADOS-MCP.md) answers all six questions. See the [first follow-up](bench/mcp-cabos-sueltos.md), [second follow-up](bench/mcp-cabos-2.md) and [MCP milestone](bench/hito4-mcp.md) for subsequent work. FileX has implemented MCP in `filex/mcp.py` since 22 August. This plan records the original scope and rationale. Its assignments are closed.

Original plan dated 19 August 2026.

> **Objective:** to determine **which component of which repository is profitable** for FileX's MCP layer. It is not about to pin down projects, but to identify concrete and reusable parts.

---

## 1. Why this document exists

`mcp-refs/` is **the least worked category of the three**, and paradoxically the closest to what FileX is going to be.

**State to 20/08/2026 — the phase 1 (reading) is already complete:**

| Repo | ⭐ | Read | Executed |
|---|---:|---|---|
| `servers/filesystem` | 89 685 | ✅ `00-mcp-filesystem.md` | ❌ |
| `video-audio-mcp` | 84 | ✅ `00-mcp-multimedia.md` | ❌ |
| `ffmpeg-mcp-lite` | 26 | ✅ `00-mcp-multimedia.md` | ❌ |
| `image-worker-mcp` | 18 | ✅ `00-mcp-multimedia.md` | ❌ |
| `markitdown_mcp_server` | 86 | ✅ | ✅ **probed by protocol** |
| `kordoc` | 1 748 | ✅ (structure + `describeError`) | ❌ |

**Only the phase remains 2**: selective execution of those that read marked as promising.

Historical note that the document retains its value: when it was written, **none of the six had been executed.** And we must undo a confusion: the MCP tests were done on `markitdown-mcp` (microsoft Officer) and `docling-mcp`, living in `repos/ai-engines/`, **no** in this category.

### What that leaves open

All the MCP design rules that FileX has now — return asa instead of content, write down `readOnlyHint`, few well-appointed tools— **from MCP documentaries, where the output is text**. None have been validated against the binary case.

And the binary case is different at a point that matters: **a MP4 converted does not fit in context or wanting**. The handle pattern is no longer a token optimization and becomes the only physical option. Here are three precedents without reading.

---

## 2. Correction: the defense I said was to invent, already there is

In `ANALISIS-COMPLETO.md` §6.3 and in `PLAN-ORQUESTADOR.md` §4.6 I said the white root list **"we have to design it from zero"** because none of the six orchestrators solve it.

**It's fake, and the source was in this same folder without checking.** `repos/mcp-refs/servers/src/filesystem/` (MIT, protocol officer, 1 501 lines) implements exactly that:

| File | What does it bring |
|---|---|
| `index.ts:45` | `allowedDirectories` — white list of allowed roots |
| `path-validation.ts` | Module dedicated to validating routes |
| `path-utils.ts` | `normalizePath`, `expandHome` |
| `roots-utils.ts` (76 lines) | Management of the concept of *roots* of the MCP protocol |
| `index.ts:51-54` | **Solve symbolic links when you boot** — with explicit security commentary, and contemplates the case `/tmp` → `/private/tmp` of macOS |

Your comment on `index.ts:42` explains the key subtlety: *"We store BOTH the original path AND the resolved path to handle symlinks correctly"*.

**It is the canonical reference of FileX's central security problem**, it's MIT, and I was in a `ls` distance. ✅ **I've read it**: the complete analysis is in `analysis/00-mcp-filesystem.md`, e includes a finding that was not expected — their own tests document a TOCTOU race condition with symlinks, and their error management **yes, it is an oracle of existence** that filters the complete white list.

---

## 3. What to evaluate in each repo

### 3.1 `servers` (protocol officer) · 89,7k ¢ · MIT

Reference implementations: `everything`, `fetch`, `filesystem`, `git`, `memory`, `sequentialthinking`, `time`.

| Component | Why is it interesting |
|---|---|
| **`filesystem/`** | **Maximum priority.** The white root list, the validation of routes and the resolution of symlinks (§2) |
| `everything/` | Demonstration server that exercises *all* protocol capabilities. Useful to know what exists and FileX is not using |
| `fetch/` | How the official reference handles remote resources — relevant because markitdown accepts any http URL and that is SSRF |

**Question to answer:** which parts of `filesystem` can be carried as to Python, and which depend on Node details?

---

### 3.2 `video-audio-mcp` · 84 ⭐ · MIT · Python

**The most relevant of the three multimedia groups: 27 tools** (`@mcp.tool`), more than any other MCP of conversion analyzed. Code in `server.py` and `main.py`.

| Component | Why is it interesting |
|---|---|
| **The 27 tool statements** | How to stumble the video and audio domain on tools? 27 saturate the selection of the model? Direct contrast with the 19 of docling-mcp, which were already measured in 5 280 fixed-ground tokens |
| **The return value after converting a video** | **The central question.** Route, base64, summary? It is the design decision of FileX and here is a precedent |
| Names and descriptions | How a tool is named when the domain is not text |

---

### 3.3 `ffmpeg-mcp-lite` · 26 ⭐ · MIT · Python

**The best structure of the young**, despite being the least stars `src/ffmpeg_mcp_lite/`:

```
config.py
server.py
tools/  ->  audio.py · compress.py · convert.py · frames.py · info.py · merge.py
tests/  ->  test_audio.py · test_compress.py · test_convert.py
            test_frames.py · test_info.py · test_merge.py
```

| Component | Why is it interesting |
|---|---|
| **`tools/` trumped by domain** | It is the separation that FileX needs, already made 27 flat tools of `video-audio-mcp` |
| **`tests/` — a file per tool** | **It's the most valuable asset of the repo.** None of the other MCP conversion has a testing suite. It serves as a FileX test template |
| `config.py` | How to parametrise binary routes and limits |

---

### 3.4 `image-worker-mcp` · 18 ⭐ · MIT · TypeScript

Structure: `src/{constants,index,server,utils,version}.ts` + `services/` + `tools/` + **`libheif-js.d.ts`**.

| Component | Why is it interesting |
|---|---|
| **`libheif-js.d.ts`** | HEIC Support — iPhone format, present in the corpus and in any case of actual use |
| Separation `services/` compared with `tools/` | Distinguish the conversion logic of your exposure as MCP tool: exactly what FileX wants |
| Return of images | A image *yes* could be returned to the model as a content? |

---

### 3.5 `markitdown_mcp_server` · 86 ⭐ · MIT · Python · 162 lines

`src/markitdown_mcp_server/server.py`, 153 lines. **Already read and executed: does not expose tools.** Declaring only capacity `prompts`; `tools/list` returns `-32601 Method not found`. It identifies as `"example" v0.1.0` and throw `os.system("notify-send ...")` when booting, it fails in Windows.

| Component | Why is it interesting |
|---|---|
| The 153 entire lines | ✅ **Done.** The real ceiling of the sector in unrevocable conversion are 84 ⭐ (`video-audio-mcp`), you're not 86 |
| How does Microsoft Officer Difference | Both involve MarkItDown. Third-party people have more stars than the serious tools in the sector say something about the market |

---

### 3.6 `kordoc` · 1,7k ¢ · MIT · TypeScript

**Already analyzed at code level**, and from there came the estimate that FileX's MCP layer costs like CLI. What remains is **execute it**:

| Component | Why is it interesting |
|---|---|
| `src/cli.ts` (1 205 lines) and `src/mcp.ts` (1 177) | Execute verification that the two surfaces share core without diverging |
| Yours 87 zod schemes | How a parameter is described to read it a model, not a person |
| `sanitizeError`, `classifyError`, `KordocError` | Convert exceptions to messages that the model can use to correct — the problem that docling-mcp solves badly (responded `pip install openai-whisper` to the agent) |

---

## 4. Cross-cutting questions that only this category responds

1. **What is returned after converting a binary?** Three precedents without reading (`video-audio-mcp`, `ffmpeg-mcp-lite`, `image-worker-mcp`). All current FileX rules come from text case.
2. **How many tools saturate the model?** Cost was measured in tokens (19 tools = 5 280 but not the effect on the *election* model. `video-audio-mcp` with 27 is the extreme case available.
3. **How the domain is grouped?** Flat tools (`video-audio-mcp`) compared with the modules (`ffmpeg-mcp-lite`).
4. **How the file system is confined?** `servers/src/filesystem` it's the official reference (§2).
5. **What error message arrives at the model?** `kordoc` has explicit classification; docling-mcp filters `stderr` raw to the context of the agent.
6. **You can return an image as a content?** The only case where the handle pattern might not be mandatory.

---

## 5. How to test them

### Phase 1 — code reading · ✅ **COMPLETTED 19/08/2026**

> Executed 2 agents: `analysis/00-mcp-filesystem.md` (56 KB) and `analysis/00-mcp-multimedia.md` (90 KB). Earring to consolidate them `analysis/00-mcp-componentes.md`.

Cover the six reposses and answer almost all questions §4. **It's what it brings more for unity of effort**, and can run in parallel with any other work.

**Delivery:** `analysis/00-mcp-componentes.md`, with a table **component → repo → verdict** (copy as / adapt / as reference only / discard).

Volume read: `filesystem` 1 501 lines · `video-audio-mcp` 2 494 · `image-worker-mcp` 3 400 · `ffmpeg-mcp-lite` 1 204 · `markitdown_mcp_server` 162.

### Phase 2 — selective execution

Only of those that the phase 1 they're all Python or Node, light, without GPU.

- **Project MCP configuration**, in `D:\Work\research\FileX\.mcp.json`. **Never the global user.**
- **A venv by Python server**: you know that `mcp~=1.8.0` and `mcp>=2.0.0` they don't coexist.
- **Measure with `tiktoken`** how many tokens returns each tool after converting a video of the corpus, to be able to compare with the 85 259 of markitdown compared with the 36 of docling.
- **Try `../../` and absolute routes** against each server, and contrast with what you do `filesystem`.

**Delivery:** `bench/mcp-refs-ejecucion.md`.

---

## 6. Order and containment

**None of the six need GPU.** Don't compete with AI engine agents that I described `AGENTES-PRUEBAS-PENDIENTES.md` (document in turn over, see your header), so **they could run in parallel with them**.

| Priority | What | Why |
|---|---|---|
| **1ª** | Read `servers/src/filesystem` | Solve FileX's central security problem, and mistakenly believed that there was no |
| **2ª** | Read the three MCP multimedia | They're the only precedents of the binary case |
| **3ª** | Read `ffmpeg-mcp-lite/tests/` | Test suite template; no one else has it |
| **4ª** | Run the Promisings | Just after the phase 1 |
| **5ª** | `markitdown_mcp_server` and `everything` | Market and protocol context |

**If you only do one thing: read `servers/src/filesystem`.** It's MIT, it's the official reference, and it corrects a lack that this analysis gave unsavory.

---

## 7. Rules for the agent to execute him

1. **A single phase report**, on the route indicated `analysis/` except for the own file, or other reports `bench/`, nor `corpus/`, nor `repos/`.
2. **Project-only MCP configuration.** Never `~/.claude.json`.
3. **Venv separated by Python server.** Don't touch `.venv-ai`, `.venv-paddle` nor `.venv-mcp-md`.
4. **Do not use the GPU.** If anything needed, acquire the lock `bench/lib/harness.sh` and let go soon.
5. **Two attempts at trouble**, then document the exact error and continue.
6. **The verdict by component is the delivery**, the question is always *"which piece here is taken by FileX, and in what state?"*.

---

## 8. Related documents

| Path | What for |
|---|---|
| `analysis/00-mcp-patrones.md` | Current MCP rules, derived from the text case |
| `analysis/kordoc-y-mcps-menores.md` | The little thing that we know today in this category |
| `bench/mcp-ergonomia.md` | The measurements on markitdown-mcp and docling-mcp (16 rules) |
| `AGENTES-PRUEBAS-PENDIENTES.md` | The four IA motor agents. **Also overcome**: their justification was refuted and their marks are invalid (it says their own header) |
| `PLAN-ORQUESTADOR.md` §4.4 and §4.6 | Where these findings fit into the construction |
