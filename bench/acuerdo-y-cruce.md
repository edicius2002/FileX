# Round 7 · Agreement checks, probe refreshes and issues C43, C20 and C23

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/acuerdo-y-cruce.md)

**Batch:** worker2, CPU/Docker lane. **Branch:** `edicius2002/filex-cpu`. **Environment:** Windows 10, without GPU; venvs en `D:\Work\research\FileX\` (the *worktree* does not bring any. Docker Desktop raised throughout the batch. **Machine loaded**, as the order was on: 24-28 simultaneous Python and CPU processes between 63 % and 96 % in the samples taken (declared in each measurement sensitive to the clock).

**Order followed, as requested by the order:** first the interaction of `C43` (§1, is a design correction, not a measure that depends on `C20`/`C23`), later `C20` (§2) and `C23` (§3) —that do not touch any module that decides edges, and **the resonating at the end** (§4), one time.

---

## 0. Notice of N30

It didn't come red in any of the **two** complete cumshots of the suite (§5). If I had gone out, on my own order, it wasn't mine and it wasn't touching.

---

## 1. Interaction `C43` ↔ resonating — check, and corrected before resonating

### 1.1 Risk, as the commission put it

`C43` (round 5) the marking was declared by the sealing interpreter and refused to compare between different interpreters. The sealing of this round is made with `.venv-mcp-filex` —**3.11.9, Windows**—; CI runner runs **3.11 about Linux**. The order asked to check, not deduce, if today's sealing is "not comparable" to the runner.

### 1.2 MEASURED: the exact version of the IC, and why the design `C43` (round 5) I was wrong

```
$ gh run view <última ejecución de suite.yml> --log | grep "Successfully set up CPython"
Successfully set up CPython (3.11.16)
```

`.venv-mcp-filex` is **3.11.9**. Implementation of the `C43` in the round 5 used to use
`platform.python_version()` complete — the triple-major.mere.parche—because the pitfall had been measured 105 (3.11.9 compared with 3.14.4, **two different MENORES**). With that implementation, sealing with 3.11.9 and compare in the runner (3.11.16) declares **`interprete_distinto` always**, in each IC execution, although the code measures exactly the same: the very arrangement of the `C43` I would have blocked the merger that came to protect.

**Empirically verified that the defect was real** with the test that already existed (§1.4 detail the broken test finding that this uncovered).

### 1.3 The arrangement: lower granularity to greater

`filex/huella.py::interprete_actual()` changes from `platform.python_version()` to
`"%d.%d" % sys.version_info[:2]`. Reasons, the two measures where it could be:

- **Coincides with what the IC itself commits to maintaining**: `.github/workflows/suite.yml` fixed `python: ['3.11']` in its matrix, not an exact patch — the major granularity.meor is the one that the YA project declares stable, the one in the patch NO (changes alone with the cache of
  `actions/setup-python`, without this repository controlling it).
- **Keep protecting the pitfall 105 actual**: 3.11 and 3.14 continue to be declared different.

**What could not be measured, and declared PENDING instead of assuming it:** if `ast.dump` can differ between two patches of the same minor (3.11.9 compared with 3.11.16). A second interpreter was attempted 3.11.x on this machine to measure it with positive control, as the pitfall asks 61: **CPython 3.11 no longer publishes binary Windows** (`https://www.python.org/ftp/python/3.11.16/`
just bring it `.tar.xz`/`.tgz`, source code — MEASURED, the request to the index confirms it), and compile it from source to source WSL2 I was out of reach for this round, which I **yes** it was checked: reading the `ast.py` that brings the installation 3.11.9 (`grep` on the module), **there is no branch conditioned to `sys.platform` or `os.name`** in `dump()`/`parse()` — the platform should not enter the result for the same interpreter
patches of the same minor remains as reasoning supported by CPython policy (without new features in maintenance versions), **not as a measure with two real interpreters**.

### 1.4 A tip find: my own round test 5 never protected anything

