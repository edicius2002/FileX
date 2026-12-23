# MANIFIESTO — `bench/salidas-lock-interpretes/`

Report: **`bench/lock-entre-interpretes.md`** (commission of the crossing WSL2 ↔ Git Bash over the GPU lock, pitfalls 90/91 of `CLAUDE.md`).

**All text files** (`.sh` and `.py` of harness, and a `.log` output); no binary.

**Reproductibility — partial, and with the saving that the report itself declares.** The probe is exactly meant to run **from this environment** (WSL2) and cross to Git Bash by route resolute (pitfall 77: `bash` dry from WSL is not the Git Bash, so unlike `bench/salidas-lock/` **yes, he could try to run it again** in this worktree.

## Files

| File | sha256 | bytes | Reproduction command |
|---|---|---:|---|
| `sonda_lock.sh` | `8c30a66a51310998276fcec3d9fc8ba94ee1d7ca314aff04b004f5c1cae0d6ae` | 3213 | It does not run alone: it invokes `cruzar.sh` (mode `retener`/`evaluar`) both in WSL and via `GITBASH -c`, in Git Bash |
| `cruzar.sh` | `5ed824b7a1259ae8eb6fe0bc5dcc2278c0e986d6402cf26c5bac122a497b50fc` | 3748 | `cd bench/salidas-lock-interpretes && bash ./cruzar.sh` (launched from WSL2; invocation `/mnt/c/Program Files/Git/bin/bash.exe` by route resolved for half of Git Bash) |
| `cruce_interpretes.log` | `f351d4162af95c512df3ddff739379d4aa346e55f55998ad4787eb5dc7d562ff` | 1616 | output from the previous order — the 4 cells (A: positive control Git Bash→Git Bash, B/C: Mixed cast, D: WSL→WSL) |
| `sonda_pid_candado.py` | `71366c036df28d03ea504351d226087a175763fef40e0adaa3586ec87d6b1461` | 2823 | `.venv-mcp-filex/Scripts/python.exe bench/salidas-lock-interpretes/sonda_pid_candado.py` (order that brings the file's own docstring; it is the arnés quoted in `CLAUDE.md` pitfall 93, "6 of 6 venvs") |

## Verification on this machine (WSL2, worker2, 01/09/2026) — REPRODUCIDO

It's relaunched `bash ./cruzar.sh` from this worktree, without touching the scripts. Git Bash exists on the route that the script expects (`/mnt/c/Program Files/Git/bin/bash.exe`) and the cumshot ended without timeouts, reproducing **exactly the same pattern of verdicts** that the `cruce_interpretes.log` already versioned:

| Cell | Hold it | Evaluate | Veredicto (log versioned)) | Verdict (this cumshot)) |
|---|---|---|---|---|
| A (positive control) | Git Bash | Git Bash | `DUENO_VIVO (rc=0)` | `DUENO_VIVO (rc=0)` |
| B | Git Bash | WSL2 | `HUERFANO (rc=1)` | `HUERFANO (rc=1)` |
| C | WSL2 | Git Bash | `HUERFANO (rc=1)` | `HUERFANO (rc=1)` |
| D | WSL2 | WSL2 | `HUERFANO (rc=1)` | `HUERFANO (rc=1)` |

Numerical details (PIDs), `winpid`, milliseconds until the lock appears) differ between runs, as it is to expect from a probe that launches real processes — the own
`cruce_interpretes.log` it's not reproducible to the byte for that, but **the verdict of each cell is**, and it is the evidence that sustains the report's finding (pitfall 90: WSL is not even excluded with itself, cell D).

## Nothing declared PENDING for lack of resources

Unlike `bench/salidas-lock/`, the three scripts in this directory (`sonda_lock.sh`,
`cruzar.sh`, `sonda_pid_candado.py`) are designed to run from WSL2 — is the premise of the report — so there is no operating system barrier here to declare as a blockage; only the Git Bash's timely availability of the physical machine, which has not been checked again in this past because it is not the goal of the commission.
