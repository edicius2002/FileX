# References MCP minor — `mcp-refs/`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/kordoc-y-mcps-menores.md)

## kordoc — `chrisryugj/kordoc`
1.7k stars · MIT · TypeScript · 65.5k lines

**The closest structural reference to FileX.** CLI (`src/cli.ts`, 1205 lines) and MCP server (`src/mcp.ts`, 1177 lines) in the same code base, both importing the same core from `./index.js`. Convert Korean documents (HWP, HWPX, PDF, Office) to Markdown.

Its breakdown allows estimating the cost of the MCP layer for FileX: 87 zod schemes, healed of routes (`realpathSync`, `isAbsolute`) and error classification (`sanitizeError`, `classifyError`). See `00-mcp-patrones.md`.

## Existing conversion MCP: Quantified Hollow
| Repo | Stars | Lines | What it does |
|---|---|---|---|
| `KorigamiK/markitdown_mcp_server` | 86 | 162 | ⚠️ **It does not expose tools**: only 2 prompts. `tools/list` → `-32601 Method not found` (verified by executing it). An agent cannot invoke it as a converter |
| `misbahsy/video-audio-mcp` | 84 | 2494 | FFmpeg via MCP. No GPU. |
| `kevinwatt/ffmpeg-mcp-lite` | 26 | 1204 | Convert, compress, crop, subtitles. No GPU. |
| `BoomLinkAi/image-worker-mcp` | 18 | 3400 | Redimension and optimizing with sharp. |

**None of them use GPU 3400 lines.** The roof of the sector in conversion *invocable* are **84 stars** (`video-audio-mcp`): the 86 of `markitdown_mcp_server` crown a prompt server, not tooling.

Share with the 174.MarkItDown's 7k or the 89.9k from Stirling-PDF: The demand for conversion is huge and the supply via MCP is testimonial. It is the central asymmetry of this research.

## `modelcontextprotocol/servers`
89.7k stars · MIT · 56 files with MCP references. Official application of reference: use as protocol style guide, not conversion (there is no file conversion server between them).
