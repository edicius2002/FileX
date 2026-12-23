# Continuous integration on hosted Windows runners

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/ci-windows-hosted.md)

Report on **worker4**, new lane `edicius2002/filex-ci-publica`. Task: `ENCARGO.md`, round 1. Session interrupted by a half-worked blackout; retouched from the two files that had already survived on disk without commitear.

---

## 0. Scope — what is mine and what is not mine

| Yes, it's mine | Done here |
|---|---|
| The *workflow* new `.github/workflows/windows-tests.yml` | §2 |
| The module probe `ci/sonda_windows_hosted.py` | §1 |
| The attempt to measure real in `windows-latest` | §3 |
| The two local checks that request the commission | §4 |

| It's not mine, and I didn't | Why you know that you don't |
|---|---|
| `.github/workflows/integridad.yml`, `suite.yml`, `windows-gpu.yml` | `git diff --stat` of this commit on those three files da empty — worker2 edits them in its own round 12 (`C45`) |
| `CLAUDE.md`, `ESTADO-Y-REPARTO.md`, `filex/*.py` | Idem, empty |
| Freeze `ci/windows-hosted-apto.json` | There is no real measure to freeze it — §3 explains why, and is the main finding of this report |
| Open PR or merge to `main` | `git log` of this branch has no `merge`; yes, he has a `push` to my own branch, and **why** is in §3.1, with explicit user confirmation before doing so |

---

## 1. Two probes, by the way, for two environments that are not the same (pitfall 104)

The project already has `ci/sonda_windows.py` (worker1, `C44`, `bench/runner-autoalojado.md`): measures which modules are suitable in the **development machine** — Native Windows, with real GPU and Docker Desktop, hand executed. That script has `--excluir`, thought not to touch the *lock* real GPU and card while other agents work.

`ci/sonda_windows_hosted.py` it's a file **apart**, not a variant with a flag: measures
`windows-latest`, the VM that **GitHub hospeda and destroys** after each execution — **without GPU or Docker with real containers, but with NTFS really**. None of the two lists are interchangeable with the other, nor with the Linux list (`ci/linux-apto.json`), and the one with the desk machine running from WSL2/DrvFs. Mechanical identical to `ci/sonda_linux.py`: limit **per module** (90 s, same starting point as Linux), never around the entire suite (trampas 52
and 25) — a global cap doesn't say which one hung.

That's why this script **not executed against the modules that touch GPU** in this shared development machine (`test_gpu_lock`, `test_hito2`): launch it here wouldn't have measured
`windows-latest` — would have repeated, with worse discipline, the measure that `ci/sonda_windows.py` already did with the correct exclusions (§3.3 lower) — and would have risked the *lock* of real GPU while the worker2 lane works in its own round. A local smoke-test that I pulled out for prudence **stopped the few seconds**, before the process reached alphabetically
no GPU module, as soon as I noticed that there was already a better local measure and more careful (§3.3); did not leave orphaned process (`Get-CimInstance Win32_Process` after stopping: 0 coincidences) didn't touch the *lock*.

---

## 2. The file: `.github/workflows/windows-tests.yml`

One *job*, `runs-on: windows-latest`, without `self-hosted` anywhere — it is exactly the disposable VM that the decision `C44` (`bench/runner-autoalojado.md`) he discarded exposing the self-helloped side, and does not share his security problem: there is no physical resource to protect, so it does not carry `environment` nor manual approval.

- **Shoot in `push`/`pull_request` to `main`**, as `suite.yml`, and also with
  `workflow_dispatch` (input `medir`, by default `false`) to remedie without stepping on the frozen JSON.
- **`lfs: false`**: none of the target modules read `corpus/`, same rule as
  `suite.yml`/`integridad.yml` and the same quota 1 GB/month LFS bandwidth by means.
- **Python 3.11**, no 3.13: the code's print depends on the interpreter (pitfall 105), and the project already set that criterion `suite.yml`.
- The normal step runs the list **already frozen** in `ci/windows-hosted-apto.json` — today
  **does not exist**, so that step steps (`hashFiles(...) != ''`) without giving a false failure: the job does *checkout*, declares the environment, confirms that the package matters and the CLI starts, and stops there. It is honest: it does not run a test module yet, and it says.
- The comment within one's own `.yml` explains what does NOT cover (GPU, Docker with real containers, physical card) so that no one reads it as full coverage of Windows.

Valid with `yaml.safe_load` (without syntax errors) and, indirectly, with one's own
`gh workflow run` of §3.1: the error he returned was that of "not registered", not a mistake
*parsing* of the YAML — GitHub only comes to reject it for that after accepting the syntax.

