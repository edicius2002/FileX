# MANIFIESTO — `bench/salidas-fidelidad/`

Report: **`bench/fidelidad-caminos.md`**. The report itself (§7) already states that the directory was rotten once (the files of the `entradas/` and
`salidas/` of more than 1 MB and more 150 KB, with its full measures in
`clasificado.json`); in the current tree the pruning has advanced more: **the subfolders `entradas/` and `salidas/` which describes the report no longer exist at all**, only five instruments remain (`.py`) and the four `.json` with the aggregate results. None of this is a new finding — it is the rule §6 of `CLAUDE.md` applied in depth: the intermediate binaries/documents regenerate by running the pipeline, they do not version.

**MEASURED on 01/09/2026** (reading the five source scripts to extract the real order, not a supposition): `_caminos.py` and `_entradas.py` fixed
`RAIZ = r"D:\Work\research\FileX"` and write with Windows routes — the pipeline demands **Python native Windows**, no WSL2/Git Bash with POSIX routes—and `_caminos.py` invokes Gotenberg in `http://localhost:3200`, so it requires the container **Gotenberg up**.

## Instruments (source, not regenerated)

| File | Size | SHA-256 |
|---|---:|---|
| `_grafo.py` | 9 678 B | `63800537537c72d20c451d16387ae21c5c885fa3126f8b0d960f394c1456561d` |
| `_entradas.py` | 11 361 B | `a774d48fc6e642c9d7f48e095f2e7fb5ab34f1e20c2c3071341d85e8cff348cc` |
| `_sonda.py` | 7 902 B | `5e0c299b7e09a904eb32622068462ba8dd52579c9da2a97716b172af02ba91e7` |
| `_caminos.py` | 16 327 B | `84a4bf756721f7f1dd21d31cfc4f73870d5e17dce64e7e81c53ae724363091a5` |
| `_clasifica.py` | 13 783 B | `e90c88b781683fd65614d87fd23abd38be8510a4f47c58b0b9833f22b50b50da` |

## Outputs and the order reproduced them, in order of dependence

| File | Size | SHA-256 | Command |
|---|---:|---|---|
| `grafo-resumen.json` | 2 894 B | `3fb8665883344345a78bf13a7a694144eb2b0a3d5f4508b774914021958bcebb` | `python bench/salidas-fidelidad/_grafo.py` (Native Windows). Lee `repos/orchestrators/{ConvertX,SnapOtter,gotenberg}` (reference clones, `.gitignore`, see `CLAUDE.md` §1) |
| `grafo-popular.json` | 154 B | `3ad037e64add849a7202bbce8471be9d4cacb7d2ee27c35bc20fe2338c226491` | **Not mechanically reconstructed — declared as such.** Three of their six keys (`pop_1salto`, `pop_23salto`, `pop_inalcanzable`) match the same keys `grafo-resumen.json`; the other three (`pop_total`, `pop_1salto_plausible`, `pop_23salto_plausible`) **do not exist in any output `_grafo.py`** — checked by reading the file: there is only one `json.dump` in the entire script and does not write those keys. It is a manual extract/derivate on the variable `pop_pares` that `_grafo.py` prints per screen (line 195) and it doesn't re-version. **PENDING:** hand-rebuild the "plausible" filter that produced these three numbers, or accept that it was lost |
| `_entradas.py` → `entradas/` (9 documents, already rotten) | — | — | `python bench/salidas-fidelidad/_entradas.py`. No external units (`zipfile`+XML by hand); determinist |
| `resultados.json` | 108 212 B | `b79bd014b44fe55bb9ee8c01582f4dd194475152c6f8b6c6740ee79c698165b9` | `python bench/salidas-fidelidad/_caminos.py` (Native Windows, after the previous step; regenerates also `salidas/`, today rotten). It requires Gotenberg in `localhost:3200`, ImageMagick, Ghostscript and FFmpeg — the same engines as `filex/motores.py` |
| `clasificado.json` | 127 410 B | `709f25feb2d0f3c0862e1164e5edcf878f269bf80e983d5665261ee75abc4cd7` | `python bench/salidas-fidelidad/_clasifica.py`, after the previous step (read `resultados.json` and files of `salidas/` to classify each path) |

## Exception of reproducibility, declared

- **It is not reproducible to byte outside the Windows machine of the project**:
  `RAIZ` it's wired to `D:\Work\research\FileX` in `_grafo.py`, `_entradas.py` and `_caminos.py`, and the latter also depends on which containers/motors are installed there at the time of running (known as: build and environment are part of the edge, pitfall 32/58 of `CLAUDE.md`).
- This agent (worker2, WSL2) **he could only verify** the nine remaining files on the tree (hashes, sizes, reading the scripts to extract the real order) — could not re-execute the pipeline because it requires native Windows, live Gotenberg and clones of `repos/`.
- `grafo-popular.json` remains **declared unreconstructable with the information available today**, not like a silent vacuum.
