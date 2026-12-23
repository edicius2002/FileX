# Platform-specific results and remaining cases (N29, B23)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/vivo-y-residuos.md)

Report on **worker1** (GPU lane), round 5. Task: `ENCARGO.md` /
`ESTADO-Y-REPARTO.md` §Round 5.

---

## 0. The outline and warnings of the round, as requested by the order

- **Worktree:** `C:\Users\krato\orca\workspaces\FileX\filex-gpu` (branch
  `edicius2002/filex-gpu`). CCB is dismantled (round decision) 5).
- **Venvs:** none at worktree. They are used by absolute route from
  `D:\Work\research\FileX\.venv-ai\` (RapidOCR, Docling, torch CUDA) and
  `D:\Work\research\FileX\.venv-mcp-filex\` (test suite). **Nothing was installed in them.**
- **Absolute figures:** the 140 cells of `bench/k-oem-acantilados.md` measured from `D:` (worktree of CCB); those of this report, from `C:` (worktree de Orca). **It's another volume, not just another batch** — absolute figures of time between the two reports are not compared; repentance and `k` (a dimension, about the same corpus and the same evaluator) are comparable.
- **GPU:** `filex.gpu.Lock` taken by configuration, unique and untapped driver, restarting the Python process between configurations (the assignor does not return VRAM — pitfall 67). Documents traveled from greater to less native dpi within each process (`d5a` 90 → `d5c` 80 → `d5` 72 →
  `d5b` 60), like I was `b23_k_d5.py`.
- **Without Docker in this part of the commission:** GPU rail, does not touch containers.

---

## 1. N29 — `filex.gpu.Lock._vivo()` I didn't know to ask outside of Windows

### 1.1 The failure, as worker2 left him diagnosed (`bench/ci-y-contrato.md` §1)

`_vivo(winpid, imagen)` I called **only** to `tasklist` (Windows). Outside Windows, `subprocess.run(["tasklist", ...])` starts `FileNotFoundError`, the
`except` I caught the mistake and returned `True` — "live" — on the safe side of the error of the original pitfall: **an orphan lock never recovers outside of Windows**, determinist, 100 % it wasn't "no card" (as I said) `ci/linux-apto.json` on `test_gpu_lock`) "There's no FFmpeg with NVENC" (as it said about a cell `test_hito2`): the test is not
touch either of the two things, it's a mutex test.

### 1.2 The settlement

`filex/gpu.py`: `_vivo()` now **dispatch by platform**:

```python
def _vivo(winpid, imagen):
    if not winpid:
        return True
    if sys.platform == "win32":
        return _vivo_win32(winpid, imagen)   # exactamente el código de antes
    return _vivo_posix(winpid, imagen)       # NUEVO
