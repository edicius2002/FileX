# Authority handling in file URIs (N37)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/uri-authority.md)

**worker7 · CPU lane · round 17 · 04/09/2026 · branch `cpu/uri-authority`**

> **Decision: A URI is RECHAZA *authority* network, does not translate to UNC.** The two policies close exactly the same leaks and do not break any legitimate root — they play on the candidates' table, 4 and 4—, so the decision can't make it detection: it takes the price. And the price of admitting UNC is measured and it's a known regression — **the destinies lock gives DOS
> DUEÑOS from the same file when the destination still doesn't exist**, that is the normal case of a converter and it is the pitfall 26 by a new alias.
>
> With an exception **no** it's a concession: `localhost`, RFCs 8089 §2 declares equivalent to *authority* “empty. Rejecting her too—the “severe” candidate—was breaking **2 of the 4 legitimate roots** it's the pitfall 51:
> the hardest threshold is not the safest.

---

## 0. What was required and what was delivered

| | |
|---|---|
| **Row** | N37 (plus the two open items that worker5 left written in `bench/raices-mixtas.md` and no one had registered) |
| **Delivery** | The decision with number behind, the arrangement, and the demonstration that **don't get rid of it N34 nor N35** |
| **Own lighters** | `filex/mcp.py`, `pruebas/test_hito4.py` |
| **Hanging outsiders touched** | **`filex/confinamiento.py`** — declared §5.1, it's from yesterday's round |
| **Outputs** | `bench/salidas-uri-authority/` with its `MANIFIESTO.md` |

---

## 1. The leak, reproduced and with its RAMS — MEASURED

`_uri_a_ruta` I was `urlparse(uri)` and used **only `p.path`**. `p.netloc` —the
*authority*— was lying on the ground without looking at it.

What that produces is not "the root is lost." It is worse, and it is what makes this line different from the previous two of the same family: **root is SUSTITUYE by another**, because `os.path.abspath` completes a path without unity with the process unit.

