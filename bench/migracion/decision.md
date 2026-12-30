# PNG → WebP migration decision · 29 December 2026

**Keep persistent Python for conversion and verification.** Keep the Rust desktop host and TypeScript UI. Defer porting the planner or engine launcher for speed. The hybrid probe failed to improve median time by 20% in any of the 12 series. The apparent Linux memory advantage includes the cost of safety checks missing from the probe.

The [full study](estudio.md) and [48 aggregate rows](estudio.csv) cover two sessions per platform. The table shows the hybrid change relative to persistent Python, in session order. Negative numbers indicate less time.

| Images | Windows p50 | Windows p95 | Linux p50 | Linux p95 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | +28.33% / +10.48% | +22.74% / +10.29% | −9.82% / −8.43% | −1.83% / −7.63% |
| 100 | +5.79% / +1.96% | +1.54% / +8.51% | −8.29% / −9.37% | −8.88% / −9.73% |
| 1,000 | +3.77% / +1.04% | +4.74% / +3.08% | −8.52% / −7.43% | −8.80% / −8.31% |

- For individual files, reuse the interpreter. HTTP includes the polling interval. A quicker completion notification is worth testing separately in the desktop.
- For batches, keep the current engine. Execution including ImageMagick accounted for 60.1–66.5% of persistent Python batch time. Porting the launcher would still pay the external engine cost. Planning consumed 6.4–11.6% for batches.
- Verification consumed 18.9–25.0% of batch time. Measure the reader, copies and PyO3 boundary separately for each proposed format before funding B. This study did not measure a native reader. No B or D component is enabled.

## Earlier pilot · 28 December 2026

**Keep the Python implementation.** For the desktop bridge (C1), reuse a Python process and measure how quickly the client learns that a job has finished. Defer B and D until specific modules have been profiled and demonstrate a benefit with equivalent safeguards. This pilot covers one small PNG only.

## Single image

Each cell shows median / p95 in milliseconds, using the nearest rank for p95. Each session rotated four modes for three warm-ups and 30 measured rounds. The [results](latencia.csv) contain 480 measured single-image requests across the two hosts and two sessions per host.

| Platform and session | New CLI | Reused Python | Local HTTP | Rust probe + Python |
| --- | ---: | ---: | ---: | ---: |
| Windows 1 | 1181.3 / 1592.3 | 196.0 / 247.1 | 1086.4 / 1166.7 | 200.5 / 260.5 |
| Windows 2 | 1316.0 / 1770.5 | 196.4 / 381.2 | 1075.5 / 1156.6 | 190.6 / 276.3 |
| Linux 1 | 272.3 / 949.0 | 16.3 / 18.7 | 1008.0 / 1010.0 | 27.8 / 66.4 |
| Linux 2 | 336.9 / 890.2 | 16.3 / 18.1 | 1008.7 / 1010.5 | 27.7 / 83.1 |

Reusing Python avoids repeated discovery and interpreter startup. The hybrid probe launched a subprocess per image. Its median ranged from 2.3% slower to 2.9% faster on Windows and was about 70% slower on Linux. Windows session 1 also exceeded the 5% p95 regression limit. There is no repeatable 20% median gain. The measured HTTP duration includes waiting for the advertised 1,000 ms polling interval. Measure that delay separately when integrating the desktop.

## Batch smoke tests

Elapsed seconds for one measured batch per mode after three warm-ups. No percentile or deployment decision can be derived from one observation.

| Images | New CLI | Reused Python | Local HTTP | Rust probe + Python |
| --- | ---: | ---: | ---: | ---: |
| Windows 100 | 16.11 | 22.68 | 21.98 | 20.43 |
| Linux 100 | 1.96 | 1.76 | 2.01 | 2.66 |
| Linux 1,000 | 15.88 | 16.59 | 18.07 | 30.18 |

This pilot lacked a Windows 1,000-image run and OS peak accounting. The [follow-up](estudio.md) covers both. Its host conditions and accounting differ from these historical measurements.

## Controls and limits

- Single worker, ImageMagick thread limit 4, quality 80, OpenCL disabled. Each input is a separate copy of `corpus/imagen/alpha.png` (SHA-256 `1e0ea1fb03488afd1dd3e5335fdc27ebfafdceca4f74a242110967269235dc81`). The verified control on each host was one 200 × 200 WebP with alpha, 2,496 bytes. Every timed output matched its host's control byte for byte. Hash and output count checks run after timing.
- Python and the new CLI use FileX. The local API uses the same Python instance as the in-process mode. The Rust executable reads 24 header bytes and launches the same ImageMagick binary. Python runs the write census and verifier in a private directory and collects the result. The probe omits production planning, confinement checks and destination locking. This comparison cannot isolate language speed or establish production parity.
- The six controls are required on direct Python, CLI single-image and hybrid results. HTTP single-image checks the service verdict, engine and verification status. Batch CLI and HTTP use aggregate verdicts. The controls field describes the target coverage. Only the detailed paths expose each individual check. HTTP splits large batches to respect the request body limit.
- Windows used CPython 3.13.13 and ImageMagick 7.1.2-38 with local temporary storage. Linux ran in Docker (`filex-native:r5-imagen`) with CPython 3.13.14, ImageMagick 7.1.2-36 and temporary storage in tmpfs. Rust 1.98.1 used the release profile on Windows and `rustc --edition 2024 -C opt-level=3` on Linux. Compare modes within a host. Other work overlapped these runs.
- CSV stage values are medians of available measurements in milliseconds, summed per batch before aggregation. Reference discovery is a one-time setup cost outside the timer. CLI startup and probe launch are timed. Stage definitions vary by interface. The sampler uses psutil every 20 ms and at both boundaries. CPU is a median, RSS is the highest sampled sum including the harness. Sampling adds overhead and misses short-lived children. Zero sampled CPU can occur. These observations cannot establish peak memory savings.

## Reproduction

Use the [development environment](../../docs/migracion/README.md), a materialized PNG, ImageMagick on PATH and a fresh output directory per session. Set `MAGICK_OCL_DEVICE=OFF`. Each JSONL file includes the warm-ups. Filter on `warmup == false` before calculating statistics. Keep raw files local.

```sh
cargo test --locked -p filex-probe
cargo build --locked --release -p filex-probe
python -X utf8 -m unittest pruebas.test_migracion_latencia -v
python -X utf8 -m bench.migracion.latencia --repeticiones 30 --lotes 1 --salida .filex-cache/session1
python -X utf8 -m bench.migracion.latencia --repeticiones 1 --lotes 100 --salida .filex-cache/batch1
```

For the full study use `--repeticiones 30 --lotes 1 100 1000` and a new directory for each session. Pass `--probe` to use a release executable outside the workspace target directory.
