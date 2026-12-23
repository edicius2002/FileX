# Licenses: what can be reused and under which scenario

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-licencias.md)

## Scope of the review

This historical survey records the licenses and integration patterns observed in the reference checkouts. Check the license and distribution terms of the exact version and build you plan to use. The table summarizes the original project's assessment and does not grant permission to reuse third-party code.

FileX invokes external tools as separate processes, for example `ffmpeg entrada.mp4 salida.webm`. The review found that ConvertX adapters use `execFile` from `node:child_process` with an argument array and no shell.

## Reference repositories

| Repo | License | Original assessment of code reuse |
|---|---|---|
| **transmute** | **MIT** | ✅ No restrictions |
| **gotenberg** | **MIT** | ✅ No restrictions |
| **morphos** | MIT | ✅ No restrictions |
| **markitdown** | MIT | ✅ No restrictions |
| **docling** / `-mcp` / `-serve` | MIT | ✅ No restrictions |
| **faster-whisper** | MIT | ✅ No restrictions |
| **kordoc** | MIT | ✅ No restrictions |
| **modelcontextprotocol/servers** | **MIT/Apache-2.0 (transition)** | ✅ No substantive restrictions, **with obligations of Apache-2.0** — note |
| **marker**, **southya** | Apache-2.0 | ✅ With patent notice and attribution |
| **MinerU** | Apache-2.0 + terms | ✅ Attribute if it is online service |
| **OCRmyPDF** | MPL-2.0 | ⚠️ Copyleft by file: publish modified MPL files |
| **ConvertX** | AGPL-3.0 | ❌ Contamine even offering it by network |
| **VERT** | AGPL-3.0 | ❌ Equal |
| **SnapOtter** | AGPL-3.0 + `packages/enterprise` owner + CLA | ❌ Same, and feed a commercial competitor |
| **Stirling-PDF** | MIT **with 10 directories excluded** | ⚠️ The core is; `app/proprietary/` (where your MCP lives) requires payment subscription |

### Note on `modelcontextprotocol/servers` — correction **MEASURED** (20/08/2026)

**It was believed MIT.** The whole project gave it for MIT, and it is the repo of which more pieces are proposed to copy (the complete confinement of `src/filesystem`, ~1.000 test lines). **Your `LICENSE` says another thing** (`repos/mcp-refs/servers/LICENSE:1-5`, verified):

> *«The MCP project is undergoing a licensing transition from the MIT License to the Apache License, Version 2.0»* — the new code is Apache-2.0; **contributions not consented to by the author remain under MIT**; documentation (not specifications) is CC-BY-4.0.

Yours `package.json` do not declare license: `"license": "SEE LICENSE IN LICENSE"`.

**What changes and what doesn't:**

- **Does not invalidate any reuse verdict.** Apache-2.0 is permissive and serves just like MIT.
- **Yes, it changes obligations.** Apache-2.0 requires **preserve the notices, mark the modified files and spread the `NOTICE`**; MIT only requires copyright notice. As the effective license
  **by file is ambiguous**, I'm sure it's all about it `servers/` like Apache-2.0, whose obligations are a super-set of MIT.

Details in `analysis/00-mcp-componentes.md` §3.1 and `RESULTADOS-MCP.md` §12.

## External motors (binaries, non-code)

| Engine | License | Effect on invoking it as a process |
|---|---|---|
| FFmpeg (build GPL with x264/x265) | GPL | None on FileX. Distributing the binary does drag the GPL from that binary. |
| ImageMagick | Apache style | No problem |
| libvips | LGPL-2.1 | No problem (and less as a process) |
| LibreOffice | MPL-2.0 | No problem |
| Pandoc | GPL-2.0 | None as a process |
| Calibre | GPL-3.0 | None as a process |
| Tesseract | Apache-2.0 | No problem |
| Ghostscript | AGPL | ⚠️ The most aggressive. As a separate process, it is still safe, but **avoid redistributing it**; there is commercial license of Artifex. |
| qpdf | Apache-2.0 | No problem |

Verified note: your FFmpeg is compiled with `--enable-gpl --enable-libx264 --enable-libx265`, I mean, it's a binary **GPL**. Just don't get it packed and don't redistribute it as part of FileX (or document your license if you package it).

## Recommendation by scenario

**Personal use or open project:** use whatever, including AGPL code.

**Possible future marketing:** from **transmute (MIT)**, support in Docling, Marker, Surya, faster-whisper and MarkItDown (MIT/Apache), invoke all engines as processes and **do not copy a single line of ConvertX, VERT or SnapOtter**. Of these, ideas and tables of formats — which are not code — can be taken but not implemented.

This road does not cost more work than the other. It is the reason why it is appropriate to decide now and not later.
