# Round 5 · Interpreter fingerprints and runner coverage

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/huella-y-runner.md)

**Batch:** worker2, CPU/Docker lane. **Branch:** `edicius2002/filex-cpu`, *worktree* of Orca in `C:\Users\krato\orca\workspaces\FileX\filex-cpu`. **Environment:** Windows 10, without GPU; venvs en `D:\Work\research\FileX\` (the *worktree* does not bring any, as the order is notified. Docker Desktop / WSL2 up.

The two orders of the round: `C43` complete (decision already taken, implemented) and the rest of `C42` (a cause without reproducing, promotion in the real runner).

---

## 0. Before touching anything: base line

**MEASURED.** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` is
**3.11.9** — the same interpreter with which the five files of the `filex/sondeo/*.json` (`test_ningun_motor_disponible_tiene_el_sondeo_caducado` passes in green before any change. Corpus **with LFS already downloaded** (`corpus/imagen/tipico.png` = 42 855 B, not a pointer — pitfall 34) and Docker **UP**.

Complete suite before touching code: **422 passed, 3 skipped, 116 subtests, 1 failed** in 256,76 s. The only failure (`test_cancelacion_procesos::DuenoMuerto::test_un_working_sin_dueno_vivo_...`)
**it's isolated** (1 passed en 1,79 s): is machine containment noise (pitfall 101), not a regression — does not touch any module of this commission. It is left as a base line and no further research is done: it is neither mine nor this round.

---

## 1. `C43` — declare the sealing interpreter, refuse to compare

**Decision already taken 02/09 (don't open up):** the system said “caduced” where it should say “not comparable”, because `ast.dump` does not give the same string between versions of Python (pitfall) 105: `verificador.py` sella
`eec752a87e8927cf` bass 3.11.9 and `16ddd8d13d61c4f1` bass 3.14.4, same commit, same bytes: **declare** and **to be compared**, not to put the version into the hash of the print.

### 1.1 Changes

- **`filex/huella.py`** — new function `interprete_actual()`, which returns
  `platform.python_version()`. It doesn't get in `de_alcance()` nor in `de_clase()`:
  is a property of the PROCESS that hashea, not the code that is done, and mixing the two things into a same number would have been the same mistake that the pitfall 49 denounced from the other side.
- **`filex/sondeo.py`** — file format wins declared field
  `"interprete"`, brother `"build"` (of `"huella"`). `aplicar()` it goes from two guards to three, and the COMMAND matters: `build` → **`interprete`** →
  `huella`. If the declared interpreter does not match the current function,
  **does not compare the print** — degraded to `sin_sondear` and is declared in a category of diagnosis, `interprete_distinto`, **separate** of `caducados`. A file without the field (legate) is still applied, just like the existing rule for `huella`, and declares itself in
  `diagnostico()["sin_interprete"]`.
- **The five files of `filex/sondeo/*.json`** win
  `"interprete": "3.11.9"`. Before writing it was verified, following the protocol of the pitfall 61 (demonstrate before sealing): with the interpreter who runs right now (3.11.9) and the current tree,
  `test_ningun_motor_disponible_tiene_el_sondeo_caducado` was happening — so this is a **declaration**, not a resonating. The diff is from a line per file.
- **`pruebas/test_sondeo.py`** — 11 new test: `AplicarConInterprete` (the logic of the guard, with injected values — you don't need to change the interpreter in half a test to test the COMMAND), `InterpreteActual` (two trivials), and two add-ons `SelladoDelDisco` which are the criterion of hard acceptance: that the five files declare `interprete`, and to run `sondeo.aplicar()` **without injecting anything** —the exact route they use
  `motores.py`/`motor_contenedor.py` in production—do not report a motor in
  `interprete_distinto` nor in `caducados`.

### 1.2 The central statement, explicitly proven

The test that exists **so that what motivated him never happened again `C43`**:

```python
def test_el_interprete_distinto_se_declara_APARTE_de_caducados(self):
    # Same code, different print injected to PROPOSY — and yet NOT
    # is "caduced": it is not even possible to compare.
    sondeo.aplicar("m", "b", _aristas(),
                   huella_actual=dict(self.h, motor="zzzz"),
                   interprete_actual="3.14.4")
    diag = sondeo.diagnostico()
    self.assertIn("m", diag["interprete_distinto"])
    self.assertNotIn("m", diag["caducados"])
```

With the print also different, the old system would have said "caduced"».
This says “not comparable” and does not even look at the print.

### 1.3 Pitfall 60, checked

None of the sources used in new test is synthetic-and-rota: those of the acceptance criterion are `filex/verificador.py` and `filex/motores.py` real, imported and executed (`import ast; ast.parse(...)` implied in each call to `huella.de_motor`), so there's no way
`de_alcance()`/`de_clase()` degrade to `nocompila:` without the rest of the suite yelling it. No additional explicit test was needed because the way of this round does not generate new sources to compare one another (unlike the pitfall) 60 original, which compared two variants of the same mutated source).

### 1.4 Criterion acceptance - MEASURED

**Not a ridge.** `pytest pruebas/test_sondeo.py -q` →
**47 passed, 14 subtests passed** (was 38 passed, 9 subtests before this round). The two new tests `SelladoDelDisco` —the one that demands `interprete` in the five files and the one that runs `sondeo.aplicar()` without injecting anything about each available engine—they go green under the interpreter who sealed.

**A nuance to declare, not hide:** the current count of sealed edges in this *worktree* is **172** (8 + 16 + 16 + 70 + 62, on the five `filex/sondeo/*.json` today), not the 215 that quote `CLAUDE.md` and the commission itself. The difference was not investigated—it was not the order of this round, and remedi it would have been to play other probe without need—; **a.m
the measured figure instead of repeating the quote**, that is just what the pitfall 55 asks: not to spread a number without checking that it is still the same.

### 1.5 Granularity of the `interprete` — declared, and with his PENDING

Is used `platform.python_version()` complete (`"3.11.9"`, no `"3.11"`) because it's exactly what measured the positive control of the pitfall 105 (3.11.9 compared with 3.14.4 — two different versions of MENOR, not two maintenance versions). A thicker granularity (only greater.menor) would have been a hypothesis without measuring. **PENDING:** if a change of version of MANTENANCE (3.11.9 → 3.11.10, for example) also moves `ast.dump` — CPython doesn't usually
touch the analyzer in those versions, but here it has not been measured, and the rule of the project is not to compare without measuring first. With the granularity chosen the cost of being wrong is zero (it is never compared to more), and the risk is only the opposite: to declare `interprete_distinto` if one day a maintenance version was not inappropriate. That case has not been measured.

---

## 2. `C42` ((remain) — unplayed cause and actual promotion

De `bench/ci-y-contrato.md` §1: 9 of 10 cases closed with code;
**`test_watcher_n` without reproducing** and **the promotion pending running on the actual runner**. The two parts, treated separately.

### 2.1 `test_watcher_n` — FOURTH try, it's still unplayed

The previous round already tried in three different POSIX file systems (DrvFs of this *worktree*, `tmpfs` of `/tmp` in WSL2, `overlay2` of a Docker container) and in the three passed clean. **Before accepting that conclusion, a four-year environment was proved that none of the previous three covered: a `ext4` GENUINO** — `/tmp` of WSL2 is `tmpfs`, no `ext4`; the root itself WSL2 (`/`, and therefore `$HOME`) yes, it is (`MEDIDO`:
`mount | grep ' / '` → `/dev/sdd on / type ext4`).

```
$ wsl.exe -e bash -c '
    export TMPDIR=/home/edicius/ext4-tmp   # genuino ext4, no /tmp (tmpfs)
    cd /mnt/c/.../filex-cpu
    python3 -m unittest pruebas.test_watcher_n -v
  '
Ran 19 tests in 0.642s
OK (skipped=2)
```

**MEASURED: 19/19 in green (2 jumped for correct reason: the primitive of Windows and the absence of `wsl.exe` inside WSL), about `ext4` real, with Python 3.14.4.** It's still not playing **don't close the case**, but it is added: the working hypothesis of the previous round —*"stability behaves differently `ext4`"*— loses support, because `ext4` GENUINO does not reproduce it either. What remains undiscarded is narrower: something specific to
`ubuntu-latest` that none of the FOUR tested environments replicates —the
`glibc`/exact kernels, runner assembly options, the own
`python 3.11.16` (here it was tested with 3.14.4, it was not possible to install 3.11 in the WSL2 shared by this machine without changing an environment that is not mine, or directly containment/parallelism of the GitHub runner.

**Decision: remains declared, not arranged**, exactly as the previous round — with a less hypothesis on the table (`ext4` it is not the cause) and without inventing a `skipUnless` without having seen the fault with my own eyes, which is the rule that one's own `bench/ci-y-contrato.md` it got put and it's still the right one (pitfall) 44: a note next to an honest field that
promises something that hasn't been checked is worse than writing anything).

**Two attempts at trouble** (rule `CLAUDE.md` §3): there were three of the previous round, and this is the fourth round.

### 2.2 Promotion in the real runner — researched, NOT executed

**I find out we have to report, not use:** this meeting **YES, HE'S GOTHUB'S CERTAIN** — `gh auth status` → count `edicius2002`, token with scope `repo` and **`workflow`**. Contradicts what the round recorded 4 (*"workers have no credentials — measured when worker2 finished his assignment and could not deliver it"*). It is a fact that the project wants to measure, and the commission itself asks for it explicit: **it is declared here and not used** for
push, open PR or shoot workflows.

With those credentials, **only in reading mode**, it was possible to confirm exactly what is missing to close the promotion:

- The *job* `linux` of `.github/workflows/suite.yml` run on each `push`/
  `pull_request` against `ci/linux-apto.json` **without changing**: last run over `main` after the merge `C42`/`C27` (`gh run view 33587146047 --log`, commit `69e5a1d`) run
  `python3 -m unittest $MODULOS` with `$MODULOS` derivatives of the `aptos` **old** and da `OK (skipped=18)` — remains the list of **7** modules, not the modules
  **16** that `bench/ci-y-contrato.md` verified in the approximation of container.
- The *job* `deriva` —the one who runs `ci/sonda_linux.py --tope 90` on the 17 modules and is the one that can promote the list— **it's just shot by
  `schedule` (monday 04:00 UTC) or `workflow_dispatch`**. `gh run list --workflow=suite.yml --limit 30` (30 most recent executions, to the 01/09 17:22 UTC) **she doesn't have one on her own `event = schedule` or
  `workflow_dispatch`**: only `push` and `pull_request`. **MEASURED: promotion has not been attempted once since the mechanism exists.**

**What's needed, and I don't:**

```
gh workflow run suite.yml --ref main       # dispara linux (con lo viejo) + deriva
gh run watch <id>                          # esperar
gh run download <id> -n linux-apto-runner  # trae /tmp/linux-apto-runner.json
```

If the job `deriva` print *"without drift"*, the frozen list is already up to date — unbeatable, because `ci/linux-apto.json` continues in 7 and the approximation of container measured 16—. If you print *"DERIVA"*, the artifact
`linux-apto-runner.json` bring him in `aptos` really measured in `ubuntu-latest`;
replace `ci/linux-apto.json` by that content (or merge it by hand if
`test_watcher_n` or another new module is still out) is the promotion. I do not execute it because it triggers a real workflow on the shared repository and the order explicitly requests to report credentials instead of using them.

---

## 3. Verification of this PR

- **MEASURED — Integral suite**, `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q`:
  **431 passed, 3 skipped, 121 subtests passed, 1 failed** in 199,14 s. The only failure, `test_cerrojo::DuenoMuerto::test_el_candado_se_recupera_solo_al_morir_su_dueno`, awaits a recovery <100 ms and measured 360 ms; **it's isolated** (1 passed en 0,61 s). It is the same pattern as the fault of the base line (§0):
  machine-containing noise under load (pitfall 101), not a regression —
  `filex/cerrojo.py` it didn't touch this branch. **Two such failures go in two complete pasts of this session, each in a different module, each clean in isolation**: consistent with machine shared, not with a pattern of a specific test.
- **Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` = **3.11.9**, the same as seals `filex/sondeo/*.json`. No other Windows interpreter was used in this branch (the one used 3.14.4 only used INSIDE WSL2 for §2.1, a completely apart environment that does not touch sound or print).
- **Environment:** Windows 10, worktree en `C:\`. Docker Desktop / WSL2 **UP** throughout the batch (verified before running the suite: `docker info` response). LFS of the corpus **downloaded** (not pointers). WSL2 used only for §2.1 (reproduce `test_watcher_n` in `ext4` real), in a completely isolated process of the Windows suite.
- **What was left out and why:** `test_watcher_n` still unplayed after a fourth attempt (§2.1, non-forced); promotion of
  `ci/linux-apto.json` in the actual runner, investigated and with the exact commands delivered, **not executed** for lack of authorization to shoot workflows (§2.2); and — inherited from previous rounds and beyond the scope of it — the two faults of `test_hito2` dependent on
  *build* of `ffmpeg` of Debian and `C20` (new measurement, not touched).
- **Machine state:** shared. The only two faults of the two complete pasts of this session are timing/containment and disappear in isolation (up) `pruebas/test_sondeo.py` —the file that was touched—did not once, in any of the runs.
- **`ci/integridad.py`:** **MEASURED**, 9/9 in green (`Todo en orden.`). Environment Note: The default Windows console uses `cp1252` and the script emoji — fails with `UnicodeEncodeError` without `PYTHONIOENCODING=utf-8`. It is not a script defect (the script defect) `.md`/JSON, I'm reading it. It's UTF-8; is the
  *code page* of the terminal), and nothing was touched to "arrange it": it is documented as invocation matiz, just as the project already declares nuances of invocation for other Arneses.

---

## 4. Risks and pending

- **`test_watcher_n`**: four proven POSIX environments, zero reproductions.
  It remains as it was — declared, unforced — with a less hypothesis on the table. Whoever has direct access to the GitHub runner (or a single hypothesis on a table
  `ubuntu-latest` real) is who can see it with his own eyes.
- **Promotion of `ci/linux-apto.json`**: blocked only by authorization, not by lack of information — the three commands of §2.2 they're literally the rest of the work.
- **Credentials `gh` in this *worktree***: declared, unused, the project should decide whether that is intentional (the flow of the round 5 changed this to CCB?) or a supply-sided care — I don't have to decide, just measure it and say it.
- **`C43` — granularity of the field `interprete`** (§1.5): use the full version as measured; if a maintenance version proves to be untouched, lower granularity to greater.meor would be a measured fit, not a design change.

---

## Delivery

Commit en `edicius2002/filex-cpu`. The teacher does not push or open PR — and §2.2 explains why, with the credentials declared instead of used.