---

## 3. The attempt to measure truth — and the wall, MEASURED with real evidence

The commission explicitly asks not to take any of the `windows-latest` that has not been seen in a real log, and this section is just that: what happened when trying, with the exact commands and outputs.

### 3.1 Why a branch was pushed (and why not further))

The commission itself is contradictory in its wording: a paragraph explicitly authorizes
`gh workflow run` / `gh run watch` "about your own branch... you don't need to open PR for that," and the document's closing says "do not push or open PR." Before I solved it on my own, I planted it with the evidence already collected (see below) and explicitly confirmed it: **push the branch itself, yes, without PR and without touching `main`**. That's the only thing that's been done:

```
$ git push -u origin edicius2002/filex-ci-publica
...
 * [new branch]      edicius2002/filex-ci-publica -> edicius2002/filex-ci-publica
```

(The *push* had a trip of separate environment, already solved without touching configuration:
`credential.helper` of this repository for `github.com` point to `!/usr/bin/gh auth git-credential`, a route that does not exist in the Git Bash of this machine — `gh` lives in
`C:\Program Files\GitHub CLI\gh`. He got rid of a `-c credential.helper=...` of a single invocation, without writing in any `.gitconfig`. It is a defect of the machine, not the repository, and it is not touched for two reasons: one, `git config` is out of what this agent can touch without explicit permission; two, is not of this repository.)

### 3.2 The wall: `workflow_dispatch` demands the file in the branch POR DEFECTO, and pushing the own is not enough

Before you push, `windows-tests.yml` I didn't show up between the *workflows* registered:

```
$ gh workflow list --all
integridad          active  347722827
suite                active  347722828
windows-gpu          active  348531521
Dependabot Updates    active  348578258
Dependency Graph      active  348575237
```

After pushing the branch (commit `a712bd1850488b8133b9d0373006c5524f067152`), **the list doesn't change** — it's still not coming `windows-tests`:

```
$ gh workflow list --all
(idéntica a la anterior, 5 workflows, windows-tests ausente)
```

And explicitly shooting it against my branch:

```
$ gh run list --workflow windows-tests.yml
HTTP 404: workflow windows-tests.yml not found on the default branch
(https://api.github.com/repos/edicius2002/FileX/actions/workflows/windows-tests.yml)

$ gh workflow run windows-tests.yml --ref edicius2002/filex-ci-publica -f medir=true
HTTP 404: workflow windows-tests.yml not found on the default branch
(https://api.github.com/repos/edicius2002/FileX/actions/workflows/windows-tests.yml)
$ echo $?
1
```

**MEASURED, with real log of two independent calls to the API**: GitHub only records one
*workflow* as triggered by `workflow_dispatch` when the file exists in the branch **by default** of the repository (`main`), no matter what `--ref` the shot is pointed. Push the branch itself — which the commission itself describes as sufficient— **not enough**: the file has to get before `main`, by *push* or by PR merged, and the two tracks are just the ones that
the commission (rightly, in a repository already public) reserve for the teacher.

**This relies on the premise of the commission itself** ("you don't need to open PR for that, `workflow_dispatch` does not require it"): it does require it, although not exactly in the form of a PR — it requires the content to reach the `main` by *some* road, and no path that does not touch `main` it's the same family as the pitfall 95 (a block is accepted, a red is investigated) with the sign
changed: here there was no rotten asset to look — the wall is real and is confirmed with two requests to the API, not with an assumption.

### 3.3 What YES is, and is not a substitute

