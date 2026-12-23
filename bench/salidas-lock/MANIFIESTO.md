# MANIFIESTO — `bench/salidas-lock/`

Report: **`bench/lock-de-maquina.md`** (agent L1, task C26, 23/08/2026).

**All text files** (`.sh` and `.log`); there are no binarys. `bench/lock-de-maquina.md` §10 already brought this same table of files — this manifest repeats it in the format required CLAUDE.md §6/CONTRIBUTING.md §6 and add `sha256`.

**Reproductibility — declared, non-mechanical:** the five tests depend on **Git Bash on Windows** (`$$` as PID of msys, `/proc/$$/winpid`, `tasklist`, `taskkill /F`, `/tmp` =
`%TEMP%` — all of this specific to that combination of interpreter and SO, already documented in
`CLAUDE.md` §2 and in the pitfalls 41/77/93/94). **They're not reproducible from this WSL2**: the report that originated them (`bench/lock-entre-interpretes.md`) measures that WSL does not share the notion of "Live Windows PID" that these tests need (pitfall 90). Repeating them requires a session `Git Bash` real on the Windows machine of the project.

## Files

| File | sha256 | bytes | Reproduction command |
|---|---|---:|---|
| `harness_viejo.sh` | `23713368667ef884db3b0111e7abef515c96ae3fe83de888703839b0aab70e6a` | 3035 | Verbatim copy `bench/lib/harness.sh` **prior to C26** — verified byte a byte: matched `git show f0a0858:bench/lib/harness.sh` (commit prior to the lock rewrite). It is not regenerated with a command: it recovers with `git show f0a0858:bench/lib/harness.sh > bench/salidas-lock/harness_viejo.sh` |
| `prueba_huerfano_viejo.sh` | `8838d46f7d4daed14596de53ab3f376e8a2e8b06b3ec2754390248bb51a30ce1` | 1580 | `bash bench/salidas-lock/prueba_huerfano_viejo.sh` (Git Bash, Windows) |
| `prueba_huerfano_viejo.log` | `a7634fd159b73a8e9c7b29dc4167eb26c9a4400a09d5d8c8010eefc2301beac8` | 645 | output of the previous command |
| `prueba_harness_nuevo.sh` | `d875aa8d6ddfff59f82c97f508c89655ed5e9e551528cbaa14029e20a1233320` | 5332 | `bash bench/salidas-lock/prueba_harness_nuevo.sh` (Git Bash, Windows; P0–P10 of §4) |
| `prueba_harness_nuevo.log` | `8e56fe6919578677bce48659dc33cb3f8613117f3b36ada0d6934b742d3a89d8` | 10870 | output of the previous command |
| `prueba_legado.sh` | `c0411a0a40d0bec404974116c09f49f7d0fcbd282c9aa10c5c5a4b8dd337898b` | 1350 | `bash bench/salidas-lock/prueba_legado.sh` (Git Bash, Windows; P11–P12 of §4) |
| `prueba_legado.log` | `35b37573cc155782c586f77c9b737c4b0a5b0b92cf8a9fdf4aea89c5328ffc4e` | 699 | output of the previous command |
| `compat-run_a_png.log` | `c5c35dca5a8ca05d1b4a5549eb8591244ec33e8d28ad8913aabc15c8b8717abb` | 1768 | `GPU_LIBRE_MIN_MIB=20000 bash bench/salidas-k-motor/run_a_png.sh` (Git Bash, Windows; §4.1 — a real script and unchanged, to test backward compatibility of the new harness) |
| `vram-linea-base.log` | `fdde65cec0496dff16ffbc4e934f5fd103d1ad17444022e881c9334f6fec9d73` | 1530 | 90 samples to 1 of `nvidia-smi --query-gpu=memory.used,memory.used --format=csv,noheader,nounits` (§2.2), released in a shell loop of the own `bench/lib/harness.sh` during 90 s; depends on the status of that session (Chrome, Discord, Wallpaper Engine, etc. — see §2.2 of the report) and therefore **is not reproducible to byte**, only to the order of magnitude declared |
| `censo-ajeno.log` | `f4fc150bc8b0aed9c3baad2d5fdaed136dfb4691685dc5b5d880c5b33b32e25d` | 1487 | output `gpu_censo_ajeno` (`bench/lib/harness.sh`), which calls `bench/lib/censo_gpu.ps1` via `powershell.exe` (Git Bash, Windows); **not byte-for-byte reproducible**: cense the machine's living processes at that moment (project names, PIDs) |

## What is declared PENDING / not executable on this work machine

- The previous ten outputs **can not regenerate from this worktree WSL2**: all depend on Git Bash + `tasklist`/`taskkill`/`powershell.exe` Windows. This agent (worker2, WSL2) he could only **verify** existing files (hashes, sizes, comparison of `harness_viejo.sh` against the git record), not to execute them again.
- `vram-linea-base.log` and `censo-ajeno.log` they're, by nature, **not byte-for-byte reproducible** even if they relaunch in Git Bash: they depend on the temporary state of the desk and what processes he had lived at that moment **procedure**, not the exact number — just like `bench/lock-de-maquina.md` §2.2 warn.
- The file `ESTADO-antes-sed.bak` that the report itself (`bench/lock-de-maquina.md` §10) listed as part of the outputs **there's no tree today** — probably cleaned in a later repository hygiene pass. It is not recreated here: it is not a file that this agent has generated or has a way to rebuild without the `ESTADO-Y-REPARTO.md` before the past `sed` referred.
