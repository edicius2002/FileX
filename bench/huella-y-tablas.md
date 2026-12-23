# Fingerprinting data tables (N15)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/huella-y-tablas.md)

**Agent X · 2026-08-28 · branch of worktree isolated**

Incargo: Close the **pitfall 49** —*«the closure of the hashea fingerprints the CODE you decide, not the DATA that code reads»*—, understanding first **why** the author of `filex/huella.py` I thought the constants were coming in and Agent V measured that `EXT_FAMILIA` I didn't come in.

Fridges tocquered: `filex/huella.py`, `pruebas/test_sondeo.py`, the field `huella` of the five `filex/sondeo/*.json`, and `bench/salidas-huella/` (arneses and results). **It's not touched `filex/verificador.py`** — and it's not necessary.

---

## 0. What comes out of here, in eight lines

1. **Pitfall 49 EXAGERA, and the docstring of `huella.py` was wrong too:
   neither of us had the border well.** The five tables that the pitfall names **yes, they were in the close**; of the five, **`FIRMAS` and `MARCAS_FTYP` they're already expired** the probing **3 of 5**, of 5 of 5 (§2).
2. **The real border is the SITE OF VALUE, not its type.** A table declared empty (`EXT_FAMILIA = set()`) and populated by a `for` of higher level hasheba **empty**: `_tabla()` I just looked `FunctionDef`, `ClassDef` and
   `Assign` (§2.2).
3. **And there was a SECOND hole that no one had ever looked at in the component
   `motor`:** `HILOS`, `MARGEN_TOPE`, `TIMEOUT_DENTRO`, `_HILO` and function
   `entorno()` they didn't move anything — and `TIMEOUT_DENTRO` is the top running INSIDE of the container, which decides the `rc` of all documentary edge (§3).
4. **One single arrangement closes the two**, and it's the same name lock with another entry. **+196 coverage lines on `verificador.py` and zero new false positives** (§4).
5. **Cost: ×1,25 cold inside the same batch**, ×1,13 the first footprint, no change in hot measurable. **And the ×1,59 against figures D1 it's fake**: this whole batch is going ×1,59 slower (§6).
6. **Validation against history: `2f2fba0` —the commit that fixed
   `EXT_FAMILIA`— moves the new print and NOT moves the old.** This is pitfall 49 reproduced on the actual commit that produced it (§5.1).
7. **REFUTATION OF MY own gain: in the component `motor`, on the 9 rows of real history, old and new give THE SAME veredicto.** That hole is real and **he's never shot himself**: the gain there is preventive, not retrospective, and we have to say so (§5.2).
8. **No need to resonate.** It is slipped — the code measured is the same and it is demonstrated before touching anything; the graph is still in **210 `real`, 5 `nominal`,
   `caducados: {}`** (§7).

---

## 1. Method and confinement

Everything here is calculated **on text and AST**: not an external motor, nor the GPU, nor the corpus. The only two harnesses that touch the project disk (`resellar.py`, `sin_arreglo.py`) write in `filex/sondeo/` and in
`filex/huella.py`, and the second **restoring comparing `sha256`** in a `finally`.
The two of you who measure time work on **disposable directory**, before and after (R21); no file not asked in the root.

**The worktree's corpus came in LFS pointers** (`tipico.png` to 130 B instead 42 855). `git lfs checkout` he fixed it *before* to believe any red — it's the pitfall 34, and it continues to happen in every new worktree.

The test goes on **on the AST**, never on text (tramp 42).

---

## 2. The mechanism, probed in execution — MEASURED

The order asked to understand **why**, not to fix blind
`bench/salidas-huella/censo_alcance.py`: for each table, **mutates a real element of its content in the source and sees if `de_alcance()` it moves**. Nothing to read is deduced `_tabla()`.

### 2.1 The five YES tables were on the close — the pitfall 49 exaggerate

`nombres_alcanzados()` on the `verificador.py` HEAD returns **114 names**, of which **40 are module constants**. Five of the pitfall 49 what he decides is not to be, but what he has done to be:

