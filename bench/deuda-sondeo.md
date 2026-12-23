# Two outstanding issues in the engine probe implementation

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/deuda-sondeo.md)

**Agent D1 · 2026-08-23 · alone** (what is played here decodes the probe of the whole project at the same time.

**Summary:** debt 1 closes with a three-component print on the
**AST standardized**, granular **per engine**, that validates against the real history of the repository 2 **is refuted in magnitude: 0 of 129 tests depend on the condition of the disc probing**, measured moving 153 the edges under them without being immaculate or one **210 edges `real` they're still intact**, with the same signature `sha256` before and after.

---

## 1. What was there, measured before touching anything

| Witness | Value | How |
|---|---|---|
| Suite | **123 passed, 6 skipped** (129), 67,39 s | `python -m pytest pruebas/ -q` |
| Grafo | **210 `real`, 5 `nominal`, 0 `sin_sondear`** (215) | `sondear_todos()` |
| Signature of the graph | `b72858bdf750c2c2707ad572c59736c71998f5eca27b2f343599f8a9351d91be` | `sha256` of the 215 edges `motor\|o>d\|param\|estado` |
| Sounds on disk | 5 files, **171 `real` + 2 `nominal`** | `filex/sondeo/*.json` |

The 210 they don't all come out of the disk: **57 declares them the CODIGO** with evidence of
`referencia.json` and `sonda.json`, and **153 the disk superposes**. That cast is the one that makes everything measurable.

---

## 2. DEUDA 1 — the probe expires when changing the code

> **PENDING:** put a print of the code that decides the edge —`motores.py` and `verificador.py`— next to `build`.

### 2.1 The pitfall, and why don't you fall into it

Compare a print as compared `build` would have invalidated the five hit files: **the graph would fall from 210 edges `real` to 57**. And it would also be incorrect, because those measures **they took the code now** (§3.3). What to do is **sealing them**, don't throw them away.

### 2.2 WHAT'S Fingerprint: three components, and each with its granularity

Lives in **`filex/huella.py`**. He's done **AST standardized**, not the file:
`ast.dump(..., include_attributes=False)` without docstrings, and comments no longer exist in an AST, **move a site function or fix a lack of spelling does not expire anything**.

| Component | What a hashea | Granularity |
|---|---|---|
| `motor` | The engine CLASE and its bases **inside `filex`**, in order of MRO | **Per engine** |
| `invocacion` | `filex/invocacion.py` whole | Global (200 lines) |
| `contrato` | The functions of `verificador.py` **achievable from `verificar()`** | Contract |

They're compared **separately**, and **which does not match does not apply: it is degraded to
`sin_sondear`**, never `nominal` — a measure that is no longer worth is not test that the edge is dead.

**The bases come in because they need to:** `PandocEnContenedor` it's a shell of a 30 lines and logic lives in `_EnContenedor`; a footprint that only looks at the subclass would not see the change, and even sharing that base, **the three documentary engines are released with traces of `motor` different** (`dda90b2e…`, `28a9e681…`,
`9f5c1c38…`), that's just what you wanted.

### 2.3 The `contrato`: why the call closure and not the file

The commission is well suited: *«`verificador.py` has more than 5.000 lines: a change in the audio fidelity rule should not expire the image edges»*. **The answer does not need a map by hand** —that remains obsolete in silence, which is exactly the fault that we came to fix—: **the fidelity does not decide the edge**, `verificar()` don't call her, and the static shutdown of calls
he says it just.

**MEASURED** on `filex/verificador.py` (5.241 lines, 166 top-level names counting functions, classes **and constant**):

| | Names | Top-level lines |
|---|---|---|
| **In** the closing `verificar()` — the probing | **114 (68,7 %)** | 3.181 (71,8 %) |
| **Outside** — nothing expires | **52** | 1.250 |

The fattest thing left out: `fidelidad_video` (149 lines), `fidelidad_imagen` (124), `main` (121), `fidelidad_pdf` (93), `png_tinta_cajas` (87),
`fidelidad_vectorial` (66), `svg_textos` (61), **`fidelidad_audio` (56)**,
`verificar_fidelidad` (53).

The closure includes **module constants**, and it's not an ornament:
`EXT_TABULARES` is a new constant and its arrival changed the verdict 8 edges.

### 2.4 Enters `invocacion.py`? **YES — and the docstring list was cut on both sides**

The docstring named «`motores.py` and `verificador.py`». **Two things were missing:**

1. **`filex/invocacion.py` I'll decide the edge.** It is the unique point of invocation: fixed `stdin=DEVNULL`, the top, the kill-the-tree and the
   `arrancado` with the one that distinguishes “the engine rejected” from “the binary is not”. Changing any of those moves the `rc` of **all** edge.
   The component is global. At the time of the measurement, `git log -- filex/invocacion.py` showed only the initial commit `6e66406`. The [history rewrite map](salidas-publicacion/commit-map-20260831.txt) records its former identifier `a35ef8f`.

