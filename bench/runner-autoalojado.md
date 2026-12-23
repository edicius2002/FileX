# Manual approval for the self-hosted runner (C44)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/runner-autoalojado.md)

Report on **worker1** (GPU lane: `ENCARGO-C44.md`, in advance of the round 6 because it depended on `N29` (closed in `bench/vivo-y-residuos.md`).

**Reminder of the commission itself, and it was fulfilled:** *«no boots any GPU batch: the teacher will be checking the round 5»*. Nothing measured here touches the default lock or the real card — see §2 for the exact detail of how it was avoided.

---

## 0. Scope — what is mine and what is not, as the order sets

| Yes, it's mine | Done here |
|---|---|
| The security design, probe with `gh api` | §1 |
| Files from *workflow* and changes in `ci/` | §3 |
| Lock question, measure | §2 |
| What modules run on Windows | §4 |

| It's not mine, and I didn't | Why you know that you don't |
|---|---|
| Register the runner, install the service | There's no `./config.cmd`/`./run.cmd` in this commit, not a token ordered |
| Change repository settings in GitHub | All calls `gh api` of this report are `GET`. None of it `PATCH`/`PUT`/`POST`. See §1.3 |
| Push or open PR | `git log` of this branch has no `push`; is stopped in the commit |

---

## 1. Security design — probe, undeduced

### 1.1 What has the HOY setup repository (`gh api`, `2026-09-02`)

```
$ gh auth status
✓ Logged in to github.com account edicius2002 (keyring)
  Token scopes: 'delete_repo', 'gist', 'read:org', 'repo', 'workflow'

$ gh repo view edicius2002/filex --json isPrivate,visibility,defaultBranchRef
{"defaultBranchRef":{"name":"main"},"isPrivate":false,"visibility":"PUBLIC"}

$ gh api repos/edicius2002/filex/actions/permissions
{"enabled":true,"allowed_actions":"all","sha_pinning_required":false}

$ gh api repos/edicius2002/filex/actions/permissions/workflow
{"default_workflow_permissions":"read","can_approve_pull_request_reviews":false}

$ gh api repos/edicius2002/filex/actions/permissions/fork-pr-contributor-approval
{"approval_policy":"first_time_contributors"}

$ gh api repos/edicius2002/filex/actions/runners
{"total_count":0,"runners":[]}

$ gh api repos/edicius2002/filex/branches/main/protection
{"message":"Branch not protected","status":"404"}

$ gh api repos/edicius2002/filex/actions/secrets
{"total_count":0,"secrets":[]}

$ gh api repos/edicius2002/filex/environments
{"total_count":0,"environments":[]}
```

**MEASURED**, the nine lines. Reading:

- **Public repository, without any branch protection `main`.** Ortogonal a C44 (does not change with who Actions can run), but it is a risk area that was already there and that the auto-lodge runner does not create or get worse — it is declared because it was what was there, not because C44 the closing.
- **`allowed_actions: "all"`** — any action of any GitHub repository can be used in a *workflow* this is not the axis of this C44 (does not decide WHO can shoot a job in the runner), but it is the surface that a *workflow* malicious *already merged* could use; it is scored and out of reach.
- **`default_workflow_permissions: "read"`** — the `GITHUB_TOKEN` that receives any job is only reading by default. Well: although a job of the self-helped runner was compromised, the token that carries inside cannot write in the repository without a *workflow* explicitly ask (`permissions: contents: write`, that
  **none** of the two jobs `windows-gpu.yml` ask — see §3).
- **0 *runners*, 0 *secrets*.** Confirm there's nothing to break by accident:
  there is no *runner* since a change of mine could disfigure, not a secret that a misdesigned job could leak.
- **`fork-pr-contributor-approval` = `first_time_contributors`. This is the piece that decides if the design C44 it's acceptable, and HOY's not alone.** With this value, an external collaborator needs approval the FIRST; **the second PR of the same author runs without anyone looking at her** — including *jobs* in the
  *runner* A patient attacker sends an harmless PR (a mistake), waits for approval, and the SECOND PR no longer asks for approval of any kind.
  **This is the exact gap that makes "hand approval" not an ornament.**

### 1.2 The exact mechanism that imposes approval — two layers, not one

**Layer 1 — the adjustment of the repository (`fork-pr-contributor-approval`).** Gate the
*workflow run ENTERO* (all *jobs*) when he shoots it, `pull_request` of someone without writing permission, `first_time_contributors`, is **MEASURED** (§1.1, `GET` direct). The other two possible values of the field —`first_time_contributors_new_to_github` and `all_outside_collaborators`— are
**PENDING to confirm live**: they come out of the public documentation of the GitHub API, not from an answer of this repository. There is no way to sound the `enum` complete without a `PUT` (even if it is with an invalid value, to read the validation error), and a `PUT` is exactly what this commission prohibits — so it is left as a reading of documentation, marked as such, instead of disguised as a measure.
**The only one of the three that closes the gap §1.1, according to the same documentation, it is
`all_outside_collaborators`**: asks for approval in CADA PR of a non-coworker, without exception "first time".

**Proposed change, NOT implemented:**

```
gh api --method PUT repos/edicius2002/filex/actions/permissions/fork-pr-contributor-approval \
  -f approval_policy=all_outside_collaborators
```

**Layer 2 — a `environment` with mandatory reviewers, in the same *workflow*.**
**PENDING to confirm live, just like the `enum` top** — there's no
`environment` in this repository today (0 set up, there's nothing to list with
`gh api repos/edicius2002/filex/environments` beyond an empty list) and creating one to prove it would be the same type of change of adjustments that the order prohibits.
What follows is GitHub documentation, marked as such: *job* with `environment` aiming at an environment with *"Required reviewers"* configured to PAUSA until someone on the list approves it at the IU of Actions, for any trigger — not only `pull_request` of *fork*. If that holds, this layer protects even if the Layer 1 relaxes without wanting; **if not supported, design §3 it's up to dependency
only from the Layer 1**, and we have to say it with the same clarity the day someone checks it out with a *runner* I really do.

**This environment does not exist yet and does not believe it *commit*.** GitHub creates a
`environment` empty — without mirrors, that is to say **without real protection**— the first time a *workflow* I refer to it, if no one has set it up earlier by hand. It is the difference between "YAML says `environment:`" and "the `environment` protects something," and we have to say it out loud because it is exactly the kind of silent defect that pitfalls 27/33/44 of `CLAUDE.md` they taught to fear: a field that seems to be a
defense and it's not until someone completes the other half.

**Steps I've got to give before I search *runner*, and they're not mine:**

1. `Settings → Environments → New environment` → name exact `aprobacion-manual-gpu`.
2. Brand *"Required reviewers"* and add at least one person (recommended: the owner of the repository, who has the machine).
3. Change `fork-pr-contributor-approval` to `all_outside_collaborators` (command above).
4. **Only then** register *runner* (token de `gh api repos/edicius2002/filex/actions/runners/registration-token`, which was not asked here either) with the labels `self-hosted, Windows, gpu, filex` — the first three puts them the installation itself *runner*; `gpu` and `filex` you have to add them by hand when registering.

**Important order:** register *runner* BEFORE THE STORE 1–3 I would leave a window — even if it is minutes — in which one `pull_request` I could already shoot a *job* without real approval (the Layer 1 in `first_time_contributors` it's not enough, and the Layer 2 without reviewers, or not). The order asks to design this carefully so that no one registers the *runner* first and I'll fix it later.

### 1.3 What was NOT changed, with test that it didn't change

All calls `gh api` of this session — the nine of §1.1 and a couple more explorations that did not provide useful information (`fork-pr-workflows-approval`, name of wrong endpoint, `404`; `runner-groups`, not applicable to a personal account;
`selected-actions`, `409` because `allowed_actions` it's already `all`)— are `GET`. **None of it `--method PUT/POST/PATCH/DELETE`.** MEAN BY Direct Inspection: It is literally what is transcribed into §1.1, not a promise apart.

---

## 2. Lock Question — MEASURED, with positive and negative control

**Decision: the *job* IC is NIEGA to run the GPU modules if the lock is taken. It does not wait indefinitely.**

### 2.1 Why, with number

- `FILEX_GPU_ESPERA` (the one that uses `Lock.__enter__` in production **900 s** by default — thought for a human lot to be cut to half-conversion
  *runner* of IC inheriting that value could remain **15 minutes** standing on top of a real lot without saying anything useful, and a human lot can last **up to 40 minutes between configurations** (pitfall 100) — there's a no-speakable probability that *job* IC loses against the clock anyway, only 15 minutes later and more expensive.
- Taking and dropping the lock is cheap: **~0,6 ms / ~1,1 ms** medium (see below), so reinvent each 250 during a short wait costs nothing for itself — the expensive is the WAIT, not the restart.
- Recovering a real orphan costs **0,171 s** on this machine — fast compared to any reasonable waiting, so a *job* I think YES dies in the middle (GitHub cancels, the *runner* it falls) will not leave the lock unsuitable for the next attempt, nor for a *worker* human.

**Mechanism:** `ci/lock_preflight.py`, that checks the lock with a short wait (30 s by default) and the SUELTA immediately if it gets it — it does not hold it throughout the *job*; every test module that really touches the card keeps taking yours on its own, with `FILEX_GPU_ESPERA=30` set for the whole step (see
`windows-gpu.yml`, which also cuts the waiting time of each individual module, not only the preflight).

### 2.2 Measured, with lock SLED — zero interference with the real machine

**Methodology, just like N29:** all the measures in this section use an isolated lock file (`ruta=`), never `%TEMP%/filex-gpu.lock`. No call uses
`with gpu.Lock(...)` (which calls `guardia()` and therefore `nvidia-smi`); is used
`.tomar()`/`.soltar()` direct. **Zero consultations `nvidia-smi`, zero contact with the real lock, zero use of the card** — script and data in
`bench/salidas-runner-autoalojado/sonda_lock_ci.py` /
`bench/salidas-runner-autoalojado/sonda_lock_ci.json`.

**Cost of taking/solving (n=9, lock isolated):**

```
tomar:  mediana 618,5 µs  (primer intento 9 424,3 µs -- Windows Defender
                            calentando el primer arranque, trampa 7)
soltar: mediana 1 144,8 µs
```

**NEGATIVE Control — a living owner, real (actual child process, not an invented PID): NO stealing.** Pitfall 36: a "no interfere" without a case in which it interferes means nothing.

```json
{"robo_indebido": false, "dt_s": 1.014, "pid_dueno_vivo": 33592}
```

With `espera=1.0`, the attempt returns `False` to the 1,014 s — matches the top order, or before (there is no false robbery) or long after (it is not hung).

**POSITIVE Control — Dead Owner of VERDAD (`taskkill /F /T` about a real child process, exactly the mechanism of the pitfall 47: `finally` not executed): SE recovers, and fast.**

```json
{"recupero": true, "dt_s": 0.171, "pid_muerto": 33248,
 "campos_lock_antes": ["hijo-ci", "33248", "33248", "python.exe", "...", "..."]}
```

**0,171 s** — most of it is the own `tasklist` that `_vivo_win32` invokes (this machine is Windows; in a *runner* Linux would be `_vivo_posix`, Measured on
`bench/vivo-y-residuos.md` to <5 ms). This is test that **N29 it's not just theory for this assignment**: is literally the mechanism that makes it possible to say "if the *job* IC dies in the middle, the next attempt does not stay forever" with a number behind, not a promise.

### 2.3 And the preflight itself, tested in the two branches (oiled))

```
$ GPU_LOCK=<aislado> python ci/lock_preflight.py --espera 3
LIBRE: el lock estaba disponible ...
rc=0

$ GPU_LOCK=<aislado, con un dueño vivo de verdad de fondo> python ci/lock_preflight.py --espera 2
OCUPADA: ... no consiguió el lock en 2 s -- se omiten los módulos de GPU ...
rc=2
```

**MEASURED**, the two branches of the `if inputs.correr_gpu` / `steps.lock.outcome` that uses
`windows-gpu.yml`.

---

## 3. The *workflows* and changes in `ci/`

### 3.1 `.github/workflows/windows-gpu.yml` — new

Two *jobs*, deliberately separated by DOS different mechanisms (so that a single design failure does not pull the two – see the header comment of the file itself for full reasoning):

- **`medir-interno`**: shoot `push`/`workflow_dispatch`, and in `pull_request`
  **only if the PR is the repository itself** — the first two already require writing permission, imposed by the platform, not by this YAML.
- **`pr-con-aprobacion`**: shoot `pull_request` from outside the repository.
  `environment: aprobacion-manual-gpu` (§1.2). Run SIEMPRE without GPU modules (`test_gpu_lock`, `test_hito2`), whatever the state of approval — third layer, narrower than the approval itself (pitfall 33: exclusion + damage limit if exclusion fails).

`correr_gpu` (entrance `workflow_dispatch`, by default `false`) is the only way to activate the two modules that touch the real lock, and it only exists in the *job* that already requires writing permission to shoot.

**Validation (the only thing that can be validated without the *runner*):**

```
$ python -c "import yaml; yaml.safe_load(open('.github/workflows/windows-gpu.yml'))"
YAML válido
jobs: ['medir-interno', 'pr-con-aprobacion']
```

A first attempt had a `run: & "$env:FILEX_PY" ...` in one line, that YAML interprets as an ANCLA (`&` at the beginning of a scaler without quotation marks) and not as the invocation operator of PowerShell — **MEASURED, `yaml.safe_load` rejected him with
`ScannerError`** before you reach any *runner*. Fixed by passing those steps to block `run: |` (inside a literal block, `&` in the middle of the first line is no longer read as a start of climbing). It is no known pitfall of the project:
is a new one, from the same family as the 19 —a host language with special character rules that clash with the language that it carries within—but about YAML+PowerShell, not about shell heredocs.

**What can NOT be validated without *runner*, and declared itself a:** that
`ci/sonda_windows.py` and run the same within *job* (Rots of the
*checkout* of the *runner*, service permits, variable `vars.FILEX_PY` without fixing yet), than the `environment` actually locks once configured, and the
*preflight* the lock behaves the same as competing with a *worker* real human instead of with an isolated test process.

### 3.2 `ci/sonda_windows.py` — new, mirror `ci/sonda_linux.py`

Same exact mechanism (take by MOU), `rc` registered, never deduced — pitfalls 52 and 25), but **not freeze `ci/windows-apto.json` by himself**: accepts `--json` and without it, he doesn't write anything §4: write that list from a machine that is not the
*runner* would be to repeat the pitfall 104 with the papers changed.

### 3.3 `ci/lock_preflight.py` — new

The mechanism of §2, extracted to your own file to be reusable outside of this
*workflow* (for example, if one day `bench/lib/harness.sh` migrate to the same pattern — follow **PENDING**, pitfall 90/96, and it's not on this charge).

### 3.4 `ci/integridad.py` — Not touched, and a declared consequence

No need to change any checks, but **create a `bench/runner-autoalojado.md` get FAILURE up the check `informes-registrados`**, because that report is not quoted in `ESTADO-Y-REPARTO.md` — and `ESTADO-Y-REPARTO.md` is a "master" file that
**«nobody writes except the consolidation agent»** (file containment rule), so I don't edit it myself. **MEASURED, before and after:**

```
ANTES (sin este informe):
  OK  informes-registrados   72 informes, todos citados

DESPUÉS (con este informe):
 MAL  informes-registrados   73 informes, todos citados
        runner-autoalojado.md
FALLA: informes-registrados
```

(The text "all quoted" of the second block is the same `ci/integridad.py`: his
`detalle` is calculated on TOTAL, not on the ones quoted — the list of
`problemas` from below, with the name of the file without quoting, it is the one that really says what is missing. It is not a file of mine and I did not change it for this.)

It's a FAILURE **expected and correct**, not a check defect: it closes the one who consolidates this round, registering the row in `ESTADO-Y-REPARTO.md`. Declaring it here is the alternative to someone discovering it by surprise in the next
`ci/integridad.py` and do not know if it is a new fault or the already known expense of this report.

---

## 4. The prize — modules suitable in Windows, measured LOCAL, declared as such

**This is NOT the list of the *runner*. The *runner* does not exist.** It's Windows, with
`D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, in the development machine — exactly the distinction that the commission asks, and the pitfall 104 applied in the right sense this time: this is not published as if it is what the
*runner*.

### 4.1 MEASURED, 15 of 17 modules, without touching the real lock or card

```
$ python ci/sonda_windows.py --tope 90 --excluir test_gpu_lock --excluir test_hito2 \
    --json bench/salidas-runner-autoalojado/windows-local.json

EXCLUIDOS a propósito (no se ejecutan): test_gpu_lock, test_hito2

modulo                     verdicto   corr   salt   fall     seg
----------------------------------------------------------------
test_a7_ciego              APTO         6      0      0     2.8
test_bitrate_y_lock        APTO        17      0      0     0.4
test_cancelacion           APTO        20      0      0    19.4
test_cancelacion_procesos  APTO        15      0      0    20.3
test_cerrojo               APTO        24      1      0    40.2
test_cerrojo_unico         APTO        15      0      0     2.3
test_contrato_v            APTO        19      0      0     0.8
test_firmas_cierre         APTO        32      0      0     0.5
test_hito1                 APTO        32      0      0     3.8
test_hito4                 APTO        31      0      0    15.7
test_hito5                 APTO        25      0      0    29.5
test_hito6                 APTO        52      2      0     0.6
test_hito7                 APTO        42      0      0    16.7
test_sondeo                APTO        38      0      0     1.8
test_watcher_n              APTO        19      0      0     2.1
----------------------------------------------------------------
APTOS 15 de 15 · 387 pruebas · 3 saltadas · 156.9 s en total
```

Why these two were excluded, EXPLITTO at the output (not a silent gap): they are the only two modules of the 17 that they touch `filex.gpu.Lock` with the file by DEFECTO (not isolated) or invoke `ffmpeg -c:v hevc_nvenc` indeed —confirmed by
`grep`, not supposed—and the commission of this round explicitly asks not to touch the GPU.

### 4.2 The 2 excluded, with its data — from THIS SAME session, not from another machine

`test_gpu_lock` and `test_hito2` **yes, they ran**, today, on this machine, inside the closing `N29` (`bench/vivo-y-residuos.md` §1.4): **39/39 in isolation** and inside the **434 passed** from the complete suite. They do not repeat here to not touch the real lock again in this session — quoting them from the previous session, instead of pretending that they do not exist, is the difference between a declared exclusion and a gap.

### 4.3 The honest number, and his two halves

- **MEASURED Today, local, without GPU:** 15 of 15 modules implemented, **387 tests, 0 failures**.
- **MEASURED Today, same interpreter, same machine, included GPU (previous session, same day):** 2 modules plus, **39 additional test, 0 failures** (part of the 434 of `bench/vivo-y-residuos.md`).
- **Total Windows-local, today:** 17 of 17 modules, without combining them in a single false figure: two measures of two moments, declared separately on purpose.
- **PENDING, and you can't close without the *runner*:** if this list is held in the REAL environment of *runner* — another *checkout*, maybe another version of Docker Desktop, the variable `vars.FILEX_PY` without fixing yet, the service running with another Windows user 104 is exactly the distance between "cut on my Windows" and "cut on the *runner*", and here's no honest way to close it without
  the second.

**No writing `ci/windows-apto.json`.** The first legitimate freeze on that list is produced by the *job* `medir-interno` running in the *runner* really — it's designed for that in §3.1— and post it here, measured in the wrong machine, would be repeating the pitfall 104 with the papers exactly changed: the warning that the commission itself quotes.

---

## 5. What's left, complete listing

- **All that demands *runner* I really do**: register, install as a service, fix `vars.FILEX_PY`, confirm that `windows-gpu.yml` run without real syntax/entourage errors (only validated `yaml.safe_load`, not with a
  *runner*).
- **The two GitHub settings §1.2**, in the order indicated therein.
- **The first `ci/windows-apto.json`**, measured in *runner*, not here.
- **Migrate `bench/lib/harness.sh` to the same pattern `lock_preflight.py`** — same slope as pitfall 90/96, it's not this order.
- **Register `bench/runner-autoalojado.md` in `ESTADO-Y-REPARTO.md`** — it's the one who consolidates, not me (§3.4).

---

## 6. Acceptance

**The complete suite of the `pruebas/`** in this round, by the way: the order expressly asks not to touch the GPU, and the complete suite includes
`test_gpu_lock`/`test_hito2`, they do touch her (§4.2). What YES was verified, all in this machine, with `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` (3.11.9, `sys.platform == "win32"`), Docker up:

- `ci/sonda_windows.py` on 15 modules: **387 passed, 0 failed** (§4.1).
- `ci/integridad.py`: **9/9 before** of this report, **8/9 after** — the ninth is the `informes-registrados` expected and explained in §3.4, not a regression.
- `python -m py_compile` about the three files `.py` new: without mistake.
- `yaml.safe_load` on `windows-gpu.yml`: valid (§3.1).
- No file `filex/` it's touched — **zero risk of product regression** in this round, only `ci/`, `.github/workflows/` and `bench/`.

**Machine state:** GPU without touching for this task — zero calls
`nvidia-smi`, zero use of the default lock, no loaded engine. Everything
`sonda_lock_ci.py` did it §2.2 were FICHERO operations on isolated routes (`.tomar()`/`.soltar()`, never `with gpu.Lock(...)`, that is the only thing that calls `guardia()`/`nvidia-smi`) — not a card query in the entire session.

---

## 7. Delivery

Committed in `edicius2002/filex-gpu`. It didn't push, PR didn't open, no GitHub adjustment was changed, no record was registered *runner* — the four, as requested by the commission.
