# FileX 0.3.0rc2 startup experiment

**Decision. Keep the existing discovery order.** Running the ImageMagick and
Ghostscript probes concurrently reduced median discovery by 2.045 ms in the
first round and 1.760 ms in the second. The installed CLI gained 2.290 ms
in the first round and lost 0.965 ms in the second. Its second-round p95
also rose by 3.30 ms. We discarded the experimental package change.

## I1 results

Each pair lists the unmodified rc2 value followed by the trial value.

| Round | CLI | Median ms | p95 ms | Peak KiB | Faster trial pairs |
|---|---|---:|---:|---:|---:|
| [1](arranque-rc2-1.csv) | Source | 143.165 / 142.015 | 159.24 / 153.00 | 78,552 / 82,064 | 13 of 20 |
| 1 | Installed | 77.240 / 74.950 | 93.85 / 85.50 | 40,468 / 40,480 | 14 of 20 |
| [2](arranque-rc2-2.csv) | Source | 154.740 / 150.215 | 168.37 / 166.24 | 78,588 / 79,208 | 13 of 20 |
| 2 | Installed | 79.260 / 80.225 | 89.20 / 92.50 | 40,136 / 38,380 | 10 of 20 |

The separate instrumented source runs put median discovery at
15.740 / 13.695 ms and 16.095 / 14.335 ms. Imports accounted for 66.0%
and 65.7% of baseline elapsed time, using median per-process shares. The
two baseline medians differ by more than the source optimization in either
round. The host was shared. A lower source median alone provides weak
evidence for changing discovery or adding another worker. The [previous
convertr measurement](rc2.md#timing-on-the-same-i1-cli-workload) remains
the direct comparison. These two rounds only compare FileX builds.

All 276 CLI and profiler calls passed the six coverage checks and reported
the direct ImageMagick route. Including the 40 reused-process controls,
all 316 WebP files matched the 2,496-byte reference and preserved the
40,000 alpha values. With one warmup omitted, batch medians were
14.52 / 14.58 ms and 14.79 / 14.93 ms. Those calls reuse the engine
registry and exclude startup.

## Trial design

The control is the [rc2 wheel](rc2.md#package-and-reproduction) at
`5b50870`. Only `filex/motores.py` changed among the packaged Python and
JSON files after newline normalization. To recreate the trial in a separate
checkout, retain the existing per-class constructor and probe error handling
in a helper returning the motor or `None`. In `sondear_todos`, keep
`_para_entrada` and the registry intact. Only for a known single input on
the uncancelled main thread with exactly ImageMagick and Ghostscript
selected, start one thread for the Ghostscript probe inside
`invocacion.hilo_de()`, probe ImageMagick in the caller and join the thread
in a finally block. Fall back to serial probing if thread startup fails.
Apply profiles in registry order on the caller. Use serial probing everywhere
else. Build the trial offline in a separate directory. Its local wheel had
SHA-256 `290019f518d16ee22bf34d2284a907506b181925d9261933e8039326aac093cc`.

Run [secuencia_i1.py](secuencia_i1.py) twice with the [paired container
setup](latency.md), `MAGICK_OCL_DEVICE=OFF` and `CUDA_VISIBLE_DEVICES=-1`.
The local image ID started with `3def4d4b4071`. The runs used CPUs 20–22,
2 GiB memory and no GPU or network. Each arm had 23 fresh processes
per mode, alternating order within each pair. Exclude the first three per
arm and mode. Use the 19th sorted value of 20 for p95. Sampled peak RSS
sums process measurements every 5 ms and can miss brief peaks.
