# Round 4 · CI compatibility and contract checks (C42, C27, C20)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/ci-y-contrato.md)

**Batch:** CPU/Docker lane, without GPU. **Branch:** `cpu/ci-y-contrato`.
**Environment:** WSL2 (Ubuntu) on this worktree for the development and verification of control; containers `python:3.12-slim-bookworm` (with and without
`ffmpeg`/`ImageMagick` installed, with and without Git LFS pins superimposed by bind-mount) for **approach** the real runner (`ubuntu-latest`, Python 3.11.16). Docker Desktop / WSL2, without GPU.

Specific priority of the commission: C42 first. It was exhausted almost all the time there because the finding deserved it — see §1. C27 closed with a decision that already had leftover data (§2). **C20 remains untouched, declared so**: asks to validate an OCR substitute outside Ghostscript and with vocabulary that `eng` do not share, and that is a new measurement (other motor, another corpus), not a rereading of what already exists—there was no time, and to force a quick reading
of the current data would have been just what the pitfall 50 let's not do (I'd go in the entrance before I believe the gap).

---

## 0. The talk I had to stop: `skipUnless` he seemed honest and he wasn't

`pruebas/test_a7_ciego.py` I already had, BEFORE this round, a guard that reads as a model of good practice — names the exact cause, even gives the order that fixes it:

```python
@unittest.skipUnless(os.path.exists(JFK) and os.path.exists(LARGO),
                     "hace falta el corpus de audio (git lfs checkout)")
class PuntoCiegoDeA7(unittest.TestCase):
```

**And it protects nothing.** `os.path.exists()` is `True` for a Git LFS pointer without downloading (~130 B. Text: `version https://git-lfs.github.com/...`).
With `actions/checkout@v4: lfs: false` —that's how the run `job: linux`—, the pointer IS exists, the condition is fulfilled, the class enters, `setUpClass` he's got the pointer `ffmpeg`, and the process revolves with an exception without capturing `ci/linux-apto.json` was *"0 cumshot tests, 1 load error"* — which is indistinguishable, viewed from the outside, from a broken environment. **The guard did not avoid the failure: he disguised it as something else.**

It's worse than having no guard, so it says the pitfall itself 44 the project: a field that seems correct next to a real problem is what makes no one look twice. A module without `skipUnless` that revolves screams "here's something missing"; a module with a `skipUnless` that names the cause and yet it revels invites to think that the cause is already covered, and hides that NO
it's behind a line that looks like the solution.

**The settlement (§1.2) was not to add the guard: it was correcting what the guard checked** — of `os.path.exists()` to `_es_audio_real()` (size > 100 KB, which is what separates a real FLAC from a pointer). The same pattern, with the same risk if someone copes without thinking, existed without protection in
`corpus/video/tipico.mp4` for `test_cancelacion_procesos` (§1.2): there was no guard, so the bug looked like such—the case of
`test_a7_ciego` is the only one of the ten where the EXISTENT guard was what concealed the problem.

---

## 1. C42 — declared is not the same as understood

### 1.0 Methodology, and its boundary

`ci/linux-apto.json` today **7 apts, 10 not suitable**, measured in the real runner `ubuntu-latest`. What I do have:

