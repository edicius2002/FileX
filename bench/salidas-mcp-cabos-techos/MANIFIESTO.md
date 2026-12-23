# MANIFIESTO — `bench/salidas-mcp-cabos-techos/`

Outputs of **`bench/mcp-cabos-y-techos.md`** (worker2, CPU/Docker lane, round 14, branch `cpu/mcp-cabos-y-techos`). Close the items **2, 5 and 6** of `C36` e instrumentan el **3**.

**All of here is text** (`.py` and `.json`): it is versiona entero, by §6 of
`CLAUDE.md`. There's not a single binary, so there's nothing to rot.

## How it reproduces everything

**Compulsory insert: `.venv-mcp-filex`**, the only one with `mcp>=2.0.0` (pitfall 14). From the root of the repository:

```sh
git lfs checkout                        # trampa 34: el corpus, o la sonda mide punteros
.venv-mcp-filex/Scripts/python.exe bench/salidas-mcp-cabos-techos/sonda_protocolo.py
.venv-mcp-filex/Scripts/python.exe bench/salidas-mcp-cabos-techos/subsuncion.py
.venv-mcp-filex/Scripts/python.exe bench/salidas-mcp-cabos-techos/sonda_idempotencia.py
```

Three are **determinists** and **they don't touch the GPU**: don't take the lock or need it. `sonda_idempotencia.py` invokes ImageMagick through `FileX`, so he needs to `magick` in the `PATH`; the other two, only the SDK.

## Files

| File | `sha256` | bytes | Correct order that reproduces it |
|---|---|---:|---|
| `sonda_protocolo.py` | `d854e7b2548629e09ab12008c809a1c40157bd0a72b3f0f2c60bba6822d08eed` | 5 952 | *(source, handwritten)* |
| `protocolo.json` | `65d45a04ade07d503b0d18f9a1dc054f074b3a081a8ae99eb5b6427190ebe6a1` | 4 618 | `.venv-mcp-filex/Scripts/python.exe bench/salidas-mcp-cabos-techos/sonda_protocolo.py` |
| `subsuncion.py` | `3360d4b249fedb8fedef922ca3604a860de754672f3038d3daa1a926d38d5f21` | 12 986 | *(source, handwritten)* |
| `subsuncion.json` | `dbf5647d5b8221849a86af8f581f819def97314d6a57cd4bb4f8bb2419241120` | 4 009 | `.venv-mcp-filex/Scripts/python.exe bench/salidas-mcp-cabos-techos/subsuncion.py` |
| `sonda_idempotencia.py` | `fb2f15c2a85b876ffca8c019a61b79393be94fec92a0bb91600398a7868c8834` | 10 921 | *(source, handwritten)* |
| `idempotencia.json` | `c6051a7a0647df5f69060513333db52de2bc7f0d3e55a7741c35863c3086354b` | 2 178 | `.venv-mcp-filex/Scripts/python.exe bench/salidas-mcp-cabos-techos/sonda_idempotencia.py` **under the M3 post** |
| `idempotencia_antes.json` | `df6f608fbbd06b3fbd6794f66213300fbc9782dcc6c44e66c2acf864a7fa88db` | 1 825 | the same order **about the commit `ee749a1`**, I mean before the settlement `Raices.asegurar()` |

The `sha256` of the three `.json` they're worth it **this is it** machine and **this is it** tree:
`protocolo.json` save the interpreter's version, and `idempotencia.json` save
`job_id` and temporary routes, which change in each run. **What is reproduced is the VEREDICTS, not the `sha256`** — and verdicts are tabulated in the report, cell to cell.

## External units, declared

- **`repos/mcp-refs/video-audio-mcp/server.py`** — positive control
  `subsuncion.py`. Is in **`.gitignore`** (they're reference clones, so
  **in a clean clone there is no** and the probe says it at its output (`{"error": "no está …", "nota": "repos/ está en .gitignore"}`) instead of re-selling, it's the pitfall 104: what is checked is what is versioned — that is why positive control of the **suite** (`pruebas/test_hito4.py`, class
  `Subsuncion`) is **synthetic and hermetic**, and this probe is the one that measures against the real server.
- **`corpus/imagen/tipico.png`** (42 855 B, Git LFS) — entry
  `sonda_idempotencia.py`, that **publicizes its size** in the JSON (`entrada_bytes`, `entrada_es_puntero_lfs`) for a pointer 130 B don't go through good (pitfalls) 34 and 107).

## What's NOT here, by the way

- **`bench/salidas-mcp/mcp_probe.py` and `bench/scripts/mcp_probe_bin.py`** they are shared harnesses and have not been touched (§1 of `CLAUDE.md`). These three probes are their own and do not derive from them.
- **No real emission of `notifications/roots/list_changed`.** It cannot be forced and it has not been manufactured: what is the instrumentation in
  `filex/mcp.py` (`Raices.emisiones` and `FILEX_MCP_REGISTRO_ROOTS`) and the statement `PENDIENTE` in §4 of the report.
