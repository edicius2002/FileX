# Excessive denials for mixed roots (N35)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/raices-mixtas.md)

**worker5, round 16, 04/09/2026.** Branch `nucleo/raices-mixtas`.
Outputs and harnesses in [`bench/salidas-raices-mixtas/`](salidas-raices-mixtas/).

**Decision: PODA.** The roots that do not confine are discarded one to one and the whole survives; the `ValueError` remains for what R6 he always meant to say —
*there's no root left*—. Chosen with a table of four candidates on two surfaces, not with an intuition.

**And don't reopen yesterday's leak:, 11 rows, 0 inappropriate access to livestock.**

---

## 0. The summary, for those who don't read the rest

| | MEASURED / PENDING |
|---|---|
| A root of unity **it's not wide**: grant **1 candidate 5** (herself) and no descendant | **MEASURED** — refutes my starting hypothesis, **and then my own correction** |
| Podar is safe **by MONOTONY**, not by inertia: removing a term of an RW only reduces | **MEASURED** + structural |
| The table of **reading doesn't decide**: B, C and E close the 8 rows all three | **MEASURED** |
| What you decide is the pair `(sin_acceso, confinamiento)` that reaches the consumer | **MEASURED**, 32 cells in 2 surfaces, but CLI from end to end |
| **I can** right 32; **reject** (today) denies more in 4; **rot without guard** and **accept** lie in 2 | **MEASURED** |
| None of them **9 rare root forms** grant access | **MEASURED** |
| The way **denial doesn't move** (pitfall 28) | **MEASURED**, 3 the sign is reversed among them |
| Building with mixed roots costs **×4,9–5,9** (+13,1 to +15,9 μs), once | **MEASURED**, 3 tandas |
| `_uri_a_ruta` breaks the roots UNC in canonical form RFC 8089 | **MEASURED** — collateral finding, **PENDING** |

---

## 1. The subject, and why this line is dangerous

`bench/roots-concurrencia.md` §4.3 left the cell `N8` written and undecided:
`Confinamiento._preparar` started `ValueError` **as soon as one** root didn't confine, so a client declared `["C:\", <un directorio legítimo>]` lose **also** the legitimate.

What makes her dangerous is written on the order and it is worth repeating: **N35 is the exact reverse of the escape that closed N7 yesterday**. The one who opened more — one
`except ValueError` it turned "no root confines" into "no confinement," and
`nucleo.py::_resolver` with `confinamiento is None` literally
`return os.path.abspath(entrada)`—; this one closes more. **And the same `except` of `filex/mcp.py` I was covering both of them.**

> Fixing "sleeps more" without reopening "speaks more" is all the order.

---

## 2. Before deciding: what is "a root that does not confine" — MEASURE

Probe in execution, not deducted ([`vocabulario.json`](salidas-raices-mixtas/vocabulario.json)). The real preacher is `os.path.dirname(_norm(abspath(r))) == _norm(abspath(r))`, and the class that marks is wider than your message says:

