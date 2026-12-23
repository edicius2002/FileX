# Outputs of `bench/tasks-protocolo.md` — row `C48`

worker4, CPU lane, round 15, 04/09/2026. Branch `cpu/tasks-protocolo`.

**All of here is TEXT** (test harnesses `.py`, results `.json`/`.jsonl`): it is versiona entero, according to `CLAUDE.md` §6. **There are no binaries and there's nothing rotten.**

## Disorder of all orders

| | |
|---|---|
| Interpreter | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` — **3.11.9, win32** |
| Packages | `mcp 2.0.0` · `mcp-types 2.0.0` · `tiktoken 0.14.0` |
| MCP client | **Claude Code 2.1.260** (`claude --version`) |
| Root | the *worktree*; the commands are thrown from their root |
| Docker | **no need** for any of these measures |

The commands go with `PYTHONIOENCODING=utf-8` because the console `cp1252` of this machine revolves when printing accents and emojis **inside** of the order (pitfall 52).

## Files

| File | `sha256` | Bytes | Correct order that reproduces it |
|---|---|---:|---|
| `sonda_tasks.py` | `130e8922e6f17cb3cb19f8c5d1585ce0d716fca6c0afd092b25b1b61c7bd90d2` | 6 861 | *(harness, handwritten)* |
| `sonda_tasks.json` | `0b4ea21d2cac64d7968c02c153202a239464000cae409dadb8d46c117f32e750` | 6 679 | `PYTHONIOENCODING=utf-8 timeout 120 .venv-mcp-filex/Scripts/python.exe bench/salidas-tasks-protocolo/sonda_tasks.py` |
| `srv_sonda_initialize.py` | `7e54e23ee073903062d793d3f67975cd519bfadd2050fb627da2e16ec6b5f879` | 3 180 | *(harness; it is launched by Claude Code, not executed by hand)* |
| `cfg_sonda.json` | `2ada9505e970f1c4bb139be57ba8970173607b96028eb9b3caa8d6d9723589f6` | 476 | *(cell A configuration)* |
| `r_cliente_2_1_260.jsonl` | `4236f279527fc0211b46a0c40f0334a98575a5ae1db144deb23597d55a6bcde1` | 1 140 | `cd bench/salidas-tasks-protocolo && rm -f r_cliente_2_1_260.jsonl && timeout 240 claude -p "Responde solo con la palabra LISTO." --mcp-config cfg_sonda.json --strict-mcp-config --max-turns 1` |
| `cfg_sonda_2026.json` | `8c635a6f265434bfbb6f555205d41031f4aa6de393e09cde41d1e1e6db162e80` | 516 | *(cell B configuration: fixed `FILEX_SONDA_PROTO=2026-07-28`)* |
| `r_cliente_2026.jsonl` | `6a0dbcd3a2d36098a5b3167dfca7ee61460df34e6581fba688a3a51861b63b5f` | 921 | `cd bench/salidas-tasks-protocolo && rm -f r_cliente_2026.jsonl && timeout 240 claude -p "Responde solo con la palabra LISTO." --mcp-config cfg_sonda_2026.json --strict-mcp-config --max-turns 1` |
| `sonda_viabilidad_codigo.py` | `0f2b20480d8d82d147bfee3745efcdefa1e931130a2b22461cc1c45e2207906d` | 4 141 | *(harness, handwritten)* |
| `sonda_viabilidad_codigo.json` | `19c2120cba3e006b241d5ada5e5a4043871dfa3713ac5cb6fcf4803d9bcb5cee` | 1 955 | `PYTHONIOENCODING=utf-8 timeout 120 .venv-mcp-filex/Scripts/python.exe bench/salidas-tasks-protocolo/sonda_viabilidad_codigo.py` |
| `srv_tasks_20.py` | `bb0762445a62d82bcb8344e385336d030f166cc15c7434b2faa6e7d8025632eb` | 2 191 | *(harnesses; throws it `cli_tasks_20.py`)* |
| `cli_tasks_20.py` | `64a49b75fa08b932d03bb60bfc8672de56baa875bbec51ecbac8741c67bdbf09` | 3 183 | *(harness, handwritten)* |
| `r_tasks_20.json` | `dc4ab2a4f4438807e89cd7ad8f4ff3aa2020fd9de0c0b3a9c11d142a2a98c662` | 2 478 | `PYTHONIOENCODING=utf-8 timeout 90 .venv-mcp-filex/Scripts/python.exe bench/salidas-tasks-protocolo/cli_tasks_20.py` |
| `coste_catalogo_tasks.py` | `f1c88403957583358cb3bc7d9f59d1b87cf9680a957eb7711ba1659f1f46de25` | 4 332 | *(harness, handwritten)* |
| `coste_catalogo_tasks.json` | `d0df6671f7b2c37af34fe7252a437cc9668901c7f03f34f2b63194a5b0a20079` | 1 027 | `PYTHONIOENCODING=utf-8 timeout 180 .venv-mcp-filex/Scripts/python.exe bench/salidas-tasks-protocolo/coste_catalogo_tasks.py` |

## Two notices for the one who repeats this

1. **Both `.jsonl` They are NOT determinists in the number of lines.** They register a real session of Claude Code; the `initialize` and their abilities do reproduce, but the `t_ms` and the closure `stdin` depend on the session. **What is published in the file are the fields
   `protocolVersion` and `capabilities`, that are stable.**
2. **`coste_catalogo_tasks.json` depends on REGISTER, not just the code.** This is soda
   **232 edges / 34 origin / 34 targets / 6 engines → 1 650 tokens**. The historical of
   `bench/gotenberg-y-mcp.md` myself 215 edges → 1 605. **If the record grows, the figure grows with it** (≈2,6 tokens per arista), so the order reproduces but the number is not a constant of the project. The three scenarios E0/E1/E2 they are comparable to each other because they leave the same execution.
