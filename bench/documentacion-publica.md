# Public documentation and evidence review

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/documentacion-publica.md)

**Date:** 04/09/2026 · **Lane:** `orden/documentacion-publica` · **Scope:** only documentation. **No line has been touched `filex/` nor of `pruebas/`.**

**Task:** leave the repository documentation in a position to be read by someone outside, who arrives without the context of 100 reports and wants to understand what FileX is, what it shows and how it is used.

**Baseline and final line `ci/integridad.py`:** **9 of 9 when you start**, and **9 of 9 after each of the four commits** — except for the check `informes-registrados`, which requires that this same file be quoted in `ESTADO-Y-REPARTO.md` §1 and **I can't satisfy because that document is from the teachers**. See §6.

---

## 1. The measure itself: the suite, with its four statements

**MEASURED on 04/09/2026.** The entire suite was executed to be able to publish a first-person account instead of inheriting it:

```
501 passed · 3 skipped · 0 failed · 179 subtests · 265,49 s
```

1. **Interpreter** — `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, **win32, 3.11.9**, checked `sys.version`/`sys.platform` before you launch, the tests
   `win32` **yes** run.
2. **Environment** — **Docker 29.4.3 up**, checked `docker info` before launching.
   Corpus de Git LFS materialized: `corpus/imagen/tipico.png` = **42 855 B** (pitfalls 34 and 107 — it's checked **size**, not existence, because `os.path.exists()` returns
   `True` on a pointer 130 B).
3. **What was left out of it** — the 3 jumped, lists with `-rs` instead of assuming them:
   `test_hito4.py:221` (*«no real pair rasterizes to a target with text on this machine»*), `test_hito6.py:186` (*«missing the raster»*) and `test_hito6.py:697` (*«need the card: FILEX_PRUEBAS_SIDECAR=1»*). They are the three same ones that declare the reference batch.
4. **Machine state** — **She wasn't clear, and she checked instead of assuming it:** the batch lived with three processes of analysis of the repository itself **265,49 s** compared with the **208,05 s** the GPU lock was free and the card was not used.

**The count reproduces EXACTLY the `bench/raices-mixtas.md` §8 (501 · 3 · 0 · 179) and time not**, that's just what you predict `CLAUDE.md` §3: *absolute figures of different tandas are not comparable; relative figures within a batch, yes*. **A clean past doesn't close `N36`**, documenting that test as unstable under load: it is said in the `README`.

### 1.1 A quote from the order I couldn't trace — PENDING

The commission was the last good measure **«500 passed · 1 failed · 3 skipped · 179 subtests · 224,56 s»**, with the failure attributed to `N36`. **Nor `224,56` nor `500 passed · 1 failed` appear in any repository file** (`grep` on all `.md`). What is, and with its four written statements, is the **501 · 3 · 0 · 179 · 208,05 s** of
`bench/raices-mixtas.md` §8. **It was not copied**, which is what the rule asks for not to publish a figure that cannot be traced: I measured it and published mine. Most likely, the one on the assignment is a check pass not turned to a report; it is noted if the teacher wants to register it.

---

## 2. Caduced figures found, and what was done with each

All verified against the source before touching them. **The column "Real" is MEASURED today.**

| Where | Dece | Actual (04/09/2026) | How it was checked |
|---|---|---|---|
| `README.md` | suite `460 passed · 3 skipped · 130 subtests · 243,58 s` | `501 · 3 · 0 · 179 · 265,49 s` | executed (§1) |
| `README.md` | inventory `118 filas: 97 cerradas, 9 en curso, 6 abiertas` | **126 rows**: 114 🟢 · 3 🟡 · 3 🔴 · 6 ⚫ | `ci/integridad.py` |
| `README.md` | `corpus/` **20 files** | **44** versioned, **39** in LFS | `git ls-files` |
| `README.md` | **18** test files | **19** | `git ls-files 'pruebas/test_*.py'` |
| `CONTRIBUTING.md` | **107 pitfalls** | **119** | `ci/integridad.py`; I was going to go **twelve** behind |
| `CONTRIBUTING.md` | inherited debt: *«3 loose and 17 directories without manifest»* | **the two lists `ci/heredado.json` there are VACIES** | reading of the file |
| `GUIA-DE-USO.md` | `filex motores`: **215 edges (210 measures)** | **232 edges (227 measures)** | `python -m filex motores` |
| `GUIA-DE-USO.md` | LibreOffice **18** edges · Pandoc **24** | **28** · **31** | same as above |
| `PENDIENTE.md` | *«after merging the round 13»*, **121 rows**, suite `478 · 3 · 175` | round **16**, **126 rows**, suite §1 | `git log`, `ci/integridad.py` |
| `RESULTADOS-MCP.md` | *«the rule of ≤1.200 tokens confirmed»* | the actual catalog goes by **1 650** and grows ≈2,6 tokens by edge | `CLAUDE.md` §5 (MEASURED on 04/09) |
| `BENCHMARKS.md` | *«more than 80 reports»* | **100** | `git ls-files` |

### 2.1 A figure that seemed to be expired and was NOT—and by little the “arrangement”»

`README.md` declared the corpus in **254 MB** and `git lfs checkout` print **266 MB**.
It seemed like a clear disfase. **Measured: 266 209 628 B, they're 253,9 MiB.** The two figures are **the same number in different units**, and the one of the README was correct 254 and added the unit (**MiB**).

Is the **pitfall 58** in its cheapest way: *reproduces the measure before fixing the fact*.
Run it to me 266 I would have made a mistake where there was no mistake, and on top I would have broken the comparison that makes sense to the figure — the quota of 1 GB/month LFS bandwidth—.

### 2.2 One figure of mine expired from the session, and it was only seen when I looked at the diff

**MEASURED.** I posted the inventory on it **125 rows (113 🟢)**, machine-based on my base
`7bd0927`. While working, `main` he's advanced `2498f4b` (*«C6 discarded and C7 ...become N37»*), that **moves inventory to 126 rows (114 🟢)**. My two figures were correct about my base and **expired with respect to `main`**: exactly the defect that this commission came to correct, reproduced by whom it corrected.

**What uncovered it was not a check, it was reading the `git diff --stat`** — showing
`ESTADO-Y-REPARTO.md` with 9 lines changed in a lane that is forbidden to touch it. The first reading (“I have edited a teacher without realizing”) was **false**: the diff was taking against `main`, I was no longer my base. `git diff 7bd0927..HEAD` dismissing it on a line, and `git diff --name-only … -- CLAUDE.md ESTADO-Y-REPARTO.md PLAN-ORQUESTADOR.md filex pruebas` returns **empty**. It was over `main` and updated the two figures.

**Two lessons, and the second one is the face:**

- **A count taken from a file that another lane can move caduca without anyone touching your branch.** It's not enough to count it on a machine: you have to count it **against the tip with which it will merge**, and recount it before surrender.
- **A `diff --stat` against `main` it's not a diff of your job if `main` it's moved**, and the fault mode is the worst: it seems that you have touched a forbidden file 101 in his choir of method —*before blaming the change, check if the change touched code*— applied to the instrument itself: **always compares against the BASE, not against the branch you think is the base.**

---

## 3. What was changed, document by document

### `README.md` — rewrite whole
It was an index for someone inside. Now: what is FileX and what **no** is (not converted, invoked and verified) in the first paragraph, thesis with its seven faults, an entry table for intent, the state with the suite and its four statements, and the IC with **which does not cover ahead of what covers**. The convention is preserved in full **the appointment of the 119 pitfalls**, that `ci/integridad.py` demands that it coincide in three places.

It is also explicit **the exception of the weight rule** —`ci/evidencia-irreproducible.txt`— 'Cause it's just what the pitfall is 106 says you have to quote in whole: *the rule says “binary
**regenerable**», and there's evidence that it's not*.

### `CONTRIBUTING.md`
The three expired figures §2, and the delivery flow, which of course gave that who contributes is a session of agent without GitHub credentials. Now it separates **the external collaborator** (fork and PR, the current way) of that case, without losing the measure that backs it.

### `GUIA-DE-USO.md`
**The examples were re-executed today, not hand-written.** The two of us `filex plan` reproducen **literally** and they didn't touch. `filex convertir` give the same bytes (`3966842 de 3966842`) and another time, so the ms was updated and warned that **the times are of the batch**. Linux/macOS routes were added and strong assurances were said where they are, instead of letting the reader suppose.

### `PENDIENTE.md`
Head and counts a day. **It is explicitly stated that the line-to- row detail is of the round 13 and it is not reverified**, instead of redoing it: a redo list without looking back at the inventory would be exactly the defect that this document exists to avoid §6 (*«a dissatisfied file»*) running the suite. Added a vocabulary glossary of rounds and lanes.

### `PRUEBAS-MCP-REFS.md`
His header was already warning that he's out of the way, **but its §4–§7 remain imperative** (*«rules for the agent who executes it»*), and a reader who skips the notice reads a plan in force. It is said in the header itself. Absolute route `D:\Work\research\FileX\.mcp.json` → relative.

### `RESULTADOS-MCP.md` — a commit DEAD quote that the IC does not see
Mandaba `git show 23b8d3c:PRUEBAS-MCP-REFS.md`, and **that hash doesn't solve** (`git cat-file -e` → *Not a valid object name*). **It's not the history rewrite of the 31/08**: he doesn't appear in `bench/salidas-publicacion/commit-map-20260831.txt`. It was a branch commit `ccb/w1..w3`, dead by deleting them — **pitfall 115**. It is written that he died and why, and given the commit **live** from which the file is recovered (`dcd4057`,
verified). **The claim was not deleted**: a dead date declared is worth more than a deleted date.

### `HUECOS.md` and `ANALISIS-COMPLETO.md`
Only one block of orientation compared with each: what is the document for whom, and the convention MEDIDO/PENDENT — what is the document `ANALISIS-COMPLETO.md` **I did not declare**, and instead of pretending that the application is said to be prior to it—. **They were not touched by a figure**: they are dated documents, and rewriting them would erase the intellectual history that justifies keeping them. They both now declare that they are not updated after the 21/08 and that **- No
`bench/`**.

### `informe-filex.html`
The most disfased of the tree (19/08). Instant notice dated in front, **appointing the four central statements that the repository itself later refuted** —the ×8,4 NVENC, the CPU/GPU output», *«the three engines in difficulty 3»* and marker inheriting the blockade of Surya—they each with whom it refutes. **None of them were deleted.** He took the second person off (*«in your RTX 3060»*, *«measured in your machine»*…), that is what is most dense than
not written to publish: **5 of 5 substitution, 0 remaining occurrences**, and the HTML was balanced (88 `<div>` open, 88 closed).

---

## 4. What was NOT touched, and why

| What | Why |
|---|---|
| **`CLAUDE.md`, `ESTADO-Y-REPARTO.md`, `PLAN-ORQUESTADOR.md`** | They're the teachers §5 |
| **`filex/` and `pruebas/`** | Get out of the order. `filex/api.py:62` and `filex/mcp.py:42` bring `--raiz D:/Work/research/FileX` in their docstrings: **is a defect of documentation that lives in the code**, and a third party would copy that route |
| **`.mcp.json`** | **It's versioned** and bring **5 absolute routes** to `D:\Work\research\FileX\.venv-*`. It is the first-level file that is read worst in public — and it is the **MCP Living Settings** machine: editing it breaks the MCP server in use. Master's decision (§5.4) |
| **`ci/windows-hosted-apto.json`** | Your lines 45 and 56 contain `C:\Users\krato\AppData\Local\Temp`. Is a **extract of trace measure**: editing it would falseify a measurement record, which is worse than the leaking of an already public user name in the history |
| **`docker/*.yml`** | `POSTGRES_PASSWORD: snapotter` and a `JWT_SECRET` self-explanatory filling **local** research and bases are already initialized with them: changing them breaks the test bank without gaining real security |
| **Figures `HUECOS.md` / `ANALISIS-COMPLETO.md`** | Dated documents `bench/`, instead of rewriting the story |
| **`ci/integridad.py`** | I found a real gap in his check `citas` (§5.3). I don't play the instrument in the same commit in which I use its results |
| **`AGENTES-PRUEBAS-PENDIENTES.md`** | **It didn't get erased.** See §4.1 |

### 4.1 The invalidated document: why it is preserved and what was done

`ESTADO-Y-REPARTO.md` he declares it *«overcome by this document; its context and its marks are invalid»*, and `A4` it's closed for that reason. **The obvious answer was to delete it, and it's the wrong one for three reasons:**

1. **You've already got your own notice.** His first 12 lines are a `⛔ DOCUMENTO SUPERADO` which explains **his whole justification fell** and why. **The document does not confuse anyone who opens it.**
2. **What was confused was the `README`**, I was ready to *«the engines of the AI that are missing to test»* — a entrance with a living task, in the input index. **That's what he took off**, which is the zero cost correction.
3. **Erasing it would leave hangings 6 references in `ESTADO-Y-REPARTO.md`**, I can't edit, and I'd destroy the intellectual history that your own header says to keep: *«what he believed and why he changed»*.

It's the form of the **pitfall 106**: the applied hygiene rule without its nuance sends to destroy evidence. **If the master prefers to erase it, §5.2 the proposal.**

---

## 5. Proposals for the three teachers — exact text to paste

### 5.1 `CLAUDE.md` §1 — the absolute route of the table « Never touch this»

The row of `~/.claude.json` says `en D:\Work\research\FileX\.mcp.json`. In a public repository, replace with:

> | **`~/.claude.json`** | MCP configuration **project only**, in the `.mcp.json` of the root of the repository |

### 5.2 `ESTADO-Y-REPARTO.md` — to decide `AGENTES-PRUEBAS-PENDIENTES.md`

If you prefer to delete it, you have to remove it first **6** references (lines 3, 57, 277, 704, 1064 and 1456). **My recommendation is to keep it**, by §4.1. If it is preserved, just add to the row of the final table:

> | `AGENTES-PRUEBAS-PENDIENTES.md` | **Overwhelmed by this document.** Their context and their marks are invalid. **It is preserved on purpose as an intellectual history**, with your header warning; no longer links from the `README.md` |

### 5.3 `CLAUDE.md` §4 — new proposed pitfall (it would be **120**, at the end)

**MEASURED TODAY.** `ci/integridad.py` gives `0 muertas` and there's a dead date on the tree:

> 120. **A commit date verifier can go green with a dead quote in front, because it's looking for the PATTERN and not the HASH — I'm taking the 04/09.** `ci/integridad.py` born of that *«the `filter-repo` of the 31/08 killed 16 hash quotes and there was no single mistake»*, and his pattern is `(?:commit|revisi[oó]n)e?s? +\`([0-9a-f]{7,40})\``: exige la palabra **pegada** al hash entrecomillado. `RESULTADOS-MCP.md` §nota de trazabilidad mandaba `git show 23b8d3c:PRUEBAS-MCP-REFS.md` —el hash **dentro** de una orden, no solo—, así que la comprobación **no lo miraba** y publicaba `50 living · 0 dead` con `23b8d3c` muerto desde el borrado de las ramas `ccb/w*` (trampa 115; **no** está en el `commit-map` del 31/08, luego no fue la reescritura de historia). **Es la trampa 66 sobre el instrumento del propio repositorio:** una sonda que sólo mira donde el defecto ya se corrigió confirma su corrección y nada más. El remedio es barato y hay que medirlo antes de adoptarlo: buscar **todo** `[0-9a-f]{7,40}` que parezca un hash produce falsos positivos con `sha256`, `md5` y componentes de huella —lo dice la propia trampa 102, cuya primera sonda dio *«243 hashes citados, 0 vivos»* por eso—, así que la ampliación razonable es reconocer también `git show <hash>:`, `git log <hash>` y `<hash>..<hash>`. **And the general corollary: when a check comes from an incident, the pattern that is written describes that incident, not the entire class.**

### 5.4 User decision — `.mcp.json` versionado

**MEASURED:** `git ls-files .mcp.json` returns it, and contains it **5** absolute routes to
`D:\Work\research\FileX\.venv-*`. A third clone is a MCP configuration that
**it doesn't work on any other machine**. The outputs are to exclude him from the repository and leave a
`.mcp.json.ejemplo` with relative routes, or leave and document it. **I haven't touched it because it's the machine's living configuration**, and breaking it is not a document decision.

---

## 6. State of `ci/integridad.py` when you surrender

**9 of 9 in the four intermediate checks.** By adding this report, the check
`informes-registrados` passes to fail — demands that everything `bench/*.md` is quoted in
`ESTADO-Y-REPARTO.md` §1— and the result remains in **8 of 9 until the teacher registers this file**, that is the cast declared on the order. **None of the other eight moved**, and in particular `trampas` continues in **119, without gaps**, with all three sites according.

## 7. What's left of the PENDING

1. **The encryption of the commission's suite (§1.1)** could not be traced to any report.
2. **`.mcp.json`**, `filex/api.py:62` and `filex/mcp.py:42` continue with absolute routes of this machine: they are decisions out of my reach (§4, §5.4).
3. **Pitfall 120 proposed (§5.3)** is measured but not written: `CLAUDE.md` is the master.
4. **`HUECOS.md` and `ANALISIS-COMPLETO.md` retained figures 19–21/08 that later measurements matized** —the ×8,39 HEVC, HEVC, «6,3 points» of the blind evaluator, the
   `clamp(nativos, 100, 200)`—. **They are declared as date, not corrected on their site.** Corregirlas is a content work, not shape, and whoever does it must reproduce every measure before touching it (pitfall 58).