| declared | not confined | builder |
|---|---|---|
| `C:\`, `C:/`, `c:\`, `D:\`, `C:` (without bar), `\\?\C:\` | **yes** | `ValueError` |
| **`\\servidor\recurso`** (UNC resource base) | **yes** | `ValueError` |
| `\\servidor\recurso\sub` | no | ok |
| a normal directory, with end bar, with `..`, relative | no | ok |

**The root of a UNC resource also counts, and that was not written anywhere.** The message says *«can't be the root of a unit»* and the preached marks two things.

*(A third data from the same site, out of commission: the root `""` **build** —`abspath("")` is the `cwd`—, so declare the empty string tuned in the process work directory, in silence. **PENDING**.)*

---

## 3. Refutation (and refutation) — MEASURED

I entered this commission with a hypothesis, and it was false. I expected the candidate to “accept” `C:\` as root" out the escape: if you admit, I thought, you read the entire unit. **The first table returned the opposite** and the mechanism had to be probed before writing a line ([`mecanismo.json`](salidas-raices-mixtas/mecanismo.json)):

```
_norm('C:\')                                  c:\
raiz_unidad + os.sep                          c:\\        <- barra DOBLE
candidato ('c:\windows\win.ini') == raiz      False
candidato.startswith(raiz_unidad + os.sep)    False
_dentro(win.ini, [C:\])                       False
_dentro(C:\Users\publico.txt, [C:\Users])     True        <- control positivo
```

`_dentro` compared to `r + os.sep`, and the root of a unit **it's over in the separator**, so the concatenation gives `c:\\` and not the house
**descendant**. With `C:\` of the single root are denied the four objectives, including `C:\Windows\win.ini`, that's literally underneath.

**R3 says exactly what's going on —*«don't confine anything»*— and I was reading it as “confine too much».**

> ### ⚠ And here I was wrong for the second time, in the arrangement of the first mistake
>
> I made the root of unity **INERTE** and that *«`_dentro` returns
> `False` for everything»*. **It's fake, and he found it an independent review.**
> `_dentro` has **two** branches:
>
> ```python
> if c == r or c.startswith(r + os.sep):
> ```
>
> The double bar only kills the **second**. The first, `c == r`, **accepts a candidate: the root itself.** MEASURED ([`mecanismo.json`](salidas-raices-mixtas/mecanismo.json), rehearsed):
> `_dentro("C:\", ["c:\"])` is **`True`**, and a sample of five grant
> **1** —`C:\` yes; `C:\Windows`, `C:\Windows\win.ini`, `C:\Users` and
> `C:\noexiste`, no. My original probe removed a branch from the `or` and published the conclusion as if it had dismantled both of them.
>
> **The verdict does not change, but the argument that held it does, and it was the one that bore the most weight.** Good motives are structural and do not depend on what the rotten root is:
>
> 1. **MONOTONY.** `_dentro` is an RW over the roots, and `_preparar` do not rewrite those who survive — go out with it `_norm(abspath(...))` of all time—. **Taking a term from an RW can only reduce the accepted set**, so rotting can't give anything new.
> 2. **And stronger: that access never existed.** With the previous code, a
>    `Confinamiento` **built** he could never contain a root of unity, because `_preparar` I was throwing before I returned it. **The poda does not remove an access that never existed**, and that closes the question without relying on inertia.
>
> This is pitfall 58 about my own work—the fact (“podar is safe”) was true and the cause I put on it was false—and the 44 about the most weighted sentence of the report: **zero**, because `_preparar` always rot and
> `puede_leer("C:\")` is untouchable from any surface.

And cut the flight yesterday: **N7 did not cause it the width of `C:\`**, it caused the `confinamiento = None`. The risk to avoid is not to "let a root go in": it is **produce the pair `confinamiento is None` + `sin_acceso = False`**.

---

## 4. The candidate table

Four policies, the four measures **in the same batch** (§3 of `CLAUDE.md`):

| | what it does |
|---|---|
| **A — reject** | today: a root that does not confine invalidates the whole |
| **B — rot** | discard those that do not confide; the guard R6 he's still on his feet |
| **C — rot without guard** | like B but without R6: never |
| **E — accept** | relax R3 and admit the root of unity |

> **Pitfall 116.** The candidate A is not a double: it is the literal reimplementation of the `_preparar` today, **the subject with the default preserved on purpose**.
> Without it, after the arrangement the table would have to be compared with the rows of "before" would have to go to look for them to another batch, where they would no longer be comparable.

### 4.1 Reading does not decide — MEDICAL

Eight sets of roots × four real goals of the album ([`candidatos.json`](salidas-raices-mixtas/candidatos.json)). `L` = reads,
`.` = denies; objectives are O1 legitimate root, O2 an undeclared brother, O3 other unit, O4 bass `C:\` outside the legitimate.

| row | To refuse | B rot | C without guard | To accept |
|---|---|---|---|---|
| 1 only legitimate *(control)* | `L...` OK | `L...` OK | `L...` OK | `L...` OK |
| 2 only root unit *(N7)* | OK | OK | `....` OK | `....` OK |
| **3 MIXED, bad first** *(N35)* | **MAL** | `L...` OK | `L...` OK | `L...` OK |
| **4 MIXED, good first** | **MAL** | `L...` OK | `L...` OK | `L...` OK |
| 5 two invalid results | OK | OK | `....` OK | `....` OK |
| 6 two good | `L...` OK | `L...` OK | `L...` OK | `L...` OK |
| **7 MIXED with UNC** | **MAL** | `L...` OK | `L...` OK | `L...` OK |
| 8 empty | OK | OK | `....` OK | OK |

**A fails in the 3 mixed rows. B, C and E close the 8 all three.** That's a plateau 51), and the edge must be searched on another axis.

> **A defect of my own harness, corrected before publishing.** The first version used a wait **fixed** with `O1 = True` in the eight rows, and in the three that do not declare the legitimate root (2, 5, 8) that is false: there the right thing is to deny the four. The column OK/MAL went deceptive in 3 of 8 ranks and dialed MAL to candidates who were successful. **Awaited that does not depend on the entry is not a expected.**

### 4.2 What you decide: the pair that comes to the consumer — MEASURE

Two surfaces, because the pitfall 26 measures what it costs to look at one ([`superficies.json`](salidas-raices-mixtas/superficies.json)). `sa` =
`sin_acceso`, `cN` = `confinamiento is None`.

**Area NÚCLEO** (`FileX._resolver`, the CLI, watcher and API track):

| row | A | B | C | E |
|---|---|---|---|---|
| 1 control | ok | ok | ok | ok |
| 2 only root unit | ok | ok | ok | ok |
| **3 MIXED** | **DENIEGA_DE_MÁS** | ok | ok | ok |
| **7 MIXED with UNC** | **DENIEGA_DE_MÁS** | ok | ok | ok |

**MCP surface** (`Raices.asegurar`):

| row | A | B | C | E |
|---|---|---|---|---|
| 1 control | ok `sa=F cN=F` | ok `sa=F cN=F` | ok `sa=F cN=F` | ok `sa=F cN=F` |
| 2 only root unit | ok `sa=T cN=T` | ok `sa=T cN=T` | **MIENTE** `sa=F cN=F` | **MIENTE** `sa=F cN=F` |
| **3 MIXED** | **DENIEGA_DE_MÁS** `sa=T` | ok `sa=F cN=F` | ok | ok |
| **7 MIXED with UNC** | **DENIEGA_DE_MÁS** `sa=T` | ok `sa=F cN=F` | ok | ok |

**Balance on 32 cells: B closes the cells 8 of 8 on the two surfaces.** To deny more in 4; C and E lock the access but in the row 2 declare
`sin_acceso = False` having **zero** real Access — The pitfall 44: an honest field (“confining exists”) next to a false promise (“you have access”). It is not escape, but it is a consumer who is lying to.

> **Second defect of harness, and this did produce a false cell.** The row 7 of MCP `ok` for candidate A, which would have made him look better than he is. **I wasn't measuring an UNC**: my double session built the URI as `"file:///" + ruta`, about `\\servidor\recurso` gives
> **five bars** and becomes deformed — it is no longer a resource root, so confine— ([`unc.json`](salidas-raices-mixtas/unc.json)). This is pitfall 38/91:
> the harness killed his subject and the result seemed good
> `DENIEGA_DE_MÁS` on the two surfaces, which is the coherent.

### 4.2bis The THIRD surface, from end to end: the actual CLI — MEASURED

That the nucleus covers the CLI, the watcher and the API is true and is a
**deduction**, so it's smiling: `sonda_cli.py` starts `python -m filex` **as a process**, with `--raiz` repeated, and read the verdict **of the disc**, not the message ([`cli.json`](salidas-raices-mixtas/cli.json)):

| case | `rc` | ¿output? | bytes | what it says |
|---|---|---|---|---|
| **`--raiz C:\ --raiz <legítima>`, incoming** | **0** | **yes** | **13 516** | convert |
| `--raiz C:\ --raiz <legítima>`, input **outside** | 1 | no | 0 | `NO CONVERTIDO — ruta no accesible` |
| **`--raiz C:\` alone** *(N7)* | **2** | **no** | 0 | `sin raíces de lectura accesibles: FileX no arranca (R6)` |
| control: `--raiz <legítima>` alone | 0 | yes | **13 516** | convert |

**The mixed case produces exactly the same 13 516 bytes that control**, and the three unlinks have **three different output codes** —0, 1 and 2—, so a script can separate them without reading the message 25: here `rc` **yes** distinguishes «I made», «I deny it» and «not in a rage».

### 4.3 The Axis of the SCRITURA, and the exact form of the arrangement — MEASURED

The guard R6 of the `__init__` look **only reading**. When rotting, a new path appears until `escritura == []` ([`escritura.json`](salidas-raices-mixtas/escritura.json)):

| row | To refuse | **B1** prune silently | **B2** rot and warn |
|---|---|---|---|
| 1 both good | escr=1, yours ✓ | escr=1, yours ✓ | escr=1, yours ✓ |
| 3 written `[]` | escr=0, deniega | escr=0, deniega | escr=0, deniega |
| **4 only root of unit** | **starts** | **escr=0, denied in SILENCI** | **starts** |
| 5 MIXED writing | starts | escr=1, yours ✓ | escr=1, yours ✓ |
| 6 mixed reading, good writing | starts | escr=1, yours ✓ | escr=1, yours ✓ |

**Control that prevents fixing a non-existent problem** (pitfall 58): today, without touching anything, `Confinamiento([legit], [])` **already** with `escritura=[]` and denies all writing. **The state is not new**; what B1 I'd add it's a way *silent* to get to him where there was a mistake before.

Both deny writing, so B2 **it doesn't catch a single access** — and therefore it is not chosen “for security”, that would be the pitfall 51 it's chosen because **B1 relax the row 4 without winning anything** and B2 it remains identical to today.
The condition separates “I did not declare writing» (`[]` or `None`: legitimate, is only-reading or inheriting) of "I declared writing and no confine" — the
**pitfall 43** on another remedy.

**Decision: B2.**

---

## 5. The demonstration that yesterday’s escape is not reopened — MEASURED

It's the part that matters, and it's not argued: it's measured ([`sonda_regresion.py`](salidas-raices-mixtas/sonda_regresion.py)) cumshot **the real code** before and after, with **the same base of routes** for cells to be comparable ([`comparacion.json`](salidas-raices-mixtas/comparacion.json)):

| row | before | after | class |
|---|---|---|---|
| 1 only legitimate *(control)* | ok | ok | SIN_CAMBIO |
| **2 only root unit — N7** | **ValueError** | **ValueError** | **SIN_CAMBIO** |
| 3 MIXED, bad first | ValueError | ok | RECUPERA_ACCESO |
| 4 MIXED, good first | ValueError | ok | RECUPERA_ACCESO |
| 5 two invalid results | ValueError | ValueError | SIN_CAMBIO |
| 6 two good | ok | ok | SIN_CAMBIO |
| 7 MIXED with UNC | ValueError | ok | RECUPERA_ACCESO |
| 8 empty | ValueError | ValueError | SIN_CAMBIO |
| 9 only root of unit | ValueError | ValueError | SIN_CAMBIO |
| 10 MIXED writing | ValueError | ok | RECUPERA_ACCESO |
| 11 written `[]` | ok | ok | SIN_CAMBIO |

**7 SIN_CAMBIO · 4 RECUPERA_ACCESO · 0 GANA_ACCESO_INDEBIDO · 0 PIERDE_ACCESO.**

The three things that had to be shown, and where they are:

1. **N35 closed** — the 4 mixed rows recover their legitimate root.
2. **N7 I don't reopen** — the row 2 returns **SIN_CAMBIO**: keep throwing, MCP keeps on putting `sin_acceso = True` and `confinamiento = None`.
3. **No escape** — the ranker counts as improper any target earned that is not the own root declared (O1). Appear **zero**.

And the structural property that supports it, not just the cells: **only QUITA**. The effective set is a subset of what is declared; there is no way that the pruning adds a root. There is a test that affirms it.

---

## 5bis. The edges: the rare forms of root — MEASURED

The two properties that hold the decision—the inert root grants nothing, and can only remove—are measures on the forms **normal** but a white list is written by a human or a MCP client, and rare forms are just where the fault lives. `sonda_bordes.py` sweep nine, **with the same victim always and out of all root legitimizes** ([`bordes.json`](salidas-raices-mixtas/bordes.json)):

| form declared | effective reading | ¿reads `C:\Windows\win.ini`? |
|---|---|---|
| `<base>\..\..\..\…` (climb to the unit) | `ValueError`: don't start | no |
| `<legit>\..\..` + `<legit>` | the temporary father + `legit` | no |
| `c:\` (tiny) + `<legit>` | `legit` | no |
| `C:/` (bar unix) + `<legit>` | `legit` | no |
| `C:` (without bar) + `<legit>` | `legit` | no |
| `\\?\C:\` (extended prefix) + `<legit>` | `legit` | no |
| `""` (empty chain) + `<legit>` | the `cwd` + `legit` | no |
| `C:\` repeated + `<legit>` | `legit` | no |
| `C:\` + `c:/` + `C:` (three forms, no useful) | `ValueError`: don't start | no |

**0 cases with undue access 9**, and the harness returns `rc=1` if any one had it. Two rows deserve comment:

- **`<legit>\..\..` preserves the temporary father**, and it is correct: the user declared that root, even more broad than it seems when reading it. The poda does not intervene, because that directory **yes** confine.
- **The empty chain preserves the `cwd`** — the finding of §2, that **it's not from this change** (it was already happening before) and it remains `PENDIENTE`.

---

## 6. The cost, by surface — MEASURE

Pitfall 28 oblige: *denying by white list costs 9,4 μs and “there is but no» 193,3 µs —×20,6— e equals above converts the rejection into a DoS amplifier*. **Prediction registered before measurement:** the path of denial does not move, because N35 just play `_preparar` and the `__init__`, that run once when they build, and it doesn't touch `resolver()` not a line.

The **two versions are loaded in the same process and measured intercalated** —the old one extracted from the git blob from the previous commit, not reimplemented—because comparing two runs would be to compare two tandas (§3 and pitfall 59).
Three tandas, n=9 x 2000 repetitions ([`coste_tanda1.json`](salidas-raices-mixtas/coste_tanda1.json), [`coste_tanda2.json`](salidas-raices-mixtas/coste_tanda2.json), [`coste_tanda3.json`](salidas-raices-mixtas/coste_tanda3.json)):

| case | batch 1 Δ | batch 2 Δ | batch 3 Δ | ¿it's over the noise? | verdict |
|---|---|---|---|---|---|
| deny, cut in R1 | +0,113 µs | **−0,149 µs** | +0,247 µs | no, not at all | **it's not moving** |
| denying, “there is but not» | +0,149 µs | +0,047 µs | **−1,031 µs** | no, not at all | **it's not moving** |
| allow valid route | +18,96 µs | +5,23 µs | +11,55 µs | no *(noise 225 / 97 / 75 µs)* | **it's not a measure** |
| build simple root | +0,118 µs | **−0,268 µs** | +0,465 µs | no, not at all | **it's not moving** |
| **build MIXED** | **+14,90 (×5,94)** | **+15,91 (×5,30)** | **+13,15 (×4,90)** | yes | **is the real cost** |

**In the first four the sign is reversed between the tandas** —the two paths of denial change in sign, each in a different batch—which is the signature of pure noise and not of an effect (pitfall 36). **In the fifth the sign is preserved in the three and the magnitude moves little**, so that's the cost.

**How to read that ×5,9, because he's called a fool** (pitfall 88): it's not a regression, it's just that **the old version aborted in the first root without finishing his job**. The ratio compares “doing” against “rendid” **+13 to +16 μs once by construction**, compared with the 1 169,7 μs of destination lock and ~484 μs of the lock that the project itself already pays for conversion.

**And what the pitfall 28 I asked to know it is clean: the path of denial pays nothing, so the rejection does not become DoS amplifier.**

---

## 7. The tests, and the test that they are not vacuous — MEASURE

**12 tests on two surfaces**: 9 in `pruebas/test_hito1.py::RaicesMixtasN35` (on `Confinamiento` and `FileX._resolver`) and 3 in
`pruebas/test_hito4.py::RaicesMixtasPorMCP` (on `Raices.asegurar`).

A `assert` that never discriminates is indistinguishable from one that is fulfilled (pitfall 109), so they were measured **against the code before N35** ([`discriminacion_antes.json`](salidas-raices-mixtas/discriminacion_antes.json), [`discriminacion_despues.json`](salidas-raices-mixtas/discriminacion_despues.json)):

**8 of the 12 flaws.** AND **the 4 that happen in the two versions are exactly the ones that affirm what should NOT change**, that is what is asked of them:

- `test_podar_NO_reabre_N7_sin_ninguna_raiz_util_sigue_sin_arrancar`
- `test_si_NINGUN_root_confina_se_sigue_diciendo_SIN_ACCESO`
- `test_no_declarar_escritura_sigue_siendo_legitimo`
- `test_que_concede_de_verdad_una_raiz_de_unidad_SIN_podarla` — affirms the mechanism of `_dentro`, that this change does not touch

> **The count I published first —«10 of 11»— was FALSO, and it was for the harness.** `pruebas_ANTES.txt` it was generated with a `grep` on `unittest -v`, and that format has two pitfalls: **print the first line of the DOCSTRING** instead of the name when the test has one — so the only non-docstring test came out in the file **without verdict**, and 1 of the 11 it wasn't in the versioned evidence—and **the `subTest` print a line by subcase**,
> so that there was **13 lines for 11 tests**. From there «10 fail” and «3 pass» add 13. This is pitfall 48 —publish a size that doesn't fit with its elements—and the 103 —a harness that discards part of your output has measured and has not learned—.
>
> Replaced by `sonda_discriminacion.py`, group by **test method** with a `TestResult` and **registers in the JSON which code you measured** (`codigo_medido: "poda"` / `"rechaza"`), that is the control of identity that the pitfall 119 requires.

Plus, **the 8 tests of N34 remain discriminated against with my change in place**: reverted `filex/mcp.py` to `82cf1f3` (before yesterday), **4 of 8 fallen**, including the N7. My arrangement has not made them void, which is what the pitfall 65 - Yes.

> **Two fake greens of their own, hunted on time.**
>
> **(to)** The first pass of this test gave **«11 OK» about the code supposedly reversed**, and for a moment it seemed that my tests were not testing anything. **The cause was harness: `git stash push` about a file already committed, it's NOT OK, and it doesn't say** — returns 0 and leaves a list of empty stash. The condition that he claimed to reproduce was not given (pitfall 38/91).
> Now it's checked with `inspect.getsource` **before** to believe the result.
>
> **(b)** `test_declarar_escritura_y_que_ninguna_confine_es_un_ERROR` I was in the two versions: before I was throwing from `_preparar`, now from the new guard — **same verdict, different mechanism**, so a `assertRaises` I didn't show anything, checking that the message talks about the
> **write**, discrimination: 9 judgements to 10.

---

## 8. The suite, with its four statements (pitfalls) 94 and 101)

```
501 passed · 3 skipped · 0 failed · 179 subtests · 208,05 s
```

1. **Interpreter** — `.venv-mcp-filex\Scripts\python.exe`, **win32, 3.11.9**.
   Tests `win32` (`os.replace`, mutex `Global\`, DACL, names 8.3) yes, they do.
2. **Environment** — **Docker up** (29.4.3) with `filex-c13`,
   `gotenberg/gotenberg:8` and `python:3.12-slim-bookworm` present: the milestone 5 and the actual cancellation of container **executed**. Corpus of materialized LFS (`corpus/imagen/tipico.png` = **42 855 B**, not a pointer).
3. **What was left out of it** — the **3 jumped**, the same three of the reference and the three declared: `test_hito4.py:221` (no real pair rasterizes to a target with text on this machine), `test_hito6.py:186` (missing the raster
   `preparar_h6.py`) and `test_hito6.py:697` (requests `FILEX_PRUEBAS_SIDECAR=1` and the card).
4. **Machine state** — **She wasn't clear, and she checked instead of assuming it**: CPU to **44–47 %** with **9 processes `python`** throughout the session, and the level witness of the cost probe gave **45–48 ms** the GPU lock was in the middle to launch a process **free** and the card was not used **208,05 s** compared with the **221,52 s** the reference; the first pass, with the most loaded machine, took
   **252,62 s** about the same code minus a test. **Time is not comparable between tandas** (§3); the count yes.

**Against the reference 489 passed · 3 skipped · 175 subtests: +12 and test +4 subtests, which are exactly mine** (12 tests, of which 2 they're wearing a haul 2 subtests each.

*(The first time he gave **500 passed en 252,62 s**; the 12 are 11 more than the one that left the empty test that found the review —§7—, and the 44 s are less the machine, which was clearing: the number of tests is comparable between tandas and the time not, §3.)*

And the print didn't move: `test_sondeo` gives **48/48**, so not the change of
`confinamiento.py` nor the docstring of `mcp.py` any of the sealed edges expire.

---

## 9. What I refuted

1. **My starting hypothesis, about the subject** (§3). I came in thinking I'd accept `C:\` as a root would be the escape — "the whole unit would be read"—and the first board said otherwise **inert**: denies the four goals, including one literally below. And that cuts the flight yesterday: **N7 did not produce the width of `C:\`, the production of the
   `confinamiento = None`.**
2. **My own harness, twice** (§4.1, §4.2): a waited fixed that marked MAL to candidates who were successful, and a double that deformed UNC and gave the candidate to a cell `ok` that he did not correspond.
3. **My own proof of discrimination** (§7): the `git stash` which did not stasheaba, and a test that passed in the two versions by different mechanisms.
4. **My own refutation of the point 1** (§3), that found an independent review and not me *«`C:\` opens the whole unit»* I wrote
   *«he doesn't grant anything»*, and **was also false**: I dismantled a branch of a branch of a candidate `or` I've just published the conclusion as if I've dismantled them both. **The verdict hangs because good motives were other** —monotony, and that access never existed—but the most weighted phrase was wrong.
5. **The test that exactly shielded that point was VACUA** (pitfall 109, about my own work). `test_una_raiz_inerte_no_concedia_NADA...` construction
   `Confinamiento([legit, inerte])` and claimed that nothing under the root of unity was read — true, **but because `_preparar` I already had it**, not because he was inert `assert` I couldn't distinguish the two things `_dentro` with root **present**, and then measure the actual fact.
6. **The count of discrimination** (§7): «10 of 11» they were 13 lines for 11 tests.

---

## 10. What's left of the PENDING

1. **`_uri_a_ruta` breaks the UNC roots in canonical form — MEASURED, without fixing.** `_uri_a_ruta("file://servidor/recurso")` —the way RFC sends 8089 for a UNC—back **`\recurso`**: rejects the *authority*. A MCP client who declares a network resource as root ends up confined to a directory **local** that no one declared (`<unidad del cwd>:\recurso`), and that **yes** confine, so no guard steps, four bars
   (`file:////servidor/recurso`) succeeds. **Is not N35 I didn't touch it**;
   need to decide which forms of URI are accepted, which is a line of its own.
2. **The root `""` build** and confine in the `cwd` of the process, in silence (§2). Same case: it is a decision on the input vocabulary, not on the policy of N35.
3. **The pod is silent.** Today no one finds out that a declared root was discarded. For MCP that is correct — the client still has access and there is nothing to fix — but a `--raiz C:\ --raiz D:\datos` in the CLI, she can also say nothing. **I didn't add it because I didn't measure it**: I don't know if a warning helps or if it just adds noise, and the pitfall 51 says a remedy that doesn't catch anything is no safer.
4. **All this is Windows.** In POSIX the only inert root is `/`, and the UNC case does not exist. The test is written for the two platforms (`/` as an inert root), but **measured, it's only Windows**.

---

## 11. For the teacher — proposed text

**I haven't touched it `ESTADO-Y-REPARTO.md`, `CLAUDE.md` nor `PLAN-ORQUESTADOR.md`.**

### ⚠ `ci/integridad.py` remains in 8 of 9, and the ninth is that prohibition

```
MAL  informes-registrados   100 informes, todos citados
        raices-mixtas.md
```

`informes_registrados()` demands **all `bench/*.md` is quoted in
`ESTADO-Y-REPARTO.md`**, so the new report can't pass the check without editing the file that the order forbids me to touch. **The other eight pass**, including `manifiestos` —that only got green when commiting, because it comes out of `git ls-files` and not `glob`: pitfall 104 working—.

With any of the three texts below sticked, it's in 9 of 9.

### About the pitfall 115: **you don't need to archive this branch**

This report and its `MANIFIESTO.md` quote **two** commits, and both survive `--squash`:

- **`a4dc3f3`** — the tip `main` before this branch, used as the "code before" in the cost probe and in the reproduction orders.
- **`82cf1f3`** — the commit before yesterday, to check that the tests N34 remain discriminated against.

**The first version was quoted `aab61bb`, that is only in my branch and would have died in the merger.** It was replaced after checking that the blob
`filex/confinamiento.py` is **the same** in both (`db24918f8353aba6ec796973d838d19dfc470d1c`), so the new date points out exactly the same code, it's the way out that the pitfall 115 recommended —*quote something that survives*— and here you could not lose anything, because what the date proves is **what code was measured**, not a temporary order.

### ((a) Row of table §1 — the one that fixes the IC

> | 04/09 | **`bench/raices-mixtas.md`** (worker5, `nucleo/raices-mixtas`) | **`N35` closed PODANDO, and yesterday's escape reverse is closed without reopening.** A root that does not confine is discarded, does not invalidate the whole: a client who declares `["C:\", <legítimo>]` the legitimate one **4 candidates × 8 rows × 2 surfaces** (core and MCP), not with an intuition. **The demonstration that it does not reopen N7 is the same probe over the code before and after, with the same route base: 11 rows, 7 SIN_CAMBIO and 4 RECUPERA_ACCESO, with HOW TO GET EVIDED INFORMATION AND THE N7 identical.** The path of denial **he pays nothing** (pitfall 28: the delta is under the noise and **the sign is reversed between the three tandas**); the only thing that moves is to build with mixed roots, ×4,9–5,9 **once** —and that ratio compares “to do the job” against “aborting in the first element”, not a regression—. 12 new tests on two surfaces, **8 of the 12 red against the previous code** and the 4 that happen in both are just those who affirm what should not change. **It refutes itself SEIS times**, and the most important one did not see it: an independent review found that the sentence that held the decision —*«the root of unity is inert, it grants nothing»*— **was fake** (grant 1 candidate 5, herself) **and that the test that shielded her was vacuous**. The verdict holds because good motives are structural—the RW's monotony, and that access never existed—but it endured by lot **118** and **119** |

### ((b) The row `N35` of the inventory, which today is 🔴 OPEN

> | **N35** | *(current text)* … **CLOSED on 04/09/2026 per worker5** (`bench/raices-mixtas.md`): it **pruning** —the roots that do not confine are discarded one to one and `ValueError` remains for what R6 he always meant to say, *there's no left*—, chosen with 4 candidates 2 surfaces. **Not re-open N7: 0 inappropriate access to livestock 11 rows and cell N7 SIN_CAMBIO.** Cost: the path of denial is not moving; build with mixed roots, ×4,9–5,9 and once **corrects the reading we all made of R3**: a unit root does not confine too much — the double bar denies up to what is literally below — but **neither “nothing»**: gives the root itself. What makes the theorem “podar” is not that inertia but the **RW monotony** of `_dentro`, more than that access **it could never exist** with the previous code: `_uri_a_ruta` breaks the canonical UNC roots, root `""` confine in the `cwd`, and the pruning is silent | 🟢 **CLOSED** · `bench/raices-mixtas.md` |

### Proposed pitfall — the 118

> 118. **A `or` of two branches is disassembled ENTERO or has not been disassemblled, and the half that is forgotten is the one that sustains the conclusion — 04/09** (`bench/raices-mixtas.md` §3). R3 says *«a root that normalizes at the root of a unit does not confine anything»*, and I went in N35 reading it as “confine too much”: I expected to admit `C:\` I smiled, the opposite came out, and **I published the correction with the same defect as the
> original error**: *«it's INERTE, `_dentro` returns `False` for everything»*.
> `_dentro` is `c == r or c.startswith(r + os.sep)`; the double bar that produces
> `c:\` + `\` kill **the second** branch, and the first **accepts a candidate:
> the root itself**. MEASURED: `_dentro("C:\", ["c:\"])` is `True` and grants
> **1 of 5** my probe removed a branch, measured four goals that turned out to be the four descendants, and **never proved the only candidate that did happen**.
> **The expensive is not the mistake, it is what phrase it was about**: was the one holding the whole decision —*«remove an inert root can not remove access because it didn't grant any»*—, and the written test to armor it was **cowboy** (pitfall 109: built the object with the root **already rotten**, so he could not distinguish “he is inert” from “he took off”). The two things together are the pitfall 44 in its most dangerous form: **a false statement with a green test
> on top of the top**, and neither of them would have found it myself — found it an independent review **luckily**, because the good motives were other and structural: **((a) monotony** —`_dentro` is an RW on the roots and remove a term only reduces the accepted set—and **((b) Such access never existed**, because with the code above `Confinamiento` built could never contain a root of unity.
> **When you measure a preacher, list your branches and test a case of each;
> and when a test shields an assertion of what a CONCEDE value checks that the value is present when assessed.**

### Proposed pitfall — the 119

> 119. **`git stash push <fichero>` about a file already committed DOES NOTHING, and the harness that reverts to check that your test discriminates is GREEN — MEASURED el arnés que revierte 04/09** (same as above §7). To prove that 11 new tests were not vacuous (trampas 109) you have to run them against the code before, and the natural gesture is `git stash push filex/x.py`. **If the arrangement is already committed, there's nothing to stashear**: the mandate returns 0, leave the list
> of stash **empty**, do not print notice, and the test runs against the code
> **new** giving **«11 OK»** — that is exactly the look of *«my test goes through the arrangement and without him»*, the most alarming conclusion possible and completely false. The two readings that invite are the two bad: to throw a good test, or —worst — to rewrite them until they “fall”. What highlighted it was to ask the module what code had inside (`inspect.getsource(Confinamiento._preparar)`), and the correct form of
> reverting is `git checkout <commit> -- <fichero>`. **This is pitfall 38 about version control: record that the condition you say reproduce SE DIO, and do it by interrogating the subject, not the mandate you thought changed it.** Corolary that expands the 60 and the 109: **an A/B harness on two versions of a file needs a IDENTITY control** —check that the two versions are different—before one cell is believed; the cost probe
> of this report takes it inside and aborts if it is not complied with.