2. **`motores.py` it's not where most engine code lives.** **3 of the 5 probing files** —`doc_libreoffice`, `doc_pandoc`, `doc_calibre`— decide `filex/motor_contenedor.py`, that the docstring doesn't mention
   **class and his MRO** covers the two files without naming any, and will cover the next engine untouched.

And a nuance of the original date: *«the probe was fixed **and invocation**»* — that "invocation"» **it wasn't `invocacion.py`**, was the construction of the `argv` in
`motores.py` (the `-map 0:v:0` of `*→gif`). The two sites enter the footprint, but by different components.

### 2.5 The print, validated against the repository's HISTORY

It's not enough for the print to change: it has to change **when it's time to play**. MEASURED by visiting the actual commits with `git show`:

**Component `contrato`, on `filex/verificador.py`:**

| commit | range footprint | |
|---|---|---|
| `c2f6a59` | `7e3e6c6fe4140d26` | |
| `67320b6` | `c18aef206f16668d` | ← change |
| `9f99cae` | `6af6b556299be217` | ← **change: it's the commit that fixed the probe and moved 8 edges** |
| `HEAD` | `6af6b556299be217` | (equal) |

**Component `motor`, on `filex/motores.py`:**

| commit | ImageMagick | Ghostscript | FFmpeg |
|---|---|---|---|
| `89b1e9d` | `ecd3f0f7…` | `3804e729…` | `f55a23cd…` |
| `8fa3dfe` | `09196dd9…` | `e522f4c5…` | `98992b23…` |
| `2450766` | `09196dd9…` | `e522f4c5…` | `98992b23…` |
| `67320b6` | `09196dd9…` | `e522f4c5…` | **`a4a7346a…`** ← just FFmpeg |
| `HEAD` | `09196dd9…` | `e522f4c5…` | `a4a7346a…` |

**The row `67320b6` is the test of granularity on a real case:** that commit fixed `*→gif` with `-map 0:v:0`, and `ffmpeg.json` says in his own note that the five edges `*→gif` **we had to resonate them** the print moves
**just FFmpeg**; ImageMagick and Ghostscript, who share files, don't find out.
A FICHERO print would have expired the three.

**And the noise control, over it `verificador.py` of HEAD:**

| disturbance | `sha256` of the raw file | chosen print |
|---|---|---|
| editing **commentary** | `d1b63439…` → `d02befe2…` **I'd like to see the 215** | `6af6b556…` → `6af6b556…` **nothing** |
| play **`fidelidad_audio`** | (change) | `6af6b556…` → `6af6b556…` **nothing** |

### 2.6 From end to end: touch `motores.py` I really do

With `filex/motores.py` edited on disk and the graph reconstructed in a subprocess (**restored later with `sha256` identical**):

| stage | graph | `diagnostico()` |
|---|---|---|
| **A.** control, without touching | 210 `real`, 5 `nominal` | `caducados: {}` |
| **B.** editing **commentary** | **210 `real`**, 5 `nominal` | `caducados: {}` |
| **C.** `-quality 85` → `90` in ImageMagick | **148 `real`, 62 `sin_sondear`** | `{'imagemagick': ['motor']}` |

In **C** expire **exactly 62 ImageMagick edges coming from the disk** —he's got his left 5 declared in code—and **ffmpeg (83), Ghostscript (4) and `doc_pandoc` (24) they don't move**. Diagnosis **names the component**, which is what makes “not applied” a “actable”.

### 2.7 Cost

| | MEASURED |
|---|---|
| First footprint of the process (parsea `verificador.py` whole) | **168,93 ms** |
| The 6 engines, cold, all inclusive | **162,04 ms** |
| The 6 motors, hot (median n=9) | **0,0028 ms** |
| Against a `FileX()` **warm** (~750 ms) | **21,6 %, once a single time per process** |
| Against a `FileX()` **cold** (~23,6 s) | **0,7 %** |

Pay **once a process**. Two optimizations left the cold in a third of what was at first (478,72 ms): parsing each source **a** time —
`de_alcance` I was just parsing two—and cachearing the classes **by file**, because
`inspect.getsource` back to sweep the entire file in each call.

### 2.8 What's this print **NO** protects

Declaring it is part of the design: *a footprint that expires all over just deactivates, and then it doesn't protect anything*.

1. **It's not about CATEGORY.** The closing of the `verificar()` includes all probes —`_wav` and `_png` both live there—so, **play the audio probe caduca also the image edges**. Separating it would require a map category→functions maintained by hand, and **a map that gets obsolete without warning is worse than a false positive that is paid resonating**. It is the conscious concession of this design.
2. **The closure is STATISTIC.** A call for `getattr`, by board of dispatch built in execution or by `importlib` it is compensated as conservative — in all name **referenced**, it's called or not—but it's not a guarantee.
3. **He doesn't see out of it `filex`.** Another version of Python or a library changes the result without moving the print `build` it's from the ENGINE, not the interpreter:
   **PENDING**.