| Table | on the closing? | How to define | **the probing?** |
|---|:--:|---|:--:|
| `FIRMAS` | yes | verbatim (`FIRMAS = [ … ]`) | **YES** |
| `MARCAS_FTYP` | yes | verbatim (`MARCAS_FTYP = { … }`) | **YES** |
| `EXT_TABULARES` | yes | verbatim | **YES** |
| `EXT_A_FIRMAS` | yes | `= {}` + `for` (lines 398-556) | **NO** |
| `EXT_FAMILIA` | yes | `= set()` + `for` (lines 570-574) | **NO** |
| `EXT_SIN_FIRMA` | yes | `= {}` + `for` (589-615, 617-619) | **NO** |

Positive control in the same batch: mutar `verificar` or `punto1_estado` **yes** caduca. Noise control: **a new non-deciduous comment** (print
`6af6b556299be217` before and after, with the `sha256` crude moving from
`d1b63439d74a` to `c17d1df1990e`), and **play `fidelidad_audio` neither either**.

**So the formulation of the pitfall 49 —*«are module tables, not called»*— it's not the mechanism.** `_tabla()` records `Assign` top level from the first commit; the example of the docstring (`EXT_TABULARES`) what the pitfall got right is the HOW—to fix `EXT_FAMILIA` nothing fell—and what was wrong is the CAUSA, and with it the scope of the settlement.

### 2.2 The Royal Border: the Site of Value

`_tabla()` I'd like to go back to the hospital `arbol.body` and I only recognized `FunctionDef`, `AsyncFunctionDef`,
`ClassDef`, `Assign` and `AnnAssign`. **Any executable upper-level judgment was outside the table, and therefore outside any closure.** In
`verificador.py` it's five, **196 lines**:

| Judgment | Lines | Puebla | see the new closure? |
|---|---:|---|:--:|
| `for` 398-556 | 159 | `EXT_A_FIRMAS` (338 extensions) | yes |
| `for` 570-574 | 5 | `EXT_FAMILIA` (42 extensions) | yes |
| `for` 589-615 | 27 | `EXT_SIN_FIRMA` | yes |
| `for` 617-619 | 3 | pruning `EXT_SIN_FIRMA` | yes |
| `if __name__ …` | 2 | *(no module)* | **no, by the way** |

The `Assign` that it was literally done `EXT_FAMILIA = set()`: identical before and after the V arrangement, because **his content never lived there**.

`invocacion.py` **it doesn't have the problem** —the entire file is overwhelmed—and it does not have a superior executable sentence. It is coherent.

---

## 3. The SECOND hole, that the pitfall 49 did not see — MEASURED

Pitfall 49 he looked only at the component `contrato`. `cadena_de_clase()` you have done the
`ClassDef` and their bases for MRO, so **the constants and module functions that those classes read had the same hole, and worse**: there was no need for a loop here, it was enough to be a constant.

Census (`bench/salidas-huella/censo_motor.py`): top-level names
**referenced by some kind of engine and not hastened**:

| File | Invisible to the footprint |
|---|---|
| `filex/motores.py` | `HILOS` |
| `filex/motor_contenedor.py` | `MARGEN_TOPE`, `TIMEOUT_DENTRO`, `_HILO`, **`entorno()`** |

`TIMEOUT_DENTRO` and `MARGEN_TOPE` fixed the `timeout -k` that runs **inside** of the container — the defense of the §3 of `CLAUDE.md`, *«the top must be INSIDE of the container»*—, and decide `rc` of the 3 documentary edges of each motor.
`entorno()` is a **function**, not a constant: the hole was not even specific to the data.

Positive control, with the footprint **production** reproduced (`bench/salidas-huella/control_motor.py`):

| Mutual Constant | file | old caduca | **new caduca** |
|---|---|:--:|:--:|
| `HILOS` | `motores.py` | **no** | **yes** |
| `MARGEN_TOPE` | `motor_contenedor.py` | **no** | **yes** |
| `TIMEOUT_DENTRO` | `motor_contenedor.py` | **no** | **yes** |
| *(noise control)* a comment on `motores.py` | | no | **no** |

