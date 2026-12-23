# Deskew and OCR fidelity on the d4 corpus (B8)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/deskew-y-fidelidad.md)

worker1, lane GPU, `edicius2002/filex-gpu`. Continuing after a machine hangover at half a sledge (see `ENCARGO-R8b.md`): the work of the previous session — 20 rasters, the complete Tesseract batch — was committed first, without repeating anything, in `95c9fc4`.
This session adds the missing RapidOCR batch and closes `C18` and a part of `B8(a)`.

**All MEASURED except where indicated `PENDIENTE`.**

- Raw data: `bench/salidas-deskew-y-fidelidad/json/{b8_tesseract,b8_rapidocr,c18_repro_i1}.json`
- Instruments: `raster_b8.py`, `b8_tesseract.py`, `b8_rapidocr.py`, `c18_repro_i1.py` (all reproducible, see `MANIFIESTO.md`)
- Text outputs: `bench/salidas-deskew-y-fidelidad/texto/`

---

## 1. `-deskew 40%` × Tesseract × RapidOCR about `escaneado_d4*`

### 1.1 The complete table (200/280 dpi, base/deskew, two engines)

| document | dpi | Tesseract base | Tesseract deskew | Δ tess | RapidOCR base | RapidOCR deskew | Δ rapid |
|---|---:|---:|---:|---:|---:|---:|---:|
| `escaneado_d4` | 200 | 51,3 | **100,0** | +48,7 | 18,6 | 19,5 | +0,9 |
| `escaneado_d4` | 280 | 91,6 | **100,0** | +8,4 | 28,9 | **18,5** | **−10,4** |
| `escaneado_d4a` | 200 | 0,2 | 0,2 | 0,0 | 7,4 | **0,2** | **−7,2** |
| `escaneado_d4a` | 280 | 0,2 | 0,3 | +0,1 | 0,3 | 0,3 | 0,0 |
| `escaneado_d4b` | 200 | 0,5 | 0,2 | −0,3 | 0,3 | 0,3 | 0,0 |
| `escaneado_d4b` | 280 | 0,2 | 0,2 | 0,0 | 0,3 | 0,3 | 0,0 |
| `escaneado_d4c` | 200 | 1,8 | **100,0** | +98,2 | 1,2 | 0,7 | −0,5 |
| `escaneado_d4c` | 280 | 1,7 | **100,0** | +98,3 | 9,6 | 8,1 | −1,5 |
| `escaneado_d4e` (*) | 200 | 100,0 | 100,0 | 0,0 | 77,5 | **49,7** | **−27,8** |
| `escaneado_d4e` (*) | 280 | 100,0 | 100,0 | 0,0 | 88,6 | **52,9** | **−35,7** |

(*) `escaneado_d4e` he's already out 100,0 % CER based on the two engines in the Tesseract, and 77,5–88,6 % with RapidOCR: its Δ de Tesseract is **floor effect, no evidence of neutrality** (notice already noted before this session). With RapidOCR, instead, the base
**no** it's on the ground (77,5/88,6, no 100,0), so your big Δ negative **yes** is comparable: it is the largest improvement of the entire table.

n=3 by cell in the two tandas, **determinism 100 % (20/20 Tesseract, 20/20 RapidOCR)**,
`rc` cell-registered **`limpia`** (monohile witness: drift ×0,66; process witness: level ×1,20 on the baseline), 165,7 s, GPU lock taken and released for the whole batch.

### 1.2 What changes with the second engine

**`-deskew 40%` it's catastrophic only in Tesseract, and only in 3 of the 10 non-floor cells.** With RapidOCR, on the same 20 images, **`-deskew` never produces silence or a rise to 100 %**: in 8 of 10 pairs not-`d4e` the effect is null or small (±10,4 points at most, almost always low 1 point), and `d4e` **improvement** in a large and consistent way (−27,8 and −35,7). This confirms the pitfall 78 as the commission was anticipated: *«a
calibrated threshold/hallazgo with a single motor describes that motor»*. **The right finding is not "`-deskew` destroys reading," it is "`-deskew` + `Tesseract --psm 3` destroy the reading 3 of 10 cases, and in the rest are neutral or irrelevant"**. With RapidOCR the prevailing sign is the opposite: help.

