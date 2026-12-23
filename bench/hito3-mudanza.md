# Milestone 3 · Moving verification into the core

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/hito3-mudanza.md)

**Agent:** K2 · **Date:** 22/08/2026 · **Without GPU and without asking for their lock.**
**Delivery:** `filex/verificador.py`, `bench/scripts/verificador.py` (wrapping),
`filex/contrato.py`, this report and the raw data in `bench/salidas-hito3/`.

**No new units:** the verifier is still a standard library of Python 3.11 and nothing more.

---

## 0. Summary in ten lines

| What | Before | After |
|---|---|---|
| Where the contract lives | `bench/scripts/verificador.py`, 5 197 lines | `filex/verificador.py`, **5 197 lines** |
| `sha256` code | `b531b4ad…8496c` | **`b531b4ad…8496c`** — the same |
| `bench/scripts/verificador.py` | 5 197 code lines | **66 wrapping lines** |
| How the core loads it | `importlib.util.spec_from_file_location` on another tree | `from . import verificador` |
| `filex/contrato.py` | **36 lines** road cargo (`importlib`, manual cache, `try/except Exception`) | **1 line**: `from . import verificador` |
| Verdict of the 53 of the gold standard | 49 `ok_parcial` · 3 `aviso` · 1 `fallo` | **identical, 1 844 comparative leaves, 0 differences** |
| Failures manufactured | 9/9 trapped | **9/9** |
| Fidelity on the 53 | 32 `ok` · 8 `aviso` · 13 `ok_parcial` | **identical** |
| `pruebas/test_hito1.py` | 32 pass | **32 pass** |

**And the main finding is not the move: it is that the reason why it had not been made NOT EXISTE.** See §2.

---

## 1. Principal Finding — **the premise of the commission is REFUTED, and by two paths**

`PLAN-ORQUESTADOR.md:927` declares the debt so:

> *(1) `bench/scripts/verificador.py` it **it matters** from `bench/` instead of living in
> `filex/` — move it now **I'd break the dates `fichero:línea` of twelve reports and of the gold standard**, so it's a hit job 3*

and `filex/contrato.py` I repeated the same in his own docstring. **Both are fake.**

### 1.1 There's not a single date `verificador.py:NNN` in the repository — MEASURED

The commission itself gave the search order. Executed above all the versioned tree:

```
git grep -n -E "verificador[a-z_0-9]*\.py" -- '*.md' '*.py' '*.json' '*.sh' '*.ps1'
grep -rn "verificador\.py:[0-9]" --include=*.md .
```

**Result: 0 matching the pattern `fichero:línea`.** Expanding the pattern to
`verificador.py` followed `línea`/`line`/`L` and a number, in **any** repository file, departs **one**, and it is §1.2.

The 33 actual references to the verifier in the `.md` they're from **four** classes, and
**no is a date by line number**:

| Class | Examples | It breaks the move? |
|---|---|---|
| **Verbatim CLI** (`python bench/scripts/verificador.py --salida …`) | `verificador-fidelidad.md:227, 232, 249, 258, 272, 294`; `firmas-contrato.md:315` | **No.** The wrapper retains the CLI word by word — verified, §4.2 |
| **Reference by file name** (deliveryable, «not editing», «it takes P3») | `coste-verificacion.md:5, 23`; `ppp-y-normalizacion.md:964`; `consolidacion-21ago.md:138`; … | **No.** The file still exists on its route |
| **Line count** (3 035 → 3 859 → 4 185 → 4 792 → 5 197) | `consolidacion-2-21ago.md:278, 326`; `consolidacion-3-21ago.md:285, 345`; `contrato-quinto-punto.md:70`; `firmas-contrato.md:650`; `HUECOS.md:286` | **Yes, the only one that breaks.** See §3.3 |
| **`sha256` frozen copies** | `salidas-aristas/MANIFIESTO.md:146` (`c753ca43…`), `salidas-invocacion/MANIFIESTO.md:147` (`cb3e479b…`) | **No.** Checked: the two files remain intact, §3.4 |

### 1.2 The only reference with line number that exists **I was already expired before I moved anything** — MEASURED

`bench/firmas-contrato.md:626` reproduces a *traceback*:

```
File "bench/scripts/verificador.py", line 1280, in _datos
    filas = list(csv.reader(io.StringIO(texto, newline="")))
```

That line **today is the 1 330**, not her 1 280: the file grew 405 lines *after* of that F1 to write that report (4 792 → 5 197). Measured:

```
$ grep -n "csv.reader(io.StringIO" filex/verificador.py
1330:            filas = list(csv.reader(io.StringIO(texto, newline="")))
```