### 3.2 The granularity by motor survives — and we must teach it, not affirm it

The risk of the arrangement is evident: if the closure of each class swallows the file, touching FFmpeg would expire ImageMagick, which is just the defect that the print by class came to avoid. **MEASURED** (`bench/salidas-huella/alcance_por_clase.py`):

| File | top-level names | closing of each engine |
|---|---:|---|
| `motores.py` | 8 | **3** (`Motor`, `HILOS`, the class itself) |
| `motor_contenedor.py` | 17 | **15** |

In `motores.py` **ImageMagick doesn't reach Ghostscript or FFmpeg**: the granularity is intact `motor_contenedor.py` the three documentaries reach almost everything, **but there was no granularity to lose**: all three share `_EnContenedor` all by MRO from the milestone 5, and the two names that are left are the sister classes.

---

## 4. The arrangement, and its justified granularity

Two changes in `filex/huella.py`, none `verificador.py`:

1. **`_tabla()` returns a STAFF of nodes by name**, and enclose each executable verdict of higher than **the module names that MUTA**.
   `_mutados()` is conservative with the same philosophy as `_referidos()`: all
   `Name` context `Store`/`Del`, and everything `X` that receives a method or a subscript. A name of more only adds sensitivity; one of less lets pass a change that decides.
2. **`_clases_de_fichero()` has made the closing from the class name**, not her `ClassDef` misma machinery, another entry.

And a third small piece that is not cosmetic: `_sello()` concatens the nodes of a name **in his order of apparition**, because `EXT_SIN_FIRMA` fills in a loop and rots in the next and **switching the table**. There's test.

### 4.1 Why not the entire file — with number

*Hashear the entire file is the easy answer and it is the bad.* Number (`bench/salidas-huella/granularidad.py`), on `verificador.py`, 5.421 lines:

| Option | names | lines covered | a comment caduca |
|---|---:|---:|---|
| **Fichero entero** | 179 | 5.421 (100 %) | **the 215 edges** |
| Findings **old** | 114 | 3.181 (58,7 %) | 0 |
| **New lock** | **119** | **3.377 (62,3 %)** | **0** |

The settlement **add 196 coverage lines (+6,2 % about the old) and does not add a single false positive**. It's the good half of the balance §2.8: more sensitivity where you decide, zero where it is noise.

### 4.2 What was left out on purpose

A higher-level executable sentence **no module name mutated** the only case in the case is `verificador.py` is
`if __name__ == "__main__": main()`; get him in **I'd like to see the 215 every time the CLI is touched**, it is pure noise. It is declared as the new limit 6.

---

## 5. Validation against the repository's HISTORY — MEASURED

How it validated D1: by going through real commits with `git show` and calculating the print of each version with **the two algorithms** (`bench/salidas-huella/historia.py`).

### 5.1 Component `contrato`: the commit that the pitfall 49 denounced

| commit | `sha256` raw | print **old** | print **NUEVA** | matter |
|---|---|---|---|---|
| `c2f6a59` | `97323bd07ec9` | `7e3e6c6fe4140d26` | `43dede629fe3d884` | Hints 3 and 4 |
| `67320b6` | change | `c18aef206f16668d` ← change | `f91f6866fa876905` ← change | Full sound |
| `9f99cae` | change | `6af6b556299be217` ← change | `2e704b65856e9147` ← change | Fix the probe, move 8 edges |
| **`2f2fba0`** | change | **`6af6b556299be217` = It's not like** | **`5761de1dcf0ab811` ← CAMBIA** | **The V commit that fixed `EXT_FAMILIA`** |

**The row `2f2fba0` is the whole order in a line.** It's the real commit that moved the `punto1` of 3 of the 53 gold standard outputs, and the old algorithm returned the same `6af6b556299b` before and after, the new one moves.

And the noise control has not been lost: in the four rows the `sha256` crude moves more times than the print, and a new comment remains without any loss (§2.1).

