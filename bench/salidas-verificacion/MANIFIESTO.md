# MANIFIESTO — `bench/salidas-verificacion/`

Report: **`bench/coste-verificacion.md`** (raw data index in its §9).
All content is text (`.py`/`.json`/`.txt`/`.log`) and it is versiona entero (regla §6): there are no binaries to rot — the conversions these scripts produce to measure are written in a temporary directory and deleted alone.

**MEASURED** (`sha256sum`/`wc -c` on the tree in `ccb/worker2`, 01/09/2026).
Unique commit of the directory: `f0a0858` ("Research of the File Conversion Ecosystem").

## Sources (written by hand, non-regenerable) are the program)

| File | Size (B)) | SHA-256 |
|---|---:|---|
| `trabajos.py` | 7 887 | `caed92d6cc0ba350ca645ab01bfd35897070e248fd10c7e7bd08874614dbec71` |
| `medir.py` | 13 103 | `d5fc984852d206efa6b7eaa4bf74dc2a110d004a9d973fc98ecc202c063ab6d3` |
| `puntos.py` | 3 548 | `f6c599d2596615a4359e2cf5775b7f03d50328c2465111cff4195ce52b26cd81` |
| `convertir.py` | 4 656 | `3c043954451f5bfc7770374157d3818ec44ce9d42a3c44d44608df70debbffc3` |
| `conv_datos.py` | 1 645 | `c29c50450d7f0199b70d3361d6c643dabb79ebc78c5f72e463dc91daafb75a29` |
| `ratio.py` | 3 712 | `672e20ad372e5863df33dc626958318c4023922ad3056342a8fa6aa2c66e5dad` |
| `fallos.py` | 6 739 | `c90c9d2110e6df872b1a3c2a727f7a22ba3ee601e6265a287d799429048d4605` |

`trabajos.py` it's a bookstore (`trabajos()`, `cargar_referencia()`) that reconstructs the 53 gold standard outputs with its **order** —starting at
`bench/salidas-referencia/referencia.json`, that is not touched (regla §1)—;
they import `medir.py`, `puntos.py`, `ratio.py` and `fallos.py`. Everybody does
`sys.path.insert(..., "bench/scripts")` and matter `verificador` right there (`bench/scripts/verificador.py`, before moving to `filex/verificador.py` of `bench/hito3-mudanza.md` — this report is from a previous round).

## Generated outputs — exact order (read of the code)

| File | Size (B)) | SHA-256 | Command |
|---|---:|---|---|
| `correccion.json` | 27 641 | `f39406318ec9a2663821a4afb290cd35d5600478acbe498c00331123884478e6` | `python bench/salidas-verificacion/medir.py correccion` |
| `correccion.txt` | 1 112 | `8ce7247bad2b80881685c39978a68a70bcb60a34b507d9530026e14d9b02eae2` | same command, captured stdout: `python bench/salidas-verificacion/medir.py correccion > correccion.txt` |
| `unitario.json` | 10 563 | `f389fc3a8db060a71f9e6eaf617ef9aba5879618089d3ed75d066c26124160ec` | `python bench/salidas-verificacion/medir.py unitario` |
| `lote.json` | 6 527 | `2a0a144f411ba79297c9b45f371ce7428b7e58f6cb32f6852a2cbc4da44d047a` | `python bench/salidas-verificacion/medir.py lote` |
| `puntos.json` | 9 070 | `de336f013ddcc1a8c151f22ff8dc060f667b24c6d6c8bdfa675c4523920cf22e` | `python bench/salidas-verificacion/puntos.py` |
| `conversion.json` | 6 823 | `edda6c2942bce8186a9bd3453113f109ab7119a1b3b520465c804b2b77814491` | `python bench/salidas-verificacion/convertir.py` (executes 39 `ordenes` of `referencia.json`; the 3 of `datos` the relaunch via `python conv_datos.py <id> <entrada> <salida>`) |
| `conversion.log` | 4 938 | `c35a5f35682684bb9e3d63fc1c451f8211c2db82ebb0a0a669eef25312e911a4` | same command, captured stdout: `python bench/salidas-verificacion/convertir.py > conversion.log` |
| `ratio.json` | 25 584 | `f5c534443993891c6bfdbfac20d364ff8c8b1775178fb183bbd01ec9f10a604c` | `python bench/salidas-verificacion/ratio.py` — **requires that `conversion.json` already exists** (read it, it doesn't regenerate it) |
| `fallos.json` | 5 241 | `e38d266f893532c8d6897de4188c734d65de39b44f1bff272c130a82de487a2c` | `python bench/salidas-verificacion/fallos.py` |
| `fallos.txt` | 3 038 | `de1e40157b4d36a704447fed283e28ce467167f88e4eb6715faf64c1f5342210` | same command, captured stdout: `python bench/salidas-verificacion/fallos.py > fallos.txt` |

`trabajos.py` does not generate a file: its `__main__` (`python bench/salidas-verificacion/trabajos.py`) only print the count of works and missing routes to stdout (comparing integrity, not a generator).

## PENDING: `bytes_leidos.json` does not reproduce any directory script

Real Content: A List of `{fichero, bytes, leidos}` (e.g..
`{"fichero": "16bit_tif-to-d16.png", "bytes": 61849791, "leidos": 133}`) — how many bytes had to read the probe **in process** compared with the total size of the file, which is the evidence behind the assertion of
`bench/coste-verificacion.md` that "reading headers in process" does not run the entire file. **Nor `bench/scripts/verificador.py` no `.py` of this directory exposes or records a counter `leidos`/`bytes_leidos`** (`grep -n "leidos" bench/scripts/verificador.py` the field looks like it's been released from an interactive session that it wrapped up in
`open()`/`.read()` with a byte counter during a pass
`V.sondear()` on the 53 outputs, and that wrap was not saved as a script. It's the same pattern as `grafo-popular.json` in
`bench/salidas-fidelidad/`: the data is plausible and consistent with what the report describes, but there is no one-line order that reproduces it today. Declared as known debt, not invented.

## Exception of reproducibility, declared

`convertir.py` literally invokes 39 `orden` of
`bench/salidas-referencia/referencia.json`, including `gswin64c` (Ghostscript
**native to Windows**, not the `gs` of this WSL) and use `FILEX_TMP` or the time of the system to write and delete the conversions; `medir.py lote` also uses `cmd /c exit` as a process cost floor, which is **specific Windows** and has no direct equivalent in this environment. In this WSL are available `magick`, `ffmpeg` and `python3`, but no `gswin64c` nor `cmd`, so I didn't re-execute these five scripts to verify bit by bit their JSON; the
orders above are deducted with confidence to read the code and to contrast
`correccion.txt`/`fallos.txt`/`conversion.log` (which are exactly the stdout that each script prints, not a confirmed reproduction in this session.
`bench/scripts/verificador.py` referenced by all of them remains present without any subsequent changes registered in this directory.
