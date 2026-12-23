# Reliability of three concurrency tests (N30)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/pruebas-de-carrera-y-acciones.md)

**Task R12 · worker2, CPU/Docker lane, `edicius2002/filex-cpu`.** Two topics without any relation: `N30` (code fixing, the first time this series of rounds asks instead of measuring) and `C45` (anchor three actions of GitHub for `sha`). `C46` remains out — declared in §3.

**Machine:** *worktree* `C:\Users\krato\orca\workspaces\FileX\filex-cpu`. Windows 10, Python 3.11.9. **worker1 has the card** on the GPU lane of the round 12 (`B7`+`B8`):
it didn't touch. **Docker fell during the session itself**, as the order was on:
in the middle of the first round of the suite, `filex-convertx` and `filex-snapotter` they showed up
`Exited (137)` without anyone touching them — they were restored with `docker start` (non-destructive, the containers already existed) and the next round was clean. It is the exact cause of a transient failure not related to `N30` documented in §1.4.

**Date:** 03/09/2026.

---

## 1. `N30` — all three tests, arranged

### 1.1 Diagnosis, inherited and not repeated

Two families, already established by previous rounds of verification (`ESTADO-Y-REPARTO.md`, row `N30`, five observations):

- **Family 1** (`test_cerrojo.py::CarreraEntreProcesos::test_sin_el_cerrojo_de_maquina_los_dos_procesos_devuelven_ok`): tests a race window that may never open. The `GO` signal synchronizes process startup. The two `convertir()` calls may still reach the critical section at different times.
- **Family 2** (`test_cerrojo.py::DuenoMuerto::test_el_candado_se_recupera_solo_al_morir_su_dueno` and
  `test_cancelacion_procesos.py::DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra`): tests the wait for the operating system to release a byte-range lock after `taskkill`. The test checks only once and has no time limit. Two authors independently used the same approach (see the third observation in `N30`).

### 1.2 Family 1 — instrumentate the window, do not relax `assertTrue`

**`_papel_convertidor`** (the competing son process) now publishes `ini`/`fin` —
`time.perf_counter()` right before and right after `fx.convertir()` — on your JSON output. `time.perf_counter()` comparable **between processes** in this machine: in Windows it envelops `QueryPerformanceCounter`, without origin by process, already probed with the same purpose `bench/oraculo-y-gotenberg.md` §1.3.

The test checks the flap before nothing else:

```python
if len(filas) == 2 and not (filas[0]["ini"] < filas[1]["fin"] and
                            filas[1]["ini"] < filas[0]["fin"]):
    self.skipTest("la ventana de carrera no se abrió bajo esta carga: ...")
```

**Verified with synthetic data** (without relying on playing the real race): a
`TestCase` with `_carrera()` replaced by two rows with `ini`/`fin` deliberately serialized (`0,0-1000,0 ms` and `1500,0-2500,0 ms`) gives **`skipped`, 0 errors, 0 failures**, with the exact message quoting both windows. The logic of overlap was checked in addition with four cases (real, serialized, exact border, annoying) — the four give the correct boolean.

**He didn't relax `assertTrue(any(f["bytes"] != reales for f in filas), ...)`**: he can still fail, and in fact failed once during the verification of this same round (§1.5).

### 1.3 Family 2 — re-intento con tope, not a single check

The two tests change from the same pattern: replace the single check after the
`kill`/`taskkill` by a loop with a tope declared (2 s, probing each 20-50 ms):

- **`test_el_candado_se_recupera_solo_al_morir_su_dueno`**: reintenta
  `nucleo._reservar_destino(self.salida)` until he returns `True` or are exhausted 2 s.
  **The assertion of "immediacy" was not lost, it was relocated**: now demands that **every single attempt** less late 100 ms (`_reservar_destino` does not carry any of his own expectations — confirmed by reading `filex/cerrojo.py::Candado.tomar()`, that with
  `espera=0` test once and return without sleep), instead of demanding that the recovery **total** —including the time it takes for the operating system, outside the control of the function—to be immediate.
