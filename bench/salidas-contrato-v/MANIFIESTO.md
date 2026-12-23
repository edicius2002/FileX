# Manifesto — Agent V outputs (C19, C21, C27, C29)

**Generation:** 2026-08-28 · **Report:** `bench/contrato-familia-resvg.md`

**All there is here is TEXT and it is versioned**: 18 files, 192 KB. There is no binary byte.

What **no** are the disposable ones that produce these harnesses, which add **836 MB** and they get wiped out when they're finished (§6 of `CLAUDE.md`):

| Disposable | Weight | It produces it |
|---|---:|---|
| `%TEMP%\filex_v8` | 673 MB | `calibrar_v8.py` |
| `%TEMP%\filex_g6` | 148 MB | `medir_g6.py` |
| `%TEMP%\filex_a7_asim` | 8,9 MB | `calibrar_a7_asimetria.py` |
| `%TEMP%\filex_c19` | 3,6 MB | `fabricar_c19.py` |
| `%TEMP%\filex_a7_agresivo` | 2,8 MB | `calibrar_a7.py` |
| `%TEMP%\filex_a7_ciego` | 448 KB | `a7_margenes.py` |

Every harness the **ready before and after** (R21) and keep the two censuses in your JSON (`censo_antes` / `censo_despues`). None left an undeclared file.

## Pre-requisite

The 53 gold standard outputs have to be in
`bench/salidas-referencia/{audio,datos,imagen,pdf,video}`. They're not versioned;
`bench/salidas-referencia/MANIFIESTO.md` take the **39 exact orders** from a *worktree*, also: `git lfs checkout` (pitfall 34).

Engines: `ffmpeg` N-121159, ImageMagick 7.1.2-21 Q16-HDRI, Ghostscript 10.07, container `filex-convertx` on the move. **Without GPU.**

## How it reproduces, in order

```
python bench/salidas-contrato-v/fabricar_c19.py --antes   -> c19_antes.json
python bench/salidas-contrato-v/fabricar_c19.py           -> c19_despues.json
python bench/salidas-contrato-v/calibrar_a7.py            -> a7_calibracion.json
python bench/salidas-contrato-v/calibrar_a7_asimetria.py  -> a7_asimetria.json
python bench/salidas-contrato-v/a7_margenes.py            -> a7_margenes.json
python bench/salidas-contrato-v/calibrar_v8.py            -> v8_calibracion.json
python bench/salidas-contrato-v/medir_g6.py               -> g6.json
python bench/salidas-contrato-v/medir_familia.py          -> familia.json
python bench/salidas-contrato-v/regresion_53.py --antes   -> regresion_antes.json
python bench/salidas-contrato-v/regresion_53.py           -> regresion_despues.json
python bench/salidas-contrato-v/regresion_53.py --diff    (imprime; no escribe)
python -m pytest pruebas/test_contrato_v.py -q            (19 pruebas)
```

`a7_margenes.py` **reads** `a7_calibracion.json` and `a7_asimetria.json`, so they go before. `medir_familia.py` reads `g6.json` for its wide set.

`--antes` in `fabricar_c19.py` and in `regresion_53.py` load the verifier with
`git show HEAD:filex/verificador.py`: the "before" table is regenerated **after** a comparison that cannot be made again is not a comparison.

## Inventory

| File | Bytes | sha256 |
|---|---:|---|
| `a7_asimetria.json` | 13068 | `2dec3eec4b2459b8…` |
| `a7_calibracion.json` | 21784 | `5cf887c1d0736e66…` |
| `a7_margenes.json` | 2465 | `184a7bb0e55468af…` |
| `a7_margenes.py` | 4792 | `2e617d6345d122a0…` |
| `c19_antes.json` | 5037 | `655a24b29365152c…` |
| `c19_despues.json` | 6473 | `4ff6e68b7ae177b6…` |
| `calibrar_a7.py` | 8801 | `b5196dee09d45d65…` |
| `calibrar_a7_asimetria.py` | 6446 | `59c1fc7e7f5f25d2…` |
| `calibrar_v8.py` | 6972 | `49e318add2f0eb12…` |
| `fabricar_c19.py` | 6798 | `416446f9b7911152…` |
| `familia.json` | 11157 | `15e9e567e906553d…` |
| `g6.json` | 30877 | `0317de899d3b0237…` |
| `medir_familia.py` | 5101 | `8278dc280df208f1…` |
| `medir_g6.py` | 14029 | `0b826162e843fac1…` |
| `regresion_53.py` | 5863 | `1d0cc47cf6da5123…` |
| `regresion_antes.json` | 17167 | `744b74ceb073713f…` |
| `regresion_despues.json` | 17453 | `1b3552d6e23ec249…` |
| `v8_calibracion.json` | 8642 | `fa79306b2b4b934f…` |

The `sha256` of the `.json` **they're not stable between tandas** where it appears for a while (`a7_calibracion.json` wears the medians `astats`,
`regresion_*.json` take a ride `total_ms`). Verdicts and dB levels are deterministic and reproduce to the centess; that is what to compare.

## Notice about `medir_g6.py`

Uses `docker exec` on `filex-convertx`, that **it's got to be going**. Don't create any container **inside** (`timeout -k 5 60`), and census
`docker ps -a` —with `-a`, pitfall 37— is saved in `g6.json` before and after:
6 containers before, 6 after, **orphans**.
