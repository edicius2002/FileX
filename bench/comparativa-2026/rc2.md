# FileX 0.3.0rc2 local checks

The 27 December 2026 Windows run used the six [original engine builds](MANIFIESTO.md)
and Python 3.11.18. The release candidate includes the changes through
`4b162c9` and the rc2 version update. The [release notes](../../CHANGELOG.md)
describe the user-facing changes. OCR was outside this run.

## Coverage and limits

| Scope | Entries | OK | Partial | Warning | Skipped | Failed |
|---|---:|---:|---:|---:|---:|---:|
| [Direct by engine](directas_rc2.csv) | 235 | 227 | 3 | 0 | 5 | 0 |
| [Multi-step documents](rutas_rc2.csv) | 221 | 196 | 0 | 25 | 0 | 0 |
| Multi-step native engines | 40 | 29 | 0 | 11 | 0 | 0 |

Every [previous direct entry](directas_rc1.csv) retained its verdict and
coverage. The byte count changed on 23 entries. The three DOCX to PDF
samples have no explicit page break to check. The exclusions are same-format
PDF and EPUB, LibreOffice DOCX to TXT and EPUB to PDF, and Calibre EPUB
to HTML. Overlapping engine capabilities count once in the routing matrix.

Across 35 extensions, 218 direct and 261 multi-step pairs are reachable.
The other 746 pairs comprise 35 identities and 711 without a route.
The [new editable ODP to PPTX route](editable.md) adds 11 reachable pairs
including ten multi-step targets. No previous pair was lost. The audit
executed all eight changed TeX paths. During concurrent discovery three
document workers missed routes and one worker reported a different engine
set. The final audit used sequential reruns for AZW3, ODP, TeX and the
native group. Only rows matching the plan, engine builds and audit mode
enter the totals.

There are [36 warnings](warnings.md) across the multi-step routes, including
20 icon size limits, 11 single-page results and five single-frame JPEGs.
The independent property checks found 248 matches, six single-page and
five single-frame results. EPUB and Markdown to PNG lacked a reference
raster. Visual inspection of new renders found the title and sample
sentence in both, plus a timestamp on the EPUB render. These two outputs
remain unverified for pixel fidelity. The [optional PDF audit](visual.md)
is a separate comparison against a reference.

## Matched cases

We reran all 11 non-OCR FileX cases from [the original comparison](resultados.csv)
using the same inputs. The eight CLI verdicts matched the [baseline](filex.json).
The following observations cover the individual samples.

| Case | Observations |
|---|---|
| I1 | Byte-identical WebP. All 40,000 decoded alpha values matched the PNG. |
| I2 | Same decodable AVIF and pixel count. Verification remains partial. |
| I3 | PNG bytes changed. FFmpeg still found 65,576 pixels with an RGB difference from the JPEG and the pixel count held. |
| V1 | Identical MP4 bytes to baseline, with both AAC audio tracks. |
| A1 | Same mono FLAC, with decoded PCM matching the WAV. |
| D1 | Different PDF bytes. The two pages matched baseline text, image counts and 144 dpi renders. |
| G1 | Same first-slide JPEG. The warning now explains how to export all pages. |
| G2 | Pandoc wrote the RTF after the DOCX step previously followed by LibreOffice. All five text markers remained in order with an embedded image. The comparison now reads both RTF Unicode fallback forms. |
| G3 | Without Ghostscript, PPTX to PNG to JPEG warned about one slide and identified the PDF dependency. Three explicit page 2 requests failed as expected. |
| B1 | HTTP and MCP identified the failed tenth input by index. Nine outputs matched the reference bytes in each run. |
| X1 | CLI, HTTP and MCP agreed on I1 bytes and D1 text, image counts and rendered pages. |

With the damaged input at positions 1, 5 and 10 on both interfaces, resubmitting
only the repaired item preserved all nine prior modification times each time.
Each interface returned 41 failure indices over three pages and skipped
automatic retries on invalid input even with two retries allowed. ImageMagick
decoded all 12 images from two-page PPTX, ODP and PDF exports on HTTP and MCP.
The MCP SDK warned that the roots capability is deprecated.

## Evidence from other projects

We checked the hashes of all [52 archived records](replay.json), representing
28 distinct output hashes including controls and FileX baselines. The current
verifier retained the verdicts and rule severities for 49. Three Transmute
D1 PDFs moved from partial to a P1 warning. PyMuPDF independently found
one page in each where the source requires at least two. Three earlier P1
warnings on convertr PDFs concern page tree validation. The other findings
include 19 V3 audio track failures, four A2 channel failures and four G3
signature failures including a deliberate control. Repeated outputs and
controls do not measure independent project failure rates. Retrospective
checks cannot establish which files the original process wrote.

The historical non-OCR matrix contains 72 rows, including FileX. There were
49 valid and two invalid results (ConvertX I2 and p2r3/convert G2).
Eleven were blocked (frogConvert seven, Polyglot four), nine unsupported
(Omniconvert six, convertr three) and one inconclusive (ConvertAgent X1,
MCP initialization returned HTTP 404). These are historical classifications.
Only the matched convertr timing below reran an external executable.

## Timing on the same I1 CLI workload

The [alternating Linux runs](tiempos_rc2.csv) used the manifest container,
CPUs 20–22, 2 GiB of memory, and no network. Each arm started 23 new
processes. We dropped the first three per arm. The p95 is the 19th ordered
time of 20. Peak RSS sums process samples at 5 ms intervals and can miss
short peaks. Each program reproduced its own earlier bytes on every run.
All 46 outputs passed external alpha checks outside the timed interval.

| CLI | Median ms | p95 ms | Peak KiB | Output bytes |
|---|---:|---:|---:|---:|
| FileX from source with verification | 134.48 | 135.80 | 79,160 | 2,496 |
| convertr | 13.80 | 15.01 | 24,288 | 2,380 |

FileX took 9.74 times as long on this small image. Its internal checks are
part of the measured command. The [paired FileX trials](latency.md) separately
measured a 28–29% reduction in installed CLI median time. Those trials
found no consistent gain in a long-lived batch process.

## Package and reproduction

The local offline build `filex-0.3.0rc2-py3-none-any.whl` has SHA-256
`a8d40a0a83a6cbfc07b991e6d7548bb4ab3a46834e3631cf38151d067cfed7dd`.
All 44 packaged Python and JSON files matched the checkout after newline
normalization. The clean installation measured 235 entries in a fresh cache,
imported and reused all 235 in a second empty cache with the same verdicts
and coverage. The regression run completed 299 tests with five skips and
zero failures. The [visual checks](visual.md) also ran with PyMuPDF 1.28.2.

Use the [offline build and route commands](candidato.md#package-and-reproduction)
and [fixture and timing setup](MANIFIESTO.md). For the commands below use the
repository root on PYTHONPATH and fresh output names. The interface checks
require the MCP client. The final script requires PyMuPDF, FFmpeg and the
original archives under `.venv-compara`, including the base FileX outputs.
Run with assertions enabled. The original archives stay local.

```powershell
$env:PYTHONPATH = "$PWD"
python -B bench/comparativa-2026/referencia.py rc2 I1 I2 I3 V1 A1 D1 G1 G2
python -B bench/comparativa-2026/interfaces.py interfaces-rc2 --aislar
python -B bench/comparativa-2026/reintentos.py --paginas
python -B bench/comparativa-2026/rc2_controls.py rc2 interfaces-rc2
```

These checks cover a local Windows installation and the isolated Linux
timing container. Native Linux installation and compatible Windows NVENC
hardware remain [open](../../PENDIENTE.md#open-work). No tag or release
has been published.
