# FileX 0.3.0rc4 local comparison

27 December 2026. The main improvement is faster verified image batches.
On the matched PNG to WebP task, convertr is faster for both single files
and batches. FileX preserved two audio tracks in the MKV fixture and
reported losses in other tools' outputs. Results apply to these inputs,
builds and options. OCR and an independent machine were outside scope.

## What ran

The [72 case records](resultados_rc4.csv) cover 11 FileX assignments
and 61 assignments across 13 external projects. We reused the
[original inputs and revisions](MANIFIESTO.md) and ran the available
local software again. See the [route](../comparativa-2026-a.md),
[interface](../comparativa-2026-b.md) and [document](../comparativa-2026-c.md)
reports for the actual versions and setup exceptions. No update to the
latest upstream releases is implied.

| Scope | Valid | Invalid | Unsupported | Blocked | Inconclusive |
|---|---:|---:|---:|---:|---:|
| FileX | 11 | 0 | 0 | 0 | 0 |
| External | 38 | 2 | 9 | 11 | 1 |

Valid means the requested format was usable or the expected control worked.
This includes files with lost content, explicit warnings and partial checks.
The assignments differ by project. Neither a success percentage nor an
overall ranking would compare equivalent workloads.

| Project | Observed outcome on the assigned cases |
|---|---|
| FileX | Preserved both AAC tracks, mono PCM and the two DOCX pages. The AVIF check remains partial. Single-slide output carries a warning. |
| convertr | Fastest CLI tested on I1. Default MP4 had one audio track. Default PDF had one page. The two graph targets had no route. |
| p2r3/convert | Kept both audio tracks. Produced two JPEGs in the fallback test. The RTF fragment lacked a standalone header. |
| frogConvert | MCP returned errors. The full REST package failed during WebAssembly initialization. Fallback and interoperability stayed blocked. |
| OmniConvert | No initial path for the requested conversions, so the missing-engine test was inapplicable. |
| ConvertAgent | Two PDF pages, one MP4 audio track and nine usable batch outputs. Its own HTTP endpoint responded, but standard MCP initialization returned HTTP 404. |
| ConvertX | Two PDF pages and nine successful batch files. The ImageMagick AVIF path returned a PNG. The MP4 contained one audio track. |
| VERT | Received nine images in the batch ZIP. Mono WAV became two-channel FLAC. |
| Gotenberg | Preserved two DOCX pages and delivered two rendered presentation images. |
| SnapOtter | The tested adapters returned WebP, AVIF and nine batch outputs. MP4 retained one audio track. |
| Transmute | The tested adapters returned WebP, AVIF and nine batch outputs. MP4 and PDF each lost one track or page respectively. |
| Morphos | Decoded its three image outputs in the requested formats and dimensions. |
| Stirling-PDF | PyMuPDF read two pages. FileX could not validate the PDF page tree. |
| Polyglot | Docker Compose rejected the five top-level service keys in the archived configuration. No conversion ran. |

Ten external projects produced usable outputs. SnapOtter and Transmute
were adapter checks. The others include browser, CLI, HTTP and server
tests. p2r3 used the previously staged browser assets. For ConvertX I2
the row describes the explicit ImageMagick path. A missing initial route
prevents the corresponding fallback experiment. Blocked results say
nothing about conversion quality.

## Speed and resource use

For [23 alternating single-file pairs](tiempos_rc4.csv), discard the first
three per CLI. FileX took 144.295 ms at the median and 154.73 ms at p95,
compared with 14.53 and 16.69 ms for convertr. The ratio was 9.93.
Peak sampled RSS was 81,536 and 26,816 KiB respectively. The output sizes
were 2,496 and 2,380 bytes. Both preserved all 40,000 alpha samples.
The [previous run](rc3.md) measured 133.685 and 13.455 ms under different
host load. There is no demonstrated single-file speedup in rc4.

[Three rounds of paired native batch commands](lotes_comparados.csv)
used 100 copies of the same image per batch. Times below are medians in
milliseconds for the whole job. CPU time includes child processes as
reported by Linux. It can exceed elapsed time with parallel workers.