`sonda_uri.py` list **the three branches** of the preached and test one case of each (pitfall 118, which was born right next door: worker5 dismantled a branch of a `or` and published a false conclusion on the branch that did not prove
`2498f4b` (`sonda_uri_antes.json`):

| URI declared by the client | Branch | Effective root coming out | Confine? |
|---|---|---|---|
| `file:///D:/Work/research/FileX` | R2 letra-unidad | `d:\work\research\filex` | yes, correct |
| `file://servidor/recurso` | R3 sin-letra | **`d:\recurso`** | **yes — no one declared it** |
| `file://servidor/recurso/sub` | R3 sin-letra | **`d:\recurso\sub`** | **yes** |
| `file://///servidor/recurso` | R3 sin-letra | `\\\servidor\recurso` | yes, and it's not even a valid one |
| `file:///recurso` | R3 sin-letra | **`d:\recurso`** | **yes** |
| `file://` | R3 sin-letra | **the `cwd` of the server** | **yes** |
| `file:///` | R3 sin-letra | `d:\` | no: N35 the pruning |
| `http://…`, `""` | R1 no-file | — | it's ignored |

### 1.0 And a THIRD door to the same `cwd`, which found to list the branches *after* of the settlement

With the rejection of the *authority* already written and his green tests, I passed the list of branches again — and a residue appeared that none of the first two laps had touched:

```
file:///D:  ->  'D:'   ->  abspath = D:\Work\research\FileX\.claude\worktrees\agent-…
file:///C:  ->  'C:'   ->  abspath = C:\
```

**Having unity is not absolute.** `D:` is on Windows a route *concerning the unit*, and `abspath` the complete with **the current directory of that unit**. My first guard (`splitdrive(ruta)[0].endswith(":")`) I accepted it because unity has: `file:///C:` I was `C:\` **only because the current directory `C:` was his root**, I mean, the confinement
depended on a state of the process that no one had declared.

It closes with `os.path.isabs`, that's what separates `D:` of `D:\`. I write it down with your order because the lesson is method and not code: **the list of branches must be repeated after the arrangement**, because the arrangement changes the branches 118 applied to my own work, and it is the third place that was coming to the same `cwd` —`file://`, root `""` and
`file:///D:`— each by a different mechanism.

### 1.1 The expensive case, with routes that exist

It is not an example of laboratory. A client who declares the UNC root of a NAS:

```
URI declarado : file://nas-de-la-empresa/Work
_uri_a_ruta   : '\Work'
raíz efectiva : ['d:\work']
   puede_leer(D:/Work/research/FileX/CLAUDE.md) = True
   puede_leer(D:/Work/research/ASR)             = True   <- otro proyecto
   puede_leer(D:/Work)                          = True
```

The client requested a network resource and obtained **`D:\Work` whole**, with the research tree of another project inside.

### 1.2 And the *authority* was not decorative: two different URIs gave the same root

```
file://servidor/recurso -> ['d:\recurso']
file:///recurso         -> ['d:\recurso']
IDÉNTICAS: True
```

Two URIs who denote different things—a remote resource and a local route—slater in the same confinement. That’s the direct test that the discarded field was carrying information.

### 1.3 The leak is not tied by the server

`Raices._interseca` start with `if not servidor: return list(cliente)`. That is: **without `--raiz`, the roots of the customer pass whole**, without intersection that cuts them. The default case is the least protection has.

---

## 2. What Verdain customers emit — MEASURED, not deducted

`CLAUDE.md` §5: *to sound capacities in execution, not to deduce them*. The decision depends on whether the form is *authority* it's a rarity or the normal way.

### 2.1 The real customer

`srv_sonda_roots.py` —copy adapted from worker4 harness, as manda §1— requests
`roots/list` (that is a request **server → client**) and records the literal answer **Claude Code 2.1.260**, protocol `2025-11-25`:

```
capacidades del cliente : {"roots": {"listChanged": true}, "elicitation": {}}
respuesta a roots/list  : file:///D:/Work/research/FileX/.claude/.../salidas-uri-authority
```

**Empty authority and canonical form.** The normal case of the client used by this project **is not affected by any of the candidate policies**, and that is true: removes from the table the argument of “rejecting would break the customers».

### 2.2 The producers, in the two runtimes that matter

What I couldn't see is Claude Code with a `cwd` UNC (there is no UNC resource mounted as a session root). What can be measured is **the producer that the client uses inside**, and the other type of customer:

| Runtime | Input path | URI emitted | *authority* |
|---|---|---|---|
| Node 22.23.2 `pathToFileURL` | `\\servidor\recurso` | `file://servidor/recurso` | `servidor` |
| Node 22.23.2 `pathToFileURL` | `D:\Work\research\FileX` | `file:///D:/Work/research/FileX` | *(empty)* |
| Python 3.11 `Path.as_uri()` | `\\servidor\recurso` | `file://servidor/recurso/` | `servidor` |
| Python 3.11 `Path.as_uri()` | `D:\Work\research\FileX` | `file:///D:/Work/research/FileX` | *(empty)* |

**The two real producers emit exactly the way FileX translated wrong.** It is not a rebusted case: it is what comes out by default from a UNC route, and that is what RFCs 8089 it's a canon.

### 2.3 A finding that decides the exception: the two runtimes DISCREPAN in `localhost`

| | `new URL("file://localhost/D:/Work").host` | `urlparse(...).netloc` |
|---|---|---|
| Node | `""` — he's normalized | — |
| Python | — | `"localhost"` |

Node applies the WHATWG URL Standard and deletes `localhost`; Python delivers it as. **Without an explicit exception, the same legitimate root would work from a Node client and fail from a Python.** That cannot be deduced from the rule:
you have to execute the two.

### 2.4 The reference consumer is stricter than FileX

`fileURLToPath` of Node, about the ways FileX accepted:

| URI | Node | FileX (before)) |
|---|---|---|
| `file:///recurso` | **error**: `File URL path must be absolute` | `D:\recurso` |
| `file://` | **error** | the `cwd` |
| `file:///` | **error** | `D:\` |
| `file://servidor/recurso` | `\\servidor\recurso` (AC really) | `D:\recurso` |

The three that Node rejects, FileX turned them into invented local routes. In the fourth, Node does the right thing and FileX did the dangerous thing.

---

## 3. The Table of Candidates — Trace 51

*Before choosing, tabulate what catches and what breaks each candidate value.*
`tabla_candidatos.py` implements the four as pure functions and evaluates them against the **same** battery, measuring **what grants** each resulting root and not only what chain comes out (pitfall 70).

