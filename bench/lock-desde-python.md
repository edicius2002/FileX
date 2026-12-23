# GPU locking from Python (C38, C39)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/lock-desde-python.md)

**MEASURED, 31-08-2026, Git Bash except for WSL cross-section cells.** The API is
`filex.gpu.Lock`, based on `Candado("gpu")`: mutex `Global\\filex-gpu` with SDDL explicit more lock for metadata. The shell harness retains a Python retainer process; a Pythons call that would take and end would immediately release the mutex.

## Decision

**Use the mutex `Global\\` as a primitive exclusion and the range file as compatibility/metadata.** Pure mutex costs **11,3 µs** medium (n=99), compared with **490,3 µs** of the range lock: **×43,4 faster**. The composite API recovered a dead owner by `taskkill /F` in **11 037,1 µs**;
file alone, in **8 793,9 µs**. There's no PID on the mutex verdict.

Take it from `harness.sh` yes, it does **957 ms** medium (n=9, range 778–1 578 ms). The heated breakdown explains its nature: to boot Python and leave are **41,3 ms**; boot it and import/tomar/soltar mutex,
**82,0 ms**; boot it and import/execute `guardia()`, **128,1 ms**. The current route `gpu_acquire_mutex` **no `guardia()`**: the guard of VRAM of the harness after acquiring **DIRTY** by desk (picture GPU 19 %, structural) is acceptable for batch; **PENDING** if you intend to purchase by page or image.

## C38 — API Python

**MEASURED.** `filex/gpu.py` exposes `Lock(etiqueta)` as context manager and
`tomar(espera=...)`/`soltar()`. New test checks Python exclusion, release after `taskkill /F` context: `2/2 OK` with Python Windows 3.11.

The current census **25** `.py` with `nvidia-smi` and **1** with `gpu_acquire`.
This refutes the shell lock bast for Python consumers.

**Compatibility during migration (MEASURED by regressions H2):** the inherited file is not only metadata while arneses remain un migrated
`filex.gpu.Lock` take the file first `O_CREAT|O_EXCL` and then the mutex;
therefore an old harness blocks one migrated, and the migrate blocks both old and migrated. The living owner does not steal and an orphan recovers even with `espera=0`. Without this double take there would be "media exclusion».

## C39 — cross-section of interpreters

**MEASURED.** I sleep before and after (`kill -0` rc=0); the evaluator received timeout 3 s (`rc=124`), which here means he respected the mutex:

| owner | evaluator | result |
|---|---|---|
| Git Bash | Git Bash | blocks |
| Git Bash | WSL | blocks |
| WSL | Git Bash | blocks |
| WSL | WSL | blocks |

**Positive controls:** E (without owner, Git Bash) and F (without owner), WSL evaluator) give `rc_eval=0`. So the `rc_eval=124` A-D are not an interpreter who did not start: they are the timeout of a blocked shot.

The WSL cell needed to convert the script path with `wslpath -w`; without it Windows Python tried to open `D:\\mnt\\d\\…` and the retainer never published ready `/PID` (WSL), while Git Bash demands `//PID`.
The cross harness was also corrected: the first two versions were invalid (`dueño` not identifier Bash; `timeout` does not perform functions=127. The final repetition ended with `esta_libre(gpu)=True`.

## Open items and limits

- **PENDING:** measure the composite cost in a real OCR batch; this commission measures the isolated exclusion.
- **PENDING:** migrate the 25 arneses Python a `filex.gpu.Lock`; C38 delivers the API, not a concurrent mass migration.
- The guard continues to decide for total free VRAM, never by PID.