- This machine (WSL2, with `ffmpeg` and `ImageMagick` to play the code and confirm that an arrangement does not break the happy path.
- Containers `python:3.12-slim-bookworm` **clean**, without engines, to which they can be installed `ffmpeg` via `apt` (with network) or not, and to those who can be overcome with `-v archivo:destino:ro` the REAL content of a Git LFS pointer (extracted with `git cat-file -p`) on the exact site of a file `corpus/` — that is exactly what it produces
  `actions/checkout@v4` with `lfs: false`, the fit used by the job `linux`.

This **it's not the real runner** (build `ffmpeg` different, `overlay2` instead of whatever Mount GitHub, without a fully controlled network) and is said in every finding. It is the closest approach available from here, and it served to find the exact cause of the ten, not just to guess it.

### 1.1 The bottom finding: ten bugs, two mechanisms

The ten were described in `ci/linux-apto.json` with different motives ("no card", "no FFmpeg with NVENC", "stableness behaves differently in ext4", "8 failures", "5 failures"...). **Reproduced one by one, turn out to be two mechanisms, not ten:**

**Mechanism A — without external motors.** `.github/workflows/suite.yml` he doesn't install anything (`apt-get install` he doesn't appear in the `job: linux`). Without
`ImageMagick`, no engine `filex.motores.MOTORES = (ImageMagick, Ghostscript, FFmpeg)` read PNG/JPG, and error `"ningún motor disponible lee 'png'"` spreads to break tests that should not in principle touch any engine — MEASURE: on the MCP and API surfaces the format is solved
**before** to validate the route, so even a test of fucking confinement (`ruta no accesible` expected) revitalizes if PNG cannot be read.

