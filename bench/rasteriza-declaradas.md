# Rasterization metadata for declared conversions

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/rasteriza-declaradas.md)

Branch `edicius2002/filex-rasteriza-declaradas`, base `main`.
Outputs and harnesses in `bench/salidas-rasteriza-declaradas/`.

---

## 0. The headline, and it's not the one that brought the order

**The defect was real and the damage attributed to it is NOT materialized today.**

`_DECLARADAS` was a pair tupper and `_aristas()` built the `Arista` without passing `rasteriza=`, so **all the edge declared was born in `False` lie or not**, and `sondeo.aplicar()` preserves `rasteriza` of the already existing edge — never from the probing file — so **I didn't fix it**. That's fixed: `_DECLARADAS` it's now a `dict` `{(origen, destino): rasteriza}`, the
value must be written, and `pptx→png` and `svg→png` enter the graph with
`rasteriza=True`.

What **no** the commission — and the comment that worker7 left in the code — predicted that *«the planner would choose a path that rasterizes without paying the penalty +1000»*. Measured with the exact counterfactual (the two new edges forced to `False` on the production graph, 544 pairs, `max_saltos=4`, production):

| | truth | lie |
|---|---:|---:|
| chosen paths that change | — | **0** |
| pairs that choose a path that rasterizes **without knowing** | — | **0** |
| explained rejections that cite a route that rasterizes | **18** | **13** |

**Not a single pair changes the chosen path, and no one rasterizes in silence.** What the lie destroys is the **EXPLICATION**: they lose 7 rejections and appear 2 and that is not a minor detail in this project, because half of the criterion of acceptance of the milestone 1 that's exactly it — «*reach is easy, choosing well not*», `grafo.py:6`.

**Why does not choose the wrong: the cost per step already discarded it.** A route that rasterizes needs 2 steps at least (`pptx→png→pdf` = 2,23) against 1 of direct (`pptx→pdf` = 1,05). The criminalization of +1000 **did not decide any of the 544 pairs**; the flag is still needed — the day there is a pair whose only way passes through a rasterizing edge,
+1000 is the only thing that separates a warning from silence—but **today is a defense in depth, not the defense**. This is pitfall 58 applied to a commission: the fact was true and the cause attributed to it, not.

**Second find, of tip and of another lane:** `epub→epub` with Calibre **it's not determinist** — 4 cumshot, 4 `sha256`, and the bytes go from 17 712 to 141 175 (×7,97). §6.

**Third:** `pruebas/test_hito4.py::test_el_aviso_de_rasterizacion_viaja_al_modelo`
**can never run** with the preacher he has. §7. **I don't touch it: the file is from another branch** (the commission explicitly prohibits).

Resondeo: **40 edges, 40 with `rc=0`, 40 of 40 reproduce their previous verdict, 0 moved, 0 orphans**. §3.

---

## 1. State declared — the four statements (pitfalls) 94 and 101)

| What | Value |
|---|---|
| **Interpreter** | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, CPython **3.11.9**, `win32` |
| **Environment** | Docker **29.4.3**, hell above. `docker ps -a` = **7** containers, 5 living. Images `filex-c13:latest` (5,78 GB) and `ghcr.io/c4illin/convertx:latest` present |
| **What was left out of it** | see §8 |
| **Machine state** | see §8 |

**Docker, declared before starting as requested by the commission.** `docker info` →
`29.4.3 · containers=7 · running=5`. `docker ps -a` list **two containers in state `Created`** —`filex-956c-1951e7fc5494422d8d21238fcefef29e` (`filex-c13`) and `filex-956c-3b173cd69d8342c4867ae7f7aff7d4cd` (`convertx`)—, of 4 hours before I started. **They're not mine and I don't touch them.** It's exactly the case of the pitfall 37: `docker ps` **not list** and `docker ps` I would have said «5
containers, everything in order”. My harness counts the two accounts separately (`contenedores(todos=True)`) and **when the resonating is finished, there are the same 7: 0 new orphans**.