| Candidate | FUCKS | Untouched legit | Broken legit |
|---|---|---|---|
| **C1 ignore the authority (HOY)** | 1 of 4 | 4 of 4 | 0 |
| **C2 reject ALL authority** | 3 of 4 | 2 of 4 | **2** |
| **C3 reject safe `localhost`** | **4 of 4** | **4 of 4** | **0** |
| **C4 translate to UNC** | **4 of 4** | **4 of 4** | **0** |

- **C2 is the “severe” candidate, and it is a better-looking regression.** Rompe
  `file://localhost/D:/Work` and `file://LOCALHOST/D:/Work`, RFCs 8089 §2 declares identical to `file:///D:/Work`. It's literally the set-up of the pitfall 51.
- **C3 and C4 empatan.** No detection separates them, so the decision has to go out of another place, and that site is §4.

---

## 4. Why it is RECHAZA and does not translate to UNC — the number you decide

Here is not worth “UNC is not measured, so no». **Yes, you could measure it**:
`sonda_unc.json` finds UNC resource accessible on this machine (`\\localhost\D$`, 48 entrances), so C4 it really sounded like.

### 4.1 C4 it works — and that's not enough

`sonda_c4_unc.json`, with root `\\localhost\D$\Work\research\FileX`:

```
construye              : True      lectura: ['\\localhost\d$\work\research\filex']
resolver (dentro)      : OK
resolver (fuera)       : Denegado: ruta no accesible
```

Confine, grant in and deny out. If the question was “Can you?”, the answer would be that yes.

### 4.2 But the alias is NOT collapsed, and that the project has already paid for it

```
realpath de la UNC     : \\localhost\D$\Work\research\FileX
realpath de la LOCAL   : D:\Work\research\FileX
realpath las iguala    : False
mismo objeto NTFS      : True   (st_dev=553714096, st_ino=10414574138295902)
```

**Same object, two names, and `realpath` not the boards.** This is pitfall 33 about another resource — that was the short name 8.3, and he gave *two owners of the same file*—. Immediate consequence, measurement: a local root **deniega** the UNC form of the same file and a UNC root **deniega** the local; `_interseca` returns
`[]` in the two directions.

### 4.3 And where he bites is in the lock, in the NORMAL case

`filex/nucleo.py::_clave_destino` **no longer names UNC** in his docstring, among the aliases that the lexic key does not close, and his defense —`_identidad_destino`, with
`st_dev`+`st_ino`— bears written to the side the condition that limits it: *«only if the EXISTE file... in the normal case the destination is not yet»*.

`sonda_alias_destino.json`, **with positive control**:

| Status | Lexic keys | Identity key | Shared keys |
|---|---|---|---|
| **Destination that does not exist** (normal case) | different | `null` in the two | **0 → Two owners** |
| A destination that exists *(control)* | different | **identical** (`id:553714096:1970324837519158`) | 1 |

Positive control is what makes the line above useful: without it, a "no match" does not distinguish *the alias doesn't close* of *the probe doesn't look at what she thinks*.

**That's why he refuses.** Admitting UNC roots requires closing that half of the lock before — it is another row, not a side effect of it. And as C3 and C4 empatan in detection, **C4 he doesn't buy anything in exchange for that debt**.

### 4.4 And rejecting is monotonous

`_dentro` is an RW on the roots. Downloading an EU can only **remove** a term, never to grant. It is the same structural argument (a) with which N35 held his prudence, and it's worth it here.

---

## 5. The other two worker5 open items

### 5.1 The root `""` I was just fine `cwd` — CLOSED *(and plays a foreign file)*

```
Confinamiento(['']) -> lectura = ['d:\work\research\filex\.claude\worktrees\agent-a146f8a533c52cb89']
   concede el cwd: True
```

Is **the same family as N37**: `abspath("")` it turns “nothing” into “here,” so the declared and the effective stops from coinciding. And it comes through the CLI, which passes
`--raiz` such as: an empty environment variable in a script is enough.

> **Mandatory declaration:** the arrangement goes on **`filex/confinamiento.py`**, that is from yesterday's round and it's not my file:
> `_preparar` it can empty root — three lines, same discipline as N35— and the method is added `_podadas`, that **does not change any decision**: he just says what he got out `resolver`, `_dentro` nor `_lexico_ok`.

To "do not declare" to "declar something that does not confine" is the pitfall 43, and here both of you end up on purpose in the same place: `ValueError` of R6, without access.