When verifying the settlement, `pruebas/test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_es_no_comparable_bajo_este_interprete` —the test that I wrote myself in the round 5 to exactly shield this case— **always passed, even before the granularity arrangement**, cause: he called
`sondeo.aplicar(m.nombre, m.build, ...)` on a `cls()` newly created, and `Motor.build` is a
`@property` which depends on `ruta`/`version`, that only fills `sondear()`. No sondear, `m.build` worth the peeled name (`"imagemagick"`), never matches the `build` saved (`"imagemagick 7.1.2-21"`), and `sondeo.aplicar()` stops in the guard `build` **before even compare the interpreter**. Fixed calling `m.sondear()` really — the route they use `motores.py`/`motor_contenedor.py` in production—with that, **MEASURED BEFORE THE
granularity arrangement, the five engines fell into `interprete_distinto`**, confirming the risk with the correct test instead of one that had never exercised it.

**This is why the order of the order matters so much**: without correcting this BEFORE resonating, it would have sealed the five files with the old granularity (the full triple) and would have required resonating a second time only to fix the field `interprete`.

---

## 2. `C20` — the agreement `spa`/`eng` outside Ghostscript: VALIDADO y REFUTED

**Written correction `bench/contrato-quinto-punto.md` §6.3** (tachada and signed, without rewriting the text P3).

### 2.1 Method

Tesseract 5.5.0 **stadalone** inside `filex-c13` (not the Tesseract compiled inside
`gswin64c.exe`: process, binary and build different from the original measurement). `--psm 3`. Eight documents: the four legacies (without tilds) plus `escaneado_d4`/`d4a`/`d4c`/`d4e` (spanish with tildes — the vocabulary that requested the order = `difflib.SequenceMatcher(None, spa, eng).ratio()`. Truth = accentuated CER (`bench/scripts/ocr_eval.py::norm_acentos`) against the reference of each document.

| Document | dpi | agreement `spa`/`eng` | CER `spa` | CER `eng` |
|---|---:|---:|---:|---:|
| `patologico_escaneado` | 200 | 1,000 | 0,00 % | 0,00 % |
| `escaneado_d1` | 150 | 1,000 | 0,00 % | 0,00 % |
| `escaneado_d2` | 100 | 0,983 | 30,38 % | 27,85 % |
| `escaneado_d3` | 100 | **1,000** | **100,00 %** | **100,00 %** |
| `escaneado_d4a` | 200 | **0,735** | **0,17 %** | 7,05 % |
| `escaneado_d4c` | 200 | **0,542** | **1,68 %** | 10,91 % |
| `escaneado_d4` | 200 | 0,312 | 50,34 % | 59,06 % |
| `escaneado_d4e` | 200 | **1,000** | **100,00 %** | **100,00 %** |

### 2.2 Separation 16/16 DO NOT reproduce — two mechanisms, the two diagnosed

**Pitfall of silence.** `d3` and `d4e` give **0 characters in the two past** with `--psm 3`. Two empty chains are identical for `difflib` (`ratio()==1.000`): the agreement says “perfect” on a real CER 100 %. Confirmed that the mechanism is the `--psm`, not the document: with `--psm 6` or `11` the same `d3` **stop being silent** and it happens to hallucinate (`psm6_d3_spa.txt`, 151 B
noise; `psm11_d3_spa.txt`, 249 B) — the same way as `CLAUDE.md` already documents for another engine (*«silence and hallucination are the same engine with different segmentation mode»*, pitfall 25). He didn't sweep `--psm` in depth: doing it here would have been varying two questions at a time (pitfall 78 applied to the harness itself).

**Language pitfall in accentuated vocabulary.** `d4a` recognizes almost perfectly (CER) `spa` = 0,17 %) and the agreement gives 0,735 — below the threshold 0,80 —, because `eng` it doesn't fail because of the absence of tilds: **substitute for incorrect letters** for accented glyphs (comproved by reading the two side-by-side outputs: `ó`→`é`, `ñ`→`N`/`fh`…), not only omits them. Proven that it is not a matter
standardization: neither retaining diacritics (NFCs) nor discarding them (NFKD blind) go up the agreement `d4a` above 0,73.

### 2.3 Decision: DO NOT enter as a rule, nor informative — in this way

Demonstrable half rule is worth more than an entire rule calibrated to eye (tramp) 87): with
`escaneado_d4` and the four legacy the pattern is held; with the full family, **two out of eight documents give a false reading** (a `bueno` marked `ruido`, two `ruido` marked `bueno`).
Two guards are missing — minimum length of time (as `P9_TOKENS_MIN`) and a comparison that does not penalize substitutions of a single accented character—and to remedi with them puts is a new commission, not a continuation of this.

