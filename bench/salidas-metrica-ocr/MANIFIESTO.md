# MANIFIESTO — `bench/salidas-metrica-ocr/` (agent A7, report `bench/metrica-ocr.md`)

All of this here is **text and arithmetic text**. The GPU was not used, the GPU lock was not taken and no external motor was invoked: the inputs are the
**2 917 OCR outputs that were already on disk** in `bench/salidas-*/texto/`.
That's why there's no census of orphan files to declare (R21): `git status` when finishing only shows `bench/scripts/ocr_eval.py` modified and this new directory.

## How it reproduces, in order

```bash
cd bench/salidas-metrica-ocr
python 01_inventario.py          # ~3 s   -> inventario.json
python 02_recalculo.py           # ~40 s  -> recalculo.json
python 03_control_publicado.py   # ~2 s   -> control_publicado.json
python 04_impacto.py             # ~5 s   -> impacto.json
python 05_conclusiones.py        # ~30 s  -> conclusiones_d4ac.json, conclusiones_tildes.json
python 06_mecanismo.py           # ~10 s  -> mecanismo.json
python 07_factorial.py           # ~60 s  -> factorial.json
python 08_regresion.py           # ~90 s  -> regresion.json
```

`02`, `07` and `08` they use `rapidfuzz` 3.14.5 (already installed). `02_recalculo.py` take a **positive control** that proves that `rapidfuzz.Levenshtein` matched the `lev` in Pure Python of the three evaluators; otherwise, abort.

## Files

| file | description |
|---|---|
| `01_inventario.py` … `08_regresion.py` | the eight steps, in order |
| `ocr_eval_ciego.py` | **copy byte a byte `bench/scripts/ocr_eval.py` BEFORE I KEEP IT** (`sha256 fc641c63874a70f0…`). It is the witness of regression: without him it cannot be shown that the blind path continues to give the same |
| `ocr_eval_d4.py`, `d4_texto.py` | copies byte a byte `bench/salidas-corpus-d4/` (`9cf596be08db5477…`, `77bc1223b891d02d…`). They matter, they don't change |
| `ocr_eval_tildes.py` | copy byte a byte `bench/salidas-verificador-gs/` (`dec03caa2fac55f6…`) |
| `recalculo.json` | **the evidence**: the 2 917 cells with their CER under the three metrics |
| `impacto.json`, `conclusiones_*.json`, `control_publicado.json`, `mecanismo.json`, `regresion.json` | the summaries of each step |

## What is NOT versionable (regenerable, and weighs)

| file | size | reproduction command |
|---|---:|---|
| `inventario.json` | 854 KB | `python 01_inventario.py` |
| `factorial.json` | 760 KB | `python 07_factorial.py` |
| `__pycache__/` | — | regenerates only |

`inventario.json` is **input** of `02`, `07` and `08`: we have to generate it before.

## `sha256` of what it does

```
2a4131660f702cc3…  bench/scripts/ocr_eval.py        (MODIFICADO por A7)
fc641c63874a70f0…  ocr_eval_ciego.py                (el original, testigo)
9cf596be08db5477…  ocr_eval_d4.py
dec03caa2fac55f6…  ocr_eval_tildes.py
77bc1223b891d02d…  d4_texto.py
16168e27c04b26b5…  recalculo.json
```

## None of this has been touched

`bench/scripts/mcp_probe_bin.py`, `bench/salidas-mcp/mcp_probe.py`,
`bench/lib/harness.sh`, `bench/salidas-referencia/referencia.json`,
`bench/scripts/ocr_motor.py`, no file `filex/`, no report
`bench/` I don't know `bench/metrica-ocr.md`, and none of the copies
`ocr_eval_d4.py` / `ocr_eval_tildes.py` / `ocr_eval_p2.py` / `ocr_eval_km.py` /
`ocr_eval_pn.py` / `ocr_eval_psm.py` / `ocr_eval_pm.py` in its origin directories. The only modified shared file is `bench/scripts/ocr_eval.py`, that **it's the order**.
