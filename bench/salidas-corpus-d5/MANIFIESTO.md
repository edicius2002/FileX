# MANIFIESTO — `bench/salidas-corpus-d5/` (agent G3, 22 August 2026)

Report: **`bench/corpus-d5.md`**. Complete tables: **`tablas.md`**.
Corpus produced: **`corpus/pdf/MANIFIESTO-d5.md`**.

**GPU: not used, lock not taken.** It's all CPU (`magick`, `gswin64c`, `tesseract`).

---

## 1. What's been erased and why

**157,3 MB of deleted intermediates at end**, according to `CLAUDE.md` §6:

| directory | containing | MB |
|---|---|---:|
| `tmp/` | the two master pages to 600 dpi, reverse for transparency, intermediate PNGs of each recipe (base, vignette, lamp, lighting, pre, curved, binding), JPEG and screened PDFs | 104,4 |
| `img/` | all the PNG rasterizations of the nine tandas (ImageMagick and Ghostscript, 60 to 300 dpi) | 52,9 |

**Everything regenerates** with orders of §3. What is preserved is text: the `.py`, the
`.json`, the 220 verbatim outputs of OCR and records.

## 2. The files that are preserved

| file | `sha256` | bytes |
|---|---|---:|
| `d4_texto.py` | `fa4b8d5d74980b29f0e640911c42ea07e59ca3910f364bd599407cb79c3cf011` | 2 837 |
| `ocr_eval_d4.py` | `350354b261aef60b018b196204648c4c27effc0683f93a4fbcb5f2d551a30d82` | 6 418 |
| `d5_texto.py` | `ff03627aa6053ec55801533f6e12ad7b7987862a40fe2dc2f374a0af8613b176` | 4 102 |
| `gen_corpus_d5.py` | `c7cf8e175fdbfdd888dda32a9dc0a41c0c8e76dbb382ec973f6d92bfdb70ceda` | 18 943 |
| `tess_lote_d5.py` | `ee05d8ba3b8bfda8807a3a622476f3602dbbff2a82caa54c508d8dc9c15ddd76` | 7 325 |
| `sonda_densidad.py` | `c4a037826f664bc98bfb28a114f46a988917cca0b2f268747d49ed867f2b5159` | 4 567 |
| `sonda_degradacion.py` | `2ff699cc3aa3d9c56a441fc3646d10469a53cdff991381810faee0d54c9ab20b` | 4 963 |
| `manifiesto_d5.py` | `8919d50ebb7185bb296cb7ee0464bd2f77f2258214b4d099589a2c22ca0f8881` | 3 817 |
| `tablas_d5.py` | `5a8c49c431eb71137a0b863a7ace5d202448ab9352a6158ccd67d61055320d93` | 14 762 |

**`d4_texto.py` and `ocr_eval_d4.py` are copies BYTE A BYTE** of
`bench/salidas-corpus-d4/`. Both `sha256` match the originals:
verified. **The originals have not been modified.**

## 3. The exact orders that reproduce everything

From `D:\Work\research\FileX\bench\salidas-corpus-d5`, with
`..\..\.venv-ai\Scripts\python.exe`:

```
:: 1 · el corpus (12 PDF a corpus/pdf/ + el control d5_limpio a tmp/)
python gen_corpus_d5.py --corpus d5_limpio escaneado_d5 escaneado_d5a escaneado_d5b ^
    escaneado_d5c patologico_d5a patologico_d5b patologico_d5 patologico_d5e ^
    realista_d5a realista_d5b realista_d5 realista_d5e

:: 2 · las ablaciones y los barridos (no van al corpus, se quedan en tmp/)
python gen_corpus_d5.py abl_p5b_imp02 abl_p5b_ilum abl_p5b_blur06 abl_p5b_jq60 ^
    abl_p5b_niv12 abl_p5b_rui10 abl_p5b_sinray abl_r5_sinonda
python gen_corpus_d5.py cand_p5_v78 cand_p5_v74 cand_p5_v70 cand_p5_v66 ^
    cand_p5_v62 cand_p5_v56 cand_p5_v50
python gen_corpus_d5.py cand_p5_i045 cand_p5_i080 cand_p5_i120 cand_p5_i180 ^
    cand_p5_i250 cand_p5_i350

:: 3 · las nueve tandas de OCR (variables de entorno RASTER, PSM, LANGS)
set RASTER=magick& set PSM=3,11& set LANGS=spa& python tess_lote_d5.py cribado <12 docs>
set PSM=3,11& python tess_lote_d5.py ablacion abl_p5b_*
set PSM=3,11& python tess_lote_d5.py barrido_ilum cand_p5_v*
set PSM=3,11& python tess_lote_d5.py barrido_polvo cand_p5_i*
set PSM=3,6,11& set LANGS=spa,eng& python tess_lote_d5.py v1_canonica <15 docs>
set RASTER=gs& set PSM=3,11& set LANGS=spa& python tess_lote_d5.py v2_gs <13 docs>
set RASTER=magick& python tess_lote_d5.py v3_ppp escaneado_d5b:60 escaneado_d5b:75 ...
set PSM=3,11& python tess_lote_d5.py control_onda abl_r5_sinonda

:: 4 · las dos sondas
python sonda_densidad.py
python sonda_degradacion.py

:: 5 · manifiestos y tablas
python manifiesto_d5.py
python tablas_d5.py
```

`tess_lote_d5.py` accepts `doc` or `doc:ppp` (`nativo` is the default value).
**Rasterized is erased with `img/`, so we have to remake the step 1 before any OCR batch.**

## 4. The `.json` (13 files, 266 cells of OCR)

| file | cells | what it measures |
|---|---:|---|
| `candidatas_d5.json` | 13 | parameters, pixels, `sha256` of `.jpg` and `.pdf` of each generated variant |
| `manifiesto_d5.json` | 12 | native dpi reads from PDF, `sha256`, bytes |
| `tess_cribado.json` | 28 | first screening of the 12 candidates + `d4` and `d4c` reference |
| `tess_ablacion.json` | 14 | the five pathologies of scanner, one shut down every time (§3.1) |
| `tess_barrido_ilum.json` | 14 | the 7 lighting sweep points — the switch (§3.2) |
| `tess_barrido_polvo.json` | 12 | the 6 dust sweep points — the good staircase (§3.3) |
| `tess_escalera.json` | 16 | the discarded middle staircase, with its three reproduction controls |
| `tess_v1_canonica.json` | **90** | validation: 15 docs × 3 `--psm` × 2 languages (§6.1, §6.2) |
| `tess_v2_gs.json` | 26 | the 12 of the corpus + `d4` rasterized with Ghostscript |
| `tess_v3_ppp.json` | **64** | dpi sweep over B15 — the measurement of the floor (§2.2) |
| `tess_control_onda.json` | 2 | the curvature control `onda = 0` |
| `sonda_densidad.json` | 16 | A/B of `pHYs`: PNG itself with and without declared density (§4) |
| `sonda_degradacion.json` | 9 | shadow, curvature and transparency measurements on the pixel (§5) |

`texto/` keep them **220** verbatim outputs of Tesseract, with the name
`<doc>__<raster>__ppp<N>__psm<M>__<lang>.txt`.

## 5. Warnings for those who reuse this

1. **Use `ocr_eval_d4.py` with `rid="d4"`.** `bench/scripts/ocr_eval.py` he's blind to the tilds and about these 610 characters (35 accentuated) measures less.
2. **Declare what rastered and if the raster bore the written density.** It's not the same thing: about `escaneado_d4` with `psm 3` are **33,22 points** difference with the
   **pixels themselves** (`bench/corpus-d5.md` §4).
3. **Declare the `--psm`.** On `patologico_d5` move 24,16 points and over
   `realista_d5e` 38,76.
4. **The PNG Master and PDF are NOT reproduced bit by bit; the JPEG intermediate YES.** Verified with five files regenerated in different tandas.
5. **`bench/salidas-referencia/referencia.json` it's not open**, and
   `bench/scripts/mcp_probe_bin.py` nor `bench/salidas-mcp/mcp_probe.py` neither either.