### 5.2 The pruning of N35 was MUDA — CLOSED

N35 he came to rot instead of invalidating the whole, but he does it in silence:
nobody knows what roots they fell off and how R4 obliging a message, the operator sees the consequence (`ruta no accesible`) and never cause it, it's the pitfall 44 by default — behavior is correct and there is no place to see it.

Now it is recorded by the channel that already existed (`FILEX_MCP_REGISTRO_ROOTS`), with
**the two separate causes**, that is the pitfall 25: from the outside they look.

```
…  root_descartado  motivo=uri_no_traducible  uri=file://servidor/recurso  pid=…
…  root_descartado  motivo=raiz_no_confina    raiz=C:\                     pid=…
```

If no one declares the variable, nothing is written and it costs nothing. And a registrar who knocks down the server is not a registrar: the `except OSError` is the same criterion that I already used `invalidar()`.

---

## 6. The dominant risk: to demonstrate that N34 and N35 THEY'RE VIVOS

This is the third round followed on the white list. N34 closed a leak that
**opened more**, N35 the one who **I was closing more**, and both lived in it
`except`. That the suite passes shows nothing: what to prove is that the tests of those arrangements **remain discriminated against**.

`ab_discriminan.py` mount each version of the code in a **copy** tree —the living tree is not touched (tramp 84)—, revert with `git show <commit>:<fichero>` —never with `git stash push`, that on a already committed file returns 0 and he does nothing (**pitfall 119**, of yesterday)—and **checks the identity before a cell is believed**.

### 6.1 Identity control: the versions contrast

| File @ version | `sha` current | `sha` old | Distinctive? |
|---|---|---|---|
| `filex/mcp.py` @ antes_de_N37 (`2498f4b`) | `f493bbfadd50d81e` | `4b89ae49e2fd3c56` | yes |
| `filex/mcp.py` @ antes_de_N34 (`82cf1f3`) | `f493bbfadd50d81e` | `2f15c7b9f383014b` | yes |
| `filex/mcp.py` @ antes_de_N35 (`a4dc3f3`) | `f493bbfadd50d81e` | `471f4c06bfa18843` | yes |
| `filex/confinamiento.py` @ antes_de_N37 | `040364bcc3ee9024` | `42056ea259ccc2f1` | yes |
| `filex/confinamiento.py` @ antes_de_N35 | `040364bcc3ee9024` | `1a9e8fb20dc5262b` | yes |

AND **the three versions compile** in all cells (trampas 60: AST Test — or any A/B — can go green because the source does not compile).

### 6.2 Ten cells — 10 of 10 -

| Code version | Tests | Required | He's out | `failed` | Class of error |
|---|---|---|---|---|---|
| ACTUAL | N37 (of mine) | green | **green** | 0 | — |
| ACTUAL | N34 | green | **green** | 0 | — |
| ACTUAL | N35 by MCP | green | **green** | 0 | — |
| ACTUAL | N35 in the core | green | **green** | 0 | — |
| antes_de_N37 | N37 (of mine) | **red** | **red** | 17 | assertion |
| antes_de_N34 | N34 | **red** | **red** | 3 | `AssertionError` |
| antes_de_N35 | N35 by MCP | **red** | **red** | 3 | `AssertionError` |
| antes_de_N35 | N35 in the core | **red** | **red** | 7 | `AssertionError`, `ValueError` |
| antes_de_N37 | N34 | green | **green** | 0 | — |
| antes_de_N37 | N35 by MCP | green | **green** | 0 | — |

The three things to read here:

