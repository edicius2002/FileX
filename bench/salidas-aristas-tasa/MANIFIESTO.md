# MANIFIESTO — `bench/salidas-aristas-tasa/`

C41. Report: **`bench/aristas-y-tasa-audio.md`** §"Outputs", which already brings the complete table; this manifest reproduces it in the directory and confirms that the hashes match the current tree (reglance §6).

**MEASURED** (`sha256sum`/`stat` against `bench/aristas-y-tasa-audio.md`, 01/09/2026 — matching exactly).

| File | Size (B)) | SHA-256 | Command |
|---|---:|---|---|
| `medir.py` | 7 494 | `ffcbc750b39ff5ae05189db0375b59cdcacc225830fbc6d5ce188046ebdf9ba5` | source, handwritten |
| `resultado.json` | 62 355 | `cd3bf4acb01598901d7544ab5c7310b762a0e447176f6bfc1c8b41654d2c65f6` | `python bench/salidas-aristas-tasa/medir.py` from Git Bash |

No binary version. Each cell of the result records order, `rc`, bytes, `stderr` and second attempt if the first failed (regulatory "two attempts for trouble").
