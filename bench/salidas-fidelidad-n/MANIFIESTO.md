# Manifesto — outputs from N3 (`bench/fidelidad-y-nucleo.md`)

**Generation:** 2026-08-28 · **Everything is TEXT**: there is no single version binary.
The means that manufacture each harness live in a disposable directory (`mkdtemp`) that is ready before and after and deleted whole by ending (R18, pitfall 21).
Every JSON's got a ride `censo_antes` and `censo_despues`.

## Before you reproduce anything

1. **The corpus comes as LFS pointers in a new worktree** (pitfall 34):

   ```
   git lfs checkout
   ls -l corpus/imagen/tipico.png     # 42 855 B, no 130
   ```

2. **The 53 gold standard outputs are not versioned** (§6 of `CLAUDE.md`). We have to regenerate them before regression, and the regenerator leaves them **outside** of the repository:

   ```
   python bench/salidas-firmas-cierre/_regenera53.py
   # -> %TEMP%\claude\...\scratchpad\REF53\{audio,datos,imagen,pdf,video}
   ```

## Inventory

| File | Description | Order exact | Cost |
|---|---|---|---|
| `a7_repro_n.py` · `.json` | **Verbatim copy** of `bench/salidas-ventana/a7_bitrate_bajo.py` (N16), changed only the output names 58: reproduce before applying. 90 cells. | `python bench/salidas-fidelidad-n/a7_repro_n.py` | ~190 s |
| `a7_corr_ancho.py` · `.json` | Same signal **outside** of the conditions of N16: 8 sources (3 new) × 14 destinations (opus, mp3, aac, **flac and wav**) × 2 classes + 5 brutal legitimate recodifications. **264 cells.** Also the RMS agreement `PCM` vs `astats`. | `python bench/salidas-fidelidad-n/a7_corr_ancho.py` | ~16 min |
| `a7_rejilla.py` · `.json` | Arithmetic about `a7_corr_ancho.json`: how many cells are already faulted today, if it is hollow, and the grid (relationship threshold) × ( relative channel floor). **He doesn't throw anything.** | `python bench/salidas-fidelidad-n/a7_rejilla.py` | <1 s |
| `a7_grafo.py` · `.json` | Same grid with metric **without numpy and without alignment** (of the three RMS), compared cell to cell N16. | `python bench/salidas-fidelidad-n/a7_grafo.py` | ~16 min |
| `a7_coste_grafo.py` · `.json` | Cost **isolated** (n=15, two witnesses with a stop: the two `astats` of A7, the graph, the pathway N16, and **the control that was missing** — the exact order with which N16 he measured his «364,0 ms». | `python bench/salidas-fidelidad-n/a7_coste_grafo.py` | ~4 min |
| `a7_ciego_opus.py` · `.json` | Implemented: 54 cells (2 sources × 9 rates × 3 codecs) with the verifier `HEAD` and with the tree, `cobertura['A7']` and verdict, before and after. | `python bench/salidas-fidelidad-n/a7_ciego_opus.py` | ~2 min |
| `sonda_destino_dir.py` · `.json` | N19/N20: probe of **mechanism**, without a single race. `errno` of each refusal, and if `recoger()` pisa. | `python bench/salidas-fidelidad-n/sonda_destino_dir.py` | ~1 s |
| `huella_impacto.py` · `.json` | ¿This work expires the component `contrato`? With positive build control (pitfall 60). | `python bench/salidas-fidelidad-n/huella_impacto.py` | <1 s |
| `regresion_53_n.py` · `regresion_{antes,despues}.json` | **Variant own** of the shared harness `bench/salidas-contrato-v/regresion_53.py` (CLAUDE.md §1). Unique change of background: `FILEX_REF53` locates the 53 regenerated without writing in `bench/salidas-referencia/`. | `FILEX_REF53=…/REF53 python bench/salidas-fidelidad-n/regresion_53_n.py [--antes\|--diff]` | ~50 s |
| `proto_graf.py` | Prototype that uncovered **`amix=…:weights=1 -1` no rest**: about two identical FLACs `RMS(dif)=2·RMS(x)`. | `python bench/salidas-fidelidad-n/proto_graf.py` | ~20 s |
| `proto_diag.py` | Prototype that uncovered **`channel_layouts` it's not decorative**: without him `amerge` gives `Error reinitializing filters!` in monkey, stereo and video. | `python bench/salidas-fidelidad-n/proto_diag.py` | ~30 s |
| `proto_mono.py` | The graph on what's in it **I really do** in the 53: monkey, video with audio and 44,1 → 48 kHz. | `python bench/salidas-fidelidad-n/proto_mono.py` | ~20 s |
| `dbg_opus.py` | The probe of a `.opus`: `bitrate_bps = None` on the track, and then the rate must be deducted. | `python bench/salidas-fidelidad-n/dbg_opus.py` | ~10 s |
| `logs/` | The screen output of the long harnesses. |  |  |

## What's NOT touched from here

`bench/salidas-referencia/referencia.json` it **reads**. No harness of this directory writes in `bench/salidas-referencia/`, in `bench/salidas-ventana/` nor in `bench/salidas-contrato-v/`.
