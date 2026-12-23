# MANIFIESTO — `bench/salidas-c46-guardas/`

worker9, CPU/Docker lane. Raw data `bench/cierre-watcher-y-acuerdo.md` §1 (`C46`):
remediation of the agreement `spa`/`eng` (`bench/acuerdo-y-cruce.md` §2) with the two guards that the original report left unfinished §6 of `CLAUDE.md`: name, size, sha256, exact order.

PNG Rasters (11 MB, regenerable, deterministic) have been erased after measurement; its order remains in `_c46_guardas.py::rasterizar()`. The `.txt` Tesseract output **yes, they do**: cheap text (CLAUDE.md §6) and allow to reread the exact error (reordering in `d2`, hallucination in `d4`) without releasing Docker.

Complete order (Docker up, image `filex-c13:latest` already present,
`magick.exe` of ImageMagick 7.1.2-21 in the PATH system):

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-c46-guardas/_c46_guardas.py
```

## Files

| File | Bytes | SHA-256 (first/last 8) |
|---|---:|---|
| `_c46_guardas.py` | 10179 | `4dd5536f…d027` |
| `acuerdo_c46.json` | 3066 | `3e2ae8c6…4ef5` |
| `patologico_escaneado_200ppp_spa.txt` / `_eng.txt` | 83 / 83 | `b7c05f48…6cf9` (identical to each other, and identical byte to byte to those of `bench/salidas-acuerdo-y-cruce/` — Tesseract 5.5.0 standalone is determinist about the same raster) |
| `escaneado_d1_150ppp_spa.txt` / `_eng.txt` | 84 / 84 | `f5593ee4…9139` (identical with each other and with the round 7) |
| `escaneado_d2_100ppp_spa.txt` | 90 | `515748f3…d560` |
| `escaneado_d2_100ppp_eng.txt` | 88 | `7b042398…6a25` |
| `escaneado_d3_100ppp_spa.txt` / `_eng.txt` | 0 / 0 | `e3b0c442…8558` (sha of the void — silence, guard 1 he catches it now) |
| `escaneado_d4a_200ppp_spa.txt` | 615 | `26503416…d91` |
| `escaneado_d4a_200ppp_eng.txt` | 621 | `95f5ff17…ec6` |
| `escaneado_d4c_200ppp_spa.txt` | 611 | `92de9e84…0a2` |
| `escaneado_d4c_200ppp_eng.txt` | 615 | `b083d56c…91` |
| `escaneado_d4_200ppp_spa.txt` | 358 | `605778d4…18b` |
| `escaneado_d4_200ppp_eng.txt` | 347 | `e7fb155d…5c5` |
| `escaneado_d4e_200ppp_spa.txt` / `_eng.txt` | 0 / 0 | `e3b0c442…8558` (empty again — save 1) |

Rasters (bottled, reproduced like this, same native ppps as the round 7): `magick -density
<ppp> corpus/pdf/<doc>.pdf[0] -units PixelsPerInch -flatten <doc>_<ppp>ppp.png`.

**Determinism verification, propina**: the `sha256` of the five outputs that overlap with `bench/salidas-acuerdo-y-cruce/` (round 7) are **identical byte to byte**, in a different machine execution and with Docker newly booted — confirms Tesseract 5.5.0 standalone inside `filex-c13` is deterministic about the same ray, as the original method was assumed.
