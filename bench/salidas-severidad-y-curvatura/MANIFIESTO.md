# MANIFIESTO — bench/salidas-severity-and-curvature/

Round 10, GPU lane: `B7` (severe degradation heuristics) and `B20` (residue of
`B12`, saturation of the curvature probe 12: proxy of boxes for RapidOCR (`b7_cajas_rapidocr.py`), the rest of the B7.

## img/ and tmp/ — NOT version (7,6 MB, regenerable)

| file | bytes | sha256 |
|---|---:|---|
| `img/magick_ppp200__abl_r5_sinonda.png` | see `json/b20_psm_sweep.json` | `c0ff7655f8422c0763e118927c610043d79aaa921180f50a196bd5195ef9369e` |
| `img/magick_ppp200__realista_d5.png` | see `json/b20_psm_sweep.json` | `9dacff2a24fdb0ef737af5a57dd7b32e02972d0ac37facd66efd61a042359132` |
| `tmp/abl_r5_sinonda.jpg` | 82085 | `64b3a7929bb3c4f12a8bc3a3f87e94a08ca774db11de227048e7bf8b9c062015` (identical to the original `corpus-d5.md`) |

**Order reproducing them:**
```
python bench/salidas-severidad-y-curvatura/repro_abl_r5_sinonda.py
D:\Work\research\FileX\.venv-ai\Scripts\python.exe bench/salidas-severidad-y-curvatura/b20_psm_sweep.py
```

`repro_abl_r5_sinonda.py` reconstructed `abl_r5_sinonda` (the control of the curvature probe, wave=0) **importing** `bench/salidas-corpus-d5/gen_corpus_d5.py` without touching it, with the route globals redirected to this worktree. The intermediate JPEG is
**bit identical** to the original (`sha256` the PDF is not, because `magick` print `/CreationDate` (pitfall 22, already documented) — the fidelity criterion is the JPEG, which is the one that really rasters for OCR.

## json/, text/, scripts — YES, version

- `repro_abl_r5_sinonda.py` — see.
- `b20_psm_sweep.py` → produces `json/b20_psm_sweep.json` and `texto/*.txt` (6 cells:
  `realista_d5` × `abl_r5_sinonda` × `psm{3,6,11}`, spa, dpi native 200).
- `b7_heuristica.py` → produces `json/b7_heuristica.json` (112 cells). **Don't measure anything new**: combines the table already published in `bench/psm-y-rasterizador.md` §2.1 (72 cells, hand-held transcripts with your appointment) with the data of the round 8 (`bench/salidas-deskew-y-fidelidad/json/{b8_tesseract,b8_rapidocr}.json`, 40 cells, two engines).
- `b7_tiempo.py` → `python bench/salidas-severidad-y-curvatura/b7_tiempo.py --reps 5` — produces `json/b7_tiempo.json`. Measuring Tesseract Time About 20 YA rays generated in the round 8 (`bench/salidas-deskew-y-fidelidad/img/`, it does not regenerate anything), with the two witnesses of the project's noise.
- `json/b8_psm_sweep_deskew.json` — sweeping `--psm {3,6,11}` on the 4 catastrophic cells of the round 8 (`escaneado_d4`/`d4c` × 200/280 dpi × deskew).
  Reproductible with the equivalent script described in `bench/severidad-y-curvatura.md` §3 (use the same rasters `bench/salidas-deskew-y-fidelidad/img/`).
- `b7_cajas_rapidocr.py` (round 12) →
  `D:\Work\research\FileX\.venv-ai\Scripts\python.exe bench/salidas-severidad-y-curvatura/b7_cajas_rapidocr.py` — hook `TextDetector.__call__` of RapidOCR (technical framework
  `bench/salidas-presupuesto-vram/n31_fases_child.py`) on the 20 roughs of the round 8. Produce `json/b7_cajas_rapidocr.json` (20 cells: boxes, area, bytes, CER). Take the GPU lock for the entire sludge, a single process (do not measure VRAM, so do not need to restart between images).

Reports: `bench/severidad-y-curvatura.md` (round 10), `bench/senal-severidad-y-psm.md` (round 12).