**LFS:** the *worktree* came with the materialized corpus —`corpus/imagen/tipico.png` weighing **42 855 B**, no 130— so the pitfall 34 it didn't apply and it didn't take
`git lfs checkout`. It was checked before no red was believed.

**GPU:** this lane doesn't take the card lock.

---

## 2. What was sealed BEFORE touching anything (pitfall 61)

Pitfall 61 compulsion to check, **with the algorithm now and before writing**, if the sealed matches the tree: if it was already expired, it is lenient to be resounded and resonated the same. **MEASURED, and it went clean:**

```
interprete actual: 3.11
doc_calibre      interprete=3.11 OK | caducados=ninguno
doc_libreoffice  interprete=3.11 OK | caducados=ninguno
doc_pandoc       interprete=3.11 OK | caducados=ninguno
ffmpeg           interprete=3.11 OK | caducados=ninguno
imagemagick      interprete=3.11 OK | caducados=ninguno
```

**The five files on the disk matched the tree in the three components and declared the correct interpreter.** There is no separate finding on this side: the starting point was honest, and therefore everything that expires is attributable to my change and nothing else.

---

## 3. The change, and what expired

### 3.1 The form

`_DECLARADAS` changes from `tuple` from pairs to **`dict` `{(origen, destino): rasteriza}`**, that is the way they already had their two sister boards `_MEDIDAS` and `_MUERTAS`.

**Why a `dict` and not a third field in the tupla or a separate board.** A separate table (`_DECLARADAS_QUE_RASTERIZAN = {...}`) leaves the same fault mode alive: who adds a pair to a table and forgets the other one lies silently, with the two well-written tables `dict` **value is not optional**: there is no defect that lies because there is no default.

**And there's a way of failure in the right track, which you have to say:**
`for o, d in self._DECLARADAS` **it's still working** on a `dict` and **don't read the value**, so a half-migration would leave `rasteriza=False` again with the perfectly written table 48 —*a correct count does not prove a correct content*— in its loop version `_aristas()` was
`.items()`, that revolves against a pair tupper, and that's why there's an AST test that **demands `.items()`** (§5).

### 3.2 The two edges that were outside

`pptx→png` and `svg→png` they were carrying from the 02/09 **measures `real` in
`filex/sondeo/doc_libreoffice.json` and outside the graph**, for the written reason.
Now they come in with `rasteriza=True`. The graph passes from **230 to 232 edges** and of
**7 to 9** with `rasteriza=True`:

```
docx  ->png    doc_libreoffice  real
pptx  ->png    doc_libreoffice  real   ← nueva
svg   ->png    doc_libreoffice  real   ← nueva
pdf   ->jpg    ghostscript      real
pdf   ->png    ghostscript      real
pdf   ->tif    ghostscript      real
svg   ->jpg    imagemagick      real
svg   ->png    imagemagick      real
svg   ->webp   imagemagick      real
```

### 3.3 What's expired, and the resonating

Tocar `_EnContenedor._aristas()` and the three tables expired the component `motor` of **all three** documentary engines — all three share the base by MRO, so touch the base loop decodes them all even if only one board is edited:

```
caducados: {'doc_libreoffice': ['motor'], 'doc_pandoc': ['motor'], 'doc_calibre': ['motor']}
```

| engine | print `motor` before | after |
|---|---|---|
| `doc_libreoffice` | `48e14e7a35210f60` | `ae44ff79d26ded79` |
| `doc_pandoc` | `08817e0e76ef187f` | `f82b19cb9263ef45` |
| `doc_calibre` | `5ccb326907e06e1e` | `2291ddcd4246f75a` |

`invocacion` (`3a2c16603bb46673`) and `contrato` (`fe41b4d52413299c`) **they didn't touch and they didn't move**, in the five files.

