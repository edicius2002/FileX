# Four additional Tesseract configurations (B23)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/k-tesseract-y-configs-faltantes.md)

**worker8, new GPU lane** (`edicius2002/filex-ocr-k`). Incargo: Close `B23` on its two outstanding `k-oem-acantilados.md` — the 4 configurations missing from the cluster 9, and separate the effect from `pHYs` of the effect of the corpus on the `k` from Tesseract with a grid 2×2.

## 0. First, half 1 I was on the job

Before you touch anything, it was checked `git log` on `bench/salidas-k-oem-acantilados/`:
**the 4 configurations missing (Docling defect, Docling+R6, RapidOCR v6 small defect, RapidOCR v5 mobile defect) are already measures**, per worker1, en
`bench/vivo-y-residuos.md` (commit `58eeca4`, 02/09), **already integrated into this branch** — `git merge-base --is-ancestor 58eeca4 HEAD` confirms that it is ancestor of `HEAD` of this *worktree*. The four `k` published there:

| Configuration | `k` for minimum repentance | Repentance of the Max. |
|---|---:|---:|
| Docling defect | 1,125¹ | 8,4 pt |
| Docling + R6 | 1,60 | 8,8 pt |
| RapidOCR v6 small defect | 1,25 | 1,2 pt |
| RapidOCR v5 mobile defect | 1,00 | 4,0 pt |

1 flat curve in that section, not a single minimum.

