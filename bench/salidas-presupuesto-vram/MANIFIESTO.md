# MANIFIESTO — bench/salidas-presupuesto-vram/

Round 11, GPU lane: N31 (phase-to-phase instrumentation of RapidOCR) and N26 (code in `filex/sidecar.py`, without own outputs here).

## img/ — NO versiona (4,1 MB, regenerable)

The three stresters are the SAME Ghostscript recipe that you used `N27` (`bench/salidas-ocr-produccion/preparar_op.py`), reproduced independently and verified with the same published Mpx (2,221 / 4,352 / 8,882).

**Order reproducing them:**
```
GS="C:\Program Files\gs\gs10.07.0\bin\gswin64c.exe"
for ppp in 200 280 400; do
  "$GS" -q -dNOPAUSE -dBATCH -dSAFER -sDEVICE=pnggray -r$ppp -dFirstPage=1 -dLastPage=1 \
    -sOutputFile="bench/salidas-presupuesto-vram/img/escaneado_d4_r${ppp}.png" \
    corpus/pdf/escaneado_d4.pdf
done
```

| file | Mpx | sha256 |
|---|---:|---|
| `escaneado_d4_r200.png` | 2,221 | `99613281cc45f7a68f6d204a2bcd0df6af4c3884867eb73e76b445a65cf08a7e` |
| `escaneado_d4_r280.png` | 4,352 | `6b145e7b0426febdedc03c9b4684a1262f8c6f407b87a2b442e1b648ef49ea7f` |
| `escaneado_d4_r400.png` | 8,882 | `3d010eaba780bdf03d50796a018410d06f2af4cb2cb89acb330dd30b705275c0` |

## json/, scripts — YES versionan

- `n31_fases_child.py` — process son: one image, one real call to RapidOCR, VRAM probed in 8 phases engaging the actual classes of the package (technical framework that `bench/salidas-ppp-norm/sonda_detector.py`).
- `n31_fases.py` → `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-presupuesto-vram/n31_fases.py` — driver: take the GPU lock once for the whole batch (9 cumshot, ~1 min), the child throws in a FRESCO PROCESS by repetition (the assignor does not release memory: reuse the process between images would contaminate the attribution by phase) `json/n31_fases.json` (9 cumshot, n=3 by
  case × 3 cases).
- `json/n31_resumen.json` — medium and delta between phases per case, aggregate of `n31_fases.json`.

Report: `bench/presupuesto-vram.md`.