Can't be separated yet if the effect is `--psm 3` in particular (against others
`--psm` from Tesseract — that still doesn't sweep here and coincides with what I already warned
`psm-y-rasterizador.md`: interaction `--psm`×preprocessed is not entirely transferable.
**PENDING** if you want to refine beyond “is Tesseract thing, not the preprocessed in general».

### 1.3 The `pHYs`: discarded as a mechanism — MEASURED

The notice of the order was concrete: `-deskew` changes what `magick` declares in the
`pHYs`, and that metadata is just the one that moves Tesseract to Tesseract 47 points (pitfall 29), the discovery would change its name `magick identify -format "density=%x,%y units=%U"` on base/deskew pairs `d4`, `d4c` and `d4e` to 200 dpi:

```
escaneado_d4__ppp200__base.png    -> density=78.74,78.74  (= 200 px/in)
escaneado_d4__ppp200__deskew.png  -> density=78.74,78.74  (= 200 px/in)
escaneado_d4c__ppp200__deskew.png -> density=78.74,78.74
escaneado_d4e__ppp200__deskew.png -> density=78.74,78.74
```

**The declared value is identical, bit to bit, between base and deskew, and is the true nominal** (`raster_b8.py` already force it explicitly `-units PixelsPerInch -density N` after `-deskew`, as requested by the commission). `-deskew 40% +repage` rotates and enlarges the canvas (`escaneado_d4` changes from 1294×1716 to 1413×1804 to 200 dpi) but **do not overwhelm the pixel scale**, so the `pHYs` remains true after the turn. **The rule of the
`pHYs` as a mechanism of the three catastrophic cells**: the cause is elsewhere — probably the maquetation analysis `--psm 3` on a larger canvas with new white edges by rotation — and **that's a big deal** of isola.

---

## 2. B8 part (a) — R1 about PDFs that are not “a full page image»

### 2.1 Description R1, quoted

`R1` in this context **no** is the white root list of design rules (§5 of
`CLAUDE.md`). It's the OCR resolution rule of `bench/ocr-ppp-nativos.md` §9:

```
R1 — Leer los ppp nativos, no suponerlos. Techo de x1,4.
ppp_nativos = ancho_imagen_px / (ancho_pagina_pt / 72)
ppp_ocr     = clamp(ppp_nativos, 100, ppp_nativos * 1.4)
```

And the same §9 already states, on its PENDENTS list, the cases that it does not cover: **«pages with several images, images that do not occupy the entire page, PDF with vector text mixed with scan, and PDF without any images embedded»**. `B8(a)` it's measuring what happens in those cases.

### 2.2 Census of the corpus — MEASURED

With `pypdfium2.PdfDocument(...).get_objects()` on the 23 PDF of `corpus/pdf/`:

| category | how many | examples |
|---|---:|---|
| one image, to full page | **21** | all `escaneado_*`, `patologico_*`, `realista_*`, and `trivial.pdf` |
| without any image (only vector text) | **1** | `tipico_texto.pdf` (4 text objects, 0 image) |
| various images / partial image / text+ scanning mixed | **0** | — |

**The result is the finding**: the three most interesting cases of the PENDING list R1 —various images, image that does not cover the page, vector text mixed with scan—
**they have no representative in the present corpus**. It's not that the measurement failed: **there's nothing to measure with what exists**. Building these three documents is new corpus work (such as B15/B21 in its day), it is not possible in this session and it is declared thus instead of forcing a sweep on what is there. **PENDING**, for the exact reason:.

### 2.3 The case that is measurable: «PDF without any images» — MEASURED

`tipico_texto.pdf` yes is a real representative of the fourth outstanding case R1. Apply the formula literally on it:

```python
imgs = [o for o in page.get_objects() if o.type == FPDF_PAGEOBJ_IMAGE]
# imgs == [] -- page 595x842 pt, 4 TEXTO objects, 0 image
ancho_imagen_px = imgs[0].get_px_size()[0]   # IndexError: list index out of range
```

`R1` **cannot be executed**: `ancho_imagen_px` there is no image to read it. With the most direct implementation (indexing the image list), the fault mode is a `IndexError` — **noisy, not silent**: there is no code published today in `filex/` to call this formula (it was sought `ppp_nativos` and `R1` in `filex/*.py`, zero results), so there is still no production behavior to correct, but
**if implemented R1 once, it needs an explicit branch for «0 images» before arithmetic**, because Python's default failure on that path is a traceback, not a silently bad number. It is a minor but concrete precision in favor of future implementation: **the `IndexError` is preferable to invent a value**, so it doesn't need to "regulate" as much as declare the case apart (e.g. using it) `R2` direct extraction
of the vector text, which is just the path that does exist for PDF without scanning).