4. **He doesn't see the DATA.** `referencia.json` and the `corpus/` can change under a measure without the print being heard.
5. **A file without a file `huella` applies equally** (legacy rule, §3.3). Applicable **and declared** in `sondeo.diagnostico()["sin_huella"]`.
6. **A hand-published print the entire annula.** It is a fact in a JSON that a broker in a hurry can copy of the error. Against that there is only the test §5 and say it here.

---

## 3. The seal of the five files

### 3.1 Procedure

Backup first, and only then did a field be inserted `huella` (and a
`nota_huella` which explains the sealing) between `informe` and `aristas`. **Not a twisted edge entrance:** `git diff --stat` gives **31 inserts and insertions 1 suppression of termination** in the five files, and the removal is the final key of the JSON by the line step. Copy in the agent's work directory; `sha256` before and after on the script `sellar.py`.

| file | edges | `sha256` before → after |
|---|---|---|
| `doc_calibre.json` | 8 | `114ebbee8d796406` → `a119aa29747f6e53` |
| `doc_libreoffice.json` | 16 | `adbf91fcbcf30de1` → `3545ead3b3fecef9` |
| `doc_pandoc.json` | 16 | `ba111b7394962599` → `d1513141480fc348` |
| `ffmpeg.json` | 71 | `a790331eb6fe267b` → `933b09a76fc50f58` |
| `imagemagick.json` | 62 | `bb046b26be04f905` → `50594d85f9441878` |

**After sealing the graph is identical to the bit:** 210 `real`, 5 `nominal`, firm `b72858bd…` — **the same chain 64 characters that before starting.**

### 3.2 THE SIGN IF YOU HAVE TO REPORT: A file was NOT measured with the current code

The order was to check it out before it was done, and **the check comes out that it doesn't**:

```
filex/sondeo/*.json   mtime 10:36 – 11:04   commit 67320b6 (11:12:25)
filex/verificador.py  mtime 11:15           commit 9f99cae (11:18:51)  <-- POSTERIOR
```

**`verificador.py` changed after the five probe files were written**, and component `contrato` detects it: `c18aef20…` in `67320b6` compared with `6af6b556…` in `9f99cae` (§2.5). Literally, **the five files were measured with a contract that no longer exists**.

`motores.py`, `motor_contenedor.py` and `invocacion.py` **yes** it's the ones from then on:
`motores.py` it doesn't change since `67320b6`, `motor_contenedor.py` has *mtime* 10:18 —before the JSON—e `invocacion.py` does not change from the initial commit.

### 3.3 Why they sealed equally, and it is not indulgence

Three reasons, and the first one is the one that decides:

1. **The change of `9f99cae` is MOST PERMISSION.** Read the whole diff, do two things and both go in the same direction:
   `punto3_propiedades` converts `fallo` in `aviso` (`if not n:` →
   `if not n and /ObjStm: aviso; elif not n: fallo`), and `_datos` **stop** to implement D1/D2 to non- tabular extensions. **A contract that accepts more cannot convert `real` false.** Risk goes in the other sense:
   that something marked `nominal` before the arrangement was actually `real`.
2. **And for that other sense the exhibition is CERO.** On the record there's only one **2 inputs `nominal`**, both of them FFmpeg, and both of them for `rc`, not by contract: `mov>gif` («a .mov source could not be prepared”) and `mkv>m4a` («rc=-2 of the FFmpeg… **is not contract tolerance**»). The contract arrangement does not touch them.
3. **Corroboration of the author himself:** the message `9f99cae` —written
   *after* of the settlement—reports “Graph: 210 actual, 5 nominal, 0 without sounding».
   **It's the same three figures that are measured today.**

The reasons 1 and 2 are **Supported by the diff**, not measurements by resonating;
the 3 is MEASURED by its author. Resondear las 215 to raise them to MEASURED costs container hours and remains **PENDING**; the next resonating will close it alone, because it will rewrite the print.

### 3.4 The rule of legacy, and why it exists

**A file without a field `huella` applies equally, and declares.** It's deliberate:
degraded by prudence **153 edges measures with this same code** losing good work for not reading it is not prudence. The rule is temporary — the five are sealed — and as long as there is, the one who uses it is named in `sondeo.diagnostico()["sin_huella"]`, that's what makes her a decision instead of the hole we came to cover.

---

## 4. DEUDA 2 — **REFUTED en magnitude: 0 of 129**

> **PENDING:** or the tests set their own probe, or it is declared that the suite is not worth while it is probed.

### 4.1 The measure that decides