`bench/runner-autoalojado.md` §4 already has a measure **local** (development machine, native Windows, same interpreter **17 of 17 suitable modules** — 15 without touching GPU (387 tests, 0 (c) more `test_gpu_lock`/`test_hito2` measured apart with the real card. **That list is NOT the one that `windows-latest`, and the report that produced it itself declares it**: the development machine has real GPU and Docker Desktop; `windows-latest` he doesn't have either of us
predicts that modules like `test_hito5`/`test_hito7` (local containers) and
`test_gpu_lock`/`test_hito2` (physical card) fail or should be excluded `windows-latest` exactly as they fail today in `ubuntu-latest` for the same reason — but **foreseeable is not measured**, and publish that list as if it were `windows-latest` would be to repeat the pitfall 104 with the papers changed.

**Consequence: `ci/windows-hosted-apto.json` not written in this round.** There is no real measure to freeze it, and write one by hand — copying or guessing from the local or Linux list — would be exactly what the commission asks not to do: posting the list that was expected, not the one that went out.

---

## 4. Local verification — what the order is requested, executed the same

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q
```
`1 failed, 459 passed, 3 skipped, 130 subtests passed in 370.54s`

The only fault is **`test_cancelacion_procesos.py::DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra`** (`AssertionError: None is not true` on `r.get("huerfano")`). **It's not from this change**:
`git diff --stat 873942c a712bd1 -- filex/ pruebas/` da void — my commit doesn't touch or `filex/` nor
`pruebas/`, only adds the two files of `ci/` and `.github/workflows/`. It has the exact form of the pitfall 101 (the suite is not hermetic about the state of the machine): this session shared the machine with the worker2 lane working on its own round 12 in parallel. No further investigation is done here because it is out of the scope of this commission (it was not touched `filex/*.py`), but
is declared instead of silence.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe ci/integridad.py
```
```
  OK  citas                  32 vivas · 1 ajenas declaradas · 0 muertas
  OK  inventario             6 ⚫ · 6 🔴 · 9 🟡 · 97 🟢 sobre 118 filas
  OK  un-emoji-por-fila      118 filas, todas con un emoji
  OK  trampas                110 trampas, sin huecos
  OK  informes-registrados   83 informes, todos citados
  OK  manifiestos            0 sin MANIFIESTO heredados · 0 nuevos · 0 arreglados
  OK  secretos               0 hallazgos
  OK  binarios               0 binarios sueltos heredados · 0 nuevos · 0 arreglados · 3 rutas declaradas evidencia
  OK  en-curso               0 cabeceras «en curso»

Todo en orden.
```

**Notice for merging**: that cumshot is from BEFORE creating this same file
`bench/ci-windows-hosted.md` exist, the check `informes-registrados` will flag it as uncited in `ESTADO-Y-REPARTO.md` — **and that file is on the "do not touch" list of my order**, so the record is for the one who merges, just like with previous reports of other lanes (`git log -- bench/runner-autoalojado.md` shows that it was recorded in the same commit that brought it to `main`, not before).

---

## 5. How much the public IQ wins — still PENDING, and why

**PENDING, no MEASURED.** Public IC remains in `198` tests (7 of 17 modules, only Linux) until there is a real measure of `windows-latest`. East *workflow* is built, commented, syntactically valid and with a path of remediation without treading anything — but **0 new test confirmed** until the file arrives `main` and he shoots himself really, what he can do:

- **Optimistic superior**: if `windows-latest` behaves just like the GPU/Docker development machine (15 modules, 387 tests), the gain would go around **+387 tests** on the 198 it's a cot, not a measure: `windows-latest` he doesn't have any of the four containers on the project, and two of those 15 modules (`test_hito5`, `test_hito7`) they use them in the local machine — it is foreseeable that they fail or declare `no_aptos` in the runner hosted,
  like today they fail `ubuntu-latest` for the same reason.
- **Lower**: 0, if it turns out no module `win32` passes without "true" NTFS in the way the GitHub runner exposes it (there is no reason to suspect it — `windows-latest` is real NTFS, not an emulated layer — but it is exactly the kind of assumption that this report refuses to give for good without seeing it).

## 6. PENDING, complete listing

- **The actual measure `windows-latest`**: blocked by the wall §3.2. Requires the file to reach `main` (push direct or PR merged) — decision reserved to the teacher, outside the scope of this agent.
- **`ci/windows-hosted-apto.json`**: is written after that measure, reading the artifact
  `windows-hosted-medido` that the same *workflow* increases.
- **The actual number of target modules**: `pruebas/` he's got a date **18** files `test_*.py` (includes `test_datos_csv`, added `04093f1`), not the 17 that they quote `ci/linux-apto.json` and
  `CONTRIBUTING.md` §1 — the probe of this round is already running all through `glob`, so you don't need to update anything by hand here, but whoever reconciles those two figures in another document should know that they don't match anymore.
- **`CONTRIBUTING.md` §1** describes GitHub's host runner as if it also lacks NTFS ("A runner hosted by GitHub has none of the three things [tarjeta, NTFS, containers]"), and that `windows-latest` specific **yes, it has real NTFS** — is the premise of this commission. It is not touched here (out of my allowed files), it is noted for those who reconcile that paragraph after the merger.

## 7. Delivery

```
$ orca worktree set --worktree active --comment "windows-tests.yml + sonda listos; medida real en windows-latest bloqueada (workflow_dispatch exige el fichero en main, MEDIDO con gh) -- pendiente de decisión del maestro" --workspace-status in-review --json
```

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com> Claude-Session: https://claude.ai/code/session_01DFRJykjYKS7J5c15KuNB1J