### 5.2 REFUTATION OF MY own gain in the component `motor`

The first table I pulled from the component `motor` I said the new algorithm detected changes the old man didn't see in **`2450766`** and in three commits
`motor_contenedor.py`. **It's fake, and the mistake was mine:** that table uses
`de_clase_en_fuente()`, that **does not run through the MRO**, while the production footprint (`cadena_de_clase()`) yes. Reproducing the production footprint on the historical source (`bench/salidas-huella/historia_motor.py`):

| File | history rows | commits where **just the new one** it moves |
|---|---:|---:|
| `filex/motores.py` | 5 | **0** |
| `filex/motor_contenedor.py` | 4 | **0** |

**In the 9 rows the two algorithms give the same verdict.** `2450766` changed
`Motor.sondear`, that is a base class: the old man already took it for MRO.

**Honest conclusion: the component hole `motor` is real — it is demonstrated with mutation §3— but never shot in this story.** Every time you changed a module constant, you also changed some kind of MRO. The gain there is **preventive**, and post it as retrospective would have been exactly what the pitfall 38 call to measure the wrong race and go green.
The gain **retrospective and demonstrated** is the component `contrato`, row
`2f2fba0`.

---

## 6. Cost — MEASURED, and with a methodological correction

First step, against the figures D1 published `deuda-sondeo.md` §2.7 (`bench/salidas-huella/coste.py`, n=9, witnesses `limpia`):

| | D1 | this is a new print | ratio |
|---|---:|---:|---:|
| First footprint of the process | 168,93 ms | 222,61 ms | ×1,32 |
| The 6 engines in cold | 162,04 ms | 257,27 ms | **×1,59** |
| The 6 hot motors | 0,0028 ms | 0,0028 ms | ×1,00 |

**That's him ×1,59 it's fake and it doesn't measure the arrangement.** *Absolute numbers of different tandas are not comparable* (`CLAUDE.md` §3), and with one more agent on the machine mine goes slower **paired inside the same batch**, alternating the two versions — with the `huella.py` HEAD mounted on a package `filex` disposable— (`bench/salidas-huella/coste_pareado.py`, n=9,
witnesses `limpia`):

| | **old** | **new** | ratio |
|---|---:|---:|---:|
| First footprint of the process | 245,82 ms | 277,99 ms | **×1,131** |
| The 6 engines in cold | 257,59 ms | 321,91 ms | **×1,250** (+64,3 ms) |
| The 6 hot motors | 0,0031 ms | 0,0035 ms | ×1,129 |

The **257,59 ms** of the old algorithm compared with the **162,04** of D1 they're test that the whole batch is going ×1,59: **almost all the "cost" of the first table was the machine, not the code.**

Two caveats:

* **The +0,4 μs of the hot is below the floor of the batch** and should not be published as a difference (pitfall 36). What is held: it remains in the order of the microsecond and is paid **once a process**.
* The **+64,3 ms cold** they're a **0,27 %** of a `FileX()` cold (~23,6 (s) and one **8,6 %** from one in hot (~750 ms), once only.

---

## 7. We have to resonate? **NO** — and the test goes before the change

Changing the ALGORITMO changes the value of the print even if the code measured has not changed a letter, so **the five probing files were expired by construction** and they had to be re-selled. That would be indulgence if the code had changed; here, no, and **it is demonstrated before touching anything**:

| | `diagnostico()` |
|---|---|
| **Before my change** | `{"sin_huella": [], "caducados": {}, "build_distinto": []}` |
| With the old algorithm, footprint vs. calculated | **`diferencias()` empty in the five files** |
| **After the re-mark** | `{"sin_huella": [], "caducados": {}, "build_distinto": []}` |

It's the argument `deuda-sondeo.md` §3.3: **the measurements were taken with THIS code, so they're SELLAN, they're not thrown.** The script (`bench/salidas-huella/resellar.py`) **checks that file match and refuses to resell the one who does not comply with it**, saying that we have to resonate.

Resellated by script, with `sha256` before and after (`bench/salidas-huella/resellado.json`); replacement **textual** of each value not to reform 210 edges:

