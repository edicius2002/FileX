# MANIFIESTO — `bench/salidas-latencia-gotenberg/`

Outputs of `C35` (round 10, worker2): clean latency n≥9 with witnesses
`bench/gotenberg-y-mcp.md` he left the PENDING `bench/oraculo-y-gotenberg.md` §2.

## Files

| File | Size | sha256 | Command |
|---|---:|---|---|
| `medir_latencia.py` | 7 719 B | `c6b27b643ac318d99dcfa3fcd97c08b40ff40d48e2b11a1b078e65e381667aec` | `python bench/salidas-latencia-gotenberg/medir_latencia.py` |
| `resultado.json` | 3 125 B | `477194d52df30926bb9ef93dc817f7222864b7117d7e261c0439e614b30e6841` | output of the previous command |

## Notes

- `n=11` via, `txt → pdf` by LibreOffice in both (self-driven engine in Gotenberg and in `filex-c13`, to make the difference measured the architecture — living service against container ephemeral by conversion — not the engine).
- **Don't reimplement the `argv` of `docker run` manually**: calls `filex.nucleo.FileX.convertir()` directly (pitfall 79). It creates one `FileX` instance and reuses it, as `filex/api.py` does in production.
- The PDF output of each conversion is written in a temporary directory that the script itself creates and deletes (`shutil.rmtree` in the `finally`); no version of it. `docker ps -a` before/after confirms 0 orphans of this batch (pitfall 37).