1. **My test is not vacuous**: **17 failures** against the code before «13 passed» does not distinguish a test that shields one that decorates — and that is exactly the result that the pitfall 119 manufactures when the revert does not revert.
2. **N34 and N35 continue to discriminate**, and **for their assertions**, not by a load error (pitfall 25: a red one must know what it is. The tests that fall are exactly the ones that document those arrangements:
   `test_un_fallo_no_sella_NADA_ni_con_raices_de_servidor`,
   `test_una_raiz_que_no_confina_es_SIN_ACCESO_no_sin_confinamiento`,
   `test_un_root_que_no_confina_NO_le_quita_al_cliente_los_que_si`,
   `test_y_el_confinamiento_que_queda_sigue_DENEGANDO_lo_de_fuera`,
   `test_una_raiz_que_no_confina_NO_se_lleva_por_delante_a_las_demas`.
3. **Cross-control**, that is the one that closes the question of the order:
   `antes_de_N37` —my starting code, without my change— N34 and N35 appear
   **green**. So the reds of the rows 6-8 produces reversing *those* arrangements, and not mine.

### 6.3 And a new test explicitly watches not undone N35

`test_y_el_root_de_red_NO_le_quita_al_cliente_los_que_si_valen`: with
`["file://servidor/recurso", <directorio legítimo>]`, the legitimate survival —`sin_acceso = False`, confinement with a single root— **and** the local route that the network root produced before is denied. If you reject the *authority* I'd take the whole white list forward, it would be N35 reopened by another door.

---

## 7. Cost — cheat 28

*Denigation by white list costs 9,4 μs and “there is but no» 193,3 µs (×20,6), e equals above converts the rejection into a DoS amplifier.* So the question is not how much the arrangement costs, but **if you get a job on the path of denial**.

**Don't put it in, and it's measured instead of being asserted.** `_uri_a_ruta` run once by root and **once a session** (`asegurar` seals with `_resuelto`), and
`Confinamiento.resolver` —the way the pitfall 28 measures—does not change a line.

Measured **paired in the same batch** (pitfalls 59 and 79), with the old version taken from the blob `2498f4b` and executed as, not rewritten memory.
Three tandas, because a small difference within a batch is not a measure (pitfall 36) and what is published is the **preserved sign**:

| Battery `_uri_a_ruta` | t1 | t2 | t3 | Read |
|---|---|---|---|---|
| ratio new/old, URI **accepted** | 1,065 | 1,321 | 1,215 | something more expensive, about 3-4 µs |
| ratio new/old, URI **rejected** | **0,846** | **0,978** | **0,920** | **more BARATO in the 3** |

The path of rejection is abarata because it cuts before: it does not reach the `unquote` and the
`normpath`. It's the good direction of the pitfall 28.

And the control that the other way did not move, on this machine and this batch:

| `Confinamiento.resolver` | t1 | t2 | t3 |
|---|---|---|---|
| `prohibido` (short R1) | 10,80 µs | 6,3 | 5,9 |
| `no_existe` (pay `realpath`) | 222,21 µs | 152,8 | 146,8 |
| **ratio** | **20,58×** | 24,25× | 24,99× |

The ×20,58 **reproduces the ×20,6 that published the pitfall 28**, what is a control of the instrument measuring what it says. *(Absolute numbers of different tandas are not comparable — §3 of `CLAUDE.md`; ratio yes.)*

The new layout, measure **isolated** and not by difference between two totals (trampas 36): `_podadas` costs **10,2 µs**, once per MCP session.

---

## 8. The Suite — THE FOUR Statements

Pitfalls 94 and 101: a count without his four statements doesn't say what was executed.

| Declaration | Value |
|---|---|
| **1. Interpreter** | `.venv-mcp-filex\Scripts\python.exe` — **Python 3.11.9, win32** |
| **2. Environment** | **Docker 29.4.3 up** (`docker info` returns) |
| **3. What was left out of it** | *(see the count down)* |
| **4. Machine state** | **NOT cleared: another agent working on documentation**, declared by the order and not checked by me |

### 8.1 And TOS tandas were discarded before the good — pitfall 84

*«As long as there's a batch running, the code that measures and the one that measures itself doesn't touch.»* The unfinished **twice**, the two for the same reason — keep polishing while the suite ran from the background — and the two sodas are thrown whole. It is not a ceremony: what hurts is not the run that dies, it is the one that **keep returning a number** of a version that no longer exists.

What they gave, and why they quote equally (they are informative, not the measure):

| Batch | Result | Status |
|---|---|---|
| 1a (contaminated) | 1 failed · 512 passed · 3 skipped · 195 subtests · **296,65 s** | discarded |
| 2a (contaminated)) | **0 failed** · 513 passed · 3 skipped · 195 subtests · **199,18 s** | discarded |
| 3rd (cleaning)) | *§8.2* | **the one that counts** |

And tip brings a good data: the only one fault was
`test_cancelacion_procesos.py::DuenoMuerto::test_sin_deteccion_el_trabajo_se_queda_working_para_siempre`, and in the 2nd — with almost the same code and the machine quieter, 199 compared with 297— **not reappeared**. This is pitfall 101 again: that module is sensitive to the state of the machine §8.3.