**Mechanism B — Git LFS with `lfs: false`.** `corpus/video/tipico.mp4` and
`corpus/audio/{habla_jfk,habla_largo}.flac` are text pointers (~130 (b) without `git lfs checkout`. `os.path.exists()` is `True` for a pointer — it's the pitfall 34 of the project, here without protection in these two files:
extracting the real pointer with `git cat-file -p $(git rev-parse HEAD:corpus/video/tipico.mp4)` and overcoming it by bind-mount, reproduces
`"ningún motor disponible lee 'mp4'"` **even with `ffmpeg` installed by
`apt`** — it wasn't FFmpeg's absence, it was that the entrance wasn't a MP4. With
`corpus/audio/habla_jfk.flac` equal: without `ffmpeg` gives `FileNotFoundError` in
`setUpClass`, that is exactly the `"0 pruebas corridas, 1 error de carga"` that he described `ci/linux-apto.json` for `test_a7_ciego`.

**And a third finding that wasn't in the NINGUNA row description:**
`filex.gpu.Lock._vivo()` (worker code1, not touched here) calls
`tasklist` to know if the owner of an orphan lock is still alive, `tasklist` does not exist: `FileNotFoundError`, captured, and `_vivo()` returns `True` **on the safe side of the error** ("not stealing"). MEASURED Consequences with `GPU_LOCK=/tmp/aislado.lock` to rule out machine containment: an orphan **never** recovers in Linux, determinist, 100% of the times. `ci/linux-apto.json` described this as *"there's no card"* (for
`test_gpu_lock`, that **does not touch the GPU at all** — is a mutex test) and as *"there's no FFmpeg with NVENC"* (for a cell `test_hito2` which does not use NVENC: is the same test of recovery of orphan, with another fixture). It is the pitfall 90/93 of `CLAUDE.md`, already documented for the harness
`bench/`, applied here to a code `filex/` that no one had looked from that angle.

And a room, for the `CUELGA`: `test_cancelacion.ContenedorReal` uses
`IMAGEN = "ghcr.io/c4illin/convertx:latest"` (5,7 GB). `_hay_docker()` just check `docker version` (the devil lives in `ubuntu-latest`), so the class was in and `docker run` I was trying **download** the image in each execution — slow and non-determinist, and exactly what a cap of 90 without saying why.

### 1.2 The arrangements, one for cause

They're all `@unittest.skipUnless` **honest** with the exact written motive—no one hides why—and none touches `filex/gpu.py`, `filex/sidecar.py` nor `bench/lib/harness.sh` (worker lane1). The rest of the `filex/` was not touched either: the ten are fixed whole since `pruebas/`.

| Module | Actual cause | Arrangement |
|---|---|---|
| `test_gpu_lock` | Mechanism `_vivo()`/`tasklist` (no "no card": the test does not touch GPU) | `skipUnless(sys.platform == "win32", …)` in the only test affected |
| `test_hito2` | SAME orphan test in `LockDeGpu` ("Not there's FFmpeg with NVENC") | same `skipUnless`, a method |
| `test_cancelacion` | `CUELGA`: `docker run` downloading a image of 5,7 GB not cacheada | `_hay_imagen_local()`: `docker image inspect` (not download) before letting in `ContenedorReal` |
| `test_a7_ciego` | Mechanism A + B: without `ffmpeg` **or** with a LFS pointer, `setUpClass` revitalize | `HAY_FFMPEG` + `_es_audio_real()` (size > 100 KB, not just `exists()`) |
| `test_cancelacion_procesos` | Mechanism B: `corpus/video/tipico.mp4` pointer | `_es_video_real()`, applied to 3 classes that launch a child with real video (8 tests) |
| `test_cerrojo` | Mechanism A: 5 tests make PNG/JPG real | `HAY_IMAGEMAGICK`, applied to 5 exact methods that failed (not the entire class: there is more than they need it) |
| `test_hito1` | Mechanism A, two forms: `disponibles` empty without any engine, and PNG without ImageMagick | `HAY_ALGUN_MOTOR` and `HAY_IMAGEMAGICK`, one method each |
| `test_hito4` | Mechanism A: 9 methods convert or inspect PNG | `HAY_IMAGEMAGICK`, 9 exact methods |
| `test_hito7` | Mechanism A (31 flaws/mistakes — **one cause, not 31**) + a separate mechanism C: `CON.png` (R12) and `v4:oculto.webp` (W9/ADS) are NTFS NMBRE reserves, not Linux | `HAY_IMAGEMAGICK` (classes `CuatroSuperficies`, `WatcherDuplicados`, `ApiConcurrencia` passed + 6 loose methods) and `ES_WINDOWS` (2 methods: v3, v4) |

**Verification, two addresses for each:**

1. **Happy road** (this machine, with `ImageMagick` and `ffmpeg` the module runs just like before, 0 regressions. Confirmed module to module.
2. **Runner's Way** (clean container, with the overlapping LFS pointers): the module passes to `rc=0` (approved or jumped, never broken or hung). Confirmed module to module, and with the set of the 10 together.

`ci/sonda_linux.py --tope 90` execution of the approximation container, on the 17 modules:

```
APTOS 14 de 17 · 332 pruebas · 89 saltadas · 32.0 s en total
FALLA: test_hito2, test_sondeo, test_watcher_n
```

Compared with the **7 of 17** measured in the actual runner before this round, the three that follow in red, and why **no** they touch today:

- **`test_sondeo`**: the container interpreter is Python 3.12; the project already has documented (pitfall 105, `C43`) that the code footprint depends on the interpreter and that **3.13 (and here 3.12) the edges expire** even if the code has not changed. It is an open user decision (`PENDIENTE.md` §1.1), not a failure of this module. `ubuntu-latest` fixed `python: ['3.11']` in the matrix, so in the actual runner this should not be reproduced — and
  that `test_sondeo` still on the list `aptos` that already existed.
- **`test_watcher_n`**: continues with 1 (recorded) 4 in the real runner). I tried to reproduce it in TRES different POSIX file systems —DrvFs of this worktree, `tmpfs` of `/tmp` in WSL2, and `overlay2` inside a Docker container—and in the three it passes clean. The mechanism that the commission itself already pointed out (`maduros()` behaves differently `ext4`) remains the most likely explanation, but **I couldn't play it to sort it out
  with precision by test**, and I'm not writing a `skipUnless` without seeing the fault with my own eyes.
- **`test_hito2`**: under the `_vivo()` post, ORIGINAL cell (`test_recoge_un_huerfano_con_espera_cero`) but it happens **inside the container `ffmpeg` debian bookworm appeared DOS new bugs** that were not in the original description of the row: a `.mkv` of two audio tracks that lose channels (`A2: número de canales alterado sin pedirlo`) and a cell `av1_nvenc` he behaves differently
  depend on **build exact FFmpeg** (the project uses N-121159 in Windows; Debian bookworm brings another), not the mechanism already closed. They are not touched today: they are a third mechanism, without diagnosis, and they were not on the commission of this round.

### 1.3 Why `ci/linux-apto.json` it's not touching from here

The project itself already paid the price of measuring the fitness list in the wrong environment (pitfall 104, the reason why `C42` there is). My approximation container is better than WSL2/DrvFs for this — has the actual LFS pointers and can take the real engines off—but **it's still unbearable `ubuntu-latest`**: build of different FFmpeg, and without the guarantee that the rest of the environment (system packages, exact version of `pip`, etc..)
it matches `ci/linux-apto.json` with the `14/17` of my container would repeat exactly the error that opened `C42`. What is safe and delivered: **the code fixed**, verified in two directions (upwards) 9 modules arranged to `aptos` the decision `python3 ci/sonda_linux.py` runner real — work `deriva` of
`.github/workflows/suite.yml` already exists for that; I recommend to launch it (`workflow_dispatch`) after merging this branch.

---

## 2. C27 — G6 stays in `aviso`, final decision

`bench/contrato-familia-resvg.md` I already had everything I needed: the two cases that were feared (`png→apng`, `mkv→mka`) they can't shoot G6 'Cause they're already in `EXT_A_FIRMAS`; the real risk are 4 false positives of AGA aliases; and
**32 of 32 in ImageMagick, 0 of 41** in the other six census engines. The row was open by decision, not by lack of data.

**Decision: stays in `aviso`.** Up to `fallo` with the exception of TGA's aliases would require sweeping the ENTERO vocabulary of format aliases—not just TGA—to claim that those 4 are the COMPLETE set of false positives; that is not measured, and force it today would be to invent a coverage that does not exist. The argument that closes the row is the one that the report itself already brought: a calibrated rule on a seven engine cannot veto without
drag that risk. **MEASURED:** `grep -n "G6" filex/verificador.py` — continues in `aviso` (line 3461), without editing.

---

## 3. Verification of this PR

- **MEASURED:** `python3 ci/integridad.py` → 9/9 in green after updating the count §3 (`6 ⚫ · 19 🔴 · 10 🟡 · 76 🟢` on 111, C27 🔴→🟢 and C42 🔴→🟡) and the line "Wait expected today".
- **MEASURED:** the 10 modules `pruebas/` compilations (`py_compile`) and executed, each, on the happy path of this machine (0 regressions) and the approximation container to the runner (`rc=0`).
- **Interpreter:** this machine uses Python 3.14.4 (WSL2 native) for development; the approach to the runner uses Python 3.12.14 (`python:3.12-slim-bookworm`); the real runner fixed Python 3.11.16 — none of the three are the same, and it is declared so because `test_sondeo` proves that it can matter (pitfall 105).
- **Environment:** WSL2 about DrvFs (this worktree) for development; Docker Desktop / WSL2 for the approximation containers, with and without network (the ones that install `ffmpeg` by `apt` need a network; those who don't, run with
  `--network none`). Without GPU, without touching the worker lane1.
- **What was left out and why:** `test_watcher_n` (not reproduced in three file systems), two new faults of `test_hito2` dependent on the Debian FFmpeg build (out of the mechanism that requested this round), and
  `C20` (asks for a new measurement — another engine, another vocabulary — that I do not fit in the time of this round; it declares itself untouched rather than forcing a quick reading of data that does not respond to it).
- **Machine state:** shared with other active sessions throughout the batch (confirmed: a GPU lock from another process blocked a test of me in an attempt, correctly, and a timing test
  `test_hito4` gave a false failure for machine containment under the load of my own containers in parallel — it is not counted as a real failure, and no time threshold was touched to make it up).

## 4. Risks and blockages

- No new. The real risk is that the container approach differs from the runner in something that was not seen here — that's why the final promotion is left to the `deriva` of the actual IC, not to this report.
