# Windows runner logs and failure modes across five modules

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/ci-windows-trazas.md)

**worker13, IC lane, round 13 · 03/09/2026 · branch `filex-ci-windows-trazas`**

`ci/windows-hosted-apto.json` I declared, with an honesty that we must keep, **count without cause**: five modules with "N of M faults — PENDING de trace, motif unverified" **against his real traceback, measured in the runner**, and the result reproduces the pattern
`C42` on Linux: **what seemed to be five causes are two mechanisms**, one environment and another **of product**.

| | Before (33788937291) | Now (33827476219) |
|---|---|---|
| Suitable modules | 13 of 18 | **14 of 18** |
| Verified cause failures | 1 of 5 rows, and **was fake** | **4 of 5** |
| `test_cerrojo` | 9 faults, PENDING | **1 failure**, product failure F1 |
| `test_hito1` | 4 faults, PENDING | **3 failures**, product failure F1 |
| `test_watcher_n` | 4 faults, PENDING | **APTO** (0 failures, 8 honest steps) |
| `test_hito7` | 16 CONFIRMADO: Docker» | **16 failures**, F1 — **the previous cause is REFUTED** |
| `test_hito4` | 3 faults, PENDING | **3 flaws, purposely** (§7) |

---

## 0 · The five statements

The project requires four (pitfalls) 94 and 101) and the order adds the fifth:

1. **Interpreter.** Everything about here, **Python 3.11.9 of `actions/setup-python@v7` on `win32`**. Local control of the instrument, `3.11.9` of
   `D:\Work\research\FileX\.venv-mcp-filex` — the same version, and still
   **other machine**, that is just the point of the pitfall 104.
2. **Environment.** `windows-latest` hosted by GitHub. `magick` 7.1.2-Q16-HDRI
   **present**; `gswin64c`, `ffmpeg`, `ffprobe`, `tesseract`, `nvidia-smi`
   **absent**; `docker` present, living devil, **0 images**; `corpus/` in
   **Git LFS pointers** (`lfs: false` in the *checkout*); `%TEMP%` =
   `C:\Users\RUNNER~1\AppData\Local\Temp` (**short name 8.3**), `USERNAME` =
   `runneradmin`, repository in `D:\a\FileX\FileX`.
3. **What was left out of it.** `test_hito4` (§7), the GPU (not the toco: there is another lane measuring with the card), and the arrangement of F1 (§3.4: the file is of two branches without merging).
4. **Machine state.** Irrelevant for the runner figures—every execution is a new MV—and **that's a lead on this lane**, not a carelessness: the three executions give the same counts for the same code.
   Local control ran with the quiet machine.
5. **What execution backs each row.** It is written in each row and in the same
   `ci/windows-hosted-apto.json`. Three are: **33826410849** (traces of the initial state), **33827215958** (the one who **refuted** my first hypothesis) and
   **33827476219** (the one that freezes).

---

## 1 · The first instrument: the count does not separate causes

`ci/sonda_windows_hosted.py` med `failures=N` with a regular expression and threw the rest. **«9 of 24 flaws” exactly has the same paint coming from a absent engine, a LFS pointer, a Windows route or a product failure**, and the four remedies are different: it is the pitfall 25 up to the harness level.

What was added to it — **MEASURED**, run 33826410849:

* **Blocks Parseo `FAIL:`/`ERROR:`** of `unittest -v`, with the name of the test and its complete traceback, on the JSON and by screen. Verified against a real output before spending a runner: **3 of 3 blocks, with a subtest between them** (subtests come out like `test (…) (ruta='x.txt')`, and without that the two cells of `OraculoTemporalN9` they would have left without a name).
* **Fully complete Volcated** from the output of each module to `--logs/<modulo>.log`,
  **including those who fail and those who hang**. Pitfall 103 paid for channeling `tail` just the output of the case that failed: *a harness that discards the output of the faulted case has measured and has not learned.*
* In the *workflow*, `upload-artifact` with **`always()`**: a probe that scrambles in half can't take what's already measured.

**Harvest: 36 traces** where there were five numbers before, and a control that matters—the execution 33826410849 reproduces **exactly** the five counts of the 33788937291 (9/4/3/16/4)—, so the traces describe the same phenomenon as the frozen file, not another.