**They resonated 40 real edges, nothing was fixed.** The scope is exactly what expires: the **16 + 16 + 8** inputs that the three
`filex/sondeo/doc_*.json` apply `_MEDIDAS` **don't go on purpose** and this corrects the scope of worker7 without taking away merit: they are born `REAL` in
`_aristas()` **without passing through `sondeo.aplicar()`**, so no trace rules and remedies them does not close any debt **8 of Calibre, however, no one had remedied them in the round 12** and here they go.

**Outcome — MEA** (`bench/salidas-rasteriza-declaradas/resondeo40.json`,
`FileX.convertir()` actual: `motor.orden()`, `invocacion.ejecutar()` against Docker, five-point contract and point census 5):

| | |
|---|---:|
| remedied edges | **40** |
| `rc = 0` | **40 / 40** |
| contract verdict **reproduced** | **40 / 40** |
| verdicts **moved** | **0** |
| accrued engine time | 138,3 s (batch whole): 141,4 s) |
| faster / slower | `pandoc epub→docx` 820,7 ms / `calibre mobi→pdf` 9 203,2 ms |
| new orphan containers (`docker ps -a`) | **0** |

**No verdict moved, and that's the result that the commission asked over the two new edges.** The code that decides these 40 edges —`_cmd()`, the invocation, the contract— continues to give the same; what changed is only the shape of the table and the flag that now knows how to carry.

---

## 4. The audit of the THREE tables: how many

The order asks to audit the three tables, not only the two new edges, and to say
**how many cheerleaders were lying**.

**The criterion is not “the engine can write a PNG»** —that's the fact for the cause, pitfall 58—: is **if the text of the entry survives at the output**. A rasterizes edge when the content comes as pixels where it entered as a text, and that covers the two members of the same family: the destination that cannot carry text (`png`) and fate **yes** and yet he came without him, which is the
decision `resvg` and the one that nobody sees `FILEXSENTINELA7743` and the count of characters, with the threshold **≥10** of the pitfall 4 (`txtwrite` emit 1-3 characters of garbage in a PDF without text).

### 4.1 The count

| table | declared | `rasteriza` measured `no` | measured `sí` | probe **blind** | **lying** |
|---|---:|---:|---:|---:|---:|
| `LibreOfficeEnContenedor` | 14 (+2 new) | 14 | 2 (the new) | 0 | **0** |
| `PandocEnContenedor` | 16 | 16 | 0 | 0 | **0** |
| `CalibreEnContenedor` | 8 | 7 | 0 | 1 | **0** |
| **total** | **38 (+2)** | **37** | **2** | **1** | **0** |

**None of the 38 edges who were already declared a lie.** The `False` forced them to carry was, by chance, the correct value in the 38. The two that do raster are exactly the two that worker7 left out **'Cause they couldn't say** — his exclusion was correct and now it is unnecessary.

Make the balance 0 not empty the find: **what was broken was not the contents of the table, was its ability to express it**, and that incapacity had two measures `real` outside the graph as test.

### 4.2 The comment `pandoc`: the fact was true, the cause was a
### claim

`motor_contenedor.py:590` I said: *«no rasterization (`pandoc` does not produce images from these pairs)»*. **The fact is confirmed —16 of 16 the sentinel is returned—and the cause he gave is the wrong one.** «It does not produce images" and "not rabsterizes" are not the same proposition: `svg→pdf` with LibreOffice **also does not produce an image** and could perfectly deliver a PDF with geometry and
without text — that's what he does `resvg`—, and yet retains the text (44 characters, sentinel present). The correct reasoning passes through the text, not the output format, and now that is measured and written in the commentary itself.

### 4.3 `mobi→azw3`: the probe is blind and it is said

AZW3 compress the text (PalmDoc/LZ77), so the sentinel comes out `False` and **that doesn't mean he's lost**. The cell is recorded with
`rasteriza_medido = "ciego"` instead of concluding. His non-rasterization rests on the way back and forth `epub` already measured `bench/salidas-sondeo-doc/d2.json` §C. It is the only one of the 40 cases of rasterization verdict **no** decides this batch, and that's why it's declared in its own `filex/sondeo/doc_calibre.json`.

