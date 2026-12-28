# Single-conversion discovery

The CLI now probes engines reachable from the input extension, including
intermediate formats and explicit GIF frame extraction. It retains the full
registry for unknown adapters, unresolved declarations and other commands.
The route planner, certification and output checks are unchanged.

## Measured on the I1 fixture

Two alternating CPU runs in filex-c13 installed the base wheel from the
[checkpoint](checkpoint.md) and the trial wheel with pip into separate
directories. Source runs used copies without bytecode. Each CLI arm discards
three startup samples and retains 20. The p95 is the 19th sorted value.
Peak RSS sums processes sampled every 5 ms and can miss short peaks.

| Round | CLI | Median ms before / after | p95 ms before / after | Peak KiB before / after |
|---|---|---:|---:|---:|
| 1 | Source | 169.14 / 135.86 | 190.74 / 153.92 | 91044 / 78692 |
| 2 | Source | 168.45 / 138.24 | 187.47 / 158.50 | 89968 / 78992 |
| 1 | Installed | 102.34 / 73.45 | 113.31 / 81.11 | 67168 / 38328 |
| 2 | Installed | 102.45 / 72.78 | 118.38 / 80.87 | 69176 / 40060 |

Median discovery fell from 45.28 to 14.75 ms and 45.62 to 14.82 ms.
The uninstrumented CLI, installed CLI and profiler validated all six checks
for 276 conversions. All 316 files including reused-process batches matched
the expected bytes and alpha samples. Batch medians after one warmup were
13.33 / 13.02 ms and 13.96 / 14.24 ms. There is no consistent batch gain.

[First run](paired-1.csv) · [Second run](paired-2.csv). To reproduce, use
the [isolated container settings](perfil_i1.md#reproduce) with HOME=/tmp,
mount a folder with one wheel each at /base and /trial read-only and run
`python3 -B secuencia_i1.py` twice. Both wheel builds were local snapshots
of 0.3.0rc1. The baseline digest is in the checkpoint. For the trial build
run `python ci/paquete.py --sin-red --guardar-en .venv-secuencia/ensayo`
at this stage's commit. Use an empty destination.
