# Outputs of N38 — the symlink-TOCTOU race (`bench/toctou-fd.md`)

worker13, round 22, lane `nucleo/toctou-fd`. It's all text (arneses) `.py` and results `.json`); **there are no binarys**. The `.json` are the versioned results (treaability); the `.py` are the harnesses that reproduce them.

| File | Bytes | sha256 (16) | What is / order that reproduces it |
|---|---|---|---|
| `probe_procfd.py` | 2953 | 08f579122e323fc5 | Sonda: `/proc/<pid>/fd/N` reopened by another process reaches the set inodo. `wsl.exe -e python3 .../probe_procfd.py` |
| `probe_motor_procfd.py` | 1797 | f810a595eb8baa90 | Sonda: `magick`/`ffmpeg` accept `/proc/pid/fd/N`. `wsl.exe -e python3 .../probe_motor_procfd.py` |
| `arnes_toctou_fd.py` | 7101 | 2b7492a4023466e5 | Linux harness: vulnerable vs `abrir_confinado` (in process and external motor cat). `wsl.exe -e python3 .../arnes_toctou_fd.py` |
| `arnes_toctou_fd.json` | 1697 | f0ab1b7bf815fb9a | Previous result: vulnerable 16,52 %, settlement 0/278301 |
| `arnes_toctou_windows.py` | 5184 | 45ad253d7d7d65ba | Windows harness: vulnerable vs. `abrir_confinado`. `PYTHONUTF8=1 .venv-mcp-filex/Scripts/python.exe .../arnes_toctou_windows.py` |
| `arnes_toctou_windows.json` | 1246 | 0d2197e495b6f521 | Outcome: vulnerable 0,067 %, settlement 0/35513 |
| `coste_denegacion.py` | 2722 | f8037c15fe4fed5f | Denial Cost (pitfall) 28). `PYTHONUTF8=1 .venv-mcp-filex/Scripts/python.exe .../coste_denegacion.py` |
| `coste_denegacion.json` | 436 | 81a19d48e744b2e5 | Outcome: denial 13,1 μs (intacta), valid path +107,7 µs |
| `discriminancia_n34_n35_n37.py` | 4887 | 05beff1cd8d33996 | A/B: N34/N35/N37 green with N38, red with his bug reintroduced. `PYTHONUTF8=1 .venv-mcp-filex/Scripts/python.exe .../discriminancia_n34_n35_n37.py` |

The `sha256` of the `.json` can vary between machines (kernel, python, number of attempts at fixed time of harness); the stable is CONCLUSION, not byte.
Absolute Routes of the Arnes: `bench/salidas-toctou-fd/<fichero>` from the worktree root; the Linux harness points to the worktree WSL route in its header.