### 4.4 The 40 cases

`bench/salidas-rasteriza-declaradas/resondeo40.json` takes a cell: `rc`, `ms`, bytes, `sha256`, recovered characters, sentinel, contract verdict, coverage, stitch leftovers 5, findings, `rasteriza_declarado` and
`rasteriza_medido`. The complete log with the legible table is in
`resondeo40.log`.

---

## 5. Acceptance criterion: that the DISTINGA planner

The order says it without ambiguity: the criterion is not “the edge is on the table”, it is **«a path that rasterizes pays for its penalization and one that does not, no»**.

### 5.1 Measure on the production graph

232 edges, 35 origin × 16 destinations that support text, `max_saltos=4`:

| | |
|---|---:|
| stops where the road **elected** rasteriza | 0 |
| pairs where **rejects** a path that rasterizes, with its motive | **18** |
| typical cost of the rejected | **1 002,0 – 1 003,3** |
| typical cost of the chosen | **1,02 – 1,21** |

Three pairs gain explanation thanks to the new edges (`pptx→pdf` via `pptx png pdf`, `md→pdf` via `md pptx png pdf`, and a second route `svg png pdf` by LibreOffice in addition to that of ImageMagick).

### 5.2 The counterfactual, which is what the DAÑO measures

It's already in §0 and it is the finding that corrects the commission: **0 chosen paths change, 0 silent rasterizations, and the explained rejections fall from 18 to 13** (7 lost, 2 the three affected pairs —`md→pdf`,
`pptx→pdf`, `svg→pdf`— **they're still getting at least one notice**, so you don't even lose the warning: you lose your accuracy.

Lost with the lie:

```
('md','pdf','md pptx png pdf')      ('svg','pdf','svg png pdf')
('pptx','pdf','pptx png pdf')       ('svg','pdf','svg png webp pdf')
('svg','pdf','svg jpg pdf')         ('svg','pdf','svg png ico pdf')
                                    ('svg','pdf','svg webp ico pdf')
```

Appeared with the lie (the gap of `mejor_raster` it's another route):

```
('md','pdf','md docx png pdf')      ('pptx','pdf','pptx md docx png pdf')
```

### 5.3 The test — `pruebas/test_grafo_rasteriza.py`, 18 cases

Three layers, and **the third is dynamic**, as requested by the commission:

1. **`FormaDeLaTabla` (4)** — on the **AST** of `motor_contenedor.py`, not on the text (pitfall 42), and checking that the source **compiles** before traveling (pitfall) 60). Demands that all four `_DECLARADAS` be it `ast.Dict`, that each value is a boolean **verbatim** —an expression would fulfill the type and hide the decision elsewhere—and that `_aristas()` use
   `.items()`. The latter exists because of **object** regression is invisible: a tuple and a `dict` behaves the same before `in` and before
   `for o, d in ...`.
2. **`ElValorLlegaALaArista` (5) + `LasDosQueEstabanFuera` (3)** — hermetic, no Docker or probing. They include the half-defect that no one looked at:
   **`test_el_valor_SOBREVIVE_a_sondeo_aplicar`**, that checks to overlay a probe `real` that was the mechanism for which the flag was not erased
   *I didn't fix the edge*.
3. **`ElPlanificadorDistingue` (5) + `LaMentiraSeNOTA` (1)** — on a graph built from the **tables of the classes**, without sounding: reproducible on a machine without a single engine installed **live** and checks that the path that rasterizes costs ≥ `PENALIZACION_RASTERIZAR` and the chosen one, which the rejection is explained by saying "rasterizes", and that if the only path rasterized would have been warned. It carries a guard that separates "there is no graph" from "there is a graph"
   graph and no pairs” (trapping 43) so the rest can't go on empty.

