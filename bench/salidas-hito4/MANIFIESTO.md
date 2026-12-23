# `bench/salidas-hito4/` — evidence of the milestone 4 (MCP layer)

**Agent K3 · 22 August 2026 · 628 KB, all text.** There is no versioned binary output: the test conversions are written in disposable directories and deleted `.jsonl` are **logs**, they do (`CLAUDE.md` §6): are the traceability of each statement in the report.

**Entity of all measures:** Windows 10 Home 19045 · 12 cores · Python 3.11.9 · **Claude Code 2.1.239** · `mcp 2.0.0` in `.venv-mcp-filex` (venv own;
`mcp~=1.8.0` and `mcp>=2.0.0` do not coexist) · active remote desktop session, so **all SUBJECT by structure**. Without GPU: nothing here uses it and it didn't take the lock.

> ⚠ **Engine registration changed to half a session.** Till 08:58 there were three native motors (ImageMagick, Ghostscript, FFmpeg, **156 edges**); from that hour, `filex/motor_contenedor.py` of K1 added LibreOffice, Pandoc and Calibre (**215 edges**). **Everything measured between 08:19 and 08:56 it's with three engines**; only `h4_tokens_catalogo.json` (09:01) it's six
> each row, and the difference is in itself a result (§4 of the report).

---

## Arneses (executed; reproduced figures))

| File | What it measures | Order exact |
|---|---|---|
| `h4_tokens_catalogo.py` | Catalog budget in tokens and **the curve of variants** (what costs every coverage rule) | `.venv-mcp-filex/Scripts/python.exe bench/salidas-hito4/h4_tokens_catalogo.py` |
| `h4_arranque.py` | Cold opening by raw JSON-RPC, n=9, with warming | `.venv-mcp-filex/Scripts/python.exe bench/salidas-hito4/h4_arranque.py` |
| `h4_inspect_r8.py` | `inspect` in process vs staging (R8) vs `ffprobe`, n=15, **two noise witnesses** | `.venv-mcp-filex/Scripts/python.exe bench/salidas-hito4/h4_inspect_r8.py` |
| `h4_r4_latencia.py` | R4: same message **and the same latency** for «prohibited» and «doesn’t exist»? n=201 | `.venv-mcp-filex/Scripts/python.exe bench/salidas-hito4/h4_r4_latencia.py` |
| `h4_ads_w9.py` | W9 (alternative flows) reproduced in the core + the proposed patch tested **in memory** + regression of the two suites | `.venv-mcp-filex/Scripts/python.exe bench/salidas-hito4/h4_ads_w9.py` |
| `h4_spec_sonda.py` | Generate the `spec.json` for the **shared harness** `bench/scripts/mcp_probe_bin.py` (that **it didn't get copied or touched**) | see below |
| `h4_cliente.py` | The experiment against **Claude Code real**: abstains outside coverage? Does the deferred catalogue? | `H4_N=3 .venv-mcp-filex/Scripts/python.exe bench/salidas-hito4/h4_cliente.py` |
| `h4_registrar_mcp.py` | High-level Da `filex` in the `.mcp.json` **of the project** | `.venv-mcp-filex/Scripts/python.exe bench/salidas-hito4/h4_registrar_mcp.py` |

The probe goes in two steps, and **the client is from another era on purpose** (`mcp 1.29.0` against a server `2.0.0`, that is the check §5.3):

```
.venv-mcp-filex/Scripts/python.exe bench/salidas-hito4/h4_spec_sonda.py
.venv-mcp-lite/Scripts/python.exe  bench/scripts/mcp_probe_bin.py \
    bench/salidas-hito4/h4_spec.json bench/salidas-hito4/h4_sonda.json
```

## Results

| File | Contents | Heading figure |
|---|---|---|
| `h4_tokens_catalogo.json` | Curve of 7 catalogue variants | **1.605 tok** (6 motors) · with 3 engines **1.503** · budget **1.200** |
| `h4_arranque.json` | n=9, with warming | `initialize` **1.882 ms**, `tools/list` +2,3 ms |
| `h4_inspect_r8.json` | 5 files × 3 rivals | `inspect` **0,21–0,59 ms** (no 0,04–0,06) |
| `h4_r4_latencia.json` | 6 cells, n=201 | fuera-existe **6,5 µs** vs out-no-exist **6,4 µs** → reason **1,016** |
| `h4_ads_w9.json` | Before / average correction / complete correction + regression | reads 72 B and write 94 B by ADS with `veredicto: ok`; fixed, **61 green tests** |
| `h4_sonda.json` | 12 calls for shared harness | `tokens_catalogo` **1.503** (confirms its own measure by another way) |
| `h4_cliente.json` | 15 executions `claude -p` | **15/15 matches**, **15/15 with deferred catalogue** |
| `h4_cli_*.jsonl` | Trace `stream-json` of the 15 runs | are the test **what** tool acted, not only that it was successful |
| `h4_sonda_stderr.txt` | `stderr` during the probe | the notice `SEP-2577` of `roots` pre-trial |
| `h4_spec.json`, `h4_mcp_cliente.json` | Entries generated | — |
| `h4_roto.png` (110 B) | Fixture: PNG with valid signature and garbage body | for the case “the engine fails» |

## What was generated and erased

`arena-cliente/` (605 KB of copies of the corpus), `tmp/`, `tmp-sonda/` and disposable work directories of each conversion. None is version: they are reconstructed by running the harnesses above.

## What was NOT touched

`bench/scripts/mcp_probe_bin.py` (arnés shared, used as with a spec of its own) · `bench/salidas-referencia/referencia.json` · `~/.claude.json` ·
`.venv-ai`, `.venv-paddle`, `.venv-mcp-md`, `.venv-marker` · `filex/nucleo.py`,
`motores.py`, `grafo.py`, `contrato.py`, `confinamiento.py` (the patch W9 tested **in memory**, not on disk) · `pruebas/test_hito1.py` · `.wslconfig`.