```

`_vivo_win32` is **byte a byte** the previous code (regression-zero by design: who played no touch `tasklist` it can't get worse). `_vivo_posix` it's pure Python over `os.kill(pid, 0)`, in POSIX **yes** has standard semantics and does not need any external binary:

- `ProcessLookupError` (ESRCH) → the PID does not exist → `False` (really dead, you can steal).
- `PermissionError` (EPERM) → the PID exists but it is not ours → `True` (not steal).
- Any other `OSError` → couldn't ask → `True` (safe side).
- If the PID exists, it is checked `/proc/<pid>/comm` against `imagen` — the POSIX equivalent of `_vivo_win32` against the column
  `tasklist` — because POSIX **also** reuse PID. Without `/proc` (non- Linux) cannot verify the identity and is answered `True`.

**Why is it not the same average `bench/lib/harness.sh` (pitfall 90):** shell harness uses `/proc/$$/winpid` + `tasklist` without `.exe`, that's half the pitfall 90 already documented broken in WSL. This function **no** use either of the two pieces: `os.kill`, that does work on the performer without relying on a Windows binary accessible from the PATH of another operating system.

**Why you can't reuse as a substitute on Windows — MEASURE on this same machine:**

```
platform win32
kill(self,0) OK
kill(fake,0) FAIL OSError [WinError 87] El parámetro no es correcto
proc exists? False
```

On Windows, `os.kill(pid_inexistente, 0)` gives a `OSError` generic (`WinError 87`), **no** `ProcessLookupError` — so the dispatch by
`sys.platform` it's not cosmetic. Without it, `_vivo_posix` bad would sort a dead PID in Windows like "can't ask, not steal," perpetuating the same bug with another disguise.

### 1.3 Positive and negative control, in real Linux (pitfall 40: sound the mechanism, not just the result)

Executed **WSL2 Ubuntu, Python 3.14.4** (`wsl -e python3`, non-deducting documentation `os.kill` — pitfall 45), importing `filex.gpu` from the same tree of this worktree via `/mnt/c/...`, with `GPU_LOCK` pointing to an isolated file in `/tmp` (own of the VM of WSL2, does not cross Windows — pitfall 41/90).

**Direct probe of `_vivo()` (five cases, without going through `Lock`):**

```
platform linux
vivo(pid propio, imagen correcta)            = True   (esperado True)
vivo(pid propio, imagen FALSA)               = False  (esperado False)
vivo(pid de un proceso ya terminado, sin imagen) = False (esperado False)
vivo(pid absurdo)                            = False  (esperado False)
vivo(sin winpid)                             = True   (esperado True)
TODO OK: mecanismo POSIX de _vivo() verificado en Linux real (WSL2 Ubuntu)
```

**POSITIVE Control, extreme to extreme over `filex.gpu.Lock` complete:** a real son process takes the lock (`GPU_LOCK=/tmp/aislado-n29.lock`), it is verified that the file brings **the real PID of the child** (not a pitcher — pitfall 93, already covered because the process itself publishes its
`os.getpid()`), kills the son with `SIGKILL` (orphan of truth, without
`finally` to clean up) and try to take the lock again:

```
hijo dice tomar()= True
campos del lock: ['prueba-n29', '2648981', '2648981', 'python3', ..., '/mnt/c/...']
recuperacion: ok= True tardo 0.001 s
N29 CERRADO EN LINUX REAL: el huerfano SI se recupera
```

**NEGATIVE Control, same scenario, with the `_vivo()` VIEJA reprinted on purpose** (monkeypatch `gpu._vivo` to the version that only calls
`tasklist`), to prove that without the arrangement the mechanism really failed as it was said — not only "the new code passes," but "the old code did not pass, for the reason it is claimed":

```
CON EL BUG VIEJO: ok= False tardo 2.425 s (esperado False, ~2s: nunca se recupera)
CONTROL NEGATIVO CONFIRMADO: sin el arreglo, el huerfano NUNCA se recupera
```

**MEASURED**, the two directions.

### 1.4 Regression-cero in Windows

Executed in Windows (`D:\...\​.venv-mcp-filex\Scripts\python.exe`, this machine):

```
pruebas/test_gpu_lock.py pruebas/test_hito2.py -q
39 passed, 11 subtests passed in 36.33s
```

No behavioral changes in the Windows branch: `_vivo_win32` is a literal copy of the previous code.

### 1.5 New tests and those that stopped needing the `skipUnless`

- **`pruebas/test_gpu_lock.py`**, two new kinds of mechanism (11 tests): `VivoDespachaPorPlataforma` (spy, with `mock.patch.object`, which branch is invoked according to `sys.platform` — it's not enough that the result is correct, pitfall 40) and `VivoPosixMecanismo` (`os.kill`/`open` hand controlled, separating the three POSIX answers that Windows does not distinguish).
  These run in **any platform**, included this Windows machine.
- The two methods that they carried `@unittest.skipUnless(sys.platform == "win32", ...)` for this exact cause —
  `pruebas.test_gpu_lock.GpuMutex.test_python_excluye_y_muerto_se_libera` and
  `pruebas.test_hito2.LockDeGpu.test_recoge_un_huerfano_con_espera_cero` —
  **they lose the skip**: the mechanism that motivated it no longer exists. **MEASURED that now also happen in real Linux**, not just deduced:

```
=== WSL2 Ubuntu, Python 3.14.4, python3 -m unittest ===
pruebas.test_gpu_lock:  Ran 2 tests ... OK
pruebas.test_hito2.LockDeGpu:  Ran 9 tests ... OK
```

  (The rest of the `test_hito2.py` outside `LockDeGpu` it didn't run completely WSL2 — it's not necessary for this assignment and it could depend on `ffmpeg`/GPU absent in that specific session; the exact class that changed was corrected.)

### 1.6 What was not touched, and why

- **`bench/lib/harness.sh`** (`_gpu_dueno_vivo`, half shell): continue with `/proc/$$/winpid` + `tasklist`, the problem that documents the pitfall 90. **It's not the same code** that `filex.gpu._vivo()` — are two different primitives already declared in the docstring of the module (§1) — and the order is to fix `filex/gpu.py`, not shell harness. Migrate the harness to the mutex (or give it its own POSIX branch) continues **PENDING**, and it is
  also the same slope as pitfall 90/96 already left written on migration 24 of 25 test harnesses `.py`.
- **`filex/verificador.py`, `filex/motores.py`, `filex/api.py`,
  `filex/nucleo.py`**: not touched (worker rail2).

---

## 2. B23 ((remains) — 4 configurations missing from the cluster 9

`bench/k-oem-acantilados.md` I had measured 5 of 9 configurations (RapidOCR v6+R6, PaddleOCR v6 medium, EasyOCR, Tesseract psm3, Tesseract Psm11) about family `d5` (4 documents, 60/72/80/90 native dpi) × 7 factors (0,75 / 0,875 / 1,00 / 1,125 / 1,25 / 1,40 / 1,60). This report completes 4 that were left: **Docling defect, Docling+R6, RapidOCR v6 small defect, RapidOCR v5 mobile defect** — 112 cells plus (4 settings × 4 documents × 7
factors), SAME grid and SAME evaluator (`bench/scripts/ocr_eval.py`,
`evaluar(texto, "acentos", REF)` with `REF` of `d4_texto.BLOQUES`, 610 → 596 accentuated) for repentance to be comparable cell to cell with the 5 already published.

**New Scripts** (`bench/salidas-k-oem-acantilados/`): `b23_resto_rapidocr.py` (RapidOCR v6/v5 defect — same gray raster recipe, route, without declaring pHYs that `rapidocr-r6`; **reuses 28 `kf####__doc.png` already existing** by name) and `b23_resto_docling.py` (Docling defect/+R6 — does not consume PNG:
rasterizes the PDF itself with `RapidOcrOptions.scale`, same as
`bench/salidas-k-motor/docling_lote_km.py`, backend `torch`, `lang=english` — the same historical flaw of that script, to compare to the rows "Docling..." of `bench/k-por-motor.md`). Unique and untapped driver
`conductor_b23_resto.sh`, rebooting the Python process between configuration and configuration.

