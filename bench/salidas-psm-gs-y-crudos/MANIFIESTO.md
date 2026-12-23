# MANIFIESTO — `bench/salidas-psm-gs-y-crudos/`

Outputs of `C24` (round 9, worker2): what `--psm` use the Tesseract embedded in Ghostscript, inferred by behavioral footprint. See `bench/psm-gs-y-crudos.md` §1.

**Order that reproduces the entire directory** (versioned script, `_huella_psm_gs.py`):

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-psm-gs-y-crudos/_huella_psm_gs.py
```

## Results files (versions, JSON/expensive text) — rule §6)

| File | What's in it |
|---|---|
| `control_a_estimating.json` | Control A: Yes `gs -sDEVICE=ocr` issues “Estimating resolution” (do not issue it—declares `-r` real, not a `pHYs` lying liar). |
| `curva_psm_gs.json` | Control B: the full curve `d2`/`d3` × 5 resolutions (75/100/150/200/300 dpi) × {`gs`, `psm 3`, `psm 6`, `psm 11`}, with `rc`, CER and counting of characters per cell (control C: the `rc` of each cell, not to confuse silence with “not to tear off”, pitfall 25). |
| `escaneado_d{2,3}_{75,100,150,200,300}ppp_psm{3,6,11}.txt` (30 files) | Raw output of Tesseract 5.5.0 standalone per cell of curve B — evidence of figures `curva_psm_gs.json`. |

The 5 Intermediate PNG (`escaneado_d{2,3}_{res}ppp.png`) that generated the script **they haven't changed**: are regenerable to the flight with the order above (`magick -density`, the same invocation used by the rest of this report) and they don't bring anything to it `.txt` don't say that.

## Notes

- There is no `sha256` by file: are texts of low bytes (0–2 067 B) and the full content is better than your hash `curva_psm_gs.json` is the source of truth of the figures quoted in `bench/psm-gs-y-crudos.md` §1 and corrections to the Convention `bench/invocacion-aristas.md` (pending 7) and `bench/psm-y-rasterizador.md` (§6.5 and §7).
