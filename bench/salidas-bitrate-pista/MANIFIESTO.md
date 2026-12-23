# MANIFIESTO — `bench/salidas-bitrate-pista/`

C41. Report: **`bench/bitrate-por-pista.md`** (N28, second track — replaces the approach `bench/salidas-cota-audio/` and `bench/salidas-patron-multi/` on the same N28, see `MANIFIESTO.md` of that directory for chronology) and C25 (second and third pass). Your "## outputs" section already brings the complete table; this manifest reproduces it in the directory and confirms the hashes
against the current tree.

**MEASURED** (`sha256sum`/`stat`, 01/09/2026 — match exactly with
`bench/bitrate-por-pista.md`).

| File | Size (B)) | SHA-256 | Command |
|---|---:|---|---|
| `sondar.py` | 2 826 | `c8158c35b1004385971b872f3c1e2de7ef70a30f9e266af24c527ceb12a4651a` | source |
| `resultado.json` | 69 905 | `682a76a6b3d27e7f4bd1005c095eae042f873fce64083f05aea4aabbe911d1ca` | `python bench/salidas-bitrate-pista/sondar.py` from Git Bash |
| `reintento_c25.py` | 5 038 | `0f5dbebc4584c6d59eee0557a29e265a10c00898a738c250b14ff3a84ee82e1a` | source; `--clasificar` don't pick up |
| `c25-segunda-pasada.json` | 19 703 | `f1ab471bf98688a2fbd9cc055ea79dc52778a4e12b003f1fdc3fb11e0bdcaa8e` | `python bench/salidas-bitrate-pista/reintento_c25.py` from Git Bash — remove the 15 ranks whose `err` contains `received no packets` with `-t 8` and outer timeout 20 s |
| `c25-clases.json` | 6 509 | `d5625aca72dfdabe746b78f09f04f832d4f9de59c55a1fc8a63dad85d7378fd4` | `python bench/salidas-bitrate-pista/reintento_c25.py --clasificar` — subsequent classification 15 previous outputs by `rc`; no running FFmpeg |

Regenerable binaries were not versioned; each cell retains order, `rc`, bytes and `stderr`.
