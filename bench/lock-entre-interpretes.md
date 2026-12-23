# GPU lock interoperability across interpreters

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/lock-entre-interpretes.md)

**Date:** 29 August 2026 · **Agent:** master · **Resource:** none (shell tube, no GPU)
**Outputs:** `bench/salidas-lock-interpretes/` — `sonda_lock.sh`, `cruzar.sh`, `cruce_interpretes.log`
**Reason:** decide where the measurement workers run when the working session is WSL2 and the historical was measured in Git Bash.

---

## 1. The question, and why wasn't it that I believed

The working session of this round is **WSL2** (`/mnt/d/Work/research/FileX`), while all the published was measured from the **Git Bash of Windows**. Before sharing work between two workers, it was necessary to know if it can be measured from WSL.

`bench/lib/harness.sh` states its own limit in a comment: *«`%TEMP%` it's FOR USER and it doesn't cross the VM WSL2»*. That limit, as it is written, describes a failure **benign**: two different lock files, each excluding within your world, without interference.

That's where the obvious arrangement comes from, and it's the one I proposed myself before I measure: **put the lock in a place that the two worlds see** — `GPU_LOCK_DIR=/mnt/c/Users/<usuario>/AppData/Local/Temp`, that **as written by WSL (MEASURED)**. The risk hypothesis accompanying that proposal was the **pitfall 41**: that the lock would behave differently on DrvFs, which is neither NTFS native nor ext4.

**That hypothesis was false, and the fact that it anticipated was true.** This is pitfall 58 again: to close the risk and to err the cause. The file system does not intervene —`noclobber` works—the thing that breaks is the criterion of **owner's life**, and the result is worse than a slow lock: **it's a lock that wipes the other one's**.

---

## 2. The mechanism

Lock's got what it takes to find out if your owner's still alive (`harness.sh`, lines 123-147):

```
etiqueta <TAB> pid_msys <TAB> winpid <TAB> imagen <TAB> epoch <TAB> raiz
```

Save **two** PID on purpose, because the project already measured that the `$$` by Git Bash is not the Windows PID (45 483 compared with 11 656). `_gpu_dueno_vivo()` check the `winpid` with `tasklist`, and the **image**, because in Windows the PIDs are reused.

That check exists for a good reason: **a `taskkill /F` does not execute the `trap`**, so without recovery from orphans, an abandoned lock would block the card forever.

From WSL the two pieces that feed it fail, and the two push the same verdict:

| Piece | In Git Bash | In WSL2 | Consequence |
|---|---|---|---|
| `cat /proc/$$/winpid` | returns the Windows PID | **does not exist** → `: "${winpid:=$$}"` | the field `winpid` save a **PID Linux** |
| `tasklist //FI …` | run | **`No such file or directory`** (I need to `tasklist.exe` and `/FI`) | the line goes empty → never match |

With the empty line, the `case` he doesn't find the `winpid`, `_gpu_dueno_vivo` returns 1, and `gpu_acquire` orphaned conclusion: **erase the lock outside and enter**.

**The recovery of orphans is the weapon.** If the lock simply did not look, there would be two parallel tandas: bad, symmetrical and detectable. What happens is that the intruder *eliminates* the other file, so the victim **it is unprotected for the rest of its batch and does not know**. And the intruder prints `[lock] HUERFANO detectado … lo libero`, which is exactly the line of the legitimate case.

Two other Git Bash dependencies, cosmetics because they are overwritten by environment: `GPU_PS` point to `/c/Windows/…` (in WSL is `/mnt/c/…`, so `gpu_censo_ajeno` falls `CENSO_NO_DISPONIBLE`) and `GPU_LOCK_LEGADO` to `D:/Work/…`, that doesn't solve.

---

## 3. The measure: four cells, with positive control

Sonda: `bench/salidas-lock-interpretes/cruzar.sh`. The owner throws in the background **stays alive** 25 s; only when the lock exists on disk is evaluated from the other interpreter; it is recorded if the owner was alive **before and after** the Git Bash is invoked by route resolved, never by name (**pitfall 77**).

| Cell | Hold the lock | He evaluates it | `winpid` | Verdict |
|---|---|---|---|---|
| **A** | Git Bash | Git Bash | 36 448 | **`DUENO_VIVO` (rc=0) — respect** ✅ |
| **B** | Git Bash | **WSL2** | 7 048 | **`HUERFANO` (rc=1) — BORRA and come in** ❌ |
| **C** | **WSL2** | Git Bash | 394 117 | **`HUERFANO` (rc=1) — BORRA and come in** ❌ |
| **D** | **WSL2** | **WSL2** | 394 135 | **`HUERFANO` (rc=1) — BORRA and come in** ❌ |

In the four, `dueño_vivo_ANTES=SI` and `dueño_vivo_DESPUES=SI`. **A is positive control**: the mechanism works, and what fails is the crossing.

### 3.1 D is the major finding, and it wasn't on the hypothesis