---

## 3. C18 — the 99,0 % of I1 reproduces with its literal parameters — MEASURED, REFUTES `verificador-ghostscript.md` §5.7

`verificador-ghostscript.md` §5.7 declared 99,0 % of I1 (`fidelidad-caminos.md` line 196)
**NO REPRODUCED** (94,7–97,1 % with three own readings) and attributed the gap to
*«that report does not publish the ppps of its rasterized or the language of OCR or its similarity formula»*. **That premise is false: the three parameters are in the version code**, in `bench/salidas-fidelidad/_caminos.py` and `_clasifica.py`, that **they weren't read** before reintenting the reproduction with supposed values.

### 3.1 The three parameters, cited

- **rasterization dpi**: `P150 = {"dev": "png16m", "extra": ["-r150"]}` — but **only in the first step**. I1 it's three steps, not one: `("gs","png",P150) -> ("im","pdf",{}) -> ("gs","txt",OCR)`. The second step replaces the PNG in a PDF **without any density flag**, and the third (`OCR = {"dev": "ocr"}`) **he's not wearing `-r`**: device `ocr` by Ghostscript processes that PDF through its default resolution, not to 150.
  Apply «150 dpi» to a single step of rasterization+OCR, as did the reproduction of
  `verificador-ghostscript.md`, **it's not the same way**.