The three scripts calculate `ROOT` from its own location (`os.path.dirname` repeated) instead of hardcode it — the `ROOT` fixed `b23_k_d5.py` I was pointing to
`D:\...\.ccb\workspaces\worker1`, that no longer exists after dismantling CCB in this same round `ROOT` fixed would have repeated the `rc=127` of the pitfall 100 next time I change the worktree infrastructure.

### 2.1 Verified before writing (pitfall 99), the 112 cells

```
conductor_b23resto.progreso.log:
FIN docling-def       rc=0 celdas=28
FIN docling-r6         rc=0 celdas=28
FIN rapidocr-v6-def    rc=0 celdas=28
FIN rapidocr-v5-def    rc=0 celdas=28
```

By cell (`rc_reps`, three repetitions per cell — closes the gap
`b23_k_d5.py` she had annotated: she had no records `rc` for GPU engines):

| Configuration | omitted by VRAM | non-determinists | CER=100 % | `rc≠0` |
|---|---:|---:|---:|---:|
| Docling defect | 0/28 | 0/28 | 0/28 | 0/84 |
| Docling+R6 | 0/28 | 0/28 | 0/28 | 0/84 |
| RapidOCR v6 small defect | 0/28 | 0/28 | 0/28 | 0/84 |
| RapidOCR v5 mobile defect | 0/28 | 0/28 | 0/28 | 0/84 |