### 8.2 The count

```
514 passed · 3 skipped · 0 failed · 198 subtests · 191,81 s
```

with `.venv-mcp-filex\Scripts\python.exe -m pytest pruebas -q`, **Python 3.11.9 win32**, **Docker 29.4.3 up**, and machine **don't clear up**.

**What was left out, and why.** With the trace of `pytest -rs` front, which is the only thing worth (pitfall) 111: *a motive is written with the trace of the subject in front, or left in `PENDIENTE`*):

| Step | Reason, literal of the trace |
|---|---|
| `test_hito4.py:221` | `ningún par real rasteriza hacia un destino con texto en esta máquina — ver bench/aristas-documentales-cierre.md §9` |
| `test_hito6.py:186` | `falta el ráster (bench/salidas-hito6/preparar_h6.py)` |
| `test_hito6.py:697` | `necesita la tarjeta: FILEX_PRUEBAS_SIDECAR=1` |

> **Correction of this same report, and it is the pitfall 111 in my own text.** The first version of this table was as third step *«missing `FILEX_PY_OCR` with the interpreter of the OCR venv»*, and it is **FALSE**: I got it from a `grep` of
> `skipTest` about the source code—the next site—instead of the output
> `pytest -rs`. The real step is from `test_hito4.py:221`, I've nominated a module other than I've nodded (189 and 693 instead of 186 and 697), that's the sign that I wasn't reading the trace.
> None of the three are new or mine, so the count doesn't move — but the written motive is, and it was the kind of data that no one ever checks again.

*(This second clean batch, the one from `-rs`, gives **514 passed · 3 skipped · 0 failed · 198 subtests · 193,08 s**: reproduces the §8.2 in all safe 1,3 s.)*

With Docker up, the 12 that step without demon — the milestone 5 integer and actual container cancellation— **yes, they were executed**.

**Against the reference of the order** (500 passed · 1 failed · 3 skipped · 179 subtests · 224,56 s, with the machine quiet): +14 passed and +19 subtests, which are the test of N37; the same 3 leaps; and **0 failed**. The Failure of the Row N36 that the order announced as possible **he didn't show up** in the clean batch — he did it in the first of the discarded, which confirms its instability
(§8.1) more than anything else.

### 8.3 The control that a cancellation red would not be mine

`git diff --stat 2498f4b HEAD -- filex/ pruebas/` gives **three files**:
`filex/confinamiento.py`, `filex/mcp.py`, `pruebas/test_hito4.py`. None of them are cancelling, and `git diff --name-only | grep -i cancel` it doesn't return anything `CONTRIBUTING.md` §5 —*before blaming a change, see if the change touched code*— convert « it broke N37» impossible for that module.

---

## 9. What I say, and what I leave

### 9.1 Refutations

1. **«The case `file://` with *authority* is rebusted” — FALSE.** It's what they're defying **two** real producers for a UNC route (Node
   `pathToFileURL` and Python `Path.as_uri()`), and what RFCs 8089 it's a canon.
2. **«Reject all *authority* not empty is the safest” — FALSE, and measured.** Rompe 2 of the 4 legitimate roots of the table (`localhost`), and above shape **asymmetrical between runtimes**: the same root would work from Node and fail from Python 51.
3. **«The slope of the `cwd` it's just the root `""`» — INCOMPLETO.** There was a second track that no one had registered and that **yes, it goes through MCP**: the URI
   `file://` in the dry, because `normpath("")` returns `"."`. The root `""` just get by CLI; `file://` comes by the protocol.
4. **«With the *authority* rejected, the escape of `cwd` is closed" — FALSE, and I rebutted it myself half an hour after writing it** (§1.0). It was
   `file:///D:`, that has unity and **it's not absolute**: `abspath("D:")` give the current directory of that unit `cwd`, by three different mechanisms: **the list of branches must be repeated after the arrangement**, because the arrangement changes the branches.
5. **«C4 can't be measured in this machine" — FALSE, and I refuted it myself.** My first reaction was to rule out C4 lack of material; UNC resource accessible (`\\localhost\D$`), C4 he's measured, **works**, and is ruled out for a much better reason: the ally of the lock. A discard for “no one to measure it” would have been the pitfall 95 —accept a blockade instead of investigating it—and would have given the correct answer for the false reason.