---

## 2 · The 36 traces, distributed

| Mechanism | Trace | Modules |
|---|---|---|
| **A — product failure F1** (§3) | **28** | `test_cerrojo` 9/9, `test_hito7` 16/16, `test_hito1` 3/4 |
| **B — Git LFS Pointer** (§4) | **5** | `test_watcher_n` 4/4, `test_hito1` 1/4 |
| Out of reach | 3 | `test_hito4` |

**Two mechanisms, not five causes.** It's the same way that `C42` found in Linux — ten modules, two mechanisms — and only read the trace.

---

## 3 · Mechanism A: `Confinamiento` it doesn't solve its roots — **PRODUCT FAILURE**

### 3.1 · The first hypothesis, and its rebuttal

The trace of `test_watcher_n` I printed the track without wanting:

```
Huella(ruta='C:\\Users\\RUNNER~1\\AppData\\Local\\Temp\\prueba-n5v-mwxome9m\\ent\\medio.wav', ...)
```

`RUNNER~1` is a **short name 8.3**, and the project already has the written lesson for another resource: the pitfall 33 measured that *«`normcase(abspath)` DO NOT identify a destination: the short name 8.3 which generates Windows gave two owners of the same file»*, and that's why `filex/cerrojo.py` uses `realpath`. `Confinamiento._preparar` normalizes its roots with `normcase(normpath(abspath(r)))` — **without `realpath`**—
while `_resolver_sin_ecualizar` validates the route **RESUELTA** (R7). Obvious hypothesis: *«root in 8.3 close the white list; pass it and enter»*.

**False, and I rebutted my own negative control** (33827215958):

```
"puede_leer_con_raiz_TAL_CUAL": false,
"puede_leer_con_raiz_RESUELTA": false,      ← el control decía que no
"control_positivo_raiz_larga_del_repo": true,
"veredicto": "el 8.3 NO explica el fallo: mirar otra cosa"
```

A trace is a track, **not a mechanism** (pitfall 36), and the fact does not imply the cause (pitfall 58). Without that negative control, he would have published a statement that sounds good, quotes the right pitfall and **it's wrong**.

### 3.2 · The good statement, with the three cells

A third cell was missing: the root **and** the route, the two solved, with her (33827476219, `c1_nombre_corto`) — **MEASURED**:

| Root | Route requested | Result | Where he dies |
|---|---|---|---|
| 8.3 | 8.3 | **DENIED** | `confinamiento.py:242`, the `_dentro` of the route **resolved** |
| resolved | 8.3 | **DENIED** | before: the lexicon preaching R1, which compares the route **such as** |
| resolved | resolved | **PERMITIDO** | — |
| long (`D:\a\FileX\FileX\bench\...`) | long | **PERMITIDO** | positive control |

**F1: `Confinamiento` keeps its roots in A single form, and validates against DOS.** The Lexicon Preaching R1 —that runs before `realpath` on purpose, because `realpath` is a DoS vector (R17)— compare the route **unsolved**;
the second check compares **resolved**. Exactly, which should not be overstated:

* **A root registered in its form 8.3 it's unfeasible**: the request 8.3 dies in the second check and the petition resolved dies in the first.
  None of the two ways to ask passes the two checks.
* **A determined registered root serves, but only for resolute requests** — and whoever uses it doesn't control the way the route gets it.

And that's just what he does `tempfile.mkdtemp()` in this runner: returns the form 8.3, and the tests use it as for both things.

### 3.3 · Why it is from the product and not from the harness

* The root that passes is **legitimate**: an absolute route to a directory that exists, which returns `tempfile.mkdtemp()`. No contract
  `Confinamiento` ask for a canonical route.
* **Falls closing**: denies more, never less. **It's not a security hole**; is a “no” where he played a “yes”. Severity: usability.
* It would happen to a user whose `%TEMP%` whatever 8.3, or anyone who invokes FileX with a root that contains a short component — which is normal when the route comes from `%TEMP%` of a long-named account.
* **In the project machine you can not see**: there `%TEMP%` is
  `C:\Users\krato\AppData\Local\Temp`, long, and the three cells give `true` (local control, §6). He uncovered it **enter the code into another Windows**, which is the same type of positive control as the pitfall 105 got a second Python in the matrix.

