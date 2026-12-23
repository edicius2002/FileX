# Gotenberg evaluation and MCP inventory (C35, C36)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/gotenberg-y-mcp.md)

**MEASURED:** CPU/Docker, without GPU. The machine lived with another agent's GPU batch: it's a batch **DIRTY** and does not publish more as a measure.

## C35

Gotenberg's health was HTTP 200, with Chromium and LibreOffice `up`. The seven bank entries were executed `hito5-documental.md` against Gotenberg and the equivalent submotor `filex-c13`. A good cell demands `HTTP 200 && bytes > 0` or `rc == 0 && bytes > 0`, the time was set empty before, with seven deputy Directories during, and erased; `docker ps -a` he left no `filex-c35-*`.

| Input → PDF | Gotenberg | `filex-c13` | Verdict |
|---|---:|---:|---|
| `docx` | 200 · 17 090 B | 0 · 22 820 B | both good |
| `epub` | **500 · 0 B** | 0 · 26 817 B | only C13 (Calibre) |
| `html` | 200 · 27 165 B | 0 · 32 807 B | both good |
| `md` | 200 · 6 907 B | 0 · 10 368 B | both good |
| `odt` | 200 · 26 784 B | 0 · 31 976 B | both good |
| `rtf` | 200 · 20 234 B | 0 · 21 412 B | both good |
| `txt` | 200 · 16 317 B | 0 · 16 940 B | both good |

**SUPERADA:** Gotenberg covers **6/7** and `filex-c13` covers **7/7**. No adds conversion over C13; loses `epub→pdf`, where the valid request returns HTTP 500 and Calibre in C13 produces 26 817 B. The first attempt revealed two defects of the harness (LibreOffice's output name and `index.html` required for Markdown; the second and last passed corrected them. EPUB maintained 500: is the result of the engine, not an absence of entry.

**PENDING:** clean latency n≥9 with witnesses. Gotenberg demands a live HTTP service; C13 use ephemeral container, null net, `--init`, unique name and `timeout -k 5 45` this batch doesn't make that operating difference in more.

## C36

### The right count

**MEASURED:** §13 of `hito4-mcp.md` list **nine**, two already closed down by another way: W9 (commit `c2f6a59`, reproduced now: 2/2 ADS tests pass) and `job cancelar` (C34/N10, `bench/cancelacion-y-servicio.md`). There are seven real open items left; the row C36 which says "eight" is outdated.

| Pending §13 | Current status |
|---|---|
| Apply W9 | **CLOSED**: `nombre_seguro` is in confinement and solve; 2/2 Green ADS |
| Sonnet and n≥10 | PENDING |
| Replace `roots` 2026-07-28 | PENDING de portar: `Resolve(ListRoots)` is the modern way, but it cannot be hard dependency if the client does not declare roots |
| Cancel the tree | **CLOSED** by C34/N10 |
| Real Emission of `roots/list_changed` | PENDING; headless only observed capacity |
| Catalogue with milestone 5 complete | **MEASURED** below; Gotenberg/sidecar are not yet registered in FileX |
| Automatic subsumption | PENDING |
| Double-doubted immunity `Resolve` | PENDING |
| `convert` denied that you spend `job_id` | PENDING |

**MEASURED:** the actual loaded record has six engines of the milestone 5: 215 edges, 30 origin, 29 destinations, five tools and **1 605 tokens** (`o200k_base`; only six tokens are names). It is repetition about the current tree, not extrapolation. Gotenberg and the sidecar remain out of the record `FileX`, so your final curve is not invented.

**MEDIDO/PENDIENTE:** `bench/sdk-mcp-capacidades.md` identify the substitute `session.list_roots()` in 2026-07-28: `MCPServer` + `Resolve(ListRoots)`. The hard way abort without root capacity (`-32021`), against R13; to exercise conditional request before changing the current server.

## Verification

- W9: `pruebas/test_hito4.py::W9_FlujosAlternativos` → **2 passed** (Python Windows `.venv-mcp-filex`).
- C35: 7 cells; C13 7/7 good, Gotenberg 6/7; temporary erased.
- C36: 1 605 tokens, six engines, 215 edges.
- `py_compile` of both Arnes and `git diff --check`: pass.

## Outputs

See `bench/salidas-gotenberg-mcp/MANIFIESTO.md`. No binary versioning.
