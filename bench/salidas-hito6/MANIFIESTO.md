# MANIFIESTO — `bench/salidas-hito6/` (agent S6, milestone 6)

Report: `bench/hito6-sidecar.md`.

**What's she got to get out of here and what's left of her.** The **PNG of rasterized (7,2 MB)** are regenerable binaries and are deleted; exact order and its `sha256` they're down `.json` of results, `.log` and **all OCR and text transcript outputs** (`texto/`, 294 KB): are the traceability of each CER cell, and a report that deletes its text is not auditable (fila N17).

---

## 1. The rasters erased, and the order that reproduces them

Rasterizer: **Ghostscript 10.07** (`gswin64c.exe`). ImageMagick doesn't have its own PDF rasterer: it delegates to it (pitfall 8). **No** a.m `pHYs`:
the engines of this report are immune to it (trampas 29) and omission is deliberate.

```
python bench/salidas-hito6/preparar_h6.py bench/salidas-hito6/img
```

The script also leaves `img/indice.json` with the full order of each file.

| file | px | Mpx | bytes | `sha256` (16) | same `sha256` that G5? |
|---|---|---:|---:|---|---|
| `escaneado_d4_r100.png` | 647×858 | 0,555 | 373 589 | `68e8a434f394c461` | **yes** |
| `escaneado_d4_r150.png` | 970×1287 | 1,248 | 760 570 | `e199d9cc5f555253` | **yes** |
| `escaneado_d4_r200.png` | 1294×1716 | 2,221 | 1 179 035 | `99613281cc45f7a6` | **yes** |
| `escaneado_d4_r280.png` | 1812×2402 | 4,352 | 1 449 399 | `6b145e7b0426febd` | **yes** |
| `escaneado_d4_r400.png` | 2588×3432 | 8,882 | 1 592 617 | `3d010eaba780bdf0` | **yes** |
| `escaneado_d1_r150.png` | 970×1300 | 1,261 | 596 280 | `4e86f2ffdad3c4c2` | — (I didn't have it) |
| `escaneado_d2_r100.png` | 647×850 | 0,550 | 322 014 | `215b41e64b342645` | — |
| `patologico_escaneado_r200.png` | 1294×1792 | 2,319 | 1 181 954 | `190e9bad2c710d23` | — |

**The five comparable rows match the `sha256` with those of
`bench/salidas-ocr-produccion/img/indice.json`**: the VRAM part of this report runs on exactly the same pixels as that of G5 (§1.5).

The last three go to their **native dpi** (`ocr-ppp-nativos.md` §2): 200 the pathological, **150** `d1` —no 100— and 100 `d2`.

---

## 2. How each batch is reproduced

They all take the **GPU lock** with `filex/gpu.py` (protocol
`bench/lib/harness.sh`) and apply `GPU_GUARD` before each race. The engine interpreter is `D:/Work/research/FileX/.venv-ai/Scripts/python.exe` and go **within the plan**, not in the code.

```
# 0 · the rasters
python bench/salidas-hito6/preparar_h6.py bench/salidas-hito6/img

# 1 · plans
python bench/salidas-hito6/plan_gen.py

# 2 · the tandas (every one takes the lock once)
python bench/salidas-hito6/run_h6.py bench/salidas-hito6/plan_a.json   # A: el fallo 10/10
python bench/salidas-hito6/run_h6.py bench/salidas-hito6/plan_f.json   # F: el factorial PUBLICADO
python bench/salidas-hito6/run_h6.py bench/salidas-hito6/plan_g.json   # G: large-v3
python bench/salidas-hito6/run_h6.py bench/salidas-hito6/plan_h.json   # H: large-v3 + audio de 308 s

# 3 · tables
python bench/salidas-hito6/analisis_h6.py F
python bench/salidas-hito6/analisis_h6.py G

# 4 · the mechanism of the choresidency failure
.venv-ai/Scripts/python.exe bench/salidas-hito6/sonda_cudnn.py inventario
.venv-ai/Scripts/python.exe bench/salidas-hito6/sonda_cudnn.py orden_ocr     # rc=0
.venv-ai/Scripts/python.exe bench/salidas-hito6/sonda_cudnn.py orden_audio   # rc=0xC0000409

# 5 · the verification of the criterion
python bench/salidas-hito6/verificar_criterio.py     # V1, V3, V4, V5
python bench/salidas-hito6/orden_lote.py 5           # V2, n=5
python bench/salidas-hito6/precision_h6.py cuda      # V6

# 6 · the steel-car tests (without card)
python -m pytest pruebas/test_hito6.py -q
```

With `HF_HUB_OFFLINE=1` in the environment: the weights of `distil-large-v3` and
`large-v3` they're already in the local Hugging Face cache and **no need for a network**.

**Notice about the E-size** (`json/E_*.json`): is preserved and **not published**.
It broke by editing `filex/sidecar.py` with the batch running, and her cumshots `dos_procesos` measured two different versions of the code (report §8.1). The good batch is the **F**.

---

## 3. What's in it `texto/`

- `*__ocr.txt` — the RapidOCR output on the folio 8,882 Mpx in each factorial cumshot (483 characters, constant).
- `*__audio.txt` — transcript `habla_jfk.flac` (110 characters) or
  `habla_largo.flac` (3 052).
- `precision_*_cuda.txt` — the three outputs of the precision clause, which give **distance of edition 0** against the reference 79 characters
  `bench/scripts/ocr_eval.py` with the metric **`acentos`**.

---

## 4. Snarling these tandas

RTX 3060 12 288 MiB · desktop base **1 582-1 709 MiB** during the tandas (not the 3 292-3 448 documented: the cost figures of their own are `delta` on the basis of the process itself, and the absolute budget is calculated separately with the documented basis) · `.venv-ai` with `torch 2.6.0+cu124`, `onnxruntime-gpu 1.22.0`,
`ctranslate2` and `rapidocr`, **without installing anything** · CER metric **`acentos`** · device **`cuda`** · entrance **`ruta`**.