---

## 3. `C23` — the eleven point curve of the cross in process/`magick`

**Enlargement written in `bench/contrato-quinto-punto.md` §4.3** (with explicit comparability note, not a replacement of original figures).

With three points there was no curve, only the suspicion of one. Eleven points (deterministic synthetic PNG, proportional box, median n=9 with warming):

| Mpx | in process (ms) | `magick` (ms) | win |
|---:|---:|---:|---|
| 0,0098 – 0,0800 | 4,5 – 59,0 | 47,6 – 134,9 | process (×2,3 to ×11,9) |
| **0,1602** | **128,2** | **55,4** | **magick starts to win** |
| 0,32 – 5,12 | 135,0 – 2265,3 | 55,4 – 291,6 | magick (×2,1 to ×10,4) |

**The crossing falls between 0,08 and 0,16 Mpx** — confirms «~0,1 Original Mpx with one point at each side instead of extrapolating it from two. The shape, with eleven points, is closer to **linear in Mpx** of what the three originals suggested (377–516 ms/Mpx in process from 1,28 up to 5,12 Mpx, without the abrupt step that implied the three old points); `magick` is dominated by a cost **almost fixed** (47–292 ms) across the range.

**Comparability Notice, with Number:** synthetic content against actual SVG scrapers,
`standard_deviation` ink threshold I9, machine `C:` under load (63–96 % CPU) versus the batch `D:` original. The DIRECTION and MAGNITUD PROGRAMME of the crossing, not the exact ratios point to point, is maintained, thus declared in the proper correction of the document.

---

## 4. The resonating — in the end, once, and with `contrato` verified before touching anything

### 4.1 The previous diagnosis, with the right tool

`bench/salidas-huella/resellar.py --comprobar` (without writing) about the five files, **before** to resonate nothing:

```
doc_calibre.json       coincide_viejo=False resellado=False
doc_libreoffice.json   coincide_viejo=False resellado=False
doc_pandoc.json        coincide_viejo=False resellado=False
ffmpeg.json            coincide_viejo=False resellado=False
imagemagick.json       coincide_viejo=False resellado=False
```

The five `coincide_con_algoritmo_viejo=False`: is not a change of fingerprint algorithm (sandling) 5 closed it), it's real code `C31` (round 6) inside the closing `verificar()`. **It was necessary to RESONDEAR, not to re-sell** — exactly the pitfall 61 applied, and the check is the one that demands before deciding.

### 4.2 MEASURED: 0 verdict differences in the 172 edges

The five engines really sounded —`FileX.convertir()` with the contract of five points, the disposable directory and (where applicable) the census of the point 5, not a simulation—using the harnesses that already existed (`bench/salidas-sondeo-{im,ff,doc}/`, copied to
`bench/salidas-acuerdo-y-cruce/` only where they write outside `filex/sondeo/` — the one of the three container engines ran in SITIO, is shared infrastructure designed to re-execute). Complete methodological detail, with exact orders and the `sha256`, in
`bench/salidas-acuerdo-y-cruce/MANIFIESTO.md`.

| Engine | Edges | Before (real/nominal) | Afterwards (real/nominal) | Verdict differences |
|---|---:|---|---|---:|
| ImageMagick | 62 | 62 / 0 | 62 / 0 | **0** |
| ffmpeg | 70 | 68 / 2 | 68 / 2 | **0** |
| doc_calibre | 8 | 8 / 0 | 8 / 0 | **0** |
| doc_libreoffice | 16 | 16 / 0 | 16 / 0 | **0** |
| doc_pandoc | 16 | 16 / 0 | 16 / 0 | **0** |
| **Total** | **172** | | | **0** |

Comparison made field to field (`estado` of each edge, old against new,
`git show HEAD:filex/sondeo/<motor>.json` as a reference to the "before") — it is not an assumption that the code measured the same thing: it is the actual comparison that the order required instead of re-establishing on the argument.

**Pro tip, a finding confirming something already closed**: `_d2.py` (part of the harness of the container engines) reproduces the exact scenario that motivated the pitfall of the `D2` historical —prose with commas classified as CSV— and today it gives `ok_parcial`, no `fallo`. It's not an effect of
`C31`: `.txt`/`.md` they're not in `EXT_TABULARES` before this round (closed in
`bench/sondeo-documental.md` §2.3), so they never enter through the CSV branch `_datos()`. It is confirmed that the arrangement of the RAM of `_datos()` (`C31(a)`, round 6) don't reopen that case.