**Negative control — MEA.** Against `HEAD:filex/motor_contenedor.py`, i.e. the code before the arrangement, the same suite gives **9 failed / 9 passed**. The 9 which fail are the ones that shield the defect; the 5 of `ElPlanificadorDistingue` they go through both of us, and **it's correct to pass**: are the criterion of acceptance of the graph, not the regression of this round. Without this control the tests would be of the
family of the pitfall 109 —*a `assert` that is never evaluated is indistinguishable from one that is fulfilled*—.

---

## 6. Side Finding: `epub→epub` with Calibre is NOT determinist

It came out of a discrepancy that was easy to ignore: `epub→epub` returned **19 596 B** where the previous sealing (`doc_calibre.json`, case S22) declared **33 749 B**, with the same entrance. Three more cumshots, same order, same container:

| cumshot | bytes | `sha256` (16) | characters | sentinel | contract |
|---|---:|---|---:|---|---|
| resondeo40 | 19 596 | `5ca032a5bcb7a0a4` | 564 | yes | `ok_parcial` |
| 1 | 18 555 | `4f7fadabcdce4d21` | 564 | yes | `ok_parcial` |
| 2 | **141 175** | `4b2c783ca477ea0a` | 564 | yes | `ok_parcial` |
| 3 | 17 712 | `4204566fbba6c51a` | 564 | yes | `ok_parcial` |

**Four `sha256` and a tour of ×7,97 in bytes**, with the same recovered text in the four. **The mechanism, sound and not deducted:** of the 11 zip inputs, **8 are identical to CRC** and three vary —
`cover_image.jpg` (the cover that **Calibre Generates**, of 46 184 to 153 474 B),
`content.opf` and `toc.ncx` (same size, different CRC: identifiers)—.

**Practical implications:** for this edge **bytes and `sha256` they're not an identity**, and a regression that compares them against the sealing would give a false positive guaranteed. The stable is the verdict of the contract and the text. It is written in the `nota_huella` of `filex/sondeo/doc_calibre.json`, that is where the one who goes to compare it
`bench/salidas-rasteriza-declaradas/determinismo_epub.json`.

**PENDING:** I haven't swept the other ones 7 Calibre edges Looking for the same behavior; only `epub→epub` is measured with n=4. The differences in bytes I did observe compared with the previous sealing `mobi→epub` (30 875 against 20 195) and `md→epub` (11 844 against 10 781) **have another available explanation** —my seeds `entrada.mobi` and `entrada.azw3` are manufactured in each batch and are not the
the same from the previous round—and **I haven't separated them from non-determination**.
Decirclement is the honest half: they are two possible causes and I have not done the experiment that distinguishes them.

---

## 7. What I don't touch, and why: `pruebas/test_hito4.py`

**`test_el_aviso_de_rasterizacion_viaja_al_modelo` I always step, and with my change it keeps jumping.** Your motive is accurate and it goes out in the `-rs`:

```
SKIPPED pruebas\test_hito4.py:221: ningún par real rasteriza hacia un destino
con texto en esta máquina — ver bench/aristas-documentales-cierre.md §9
```

**Not that there is no candidate today: it is that the preacher cannot have one.** The test seeks *«a royal edge that rasters **towards** a destination with text»*:

```python
def _rasteriza_hacia_texto(a):
    if not a.rasteriza: return False
    d = F.formato(a.destino)
    return d is not None and d.texto
```

A mole that rasterizes **write pixels**: your destiny is `png`, `jpg`, `webp` or `tif`, and neither of them admits text 9 edges with `rasteriza=True` of today’s graph —the 7 and the 2 that I just put in— they all go to a raster format, so the filter returns the empty list by construction. **Adding rasterizing edges does not fix it; with the definition of `rasteriza` that has the
project, no edge can satisfy it.**

What the penalty +1000 punishes — and what `Decision.aviso` explains—it's a step that rasterizes **in the middle** of a road **final destination** he admits text **road**, not of edge, and it is strictly wider:
today **18 pairs**. My `_pares_con_ruta_que_rasteriza()` (§5.3) use the right one and therefore find candidates where the `test_hito4` he can't.

