# FileX 0.3.0rc3 local checks

27 December 2026. These measurements cover separate workloads on one
Windows host, including a Docker Desktop Linux container. OCR was excluded.
The [rc2 report](rc2.md) and [route follow-up](cierre_rc2.md) retain the
multi-step results for that version.

## Startup and throughput

The [Windows comparison](inicio_cache.md) isolated the fingerprint change
from the rest of rc3. Median end-to-end time fell by 31.1% and 32.3%
in two rounds on CPython 3.11.18. All 44 conversions retained the same
bytes, transparency and six checks. Other interpreter versions and changed
sources still compute the AST fingerprint.

In the Linux container, a fresh process per image remains expensive.
[Raw timings](tiempos_rc3.csv) include 23 alternating pairs on I1,
a 200 × 200 transparent PNG. After three warm-ups per tool, FileX took
133.685 ms at the median and 138.59 ms at p95. Convertr took 13.455 ms
and 14.10 ms. The p95 is the 19th sorted observation out of 20.
Both preserved the alpha channel. Each tool matched its own [rc2 output
hash](tiempos_rc2.csv) in every run. FileX produced 2,496 bytes per image
and convertr produced 2,380. This measures one conversion with each tool's
own checks and defaults. It does not establish equivalent output quality.

To repeat, run [tiempos.py](tiempos.py) with argument `23` in the isolated
`filex-c13` image with three CPUs (20–22), 2 GiB of RAM and a writable
temporary filesystem. Mount the package at `/app/filex`, the corpus PNG at
`/alpha.png` and the [comparison binary](MANIFIESTO.md) at `/cv` as
read-only inputs. Disable networking, OpenCL and CUDA for this test.

For repeated inputs use [batch conversion](../../GUIA-DE-USO.md#batch-conversion).
The [stress test](lotes_estres.md) includes startup and reuses a single
process. Those averages are different from fresh-process latency.
Across three rounds the median was 1.790 s per 100 inputs and 15.962 s
per 1,000 inputs. The latter ranged from 15.341 s to 16.123 s, a spread
of 4.9% of the median. All 3,300 images matched the reference hash.
These measurements preceded the final refactor of output name validation
into the core. A further 100-image control passed after the refactor.
Inputs were copies of the same image on a memory-backed filesystem.

The [final Windows wheel](lotes_estres.md#final-windows-wheel) processed
three batches of 100 with 300 matching hashes. The median was 15.003 s
per batch on local storage. The spread was 10.3% of the median.
The Windows and Linux figures represent distinct environments.

## Video

The [NVENC checks](nvenc_largo.md) include nine verified outputs on the
optional Windows profile with FFmpeg 8.0.1 Full and a 4,096 MiB free-memory
threshold. The HEVC 4K clip shrank by 38.54% at CQ 32 versus CQ 28, with
SSIM falling from 0.996004 to 0.990592. The 60-second Full HD HEVC input
retained all 1,440 frames. This synthetic sample took 3.177 s to convert.
The production quality and memory defaults remain unchanged.
In a separate paced FFmpeg load, HEVC 4K60 processed 10,800 frames in
180.015 s. The GPU reached 63 °C and retained at least 4,416 MiB free.
This tests encoder stability under a fixed workload, without file I/O.

With the system FFmpeg 8.1.2, a real MKV to MP4 job fell back to
`libx265` and passed verification. Its CLI JSON reported NVENC API 13.1
required, 13.0 available and a minimum driver of 610.00 reported by FFmpeg.
The installed driver was 592.27. The diagnostic applies to that binary.
An initial strict test during concurrent certification rejected three
CPU fallbacks when the GPU lock was busy.
The [isolated repeat](nvenc_rc3.json) passed all four checks on hardware. H.264, HEVC
and AV1 at 8 bits and AV1 at 10 bits each decoded to 24 frames.

## Integration

The Windows regression selection passed 252 tests. Three additional
offline tests exercise the thermal monitor, memory guard and decoded
frame count. The Linux container passed 17 targeted tests.
[HTTP and MCP](reintentos.py) each retried only the failed file at
positions 1, 5 and 10, preserved the nine other outputs, returned all
41 failure indices in three pages and decoded both pages of PPTX, PDF
and ODP fixtures. The MCP SDK warned about deprecation of its roots
capability. The tests still passed.

## Offline package

The locally built `filex-0.3.0rc3-py3-none-any.whl` has SHA-256
`bb6ab8cba9c73c1750a7add7fca6d8117e47f54f357507924d3564ce28fc6d8f`.
All 45 Python and JSON files matched the checkout after normalizing line
endings. A two-image batch from the extracted wheel also matched the I1
reference hash. The wheel is a local artifact with no published release.

| Installed environment | Direct entries | OK | Partial | Skipped | Failed |
|---|---:|---:|---:|---:|---:|
| Windows, six engines | 235 | 227 | 3 | 5 | 0 |
| Docker Desktop Linux, three native engines | 156 | 155 | 0 | 1 | 0 |

Both installations matched [rc2 verdicts and coverage](directas_rc2.csv)
for all applicable entries. Both imported the results into a second cache
and reused every entry without a fresh evaluation. The three partial
checks remain DOCX to PDF. The Linux rows overlap the Windows rows.

For Windows, use `python -B -X utf8 ci/paquete.py --sin-red --certificar --guardar-en dist`
with a new output path or a directory without this wheel. This checks
the installed CLI, probe data, import and reuse. For baseline comparison,
pass the local certification JSON's `motores` to
`linux_rc2.check(engines, "local", linux_rc2.reference(True))`.
For Linux, repeat the [container procedure](plataformas_rc2.md#isolated-linux-container-on-docker-desktop)
with the rc3 wheel on both sides of the mount and append
`--version 0.3.0rc3` to the comparison script arguments.
An independent Linux host with all six engines remains untested.
