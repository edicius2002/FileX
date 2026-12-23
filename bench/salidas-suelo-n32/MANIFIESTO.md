# MANIFIESTO — `bench/salidas-suelo-n32/`

Outputs of `N32`/`C36`/`B3` (worker10, lane `edicius2002/filex-suelo-y-mcp`). See
`bench/suelo-y-mcp.md`. No binary: `marker_out/` created empty (two attempts at `B3` aborted before producing output, see §3 and deleted.

## Files

| File | Bytes | sha256 | Command |
|---|---:|---|---|
| `remedir_oraculo.py` | 6155 | `45a5dad3c68e54e602c6590ca872e67bd915677bec94b8209aa0a820c0f933e6` | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-suelo-n32/remedir_oraculo.py` |
| `resultado_fresco.json` | 7194 | `216afa7381e7c2771362c8ee58e95b9fdbfe388e3a931383171880b9233a2c34` | output from the previous order (the last of the two runs 5 tandas; the 5 "" quoted in the report §1.1 they were read as a console and not kept separately — the order is deterministic in method, not in result, because it depends on the state of the machine in each batch) |
| `medir_suelo_alto.py` | 4578 | `038fbfcba77cf6b1689f66a246f8af6d421385000eef8e7fb95367856c07283f` | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-suelo-n32/medir_suelo_alto.py` |
| `resultado_suelo_alto.json` | 856 | `0ea85b13ec245dd0fa66c0a7fc047bb0804e9a3741cde49b6ceb8dc1f9efe948` | output of the previous command |
| `medir_operacion.py` | 4726 | `e66665c1365c4a618dfa9677d9e798bba4a8d88bc70e21586cf9824e0f1cf89a` | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-suelo-n32/medir_operacion.py` |
| `resultado_operacion.json` | 828 | `e6eb56dbb36c887130ee0a315b7a29f764a06bcaee53cd5a8ceae23486074637` | output from the previous order (last of 4 tandas; the 4 are quoted in the report table §1.3) |
| `medir_job_denegado.py` | 6707 | `99ea9ba005b0f7f30ee2d117310eb239709f043bdeaca3d05dd966ea3f0f902f` | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-suelo-n32/medir_job_denegado.py` |
| `resultado_job_denegado.json` | 759 | `44c7c27bfa5b3ee5d6a860bc26032d1cefe4f1ceb6239f01a2b977af298de3ed` | output of the previous command |
| `medir_catalogo_proyectado.py` | 4951 | `2dc5a5a763dc9d3aa8de6f143e98d5748afb40cdcdd1d0c20d1bf1d1d36478d5` | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-suelo-n32/medir_catalogo_proyectado.py` (needs Docker upstairs and Gotenberg alive `:3200`) |
| `resultado_catalogo_proyectado.json` | 713 | `601b969264eb94a399589dfedd57f389188f9dd0334b2e9ddf782077d6a2a1fe` | output of the previous command |
| `medir_marker.py` | 8711 | `305384a699fd580714d2409a1a2ccc50de43ccfbcea5bfb0394c3cb3bb3ca3b3` | `D:\Work\research\FileX\.venv-marker\Scripts\python.exe bench/salidas-suelo-n32/medir_marker.py` — **SECURITY COUNCIL**: in this machine, this order has thrown twice a `docker run --runtime nvidia --gpus device=0` without anyone taking the GPU lock (see `bench/suelo-y-mcp.md` §3). The script brings a guardian that kills the tree as soon as a child is detected `docker*`, but **do not execute it without taking the GPU lock first** or without checking to keep reproducing before trusting the guardian. |
| `resultado_marker.json` | 1316 | `604f1c60e8f68b12bafa2e9026fc4e02a5042a0cbf44cdc385df2bdc3a98a162` | output from the previous order (second attempt, `--mode fast`; the result is the aborted block, not a measure of `marker`) |

## Notes

- `remedir_oraculo.py` and `medir_suelo_alto.py` miden `Confinamiento.resolver()` in insulated (in-process, n=2000/cell — same methodology as `bench/salidas-oraculo-n9/medir_oraculo.py` from the previous round, without writing about your files.
- `medir_operacion.py` measures `FileX.convertir()` complete (n=500), same methodology as
  `bench/salidas-oraculo-n9/medir_convertir.py`, YA with the floor by operation implemented in
  `filex/confinamiento.py`/`filex/nucleo.py` — is the measure of LATER; the BEFORE is quoted from the
  `resultado_convertir.json` of the previous round (it does not reproduce here to do not duplicate a file of another agent).
- `medir_job_denegado.py` measures `Servicio.convert()` with `fx.convertir` monkeypatched to a fast stub (not to spend real Docker/CPU on 400 and with calls `Trabajos()` pointing to a directory of its own (not to `%TEMP%/filex-trabajos` shared by the machine).
- `medir_catalogo_proyectado.py` NO modifies `filex/motores.py`: adds synthetic edges to the graph only within the script itself process, to project the catalogue without registering new engines in production.
- `medir_marker.py` is the only one who did NOT produce the measure that was requested (B3): the two attempts documented in `bench/suelo-y-mcp.md` §3 were aborted for security before the GPU container was created. `docker ps -a` and `docker images` were checked clean after each abortion (without container `surya-vllm-*`, without image `vllm/*`).