| file | `sha256` before | `sha256` after | `contrato` | `motor` |
|---|---|---|---|---|
| `doc_calibre.json` | `6ddaf432968df306…` | `9b90f564bce5a80f…` | `6af6b556299be217` → `5761de1dcf0ab811` | `3da2baca1ac6a142` → `5ccb326907e06e1e` |
| `doc_libreoffice.json` | `3665baef1ee6c8fb…` | `33bc2c00aa77d3c8…` | same as above | `1bff3e5f4b6bb247` → `ffe3c41451f77538` |
| `doc_pandoc.json` | `bae8f1fe1513e700…` | `7b11eab77a4dd49d…` | same as above | `a456af70d46d7aac` → `f750a96c5bcb196a` |
| `ffmpeg.json` | `918d9722601939b0…` | `d6dae33a8793e55f…` | same as above | `8f6a26c1b2ac3a5f` → `7ae39d39a9f5b509` |
| `imagemagick.json` | `cd6a0d4691f69076…` | `78d8fc7d996c8a48…` | same as above | `9021aa532cdfdc5a` → `277736c49b765989` |

*(That's him `sha256` the files also carry a
`nota_resellado` added in a second step, so the one with the final tree is another:*
`doc_calibre` `8aa31ecc2182225a…`, `doc_libreoffice` `ad857071e6440a21…`,
`doc_pandoc` `4ee7cee92031081f…`, `ffmpeg` `c5c38aa82500bddc…`, `imagemagick`
`7fc148ee95b673d8…`.*)*

**`invocacion` he didn't move** (`3a2c16603bb46673` in the ten cases): this component has the entire file with `normalizar()` and the arrangement doesn't touch.

Each file now carries one `nota_resellado` he says **that was by changing algorithm and not by resonating**. This is pitfall 44: the `nota_huella` which they brought was still true and no longer explained the written values, and who the lawmaker would have deduced a resonance that did not exist.

**The graph, after all:**

```
{"por_estado": {"real": 210, "nominal": 5}, "total": 215,
 "diagnostico": {"sin_huella": [], "caducados": {}, "build_distinto": []}}
```

**Zero minutes of machine.**

---

## 8. The test: 6 fail without the arrangement, 38 pass with him — MEASURED

New class `TablasDeDatos` in `pruebas/test_sondeo.py`, 10 executed with the `huella.py` HEAD placed on the disk and restored by `sha256` in a
`finally` (`bench/salidas-huella/sin_arreglo.py`):

| | under the | **without the settlement** |
|---|---|---|
| `pruebas/test_sondeo.py` | **38 passed** | 32 passed, **6 failed** |

The six that fall without the arrangement:

* `test_tocar_el_BUCLE_que_puebla_la_tabla_SI_caduca_el_sondeo`
* `test_tocar_el_bucle_de_un_DICCIONARIO_tambien_caduca`
* `test_el_ORDEN_de_los_bucles_importa`
* `test_las_seis_tablas_reales_del_verificador_caducan_el_sondeo`
* `test_el_componente_MOTOR_ve_las_constantes_de_MODULO`
* `test_las_constantes_reales_de_los_motores_caducan_su_huella`

The four that pass in both are controls **non-regression** —granularity by motor, the loop of the unsuccessful, the contents of the boards—and they have to pass in the two: they are half the balance.

**A mistake of your own that you have to report.** `test_el_ORDEN_de_los_bucles_importa` I was in the first version **for the wrong reason**: my permutation cut a loop in half, the source didn't compile, `de_alcance()` back
`nocompila:…` and the `assertNotEqual` was the pitfall 38 exactly — two different causes with the same success pin — and that's why it didn't appear on the list of bugs without the arrangement **compiles the two sources with
`ast.parse` before comparison**.