**No configuration approaches "100 % from their cells to CER 100 %"** — discarded by inspection, not by confidence in the `rc` of the process. `err.log` of the four without a single line `WARN`/`ERROR`/`Traceback` (apart from a
`UserWarning` of PyTorch on `padding='same'`, benign and already seen in the smoke test 8,8–9,0 GiB throughout the session (Docling guard at `VRAM_TOPE_MIB=11500`, never activated).

**Ruin, honest:** the two witnesses (CLAUDE.md §3) give `limpia` in 3 of 4 settings; **`docling-def` returns `SUCIA`** (process witness: 58,0 ms when you start compared with 26,7 ms of reference at rest, level 2,18) — coincides with the cold start of that process (first weight load of the session), not with sustained containment (`proc_fin` drops to 40,1 ms). **It does not affect the CER or determinism** (both verified by cell, table of
back to top) — only the times, that this report does not publish by cell. It is declared the same, because the rule does not distinguish "no matter" from "not measured"".

**Warning about reused raster, MEASURED and not scored in the round 4:** the 28 `kf####__escaneado_d5*.png` regenerated in this session have the
**same size in bytes, exactly, than those of `MANIFIESTO.md` original**, but
**`sha256` different**. `magick compare -metric RMSE` (pitfall 5: non-SSIM) da
**0** between the file of this session and one regenerated in the act — are **identical pixels**. This is pitfall 22 (`SOURCE_DATE_EPOCH` does not make a PDF of ImageMagick available to the PNG: date metadata moves the `sha256` between executions in different days without moving a single pixel. **The "exact order" of the `MANIFIESTO.md` reproduces the pixels, not the byte** — that's all that matters to a motor
OCR. Detail and new hashes in
`bench/salidas-k-oem-acantilados/MANIFIESTO.md` §Round 5.

### 2.2 The `k` for minimum repentance, the 4 settings

Same method as `bench/k-oem-acantilados.md`: by document, `k*` is the lowest CER factor; the repentance of a candidate `k` in a document is `CER(k) − CER(k*)`; the candidate's repentance is the **maximum** on the 4 documents; `k` published minimizes that maximum.

| Configuration | `k` for minimum repentance | Repentance of the Max. | `k` optimal per document (d5a·d5c·d5·d5b) |
|---|---:|---:|---|
| Docling defect | **1,125**¹ | 8,4 pt | 0,875 · 1,00 · 0,875 · 1,125 |
| Docling + R6 | **1,60** | 8,8 pt | 1,125 · 1,40 · 1,60 · 1,60 |
| RapidOCR v6 small defect | **1,25** | 1,2 pt | 1,00 · 1,00 · 1,00 · 1,25 |
| RapidOCR v5 mobile defect | **1,00** | 4,0 pt | 1,00 · 1,00 · 1,60 · 1,00 |

¹ **Get on 8,4 pt** between `k` = 1,125 / 1,25 / 1,40 / 1,60 (identical repentance up to the tenth in the four): the plateau of repentance is flat in all that section for Docling defect — there is no single minimum, there is a region. The lower end of the plateau is published (1,125) by convention with the rest of the table (the smallest candidate among the empathed), without that it means that it is "improved" 1,60 inside the tie.

**Thirteenth 9 full, joint table (5 of `bench/k-oem-acantilados.md` + 4 from here):**

| Configuration | `k` | Repentance of the Max. |
|---|---:|---:|
| RapidOCR v6 + R6 | 1,00 | 4,8 pt |
| PaddleOCR v6 medium | 1,00 | 0,3 pt |
| EasyOCR | 1,60¹ | 0,2 pt |
| Tesseract `psm 3` | 1,40 | 0,7 pt |
| Tesseract `psm 11` | 1,60¹ | 0,2 pt |
| **Docling defect** | **1,125**² | **8,4 pt** |
| **Docling + R6** | **1,60** | **8,8 pt** |
| **RapidOCR v6 small defect** | **1,25** | **1,2 pt** |
| **RapidOCR v5 mobile defect** | **1,00** | **4,0 pt** |

1 On the edge of the grid, just as it already declared `k-oem-acantilados.md`.
2 On the edge of a flat plateau, see note 1 of the previous table.

### 2.3 What this table says is that the cluster 5 I couldn't say

**The two biggest regrets of the whole cluster are the two Doclings, and they're not close to the others: 8,4 and 8,8 points compared with a maximum of 4,8 in the other seven.** It's not the same kind of "great repentance" that was already in RapidOCR v6+R6 (4,8 pt, slashed to the comb B16): look at the CER table by document (`bench/salidas-k-oem-acantilados/json/b23resto_*.json`) shows that the mechanism is another. `escaneado_d5b` (the smallest document,
60 dpi natives) is a source of systematic repentance for Docling:
**33,1 % a factor 0,75** in the default Docling and **CER between 19,3 and 36,7 %** in Docling+R6 along ALL the grid — never lowers 19 points, not even in their own optimal (19,3 % a factor 1,60). The other three cluster engines (RapidOCR v6 defect, RapidOCR v5 defect, and the ones already published) reach CER of one digit in `d5b` at least one factor. **Docling degrades worse than the rest specifically in the small document**, and that
—not an isolated comb-like peak—is what pushes your maximum repentance over the rest of the cluster.

**RapidOCR standalone reproduces the comb also SIN R6:** `RapidOCR v6 small defecto` da, about `escaneado_d5`, the sequence 10,60 / 21,30 / 0,50 / 1,50 / 1,70 / 9,90 / 1,30 along the 7 factors — not monotonous, with a minimum isolated in the center of the grid flanked by values 10-20× worse at a distance. It’s the SAME form that `bench/k-oem-acantilados.md` §B23 already characterized for RapidOCR v6+R6, and the corollary of that report
holds: **the comb is from the RapidOCR detector (with or without R6, with or without docling on top), not correction R6 specific.**

**About comparison with `k-por-motor.md` (corpus `d4`, one document):** that report fixed `k=1,80` (repentance 1,17) for "Docling+RapidOCR torch (defect)" and `k=0,875` for "Docling+RapidOCR torch + R6" (after correction `ppp-y-normalizacion.md` §2.8). About the family
`d5` here: Docling default lands on a plateau **includes** 1,60 (the historical value) but the formal minimum is published 1,125; Docling+R6 landing **1,60**, far from 0,875 historical. **No declaration `k` new "vigent" from this**: the very cluster of 9 does not reconcile the
`k` of a document (`d4`) with the minimum repentance on four (`d5`) for no engine without repeating the work of
`k-por-motor.md` §4 (minimum repentance **both** at the same time) — that was not in charge of this round and remains in the **PENDING**, as it was for Tesseract in `k-oem-acantilados.md`.

**And an asymmetry that is new: for RapidOCR standalone and Docling the `k` optimal does not match between "defect" and "+R6" in 3 of 4 documents** (Docling:
d5a 0,875 vs 1,125; d5c 1,00 vs 1,40; d5 0,875 vs 1,60; only d5b matches 1,125 vs 1,60 — none match, in fact R6 not only changes the CER: changes where the optimal is, document by document `k` fixed without declaring whether he is R6 is not transferable between the two variants of the same engine, not even within the same corpus.

### 2.4 Manifesto

The 28 reused PNG rasters were deleted again after finishing (not versioned). `bench/salidas-k-oem-acantilados/MANIFIESTO.md` §"Round 5" bring name, size, `sha256` (of this session — see warning §2.1) and the exact order.

### 2.5 What's left of the cluster 9, without change from the round 4

- The grid of factors above 1,60 for EasyOCR and Tesseract `psm 11` (both on the edge of the measuring grid).
- Separate the effect of pHYs of the effect of the corpus on the `k` of Tesseract.
- To reconcile the `k` of minimum repentance between the corpus `d4` (`k-por-motor.md`) and `d5` (here and in `k-oem-acantilados.md`) for any engine — **new**, and more urgent for Docling than for others, for the magnitude of the disagreement (§2.3).
- Sound boxes of the RapidOCR station/defect comb cells, just like `cajas-rapidocr.md` he's done for `d5c`/`d5a` — **new, same mechanism as B16, one more engine**.

---

## 3. Acceptance — integral suite of the tree

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q -rs
434 passed, 3 skipped, 2 warnings, 116 subtests passed in 169.46s (0:02:49)
```

**0 failed.** The four statements that call for pitfalls 94/101 (a count without them is not the same guarantee):

- **Interpreter:** Python 3.11.9, `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`,
  `sys.platform == "win32"`. It's the same interpreter that you set `ubuntu-latest` in the IC matrix for `test_sondeo` (pitfall 105) — 3.11, no 3.13/3.14 — so the code print doesn't expire for this reason.
- **Environment:** Docker Desktop **up**, with the three containers of the project in progress (`filex-convertx`, `filex-snapotter`,
  `filex-snapotter-pg`, more `edicius-hq-api` of another meeting) — `docker version` returns, `docker ps` healthy lists "0 failed" **yes** includes the milestone 5 and the actual cancellation of container (pitfall 94: a "0 failed" without Docker is not the same guarantee).
- **What remained out and why — the 3 `skipped`, no new nor touched by this commission:**
  - `test_cerrojo.py:479` — needs two different volumes by hand (not on this machine).
  - `test_hito6.py:173` — missing the raster `bench/salidas-hito6/preparar_h6.py` (was not generated at this session; outside the scope of N29/B23).
  - `test_hito6.py:630` — requests `FILEX_PRUEBAS_SIDECAR=1` explicit (not activated: it is not part of the commission of this round).
- **Machine state:** GPU shared — `nvidia-smi` showed 86 % on-time use just before running the suite (it went down to the usual levels during the run; no GPU test failed or gave containment). Active remote desktop session (structural, does not close — CLAUDE.md §1). No GPU lock taken by anyone when they start (`%TEMP%/filex-gpu.lock` absent). The barrido of B23 ((remains) already
  finished and released the lock before running the suite — there is no overlap between "measure" and "verify" (pitfall 84).

**Regression-cero confirmed by the own integral suite**, not just for the 39/39 of `test_gpu_lock.py`+`test_hito2.py` in isolation (§1.4): the 434 pass together, including worker2 modules (`test_a7_ciego`,
`test_cancelacion`, `test_hito5`, `test_hito7`, `test_sondeo`, etc.) that were not touched on this commission.

---

## 4. What's up and what's not

**Touch (carril of its own):**
- `filex/gpu.py` — `_vivo()` dispatch by platform; `_vivo_win32` (old code, no change) + `_vivo_posix` (new).
- `bench/salidas-k-oem-acantilados/` — 2 new scripts (`b23_resto_rapidocr.py`, `b23_resto_docling.py`), 1 new driver (`conductor_b23_resto.sh`), `MANIFIESTO.md` expanded, `json/` and `texto/` with the 112 new cells.

**Touched outside the strict lane, with justification:**
- `pruebas/test_gpu_lock.py` — 2 new test classes (mechanism) + withdrawal 1 `skipUnless` that no longer applies.
- `pruebas/test_hito2.py` — withdrawal 1 `skipUnless` that no longer applies (mism motive, same mechanism). No other line of this file was touched.
  `pruebas/` is not on the list of exclusive modules of any lane, and the same `skipUnless` explicitly stated that *"the arrangement is of worker1, not of this test"* — leave him alive after he's fixed `_vivo()` I would have repeated the pitfall 94 (a "green" suite that does not exercise the real way).

**Not touched (worker rail2):** `filex/verificador.py`, `filex/motores.py`,
`filex/api.py`, `filex/nucleo.py`. `bench/lib/harness.sh` it's mine for casting, but it's mine for delivery **it didn't touch**: your platform problem (`_gpu_dueno_vivo`, pitfall 90) it's a different primitive (`/proc/$$/winpid` + `tasklist` from shell, no
`os.kill` from Python) and the order requested to fix `filex/gpu.py`, not shell harness — remains **PENDING**, like the pitfall was already left 90.

---

## 5. Delivery

Committed in `edicius2002/filex-gpu`. **No push or PR opened** — I don't have credentials `gh auth` verified in this *worktree* (I didn't try, the flow of the round 4 onwards is that the teacher pushes and opens the PR).
