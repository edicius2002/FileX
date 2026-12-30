# A2 · Isolated measurements

This protocol compares the new CLI, persistent Python, local HTTP and the release Rust probe with Python verification. It measures one verified PNG → WebP path with one worker. The [pilot](decision.md) used a shared interpreter for two modes and sampled memory. Keep the two datasets separate.

## Run

Use a fixed checkout on Windows with Python 3.11+, the materialized alpha PNG and ImageMagick on PATH. Build the [probe](../../crates/filex-probe) in release mode for Windows. Place the Linux release executable for the target architecture in `.filex-cache/linux-probe/filex-probe`. Docker needs a local image with Python 3, ImageMagick, a shell and cgroup v2 accounting. The full run used `filex-native:r5-imagen` by image ID. Only the selected checkout is mounted, read-only. Use a dedicated copy without unrelated files. Keep Docker running and allow substantial time for the full study.

```powershell
cargo build --locked --release -p filex-probe
python -X utf8 -m unittest discover -s pruebas -p "test_migracion*.py" -v
$image = docker image inspect filex-native:r5-imagen --format "{{.Id}}"
python -X utf8 -m bench.migracion.estudio --imagen $image --salida .filex-cache/check --sesiones 1 --repeticiones 1 --lotes 2
python -X utf8 -m bench.migracion.estudio --imagen $image --salida .filex-cache/study --sesiones 2 --repeticiones 30 --lotes 1 100 1000
```

From a second terminal, run `python -X utf8 -m bench.migracion.informe_estudio .filex-cache/study` to read the current results. Add `--seguir` to refresh `informe.md` once per minute until the coordinator releases its lock. The coordinator writes `summary.json` after each validated series. All local outputs stay outside Git.

Repeat the same command from the same checkout to resume after interruption. A lock prevents concurrent writers. The configuration pins the sizes, session count, image argument and SHA-256 hashes of the fixture, code and probes. Complete JSONL files are validated again. An interrupted series is preserved separately and repeated from its first warm-up. Avoid resuming under different host or engine conditions. Use a fresh output directory if the environment changes.

## What the numbers mean

Each of two sessions runs the three sizes on both platforms, one series at a time. For each size and platform, four persistent workers wait for commands. Only one runs a workload at a time. Each worker uses its own temporary input copies and verified control. Three warm-up rounds precede 30 measured rounds with rotating order. This yields 12 series, 1,440 measured records and 144 warm-up records. Only measured records count towards p50, nearest-rank p95, median CPU and stage shares.

- Every timed output must match the verified control byte for byte and the output count must match. File hashing runs outside the wall and CPU timers. The [coverage limits](decision.md#controls-and-limits) of aggregate batch responses and the hybrid probe still apply.
- On Windows, each worker joins its own Job Object. CPU includes user and kernel time of child processes. The peak is the job's committed memory. On Linux each mode runs as PID 1 in a dedicated offline container. CPU comes from `cpu.stat` and peak charged memory from `memory.peak`. Linux copies sources and the executable to tmpfs before starting Python to avoid variable Windows bind-mount overhead during launch.
- Peak memory covers setup after accounting starts, control creation, warm-ups and timed work through the last timed request. Linux includes tmpfs and charged cache. Compare modes only within the same platform. These peaks differ from sampled RSS and cannot isolate the incremental cost of an individual conversion.
- For persistent Python, the shares divide the sum of time inside `FileX.planificar`, `invocacion.ejecutar` and `contrato.verificar` by the sum of elapsed times. Nested calls count only once. Execution includes ImageMagick itself. Verification excludes the separate write census. The remainder includes locking, paths, staging, publication and cleanup.
- The report checks savings of at least 20% in the same measure (median time or peak memory) and at most a 5% p95 increase across both sessions and systems per size. Results remain provisional if other workloads overlap or runs are noisy. The probe omits production safeguards. Migration still requires equivalent coverage and a per-module end-to-end test. No PyO3 data crossing is measured by this probe.

## Completed study · 28–29 December 2026

The Windows host used an Intel Core i7-14650HX, Python 3.13.13 and ImageMagick 7.1.2-38. Linux used Python 3.13.14 and ImageMagick 7.1.2-36 in image `sha256:56925b6f1c3d882658f3797827e06a819be33946ef1373f76c4a232999682f68`. The frozen production checkout was `48bc30f` with the measurement code committed in `9a40e2a`. Other workloads overlapped parts of the study. Windows CLI p95 varied particularly widely between sessions. Treat small differences as provisional.

All 12 completed series passed the checks, covering 528,480 measured conversions plus warm-ups. Both platforms produced the same 2,496-byte 200 × 200 WebP with alpha, SHA-256 `e6678b82dd9cf4053eac7630b5ce7b421fbcab00c774af14e1c6e145ef5ffe6f`. See [the decision](decision.md) and [aggregated measurements](estudio.csv). The CSV uses milliseconds for p50, p95 and CPU, bytes for peak and batch output size, and percentages for stage shares. Generate it with `python -m bench.migracion.informe_estudio .filex-cache/study --csv new.csv`.

### Excluded attempt

During Windows session 2, batch size 1,000, HTTP iteration 15, both HTTP subjobs passed aggregate checks. The post-timing check could not open `00940.webp`. The worker exited and the coordinator then tried to decode an empty response. We archived all 75 earlier records in that attempt and repeated the entire series including warm-ups. The repeat passed. The missing file remains unexplained. The coordinator now reports the mode, batch size and iteration if a worker exits early. This diagnostic change was outside the frozen run.

### Linux memory check

For 1,000 images, Python's container peaked at 219.44 and 219.20 MiB. The hybrid peaked at 61.44 and 61.30 MiB. On POSIX the [lock implementation](../../filex/cerrojo.py) retains a file for each distinct destination to avoid races. Each round uses a fresh directory. The probe skips those locks.

A follow-up used two disposable containers on the same image with read-only code, tmpfs at `/tmp` and no network. Run `python3 -m bench.migracion.memoria_cerrojos` as PID 1 in the first and append `--reutilizar` in the second. Both converted four batches of 1,000 with the same Python code and checked every digest. One lock belongs to the control.

| Names | Lock files after four batches | Lock allocation | Peak charged memory |
| --- | ---: | ---: | ---: |
| Fresh | 4,001 | 16,388,096 bytes | 67,952,640 bytes |
| Reused | 1,001 | 4,100,096 bytes | 52,908,032 bytes |

This accounts for a material part of the growth in tmpfs. It cannot establish savings from the language. Compare with identical locking, path lifetimes and storage before drawing a memory conclusion. Preserve POSIX lock safety.