**The arrangement fits in a line** —search `dec.rechazados` and `dec.camino` instead of over `grafo.aristas`— **and I don't apply it**: the order prohibits touching
`pruebas/test_hito4.py`, which is of two branches without merging, and warns that file "is going to tempt". **I leave it here for the mergerging.**

It's the family of pitfalls 107 and 109: a guard who names his cause correctly — the fixed pair was fragile, and the correction of intent was good—and whose preaching cannot be fulfilled, so it produces **one third thing** that is not an honest step or an honest failure, and survives the revisions because the reason for the step sounds like machine diagnosis.

---

## 8. What was left out and machine condition

**Suite: Windows interpreter (`.venv-mcp-filex`, CPython 3.11.9), Docker up, the entire suite and not just my module.**

| batch | result | duration |
|---|---|---:|
| **before** touching nothing | `458 passed · 5 skipped · 0 failed · 130 subtests` | 359,40 s |
| **after**, machine | `470 passed · 7 failed · 4 skipped · 175 subtests` | **1 340,20 s** |
| **after**, quiet machine | **`476 passed · 5 skipped · 0 failed · 175 subtests`** | 234,60 s |

The **+18 and test +45 subtests** they're exactly
`pruebas/test_grafo_rasteriza.py`; the steps are the same five as before.

**The 7 mid-stage batch faults are the pitfall 101, and we have to tell them.** The batch lasted **×3,7** what the previous and the seven faults were
`test_gpu_lock` (2), `test_hito2` (4) and `test_bitrate_y_lock` (1) — **the seven saying `la tarjeta está ocupada` or `no se pudo tomar el lock de GPU`**, because the other lane had the lock legitimately taken. **It's not a mistake: it's C38 working**, and it is literally the case (a) of the pitfall 101 reproduced.

I checked it out as the corollary of that pitfall sends it —*before blaming the change, check if the change touched code*—: `git diff --name-only` gives
`filex/motor_contenedor.py` and the three `filex/sondeo/doc_*.json`, **not a line of `gpu.py`, `motores.py` no FFmpeg**. With the free lock (`filex-gpu.lock` non-existent, 1 964 VRAM MiB in use) the three modules give
**66 passed / 1 failed**, and the latter —`test_hito2.py:404`— **passes when running your module only** (`37 passed`): interfering between modules by the state of the mutex, not the change. The subsequent clean batch confirms it: **0 failed**.

**The five steps, one by one.** None of them are mine and none of them change with this job:

| test | motive |
|---|---|
| `test_cerrojo.py:532` | there are no two different volumes by hand |
| `test_hito4.py:221` | the unsatisfacable preaching of §7 |
| `test_hito6.py:186` | missing the raster `bench/salidas-hito6/preparar_h6.py` |
| `test_hito6.py:697` | need the card: `FILEX_PRUEBAS_SIDECAR=1` |
| `test_watcher_n.py:130` | there is no `wsl.exe`: cannot be measured POSIX |

**`ci/integridad.py`: 8 of 9 OK checks, and the one that fails can't fix it.**

```
OK  citas · inventario · un-emoji-por-fila · trampas · manifiestos
OK  secretos · binarios · en-curso
MAL informes-registrados → rasteriza-declaradas.md
```

