# Phase 3 — FileX architecture decision

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-decision-filex.md)

## The central question: from 0 or on a basis?

**Answer: Asymmetric Hybrid. From zero the kernel (graph + record + MCP), reusing everything else.**

Reasoning comes out of the data, not from the preference:

| Candidate | Why NOT as a base |
|---|---|
| SnapOtter | AGPL + CLA + `packages/enterprise` owner. 100+ commits/month make unsustainable a solo fork. It is UI-first; FileX is agent-first. |
| ConvertX | AGPL. And your dispatch is just what needs to be done (a step, with priority bug). |
| Stirling-PDF | Only PDF, Java, and your MCP is under payment license. |
| VERT / morphos | Parados or abandoned. |
| gotenberg | It is not a universal converter; it is an excellent dependency. |
| **transmute** | **The only viable (MIT), but it is a CLI-free web API, without MCP, without watcher and without GPU.** |

Adopting full transmute would force you to drag your frontend, your k8s layer and your web-oriented queue model, when FileX is local-first. **What is taken from transmute is its conceptual core**, which is MIT and is tested: the record for reflection with `can_register()`, the `ConverterInterface`, and specific niche adapters (`fonttools`, `pysubs2`, `pandas`, `email`).

What we have to write from scratch is precisely what **nobody has**: the conversion graph, the MCP layer and the GPU route.

## The four differentiators, sorted by value/cost ratio

| # | Difference | Evidence | Cost |
|---|---|---|---|
| 1 | **Multi-salt graph** | 2,89× coverage (152 112 → 439 672 pairs) with the same engines | Under: purely algorithmic |
| 2 | **NVENC in video** | 3,3× measured; no orchestrator uses it | Very low: invocation parameters |
| 3 | **MCP agent-first** | The roof of the sector in unrevocable conversion are 84 stars (`video-audio-mcp`); the 86 of `markitdown_mcp_server` are a prompt server, not tools | Medium: comparable to CLI |
| 4 | **OCR on GPU** | SnapOtter locks it on CPU by design; your 3060 it's cc 8.6 (bfloat16) | Medium-high: sidecar Python + models |

## Core language: measurement changes response

The plan proposed three options `bench/results.md` reorder the argument:

- The process creation floor in Windows is **~49 ms**, independent language.
- Go saves **~44 ms** by invocation compared with Python with imports.
- But **any conversion also starts an external motor**: FFmpeg costs 61 just in existence, magick 73 ms for a PNG 64×64.
- AND **for the MCP server cold start is irrelevant**: the process lives.

I mean, the core language controls ~40 ms of an invocation 100-160 ms, and only in the CLI. **The Rust argument for booting is very weakened.** In return, Rust is the hardest curve and none of the seven orchestrators analyzed is written in it (two Go, two TypeScript, one Python, one Java, one Svelte): there is nothing to reuse.

### Recommendation: Python first, with sidecar from day 1

It's not "all Python and we'll see." It's Python **with the correct process border from the beginning**:

```
filex (CLI / MCP / watcher / API)      <- Python, proceso único y persistente
  |
  +-- registro + grafo de conversión   <- el núcleo propio
  |
  +-- motores externos                 <- execFile: ffmpeg, magick, soffice, pandoc...
  |
  +-- sidecar IA                       <- proceso Python aparte, modelos en VRAM
        docling / surya / faster-whisper
```

Why:
1. **The ecosystem that matters is Python.** Docling, Marker, Surya, faster-whisper, PyMuPDF, Pillow, DuckDB. All the differentiation 4 live there; in Go or Rust you access by IPC, with cost and without gain.
2. **The reusable base (transmute) is already Python** and MIT.
3. **Separate sidecar is not optional in any language**: SnapOtter isolates it because *"torch/CUDA reserve huge virtual space"* (`apps/api/src/lib/env.ts:70`). That problem exists with a core in Go.
4. **Debt is sheltered and localized.** If one day the CLI boots are disturbed, the dispatcher — a few hundred lines — is rewrite in Go, leaving the sidecar and adapters intact.

Go is still defendable if the real priority was to distribute a single binary without dependencies. But that clashes with the Python sidecar, which must be installed anyway for OCR and transcription.

## Core design

**Conversion rate.** Nodes = formats, edges = (motor, cost). Cost combines estimated time, loss of fidelity and if you preserve text. Dijkstra chooses the path. Solve once the multi-high, the correct priority between overlapping engines (the ConvertX bug) and the message "why you can't", valuable when the questioner is an agent.

**Record for reflection with `can_register()`** (transmute pattern). With only 4 of the ~12 engines installed on your machine, booting with reduced capabilities instead of failing is not a detail: it is a requirement.

**Execution of capacities.** `av1_nvenc` the abilities are detected by testing and caching, not deducted.

**MCP Capa generated from the registry**, as he does `McpToolCatalog` stirling-PDF: a new engine becomes a tool without touching the MCP layer. Tools returning **route + metadata, never content**, with `readOnlyHint`/`destructiveHint` and I fell off the hah.

## Suggested building order

1. Registration + graph + CLI with FFmpeg and ImageMagick (**76% of the coverage of formats with two engines**).
2. NVENC with probing and degradation to CPU (3,3× measured, almost zero cost).
3. MCP Capa generated from the registry.
4. Gotenberg in Docker for office to PDF (evives to install LibreOffice in Windows)).
5. Sidecar IA: faster-whisper `large-v3`, then Docling, then Surya for OCR on GPU.
6. Local HTTP API and Watcher, which at those heights are thin surfaces on the same core.

The steps 1 and 2 they already exceed in coverage and speed at all analysed except in OCR and ophthalmatic.