### 4.3 Sealing — declared SONDEO, not reprinted by algorithm

The five `filex/sondeo/*.json` they're on now `"interprete": "3.11"` (the new granularity of §1) and `nota_huella` explicitly saying that it is a resonation, for the reason — the pitfall 44 asks that the note cannot be read as what is not.

```
sellado filex/sondeo/imagemagick.json      interprete= 3.11
sellado filex/sondeo/ffmpeg.json           interprete= 3.11
sellado filex/sondeo/doc_calibre.json      interprete= 3.11
sellado filex/sondeo/doc_libreoffice.json  interprete= 3.11
sellado filex/sondeo/doc_pandoc.json       interprete= 3.11
```

**Verified after sealing** (`pruebas/test_sondeo.py -q`): **48 passed, 14 subtests passed, 0 failed** — not a motor in `interprete_distinto` nor in `caducados`.

---

## 5. Verification of this PR

- **MEASURED — Integral suite**, `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q`,
  **two full cumshots** (the machine is loaded, and a red run says nothing without repeating it):
  - 1st cumshot: **453 passed, 3 skipped, 127 subtests, 1 failed** —
    `test_cancelacion_procesos::DuenoMuerto::test_sin_deteccion_el_trabajo_se_queda_working_para_siempre`, with `'failed' != 'working'`. **It's isolated** (1 passed en 2,49 s): same machine noise pattern that was already seen in the rounds 5 and 6, always in the same class (`DuenoMuerto`/cancellation with real timer), never in a module that this branch touches.
  - 2nd cumshot: **454 passed, 3 skipped, 127 subtests, 0 failed**, in 202,53 s. **GREEN**, which is the criterion of the commission.
- **Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` = **3.11.9**, the same as the five `filex/sondeo/*.json` (now `interprete: "3.11"`, new granularity).
- **Environment:** Windows 10, *worktree* in `C:\`. Docker Desktop **UP** all the way around the batch (used for the resonating of the three container engines and for `C20`; verified with
  `docker ps` before each stage, and without orphan containers afterwards —"containers NEW living: 0" in log `_sonda23.py`).
- **What was left out and why:** stability `ast.dump` between patches of the same Python minor (§1.3, PENDING declared — there is no Windows binary for a second 3.11.x on this machine); a sweep `--psm` for `C20` (§2.2, would have mixed two questions); the two guards that lack the agreement `spa`/`eng` to enter as a rule (§2.3, new order).
- **Machine state:** loaded throughout the batch (24-28 Python processes, 63-96 % CPU in the samples). The only fault of the two runners of the suite is that class — declared, reproduced in isolation, and the second clean run confirms that it is not structural to this branch.
- **`ci/integridad.py`:** **MEASURED**, 9/9 in green (`Todo en orden.`), with `PYTHONIOENCODING=utf-8` (console matiz already declared in the round 6, not a new defect).

## 6. Risks and pending

- **`ast.dump` between patches 3.11.x**: without measuring with two real interpreters (§1.3). If one day you can compile a second patch, it is the measure that would close the root PENDING.
- **`C20` with the two guards** (minimum length, tolerant comparison to accentuated replacement): new order, with the corpus and method already prepared here.
- **`--psm` of Tesseract 5.5.0 inside `filex-c13`**: your complete table has not been measured (only the punctual control of §2.2). Since the pitfall 78 of the project already measured `--psm` it's worth it 42,78 points with OTRO Tesseract, we must not assume that the table is transferred.
- **Absolute route failure in `tesseract` inside the container** (note in the MANIFIESTO §1):
  reproduced and avoided with `--workdir` + relative routes, but not diagnosed beyond two attempts (regulatory of `CLAUDE.md` §3). Candidate for new pitfall, along with `--workdir` of Docker misinterpreted by Git Bash `MSYS_NO_PATHCONV` — the two findings are from this round and I don't add them to it `CLAUDE.md` (only the consolidation plays teachers).

## Delivery

Commit en `edicius2002/filex-cpu`. No PR is pushed or open — the teacher does.