Four full passes of the 129, disturbing the disc probing **without touching
`filex/sondeo/`** (a pytest plugin rewrites `sondeo._DIR` or `sondeo.cargar` in memory, loaded before collecting the first test):

| disturbance | moved edges | result |
|---|---|---|
| none (control)) | 0 | **123 passed, 6 skipped** |
| **`_DIR` to a directory** | **153** (210 `real` → 57; 155 `sin_sondear`) | **123 passed, 6 skipped** |
| remove the **2 inputs `nominal`** of the disc | 2 | **123 passed, 6 skipped** |
| declare **`nominal` the 215** | 215 | **34 failed**, 87 passed, 8 skipped |

**With 153 edges moving under, the suite is not immuted into a test.**

The control that the disturbance bites is explicit and needed —«123 with the empty disk» does not prove anything if the plugin did not load: `_DIR` empty,
`sondeo.resumen()` passes from five engines to `{}` and the graph falls to
`{'sin_sondear': 155, 'real': 57, 'nominal': 3}`.

### 4.2 Why are they zero, which is what needs to be understood

Two mechanisms, no accidental:

1. **The tests that look at TABLAS were already isolated.** `test_hito5.py` uses
   `_forzado(cls)`, that is filled `m.aristas = m._aristas()` **without calling
   `sondear()`** — and `sondeo.aplicar` only invoked from `sondear()`. The test they claim `epub→pdf` is `REAL` in Calibre and `NOMINAL` in LibreOffice read the table of the CODE, not the album. It was solved and not written.
2. **INTEGRATION tests only need to exist *a* road.** With the empty probe the edges remain `sin_sondear`, which costs `+2` but **can be used**. The graph keeps solving, the conversion is still happening and the contract continues to say the same.

### 4.3 Where the window is, and that's why the lock is offered the same

The 34 fourth row failures define the risk: **what breaks the suite is not that you need to probe, is that the probe says `nominal`**, because that sums up infinite cost and erases the way **exactly** the failure that was observed 22/08 —the graph passing from 142 to 190 `real` with a file writing in the middle: what invalidated that test was not the step 142 to 190, was in the
same file **inputs arrived `nominal`** that before they were gone.

Today that risk is theoretical: there is only one 2 inputs `nominal` in disc and none is portante (fila 3 of the table). **34 of 129 is the top of the blast radio, not a measure of what happens.**

Remains `sondeo.congelar()` / `descongelar()`: a process-based disk snapshot, a motor reading, which closes the entire window.
**Deliberately it is NOT default behavior and has NOT gotten into the suite.** Two reasons: 0 of 129 there's nothing to fix, and **freeze by system would hide a freshly written probe from who wants that rightly**, which is the normal case of the CLI. It is offered by when the margin is narrowed.

### 4.4 Verdict on the two outputs that the docstring proposed

- *«the tests set their own probing»* — **I don't need to do it today**: the mechanism is available and tested, without imposing it.
- *«it is declared that the suite is not worth while it is smiling»* — **it is FALSE and must not be declared**: the suite is worth while it's ringing, and there's 3 past 129 to declare a limitation that does not exist costs the same as one that does:
  next person believes both of us.

---

## 5. What's left guarding

`pruebas/test_sondeo.py`, **28 tests**, no with GPU or external motor.
The one that truly pays off the debt 1 is
`SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado`: if someone plays the kind of engine, `invocacion.py` or contract
`verificador.py` **and it doesn't resonate**, the suite gets red **by name of the engine and the component**, instead of inheriting in silence 20 false measures of 21.

**Suite after: `151 passed, 6 skipped` = 157.** The 129 from before they remain in green one to one; 28 new ones are mine. **None of the four existing test files have been touched.**

---

## 6. Proposed new pitfall for `CLAUDE.md` (NOT implemented)

> 32. **A measure expires by HOWN, not just by `build`, and the file had no way of knowing — MEASURED** (`bench/deuda-sondeo.md`). 21 edges measures
>     `nominal` they were obsolete when the probe was fixed: **20 of 21 they're out
>     `real` to resonate**. The minimum viable edge has **six** dimensions, not five: `(origen, destino, motor, parametrización, build, huella del código)`. **But the print needs to be chosen, and a `sha256` file is not worth:** edit a comment `verificador.py` move it `sha256` raw and
>     **I'd like to see the 215 edges**, while the standard AST of the closing of calls `verificar()` **it's not moving** — and it moves, in the exact commit that fixed the probe. Measured granularity: change `-quality 85` by
>     `90` caduca **62 edges of ImageMagick and 0 of the other 148**. And there's a chorus that steps on its own: **the module that decides an edge is almost never the one that would name** — 3 of the 5 probing files decide them
>     `motor_contenedor.py`, that did not appear on the debt list; has done the
>     **class and his MRO**, no files by name.