- **`test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra`**: reintenta
  `self.sv.job(self.jid)` until `estado == FALLIDO` or are exhausted 2 s. It is safe to reintent: `_es_huerfano` only read the lock (no mutation) while you do not find it free, and once you detect it you will leave `estado=FALLIDO` written on disk, so later calls keep seeing the same result.

Both of them still fail in truth if the lock is never released — the top is not a promise of success, it is a limit of patience.

### 1.4 Verified under real load, with collateral finding

**Method:** processes `powershell` in the background making an empty loop tied in time (not to leave orphans), varying between 8 and 26 processes according to the batch, with the CPU measured before/during with `wmic cpu get loadpercentage`. A first attempt at CPU 100 % with 26 processes **left the machine itself unusable for several minutes** —up to trivial commands (`tasklist`) it took more than 30 s—and they had to be killed
(`Stop-Process -Force`) to regain control: **is a data in itself, not a side effect**. The "true" burden of this project (worker1 with the GPU) has never reached that end; the rest of the verification used moderate loads (8-10 processes, 48-62 % CPU measured), more representative.

| Batch | Load processes | CPU | Outcome of the 3 tests |
|---|---:|---:|---|
| No synthetic charge | 0 | 37-41 % | 2/2 pass (insulated)) |
| Moderate | 8-10 | 48-62 % | 18/18 repeated past, without observed skip |
| Extrema | 16-26 | 90-100 % | Degraded machine; clean executions were not completed |

**With a moderate load, none of the three skipped or failed ~18 repetitions** — the race window opened in all, so the instrumentation could not show itself "disparing" in those tandas. The mechanism of the `skipTest` with synthetic data (§1.2) precisely because reproducing the real condition of "not opening the window" was more difficult to force externally than to let it happen on its own
under the actual load of another round — which is, at last and beyond, the one that motivated the five original observations.

