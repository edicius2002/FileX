# SnapOtter — `snapotter-hq/SnapOtter`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/SnapOtter.md)

2.2k ⭐ · **AGPL-3.0 + open-core commercial** · TypeScript monorepo + sidecar Python · ~198k TS lines 563 files · 100+ commits/30d · created 2026-03-29

**Verdict: is the actual competitor and the best architectural reference, but it is NOT viable as a basis. Copy the pattern, not the repository.**

## 1. What does it solve
"200+ tools in 5 modes" (image, video, audio, PDF, documents): converts, compresses, OCR, transcribes, removes metadata, and executes local IA. IU web + REST API + pipelines, all in Docker. It is explicitly positioned against CloudConvert, Smallpdf, TinyPNG and Otter.ai.

Covers **11 of yours 12 category**. What he doesn't have: **CLI, watcher and MCP**. The 5 results of "mcp" in the repo are false positives (`docs.ts`, `.dockerignore`, stryker configs). **No MCP server.**

## 2. Architecture — the valuable part
Monorepo: `apps/{api,web,docs,landing,demo}` + `packages/{ai,doc-engine,image-engine,media-engine,enterprise,shared}`.

**It already implements the core-TS + sidecar-Python hybrid that was proposed for FileX**:
- `packages/ai/src/bridge.ts` (~900 lines) define class **`PythonDispatcher`** (`bridge.ts:280`), that keeps alive a process `dispatcher.py`. The `spawn(pythonBin, [scriptPath, ...args])` with fallback to `python3` lives in `runPerRequest` (`bridge.ts:648`) and it's the **backup route**, not the main one: the code literally says it `bridge.ts:896-919` — *"Try persistent dispatcher first"* and, if the dispatcher dies, *"Fall back to per-request spawning"*.
- `packages/ai/python/` contains the actual scripts (`dispatcher.py`, `transcribe.py`, `colorize.py`, `doc_*.py`…).
- `packages/ai/src/ocr-runtime-dispatcher.ts` (~1000 lines) maintains another persistent process (`OcrRuntimeManager`) for the runtime of OCR.

> **Correction.** A previous version of this analysis claimed that `bridge.ts` started a process by invocation compared with a persistent OCR dispatcher. **It's fake**: both routes are persistent. Real asymmetry is another — Mutable Venv versus unchanging and signed runtime — and that’s what justifies the existence of `venv-lock.ts`.

A comment on `apps/api/src/lib/env.ts:70` explains why the sidecar is isolated: *"torch/CUDA reserve huge virtual space"*. It is exactly the problem that forces the AI process to be separated from the core.

**This is the strongest independent validation of the architecture proposed for FileX**: a machine with 100 commits/months came to the same conclusion.

### But they don't manage the VRAM at all
There is no single proactive GPU memory query in the entire repository. The five "memory" matches related to CUDA are **bug detection regimenex** (`/out of memory|cudaerrormemoryallocation|bad_alloc/i` in `bridge.ts:99` and `background-removal.ts:33`) plus a test file: SnapOtter *reaction* to an OOM, never *question* how much memory remains. `nvidia-smi` is used only to get the name of the card (`packages/ai/python/gpu.py:18`).

Worse still for FileX case: `dispatcher.py:290` executes each request with `exec(code, module_globals)` about a space of names **new**, so I just survive Python's import cache — **the weights of the models are recharged in each call**. The runtime of OCR does the cachea, but no eviction policy.

Its memory gates are of RAM of the cgroup and **deactivated in hosts with GPU** (`hq-memory-gate.ts:32`).

**Direct consequence for FileX:** none of these two policies survives one 3060 of 12 GB shared with the desk, where the real budget rounds 9 GB. FileX needs what SnapOtter doesn't have: a **LRU registration of models bytes of VRAM and with inactivity TTL**.

## 3. GPU — where it accelerates and where it resigns
CUDA via specific compose. Accelerate: **background removal, upscaling and transcription**.

**The OCR is blocked on CPU by design**, not by omission `ocr-runtime-dispatcher.ts:1028-1040`, `validateReadinessResult()` **raises an exception** if the runtime reports anything else:
```js
result.device !== "cpu" ||          // ← rechaza cualquier resultado en GPU
  ...
throw new Error("Accurate OCR runtime returned a malformed readiness result");
```
README confirms it: *"OCR deliberately uses the same portable CPU runtime on CPU-only and NVIDIA hosts"*. Prioritizes reproducibility to speed.

Transcription (`packages/ai/python/transcribe.py`): faster-whisper/CTranslate2, `cuda+float16` if there is GPU, `cpu+int8` if not — but the packaged model is **`faster-whisper-small`**, no `large-v3`. Self-imposed quality fabric by Docker Image Size.

**Oil for FileX (double)):** GPU OCR (Southya/PaddleOCR on the 3060) and transcription with `large-v3` in fp16 — the 12 GB gives plenty for both of us. It is the most defending advantage that has been found.

## 4. License — the actual reason for downloading
Open-core with **double license**:
- All AGPL-3.0 **except** `packages/enterprise/` (owner &apos; s business license).
- **Compulsory**: the contributor grants SnapOtter irrevocable right to redistribute his code *"under any license, including the commercial license we sell"*.

Practical consequences: starting from its code forces AGPL, even offering FileX only by network. Contributing upstream means feeding free the commercial assets of a company. And keeping a divergent fork compared with a company 100 commits/month is unsustainable in solitary.

## 5. Health
The most active repo of the whole (100+ commits/30d), CI, OpenSSF Best Practices, Trivy, Stryker (mutation testing), automated release, Discord, sponsors. It is a company product, not a weekend project. **It will continue to grow — competing front in your field (UI web self-hosted) is losing.**

## 6. What to extract for FileX
1. **The Persistent Steel Pattern** (`bridge.ts` + `ocr-runtime-dispatcher.ts`): a live Python process with the loaded models, not an invocation start. Solve the cold start, which is *the* critical metric for a MCP.
2. **Separation by modality** in packages (`doc-engine`/`image-engine`/`media-engine`).
3. **The isolation of the IA process** for virtual memory of torch/CUDA.
4. **Your two resignations as an opportunity**: OCR on CPU and whisper-small.
5. **Your product gap**: is UI-first. FileX must be **agent-first** (MCP + CLI + watcher). Do not compete for the same user.
