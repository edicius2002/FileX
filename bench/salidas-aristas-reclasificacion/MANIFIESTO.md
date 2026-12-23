# `bench/salidas-aristas-reclasificacion/` — C49, worker9, round 19

Outputs of `bench/aristas-reclasificacion.md`: reclassification **445**
`no_materializable` of `bench/salidas-aristas/semi_entrada.json`.

**This directory does not write anything in `bench/salidas-aristas/`**, that is the measure output of another agent (`CLAUDE.md` §1: an output file by agent). Everything here is derived and read only about that.

---

## 1. How it reproduces, in order

```sh
# (0) the seven metadata listings -- instant, read only, without conversion
magick -list format                > crudo/im-format.txt
magick -list delegate              > crudo/im-delegate.txt
ffmpeg -hide_banner -protocols     > crudo/ff-protocols.txt
ffmpeg -hide_banner -devices       > crudo/ff-devices.txt
ffmpeg -hide_banner -demuxers      > crudo/ff-demuxers.txt
ffmpeg -hide_banner -muxers        > crudo/ff-muxers.txt
ffmpeg -hide_banner -formats       > crudo/ff-formats.txt

# (1) cross-section 445 against those listings      -> cruce.json
python bench/salidas-aristas-reclasificacion/reclasifica.py

# (2) detail of the cubes and control against censo.json
python bench/salidas-aristas-reclasificacion/buckets.py

# (3) why 73 tokens declaring muxer came out no_materializables
python bench/salidas-aristas-reclasificacion/gate.py

# (4) reconstruct the A graph (138 501) SIN run engines -> aristas_A.json
python bench/salidas-aristas-reclasificacion/rehace_aristas.py

# (5) sorting + counting 54,78 %       -> clasificacion.json, recuento.json
python bench/salidas-aristas-reclasificacion/recuento.py

# (6) how many edges hang from each class
python bench/salidas-aristas-reclasificacion/premio.py
```

The step **(4) is mandatory before (5) and the (6)**: the two read `aristas_A.json`.

---

## 2. What was erased when it was finished, and what regenerates it

| File | Bytes | Reproduction command |
|---|---:|---|
| `aristas_A.json` | 2 914 041 | `python bench/salidas-aristas-reclasificacion/rehace_aristas.py` |

It is the Cartesian product of declared assemblies, regenerable text in **~2 and without touching a single motor** (rule §6). Nothing else has been rotten.

> **Why it exists `rehace_aristas.py` instead of using `bench/salidas-aristas/aristas.json`:** that's rotten with your order (`_censo.py`) and that restraining order **~590 probes
> `ffmpeg -h demuxer=…/muxer=…`**, which is fair the machine expense that this round was forbidden. Graph A is a cartesian product of sets **declared**, so it's rebuilt from files (`ConvertX/src/converters/ffmpeg.ts`), from
> `crudo/im-format.txt` and from the sets that `censo.json` already public (`ghostscript.salidas_mapeadas`, `gotenberg_lo_ext`). Reproduces **138 501 exact**.

---

## 3. Inventory

| File | Bytes | `sha256` |
|---|---:|---|
| `_hashes.py` | 468 | `0e40eb60cbfc246c…` |
| `buckets.py` | 1496 | `094d28e9c8ded3d4…` |
| `clasificacion.json` | 81886 | `d5a3d32fc1ef9da1…` |
| `cruce.json` | 110834 | `ede39a14c042b029…` |
| `gate.py` | 1744 | `379cf380032b6537…` |
| `log-buckets.txt` | 1193 | `92577a2c61d89e89…` |
| `log-gate.txt` | 517 | `e87df22dbe7857b9…` |
| `log-premio.txt` | 1314 | `ed6036f37ef12b29…` |
| `log-reclasifica.txt` | 1962 | `8c1d3b85aeed5e62…` |
| `log-recuento.txt` | 1311 | `20af045fa90f0130…` |
| `log-rehace.txt` | 230 | `b0291c44628d7f2f…` |
| `premio.py` | 3003 | `319337f9408f6b6d…` |
| `reclasifica.py` | 5993 | `89c0e371a3464017…` |
| `recuento.json` | 702 | `36edda92a4812d06…` |
| `recuento.py` | 8814 | `25f20bdc2f5d5bcb…` |
| `rehace_aristas.py` | 4275 | `83172558ed9e65ca…` |
| `crudo/ff-demuxers.txt` | 15360 | `d7d709ffdf153168…` |
| `crudo/ff-devices.txt` | 299 | `8eca428ca3314c95…` |
| `crudo/ff-formats.txt` | 17672 | `fbdbc3f312f3fb91…` |
| `crudo/ff-muxers.txt` | 8057 | `d6fe29c3f60aff12…` |
| `crudo/ff-protocols.txt` | 705 | `6618f71b95e6f7f9…` |
| `crudo/im-delegate.txt` | 3086 | `e0e75af15089b102…` |
| `crudo/im-format.txt` | 18469 | `e0043b8d2ecdd390…` |

The rows emit them `python bench/salidas-aristas-reclasificacion/_hashes.py`, which runs by hand and sticks here. The hashes of this table are those of **before** of rot
`aristas_A.json`, that is no longer in the inventory.

---

## 4. Controls that have to go green

They're in logs and they're the condition to believe the rest:

| Control | Where | What it demands |
|---|---|---|
| ImageMagick's probe reproduces the census | `log-reclasifica.txt` | `246` formats, `difieren NINGUNA` |
| Positive probe control (pitfall 66) | `log-reclasifica.txt` | `png` ≠ `xc` in module, mode and description |
| Graph A reconstructed | `log-rehace.txt` | `138501`, `COINCIDE` |
| Aggregation reproduced (tramp 58) | `log-recuento.txt` | `138501 / 40252 / 22235 / 75874 / 140`, `COINCIDE` |

---

## 5. Machine consumed

Seven metadata listings (`magick -list ×2`, `ffmpeg -hide_banner ×5`), instant and read only, **once each**. No conversion, no container, no suite, no GPU, no file from the `corpus/` read. The rest is Python about JSON and text already on disk.