The four fall **inside** range ×0,875–×1,60 that `ENCARGO.md` quote as already published — there is no rank finding to report there. **This measurement is not repeated**: repeating it would have been the pitfall 69 back up (measure again what is already measured adds nothing; what is done is half 2, this section exists only for those who read `ENCARGO.md`
understand why this report does not bring a new grid for those 4 settings.

The only thing this report has to do **add** over half 1: the rest of the document is devoted whole to half 2, that's the one that followed `PENDIENTE` I really do after
`bench/vivo-y-residuos.md`.

---

## 1. The grid 2×2 pHYS and corpus in the `k` of Tesseract

### 1.1 The problem, as it was declared

`k-oem-acantilados.md` §B23 measured the `k` of Tesseract on the family `d5` **with pHYs declared** (×1,40 `psm 3` / ×1,60 `psm 11`) and declared it **non-expecting** with the `k` published in `CLAUDE.md` (×0,875 / ×0,75, measured **without** pHYs declares about the old corpus — `escaneado_d3`, `escaneado_d4`, `escaneado_d4c`,
`patologico_escaneado`), because I mixed two variables at once: **corpus** and
**pHYs**. The two cells were missing to separate them.

### 1.2 Method: the same one already used, without inventing a new one

- **`k` for minimum repentance**, the same formula `tablas_km.py` and
  `CLAUDE.md` pitfall 8: `regret(k) = media_documentos[CER(doc,k) − min_f CER(doc,f)]`, never the optimal one document.
- **Grid 7 factors**, of the `k-oem-acantilados.md`/B23 (×0,75/×0,875/×1,00/×1,125/×1,25/×1,40/×1,60) — **no** the 11 factors
  `k-por-motor.md` this was chosen, and not the broadest, so that **the four cells of the 2×2 share exactly the same grid**: compare an optimal found in 11 points with one found in 7 mixing grid with pHYs and corpus, a third uncontrolled variable that the commission itself warns to avoid (he warns it for the `--psm`; applies equally well here).
- **`--psm` fixed by cell** (3 and 11 separately, never mixed), as requested by the order `CLAUDE.md` pitfall 8 (the `--psm` it's not separable from the `k`).
- **Documents**: the same four of each corpus that already used the published cells — `escaneado_d3`/`escaneado_d4c`/`patologico_escaneado`/`escaneado_d4` (and old corpus) and `escaneado_d5a`/`escaneado_d5c`/`escaneado_d5`/`escaneado_d5b` (family `d5`).
- **Assessor**: `ocr_eval_d4.py` (copy byte a byte
  `bench/salidas-k-motor/`, `sha256` verified before using it) for the old corpus — the same one that produced the already published figures of `d3`/`d4`/`d4c`/`patológico` — and `bench/scripts/ocr_eval.py` with `REF = d4_texto.BLOQUES` flat for the family `d5` — the same one he used `b23_k_d5.py`. Verified that the two tracks give the **same calculation** (Global Levenshtein on Plant Reference,
  normalization `norm_acentos` before mixing them in a table.

### 1.3 The FOUR cells: two already measures (not repeated), two new ones

| | **without pHYs** | **with pHYs** |
|---|---|---|
| **old Corpus** | already — `bench/salidas-k-motor/json/tesseract_cpu_*` | **NUEVA** — `b25_phys_corpus.py viejo-phys` |
| **corpus `d5`** | **NUEVA** — `b25_phys_corpus.py d5-nophys` | already — `bench/salidas-k-oem-acantilados/json/b23_tess{3,11}.json` |

**Raster recipe, declared for each comparison to say what isolates:**

- Row **old Corpus**: the two cells use `-colorspace Gray` (the one that used `preparar_km.py`); the new cell (with pHYs) adds **only**
  `-units PixelsPerInch -density N`. The comparison without-pHYs↔with-pHYs of this row isolates the pHYs only.
- Row **`d5`**: the two cells use `-colorspace sRGB` (the one that used
  `b23_k_d5.py:raster_declarado` for Tesseract; the new cell (without pHYs)
  **take it off** `-units PixelsPerInch`. Same property: isolates pHYs only.
- The two rows do not share colorspace with each other (Gray the old corpus, sRGB the family `d5`) because each one inherits the recipe that his cell already published had — no change is made a convention already used only for this report.

**Control, because that colorspace different between rows could be a fourth variable without checking — MEASURED, 4 of 4 identical cells.** It rastered
`escaneado_d5a`×1,00 in Gray+pHYs-declared and `escaneado_d4c`×1,00 in sRGB+un-declaring, and was compared against the existing cell with the opposite colorspace and the same treatment of pHYs:

| document | pHYs | Gray | sRGB | match? |
|---|---|---:|---:|---|
| `escaneado_d5a` ×1,00, `psm 3` | declared | 1,2 % | 1,2 %published | **yes** |
| `escaneado_d5a` ×1,00, `psm 11` | declared | 1,2 % | 1,2 % published | **yes** |
| `escaneado_d4c` ×1,00, `psm 3` | without declaring | 1,85 % published | 1,85 % | **yes** |
| `escaneado_d4c` ×1,00, `psm 11` | without declaring | 2,68 % published | 2,68 % | **yes** |

**Colorspace doesn't move Tesseract CER in any of the 4 cells checked**: the 2×2 isolates pHYs, not a confused pHYs+colorspace.

### 1.4 Measurement: 112 new cells, determinists except one, `rc=0` in all

`b25_phys_corpus.py viejo-phys --reps 3` (56 cells: 4 docs × 7 factors × 2
`psm`) and `b25_phys_corpus.py d5-nophys --reps 3` (56 cells) — Pure CPU (Native Tesseract, does not touch the GPU; **he didn't take the lock**, there is no need to declare VRAM for this. The two rounds came out `limpia` by the two witnesses of noise (defeat 0,97/0,66, level 1,29×/1,69× on the rest, no top witness). **56/56 and 55/56 determinists** (3 identical repetitions), **112/112
with `rc=0`** in the Tesseract process.

**The only non-determinist cell, investigated, not reproduced (sand of 9 repetitions): `escaneado_d5a` ×1,60 `psm 3`, without pHYs — `[0,5, 0,5, 2,0]` in the 3 original repetitions.** Repeated with 9 repetitions more: **9 of 9 give 0,5 %**. The 2,0 % of the first batch was a rare and unreproduced event of Tesseract (possible internal race condition of the LSTM engine, not investigated beyond — two attempts, and the second solves it)
used in the analysis below is **0,5 %**, which also matches the exact cell with-pHYs of that same point — **if the 2,0 % without repeating, it would have been counted as a pHYs effect 1,5 points that was actually motor measurement noise**, not the variable that is being measured.

### 1.5 The 2×2, with the `k` for minimum repentance and repentance

**MEASURED.**

**`--psm 3`**

| | without pHYs | with pHYs |
|---|---|---|
| **old Corpus** | **×0,875** (regret 0,34/1,34) — already published | **×1,00** (regret 0,25/0,84) — new |
| **corpus `d5`** | **×1,40** (regret 0,30/0,70) — new | **×1,40** (regret 0,30/0,70) — already published |

**`--psm 11`**

| | without pHYs | with pHYs |
|---|---|---|
| **old Corpus** | **×0,75** (regret 2,51/7,88) — already published | **×0,75** (regret 3,65/12,41) — new |
| **corpus `d5`** | **×1,60** (regret 0,08/0,20) — new | **×1,60** (regret 0,08/0,20) — already published |

(`regret medio/regret máx.`, in CER points, on 7 common factors.)

**The central result: in the family `d5`, with pHYs and without pHYs give
`k` optimal and Same repentance, both `--psm`.** With `psm 11` repentance coincides with the hundredth (0,08/0,20 in the two cells) because
**the 28 cells are identical byte to byte** between with-pHYs and without-pHYS — 0,00 average difference points, 0,00 with maximum difference `psm 3` almost identical: 25 of 28 exact cells, and 3 that differ they move as much 8,2 points in one cell (see §1.7).

**In the old corpus, pHYs does move the optimal — but only in `psm 3`, and little: ×0,875 to ×1,00 (a step of grid), with the BJANDO repentance of 0,34 to 0,25.** In `psm 11` the optimal does not move (×0,75 in the two), although repentance does rise (2,51 → 3,65), for a mechanism §1.7 isola: it is not real degradation of the information document, it is an area of hallucination
`escaneado_d3` that was already documented.

### 1.6 Partial rebuttal of the statement `B23`

The statement said that the `k` with pHYs and the `k` without pHYs **they were not comparable** because they mixed corpus and pHYs without a cell that separated them.
With cells missing: **the "mix variables mix" part was true, but the weight of the two is NOT symmetrical.** The corpus explains almost the difference between ×0,875/×0,75 and ×1,40/×1,60; pHYs, isolated, moves the optimal **like a lot of a strawberry step (×0,875→×1,00) and in one of the four combinations (old bouus), `psm 3`)** — in the other three the optimal not
moves a single factor.

**Breakdown of the leap ×0,875→×1,40 (`psm 3`):**

| step | of | to | size |
|---|---:|---:|---:|
| corpus, without pHYs (C→B) | ×0,875 | ×1,40 | ×1,60 |
| pHYS (A corpus)→D) | ×1,00 | ×1,40 | ×1,40 |
| pHYs, old corpus (C→A) | ×0,875 | ×1,00 | ×1,14 |
| pHYs, corpus `d5` (B→D) | ×1,40 | ×1,40 | ×1,00 (unchanged) |

The corpus moves the optimal ×1,40–1,60; pHYs, isolated, ×1,00–1,14. **It is not a half-share: it is overwhelmingly the corpus.**

And stop `psm 11` the cast is even more unbalanced: the corpus moves the optimal ×2,13 (×0,75→×1,60) in both rows alike, and pHYs does not move at all in either of the two rows (×0,75→×0,75 in the old corpus, ×1,60→×1,60 in `d5`).

### 1.7 Why the pHYs seemed to be worth «until 47 points”, and remains true — the mechanism is from a DOCUMENT, not from the corpus

This doesn't contradict `CLAUDE.md` pitfall 8/29 (the pHYs moves Tesseract to 33-47 points): **that effect is real, it remains real, and this report reproduces it accurately** (`escaneado_d4` ×1,00 `psm 3`: 84,56 % without pHYs, 51,34 % with pHYs — 33,22 points, the same published number). What changes is the **attribution**:
that big effect **is not of the old corpus in general — it is of A document within it, `escaneado_d4`**, with a chaotic pattern and not monotonous along the grid:

| factor | without pHYs | with pHYs | difference |
|---:|---:|---:|---:|
| ×0,75 | 87,25 % | 81,88 % | −5,37 |
| ×0,875 | 72,48 % | 50,50 % | **−21,98** |
| ×1,00 | 84,56 % | 51,34 % | **−33,22** |
| ×1,125 | 89,09 % | 86,41 % | −2,68 |
| ×1,25 | 85,57 % | 89,60 % | +4,03 |
| ×1,40 | 89,26 % | 91,61 % | +2,35 |
| ×1,60 | 86,58 % | 71,14 % | −15,44 |

The other three documents of the old corpus **they're almost not moving**:
`escaneado_d4c` (same family of generators `d4`, different geometry) moves as much 0,17 points on 7 cells; `escaneado_d3` and
`patologico_escaneado` do not discriminate at all `psm 3` (always 100,00 % and 0,00 % I'm telling you, respectively `k-por-motor.md` §2.1). **The "up to 33-47 points» of pHYs is the mark of a document (`escaneado_d4`), not the imprint of the corpus** — and that document belongs only to the old corpus: in the family
`d5` there is no document with this behavior, and therefore the effect disappears almost entirely when changing the corpus.

For `psm 11`, the cell that moves most with pHYs is not `d4` (that moves like a lot 8,4 points) but `escaneado_d3`, and there the mechanism is another already documented: the area is of **hallucination** (CER 68 % to 887 %, `CLAUDE.md` "the curve of Tesseract in `d3` does not have an optimal: it has a slope"), so a difference 32,91 points between two numbers already meaningless (541,77 %
compared with 574,68 %) is not a real sign of degradation — it is noise within an area already marked as non-information (after in `k-por-motor.md` §2.1).

**In the family `d5`, the 3 cells of 28 they differ with `psm 3` (excluded the non-determinist §1.4, it turned out to be noise)** they're in `escaneado_d5` ×1,25 (2,30 %→2,20 %, 0,10 (pt) and `escaneado_d5b` ×1,25 (25,50 %→17,30 %, **8,20 pt, the greatest real difference measured in the whole family `d5`**). None approach the magnitude of `escaneado_d4`.

### 1.8 Answer to the question of the order

**«How much of the difference ×1,40/×1,60 → ×0,875/×0,75 is pHYs and how much is corpus": with the grid 7 shared factors and the four cells measurements, the distribution is overwhelmingly CORPUS.** The pHYs, isolated from the corpus, moves the optimal as much a step of the grid in one of the four combinations (old corus) × `psm 3`: ×0,875→×1,00) and doesn't move it at all on the other three. **You can't completely separate with a single number because
pHYs effect is not additive or even — it is the footprint of UN document (`escaneado_d4`) that exists only in the old corpus**, so the question "How much pHYs weighs" has a different answer to whether `escaneado_d4` it's in the sample or not. With it inside (which is how the `k` published in `CLAUDE.md`), pHYs raises the repentance of `psm 11` a 45 % (2,51→3,65)
and lower the `psm 3` a 26 % (0,34→0,25); without him — the family `d5` the pHYs does not move repentance or a hundredth in either of the two `--psm`.

**The `k` with declared pHYs and `k` without declaration YES are comparable** —the original statement `B23` is refuted in the part that matters for the adapter: fix `--psm` and use minimal repentance on ≥4 documents (the discipline that already requires `CLAUDE.md` pitfall 8) it absorbs almost the whole difference. What is NOT comparable, and still is not, is the **CER of a loose document** (`escaneado_d4`) measured with and without declaring: that continues
moving up 33 points, and **that figure—not the `k` fixed—it is the one that demands to declare the pHYs with which he was measured**, as the pitfall already said 29.

---

## 2. Statements

- **Interpreter**: `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` (Windows, not WSL) for all of this report — new measurements and
  `pytest`/`ci/integridad.py`. No need `.venv-ai` nor `.venv-paddle`:
  Tesseract is invoked as an external process, without GPU/torch dependencies.
- **Environment**: without Docker raised (it is not necessary for Tesseract native or for the suite of this *worktree*); ImageMagick 7.1.2-21 native; Tesseract 5.5.0.20241111 native with `TESSDATA_PREFIX` pointing to
  `C:\Program Files\PDFgear\tessdata`.
- **What was left out and why**: the grid of factors above ×1,60 for EasyOCR and `psm 11` (already declared in `k-oem-acantilados.md`, is not part of this commission). `ci/integridad.py` run `2 skipped` in the general suite for reasons already known and not related to this work (lack the raster of `preparar_h6.py` and `FILEX_PRUEBAS_SIDECAR=1`).
- **Machine state**: Free VRAM 10 907 of 12 288 MiB at the time of writing this (`nvidia-smi`), far above the guardian of 6 000 — **was not used or taken the GPU lock**, because the four cells of this report are pure Tesseract (CPU); taking it would have been a functionless ceremony. Active remote session (not verified if it was during this specific session, and it is irrelevant: without GPU, without VRAM containment to declare).

**Test suite** (`.venv-mcp-filex`, Windows, with Docker not lifted):

```
pytest pruebas/ -q
```

**460 passed · 3 skipped · 130 subtests passed** (`207,09 s`), with **1 transitional failure** in the first past:
`DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra` — exactly what `ENCARGO.md` anticipates as the known residue of `N30` under load (worker2 already documented it as false positive intermittent,
`bench/pruebas-de-carrera-y-acciones.md`). **Insulated repeat: it passes** (`1 passed in 3,18s`). No further research was done because it is already diagnosed and does not touch any files in this report.

```
python ci/integridad.py
```

The 9 checks **OK** after registering this report and its two new files in `ESTADO-Y-REPARTO.md` (`informes-registrados`, `manifiestos`).

## 3. Files from this report

- `bench/salidas-k-tesseract-configs/b25_phys_corpus.py` — measures the two new cells of the 2×2.
- `bench/salidas-k-tesseract-configs/analisis_2x2.py` — load the four cells (two already measures, two new ones) and calculate the `k` for minimum repentance on the common grid 7 factors.
- `bench/salidas-k-tesseract-configs/ocr_eval_d4.py`, `d4_texto.py` — copies byte a byte, `sha256` verified.
- `bench/salidas-k-tesseract-configs/{json,texto,logs}/` — raw cells, text of each reading of Tesseract and logs of the two tandas.
- `bench/salidas-k-tesseract-configs/MANIFIESTO.md` — the 58 PNG (not versioned) sterling `sha256` and the exact order that reproduces them.
