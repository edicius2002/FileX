# Windows startup with the bundled verifier fingerprint

## Measured on I1

Two interleaved rounds compared the source checkout at `194727f` against a
copy with only [huella.py](../../filex/huella.py) and the new
[measured constants](../../filex/_contrato_medido.py) changed. Windows x64
ran CPython 3.11.18, ImageMagick 7.1.2-38 and Ghostscript 10.08.0. The
200 × 200 PNG and expected WebP bytes were the [same I1 input and
reference](imagen_windows.py). Each arm launched a fresh Python process
per conversion. Both caches started empty in separate directories.
No conversion ran on the GPU.

| Round | Median ms before / after | Reduction | p95 ms before / after | Median engine ms before / after |
|---|---:|---:|---:|---:|
| 1 | 1,939.145 / 1,336.541 | 31.1% | 2,153.051 / 1,385.648 | 91.40 / 88.75 |
| 2 | 1,913.405 / 1,295.309 | 32.3% | 1,947.557 / 1,357.439 | 86.90 / 91.75 |

The [44 records](inicio_cache.csv) include one initial pair per round
before ten measured pairs. Order alternated within each round and the
starting arm changed between rounds. Every measured pair favored the
trial. Nearest-rank p95 with ten observations equals the maximum.
The 44 results passed all six checks on the direct ImageMagick route and
had identical bytes. Decoding the common WebP with ImageMagick confirmed
all 40,000 alpha values matched the input. The host was shared. Timings
are local observations and include process startup, orphan cleanup and
output verification. They exclude the independent hash and alpha checks.
No gain in an already running service is claimed.

## Reuse conditions

The verifier's AST fingerprint is `c44facb9f69844ff` for the tested
interpreter and sources. Only CPython 3.11.18 can use this entry. FileX
compares SHA-256 of each UTF-8 source with universal newlines for
`verificador.py`, `libros.py` and the fingerprint algorithm in `huella.py`.
A changed digest, missing source or different interpreter takes the
normal AST path. The entry is part of the package. No user-writable
cache of computed fingerprints is loaded. This optimization only applies
when discovery requests the contract fingerprint. Engine, invocation,
output, profile and coverage validation remain in place.

[Regression tests](../../pruebas/test_contrato_medido.py) compare the
shortcut to a fresh AST result and cover equal-length edits, missing
inputs and an interpreter patch change. On Windows 67 tests passed
under 3.11.18, plus the two focused tests under 3.13. The source digest
test deliberately permits future edits to return to the normal parser.
After an intentional verifier change, recalculate the reference only
after a fresh AST check on the intended interpreter.

## Reproduction

Use two separate directories containing the base and trial `filex` trees
as described above and a new CSV filename. Keep the Windows engine
setup from [the original comparison](MANIFIESTO.md) and run
[the timing script](inicio_cache.py) from the checkout.

```powershell
$env:MAGICK_OCL_DEVICE = "OFF"
$env:CUDA_VISIBLE_DEVICES = "-1"
$env:PYTHONHASHSEED = "0"
$env:PYTHONDONTWRITEBYTECODE = "1"
python -B -X utf8 bench/comparativa-2026/inicio_cache.py base trial startup.csv
python -B -X utf8 -m unittest pruebas.test_contrato_medido pruebas.test_sondeo pruebas.test_perfiles pruebas.test_renovar_sondeos
```
