# Round 3 · Inventory accuracy and C41

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/saneo-inventario.md)

**Batch:** CPU/Docker lane, without GPU. **Branch:** `cpu/saneo-y-manifiestos`.
**Environment:** WSL2 (Ubuntu) about this worktree, Python 3.x native of WSL for the verification scripts of this report; `git`, `sha256sum`, `stat` no Docker was used in this batch (it was not necessary: all work is reading reports/code and writing of manifests/documentation).

Two tasks, requested by the master in the Round 3: **A)** check them out 111 rows of `ESTADO-Y-REPARTO.md` §3 against the test (not only against "does an emoji have?", which already checks `ci/integridad.py`, "the emoji is VERDAD?").
**B)** C41: write real manifest to the 17 directories `bench/salidas-*` that they didn't have it.

---

## 1. Methodology of the Area

For the **24 red rows and the 8 yellow** that was when the round began (`6 ⚫ · 24 🔴 · 8 🟡 · 73 🟢`, the line in force `origin/main` before this branch, the same was done for each:

1. Locate the report/commit/code that the row quotes.
2. Confirm that it exists (`ls bench/<informe>.md`, `git log -1 -- <ruta>`,
   `git cat-file -e <hash>`, or read the code).
3. **`grep -rl "<identificador>" bench/*.md` and `git log --all --grep`**: find if there is a report or commit MORE NEW to close and that the inventory does not reflect — it is the exact defect that had already bit three times before this round (C22, C35, C36).
4. When the report has a section of conclusions or open items ("What this report leaves PENDING", "§8", etc.), read it whole and check that no phrase contradicts the verdict of the row.

For the **73 green rows and the 6 historical**, lighter but real verification: the quote exists, and it was sought (mism `grep`) if the report holding it declares, in its own section of open items, something that the row gives.

**Result:** of 111 rows, **106 they were fine** (the emoji and the statement are faithful to their evidence) and **5 they had a flaw**, with two different kinds of defect:

- **C22** — pure wrong emoji: the report that closes it exists from the 30/08 (`bench/patron-multifichero.md`, commit `8765303`) and the row was still 🔴. It was already corrected in the main record before this branch was all ripped off, but **no** in the `origin/main` against the one who went beyond this branch — corrected here.
- **C28** — the worst type of defect, and the one that no automatic check can hunt: **a green row whose own evidence contradicts it.** See §2.1.
- **C32** — a red row that called for "arbiting a contradiction" when the arbitration **it had already occurred**, in two other rows of the same inventory, without anyone closing this. See §2.2.
- **C41** — minor internal inconsistency: he said "diecise" at first and "the twenty are frozen" at the end, residue from a pre-release writing that the figure would come down from 20 to 17. Corrected to "diecise... eighteen".
- **C42** — written down by a commit of the master (`0999538`, 01/09) that solved just what the row described as pending (measure on the wrong platform + `continue-on-error` hiding flaws), without the row being updated. See §2.3.

Emojis moved: **C22** 🔴→🟢, **C28** 🟢→🟡, **C32** 🔴→🟡. C41 and C42 change text, not color. Net balance: 🔴 −2, 🟡 +2, 🟢 net change (−1 +1).

---

## 2. The three findings in detail

### 2.1 · C28 — green and counterwhelmed by his own report (pitfall 58/44)

The row was saying, and it was still in 🟢 **CLOSED**: *"of the 56, the `rc` says which of five remedies applies: **FATE closes 15**, eight are not formats and **21 close with a better invocation**"*.

`bench/firmas-cierre.md` §8 ("What this report leaves SENDING"), which is the report that the row itself quotes, says otherwise in two items:

> 2. The 15 of the 56 that they do need another engine... here you do need FATE or a build of FFmpeg with more coders. **I haven't downloaded it**, as requested by the commission.
> 3. The 23 that close with the invocation, of which **6 already tested**. Missing 17...

I mean, "FATE closes 15" was the PROPOSED, not the closure (MEASURED: the text itself says "I have not downloaded it"); and the number of the row ("21 with better invocation") does not even match that of the report (23, of those who only 6 tested, 17 verified also that there is no FATE or FATE corpus
`MANIFIESTO.md` in the tree that indicates that it materialized later (it is not a case of the pitfall 95 — the blockage is real, not a rotten asset).

**Movida a 🟡 PARTIAL**, retaining the genuinely closed (reclassification) 86 = 56+17+13, and the 17/17 of "writer's banker") and declaring the real residue: FATE-15 without download (comparte block with
`C16`), 17/23 of invocation without trying, 8 `sin_clasificar` without resonating.

### 2.2 · C32 — red asking for something that's already done somewhere else

The row called for a contradiction between `hito3-mudanza.md` §6 and
`firmas-contrato.md` §10 about two figures: the ratio of RAM (×1 according to
`firmas-contrato.md`, ×21,3/×7,0 according to `hito3-mudanza.md`) and yes `.pcd` produces a false positive.

**That arbitration is already in the inventory**, in two rows that no one connected with C32:

- **C31** (🔴, already corrected in an earlier round) declares MEASURED the two exact figures that C32 I asked to arbitrate, citing `hito3-mudanza.md` §6.1-6.3 against `firmas-contrato.md` §10.2-10.4/§10.8.
- **C37** (🟢 CLOSED) also measures the downstream consequence: the full contract on a `.pcd` legitimate return `fallo`.

Verified line by line `bench/firmas-contrato.md` §10 **never edited** — the original figures are still. That is, the literal ACTION that
`hito3-mudanza.md` §7 "I asked for it" `firmas-contrato.md` §10") it was not done, but the Question of the Background ("Who is Right?") is resolved and numbered for days, somewhere else in the same document.

**Movida a 🟡 PARTIAL, arbitrated by C31/C37** — neither "living contradiction" (no longer it is) nor "closed" (the requested edition was not made).

### 2.3 · C42 — written down by a commit of the same day

The row described `ci/linux-apto.json` as measured on the wrong platform (WSL2/DrvFs/Python 3.14, "11 apts, 262 tests") with the job
`linux` IC hiding bugs behind `continue-on-error: true`, and proposed as a closing "look that `continue-on-error`".

The commit `0999538` (01/09, 12:40, of the master himself, title *"The list of apts, measure where you play: 7 of 17, and the fake green is over"*) you've done exactly that, verified today against the code:

- `ci/linux-apto.json` bring it in today `"medido_en": "runner de GitHub Actions, ejecución 33538561732"`, with **7 apts, 198 tests, 3,4 s** — of the two lists (11 and 7) **only five modules match**.
- `.github/workflows/suite.yml`, job `linux`: **he doesn't have any** `continue-on-error` (verified by reading the full file); the comment of the job itself says: *"With the measured list where you play, you no longer need to hide anything"*.
  Just the job `deriva` (cron/manual, informative by design) preserves it.

**Rewritten, without changing the color** (go on 🔴): what the row described as a problem is already solved, but the real residue —10 of 17 modules that do not run in the Linux runner by asking GPU/motors/NTFS, 1 hangs and 9 fail—it remains genuine debt and so it already says `PENDIENTE.md` §3. It does not close with more IC: it is the structural gap `CONTRIBUTING.md` §1.

---

## 3. Table of the 111 rows

`E0` = emoji with the one that started the round (the one with the `origin/main` before this branch). `E1` = when they differ, they go in **bold**. The "cita" column is the first line quote clause already in
`ESTADO-Y-REPARTO.md` §3 (report, commit or section) — all verified existing in this tree.

### A · Deuda documental (9 rows + 6 historical tachadas already integrated into A5/A7/A9)

| # | E0 | E1 | Cita |
|---|:-:|:-:|---|
| A1 | 🟢 | 🟢 | `consolidacion-21ago.md` |
| A2 | 🟢 | 🟢 | `consolidacion-21ago.md` |
| A3 | 🟢 | 🟢 | `consolidacion-21ago.md` |
| A4 | 🟢 | 🟢 | `consolidacion-21ago.md` |
| A6 | 🟢 | 🟢 | `consolidacion-2-21ago.md` |
| A8 | 🟢 | 🟢 | `consolidacion-3-21ago.md` |
| A5 | 🟢 | 🟢 | commit `dcd4057` |
| A7 | 🟢 | 🟢 | `metrica-ocr.md` |
| A9 | 🟢 | 🟢 | index §1 verified (67 reports quoted today, `ci/integridad.py` in green) |

### B · GPU (31 historical ranks incl)

| # | E0 | E1 | Cita |
|---|:-:|:-:|---|
| B1 | 🟢 | 🟢 | `MANIFIESTO-d4.md` |
| B2 | 🟢 | 🟢 | G1 |
| B3 | 🔴 | 🔴 | without report — `bench/salidas-marker/` just follow one `logs/` empty |
| B4 | 🔴 | 🔴 | `gpu-fase1.md` §B.3, without VRAM data |
| B5 | 🔴 | 🔴 | zero mentions `bench/` |
| B6 | 🟢 | 🟢 | `hito2-nvenc.md` |
| B7 | 🟡 | 🟡 | `corpus-d4.md` §11, `verificador-ghostscript.md` §5.4 (verified: both sections exist and say the quote) |
| B8 | 🔴 | 🔴 | without further report `-deskew` |
| B9 | 🟢 | 🟢 | P1 |
| B10 | 🟢 | 🟢 | P1 |
| B11 | 🟢 | 🟢 | `ocr-produccion-sidecar.md` |
| B12 | 🟢 | 🟢 | `corpus-d5.md` §0.8, §5 |
| B13 | 🟢 | 🟢 | `k-por-motor.md` |
| B14 | 🟢 | 🟢 | rebutted its statement, closed |
| B15 | 🟢 | 🟢 | `corpus-d5.md` |
| B16 | 🔴 | 🔴 | `ppp-y-normalizacion.md` §8, `k-por-motor.md` §9 — unlocked, scheduled for round 4 (`gpu/k-y-oem`, `PENDIENTE.md` §2) |
| B17 | 🟢 | 🟢 | `psm-y-rasterizador.md` |
| B18 | 🟢 | 🟢 | `psm-y-rasterizador.md` §2, `corpus-d5.md` §4 |
| B19 | 🟢 | 🟢 | `corpus-d5.md` |
| B20 | 🔴 | 🔴 | `corpus-d5.md` §8 — without later report |
| B21 | 🟢 | 🟢 | `psm-suelo-ppp.md` — MOVED by the GPU lane in this same round 3, already `origin/main` (commit `f33e47f`/`2102556`); confirmed text and figures against the report |
| B22 | 🟡 | 🟡 | idem — PARTIAL confirmed, detected boxes are sounded |
| B23 | 🔴 | 🔴 | `k-por-motor.md` §9 — planned round 4 |
| B24 | 🔴 | 🔴 | `psm-y-rasterizador.md` §9 — planned round 4 |
| B25 | 🟢 | 🟢 | `phys-multimotor.md` |
| B26 | 🟢 | 🟢 | G5, pitfall 67 |

### C · No GPU (45 historical ranks incl)

| # | E0 | E1 | Cita |
|---|:-:|:-:|---|
| C1 | 🟢 | 🟢 | V1 |
| C2 | 🟢 | 🟢 | V1 |
| C3 | 🟢 | 🟢 | E1 |
| C4 | 🟢 | 🟢 | `mcp-cabos-2.md` |
| C5 | 🟡 | 🟡 | `mcp-cabos-2.md` §5.1 — blocked by `0x8007274c`, confirmed |
| C6 | 🔴 | 🔴 | `saturacion-herramientas.md` §8 — confirmed: there is no API key in the environment |
| C7 | 🔴 | 🔴 | `HUECOS.md` §2 |
| C8 | 🟢 | 🟢 | E1 |
| C9 | 🟢 | 🟢 | P3 |
| C10 | 🟢 | 🟢 | P3 |
| C11 | 🟢 | 🟢 | P3 |
| C12 | 🟢 | 🟢 | P3 |
| C13 | 🟢 | 🟢 | P2 |
| C14 | 🟢 | 🟢 | F1 |
| C15 | 🟢 | 🟢 | P2 |
| C16 | 🔴 | 🔴 | shares FATE block with C28 — confirmed, neither of us has it |
| C17 | 🟢 | 🟢 | P2 |
| C18 | 🔴 | 🔴 | `verificador-ghostscript.md` §5.7 — without reproducing yet |
| C19 | 🟢 | 🟢 | `contrato-familia-resvg.md` |
| C20 | 🔴 | 🔴 | without validating outside Ghostscript |
| C21 | 🟢 | 🟢 | pitfall 51 |
| C22 | **🔴** | **🟢** | `patron-multifichero.md`, commit `8765303` — **corrected in this round** |
| C23 | 🔴 | 🔴 | `contrato-quinto-punto.md` §4.3 |
| C24 | 🟡 | 🟡 | `psm-y-rasterizador.md` §2.1/§6.1 — Ghostscript residue without sounding |
| C25 | 🟡 | 🟡 | `bitrate-por-pista.md` (3 past reconciled) |
| C26 | 🟢 | 🟢 | `lock-de-maquina.md` |
| C27 | 🔴 | 🔴 | `contrato-familia-resvg.md` — confirmed by decision |
| C28 | **🟢** | **🟡** | `firmas-cierre.md` §4.4/§8 — **corrected in this round, see §2.1** |
| C29 | 🟢 | 🟢 | pitfall 48 |
| C30 | 🟢 | 🟢 | F2 |
| C31 | 🔴 | 🔴 | `hito3-mudanza.md` §6 — open, confirmed |
| C32 | **🔴** | **🟡** | `hito3-mudanza.md` §6-7 — **corrected in this round, see §2.2** |
| C33 | 🟢 | 🟢 | commit `c2f6a59` |
| C34 | 🟢 | 🟢 | `cancelacion-y-servicio.md` |
| C35 | 🟡 | 🟡 | `gotenberg-y-mcp.md` — already corrected `origin/main` before this branch; confirmed that the latency is still pending≥9 |
| C36 | 🟡 | 🟡 | (confirmed) 7 living 9 |
| C37 | 🟢 | 🟢 | F2 |
| C38 | 🟢 | 🟢 | worker1, `lock-desde-python.md` |
| C39 | 🟢 | 🟢 | worker1, `lock-desde-python.md` |
| C40 | 🟡 | 🟡 | pitfall 106, confirmed `ci/heredado.json["binarios"]` = 3 |
| C41 | 🔴 | 🔴 | this same task — corrected text ("diecise...diecit"), see §4 |
| C42 | 🔴 | 🔴 | **rewritten in this round, see §2.3** — commit `0999538`, real residue 10/17 |
| C43 | 🔴 | 🔴 | pitfall 105 — pending decision, confirmed unsolved in the code |

### N · Debt of the package `filex/` (28 rows)

Audited 28: **all right, no change required.** Specific verification of the three most at risk:

| # | E0 | E1 | Quote / verification |
|---|:-:|:-:|---|
| N1–N8, N10–N25, N28 | 🟢 | 🟢 | 23 closed rows, confirmed quotations against code and report (see detail below)) |
| N9 | 🔴 | 🔴 | Confirmed by code: `filex/confinamiento.py` continues to apply lexicon preaching (R1) before `realpath` — the temporary oracle of R4 remains undecided |
| N15 | 🟢 | 🟢 | `huella-y-tablas.md` — the incident of the pitfall 97 (revert that expired 70 FFmpeg edges) is later and does not contaminate this row; it resonated apart |
| N26 | 🔴 | 🔴 | `hito6-sidecar.md` — without later report, close it |
| N27 | 🔴 | 🔴 | same as above §8.3 — without later report |
| N28 | 🟢 | 🟢 | Confirmed the correct appointment: `bitrate-por-pista.md` (commit `d2bcb7b`, 31/08 13:27) is the report that closes N28 removing the patch; `patron-multifichero.md` (commit `8765303`, 31/08 11:10, earlier) proposed the subtracting approach `bitrate_audio_bps`, that was refuted by one's own N28. The two appointments do not compete: they are before/after the same slope |

