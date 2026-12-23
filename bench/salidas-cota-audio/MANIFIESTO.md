# MANIFIESTO — `bench/salidas-cota-audio/`

**No report of the `bench/` cita this directory** (`grep -rl "salidas-cota-audio" bench/*.md` it doesn't give results). It's an attempt N28 **abandoned and mistaken**, of the same batch
`bench/patron-multifichero.md` (commit `8765303`, "WIP N28/C22"): a first approach to calculating bitrate scores by (code, build) that was downloaded in favor of the simplest approach that did come to report (`bench/patron-multifichero.md` §N28, then in turn refuted and withdrawn by `bench/bitrate-por-pista.md`, commit `d2bcb7b`). He declares himself here instead of in
`ci/evidencia-irreproducible.txt` because **it's not forensic evidence of third parties**: is a proper experiment of FileX, incomplete, and it is regenerable (see below)).

| File | Size (B)) | SHA-256 | Command |
|---|---:|---|---|
| `medir.py` | 5 929 | `ce1e442e9165067d2217245db26a23cea9b061865c5bb525d26134ed0194a406` | Hand-written source, commit `8765303`. |
| `ejecucion.log` | 787 | `869986b2d9f96c9623d88c74b4e0995167b6049752ef222576f4e2e7e01a7702` | `python3 bench/salidas-cota-audio/medir.py` (stderr captured). |
| `matriz_parcial.json` | 143 859 | `088a38939414f90d6bcd57be6a4ad0b63c0a048cf73ba6edd08829365c499af3` | Partial output of the same order: the script writes this file **before** of failure. |

**MEASURED on 01/09/2026 (worker2, three independent attempts):** she's gone
`python3 bench/salidas-cota-audio/medir.py` 3 times (with timeout 180 and 60 s).
The three reproduce the exact same error, in the same place:

```
ValueError: max() iterable argument is empty
```

in `tabla()` (`medir.py:54`). **Correction on an earlier draft of this same manifest:** `matriz_parcial.json` **The output differs at the byte level** between executions — verified with `sha256sum` before/after each refurbishment, the hash always changes (e.g.. `088a3893…` → `7daf429c…`) because the file includes a field `ms` (time of each invocation of `ffmpeg`) which is not deterministic, which is YES is deterministic and it was verified
in the three pasts: 96 rows, same ranking by `rc` (0/48 `libopus` with
`bytes>0`, 48/48 `aac` with `bytes>0`) and the same `ValueError` in the same line. After each refurbishment the file was restored to its commiteada version with
`git checkout -- bench/salidas-cota-audio/matriz_parcial.json`.

**Root cause (read in the code, not guessed)):** `tabla()` calculate, for each codec in
`("aac","libopus")`, `rs=[x["factor_max"] for x in filas if x["codec"]==codec and x.get("factor_max")]` and then `max(rs)`. For `libopus` all rows of the matrix end without `factor_max` (the audio codec Opus inside container `.webm` with video
`libx264` systematically fails in the combination used by `matriz()`, leaving
`rs = []` for that codec, so `max([])` the bug is of construction, not of environment or of resources.

**PENDING, explicitly declared:** not corrected `medir.py` in this batch — it is not the scope of C41, that is to document, not rewrite other Arneses—and the approach that this script pursued (cotas por codec/build) was discarded by the project itself in favor of the simplest criterion of `bitrate-por-pista.md`. This directory is preserved as a path explored and abandoned, as requested by CLAUDE.md ("report failures as failures").
