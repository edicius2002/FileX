# `bench/salidas-ventana/` — N12, the window between detection and `move`

All of this here is **text** and it is versioned. No binary: files that manufacture the harnesses (rasters, outputs `.webp`, third party files) live in a disposable `%TEMP%` that is wiped out at the end of each batch, and the harness
**list the disposable before and after** (R21).

Report: `bench/ventana-antes-del-move.md`.

## The three harnesses

| File | What it does |
|---|---|
| `tercero.py` | The process that **no** it's FileX: `abrir` (and it remains), `esperar` (it's plumed in the window warned by a sentry), `martillo` (hit fate without synchronizing with anyone). |
| `sonda_mecanismo.py` | Probe **performance** of the five pieces of movement: `shutil.move`, `os.replace`, the `errno` to cross volumes and `CreateFileW` with `FILE_SHARE_NONE`. No races: all states are built by hand. |
| `medir_ventana.py` | The window: duration (mode A), synchronized reproduction (mode B) and control without hook (mode C). |
| `coste_move.py` | What the deal costs, **measured isolated** (pitfall 36). |
| `a7_bitrate_bajo.py` | **N16**, only measurement: is there a signal that the channel lost below 48 kb/s? 90 cells, 5 sources × 9 rates × 2 classes. |
| `a7_coste_senal.py` | What would cost that signal, against what A7 today. |

## How it reproduces, exactly

From the root of the repository, with the already materialized LFS corpus (`git lfs checkout` — pitfall 34; `corpus/imagen/tipico.png` has to weigh
**42 855 B**, no 130):

```
python bench/salidas-ventana/sonda_mecanismo.py

python bench/salidas-ventana/medir_ventana.py --modo A --escenario E1 --n 12
FILEX_MOVE_SEGURO=0 python bench/salidas-ventana/medir_ventana.py --modo A --escenario E1 --n 15 --etiqueta antes
python bench/salidas-ventana/medir_ventana.py --modo A --escenario E1 --n 15 --etiqueta despues

FILEX_MOVE_SEGURO=0 python bench/salidas-ventana/medir_ventana.py --modo B --escenario E2 --n 12 --etiqueta antes
python bench/salidas-ventana/medir_ventana.py --modo B --escenario E2 --n 12 --etiqueta despues
FILEX_MOVE_SEGURO=0 python bench/salidas-ventana/medir_ventana.py --modo B --escenario E1 --n 12 --etiqueta antes
python bench/salidas-ventana/medir_ventana.py --modo B --escenario E1 --n 12 --etiqueta despues

FILEX_MOVE_SEGURO=0 python bench/salidas-ventana/medir_ventana.py --modo C --escenario E2 --n 40 --etiqueta antes
python bench/salidas-ventana/medir_ventana.py --modo C --escenario E2 --n 40 --etiqueta despues

python bench/salidas-ventana/coste_move.py          # FILEX_N=1500 por defecto

python bench/salidas-ventana/a7_bitrate_bajo.py     # N16 — necesita numpy y libopus
python bench/salidas-ventana/a7_coste_senal.py      # N16 — el coste, n=15
```

`FILEX_MOVE_SEGURO=0` returns the `shutil.move` prior to N12; is the only honest way to compare the before and after **inside the same batch**.

`coste_move.py` use this same directory as "the other volume" (it is in `D:` and `%TEMP%` in `C:`) and wipe her out `tmp-otro-volumen/` with the two routes on the same album, the rows 5 and 6 not issued.

## The outputs

| File | Contents |
|---|---|
| `sonda_mecanismo.json` · `logs/sonda_mecanismo.log` | M1–M5, determinists. |
| `ventana_A*.json` | Duration of the window. No third. |
| `ventana_B*.json` | Reproduction with sentinel. `la_ventana_se_abrio` per cell. |
| `ventana_C*.json` | Control without hook, n=40. |
| `coste_move.json` | 11 isolated rows, n=1 500 (400 cross volume). |
| `a7_bitrate_bajo.json` · `logs/a7_bitrate_bajo.log` | N16: the 90 cells, the gap per rate and the threshold plateau. |
| `a7_coste_senal.json` | N16: the cost of the signal compared with the A7, with positive alignment control. |

`a7_bitrate_bajo.py` manufactures its five sources from `corpus/audio/` (`habla_jfk.flac`, `habla_largo.flac`, `tipico.flac`) inside a disposable, and wipes it out when it finishes. **It doesn't version a byte of audio.**

**Two tandas are discarded and not here**, because the harness that produced them was wrong and we have to say it:

* the first pass of mode A measured `time.time_ns()`, that in this machine has a **15,625 ms** and published ~1 ms of median for a half millisecond window (it was the clock, not the code);
* the first two of the C mode were the hammer record in 5 000 openings and opening the destination in mode `append`, so `la_ventana_se_abrio` I was out `False` in cells where it had opened and the file grew to 76 MB.

The current files were produced with the harnesses as they are today.