**N1, N6**: confirmed `filex/mcp.py` my dear today 26 968 B (−40,2 % from 45 123 B, as the row says). **N7, N38(C38)**: mutex `Global\filex-*` present
`filex/cerrojo.py` and `filex/gpu.py`. **N11**: `olvidar_hilo()` without manual calls outside of the AST tests that prohibit it.

---

## 4. Task B — C41: the 17 manifests

The 17 directories of `ci/heredado.json["manifiestos"]` they've got it
`bench/salidas-<nombre>/MANIFIESTO.md`, each with file / size / SHA-256 / the exact order `manifiestos` of `ci/heredado.json` remains **empty** — the trinquette demands it (encoger rule), `CONTRIBUTING.md` §6).

The hashes of all manifests were recalculated **today** against the current tree (`sha256sum`/`stat`), they were not blindly copied from the original reports, and in cases where the source report already brought its own sha256 table was used as a reference and it was confirmed that it coincides (there were no discrepancies).

| Directory | Files | Report(s)) | Note |
|---|--:|---|---|
| `salidas-aristas-tasa` | 2 | `aristas-y-tasa-audio.md` | Complete, you have been confirmed against the report |
| `salidas-bitrate-pista` | 5 | `bitrate-por-pista.md` | Complete |
| `salidas-confinamiento-mm` | 34 | `confinamiento-multimedia.md` | Complete, 3 PENDING declared (venvs `.venv-mm-ffmpeg`/`.venv-mm-vamcp` already erased, absolute route of another checkout) |
| `salidas-cota-audio` | 3 | **none** — orphan | See detail below |
| `salidas-fidelidad` | 9 | `fidelidad-caminos.md`, `fidelidad-y-nucleo.md` | Complete |
| `salidas-hito3` | 12 | `hito3-mudanza.md` §8 | Complete, the report itself already brought the table |
| `salidas-huella` | 23 | `huella-y-tablas.md` | Complete |
| `salidas-lock` | 10 | `lock-de-maquina.md` | Complete. **PENDING DECLUDING**: the 5 tests depend on Git Bash in real Windows (`/proc/$$/winpid`, `tasklist`) and are not reproducible from this WSL2 (pitfall 90) |
| `salidas-lock-interpretes` | 4 | `lock-entre-interpretes.md` | Complete, it could be partially removed from the WSL2 |
| `salidas-mcp` | 31 | `mcp-cabos-sueltos.md`, `mcp-ergonomia.md`, `saturacion-herramientas.md` | Complete, includes entry fixtures declared as such (not confused with outputs) |
| `salidas-mcp-cabos` | 75 | `mcp-cabos-sueltos.md`, `mcp-cabos-2.md` | Complete, grouped by "huddle" where one order generates several `.txt` almost identical (explained explicitly, not hidden) |
| `salidas-mcp-refs` | 109 | `mcp-refs-confinamiento.md`, `mcp-refs-multimedia.md`, `saturacion-herramientas.md` | Complete, including 2 files with special character `<U+F03A>` (ADS Windows, `dentro.txt<U+F03A>oculto`/`secreto.txt<U+F03A>oculto`) — **not to confuse with files `:oculto` of a single process, NOT versioned, that remain out of the manifest by design** |
| `salidas-patron-multi` | 2 | `patron-multifichero.md` | Complete |
| `salidas-saturacion` | 26 | `saturacion-herramientas.md` | Complete; 1 PENDING declared by requiring API key (C6) |
| `salidas-sdk-mcp` | 59 | `sdk-mcp-capacidades.md` | Complete, client×server matrix documented with parameterized order |
| `salidas-verificacion` | 18 | `coste-verificacion.md`, `verificador-fidelidad.md`, `bitrate-y-lock.md` | Complete |
| `salidas-verificacion-fidelidad` | 13 | `verificador-fidelidad.md` §8 | Complete, order by subcommand `medir_fid.py` |