### 3.4 · What I haven't done, and who it is

**I don't.** `filex/confinamiento.py` is of two branches without merging (`edicius2002/filex-suelo-y-mcp` and `edicius2002/filex-fate-completo`), and the order puts it out **it's not a line arrangement**: solve the roots dry would break the lexicon side of R1, which needs to compare the route as it seems correct — to keep **both** shapes of each root and
validate each check against yours— **is unmeasured: PENDING**, and with it you have to measure also what makes it to the cost of R1 (pitfall 28 he already measured that the asymmetry between "prohibited" and "no" is of ×20,6).

---

## 4 · Mechanism B: the Git LFS pointer, and a `skipUnless` that he did not protect

**MEASURED** (33827476219, `c2_lfs`): with `actions/checkout` to `lfs: false`,
`tipico.png` weighing **130 B**, `tipico.jpg` **130 B**, `trivial.wav` **131 B** and
`habla_jfk.flac` **132 B**, the four with header
`version https://git-lfs.github.com/spec/`. `corpus/datos/patologico_bom.csv` (88 B) **he's not in LFS** and it's real.

The `lfs: false` **it's right and it's not touching**: the corpus 254 MB against a quota 1 GB of bandwidth per month (§103 the missing thing is the guards.

### 4.1 · `test_watcher_n` — 4 red and **2 green** of the same mechanism

The four reds are arithmetic: `trivial.wav` he's a pointer 131 B, cut it in half gives the **65 B** that appeared literally in the plot,
`_coherencia_declarada` returns `sin_declaracion` instead of `completo`, and the
`Vigilante` matures a file in mid.

And there's a **second half that no one had looked at**: `test_riff_de_relleno_no_es_un_incompleto` and `test_un_wav_entero_no_se_aplaza` **they were in green** with the pointer, because a pointer is `sin_declaracion` look what you look at. A green for the wrong reason is worse than a red (pitfalls) 60 and 109), so they also carry guard. `CerrojoPosix` use the PNG **like a blob someone has open**, no
as an image: there a pointer serves, and **he's not wearing a guard**. *The guard gets on the ACTIVE, not by class.*

**Outcome, MEASURED: `test_watcher_n` to APT** — 19 cumshot, 8 honest steps, 0 failures.

### 4.2 · `test_hito1` — the guard who named his cause and did not protect it

```python
if not os.path.isfile(ent):
    self.skipTest("falta el corpus")
```

Is the **pitfall 107 exactly**: a pointer 130 B *exists*, so the condition is not fulfilled, the test is not jumped, and `magick` returns
`el_motor_rechazo_la_conversion`. Changed to check **head**, which is accurate and does not need a threshold. (The project already had the pattern by size in
`test_a7_ciego`; no need to choose a threshold.)

### 4.3 · A notice about what these guards YES and DO NOT explain

**The 8 new guards `test_cerrojo` lower their count 9 to 1, and that doesn't mean that 8 of the 9 reds were from LFS.** In today's runner **the 9 are F1**: the resolution of routes occurs *before* to invoke the engine, so the conversion does not even look at the file. What the savers do is to remove the tests that **in this environment cannot be measured from any
way** —require a real PNG unavailable on runners with `lfs:
false` — leaving the module failure pointing to **one** cause. To say “eran 8 of LFS” would be to make, within this report, just the error that came to fix.

That the second layer exists **it's not deduction**: the probe measures it apart (C5, 33827476219). With the root and route already resolved — skipping F1— the conversion of the PNG of the corpus comes to the motor and returns
`ok: false, motivo: "el_motor_rechazo_la_conversion"` on an entrance
**130 B**. The two layers are real and independent.

---

## 5 · `test_hito7`: the only cause anyone had written, and it's **FALSE**

The frozen file said:

> `"test_hito7": "16 de 42 fallos -- CONFIRMADO: el demonio Docker responde ('docker: presente') pero no está ninguna imagen del proyecto (filex-c13, ghcr.io/c4illin/convertx:latest); mismo mecanismo que C42 en ubuntu-latest"`

**FUTADO, by two tracks** (33826410849 and 33827476219):

1. **The full output of the 42 tests of `test_hito7` he doesn't mention Docker or
   once.** `grep -in "docker\|contenedor\|convertx\|filex-c13"` on
   `logs-33826410849/test_hito7.log` → **0 lines**. Instead, `ruta no accesible` it appears **6 times** and `RUNNER~1`, **2**.
2. **The 16 flawing tests are in classes that build your FileX with
   `fx_de([mkdtemp()])`** — the 16 calls `fx_de` the module pass a temporary directory as a root F1, and F1 shoot before no engine, in container or not, enters the scene.

**What is true is the ENTORNEY**: `docker images` returns **0 images** (measured), and that's why the three engines in container are absent for the right reason. The error was not the data: it was **attribute it to the wrong module** reading the "Package Imports and CLI Boosts" step instead of the module's layout 36 —a plausible explanation is not a mechanism—and **the
word «CONFIRMADO» made it undisputed**. A `PENDIENTE` honest would have cost less than this `CONFIRMADO`.

---

## 6 · The instrument, controlled in the two machines

`bench/salidas-ci-windows-trazas/sonda_causa_windows.py` was also run on the project machine, and **you have to give the opposite**: `tempdir_es_nombre_corto:
false`, all three C1 cells set to `true`, `es_puntero_lfs: false` in all four files, and C5 returning `ok: true` on an input of **42 855 B**. A probe that would respond the same in two different environments would be broken, and that check costs a line (pitfall) 66).

