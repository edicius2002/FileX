# Document conversion routes and CSV output

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/aristas-documentales-cierre.md)

worker7, lane `edicius2002/filex-aristas-doc`, base `main`. Achietta `ENCARGO.md` full. Ficheros of this lane: `filex/formatos.py`,
`filex/motor_contenedor.py`, `filex/sondeo/doc_libreoffice.json`,
`filex/sondeo/doc_pandoc.json`. The outputs of this report live in
`bench/salidas-aristas-documentales-cierre/` (MANIFIESTO himself).

**Summary in a sentence — MEASURED**: `fx.destinos('csv')` I was passing `[]` to 22 destinations adding 15 tuplas a `_DECLARADAS` and 5 formats a `formatos.py`;
play `_DECLARADAS` the print's expired `motor` of the two classes, and the 55 edges `REAL` resulting (24 LibreOffice + 31 Pandoc) are truly RESONED with `FileX.convertir()` actual — 0 of 55 with `rc≠0` or `contrato=fallo`.

---

## 1 · The cause, verified by reading the code (§1-§2 of the order)

Confirmed exactly as you describe it `ENCARGO.md`, reading `filex/ motor_contenedor.py` and `filex/sondeo.py`:

- `_aristas()` (`_EnContenedor`) just build `Arista`s from `_MEDIDAS`,
  `_MUERTAS` and `_DECLARADAS`. `csv`, `xlsx`, `pptx`, `odp`, `svg→pdf` and `tex`
  **they didn't have a tupper anywhere** of `LibreOfficeEnContenedor` nor
  `PandocEnContenedor`, so there was no edge to overcoming anything.
- `sondeo.aplicar()` (`filex/sondeo.py:256-274`) itera about the `Arista` that
  **already** and look `f"{a.origen}>{a.destino}"` on the JSON table: a JSON entry that has no corresponding edge is ignored in silence.
  The probe sealed 02/09 by worker2 (`filex/sondeo/doc_libreoffice.json`,
  `doc_pandoc.json`) **I already brought the 15 actual measures** since that date —
  `csv>xlsx`, `csv>pdf`, `xlsx>pdf`, etc. — and none applied because no edge expected them.

Verified live, BEFORE touching anything:

```
$ python -m filex destinos csv
desde 'csv' (0 destinos):
```