**WSL2 not excluded nor with itself.** No need to mix interpreters: **two workers both in WSL steal the lock mutually**, because `tasklist` it doesn't run there and *all* the owner seems dead. That rules out the third cast option — "the two workers in WSL with the redirected lock"— that was the only living alternative to Git Bash.

### 3.2 The bottom is not a patch of a line

A WSL process **does not have Windows PID at all**. Not that the harness reads it wrong: there is nothing to read. Checked: `tasklist.exe /FI "PID eq 251620"` returns *«there are no tasks running that match»*. The criterion “does the owner live?» **has no answer to cross the two machines**, so fixing it requires a different primitive, not a translation of routes.

---

## 4. Twice the pitfall 38 in the harness itself, and both of them fell positive control

It's worth it to leave it written, because the harness was **two versions** giving a result that seemed the good.

1. **First version:** a way `escribir` that wrote the lock and went out **four** cells gave `HUERFANO` — and rightly: the owner was dead *it seemed like it seemed like it seemed* confirm the hypothesis, only for the trivial reason.
2. **Second version:** the owner was already holding alive, but he was throwing himself with `pid="$(ret_git)"`. **Replacement of orders waits for the child to close `stdout`**, I mean, he died, so by the time the lock was evaluated, the owner was wearing 25 again four o'clock in the `HUERFANO`, and again with the right look.

The only thing that uncovered them was that **cell A had to go green and go red**. Without positive control, this report would have published three false cells with the correct conclusion — which is the worst possible result, because no one reviews it.

Corolario, which expands the pitfall 38: **register that the condition was given is not enough if the registration is also of the harness.** The first version didn't check anything; the second printed `esperé 0ms`, that was *truth* and it meant the opposite of what it looked like `kill -0` about the owner **before and after** of the evaluation, which is the only thing that does not depend on choreography.

---

## 5. What does survive: half of DETECTION

`nvidia-smi` responds from the two worlds (**MEASURED**: 3 149 / 12 288 MiB for `nvidia-smi.exe` and 3 110 by the `nvidia-smi` native of WSL). So `GPU_GUARD` **still working from WSL** and would abort below the 6 000 Free MiB.

But that leaves the window open right between **take the lock** and **reserve the VRAM**, when there is nothing to do with the card. It is the reverse way of what the project learned with the ASR intruder (`lock-de-maquina.md`): there the exclusion was not enough and saved the detection; here the exclusion is broken and there is only the detection, which **already documented as insufficient on your own**.

---

## 6. Consequences for the cast

**The two measuring workers go in Git Bash.** It's the only cell in the four where the lock excludes.

- **No** mixed casting (one on each site): cells B and C.
- **No** the two in WSL: cell D.
- WSL stays with what can only be done there: **C5**, the race of symlinks, whose harness exists in `bench/salidas-mcp-cabos-2/c5a_symlink_wsl.py`.

AND **fixing the harness for WSL is not a preliminary: it is C38**, that was already open *«GPU lock only exists in shell; 0 of 15 test harnesses `.py` they take it»*. This report adds a case that his statement did not cover — the crossing of interpreters — and reinforces where the solution goes: the mutex with its name on `Global\` of `filex/cerrojo.py`, that is already written, is **real machine**, costs **18,1 µs** and **does not depend on the owner having PID Windows** (`cerrojo-unico.md`).

---

## 7. What does NOT affect

Everything else in WSL interoperability→Windows works, and it's measured in this same tan:

| Need | Result |
|---|---|
| Venvs CUDA | `./.venv-ai/Scripts/python.exe` → `3.11.9 · torch 2.6.0+cu124 · cuda True` |
| Translation of routes | Automatic, **also from worktree**: released `.ccb/workspaces/worker1`, the `.exe` go `D:\Work\research\FileX\.ccb\workspaces\worker1` |
| Docker | `docker.exe` (the `docker` WSL does not exist: disabled integration). 5 containers up |
| `ffmpeg` · `magick` · `gs` | `.exe` interop |

**A WSL worker can invoke any Windows engine without friction routes.** The only thing that can't be taken by the GPU lock — and that's why the cast sends it to CPU or Git Bash's work.

---

## 8. Reproduce

```sh
cd bench/salidas-lock-interpretes
bash ./cruzar.sh          # desde WSL2; invoca el Git Bash por ruta resuelta
```

It doesn't touch the real lock (`/tmp/filex-gpu.lock`): work on `sonda-lock-interpretes.lock` in `%TEMP%` and it wipes it out when it's over, so it doesn't need the lock.

## 9. Open items opening

- **`C39`** — decide the substitute for the owner's living criterion for him to cross interpreters. The candidate measured is the mutex `Global\` of `filex/cerrojo.py`, but **taking it from shell adds a dependency** that the harness does not have today, and that is not measured. **PENDING.**
- If you ever measure from WSL to GPU, you need to `GPU_PS=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe` or the census of others leaves `CENSO_NO_DISPONIBLE`. **PENDING**, untested.