- **language of OCR**: `ENV_GS = dict(os.environ, TESSDATA_PREFIX=r"C:\Program Files\Tesseract-OCR\tessdata")` — that directory **just bring it `eng`+`osd`** (§0.1 of
  `fidelidad-caminos.md`, already documented `-sOCRLanguage=`, the device uses `eng` by default. You don't have to choose between `eng`/`spa`: **only `eng` possible** with that
  `TESSDATA_PREFIX`.
- **formula of similarity**: `_clasifica.py:similitud()` — normalizes the two texts with
  `_norm(s) = re.sub(r"[^0-9a-zA-Z]", "", s).lower()` (take it off **all** which is not alphanumeric, spaces included) and calculates `sum(bloque.size for bloque in SequenceMatcher(None, ta, tb).get_matching_blocks()) / len(ta)` — coverage of the text ORIGEN within the destination, not a symmetrical ratio and not a CER.

### 3.2 Verbatim reproduction — MIND, n=3, determinist

`c18_repro_i1.py` executes the three exact steps on `corpus/pdf/tipico_texto.pdf` (real entrance I1) and apply the exact formula:

```
paso1: gswin64c -sDEVICE=png16m -r150                    (rasteriza el PDF original)
paso2: magick <png> <pdf>                                 (reempaqueta, sin flags)
paso3: gswin64c -sDEVICE=ocr  (TESSDATA_PREFIX=...\Tesseract-OCR\tessdata, sin -r)
```

Original text (extrated with `txtwrite`, the same way you use `_sonda.texto()` for PDF):

```
     FileX - documento de prueba con texto seleccionable
     Segunda linea: acentos aeiou n ˆ y simbolos % & @
     Tabla:  Col A    Col B    Col C
             1        2        3
```

OCR text (step 3, identical bit to bit 3/3 repetitions — `sha256`
`8566eafd…` in the three):

```
FileX - documento de prueba con texto seleccionable
Segunda linea: acentos aeiou n” y simbolos % & @
Tabla: ColA ColB ColG

1 2 3
```

`similitud() = 0,9896907216494846` → `f"{sim:.1%}"` = **`99.0%`** — the same format of a decimal number used `_clasifica.py` line 111. **Match exactly with the published figure**, and the error that causes the difference 3 characters 97 is **the same
`ColC → ColG`** that `fidelidad-caminos.md` §d already documented memory (hereinafter written as «`ColC` → `GolG`» — the lyrics that change is the same, the third of the row of columns).

### 3.3 Verdict

**C18 is terminated as REPRODUCED, not as NOT REPRODUCTED.** The 99,0 % of I1 is correct and reproduces deterministically with the literal parameters of the project's own versioned code. The correction is not about `fidelidad-caminos.md` —that figure was fine—it's about `verificador-ghostscript.md` §5.7: his “not reproduced” was born from rebuilding the way to eye (a single rasterization to 150 dpi, with applied OCR
directly and testing `eng`/`spa`) instead of reading the three real steps, which raster once a 150 and let the final OCR pass run to its default resolution, with
`eng` as the only language possible. **This is pitfall 66/79 again: a number of others control was reproduced without first checking whether the road executed was the same as the real code executes.**

No rewrite `verificador-ghostscript.md` in this session (it is not mine: it is worker2 / other branch of work of the previous round); this note and the reproducible script is left as evidence for those who close it there.

---

## 3.4 Round verification: suite and `ci/integridad.py`

- `ci/integridad.py`: **`Todo en orden`** (`.venv-mcp-filex`, Python 3.11.9). This report was recorded in `ESTADO-Y-REPARTO.md` (check `informes-registrados`, that initially failed because `bench/deskew-y-fidelidad.md` was not quoted) and the emoji count of the table was corrected after moving `B8` (🔴→🟡) and `C18` (🔴→🟢):
  `6 ⚫ · 12 🔴 · 11 🟡 · 88 🟢` → `6 ⚫ · 10 🔴 · 12 🟡 · 89 🟢`.
- `pytest pruebas/ -q`: **452 passed, 3 skipped, 127 subtests, 2 failed** in 366,1 s (`.venv-mcp-filex`, Windows, Python 3.11.9). **The 2 faults are not mine and are containment, not code — MEASURED**: during the batch the CPU was at the **94-96 %** (worker2 running `C25` in parallel on CPU lane) and `git status --porcelain -- filex/ pruebas/` confirms **zero changes of mine** in those directories this session.
  Repeated in isolation with the CPU already quieter, **both of you** (`2 passed in 12,11 s`): `test_cancelacion.py::ContenedorReal::test_cancelar_mata_el_contenedor_y_no_solo_el_cliente` and `test_cancelacion_procesos.py::DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra`.
  **This was the pitfall 101**: that one measured exactly `test_cancelacion_procesos` failing 2/2 low containment (544 compared with 160, CPU ~50 %) and clean in three repeated pasts; today, with even higher CPU (94-96 %), **the same pattern also reaches to
  `test_cancelacion.py`**, that was not among those affected of that measure. No assertion is touched: these are tests of cancellation with waits for a wall clock, and under containment those waits expire. **Not related to the work of this session** (`bench/`, `ESTADO-Y-REPARTO.md`, `.gitignore`).

## 4. State of the machine and the four statements

- **Interpreter**: `.venv-mcp-filex` (Windows, Python 3.11.9) for everything you touch
  `filex.gpu`; `.venv-ai` (Windows, Python, torch 2.6.0+Q124, CUDA available) for RapidOCR, because `rapidocr`/`torch` they're not in `.venv-mcp-filex`. Tesseract and Ghostscript are invoked as native binary, without venv.
- **Environment**: Clean GPU when you start (freelock, 9 161 MiB free of 12 288, desk base line ~2 955–3 061 MiB, consistent with the documented. RapidOCR's batch took and released the lock (`gpu.Lock("B8-rapidocr")`) for its 20 cells and tagged
  `limpia`. **Docker wasn't used in this session** (none of the three blocks need container). When the lock is finished, the lock has another process (`dueno: "prueba-c38"`, VRAM Online Base ~3 061 MiB) — not mine, is compatible with the work of lock of the parallel lane mentioned in the order (C38/N30).
- **What was left out of it**: the sweep of `--psm` on the three catastrophic cells (§1.2, PENDING); the three sub-cases R1 without representative in the corpus (§2.2, PENDING, motif: lack of corpus, lack of measurement); rewrite the correction C18 inside
  `verificador-ghostscript.md` (it's not my file).
- **It didn't touch** no worker2 file (`verificador.py`, `motores.py`, `api.py`,
  `nucleo.py`, `huella.py`, `sondeo.py`, `verificador-ghostscript.md`).

## 5. Files from this session

- `bench/salidas-deskew-y-fidelidad/b8_rapidocr.py` — executed, `json/b8_rapidocr.json`,
  `texto/rapidocr__*.txt` (20 files).
- `bench/salidas-deskew-y-fidelidad/c18_repro_i1.py` — new, `json/c18_repro_i1.json`.
- `bench/deskew-y-fidelidad.md` — this report.

**Committed in `edicius2002/filex-gpu`. No PR has been pushed or opened.**