### The case `salidas-cota-audio`: orphan, without report, with error reproduced

No report of the `bench/` cita this directory (`grep -rl "salidas-cota-audio" bench/*.md` it doesn't give results). It's an attempt **abandoned and mistaken** of N28, of the same batch `bench/patron-multifichero.md` (commit `8765303`): calculate bitrate scores for (code, build) — a discarded approach in favor of the simplest that did come to report and that in turn it was refuted and withdrawn by `bench/bitrate-por-pista.md` (commit `d2bcb7b`).

**MEASURED, three independent remedies** (timeouts of 180 s and 60 s):
`python3 bench/salidas-cota-audio/medir.py` reproduces the same `ValueError:
max() iterable argument is empty` in `tabla()` (`medir.py:54`) on all three runs. The source code explains the failure. All 48 rows for `libopus` use an incompatible combination of `.webm` and `libx264` video. WebM accepts VP8, VP9 or AV1 here. This leaves `factor_max` empty and causes `max([])` to fail. **Correction on an earlier draft of this same manifest**: asserted that
`matriz_parcial.json` "byte a byte identical" comes out between executions; **it's fake**, verified with `sha256sum` (the hash always changes because the field
`ms` of each invocation `ffmpeg` is not determinist) — what is determinist is the structure (96 rows, same ranking by `rc`, the manifesto was corrected with that distinction.

**PENDING, declared**: not corrected `medir.py` (outside the scope C41, that is to document) and not declared in `ci/evidencia-irreproducible.txt` (is not forensic evidence of third parties: it is a self-incomplete, regenerable experiment — only reproducing a failure, not a success).

---

## 5. Verification of this PR

- **MEASURED:** `python3 ci/integridad.py` → `Todo en orden` (9/9 green checks), after correcting two defects that the hysterical himself introduced and that the IC fell into the act: two rows (`C22`, `C32`) they wore emoji of OTRAS rows quoted within their own prose (`**C31** (🔴 ...)`, `**C37** (🟢 ...)`), what broke `un-emoji-por-fila`; rewritten without emoji in the prose.
- **MEASURED:** counting §3 updated to `6 ⚫ · 22 🔴 · 10 🟡 · 73 🟢` on 111 rows, in the table of legend and in the line "Wait expected today", coincides with what measures `ci/integridad.py inventario`.
- **MEASURED:** `ci/heredado.json["manifiestos"]` empty; `ci/integridad.py manifiestos` → `0 sin MANIFIESTO heredados · 0 nuevos · 0 arreglados`.
- **Interprete:** Python of WSL2 (3.x native of the container of this worktree), not the `python.exe` Windows project — this batch is documentary and code reading, does not run the suite `win32`.
- **Environment:** without Docker raised in this batch (it was not necessary); without GPU (it was not touched, other lane); WSL2 about this worktree, not the Windows machine of the project.
- **What's left out and why:** the complete suite `pruebas/` did not run on this batch — the work is documentary (§3 of `ESTADO-Y-REPARTO.md` and 17 manifests), does not touch `filex/`. Acceptance of the measurement of the project (pitfall 98) is executed running the suite on Windows with Docker, master responsibility before merge, according to `CONTRIBUTING.md` §1.
- **Machine state:** without any indication of containment — all operations of this batch are file reading, `git`, and three short refurbishments of `bench/salidas-cota-audio/medir.py` (with `ffmpeg` native WSL2), without another heavy process running at the same time it was detected.

## 6. Risks and blockages

- None new. C16 and C28 share the same real block (FATE C.P.), ~1 GB, not downloaded) — close one abarata the other, as I already said C16 before this round.
- `salidas-cota-audio` remains as a minor documentary debt: an experiment of its own, abandoned, with honest manifest (includes the error). It does not block anything and did not declare itself in `ci/evidencia-irreproducible.txt` because it's not the kind of evidence that list protects.