**Collateral finder, not wanted:** during a complete suite batch under synthetic load, **failed a test that is none of the three of the `N30`**:
`test_cancelacion.py::ContenedorReal::test_cancelar_mata_el_contenedor_y_no_solo_el_cliente` (a `assertFalse` about whether the Docker container was still alive after canceling. He coinced with the Docker drop described in the header — `docker ps -a` showed `filex-convertx` and `filex-snapotter` as `Exited (137)` right then. Reproduced in isolation after rebooting the two containers: **it's clean**. It's not from `N30` (don't touch any locks
process or dead owner locks) and your code has not been touched — it is declared here because **CLAUDE.md asks to report the faults as failures**, not because there was a need for a settlement.

**Second collateral finding, under extreme loading sludge:**
`test_hito4.py::NoBloquear::test_convert_devuelve_el_asa_al_empezar` failed by an assertion of **absolute** (`< 200 ms`, returned 973 ms) — a performance test, not a race, sensitive to any load sufficiently high. It passes clean with the charged load. It is also not of `N30` and it's not touching.

### 1.5 A Finding that Refins the Family Diagnosis 1 — declared, not closed

**During the verification under synthetic load, the family's own arranged test 1 failed once — with confirmed overlap.** The message `skipTest` did not shoot (the two windows `ini`/`fin` They were overlapping, but the last assertion —`any(f["bytes"] != reales for f in filas)`— it's the test doing exactly what you asked for: **detect a real fault, not pretend one**. But
also reveals that the original diagnosis ("the window does not open") is **necessary and not sufficient**: A single stroke of the two calls to `convertir()` does not guarantee that the final writing to the shared destination overlaps in the strict sense that the assertion needs. Hypothesis, not confirmed with additional instrumentation for lack of time this round: low extreme scheduling, son A can end his `convertir()`,
to be evicted BEFORE reading `os.path.getsize()`, let the B son complete his entire conversion during that break, and when he resumes reading the B file instead of his own — with what his report "by accident" coincides with the final state instead of describing his own.

**The arrangement has not been extended this round.** Reasons: (a) has only been seen once, in the most extreme loading shelf (90-100 % CPU, the one that left the machine almost unstable — §1.4), far above what this project calls real load; (b) the 18 repetitions under moderate load did not show it; (c) instrument the writing itself (instead of the full call to `convertir()`) demands a hook inside
`filex/nucleo.py` similar to that of `_papel_ventana_convertidor` (that already exists for a different career, that of the third non-cooperative), and design it well worth a round of its own, not an added last hour. **It is declared as known residue**, in the spirit of `bench/oraculo-y-gotenberg.md` §1.5: better a residue with name than pretending to close.

---

## 2. `C45` — the three actions, anchored by `sha`

The 11 exact lines that the order listed, in the three files of *workflow*, with the
`sha` complete 40 characters and tag in a comment:

| Action | `sha` | Source |
|---|---|---|
| `actions/checkout` | `3d3c42e5aac5ba805825da76410c181273ba90b1` | `gh api repos/actions/checkout/git/refs/tags/v7` |
| `actions/setup-python` | `5fda3b95a4ea91299a34e894583c3862153e4b97` | `gh api repos/actions/setup-python/git/refs/tags/v7` |
| `actions/upload-artifact` | `043fb46d1a93c77aae656e7c1c64a875d1fc6a0a` | `gh api repos/actions/upload-artifact/git/refs/tags/v7` |

**Verified, not invented** (the order explicitly requested: each `sha` he got out of it `gh api repos/<owner>/<repo>/git/refs/tags/v7` (the `type` of the object `commit` directly, without annotated tag that dereferred) and crossed against
`gh api repos/<owner>/<repo>/commits/<sha>` to confirm that the commit exists and its message is plausible — `actions/setup-python` even literally says it: *«Update GitHub Actions to use checkout and setup-python actions version 7»*.

`git diff` confirms that **they just changed the 11 lines** (`uses:`), nothing of indentation or of blocks `with:` that surround them. `.github/dependabot.yml` does not need to touch: Dependabot already supports native actions anchored by
`sha` with the label in commentary, and will continue to propose *bumps* readable.

**It's not been done `git push` test** (the order offered it as optional and not as a delivery condition) — the cheap check that was done is the cross-check by API described above, before pasting each `sha`.

---

## 3. What was left out

**`C46` it's not touched.** The commission explicitly marked it as a non-priority and conditioned to spare time with margin after `N30` and `C45`; `N30` cost more than expected (the finding of §1.5 required a full round of check under load, with its own unstable machine incident that had to be resolved before further).
It is declared for the next round, just as it was made with `C5`/`C36` and `C28` complete in previous rounds.

---

## 4. Verification

**Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, Python 3.11.9, `win32`.

**Environment:** Docker up (comprovised with `docker info` before touching anything, as requested by the order — and fell once a half-session, see header). Without GPU taken. CPU with variable load and measure in each batch (§1.4), from 37 % (without added load) to the end of 100 % with the degraded machine.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q
```
→ **460 passed, 3 skipped, 0 failed** in the final round, with the charged load 3
`skipped` are the honest of always (spot of milestones 6 absent and absent
`FILEX_PRUEBAS_SIDECAR=1`+card). None of the three tests `N30` skippered in this concrete batch — the mechanism of `skipTest` of the Family 1 was checked separately, with synthetic data (§1.2), because forcing the actual condition was more difficult than letting it occur naturally under the load of another round.

**What was left out of the check and why:** no attempt has been made to reproduce the "do not open the window" of the Family 1 with a CONTROLADA and MODERADA load — it was only achieved with such extreme load that it degraded the machine itself, which is not representative. The mechanism was validated on another way (synthetic data), §1.2), that is a different and weaker guarantee than "did failed and
stop failing on this same machine" — the difference is declared instead of dissimulating it.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe ci/integridad.py
```
→ **9/9 OK checks.**

**Machine state:** declared in the head and in §1.4.

---

## 5. Outputs on disk

None: this round is IC testing code and configuration, without new measurement harnesses. All test of §1.4-1.5 lives in the outputs of `pytest` cited and the specific checks described in the text itself.
