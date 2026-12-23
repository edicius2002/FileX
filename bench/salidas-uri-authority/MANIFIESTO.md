# `bench/salidas-uri-authority/` — N37, the *authority* of a `file://`

Outputs of `bench/uri-authority.md` (worker7, CPU lane, round 17, 04/09/2026).

**Everything is text**: there's not a single binary, so there's nothing to rot (§6 of
`CLAUDE.md`). The `.json` are results and the `.py`/`.js` are the Arnes that produce them.

## Measuring environment

| What | Value |
|---|---|
| Interpreter | `.venv-mcp-filex\Scripts\python.exe` — **Python 3.11.9, win32** |
| Runtime Customer | **Node v22.23.2** (the one of Claude Code) |
| MCP client probed | **Claude Code 2.1.260**, protocol `2025-11-25` |
| Docker | 29.4.3, demon up |
| Machine state | **Don't clear**: another agent working on documentation |
| `cwd` of the probes | the *worktree* `agent-a146f8a533c52cb89` |

> The `cwd` imports and is not decoration: half row N37 consists of
> `os.path.abspath` completes a route without unit with the **process**, so the routes `D:\…` that appear in the results come out of the tree that lives in
> `D:`. In another unit, the leak would point to another place — but it would point the same.

## Files

| File | `sha256` (12) | Bytes | Reproduction command |
|---|---|---|---|
| `sonda_uri.py` | `4c1f30bc1b50` | 5 913 | *(test harness)* |
| `sonda_uri_antes.json` | `f6c775b220c0` | 9 127 | `python bench/salidas-uri-authority/sonda_uri.py` **about the code `2498f4b`** |
| `sonda_uri_despues.json` | `269491cd6439` | 6 915 | `python bench/salidas-uri-authority/sonda_uri.py` on the tree of this branch |
| `tabla_candidatos.py` | `1a22cfcabd69` | 8 236 | *(test harness)* |
| `tabla_candidatos.json` | `243cde988670` | 15 029 | `python bench/salidas-uri-authority/tabla_candidatos.py` |
| `productores_node.js` | `834c3a7d93bb` | 2 320 | *(test harness)* |
| `productores_node.json` | `c2ca7d50dc29` | 2 409 | `node bench/salidas-uri-authority/productores_node.js` |
| `productores_py.py` | `2347349b3ca9` | 2 746 | *(test harness)* |
| `productores_py.json` | `31a5ec45611b` | 2 232 | `python bench/salidas-uri-authority/productores_py.py` |
| `srv_sonda_roots.py` | `349ef6863c14` | 4 104 | *(harness; it is launched by Claude Code, not executed by hand)* |
| `cfg_roots.json` | `d5489c6ff4fc` | 470 | *(arne configuration)* |
| `r_roots_cliente.jsonl` | `38e635a2962a` | 1 851 | `cd bench/salidas-uri-authority && rm -f r_roots_cliente.jsonl && timeout 300 claude -p "Responde solo con la palabra LISTO." --mcp-config cfg_roots.json --strict-mcp-config --max-turns 1` |
| `sonda_unc.py` | `07f4430ed35b` | 2 360 | *(test harness)* |
| `sonda_unc.json` | `cabcf220e552` | 1 420 | `python bench/salidas-uri-authority/sonda_unc.py` |
| `sonda_c4_unc.py` | `313909898841` | 4 596 | *(test harness)* |
| `sonda_c4_unc.json` | `20c6a85bd626` | 1 322 | `python bench/salidas-uri-authority/sonda_c4_unc.py` |
| `sonda_alias_destino.py` | `53ff81f11844` | 4 016 | *(test harness)* |
| `sonda_alias_destino.json` | `5844153bc4e3` | 1 752 | `python bench/salidas-uri-authority/sonda_alias_destino.py` |
| `ab_discriminan.py` | `d4a90c4f7eea` | 7 850 | *(test harness)* |
| `ab_discriminan.json` | `b57ceb58baf7` | 6 947 | `python bench/salidas-uri-authority/ab_discriminan.py` |
| `coste_n37.py` | `ba6f1faa37e2` | 5 578 | *(test harness)* |
| `coste_n37.json` | `ea35d7b3ba66` | 839 | `python bench/salidas-uri-authority/coste_n37.py` |
| `coste_n37_tanda2.json` | `ef4ff0aa532d` | 837 | idem, second batch |
| `coste_n37_tanda3.json` | `fb8154a690c3` | 835 | zydem, third tan |
| `suite.log` | `b4a01c6f15e5` | 1 142 | `python -m pytest pruebas -q > bench/salidas-uri-authority/suite.log` (the LIMPIA batch §8.2) |

`python` = `.venv-mcp-filex\Scripts\python.exe`, with `PYTHONIOENCODING=utf-8` (without her, the console `cp1252` of this machine revisites when printing an emoji;
it's from the terminal, not the harness).

## Two notices for those who reproduce this

1. **`sonda_uri_antes.json` does not reproduce with the tree today.** It is the half “before” of an A/B, and to regenerate it you have to mount the old code:
   `git show 2498f4b:filex/mcp.py`. JSON himself brings the `sha256` of the function that he measured, `control_de_identidad`, precisely so that a file can not pass through the other (pitfall 119).
2. **`ab_discriminan.py` don't touch the living tree.** Mount each version in a temporary copy (pitfall) 84: the code is not edited under measurement) and deletes the copy when finished, also if it fails.

## The harnesses copied

`srv_sonda_roots.py` is an adapted copy of
`bench/salidas-tasks-protocolo/srv_sonda_initialize.py` (worker4, round 16), as the boss `CLAUDE.md` §1: the shared harness is not touched, it is copied. What was added is the emission of `roots/list` —that is a request **server → client**— and the record of your response.