And the requirement of the pitfall 48 —*when you post the size of a table, publish two elements of it*— it's like test, not like phrase:
`test_las_seis_tablas_llevan_su_CONTENIDO_no_solo_su_tamano` checks out two actual elements of each of the six (`.csv`/`.gltf` in `EXT_FAMILIA`,
`.png`/`.mp4` in `EXT_A_FIRMAS`, `.rgb`/`.g4` in `EXT_SIN_FIRMA`,
`.csv`/`.ndjson` in `EXT_TABULARES`, `b"isom"`/`b"avif"` in `MARCAS_FTYP`).

### Complete Suite

**`260 passed, 1 failed, 6 skipped`** in 224 s. We were leaving `251 passed, 6 skipped` and add 10 tests: **261 − 1**.

The bug is `test_hito7.py::ApiDefensas::test_el_asa_llega_al_empezar`, a
**time threshold** (`assertLess(ms, 250)`, myself 417,2). **It's not mine and it's machine noise**: `test_hito7.py` it has not been touched and does not consult the footprint;
isolated, **passes**. This is pitfall 36 with another suit: there is another agent on the machine and that test has the threshold glued to the noise floor. I leave it scored as a foreign slope, not fix it (it is not my file).

---

## 9. What's still missing this print

The six limits of `huella.py` §2.8, with the changes marked:

1. **It's not about CATEGORY.** No change: touching the audio probe continues to expire the image edges. Conscious concession remains.
2. **The closure is STATISTIC.** No changes in nature, **better in scope**: now also enters what a higher-level loop writes
   `getattr`, a work desk built in execution or a `importlib` they're still invisible.
3. **He doesn't see out of it `filex`.** No change **PENDING** that the `build` cover the interpreter and libraries.
4. **He doesn't see the DATA.** **Without change, and it is worth underlining because it is just the confusion that this commission could create:** a written table **in the code** enters from today; `bench/salidas-referencia/referencia.json` and the `corpus/` they're still out and **that doesn't change**. The print is from the code, not from the input data.
5. **A file without a file `huella` applies equally.** No change (Legacy rule)).
6. **NEW: a higher-level executable sentence that does not mutate any module name is still out**, and is deliberate (§4.2). If one of them ever mutates an object **imported**, falls on the limit 3 and no one sees it.

And one that wasn't written and now yes: **the hand-published print keeps it completely overturning** (limit 6 of D1, renumbered here as part of the 5). Remarked by script with `sha256` before and after it is the defense of procedure, not code.

---

## 10. Open items that I leave open

1. **`test_hito7.py::test_el_asa_llega_al_empezar` has the threshold attached to the noise floor** (250 ms declared; 417 measured with another agent on the machine, 3,4 is isolated). It is not my file. **PENDING de otra cast.**
2. **`_mutados()` does not distinguish a mutating method from a consultation.** `X.get(k)` makes the sentence go in just like `X.add(k)`. It is deliberate —conservative — but it means a `for` higher than only LEE one board drags it to the close `verificador.py` it doesn't happen; in a future file it could, and it would be a false positive. **PENDING to measure if you ever bother.**
3. **The component `contrato` still having a single entrance, `verificar()`.** Point 5 lives within conversion, not of `verificar()`; if at some point
   `nucleo.py` decides part of the verdict, the print will not see. **PENDING**, and it's not mine (`nucleo.py` it's Agent Y's).

---

## 11. Propositions of pitfalls `CLAUDE.md` — **NOT APPLIED**

Rank 58-61, groupings to fit.

