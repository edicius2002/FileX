# Where FileX spends time on a small PNG

On I1, importing FileX and building its argument parser accounted for a median **58.7%** of elapsed time. Discovering engines took another 44.12 ms. Output verification took 3.56 ms. These figures come from a fresh Python process for each 200 × 200 PNG conversion on Linux.

| Run | First three starts (ms) | Median (ms) | p95 (ms) |
|---|---|---:|---:|
| CLI from source | 186.85 / 177.96 / 184.31 | 181.12 | 197.00 |
| Instrumented CLI from source | 187.08 / 180.02 / 177.40 | 180.68 | 188.59 |
| CLI with precompiled Python bytecode | 104.52 / 111.99 / 106.19 | 106.02 | 110.77 |

| Instrumented stage | Median (ms) | p95 (ms) |
|---|---:|---:|
| Import CLI and dependencies | 85.12 | 89.98 |
| Build argument parser, including deferred imports | 20.76 | 23.07 |
| Discover engines and apply profiles | 44.12 | 45.38 |
| Convert, including planning and publication, excluding verification | 10.69 | 11.44 |
| Verify output | 3.56 | 3.84 |
| Other work including interpreter startup, instrumentation and shutdown | 16.14 | 17.51 |

All **69 runs** used ImageMagick directly, returned `ok`, passed all six coverage checks and produced the same [2,496-byte WebP as the original comparison](tiempos.csv). FFmpeg decoded each output after timing. Its 40,000 alpha samples matched the PNG.

Precompiling the FileX package with Python's checked-hash invalidation reduced median latency by **41.5%** in this experiment. The preparation cost is outside the timer. Both CLI arms use `python3 -B -m filex`, which allows reading existing bytecode and suppresses writes. The original benchmark removes bytecode before timing. A normal installation may already reuse it. The experiment leaves engine discovery, certification caches and product code unchanged.

## Reproduce

Use FileX source at `9173d67`, the [same local Docker image and CPU affinity](MANIFIESTO.md), and the [profiling script](perfil_i1.py) from this directory. From the repository root in PowerShell, run

```powershell
docker run --rm --pull never --network none --user 1000:1000 --security-opt no-new-privileges --cap-drop ALL --cpus 3 --cpuset-cpus 20-22 --memory 2g --read-only --tmpfs /tmp:rw,exec,nosuid,size=256m -v "${PWD}/filex:/app/filex:ro" -v "${PWD}/bench/comparativa-2026:/bench:ro" -v "${PWD}/corpus/imagen/alpha.png:/alpha.png:ro" -w /bench --entrypoint python3 filex-c13:latest -B perfil_i1.py | Set-Content -Encoding ascii perfil_i1-local.csv
```

The [raw CSV](perfil_i1.csv) records 23 iterations per arm in rotating order. Each arm starts with three empty home directories and reuses the third for iterations 3–22. The tables use those final 20 timings, with the 19th ordered value as p95. Stage medians are independent. The 58.7% figure uses the median of the per-run shares. The profile arm calls `cli.main()` with timing wrappers. All arms capture JSON in temporary files for checks. The CPU cores were shared with other host work, so compare arms within this run.