---

## 7 · What's left out, and why

* **`test_hito4` (3 of 31): PENDING on purpose.** The branch without merging
  `edicius2002/filex-suelo-y-mcp` **modifies `pruebas/test_hito4.py`**;
  sorting it now would be to measure a file that is about to change —`logs-33827476219/test_hito4.log`, and the names are
  `NoBloquear.test_el_trabajo_se_persiste_en_disco`,
  `NoBloquear.test_la_salida_preexistente_no_cuelga` and
  `Respuestas.test_inspect_esta_exento_del_presupuesto_pero_no_del_confinamiento`— for those who take it back **after** the third smells like a F1 by name, and **smell is not measuring**.
* **The settlement F1** (§3.4), by owner and for lack of measure.
* **If other APTOS modules are green for the wrong reason.**
  `test_watcher_n` had **two** fake greens by LFS pointers; nothing says it's the only module with that problem, and auditing the 14 aptos is a separate order. **PENDING**, and declared.

---

## 8 · Method: how the runner was shot, and what to know

`workflow_dispatch` requires that the file exist in the **branch by default** — worker4 measured it with two calls to the API (`HTTP 404: not found on the default branch`)—. `.github/workflows/windows-tests.yml` it's already in `main`, so you can shoot; **but the runner runs the file of the `ref` that he's got a problem**, and a probe that only exists on a local disk cannot be measured in a runner.

For the three measures I pushed a branch **disposable**,
`tmp-medicion-w13-trazas`, I shot her and **I erased it when I finished**. The delivery branch, `filex-ci-windows-trazas`, **has not been pushed and there is no PR**, as the order is requested. It is said because it is an action on the remote and the binding has the right to know it: without it, “send it in the runner” and “don’t push” cannot be fulfilled at once.

A tip finding of the way: the **`pre-push` did his job** and he stopped the second push because `bench/salidas-ci-windows-trazas` I didn't have her yet
`MANIFIESTO.md`. That flirt is not decorative.

---

## 9 · For inventory (not toco `ESTADO-Y-REPARTO.md`)

1. **Register this report.** `ci/integridad.py` demands that everything `bench/*.md` figure `ESTADO-Y-REPARTO.md`, so **the check
   `informes-registrados` frying `bench/ci-windows-trazas.md` I'm not quoted there**. I don't add it: the file is the Consolidator. It's the only red check `ci/integridad.py` in this branch (§10).
2. **Open row F1**, product failure §3: `Confinamiento` does not solve its roots. Natural dream: who merges `filex/confinamiento.py`.
   Under the arrangement, three modules (`test_cerrojo`, `test_hito1`, `test_hito7`) they stop having cause of environment, though **no** automatically pass to suitable (§4.3: the second layer, the corpus, follows).