> **58. A pitfall can close the HOW and err the CAUS, and then its arrangement is short — MEASURED** (`bench/huella-y-tablas.md` §2). Pitfall 49 reported that *«`EXT_A_FIRMAS`, `EXT_FAMILIA`, `EXT_SIN_FIRMA`, `FIRMAS` and
> `MARCAS_FTYP` are module tables, not called»*, and the fact was true:
> fixed `EXT_FAMILIA` moved 3 of the 53 without a rim of a rim
> **the five were at the close**, and **`FIRMAS`, `MARCAS_FTYP` and
> `EXT_TABULARES` yes, they did**: the hole was **3 of 5**. The border was not "tabla contra llamada" but rather "tabla contra llamamiento" **the SITE OF VALUE**: a table declared empty and populated by a `for` he'd have been empty, whoever'd arranged *«that the tables enter»* I would have written code for a problem that did not exist and **I would have left the one who did**. **Before I set a pitfall
> others, reproduces its measure and probes its mechanism: the fact does not imply the cause.** Choral of the same site: **the correct arrangement appeared in a SECOND component that the pitfall did not look** —`HILOS`, `MARGEN_TOPE`,
> `TIMEOUT_DENTRO` and `entorno()` they had the same hole in the engine print, and `TIMEOUT_DENTRO` it's the top that runs inside the container.
>
> **59. A ratio against a figure published in another report measures two machines, not two codes — MEASURED** (same as above §6). The new print gave **257,27 ms** compared with the **162,04** published D1: **×1,59**, and seemed to be the cost of the arrangement.
> Measured **paired inside the same batch**, the algorithm **old** returned
> **257,59 ms** in this machine: the actual cost is **×1,25**, and the rest was the batch §3 —*absolute figures of different tandas are not comparable*— applied to the case that most invites to step: **when you compare your version with a historical figure, measure the historical version in your batch, or don't post the ratio.**
>
> **60. A STD test can happen because the source DO NOT COMPILATE — MEASURED** (same as above §8). `test_el_ORDEN_de_los_bucles_importa` I was commuting two loops cutting one in half; the source was not compiling, `de_alcance()` returned its degradation value `nocompila:<sha>` —different from any print valid by design—and the `assertNotEqual` **it was green with the arrangement and without it**. It was discovered just because it didn't appear on the list of expected failures
> pitfall 38 on the harness of the footprint and the 42 a level below: **any test that compares prints from two sources has to check that the two COMPILANs before comparing them** — the path of degradation of a well-written module is also a path of false pass.
>
> **61. A change of trace ALGORITMO decodes everything sealed without the measured code changed, and the difference is shown BEFORE touching anything — MEASURED** (same as above §7). Rechecking the five probing files is legitimate here and would be indulgence in the opposite case, and the only thing that separates the two things is a check that needs to be done **with the old algorithm, before writing**: if the saved print matches the previous algorithm
> calculates on the tree now, the code measured is the same and is calculated **sella**;
> if not, that file was already expired and you have to **resonate**. The script checks it by file and refuses to re-check the one that does not comply. With that, changing the algorithm cost **0 minutes machine** and the graph continued **210 `real`, 5 `nominal`**. And he's accompanied, because if he doesn't cheat 44 bite: **a
> `nota_huella` that is still true can stop explaining the values that you have next to**, so the reprint leaves written that it was by algorithm and not by resonating.

---

## 12. Reproduce

All from the root of the repository, without GPU and without external motors:

```
python bench/salidas-huella/censo_alcance.py      # el mecanismo (sec.2)
python bench/salidas-huella/censo_motor.py        # el segundo agujero (sec.3)
python bench/salidas-huella/alcance_por_clase.py  # la granularidad (sec.3.2)
python bench/salidas-huella/control_motor.py      # control positivo (sec.3)
python bench/salidas-huella/historia.py           # historia, contrato (sec.5.1)
python bench/salidas-huella/historia_motor.py     # la refutacion (sec.5.2)
python bench/salidas-huella/granularidad.py       # la tabla de opciones (sec.4.1)
python bench/salidas-huella/coste_pareado.py      # el coste real (sec.6)
python bench/salidas-huella/resellar.py --comprobar   # sin escribir
python bench/salidas-huella/estado.py             # diagnostico() (sec.7)
python bench/salidas-huella/grafo.py              # 210 real, 5 nominal
python bench/salidas-huella/sin_arreglo.py        # las 6 que fallan (sec.8)
python -m pytest pruebas/test_sondeo.py -q        # 38 passed
```

`censo_alcance.py`, `historia*.py`, `granularidad.py`, `control_motor.py` and
`resellar.py` load `HEAD:filex/huella.py` in `_huella_head.py`, which is a regenerable time and is not versioned.