| Workers | FileX wall | convertr wall | FileX CPU | convertr CPU |
|---:|---:|---:|---:|---:|
| 1 | 1642.11 | 770.48 | 1682.81 | 747.10 |
| 2 | 979.18 | 371.45 | 1769.71 | 694.98 |
| 4 | 960.10 | 321.12 | 1815.10 | 747.32 |

FileX saved 41.5% elapsed time going from one worker to four.
Two workers captured most of that gain at a lower CPU cost.
All 1,800 outputs matched the corresponding tool's reference hash.
The hashes differ between tools. Equal alpha and dimensions do not
establish equal visual quality. FileX includes output verification.
The tools used their native input mechanisms, a path list for FileX and
a folder for convertr. Both ran on tmpfs with the same 3-CPU, 2 GiB
container limits. No two measured conversions overlapped between tools.

See [worker development trials](rendimiento_rc4.md) for Windows variability
and [the final six FileX batches](lotes_final_rc4.csv) for a separate
600-image check. In a mixed 16-file Windows test, one and four workers
both rejected damaged input 8, kept 15 good results and matched every
successful output byte. Parallel processing is opt-in.

## Verification and quality

The [cross-check](cruce_rc4.csv) applied the current verifier to 20
selected external outputs with the source fixture and target format.
Eight failed. Five lost an audio track, one changed the audio channel
count, and two had an invalid file signature. Three PDFs raised warnings.
Two lost an explicit page break, while the third had an unreadable page
tree for FileX. The remaining nine were partial. Retrospective checks
cannot establish which files the original tool wrote. Multiple programs
can produce identical bytes. These results do not estimate the likelihood
of loss on other media.

The [video trials](video_rc4.md) passed all nine CPU and twelve NVENC
checks. HEVC 4K at CQ 32 saved 38.54% versus CQ 28 on a synthetic clip.
SSIM dropped from 0.996004 to 0.990592. The Windows launcher also
converted the separate two-track MKV with HEVC NVENC at CQ 32 and
retained both AAC tracks. The minimum free-memory guard remains
4,096 MiB for the optional launcher. Hardware timing was not isolated.

The [fidelity report](fidelidad_rc4.md) explains the low-byte PNG fix,
the AV1 alpha limit and explicit section-break checks. The local six-engine
run matched all 235 previous direct verdicts and coverage records,
including 227 passes, three partial checks and five skips. The five
reference files were refreshed. The [previous multi-step audit](cierre_rc2.md)
remains historical. The full multi-step matrix was not rerun here.

## Reproduction and package

- Repeat the [local fixtures](rc2.md#package-and-reproduction) with new
  output names `rc4` and `interfaces-rc4`. Run `rc2_controls.check_local`
  on those two directories. HTTP and MCP each retained the nine successful
  files when repairing damaged inputs at positions 1, 5 and 10. Each
  returned 41 failure indices in three pages. The MCP SDK reported the
  existing roots deprecation warning.
- The [matrix reader](comparar_rc4.py) and [replay](cruce_rc4.py) use the
  retained, ignored directories on this host. The reader combines
  observed file properties with the recorded operational findings for
  blocked controls. Run with the checkout on PYTHONPATH, PyMuPDF,
  FFprobe and ImageMagick available and a fresh CSV filename argument.
  The raw inputs and local third-party builds are outside Git. The CSV
  stores one selected hash per file case, and the hash of concatenated
  outputs for multi-file cases with payloads.
- Use the [timing environment](rc3.md#startup-and-throughput) and run
  [tiempos.py](tiempos.py) with argument `23`, then
  [lotes_comparados.py](lotes_comparados.py) in a fresh container.
  Each command runs off the network with the same mounted references.
- 295 selected Windows tests and 27 Linux container tests passed.
  The offline wheel installed in a temporary environment. All 45 Python
  and JSON files matched the checkout after newline normalization.
  A two-worker batch from the extracted wheel matched the reference.
  The local artifact is `filex-0.3.0rc4-py3-none-any.whl` with SHA-256
  `ba36b739d09a050fdbd563e90f918c90e3d99a83a6e3549e354c7f1045614cbd`.
  There is no tag or external release for this candidate.