3. **`test_hito4` it is retaken after merging `edicius2002/filex-suelo-y-mcp`.**
4. The row of `bench/ci-windows-hosted.md` (worker4) remains valid in everything except for the reason for `test_hito7`, that this report relies on two tracks.
5. **New pitfall, written here and not glued in `CLAUDE.md`** — the coordinator owns that file. Two workers appending at the same time could overwrite each other. If approved, it goes **at the end**, as the rule rules:

   > **111. A `CONFIRMADO` you can go out looking at the step next to the line instead of the layout of the module, and then it's worth less than one `PENDIENTE` — MEASURED on 03/09** (`bench/ci-windows-trazas.md` §5). `ci/windows-hosted-apto.json` declared four rows `PENDIENTE` and **a** `CONFIRMADO`: *«`test_hito7`:
   > the Devil Docker responds but there is no image»*. The environmental data was **true** —`docker images` returns 0— and attribution
   > **false**: the 42 module testing **they don't mention Docker once** in its full output (`grep -i`, 0 lines), and 16 which fails do so by a product failure that shoots before any engine. It was written reading the log of the step “The pack imports and the CLI starts”, which was **next**.
   > **Asymmetry is expensive**: the four `PENDIENTE` they invited to look and the
   > `CONFIRMADO` I was inviting not to look, so the only reason written was the only one that nobody was going to check 36 —a plausible explanation is not a mechanism—with the aggravating of a label that discourages the check. **A motive is written with the trace of the subject in front, or left in `PENDIENTE`.** And his positive corollary, from the same report: the hypothesis that replaced it — "the root in the 8.3 close the white list»—
   > I quoted the right pitfall (the right pitfall) 33), sounded good and **was also fake**; the invalidated **negative control within the probe itself**, you said `false` where the hypothesis demanded `true`. **All cause probe carries the cell inside that would refract it.**

---

## 10 · Verification

* **The three modules touched**, in the project machine with
  `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` (win32, 3.11.9), royal corpus and Docker: **78 tests · OK · 1 jumped** — new guards are **innocuous where the asset is**, that's half that no runner can check.
* **Complete suite on this machine: `1 failed · 458 passed · 4 skipped · 130 subtests` in 293,92 s**, and **the red is not mine** — is the **fourth statement** of the pitfall 101, the status of the machine:

  * The bug is `test_hito7.py::ApiDefensas::test_cuerpo_demasiado_grande`, who dies in a `ConnectionResetError` of `urllib` against your own HTTP test server.
  * **My branch doesn't touch that code**: `git diff --stat main..HEAD -- filex/ pruebas/test_hito7.py` returns **0 lines**. Pitfall 101 just ask for this —*before blaming the change, check if the change touched code*— and here it turns “the worker13” into impossible.
  * **Procedural reproduction, 3 of 3 green**: `pytest -k ApiDefensas` gives
    **13 passed** in 3,09 s / 3,43 s / 3,02 s.
  * And the state of the machine explains: the batch lasted **293,92 compared with the ~165 s** of the base line `CLAUDE.md` (**×1,78**), with **another session running `pytest pruebas/`** and the GPU lane with `b26_borde.py` on top of the top.
    It's the same way as the pitfall 101 already: 2 red to ×3,4 of duration with the machine loaded, 15 green in three passes with the quiet machine, without a line of difference in the code.
  * **What is mine is green**: the three modules I touched —
    `test_cerrojo`, `test_hito1`, `test_watcher_n`— give **78 tests, OK, 1 jumped**, and the 8 new guards step **zero** times here, which is test that they are harmless where the asset is.

  *(Method note paid on the way: my first two attempts overlapped with each other because of me and the first one gave a `F`. Before I blamed the guards I looked who was alive by line of orders — trapdoor 31—, and the process that most CPU spent was not mine: it was `b26_borde.py` killing it "to clean" would have thrown a GPU slate from outside.)*
* **`ci/integridad.py`**: everything in green except `informes-registrados`, by §9.1.
* **Runner**: run **33827476219**, `success`, 18 modules, **14 apts · 331 tests · 67 steps · 10,8 s · 0 hung**.