### 9.2 PENDING

- **Watching a real customer with `cwd` UNC.** What is MEASURED is the producer of the same runtime (`pathToFileURL` of Node emits
  `file://servidor/recurso`); what **no** I have observed it is to Claude Code issuing it, because it would be necessary to open a session with the root in a network resource. Inference is strong but it is a lack of.
- **Supporting UNC roots requires prior closure of the destination lock** (§4.3). Today `_clave_destino` gives two owners of the same file when it does not exist.
  It's a line of its own, and now it's got its number.
- **The *authority* with user or port** (`file://user@host/p`,
  `file://host:445/p`) today falls into the general rejection for not being `localhost`, that's the safe side, but I haven't measured it case by case.
- **`file://localhost` in POSIX** not measured: the branch of the unit is Windows and in Linux the function returns `path` the test is jumped there on purpose, declaring it.
- **A `Confinamiento` built with UNC roots is still possible by CLI.** N37 closes the MCP track; `--raiz \\servidor\recurso\sub` it's not closed, and with §4.3 measured there is now a written reason to decide whether to be.

---

## 10. Proposed text *(I didn't touch `ESTADO-Y-REPARTO.md`, `CLAUDE.md` nor `PLAN-ORQUESTADOR.md`)*

### 10.1 For `ESTADO-Y-REPARTO.md` §1 — report

```
| `bench/uri-authority.md` | N37: la authority de un `file://` se rechaza en vez de traducirse a UNC; cerrados también el `cwd` y la poda muda | worker7 |
```

### 10.2 For the row N37 inventory

```
🟢 N37 — `_uri_a_ruta` descartaba la authority: la raíz no se perdía, se
SUSTITUÍA por una ruta local (`file://nas/Work` -> `D:\Work` entero). Se
rechaza (salvo `localhost`, RFC 8089 §2) en vez de traducir a UNC: las dos
empatan en la tabla de candidatos y admitir UNC da DOS DUEÑOS del mismo destino
en el cerrojo cuando el fichero aún no existe. Cerrados de paso los otros dos
pendientes de worker5: la raíz `""` confinaba en el `cwd` y la poda de N35 era
muda. `bench/uri-authority.md`.
```

### 10.3 Proposed pitfall — would go to FINAL, like the **120**

> **120. A field discarded by syntatically analyzing does not "get lost": it can SIT the value for another, and then the failure opens instead of closing — 04/09** (`bench/uri-authority.md`). `_uri_a_ruta` I threw the
> `netloc` of a `file://` and he stayed with him `path`. What one expects from a field ignored is losing access; what happened is the opposite:
> `file://servidor/recurso` I was `\recurso`, and `os.path.abspath` complete it with **the unity of the process**, so the confinement acababa in
> `D:\recurso` — a white list that nobody declared. The expensive case was a name away: `file://nas-de-la-empresa/Work` granted `D:\Work` whole, with another project inside; and two URIs denoting different things —`file://servidor/recurso` and `file:///recurso`— collapsed in **same root**, that is test that the field carried information. **And it's not a rebused form: the actual DOS producers emit it** (`pathToFileURL` of
> Node and `Path.as_uri()` of Python dan `file://servidor/recurso` for a UNC route) while the consumer of the same runtime —`fileURLToPath`— **mistakenly rejects the three ways FileX accepted and translated into invented routes**.
> Two choirs that only appear running: **(to)** the norm has a
> *authority* which means "no one» —`localhost`, RFC 8089 §2— and **runtimes discrepan when treating her**: Node normalizes empty and Python delivers as `netloc`, so rejecting them all breaks the same root according to who issues it (2 of 4 legitimate in the candidates table: the pitfall 51 again). **(b)** Good policy is not chosen for detection — rejecting and translating UNC catches the same 4 escapes and do not break any legitimate—but
> so you drag: admit UNC puts a **alias** in the confinement
> `realpath` don't collapse (`st_dev`+`st_ino` identical routes, different routes), and the destinies lock then gives **DOS DUEÑOS from the same file just when the destination still doesn't exist**, that is the normal case of a converter and it is the pitfall 26 by a new door. **When you download a field when analyzing an entry, ask what value OCCUPA your site** — and if the answer puts the process environment (`abspath`, the `cwd`, the current unit), what you have not
> is a loss but a silent substitution.
