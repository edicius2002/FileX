# MANIFIESTO — `bench/salidas-pcd-y-memoria/`

Round 6, `C31(a)`. Raw data `bench/pcd-y-memoria.md` §3: the peak of RAM of
`filex.verificador._datos` on CSV, before and after the arrangement that ceases to materialize
`csv_filas`. All text, without versioned corpus §6.

## Files

| File | Bytes | SHA-256 |
|---|---:|---|
| `_datos_ram_r6.py` | 3322 | `644e5696c9438e2e1bf863f913a2b49408f382b7b302da3a0cd8e6c3ceb0e5d7` |
| `datos_ram.json` | 1127 | `4f630036a212d95c65a5eafe16bf938233690469904733fde77ae6cd3ca6ce02` |

`_datos_ram_r6.py` is a **copy** of `bench/salidas-hito3/_datos_ram.py` (K2, milestone 3),
**not touched** — the project rule is "a file output by agent" and that arné is from another directory. Copyed as, without editing a line: same method (`tracemalloc`, CSV synthetic determinist `--mb` nominal megabytes, two branches — normal and "long field", the one of ImageMagick's TXT that shoots `csv.Error`).

Correct order that reproduces `datos_ram.json` (with `filex/verificador.py` of this branch,
**after** of the settlement `C31(a)`):

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-pcd-y-memoria/_datos_ram_r6.py --mb 1 8 32
```

## Outcome — MEASURE 03/09/2026, this machine (`C:`, no `D:` — absolute figures not
comparable to those of `bench/salidas-hito3/datos_ram.json`, that were measured in `D:`)

| Nominal MB | Case | Pico (B)) | Ratio over file | ms |
|---:|---|---:|---:|---:|
| 1 | csv_normal | 6 508 652 | ×6,21 | 1 963,5 |
| 1 | campo_largo | 7 865 587 | ×7,50 | 104,0 |
| 8 | csv_normal | 51 795 747 | ×6,17 | 14 946,1 |
| 8 | campo_largo | 59 245 811 | ×7,06 | 776,0 |
| 32 | csv_normal | 207 280 691 | ×6,18 | 59 193,3 |
| 32 | campo_largo | 235 406 579 | ×7,02 | 3 307,5 |

Compared with the list `bench/hito3-mudanza.md` §6.1 (measured on `D:`, without the settlement): **×21,36 / ×21,33 / ×21,34** in the normal branch, **×7,50 / ×7,06 / ×7,02** in the degraded — the degraded branch **it doesn't change** (never materialized `csv_filas`, was `csv.Error` before building anything), and it is just the control that the improvement comes from where it is said. The RAM ratio is deterministic between cumshots (`tracemalloc` account bytes assigned, not time): repeated 8 MB
returned ×6,18 twice (`ms`) is indicative, n=1, without the two witnesses of noise
`CLAUDE.md` §3 — not published as a performance figure, only of order of magnitude.
