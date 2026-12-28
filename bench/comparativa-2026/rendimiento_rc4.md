# Parallel image batches in the rc4 working tree

The optional CLI flag `--trabajadores` runs one to four interleaved
service jobs. The default remains one. Use parallel workers only between
different image formats among PNG, JPG, WebP and BMP. Supply separate
existing output directories for simultaneous CLI invocations. A larger
worker count can increase peak memory and resource contention.

```sh
mkdir out
python -m filex --raiz . lote webp out a.png b.png --trabajadores 2 --json
```

## Matched results

On 27 December 2026, [24 batches](rendimiento_rc4.csv) produced 1,272
verified WebP files from copies of the same I1 PNG. Every hash matched
the [reference](lotes_estres.py). The table shows the percentage of
elapsed time saved relative to one worker within the same round.
Negative values mean slower. Each round includes CLI startup and exit.

| Host | Files | 2 workers, rounds 1 / 2 | 4 workers, rounds 1 / 2 |
|---|---:|---:|---:|
| Linux container | 100 | 35.7 / 39.7 | 34.6 / 37.2 |
| Linux container | 64 | 34.5 / 38.2 | 35.6 / 33.6 |
| Windows | 32 | 27.2 / -8.0 | 25.8 / 6.5 |
| Windows | 16 | 20.6 / 3.0 | 22.7 / 29.9 |

The 100-file Linux job took 1.125 and 1.103 seconds with two workers.
Windows timings varied substantially. The host was shared with other
functional tests including Docker workloads. The verifier was under
development during these measurements and its cached fingerprint was
refreshed between trials and again for the final code. Compare worker
counts within each round. These runs cannot establish a single-file
startup gain or a sustained throughput guarantee for the final wheel.

## Reproduction

Run [the harness](rendimiento_rc4.py) from the checkout using the
[rc3 lab environment](lotes_estres.md). On Windows use Python 3.11.18,
set PYTHONPATH to the checkout root and pass 32 then 16 as the sole
argument. In the Linux container copy the source and corpus to tmpfs,
set PYTHONPATH to their common root, make both benchmark scripts
available in one directory and run Python 3.13.14 with 100 then 64.
The two orders are 1, 2, 4 and 4, 2, 1. Each command gets a new cache.
Linux RSS samples exclude child processes. No GPU was used.