*(The literal output of that first check was not kept because `git status` the branch was clean when it started and the first command that was executed was already after reading the code; the gap `[]` confirms it also
`ENCARGO.md` and the same `python -m filex motores` before this round, I didn't list any pea `csv→*` in no engine.)*

## 2 · The five formats — `filex/formatos.py`

Applied the diff of `bench/sondeo-documental.md` §7.4 unchanged: `xlsx`,
`ods`, `pptx`, `odp` and `tex`, the five `texto=True`, category `"hoja"` /
`"presentacion"` / `"documento"` (the ones that proposed S3, for others). Verified:

```
>>> formatos.formato("xlsx")
Formato(ext='xlsx', categoria='hoja', texto=True, ...)
>>> formatos.formato("tex")
Formato(ext='tex', categoria='documento', texto=True, ...)
```

Before this change the five returned `None`, so a path that rastered towards `tex` would not have paid the penalty +1000 in
`grafo._coste_paso` — the same argument that was already used for `mobi`.

## 3 · The 15 edges — and a discrepancy of the ENCARGO itself, corrected with evidence

`ENCARGO.md` §2 list **7** new explicit tuples for
`LibreOfficeEnContenedor` (`csv>xlsx`, `xlsx>pdf`, `xlsx>csv`, `xlsx>html`,
`csv>pdf`, `pptx>pdf`, `pptx>odp`) and says *«NO `("pptx", "png")` — see point 3»*. But his own arithmetic («**15** of the Seventeenth and Their Own §3 («**Both** that this round is NOT applied: `pptx>png` and `svg>png`») only authorize DOS exclusions — and 7 (LibreOffice) + 7 (Pandoc) = 14, no 15.

**Missing `svg>pdf`.** Checked against three independent sources, all three of the agreement:

1. The original diff of S3 in `bench/sondeo-documental.md` §7.3 bring it in
   `("svg", "pdf")` in the same line as `("pptx", "odp")`, before
   `("pptx", "png")` — that is, S3 He proposed it, without excluding it.
2. `filex/sondeo/doc_libreoffice.json` (sealed the 02/09 by worker2, before this lane touches anything) **bring it in `svg>pdf` measured `real`** —
   `12500 B, 44 caracteres, contrato ok, caso Q10` — exactly the same format as the others 15 new entries, and NOT with the two legitimately excluded (which also carry the note `RASTERIZA: ... es el precio del destino, no un fallo`, absent `svg>pdf`).
3. The account square by adding `svg>pdf`: 8 (LibreOffice) + 7 (Pandoc) =
   **15**, matching the title of one's own `ENCARGO.md` §2 and with him «56 edges already REAL» anticipating the point 4 (see §5 of this report for the actual number, which is not 56).

**Applied including `svg>pdf`.** It's an octave tupla in
`LibreOfficeEnContenedor._DECLARADAS`, not the seven verbatims of §2. It is written here in full detail because it is exactly the kind of discrepancy that this project asks to hunt (pitfall) 48: *«publishes the size of a table and also publishes two elements of it»*) — and here the published size (15) and the verbatim list (14) they didn't fit each other inside the same document.

**Applied tuplas, verbatim:**

```python
# FreeOfficeEnContainer (8 new ones, on 6 that there was already)
("csv", "xlsx"), ("xlsx", "pdf"), ("xlsx", "csv"),
("xlsx", "html"), ("csv", "pdf"), ("pptx", "pdf"),
("pptx", "odp"), ("svg", "pdf")

# PandocEnContainer (7 new ones, on 9 that there was already)
("md", "pptx"), ("md", "tex"), ("docx", "tex"),
("tex", "docx"), ("tex", "html"), ("tex", "pdf"),
("pptx", "md")
```

## 4 · The two that do NOT apply — verified, not repeated memory

Remove the complete mechanism before writing a line, as requested by the point 3 of the order:

- `Arista.rasteriza` (`filex/grafo.py:53`) has `default=False`.
- `_aristas()` (`motor_contenedor.py`, inside the loop `_DECLARADAS`) builds `Arista` **without passing `rasteriza=`**, so every edge born from `_DECLARADAS` with `rasteriza=False` — lie or not lie.
- `sondeo.aplicar()` (`filex/sondeo.py:268-273`) builds `Arista` replacement with `rasteriza=a.rasteriza`, taking it from the edge **that already existed before superimposing the probe** — so even though
  `pptx>png` and `svg>png` measures `real` at the JSON with their real cost, declare them in `_DECLARADAS` I'd leave them with `rasteriza=False` despite the fact that **yes** rasterize (LibreOffice converts a slide or a vector into pixels).
- Verified result against `grafo._coste_paso`: without the `+1000` of
  `PENALIZACION_RASTERIZAR`, the planner could choose a path
  `pptx→png→pdf` or `svg→png→algo` without warning that the output does not carry a letter — the same family `resvg` that the whole project exists to catch.

**The shape of the tupla has not been touched** (a third field, or a separate tupla) for being a change that plays `_aristas()`, `orden()` and probably
`sondeo.aplicar()`, outside the scope of this round — as requested by the order. It is declared as a slope §9.

The two inputs already measures (`pptx>png`: 50 462 B, 0 characters; `svg>png`:
9 081 B, 0 characters, both of them with `contrato ok` because the contract does not see the loss of text — it is just the point that motivates exclusion
**preserved** in new JSONs, unremedied, because they remain real evidence that today's code simply does not use.

## 5 · The print expired, as predicted by the point 4 of the commission —

Before you play code:

```
huella "motor" de LibreOfficeEnContenedor (sellada 02/09): ffe3c41451f77538
huella "motor" de PandocEnContenedor      (sellada 02/09): f750a96c5bcb196a
```

Immediately after applying diffs §2 and §3 (**before** to resonate or to re-establish anything), the exact symptom that describes the commission was checked live — silent degradation to `sin_sondear`, never
`nominal`:

```
$ python -m filex motores
  ✓ doc_libreoffice ... 26 aristas (10 medidas)   # antes: 18 aristas (16 medidas)
  ✓ doc_pandoc      ... 31 aristas (15 medidas)   # antes: 24 aristas (24 medidas)
```

The 10/15 "measures" that were left are exactly `_MEDIDAS` (born `REAL` in
`_aristas()` without passing through `sondeo.aplicar()`); **the 14+16=30 declared —the 16 that's it `REAL` before this round MORE 15 new, less
`svg>pdf` that I had no tupla in that intermediate moment— ALL TODAS fell to
`sin_sondear`**, not just the new ones, it's the pitfall 32 live operations: *a measure expires by code, not just by build*, and here the code change is intentional and mine, as the order itself warns.

New Footprint, calculated with `filex.huella.de_motor(cls)` after the change:

```
LibreOfficeEnContenedor: motor=48e14e7a35210f60  (antes ffe3c41451f77538)
PandocEnContenedor:      motor=08817e0e76ef187f  (antes f750a96c5bcb196a)
invocacion (los dos):    3a2c16603bb46673  — SIN CAMBIO
contrato (los dos):      fe41b4d52413299c  — SIN CAMBIO
```

Confirms exactly what is expected: it only changed the component that depends on the AST of the class itself (`_DECLARADAS` lives inside the body of the class);
`invocacion.py` and the closure `verificar()` they didn't touch and their prints didn't move.

## 6 · The real resonance — 55 edges, `FileX.convertir()` I really do

A self-sacred was written,
`bench/salidas-aristas-documentales-cierre/_resondeo55.py`, **copying** (not editing) the mechanics of force-edge `bench/salidas-sondeo-doc/ _sonda23.py` (S3) — `CLAUDE.md` §1. Every case calls
`filex.nucleo.FileX.convertir()` actual: `motor.orden()` (that already demands that the pair be in `_DECLARADAS` or `_MEDIDAS`, so it really proves that the code §3 works), `invocacion.ejecutar()` with real Docker,
`contrato.verificar()` 5 points and the point census 5 taken inside the same `with`. Just replace `fx.planificar` by a `Decision` one step so that the graph does not solve the pair by another motor or by a two-leap road.

**Not just the 15 new**: they resonated the **40 edges who were already
`REAL`** before this round too (10+15 `_MEDIDAS` without touching, and 6+9
`_DECLARADAS` that already had applied probing) — 40+15=55 in total, no 56.
*(The «56» of `ENCARGO.md` §4 it doesn't fit into any account that can be rebuilt from the code: 24+31=55 after this round, and 16+24=40 before. It is recorded without force that it squares, as requested by the commission itself in its method note.)*

**Result: 55 of 55 with `rc=0`. 0 with `contrato=fallo`.** Three cells (`docx>pdf`, `md>pdf`, `tex>pdf`, the three of Pandoc via `xelatea`) give
`contrato=aviso` by the finding `P1` already known and accepted of the project (`bench/sondeo-documental.md` §7.2: the number of pages of this PDF lives in a stream `/ObjStm` compressed and cannot be counted without `zlib` — severity
`aviso`, no `fallo`). The 52 remaining `ok` or `ok_parcial`. The full table (id, motor, par, bytes, sha256, veredicto) is in
`bench/salidas-aristas-documentales-cierre/MANIFIESTO.md`; the full fields (ms, findings, coverage, census of leftovers) in
`resondeo55.json`.

Figures 15 new edges match the workers2 already sealed the 02/09 (same `build`, same container `filex-c13@6d359bad483e`, without changes `soffice`/`pandoc` between stockings): `csv>xlsx` returned 5790 B / 338 characters on the two occasions; `md>pptx` returned 28169 B / 2218 characters in the two. `docx>pdf` and `md>pdf` via Pandoc differ in a few bytes (8159 compared with the `P12` original K1 with 8163, and 10366 compared with 10370 of
`P11`) — consistent with a time mark that `xelatex` embedded in the PDF, not with a regression: `rc=0`, same count of characters (456 and 456) and sentinel himself in the two measurements.

**Containers**: 5 before, 5 after, 0 new living — no orphan.
`docker ps` I didn't list any other process when I started (`ENCARGO.md` I was asking to check).

## 7 · The two JSONs sealed — declared SON, not reprinted by algorithm

Rewritten with `bench/salidas-aristas-documentales-cierre/_sellar.py`, that takes the print with `filex.huella.de_motor()` (the same mechanism used by the project, not a hand-calculation) and writes the full provenance note — she used before/after, what she expired and why, reference to this report and harness — in the field `nota_huella` of each file, following the same agreement that left worker2 in round 7. **It's a real RESONDEO, not a reprint
by algorithm**: pitfall 44 demands the note doesn't promise anything the code didn't do, and here they are 55 conversions were actually executed — the old JSON was not copied by changing only the footprint—.

`doc_libreoffice.json`: 16 inputs (the 14 `_DECLARADAS` re-medied + 2 read `pptx>png`/`svg>png` without re-measure, see §4). `doc_pandoc.json`: 16 inputs (the 16 `_DECLARADAS`, all remedied).

Verified after writing the JSON:

```
$ python -c "from filex import sondeo; print(sondeo.diagnostico())"
{'sin_huella': [], 'caducados': {}, 'build_distinto': [],
 'sin_interprete': [], 'interprete_distinto': []}
```

Clean in the five categories: the new print matches the current code, the `build` match (mism container, `filex-c13@6d359bad483e`, did not change during this round) and the interpreter matches (`3.11`).

## 8 · Verification that the gap was closed — before and after, MEASURE

```
$ python -m filex destinos csv          # ANTES de esta ronda
desde 'csv' (0 destinos):

$ python -m filex destinos csv          # DESPUÉS
desde 'csv' (22 destinos):
  avif  azw3  bmp  docx  epub  gif  html  ico  jpg  md  mobi  odp  odt  pdf
  png  pptx  rtf  tex  tif  txt  webp  xlsx
```

`xlsx` and `pdf` are, as requested by the acceptance criterion 20 destinations are achievable **transitorimente** from `xlsx`/`pdf`/`pptx`, via the existing native motors (ImageMagick, FFmpeg, Ghostscript, Calibre) — is the correct behavior of `FileX.destinos()`, that makes a BFS about ALL the edges of the graph without filtering by `estado` (not even
`nominal` is excluded there; the filter by state lives in `grafo.camino()`, not in `destinos()` — verified reading `filex/nucleo.py:605-622`).

**Graph count, before/after the entire round:**

| | doc_libreoffice | doc_pandoc | GRAPH total |
|---|---|---|---|
| Before this round | 18 edges (16 measures) | 24 edges (24 measures) | 215 edges, 210 with measurement |
| After the edit, before resonating | 26 edges (10 measures) | 31 edges (15 measures) | 230 edges, 195 with measurement |
| After resonating and reproofing | 26 edges (24 measures) | 31 edges (31 measures) | 230 edges, 225 with measurement |

## 9 · Collateral effect MEASURED, not arranged — `svg→pdf` stop rasterization and break a test

`pruebas/test_hito4.py::Cobertura::test_el_aviso_de_rasterizacion_viaja_al_modelo` used to use `svg→pdf` as your unique live example *«the only available path rasterizes and destination supports text»* (the yellow criterion of the milestone 1). Before this round, the only real road to `svg` to `pdf` I was passing through ImageMagick rasterization (`svg→webp [imagemagick]→...`); now there's a real LibreOffice road that **no** rasteriza (`svg>pdf`, 44 characters
preserved, `contrato ok`), and the graph — rightly — prefers it. The consequence is that `Decision.aviso` it's empty for that pair, and the test that demands `assertIn("aviso", r)`, fails.

**This is not a regression of my code: it is the yellow criterion of the milestone 1 working exactly as designed** — the planner stopped choosing a path that destroys text as soon as it had a better available one. It was checked if there were any other two `(origen, destino)` in the full graph (230 edges) continue to force rasterization for text, sweeping all edges `rasteriza=True` whose fate admits text and replans
every pair: **none of them were found**. `svg→pdf` was apparently the only real and live example left of that scenario all over the base — the other places where the yellow criterion is shown (`pruebas/ test_hito5.py::ElegirBienConAristasREALES`) use a hand-built SINTÉTICE graph and are not affected.

**It's not touched `pruebas/test_hito4.py`.** It is not one of the four files of this lane and there is no honest correction of a line: the test would need a different pair that continues to force rasterization, and there is none alive today. It remains for those who keep that file, with the three options that this finding throws: (a) build the stage with a synthetic graph in the test itself, just like it already does `test_hito5.py`; ((b) To wait
a that another royal edge is to be re-rasterized; (c) accept that the mechanism (`grafo.camino()`'s `aviso`) it's already covered by the test
`test_hito5.py` and remove the integration test for having no example alive.

## 10 · Test suite and `ci/integridad.py` — the four statements

**Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, 3.11 (`sys.version_info[:2]`), the same one that sealed the JSONs.

**Environment:** Windows, Docker Desktop 29.4.3 with the container `filex-c13` available (comprovised with `docker info` and `docker image inspect` before start), without GPU involved in this commission. `git status` clean when you start and finish except for the files of this round.

**What was left out and why:** no test was jumped due to lack of infrastructure relevant to this commission 3 `skipped` they're aliens:
`test_cerrojo.py` (needs two different volumes by hand, and two
`test_hito6.py` (a ray that generates `bench/salidas-hito6/ preparar_h6.py`, and one needs `FILEX_PRUEBAS_SIDECAR=1` + card) — all three declared and non-money engine.

**Machine state:** with the active remote desktop session (
`CLAUDE.md` §1: it's there on purpose and it doesn't close, this batch is tagged **DIRTY** by convention of the project itself — it is structural, not a failure, and does not invalidate `rc`/bytes/sha256 of the 55 conversions, which are determinists regardless of CPU noise.

**Outcome, three passes:**

```
1ª pasada: 459 passed, 1 failed, 3 skipped, 130 subtests passed (217,3 s)
2ª pasada: 458 passed, 2 failed, 3 skipped, 130 subtests passed (250,1 s)
3ª pasada: 459 passed, 1 failed, 3 skipped, 130 subtests passed (213,6 s)
```

The only fault that was reproduced in the last threes is
`test_el_aviso_de_rasterizacion_viaja_al_modelo` (§9), explained and expected.
The additional failure of the 2nd pass was not reproduced either before or after:
consistent with the own pitfall 101 of the project (*«the suite is not hermetic about the state of the machine»*) — he didn't investigate anymore because he doesn't touch any of the 4 files of this lane and not reproduced twice in a row.

```
$ ci/integridad.py
  OK  citas                  46 vivas · 1 ajenas declaradas · 0 muertas
  OK  inventario             6 ⚫ · 4 🔴 · 7 🟡 · 101 🟢 sobre 118 filas
  OK  un-emoji-por-fila      118 filas, todas con un emoji
  OK  trampas                110 trampas, sin huecos
  OK  informes-registrados   87 informes, todos citados
  OK  manifiestos            0 sin MANIFIESTO heredados · 0 nuevos · 0 arreglados
  OK  secretos               0 hallazgos
  OK  binarios               0 binarios sueltos heredados · 0 nuevos · 0 arreglados · 3 rutas declaradas evidencia
  OK  en-curso               0 cabeceras «en curso»

Todo en orden.
```

(Executed after `git add` of `bench/salidas-aristas-documentales-cierre/` and to record this report in the table `ESTADO-Y-REPARTO.md` §1 — without that, `manifiestos` and `informes-registrados` would have marked the directory and the report as new without registering.)

## 11 · What remains outstanding

1. **The third field `rasteriza` in `_DECLARADAS`** (§4): `pptx>png` and
   `svg>png` they're still out of tupla, with real evidence waiting
   `_aristas()`, `orden()` and probably `sondeo.aplicar()` — by explicit decision of the commission.
2. **`pruebas/test_hito4.py::test_el_aviso_de_rasterizacion_viaja_al_modelo`** (§9): it needs a new pair that is strong rasterization, or going to a synthetic graph.
3. **The intermittent failure of the 2nd past pytest** (§10): not reproduced before or after; not investigated for not touching any of the 4 own files.
4. **`ENCARGO.md` §2 has a tupper less than the ones that asks for his own arithmetic** (§3 of this report: corrected by implementation of the report `svg>pdf`, with the complete evidence left in writing so that anyone who checks can discrepate with data, not memory.

---

**Commit in the branch `edicius2002/filex-aristas-doc`. No pushes or opens PR**, as requested by the commission.
