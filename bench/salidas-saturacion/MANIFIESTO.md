# MANIFIESTO — `bench/salidas-saturacion/`

Report: **`bench/saturacion-herramientas.md`** (agent C3, 21/08/2026, Claude Code 2.1.238).

**All text files** (`.py`, `.json`, `.jsonl`, `.log`, `.txt`, `.md`); there are no binary or `__pycache__/` in the tree.

## 1. How it was generated, as documented by the report itself (§9)

```bash
# catalogues: already extracted from bench/salidas-mcp-refs/multimedia/cat_vam.json and cat_lite.json,
# without rewriting a coma (§1.3) — there is no order of "generation" of its own, they are a cut

# the measurable SIN model (determinist, without LLM, ~1 s)
python bench/salidas-saturacion/estatico.py

# the behavioral grid (requires `claude` authenticated; ~2 h 540 runs)
python bench/salidas-saturacion/correr.py --modelo haiku  --reps 10 --hilos 5 --salida grid_haiku.jsonl
python bench/salidas-saturacion/correr.py --modelo sonnet --reps 5  --hilos 4 --salida grid_sonnet.jsonl

# score and tables
python bench/salidas-saturacion/puntuar.py grid_haiku.jsonl
python bench/salidas-saturacion/puntuar.py grid_sonnet.jsonl
python bench/salidas-saturacion/tablas.py  grid_haiku_puntuado.jsonl  "Haiku 4.5"
python bench/salidas-saturacion/tablas.py  grid_sonnet_puntuado.jsonl "Sonnet"
```

`correr.py` invocation `claude -p` as a subject (once on request, new process, `--tools ""`,
`--strict-mcp-config --mcp-config <catálogo>`, see §1.2) against `bench/salidas-saturacion/stub_mcp.py`, a MCP stdio server that serves the captured catalog and records the calls without running
`ffmpeg` I really do (§1.3). **He doesn't use `ANTHROPIC_API_KEY` nor any key to inference**: the report itself (§0, §1.1) documents that in the measurement machine **there was no API key**, and that the experiment was designed around that absence using `claude -p` as a subject instead of a direct call to the API.

## 2. Verification tried on this machine (worker2, WSL2, 01/09/2026)

