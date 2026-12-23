# MANIFIESTO — bench/salidas-mcp-cabos-2/ (agent M1, C4 + C5)

It's all text (JSON/JSONL/PY)/PS1/LOG/TXT); **~260 KB**, without binary (`c4a_trabajo`, `c5_trabajo`, `c5_staging`) it **erased** when it's over. `.mcp.json` of the project
**it didn't touch** (the probes use `--strict-mcp-config` with configs of this directory).

`sha256` = first 16 hex: `.venv-mcp-vam` (video-audio-mcp stdio test harness),
`.venv-mcp-sdk-2x` (generators/sounds), `claude` 2.1.238, `node` v24.19.0 (WSL2).

## Arneses and generators (reexecutable)

| File | sha256 | Reproduces |
|---|---|---|
| `c4a_deadlock_resto.py` | 75E5A1EC1A811261 | `C4A_TIMEOUT=18 .venv-mcp-vam/Scripts/python.exe c4a_deadlock_resto.py` → `c4a_resultados.json` |
| `c4a_retry3.py` | 6093C94E8D9D4C45 | `.venv-mcp-vam/Scripts/python.exe c4a_retry3.py` → `c4a_retry3.json` (the 3 early bugs, with audio) |
| `c4_probe_srv.py` | 6D7D08679868EA73 | MCP probing stdio server (tools/resources/prompts + log from initialize) `salidas-saturacion/stub_mcp.py` |
| `c4_gen_catalogos.py` | 3A4F414C223B64F8 | `.venv-mcp-sdk-2x/Scripts/python.exe c4_gen_catalogos.py` → heavy/light catalogues + `c4_mcp_*.json` |
| `c4_correr_claude.ps1` | 06A82B9D35864263 | `./c4_correr_claude.ps1` → the 6 meetings `claude -p` of C4b/c/d |
| `c5b_cruce_inspect.py` | 8E5F043BB1C1503A | `.venv-mcp-vam/Scripts/python.exe c5b_cruce_inspect.py` → `c5b_cruce_inspect.json` |
| `c5a_symlink_wsl.py` | E48ABD72F1A75BD9 | `wsl bash -lc "C5A_DUR=12 python3 <ruta>/c5a_symlink_wsl.py"` → `c5a_symlink_linux.json` **(blocked: VM WSL2 fall, not generated)** |

## Results (JSON))

| File | sha256 | Contents |
|---|---|---|
| `c4a_resultados.json` | EE7599DA06B15697 | 20 tools × preexisting: **18 DEADLOCK, 3 RESPONDS(error-ff)** |
| `c4a_retry3.json` | ECEC0F258A943FD2 | Re-execution of the 3 with audio: 2 DEADLOCK + 1 format error |
| `c4a_cvf_matroska.json` | 90386636A84C3079 | `convert_video_format` with `target_format=matroska`: **DEADLOCK** (close the 20.ª) |
| `c4a_stdout.log` | 7BD929D484CD91A3 | Live Trace of harness C4a |
| `c4_out_pmin_{pesado,ligero}_{deftools,notools}.json` | see | usage de las 4 cost sessions (TOTAL: deftools 26.941=26.941; notools 11.188 vs 7.890) |
| `c4_out_penum_pesado_{deftools,notools}.json` | 40C21A5A..., 28AA8827… | The model: `NO_VEO_DESCRIPCION` (deftools) vs description pasted (notools); resources/prompts = "NINGUNOO» |
| `c4_out_penum_40_notools.json` | 1905D42A933E334C | 40 tools: description `[truncated]` even without internal tools |
| `c4_log_{pesado,ligero,40}.jsonl` | F629E1CF..., 5F2C36A3..., ACB3B6CF… | Achievement: `initialize` (roots.listChanged=true), `tools/list`, `resources/list`, `prompts/list` |
| `c5b_cruce_inspect.json` | DD1E05D4683005C7 | Curva copy (1–256 MB), actual ffprobe/process, and cross-section (~70 MB is batch) |

## Catalogs and configs (regenerable with `c4_gen_catalogos.py` / block inline)

`c4_cat_pesado.json` (2BF3C813), `c4_cat_ligero.json` (3E3DD7AA), `c4_cat_40.json` (1ED573B5),
`c4_mcp_{pesado,ligero,40}.json`, `c4_smoke_log.jsonl`.

## stderr of each session `video-audio-mcp` (C4a)

`c4a_stderr_*.txt` — one by tool executed (G1/G2/G3), more `retry_*`, `full*_cvf`,
`cvf_matroska`. Each is the trace of the server `video-audio-mcp` for that case (581 B: pydantic warnings + `CallToolRequest`). They don't bring new content about JSON; they're traceability.

## Key facts (to quote without opening the JSON)

- **C4a:** 26/26 tools for `video-audio-mcp` that play FFmpeg **hang** with pre-existing output. 0 exceptions 3 «answers» were early bugs for inputs (source without audio; `-f mkv` invalid → `matroska`).
- **C4b:** `client_capabilities.roots.listChanged = true` (Claude Code 2.1.238).
- **C4c:** the client calls `resources/list` and `prompts/list`, but the model responds “NONE».
- **C4d:** heavy deftools = light=**26.941** total tok (different); heavy notols — light=**3.298** tok (Assian): «*Their schemas are NOT loaded*».
- **C5b:** cross-check `copia==ffprobe` ≈ **70 MB** (this is a batch, copy 1.225 MB/s) / **~94 MB** (batch
  `cabo5`, 1.628 MB/s). `inspect` in process: **0,04–0,06 ms**. `ffprobe`: ~57 ms.
- **C5a:** BLOCKED BY `Wsl/Service/0x8007274c` (VM WSL2, cap 1,9 GiB, `.wslconfig` untouchable).
