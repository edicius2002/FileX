# MANIFIESTO — `bench/salidas-patron-multi/`

C41. Report: **`bench/patron-multifichero.md`** (commit `8765303`, 31/08 11:10, "WIP N28/C22"). Your "## Reproductible outputs" section already brings the complete table; this manifest reproduces it in the directory and confirms the hashes against the current tree.

**MEASURED** (`sha256sum`/`stat`, 01/09/2026 — matched exactly to the report).

| File | Size (B)) | SHA-256 | Command |
|---|---:|---|---|
| `reproducir.py` | 5 343 | `2431a67b6ccb4780bfdafa8fd1520312dc8d32bed7035171378ed20b4f95374f` | source |
| `resultado.json` | 9 756 | `6945f7b51b5fb32859349eef1973c0e1e9f59716681e1efe5a31dfac7d8c209f` | `python3 bench/salidas-patron-multi/reproducir.py`; explicit tope 180 s per cell |

Each cell records `rc`, bytes, order and `stderr`; accepted as good only with `rc == 0` and positive bytes.

## Veracity note — what conclusion of this report remains in force

This report measures **two open items in the same batch, with different destinations**:

- **N28** (report section): proposes to discontinue
  `n_audio × bitrate_audio_bps` in V10. **SUPERADO/REFUTADO** by the subsequent report `bench/bitrate-por-pista.md` (commit `d2bcb7b`, same day 31/08, 13:27 — two hours later): that subtraction can overestimate the video when
  `-b:a` order is below the amount obtained, so it was withdrawn `V10` and of `decidido`. The inventory quotes `bitrate-por-pista.md` for N28, not this file — correct, verified in this same audit.
- **C22** (report's own section): the "Legitimate Multi-Ficher Exit" criterion (HLS `.m3u8` + sequence `%03d`), with 0 false positives on the gold standard. **This report is still the current evidence of C22** — he doesn't touch or contradict him `bitrate-por-pista.md`, that only speaks of N28 and C25. The code (`DESTINOS_MULTIFICHERO`, `censar_dir` in
  `filex/verificador.py`) remains intact in the tree.