**That is, the traceability by line number that the debt claimed to protect was broken from before the move, and broke it the normal growth of the file, not the transfer.** A line number on a living file 5 000 lines and four agents is not a date:
is a expiration date.

> **The lesson, and it is general of the repository:** *a file that continues to grow is not cited by line number; it is cited by function name and by `sha256`.* The two frozen copies (§3.4) they're well done just because they're quoted by `sha256`.

### 1.3 And yet the move **preserves** line Numbers — MEASURED

`filex/verificador.py` is **byte a byte identical** to the `bench/scripts/verificador.py` before:

```
# before writing the wrapper, with the two copies of the original on disk:
$ cp bench/scripts/verificador.py filex/verificador.py
$ cmp filex/verificador.py bench/scripts/verificador.py     -> sin diferencias
$ sha256sum filex/verificador.py bench/scripts/verificador.py
b531b4adac9b6b76b890758040eb56e8acae846bbf1a2a020caafc536a88496c *filex/verificador.py
b531b4adac9b6b76b890758040eb56e8acae846bbf1a2a020caafc536a88496c *bench/scripts/verificador.py
```

Then **any** line number that someone had scored keeps pointing to the same line, no more than changing the directory: `bench/scripts/verificador.py:NNN` →
`filex/verificador.py:NNN`, for everything `NNN` of 1 to 5 197. Reconciliation §3 is, by construction, the identity.

---

## 2. What was done, and why so

### 2.1 `filex/verificador.py` — copy byte a byte, zero editions

**Decision: not to touch a single line of the moved file.** The commission called for “not a rule, not a threshold, or a different severity”; the form of *prove it* —and not to argue—is that `sha256` don't change:

- **Update the header docstring** (says, "Implementation of the FOUR Points" when it is five, and "Use: `python verificador.py …`»). Change it would have shifted all lines and would have turned "idéntico" into "equivalent, believe me». **PENDING as proofreading, separate from moving.** And the line of use remains true: the CLI works on both routes (§4.2).
- **Rename to `contrato.py`** or to start it in modules. It would be a refactoring, not a move, and you can't prove it with a `cmp`.

### 2.2 `bench/scripts/verificador.py` — wrapping 66 lines that ally `sys.modules`

**Justification in writing, which the order explicitly requested.**

There are **19 test harnesses** of `bench/salidas-*/` that do exactly this:

```python
sys.path.insert(0, os.path.join(RAIZ, "bench", "scripts"))
import verificador as V
```

(`_vocabulario.py`, `_valida_tabla.py`, `_remuestra.py`, `_regresion53.py`, `_g6.py`,
`_coste.py`, `_categorias.py`, `_categoria3.py`, `senal_alucinacion.py`,
`discrimina_v2_v5.py`, `prueba_alfa.py`, `txtvacio2.py`, `medir_fid.py`, `medir_gs.py`,
`medir_p5.py`, `ratio.py`, `puntos.py`, `medir.py`, `fallos.py`.)

And the module used **33 names**, of which **12 are private**: `_ffmpeg_framemd5`,
`_ffmpeg_md5_pcm`, `_ffmpeg_psnr`, `_ffprobe_etiquetas`, `_ffprobe_fotogramas`, `_gs_texto`,
`_magick_metrica`, `_paleta_es_rejilla`, `_paleta_gif`, `_pixel_magick`, `_png_bloques_idat`,
`_png_meta`. Complete census:

```
$ grep -rhoE "\bV\.[A-Za-z_][A-Za-z0-9_]*" bench/salidas-*/*.py | sort -u   -> 33 nombres
```

**Three options, and the third one is the only right one:**

| Option | Why not / yes |
|---|---|
| Delete the file and fix the 19 test harnesses | The harnesses are **frozen evidence** of reports already published. Editing them is rewriting the record |
| `from filex.verificador import *` | **`import *` he doesn't bring the names that start with `_`**, and twelve are used. They should be listed by hand, and that list ages with the first new name |
| **`sys.modules[__name__] = _v`** ← **elected** | Just one object-modulum, everything public and all private, no list to keep |

**The reason you decide is the third, and it is not of comfort: it is of correction.**
`verificador.v2(False)` exists to quench the rule V2 from the outside, and **type a flag at module level**. With two objects-modulum (one imported as `verificador`, like another one
`filex.verificador`) would **two flags**, and a harness that went off V2 one way I would leave it on the other: one `ffprobe -count_frames` of 3,5 by video someone thought they had turned off `sys.modules` **that's impossible for construction**:

```
$ python -c "... import verificador as V; from filex import verificador as W; print(V is W)"
True
```

It's the pattern of `six.moves`, and CPython supports it on purpose: `importlib._bootstrap._load`
**relee `sys.modules[spec.name]` after running the module**, so the replacement from within the module itself is the documented pathway.

**Cost measured: none.** The three thighs of §4.1 give identical leaves.

### 2.3 `filex/contrato.py` — debt closed

Outside `importlib.util.spec_from_file_location`, `sys.modules["filex_verificador"] = mod`, the route calculated with two `os.path.dirname` and the `try/except Exception` that swallowed any load failure `from . import verificador as _verificador`.

**What was NOT changed, and is deliberate:** function `contrato.verificador()` still exists and still can return `None`. **It's not my reason: `filex/trabajo.py:42-44` she calls it that** to reuse `censar_dir` and not have two censuses diverging, and
`trabajo.py` it is from another agent. Changing the signature would have been to touch a file outside the back door. The core policy (back `no_verificado` instead of resale, summarize in a line for the human and deliver the `dict` whole to the model) stays where it was: **that** it's what it is `contrato.py` it brings about the verifier, and it is what justifies that it remains a separate module instead of an alias.

---

## 3. Table of Appointment Reconciliation

**General rule, and makes the table almost trivial: the copy is byte a byte, then for everything
`NNN`, `bench/scripts/verificador.py:NNN` → `filex/verificador.py:NNN`.**

### 3.1 Verbatim CLI — **don't change anything** (MEASURED, §4.2)

| Cita | Where | Status |
|---|---|---|
| `python bench/scripts/verificador.py --salida z.rgb --entrada … --destino rgb` | `firmas-contrato.md:315` | **It's still worth it** |
| `python bench/scripts/verificador.py \ …` (group A block) | `verificador-fidelidad.md:232` | **It's still worth it** |
| `python bench/scripts/verificador.py --alfa-min corpus/imagen/alpha.png` | `verificador-fidelidad.md:249` | **It's still worth it** |
| `python bench/scripts/verificador.py --salida … --destino jpg --alfa` | `verificador-fidelidad.md:258` | **It's still worth it** |
| `python bench/scripts/verificador.py \ …` (fidelity) | `verificador-fidelidad.md:272, 294` | **It's still worth it** |
| `python verificador.py --help` | `verificador-fidelidad.md:227` | **It's still worth it** |

**And now there are two more tracks, the two MEAs with identical output:**

```
$ python filex/verificador.py    --alfa-min corpus/imagen/alpha.png   -> rc=0
$ python -m filex.verificador    --alfa-min corpus/imagen/alpha.png   -> rc=0
```

The canonical route for a new report is `python -m filex.verificador …`; of the `bench/` is maintained by compatibility with the reports already published.

### 3.2 Reference by file name — **don't change anything**

`coste-verificacion.md:5, 23` · `verificador-fidelidad.md:5, 449` ·
`verificador-ghostscript.md:11, 760, 873` · `firmas-contrato.md:10, 650` ·
`contrato-quinto-punto.md:10, 70` · `consolidacion-21ago.md:138` ·
`consolidacion-2-21ago.md:375` · `consolidacion-3-21ago.md:315, 317, 398` ·
`ppp-y-normalizacion.md:115, 964` · `aristas-nominales.md:12, 13` ·
`mcp-cabos-2.md:21` · `salidas-ppp-norm/MANIFIESTO.md:135` ·
`analysis/00-matriz-formatos.md:112` · `ESTADO-Y-REPARTO.md:36, 59, 244, 481, 716, 759, 918, 960` · `HUECOS.md:286`.

The file is still on that route `ESTADO-Y-REPARTO.md` and
`consolidacion-*.md` they are also **historical records** («it is appropriate to wait for that agent to close": rewriting them would be to forge the record.

### 3.3 Line count — **the only date that the move does alter**

| Cita | Value published | What a measurement today |
|---|---|---|
| `consolidacion-2-21ago.md:278, 326` | 3 035 → 3 859 | State left **V1**. It's still true *as a record* |
| `consolidacion-3-21ago.md:285, 345` | 3 859 → 4 185 (and “Today 4 567 and growing») | State left **P3**. Same as above |
| `contrato-quinto-punto.md:70` | 4 185 | State left **P3** |
| `firmas-contrato.md:650` | 4 792 | State left **F1** |
| `HUECOS.md:286` | discrepancy 3 859 / 4 185 / 4 567 | Note of traceability, already declared |
| `ESTADO-Y-REPARTO.md:960` | «`bench/scripts/verificador.py` (4 185 lines) is already a functional prototype of the milestone 3» | **This is where the route changes meaning** |

**Reconciliation, in a sentence that can be copied:** *from the 22/08/2026 the 5 197 contract lines are in `filex/verificador.py`, with the `sha256`
`b531b4adac9b6b76b890758040eb56e8acae846bbf1a2a020caafc536a88496c`;
`bench/scripts/verificador.py` are 66 wrapping lines that ally that same module.*

**None of those have been edited `.md`.** They are records of what each agent measured about the file he had compared with, and they are still true as such. Correction is this report, and the change that he had in front, **yes** I've got to do it §7.

### 3.4 `sha256` of frozen copies — **intact, verified**

| File | `sha256` published | Measured today |
|---|---|---|
| `bench/salidas-aristas/verificador_congelado.py` | `c753ca43…` (`salidas-aristas/MANIFIESTO.md:146`) | `c753ca43aa3e5e24eeac5f9c10228c58cde4bdd61fc0acd6d7d4749ef1799447` ✅ |
| `bench/salidas-invocacion/verificador_p2.py` | `cb3e479b6a75dddf…` (`salidas-invocacion/MANIFIESTO.md:147`) | `cb3e479b6a75dddf3fe337b2efa92f0e97213aaeaf029993957b007e91587268` ✅ |

AND **they're still living** with the Mud, which was the real risk of the alias in `sys.modules` (a harness that matters both:

```
V  = filex.verificador              -> len(FIRMAS) = 116
VC = verificador_congelado          -> len(FIRMAS) =  14
V is not VC -> True
```

That is, `bench/salidas-firmas/_coste.py` —which compares the expanded vocabulary against which it used E1— **keep measuring what I was about**, and the alias does not contaminate the frozen copy.

### 3.5 The *traceback* of `firmas-contrato.md:626` — **he's left as he is, by the way**

It is the literal reproduction of a August error output, not an appointment. To correct the number that the interpreter printed would be to invent an output that never happened. What is needed is the data of §1.2: **that line is today the 1 330 of `filex/verificador.py`, and the role continues to be called `_datos`.**

---

## 4. The test: the 53 gold standard outputs, before and after

### 4.1 Method and result — **MEASURED, 0 differences 1 844 leaves**

Test harness: `bench/salidas-hito3/_reg53_hito3.py`, derivatives
`bench/salidas-firmas/_regresion53.py` and **copied to my output directory** (it's not touched F1). Turn a JSON deliberately **determinist** —without a single millisecond in; witnesses go to a separate file—to compare it with `diff`.

What is exercised in each batch:

1. **The 53 gold standard outputs**, with `TABLA` of `bench/salidas-verificacion/trabajos.py`,
   **with the DOS probing engines** (`proceso` and `subproceso`) and `alfa=True`.
   Verdict, `punto1`, `firma_real`, **full coverage** and **all of you** findings with point, rule, severity, message, expected and obtained — not only those of severity `fallo`/`aviso`: if the move had moved a `informativo`, I'd see.
2. **The 9 manufactured failures**, including the emblematic (PNG delivered with extension `.avif`).
3. **Point 5 with actual census** — that the 53 *no* they exercise, because they don't have it: two cases, a clean engine and one that leaves a leftover in the `cwd`.
4. **The C fidelity group** on the 53, with `--sin-v2`.

Three tans:

| Batch | How the module is loaded | File |
|---|---|---|
| **ANTES** | `sys.path.insert(bench/scripts)` + `import verificador` **with the original file 5 197 lines** | `reg53_antes.json` |
| **After** | `from filex import verificador` | `reg53_despues.json` |
| **ENVOLTORIO** | `sys.path.insert(bench/scripts)` + `import verificador`, **already with the wrapper** | `reg53_envoltorio.json` |

**Result — `bench/salidas-hito3/_compara.py`:**

```
=== reg53_antes.json  vs  reg53_despues.json ===
  hojas comparadas: 1844 / 1844
  IDENTICOS: 0 diferencias
=== reg53_antes.json  vs  reg53_envoltorio.json ===
  hojas comparadas: 1844 / 1844
  IDENTICOS: 0 diferencias
TOTAL DIFERENCIAS: 0
```

And the `diff` raw, without ignoring anything, about the entire files:

```
$ diff reg53_antes.json reg53_despues.json
133c133
<  "fichero": ".../bench/scripts/verificador.py"
---
>  "fichero": ".../filex/verificador.py"
955,956c955,956
<  "fuente": "bench",  "modulo": "verificador",
---
>  "fuente": "filex",  "modulo": "filex.verificador",
```

**Two blocks, four lines, and the four say where the module was loaded — which is exactly what the move changes.** Nothing else differs in 61 574 bytes de veredictos.

Verdicts, for registration:

| | process | subprocess |
|---|---|---|
| **53 of the gold standard** | 49 `ok_parcial` · 3 `aviso` · 1 `fallo` · **FP=0 FN=0** | 48 `ok_parcial` · 4 `aviso` · 1 `fallo` · **FP=0 FN=0** |
| **9 manufactured failures** | 9/9 correct | — |
| **point 5 census** | clean `ok_parcial`, dirty `aviso` | — |
| **(Crose C, without V2)** | 32 `ok` · 8 `aviso` · 13 `ok_parcial` | — |

The 49 `ok_parcial` of 53 are the known figure of CLAUDE.md: **without census, the point 5 it's not good.** Confirmed here as a control that harness measures what it believes to measure.

**None of the 53 changed verdict.** The order said that if a change was a greater finding than the clean move; it did not change any, and §5 explains why it was hopeful.

### 4.2 The CLI of the wrapping — MEASURED

```
$ python bench/scripts/verificador.py --salida bench/salidas-referencia/imagen/tipico_png-to.webp \
                                      --entrada corpus/imagen/tipico.png --destino webp
CONTRATO (grupo A)     OK_PARCIAL bench/salidas-referencia/imagen/tipico_png-to.webp
  [p4 I5 informativo] reduccion de profundidad inevitable en webp (techo 8 bits)  esperado=16 obtenido=8
  [p4 I2 informativo] se descarta el canal alfa y min(alfa) de la entrada no esta calculado …
  punto 1: evaluado
  cobertura: PARCIAL (sin cubrir: 4_alfa, 5_escritura)
  ms: {'sonda_salida': 0.372, …, 'total': 0.87, 'logica': 0.126}
rc=0
```

Departure and return code identical to those of the original file.

### 4.3 `pruebas/test_hito1.py` — MEASURED

```
32 passed in 34.90s
```

(Executed, unedited: `pruebas/` it's not mine.)

### 4.4 Cute of the tandas, with the saving CLAUDE.md

| Batch | ms total | witnesses |
|---|---|---|
| ANTES | 49 684 | drift ×1,21 · level ×3,63 → **DIRTY** |
| After | 78 246 | drift ×1,47 · level ×2,27 → **DIRTY** |
| ENVOLTORIO | 45 286 and 49 906 (two executions) | drift ×1,08 / ×0,89 · level ×1,38 / ×2,10 → **DIRTY** |

**These three figures are NOT comparable to each other and are not used at all.** There are three more officers working (K1, K3, M1) and the remote session is active, so `SUCIA` structural.
They are published only because the order requested explicit timeouts and declared cost: the entire suite is slack in the timeout 900 with the one that launched. **The statement “the wrapper costs nothing” is NOT supported by these milliseconds** —rank 45–78 the disabling of them as a measure— **but in that the 1 844 leaves match and the object-modulum is the same (`V is W → True`): there is no indirection that will chronome.**

---

## 5. Why there was no dependence on the environment `bench/` — and what would have happened if it had

The commission was betting that the move would discover fragility: a relative route, a
`cwd`, a file next door. **There is no, and the motive is MEASURE, not of course:**

```
$ grep -n "__file__\|os.getcwd\|sys.path\|^RAIZ\|^ROOT" filex/verificador.py
(sin coincidencias)
```

**Zero.** In 5 197 lines the verifier does not know where it is, does not read any configuration file, has no data next to the code and does not depend on the work directory. The only external thing that plays are **binary solved by `PATH`** (`ffprobe`, `magick`,
`gswin64c`) through `_correr`, and that's indifferent to where the living of the `.py`.

**That makes a negative result in a design data:** the verifier could move because it was written **as a pure function of the file that is passed**. The rule that the project is carried:

> **A module that doesn't know where it is can be moved; one that does, does not.** The 5 197 contract lines don't have a single `__file__`, and that's why the move is a `cmp` instead of a negotiation. **The counterexample is in the same repository:** the 19 harnesses of
> `bench/salidas-*/` they start with them all `RAIZ = r"D:\Work\research\FileX"` **cable**, and therefore you can't move anywhere. The difference between the product and the harness is not the quality of the code: it's if you know your own route.

**And the honest counterpart:** that the verifier is pure doesn't mean that *contract* the point 5 **requires** external context (the work directory census) and therefore
`filex/nucleo.py` take it inside it `with` that throws the engine. Mudar the verifier hasn't touched that, and it's still the fragile point.

---

## 6. The two known failures: **measured the three, fixed none** — and one REFUTES published

The commission gave them as optional and warned that “every arrangement needs its test and its verification against the gold standard». **The three have been measured. None has been applied, so that the move remains demonstrable with a `cmp`.** The raw data go in
`bench/salidas-hito3/datos_ram.json` and `colisiones.json`.

### 6.1 `_datos` it doesn't cost ×1 the RAM of the file: it costs **×21,3** — MEASURED, and correct `firmas-contrato.md` §10

`firmas-contrato.md` §10 he declares it as «`_datos` read the entire file in memory — 156 MB of RAM to count commas on ImageMagick's TXT». **The first half is true; the figure is very short.** Measured with `tracemalloc` (`_datos_ram.py`), Deterministic synthetic CSV, two regimens:

| File | Branch | Pico de RAM | Ratio over the file | ms |
|---|---|---|---|---|
| 1 MB | Normal CSV | 22 402 562 B | **×21,36** | 1 952 |
| 8 MB | Normal CSV | 178 961 119 B | **×21,33** | 22 177 |
| 32 MB | Normal CSV | 715 959 591 B | **×21,34** | 65 004 |
| 1 MB | long field (degraded)) | 7 865 707 B | **×7,50** | 125 |
| 8 MB | long field (degraded)) | 59 246 179 B | **×7,06** | 867 |
| 32 MB | long field (degraded)) | 235 406 947 B | **×7,02** | 3 707 |

**Two corrections to the original report:**

1. **The culprit is not the `fh.read()`.** Is `d["csv_filas"] = filas`: list of lists
   `str` with the CSV **materialized integer**, that stays inside the probe `read()` is ×1; ratio ×21,3 is the cost per Python object of each field.
2. **The specific case of the report — ImageMagick's TXT — goes through the degraded branch**, the one who
   `csv.Error` short before building `filas`. There's the ratio **×7,0**, no ×1: on the
   **156 520 548 bytes** that he measured E1 are **≈1,1 GB of peak**, no 156 MB. And the branch that *no* it would cost **≈3,3 GB**.

**And a scale that matters more than RAM:** ×21,3 it's linear, but **time not**:
65 S for 32 MB in the normal branch 100 MB on the hot road of the contract is minutes, not seconds.

**PENDING, with the already located arrangement:** the arrangement is not to make the `read()` lazy, it's
**stop saving `csv_filas`** and publish only the aggregates that the rules consume (`csv_n_filas`, `csv_cabecera`, `csv_n_campos_por_fila`, `filas_datos`), calculated on a single tour of `csv.reader` about a file open in text mode. **It does not apply here because it changes what the probe returns** —and there are rules of the points 3 and 4 and fidelity that read the probe—so it is a semantic change with its own regression, not a
refactoring.

### 6.2 `.pcd` → `mpegaudio`: **It is NOT “a collision without false positive”. It is a false positive** — MEASURED

`firmas-contrato.md` §10 declared them as “two collisions declared **without false positive today**». **Refuted for `.pcd`, and with a real, non-synthetic file: this ImageMagick 7.1.2 ESCRIBE PhotoCD.**

```
$ magick corpus/imagen/tipico.png real.pcd     ->  rc=0, 788 480 bytes
$ head -c 8 real.pcd | xxd                     ->  ff ff ff ff ff ff ff ff
```

A conversion **PNG → Legitimate PCD, made by a first-class engine, with `rc=0`**, past contract:

```
firma_real : mpegaudio        categoria: av        n_pistas: 1
punto 1    : sin_vocabulario
veredicto  : FALLO
  [p1 G3 informativo] extension sin firma conocida: .pcd
  [p2 V3 informativo] sin referencia de entrada: no se puede comparar el numero de pistas
  [p3 G4 FALLO]       duracion nula o ilegible
  [p3 G4 aviso]       bitrate no positivo
```

**And the important thing is, by the way, he eslayers, because it's not where he believed.** The chain measure is:

1. PhotoCD header is the sector 0 filling `0xFF`. The heuristics of
   `firma_real` («`0xFF` + `0xEx` = MPEG audio», `verificador.py:376`) capture → `mpegaudio`.
2. `CAT_POR_FIRMA["mpegaudio"] = "av"` → **the probe parses the PCD as MP3** and invents a mono to audio track 44 100 Hz and 0 bps.
3. The **point 3** you are `duracion = None` and shoot `G4` with severity **`fallo`**.

> **Point 1 achitta.** Says `sin_vocabulario`, that is exactly the honest answer.
> **The false positive produces the point 3**, because the wrong signature doesn't stay at the point 1: **contaminates CATEGORY, and the category decides which probe is executed.** A vocabulary that "does not know" an extension does not protect from anything if the signature already sent the file to the wrong probe.

That's the transferable finding, and it's worth more than the settlement: **a signature collision is not contained by the point coverage state 1.** Coverage in four states protects the point 1 from itself; does not protect the points 2 and 3 of him.

**PENDING, and with the explicit design tension — that's why I don't fix it:**

- **Option A (right, face):** the signature of real PhotoCD is `PCD_IPI` **in displacement 2048**. But `_NCAB = 512` and the code comment literally says *«One read, one page»*. Read to 2 055 bytes **change the point cost model 1**, which is measured in another report (0,094 ms). It is a decision of architecture, not a patch.
- **Option B (barata, with side effect):** add `(0, b"\xff"*32, "pcd")` to `FIRMAS`, query **before** the heuristics. Fix the PCD **and break something else**: a dump **Raw RGB of a White Image** also starts with 32 bytes `0xFF` and it would come from
  `mpegaudio` to `pcd`. Today `.rgb` is in `EXT_SIN_FIRMA` and it comes out `no_aplica`, so I probably wouldn't hurt — **«probably» is not a measure**, and that measure needs its own corpus.
- **Option C (minimum and honest):** leave the signature as it is and **not let the category come from a signature that the point 1 it's already marked `sin_vocabulario` o dubious**. Attack the cause (§paso 2) instead of symptom, it's the one I recommend, and it's the most regression that demands.

### 6.3 TGA/CUR share `00 00 02 00`: the statement is correct, and the hole also — MEASURE

| Case | firma_real | point 1 | verdict |
|---|---|---|---|
| Royal TGA `magick`, extension `.tga` | `cur` | `no_aplica` (G4: TGA has no marker) | `ok_parcial` |
| **Royal TGA delivered as `.cur`** | `cur` | **`evaluado`** | **`ok_parcial`, 0 findings** |
| Synthetic CUR, extension `.cur` | `cur` | `evaluado` | `ok_parcial` |

**Confirmed in execution what the code comment already anticipated** (`verificador.py:111-113`):
*«It doesn't produce false positive because `.tga` is in `EXT_SIN_FIRMA`, but an extension TGA
`.cur` I'd come by»*. Passes: **zero findings**, indistinguishable of an authentic cursor.

Is a **false**, not a false positive, and therefore **does not violate the list of the 53** (0 FP). But it is worth measuring and noting it: the discriminant exists and is cheap — the byte 2 of a TGA is the type of image (`0x02` = Uncompressed RGB) and 3 is the length of the color map, while on a `.cur` bytes 4-5 it's the one **number of images** and **it can't be 0**. `00 00 02 00 00 00 …` (count = 0) **is impossible in a valid CUR** and it's just what
write `magick` for a TGA. **It's exactly the same way you already use the code to separate ICO JBIG from the** (`verificador.py:106-109`: *«A valid ICO cannot carry 0 images»*).
**PENDING**: apply the same preached to CUR. Estimated cost: two lines. Regression required: the 53 more than a corpus de CUR reales, that this project has no.

---

## 7. Changes I ask in files that are not mine

One alone, and it is the one that closes the contradiction §1.

**File:** `PLAN-ORQUESTADOR.md`, line 927. **Diff exact:**

```diff
-> **Deuda declarada:** (1) `bench/scripts/verificador.py` se **importa** desde `bench/` en vez de vivir en `filex/` — moverlo ahora rompería las citas `fichero:línea` de doce informes y del patrón oro, así que es trabajo del hito 3; (2) las aristas `sin_sondear` son 132 de 156: el sondeo real de capacidades por arista está **pendiente**, y hasta entonces cuestan +2,0 para no adelantar nunca a una medida; (3) `Ghostscript.orden` escribe **un solo fichero** y un PDF de varias páginas necesita `%d`, que es una salida multifichero y **el patrón oro no tiene ni una** (C22).
+> **Deuda declarada:** ~~(1) `bench/scripts/verificador.py` se **importa** desde `bench/` en vez de vivir en `filex/` — moverlo ahora rompería las citas `fichero:línea` de doce informes y del patrón oro~~ — **CERRADA en el hito 3, y el motivo que la sostenía era falso: en todo el repositorio no hay ni una sola cita `verificador.py:NNN`, y la única referencia con número de línea que existe (`bench/firmas-contrato.md:626`) ya estaba caducada por el crecimiento del propio fichero. El verificador vive en `filex/verificador.py`, byte a byte idéntico (`sha256 b531b4ad…8496c`), y `bench/scripts/verificador.py` son 66 líneas de envoltorio que aliasean el mismo objeto-módulo. 53/53 veredictos idénticos, 1 844 hojas comparadas, 0 diferencias (`bench/hito3-mudanza.md`)**; (2) las aristas `sin_sondear` son 132 de 156: el sondeo real de capacidades por arista está **pendiente**, y hasta entonces cuestan +2,0 para no adelantar nunca a una medida; (3) `Ghostscript.orden` escribe **un solo fichero** y un PDF de varias páginas necesita `%d`, que es una salida multifichero y **el patrón oro no tiene ni una** (C22).
```

**And a correction I ask for `bench/firmas-contrato.md` §10**, which is not mine and whose author (F1) should review: the two statements §6.1 and §6.2 of this report contradicts it with measure — the ratio of RAM is ×21,3 / ×7,0, no ×1, and `.pcd` **yes** produces a false positive—.
I haven't edited it.

---

## 8. Files

### Touches

| File | Before | After |
|---|---|---|
| `filex/verificador.py` | *(there was no)* | **5 197 lines**, `sha256 b531b4ad…8496c` |
| `bench/scripts/verificador.py` | 5 197 lines, `sha256 b531b4ad…8496c` | **66 lines** of wrapping |
| `filex/contrato.py` | 79 lines, 36 road cargo | 79 lines, **0** road cargo: `from . import verificador` |
| `bench/hito3-mudanza.md` | *(there was no)* | this report |
| `bench/salidas-hito3/` | *(there was no)* | 4 scripts + 8 JSON, 235 KB, all text |

### NOT touched (and checked intact)

`bench/salidas-referencia/referencia.json` (the gold standard: **read, never written**) ·
`bench/salidas-aristas/verificador_congelado.py` (`c753ca43…`) ·
`bench/salidas-invocacion/verificador_p2.py` (`cb3e479b…`) ·
`bench/salidas-verificacion/trabajos.py` (imported, unedited) ·
`bench/salidas-firmas/_regresion53.py` (**derivative to my directory, not edited**) ·
`filex/motores.py`, `filex/nucleo.py`, `filex/grafo.py`, `pruebas/test_hito1.py` (of K1/K3) · the `.md` of `bench/` (none edited) · `PLAN-ORQUESTADOR.md` (see §7).

**Without `git add` nor `git commit`.**

### Manifesto `bench/salidas-hito3/`

It's all text and versiona (CLAUDE.md §6). Exact orders that reproduce it:

| File | Command |
|---|---|
| `reg53_antes.json` | `python bench/salidas-hito3/_reg53_hito3.py --fuente bench --con-fidelidad` *(with the verifier still in `bench/scripts/`)* |
| `reg53_despues.json` | `python bench/salidas-hito3/_reg53_hito3.py --fuente filex --con-fidelidad` |
| `reg53_envoltorio.json` | `python bench/salidas-hito3/_reg53_hito3.py --fuente bench --con-fidelidad --salida-json reg53_envoltorio.json` |
| `*_testigos.json` | *(he writes them the same harness, apart, to not contaminate the diff)* |
| `datos_ram.json` | `python bench/salidas-hito3/_datos_ram.py --mb 1 8 32` |
| `colisiones.json` | `python bench/salidas-hito3/_colisiones.py` |
| *(the comparison)* | `python bench/salidas-hito3/_compara.py reg53_antes.json reg53_despues.json reg53_envoltorio.json` |

---

## 9. What is taking the project

1. **A debt declared is not a debt measure.** The reason the verifier had not moved — "break the appointments `fichero:línea` of twelve reports»— **he didn't resist the first
   `grep`**: that's not the case 1 in two different places. **Before paying a debt, measure that it is debt.**
2. **No quote by line number a live file.** The only one who had fallen alone, because of file growth, without anyone moving anything **function name and
   `sha256`** — that is just what makes the two frozen copies right.
3. **A module that doesn't know where it is can be moved; one that does, does not.** Zero `__file__` in 5 197 lines is what makes this move into a `cmp`. The 16 harnesses of `bench/`, with its `RAIZ` wired, they're the counterpart in the same repository.
4. **When the same module is imported by two names, ally in `sys.modules`.** It's not style: `v2()` writes a global flag, and two objects-modulum are two flags and a lie.
5. **Coverage in four states protects the point 1 of itself, not to the points 2 and 3.** A wrong signature decides the **category**, the category decides **what a probe is running**, and the wrong probe invents data that the point 3 the PCD comes out `fallo` with the point 1 saying, correctly, “I don’t know».
6. **And the test that nothing changed has to fail.** A harness that just looks
   `veredicto` he would have said “idéntico” the same 1 844 leaves including findings `informativo`, with the two probing engines, and **I would have seen** a swept.