`informes_registrados()` demands that each `bench/*.md` appears quoted in
`ESTADO-Y-REPARTO.md`, **and my order forbids me to touch that file** («is the one report missing from the Consolidator. **It is declared as a blockade, not drawn:** enough a line on the table §1 the inventory, and it's the binding `manifiestos` (`0 nuevos`) and
`binarios` (`0 binarios sueltos nuevos`).

**And a method warning that almost cost me the rule §6:** a `git add -A` he put the index in **40 files for `out/` and the 4 seeds `entradas/`**, and
`ci/integridad.py` **returned `OK` in `binarios`** — your check searches for binary
*loose*, and mine were inside a `bench/salidas-*` I already had
`MANIFIESTO.md`. **The trim doesn't cover this case.** They were removed from the index and they were deleted by hand; what is versioned are the `.py`, the `.json` of results, logs and `MANIFIESTO.md` with the order that reproduces the rest.

**Machine status (pitfall 101).** The resonance ran with Docker serving only this lane; there is **other lane measuring with the GPU**, that does not share a resource with this except CPU and the card lock — which I do not take — `ms` of this batch **comparable to each other and not comparable to those of previous rounds**: my `pandoc html→epub` gives 1 308 ms where worker7 measured
721,8, **×1,81 on the same edge and the same container**, that is the warning `CLAUDE.md` §3 at the foot of the letter. **That's why none of this report hangs from a millisecond**: the resonating is judged by the verdict of the contract, which is relative to itself, and that reproduces 40 of 40.

**Line ends, because it was paid in this round.** `_sellar.py` I wrote with him
`open()` by default of Windows and the three JSONs went out **CRLF**, against the
`* text=auto eol=lf` of the `.gitattributes` — that documents with number what that costs: **3 002 of 3 006 reds that were pure CR**. It was detected because the diff declared the three modified files **integers**. Fixed with
`newline="\n"` I'm trying to fix it on the two harnesses *by the shell* he fell back into the **pitfall 19** —backslashes are eaten and the file was left with a `SyntaxError`—: it was arranged with the writing tool, which is what the pitfall commands.

**What I didn't do:**

- **I didn't touch the GPU** I didn't take his lock, as requested by the commission.
- **I didn't touch `ESTADO-Y-REPARTO.md`**, `filex/confinamiento.py`, `filex/nucleo.py`,
  `filex/servicio.py` nor `pruebas/test_hito4.py`.
- **I didn't take the back `_MEDIDAS`** (10 of LibreOffice, 15 of Pandoc, 8 of Calibre):
  don't rule them any prints, §3.3. It is a deliberate difference with worker7 and is argued, not omitted.
- **I didn't sweep the others 7 edges of Calibre** seeking non-determinism, §6.
- **I didn't fix it `test_hito4`**, §7.

---

## 9. For inventory (not toco `ESTADO-Y-REPARTO.md`)

- `_DECLARADAS` you can tell the truth about it `rasteriza`: is a `dict`
  `{(o,d): rasteriza}` with the required value, in the three classes and in the base.
- `pptx→png` and `svg→png` enter the graph with `rasteriza=True`. Grafo: 230 → 232 edges, 7 → 9 rasterizers.
- Audit of the three tables: **0 of 38 edges declared lying**; the comment `pandoc` the fact was right and the cause was wrong, and now it's a measure.
- Real resonating **40 edges**: 40/40 `rc=0`, **40/40 reproduced verdict**, 0 orphans, the three of us `filex/sondeo/doc_*.json` with new and
  `nota_huella` which distinguishes resonating of resonance.
- **Correct the order:** the expected damage ('the planner would choose a path that rashes without paying +1000») **it doesn't happen today** — 0 chosen paths change;
  what's lost is 7 of 18 rejected.
- **Declared block, unresolved:** `pruebas/test_hito4.py:221` has a unsatisfacable preaching by construction and he always steps;
  the settlement is described in §7.
- **Notice for those who compare bytes:** `calibre epub→epub` it's not determinist (4 `sha256` in 4 cumshot, ×7,97 in bytes).
- **A line is missing on the board §1 inventory**: `rasteriza-declaradas.md`.
  It's the only check `ci/integridad.py` I don't go through it and I don't touch it because the order prohibits me from editing `ESTADO-Y-REPARTO.md`.
- **And a gap in the trim, tip:** `ci/integridad.py` gives `OK` in
  `binarios` with 44 regenerable binaries in the index, because it only seeks binary **loose** and mine were inside a `bench/salidas-*` with
  `MANIFIESTO.md`. The rule §6 I don't know —`ci/` it's not mine, but it's good to know.