- `python bench/salidas-saturacion/estatico.py` **it's reproducible without any more**: is determinist, without LLM, and does not touch the network. **It's not run again in this past** because the purpose of the commission is the traceability manifest, not reverifying the finding — but there is no blockage to declare for this particular script.
- **The behavioral grid (`correr.py`, 540 runs, ~2 (h) No relaunch.** It's not because of a lack of code: `claude` **yes is available in this environment** (`2.1.252`, other than the one `2.1.238` with which the report was measured. The reason for NOT running it is of scope and cost: 540 actual invocations of `claude -p` (billable/with fee, ~2 (h), and the order calls for a traceability manifest, not repeating an experiment 2 hours with
  calls to a model. **Reejay PENDING declared**, not blocked by environment.

## 3. Notice of POSIBLEMENTE EVIDENCE IRREPRODUCIBLE (not declared by this agent in `ci/evidencia-irreproducible.txt`)

`grid_haiku.jsonl` and `grid_sonnet.jsonl` are the output of calling on model aliases
`haiku` and `sonnet` claude Code **in a specific version of the CLI (2.1.238) and on a specific date (21/08/2026)**. A model alias does not fix a weight version: if Anthropic updates to which checkpoint points to `haiku`/`sonnet`, or if a newer version of Claude Code changes the behavior of `--tools ""` or injection of the MCP catalog, **relaunch
`correr.py` today I would not play these JSONL byte a byte, and could not reproduce even the pattern of choice that the report measures** (that 27 tools get more than 8). This has the same way as forensic evidence declared in `ci/evidencia-irreproducible.txt` for `bench/salidas-competidores/` (third-party containers that change version): here the "third-party container" is the same model behind the alias. **It is recorded here
and is reported in the report of this task; it is not edited `ci/evidencia-irreproducible.txt`** —the agent that manages `ci/heredado.json`— to be evaluated if it is appropriate to add this entry with your motive.

## 4. Files

| File | sha256 | bytes | Reproduction command |
|---|---|---:|---|
| `_ensamblar.py` | `9c38161269a73bf67e0a1a130e04ad1d22c98c0569f3e9b4cb1216436047f643` | 1070 | assembly `bench/saturacion-herramientas.md` from sections `_seccion*.md` — writing script, not measurement |
| `_seccion3.md` | `1d73997867390a34cd54fdb864905c36c69d5aebb2136da5e51cf8155aad25d6` | 7369 | source of the report, section 3 |
| `_seccion678.md` | `e4597f2134ded707f08de1a31c058bffb89fd8afb14e4bd3091b80e659552139` | 3337 | source of the report, sections 6–8 |
| `_seccion7.md` | `be83d644fbc4da52a90d05e3c0222ff26136fc1c548f40453dfe94db3de6f1e3` | 5255 | source of the report, section 7 |
| `_seccion8.md` | `ffda90376927fd4e36866ee6c613c4e3936c7004125f155fe3badd9ba1b6c269` | 2855 | source of the report, section 8 |
| `catalogo_A_vam27.json` | `b188f8011cd7dadeac980099cafbaa3319ee8c1ea5821f5371bd3a678f0228e0` | 38700 | cut `bench/salidas-mcp-refs/multimedia/cat_vam.json` (27 tools), without rewriting |
| `catalogo_B_lite8.json` | `f189006375b9612c4f78262b4b0c9034116b725b6b39c5662929200a8c99f434` | 11347 | cut `.../cat_lite.json` (8 tools) |
| `catalogo_C_vam14.json` | `cee95db1bbc7835ffcc1e3152fdc3fa0a13af18a21d0a4b0a8eb27e3b06509f7` | 22759 | subset of 14 tools for `cat_vam.json`, "C" catalogue of design (§2.2), does not exist as a real server |
| `correr.py` | `d18c0a9882c6943bca35e965a634534ee859ff4988793d37e6f8f9e92d0b2565` | 5659 | the harness — invoked as in §1 |
| `estatico.json` | `dcdb4a968233376f09d7f5a9d621e2ee6996ce0bd185cf378bf27ef49fe34ccd` | 23521 | `python bench/salidas-saturacion/estatico.py` |
| `estatico.py` | `386225cfb0d0084080d90b89ba4de577060dc6248eaf01ccb76dd54ae665a246` | 9633 | determinist, without LLM — reproducible as |
| `grid_haiku.jsonl` | `aa51e51515e097c129add00462462e2ab930510a1cf94106b10bd68d2e4e9124` | 430029 | `python bench/salidas-saturacion/correr.py --modelo haiku --reps 10 --hilos 5 --salida grid_haiku.jsonl` — see §2/§3, Regidity and potentially irreproducible byte |
| `grid_haiku.log` | `0370fbfede4399c57387a184df1aa9ee00d50fa9384d671351991e2fcd8752b0` | 20800 | log of the previous order (includes the arne failure of §8: `FileNotFoundError` in iteration 274/360 with 5 yarns, relaunched with 3) |
| `grid_haiku_puntuado.jsonl` | `5d3cb5df927b590decc4485feedc7f54a2e6fd440bf94f1cb71c0710b75ed1b4` | 114978 | `python bench/salidas-saturacion/puntuar.py grid_haiku.jsonl` |
| `grid_sonnet.jsonl` | `f6c0a3413ae03d4d9f787c561885701210c5b74ad46741fced10594ab08889f5` | 218698 | `python bench/salidas-saturacion/correr.py --modelo sonnet --reps 5 --hilos 4 --salida grid_sonnet.jsonl` |
| `grid_sonnet.log` | `0f1c7e335b6a4998d32a69cc0f6db6520faeac7a69f730c8a4f87aab3d05458b` | 9460 | log of the previous order |
| `grid_sonnet_puntuado.jsonl` | `30ed39002a3f77437e6bcdb1a722d25799785bef4f18e7b8a61c7f5284050a2b` | 58011 | `python bench/salidas-saturacion/puntuar.py grid_sonnet.jsonl` |
| `piloto_haiku.jsonl` | `a6854793c67f7ec01ce1e4960a53cbf3e6c8b13715f12e5e0f46d338bd9c9c6a` | 21404 | pilot 18 executions that validated the harness before the full grid (mism `correr.py`, `--reps` reduced) |
| `puntuar.py` | `eeec7c98cb0c9ba478a51ce2048d839813c7b9b9053a4a7b65b3b02090082112` | 8139 | punctuation script — determinist about a `.jsonl` already generated |
| `resumen_haiku.txt` | `3dc02dc2047450f14e6afe32507c16ebff80d6339b8853d9eb6cc738d5494fe3` | 7172 | output by stdout `puntuar.py grid_haiku.jsonl`, redirected to file |
| `resumen_sonnet.txt` | `dffaddcff163adbae2d5ac7ae2be4ae935971f1dc49750821e88733662162321` | 7108 | output by stdout `puntuar.py grid_sonnet.jsonl`, redirected to file |
| `stub_mcp.py` | `cc512818dc718ed05397be86d284f7c640ef3c5e780cbfae34367f66e9d93c31` | 4661 | MCP server stub invoked by `correr.py`, it doesn't run loose |
| `tablas.py` | `65a90a6b3b1fac89b1c03f7aea96da9c3685fae7a153cb867308ad9a9b04b623` | 4518 | `python bench/salidas-saturacion/tablas.py grid_haiku_puntuado.jsonl "Haiku 4.5"` / with `grid_sonnet_puntuado.jsonl "Sonnet"` |
| `tablas_haiku.md` | `d7d88afd42e917d515dbb1d1849820d363d053bfc232a73b2520dc50c2f43690` | 3769 | output from the previous order (Haiku) |
| `tablas_sonnet.md` | `02911d35f553b40a3b453a02212b31688f16e2a4d5c5fde4c7cc6a4aae528069` | 3769 | output from the previous order (Sonnet) |
| `tareas.json` | `bfff5cd5468cd43ae48055db8c2231e75826f0e3c28f486283919949cbc06450` | 12486 | the 12 requests and the criterion of correctness declared in advance — handwritten, not generated |
