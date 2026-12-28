# FileX roadmap and limitations

**Updated 27 December 2026 for the local 0.3.0rc4 candidate.**
The [rc4 report](bench/comparativa-2026/rc4.md) covers bounded image
concurrency, video quality choices and the final local comparison. Remaining
limitations include single-process startup cost, AV1 alpha decoding and
DOCX pagination without explicit breaks.

The [rc3 report](bench/comparativa-2026/rc3.md) covers startup time, batch
conversion, NVENC and package verification. Independent Linux hardware
and longer runs on varied media remain open.

The [rc2 checks](bench/comparativa-2026/rc2.md) cover 235 direct entries
across six engines and 261 multi-step routes. The local plan reaches 479
distinct pairs, up from 468 in [rc1](bench/comparativa-2026/candidato.md).
The clean Windows installation reproduced all 235 verdicts and coverage
records in a second cache. The 36 warnings, three partial DOCX to PDF
checks and five direct exclusions remain visible. The [follow-up audit](bench/comparativa-2026/cierre_rc2.md)
added reference checks for the last two PNG outputs. All 261 multi-step
routes now have a content comparison on the tested fixtures. Earlier
totals describe their original versions.
Current validation focuses on the local Windows installation.
See the [user guide](GUIA-DE-USO.md) for setup and the
[work inventory](ESTADO-Y-REPARTO.md) for historical decisions.

[Rounds 1–12](https://github.com/edicius2002/FileX/pull/38) are merged. On Windows
with six engines, [Round 11](bench/ronda-11.md) recorded 228 complete direct
conversions, five skips, and zero failures. All 233 records retained their verdicts
and coverage in another cache on the same machine. Of 243 multi-step routes,
206 passed and 37 produced warnings. [Round 12](bench/ronda-12.md) added OCR to
MCP and the folder watcher. OCR is evaluated separately.

[Round 13](bench/ronda-13.md) added bounded PNG to WebP transparency checks,
an optional table ordering improvement and a two-column PDF test. The new
checks use synthetic examples and local fixtures. Independent scans and
selection in a viewer remain open.

## Sequential work after 0.3.0rc1

Work through one stage at a time. Keep OCR outside this sequence. Start each
stage from the last accepted build. Record the build, inputs, commands and
results in a new report under `bench/` so the original comparison stays reproducible.
If a change loses content or weakens verification, fix it or leave it out of
the candidate before moving on.

### 1. Preserve the candidate and its evidence

- [x] Identify the local wheel, check its contents against the working tree
  and confirm the [candidate results](bench/comparativa-2026/candidato.md).
- [x] Review the working tree and comparison files for generated outputs,
  machine paths and private data. Save the reviewed code, tests and evidence
  in a [local checkpoint](bench/comparativa-2026/checkpoint.md).
- [x] Reproduce the two-track MKV, mislabeled AVIF, mono WAV, explicit DOCX
  page break and missing Ghostscript controls. Record the
  [direct results by engine and sample](bench/comparativa-2026/directas_rc1.csv).

### 2. Reduce conversion latency

- [x] Repeat the [I1 measurements](bench/comparativa-2026/perfil_integrado.md)
  with the checkpoint and proposed change in the same environment. Measure
  source and installed CLI runs separately. Include a repeated batch to
  distinguish startup from conversion cost.
- [x] Profile imports, engine discovery, conversion and verification. Change
  one measured bottleneck per trial. Compare median, p95 and peak memory.

Keep an optimization only if its gain repeats across two runs, p95 stays
within baseline variation and all six checks, output bytes and 40,000 alpha
values agree for I1. Record a negative result if no change qualifies.

[Stage 2 results](bench/comparativa-2026/latency.md)

### 3. Account for the 36 multi-step warnings

- [x] Review the [route list](bench/comparativa-2026/rutas_rc1.csv) in order.
  Start with 11 single-page results, then five single-frame JPEGs, then
  20 ICO size limits. Use multi-page, animated and oversized inputs.
- [x] For each route record the observed loss, whether the requested target
  can preserve the property, and the explicit alternative when available.
  Cover avoidable losses with a failing test before fixing them.

Close when every warning has a disposition, each fix passes its regression
test and unavoidable losses still produce actionable warnings.

[Stage 3 results](bench/comparativa-2026/warnings.md)

### 4. Check document appearance without OCR

- [x] Render matched pages at the same resolution. Test D1 and G1 with a
  missing page, shifted image, cropped text region and changed color patch.
  Include unchanged pages and benign rendering variations as controls.
- [x] Record missed changes and false alarms by fixture. Keep uncertain
  results partial. Test DOCX samples with and without explicit page breaks.

Close when the checks detect the seeded losses, pass the unchanged controls
and document their limits on the benign variations.

[Stage 4 results](bench/comparativa-2026/visual.md)

### 5. Expand useful conversion routes

- [x] Rank unreachable pairs by observed requests, available engines and
  properties FileX can verify. Exclude meaningless pairs. Pick the highest
  value supported use case and document the choice.
- [x] Add one route at a time. Test a valid input, a damaged input and an
  unavailable engine. Rebuild the route matrix and inspect changed paths.

Accept a route only when its output decodes, the promised properties hold
and existing routes retain their checks. Report unique pairs separately
from direct entries counted per engine.

[Stage 5 results](bench/comparativa-2026/editable.md)

### 6. Compare again and prepare the release

- [x] Repeat matched non-OCR cases using the same inputs, limits and engine
  versions. Record blocked, unsupported and inconclusive cases separately.
  Compare speed only for equivalent interfaces and workloads.
- [x] Repeat direct certification, multi-step audits, HTTP and MCP retries,
  page exports and the clean offline wheel test with two fresh caches.
  Follow the [reproduction commands](bench/comparativa-2026/candidato.md).
- [x] Publish the local results in a new report with per-case changes,
  remaining warnings, partial checks and skips. Prepare release notes.

Close when no unexplained failures or coverage regressions remain and both
caches agree. Tagging and external publication are separate release decisions.

[Stage 6 results](bench/comparativa-2026/rc2.md)

## Open work

### P0 · Local Windows checks

- [x] **First audio track.** On Windows build 26300 with FFmpeg 8.1.2,
  `python -m unittest pruebas.test_rutas_portables.FidelidadAudio` passed.
  WAV (16-bit) and FLAC (24-bit) matched the first MP4 track byte for byte
  after decoding, with and without certification. The second track was the
  default. Testing on another computer is outside the current scope.
- [x] **Clean FileX installation.** On 26 December, a new Python 3.11.18
  environment installed the 0.2.0 wheel offline and used the six existing
  engines on this Windows host. Fresh certification produced 228 passes and
  five expected skips. Importing the report into a second empty cache and
  reusing it preserved coverage and verdicts for all 233 entries. See the
  [certification commands](GUIA-DE-USO.md#3-certify-an-installation-and-reuse-results).

### Deferred · Native Linux

The [rc2 platform checks](bench/comparativa-2026/plataformas_rc2.md)
reproduced the Windows verdicts and coverage on all 156 entries available
in the Linux container. The container had three engines. The independent
six-engine host and the document copy tests below remain open.

- [ ] **N40. Repeat document input checks on native Linux.** Windows and WSL2
  rejected all six changes made during copying before calling a simulated engine.
  Reading a descriptor twice cannot guarantee an atomic snapshot. On Windows and
  WSL2 using Docker Desktop, Pandoc read the original private copy after a second
  thread modified the input between copying and launching Docker. WSL2 also
  allowed path replacement. Windows blocked replacement while the file was open.
  See the [descriptor and container tests](bench/toctou-fd.md).
- [ ] **Test a clean installation on native Linux** with all six engines. Check offline operation and
  independent caches. Windows and Ubuntu under WSL2 agreed on verdicts and coverage
  for all 233 entries. `--completar` retested incompatible entries. Each report
  supported reuse of all 233 entries in a separate local cache. In the
  [Linux image with plugins](docker/Dockerfile.nativos), 155 applicable native
  entries passed. PDF to PDF was skipped.

### P1 · Windows hardware

- [x] **Repeat Windows hardware encoding checks.** The [Windows hardware
  follow-up](bench/comparativa-2026/nvenc_windows.md) verified H.264,
  HEVC and both 8-bit and 10-bit AV1 on the RTX 5060 Laptop GPU with
  driver 592.27, FFmpeg 8.0.1 Full and a 4,096 MiB minimum. The profile
  is opt-in. The installed FFmpeg 8.1.2 still requires NVENC API 13.1.
  Each of the three encoders rejected driver API 13.0 when probed with
  sufficient memory. The standard 6,000 MiB policy is unchanged.

  Earlier [platform checks](bench/comparativa-2026/plataformas_rc2.md)
  used the standard policy. FFmpeg 8.1.1-4 passed all
  85 conversions in the Linux container. Windows selected CPU with low free VRAM.
  With 6,296 MiB free, Windows FFmpeg 8.1.2 rejected NVENC because of an API
  mismatch with driver 592.27. FileX retried probing and produced all 24 frames
  on CPU in H.264, HEVC, and AV1. Under Ubuntu on WSL2, FFmpeg 8.0.1 and the
  corrected AV1 probe verified all three NVENC encoders, including 10-bit AV1.
  The 26 December Windows retest found NVENC API 13.0 where FFmpeg required
  13.1. All four CPU outputs, including 10-bit AV1, decoded to 24 frames each.
  Those checks did not verify the Windows hardware path.

### P1 · Experimental OCR

**Windows follow-up, 26 December 2026.** After Round 13, the opt-in row
sorter began comparing candidate slopes from −6% to +6% on a bounded
sample of boxes. The same 240 synthetic layouts now retain exact order
and all 6,190 strings. This is a regression set used during development.
It measures the order of supplied boxes, not recognition accuracy on scans.
Run `python -m scripts.ensayar_filas_ocr --sinteticas` to repeat it.

On page 1 of `corpus/pdf/escaneado_d5.pdf` at 300 dpi on CPU, RapidOCR
matched the seven numeric tokens in the final line of `REFERENCIA-d5.txt`.
Tesseract changed one. Both misread a letter in a code. The new
[comparison procedure](GUIA-DE-USO.md#review-figures-before-using-a-transcript)
flagged the sixth numeric token. This single synthetic page is a diagnostic
example. Independent real documents are still needed.

**MEASURED** in a CUDA spot check on 26 December 2026. The RTX 5060 Laptop GPU on Windows
had 5,424 MiB free when RapidOCR selected CPU in automatic mode. For these
single-page CUDA checks only, the minimum was 5,120 MiB instead of 6,000.
The exclusive lock and per-page memory check stayed active. All ten reads
used the requested CUDA provider and passed the local profile control.
EasyOCR at 300 dpi exceeded the estimated memory budget and was omitted.

| Engine | dpi | D2 character error | D5 character error | D5 numeric edits |
| --- | ---: | ---: | ---: | ---: |
| RapidOCR | 200 | 0% | 1.01% | 0 |
| PaddleOCR | 200 | 0% | 0.67% | 0 |
| EasyOCR | 200 | 43.04% | 18.79% | 3 |
| RapidOCR | 300 | 0% | 1.01% | 0 |
| PaddleOCR | 300 | 0% | 1.01% | 0 |

These are page 1 of `escaneado_d2.pdf` and `escaneado_d5.pdf` under
`corpus/pdf`, with 79 and 596 normalized reference characters respectively.
The [scorer](scripts/banco_ocr.py) compared seven D5 numeric tokens.
RapidOCR and PaddleOCR both read `9-Ñ` as `9-N` at both resolutions.
At 300 dpi, RapidOCR produced the same whitespace-normalized text on CPU
and CUDA. The [ONNX probe](scripts/sondar_ocr_cuda.py) recorded 190 CUDA
operations in detection, 358 in classification and 362 in recognition,
plus four CPU operations in recognition on D5. Batch timings remain open.

- [ ] **Reading order.** Review cases in which column detection did not activate
  and add varied real layouts. Of 24 column pages, 24 improved with RapidOCR,
  22 with PaddleOCR, and 11 with EasyOCR. None regressed. The other 168 pages
  retained identical text with all three engines. See the
  [geometry evaluation](PLAN-OCR-GPU.md#reading-order-by-geometry).
- [ ] **Real documents.** Expand coverage to scans from other institutions,
  split rows, empty cells, and blank scanned sheets. All four engines returned
  zero characters and a warning for a synthetic blank PNG and four scanned margins.
  [Round 10](PLAN-OCR-GPU.md#round-10--ocr-on-cpu) measured three cover rotations
  with PaddleOCR and EasyOCR. Of 24 synthetic inventories, 16 retained every digit
  with RapidOCR, 15 with PaddleOCR, and none with EasyOCR.
- [ ] **Performance and memory.** Use three starts and 20 warm reads per engine
  and size. For batches of 1, 10, and 50 pages, record median, 95th percentile,
  total time, peak RAM, and minimum free VRAM. Tesseract completed 243 CPU reads
  across all three sizes in Round 10 without blank outputs. Consolidate full
  results for the other three engines and repeat CUDA measurements. The
  [short Round 11 run](PLAN-OCR-GPU.md#round-11--ocr-on-cpu) measured one start
  and two warm reads per combination. Isolate the machine from competing workloads.
- [ ] **Device profiles.** Test clean CPU and GPU installations with offline
  inference. `--perfil-local` checks the model, weights, rasterizer, adapter,
  device, and versions with a control sample. All four engines created and reused
  CPU profiles on the development machine.
- [ ] **Text layer fidelity.** Verify selection in a viewer, use additional
  scan sources, and evaluate full blank pages with noise or bleed-through.
  Validate `--por-filas` against independent tables. Check ordering and duplicates
  with mixed headers, native text, and images under `--completar-texto`.

## 1. Release criteria and work areas

The supported use case is local processing of trusted files. A successful sample
does not certify every document, file variant, or machine. Review the
[measured coverage](README.md#measured-coverage) before relying on a route.

### Integration checks

1. For conversion changes, repeat certification with all six engines. Explain
   coverage changes against the appropriate baseline, including the EPUB-to-PPTX
   addition to the historical 232 entries. Investigate new failures or lost coverage.
2. Run local tests with the corpus, the nine integrity checks, and an isolated
   package installation. Record skips. Keep machine-specific reports out of Git.
3. Review integrity, Linux Python 3.11–3.13, and Windows Python 3.11 in the pull
   request. Merge the tested revision and compare local `main` with the remote.
4. If a regression appears after integration, preserve logs and propose a revert
   through the same review process. Keep the existing history.

### Independent work areas

| Area | Focus |
| --- | --- |
| Installation | Launchers, `ci/paquete.py`, clean caches, report transfer, and platform comparisons |
| Audio and video | FFmpeg, planner decisions, PCM checks, and affected reference probes |
| Documents | Container isolation, changes during copying, native Linux, and Windows path handling |
| Performance | Startup, peak memory, output size, repeated runs, and batch timings on identical inputs |
| OCR | Independent documents, row and column order, device profiles, and searchable PDFs |

### Reproduce the checks

```sh
python -m filex motores --json
python -m filex certificar --repetir --exportar informe.json
python -X utf8 ci/integridad.py
python ci/paquete.py
python -X utf8 -m unittest discover -s pruebas -v
```

Use a new report path. Include the interpreter, engines, corpus preparation,
skips, and machine load with published results. See the
[contribution guidelines](CONTRIBUTING.md).

## 2. Completed work and measured limits

### Documents and e-books

- [x] **Calibre.** AZW3 to EPUB, MOBI to EPUB, EPUB to AZW3, EPUB to MOBI, and
  MOBI to AZW3 passed on the supported simple samples. Reading back through
  Calibre preserved five phrases and detected five altered digits. The
  [independent reader](scripts/verificar_libros.py) detected five changed amounts
  and 24 structural defects. In a 160-lot book with five text records per PalmDB
  output, it detected 15 amount changes and 43 defects. The
  [three-chapter tests](pruebas/test_libros_r7.py) separated navigation from
  body text and detected another 33 alterations.
- [x] **Illustrations and descriptions.** [Round 9](pruebas/test_libros_r9.py)
  checked the cover, three illustrations, and their references. The three routes
  involving MOBI lost alternative text. Round 10 corrected the MOBI6 writer and
  integrated the [bounded reader](filex/libros.py). All five altered amounts
  triggered D9. Visual comparisons and unsupported profiles remain limited.
- [x] **Alternative routes.** DOCX through Markdown to TXT, EPUB to HTML through
  Pandoc, and EPUB to PDF through Calibre provide alternatives to blocked adapters.
  The five presentation cases from Round 3 retained intermediate EPUB resources.
  AZW3 and MOBI to BMP select the first page with a warning or the requested page.
  All seven cases produced outputs with warnings in the matrix.
- [x] **Presentations.** Ghostscript warns when exporting one image from a
  multi-page document. Direct LibreOffice PNG export checks the slide count,
  including hidden slides. EPUB through PPTX to ODP preserved three authors in
  order with Pandoc 3.9.0.2. Accessible descriptions survived. D9 still reports
  visible captions.
- [x] **PDF page counts.** The bounded reader ignores mentions in titles,
  comments, and content. Counts matched Ghostscript on 24 corpus PDFs.
  A scan larger than 8 MiB still needed an estimate after Round 8. In
  [four mixed and incremental samples](pruebas/test_pdf_r8.py), the reader counted
  current reachable leaves. Nine damaged or oversized cases triggered P1.
  Compressed cross-reference revisions matched Ghostscript in count and order
  after one and two updates. Seven invalid controls kept P1. The hybrid profile
  supports `/XRefStm`. Direct type changes through `/Prev` and nonzero generations
  remain outside the profile.

### Media and planning

- [x] **Audio depth.** M4A, MOV, MP4, and WebM to FLAC matched direct PCM24 from
  the first track. Removing the eight least significant bits was detected on
  all four samples. A6 still warns when widening PCM16 to FLAC24. See
  `pruebas.test_rutas_contenido.Audio`.
- [x] **OpenDML AVI.** [Two test files](pruebas/test_avi_r7.py) decoded to
  the expected pixels. Without segment two, FFprobe announced four frames and
  read two. The [independent check](scripts/verificar_opendml.py) rejected 844
  truncations and 15 internal defects for one DIB24 stream. With two streams
  [1,288 truncations and 14 defects](pruebas/test_avi_r9.py) were rejected.
  The bounded profile limits geometry, segments, frames per track, and file size.
- [x] **Images.** SVG through PNG to PDF retained 80 × 40 pixels at 150 dpi on
  Debian, Ubuntu, and Windows. The 19 previously failing ICO routes now produce
  readable files with reduction warnings. Round 5 compared 137 icon images with
  their resized intermediates. All 121 GIF thumbnails matched the corresponding
  PDF and TIFF pages after compositing.
- [x] **Frame selection.** `--fotograma N` is one-based and supports PNG, JPEG,
  and BMP targets. The [frame evaluation](scripts/medir_fotogramas.py) compared
  18 PNG images pixel by pixel across six source formats and verified six rejections
  that left existing files untouched. Round 7 checked six variable-rate frames
  with another preferred track and cover art. Audio with cover art was rejected.
- [x] **Route coverage.** [Round 10](PLAN-RONDAS.md#round-10-local--priority-p1)
  reviewed 64 partial results and 32 warnings from Round 9. The resulting
  243 routes had 166 passes, 45 partial results, and 32 warnings. Round 11
  completed checks for 20 books and 20 image sequences. Five JPEG outputs
  warned about one frame. The 19 ICO and 13 page warnings remain. Counts alone
  cannot establish timing or audio preservation.

### OCR evaluations

#### OCR language checks

**MEASURED** on 26 December 2026. FileX read one synthetic horizontal page per selection
on Windows, with ten lines per page. The [language benchmark](scripts/validar_idiomas_ocr.py)
compares Unicode NFC text after collapsing whitespace. Counts below are
character edits against the reference. Each TXT run used a local profile.
The GPU tests used the temporary 5,120 MiB threshold described above.

| TXT engine | Spanish (272) | English (277) | Simplified Chinese (112) | Traditional Chinese (112) |
| --- | ---: | ---: | ---: | ---: |
| RapidOCR on CPU and CUDA | 0 | 0 | 0 | 0 |
| PaddleOCR on CUDA | 0 | 0 | 0 | 0 |
| EasyOCR on CPU and CUDA | 16 | 1 | 3 | 6 |
| Tesseract on CPU | 1 | 0 | 1 | 11 |

All these reads preserved the digit sequence (26 digits per Latin page and
25 per Chinese page). Tesseract omitted a Traditional Chinese line despite
preserving every digit. Passing 200 dpi reduced its TXT edits from 67 to 11.
For Chinese TXT, prefer RapidOCR. The [user guide](GUIA-DE-USO.md#chinese-spanish-and-english)
lists the new language options and model setup.

Ghostscript read back all four Tesseract searchable PDFs. Spanish had one
edit and English had none. Chinese PDF extraction added spaces and produced
65 edits for Simplified and 63 for Traditional. Excluding all whitespace,
the counts were 9 and 11. In Simplified Chinese, the registration number
moved before its label. FileX now warns about changes to text order even
when digit order is stable. The Traditional Chinese omission already occurred
in recognition, so comparing the PDF with Tesseract's own words cannot catch it.
Manual review remains necessary. Vertical text, handwriting and independent
Chinese scans remain open.

To repeat the TXT checks, start with an unused sample directory. The generator
uses Pillow and the Windows fonts Arial, Microsoft YaHei and Microsoft JhengHei.
The measurement command requires Ghostscript for the local profile control.
It includes `huella_perfil` for each successful reading and accepts other
engines and `--dispositivo cuda`.

```powershell
.\.venv-ocr\Scripts\python.exe scripts\validar_idiomas_ocr.py --preparar .filex-cache\idiomas-nuevos
.\.venv-motores\python.exe scripts\validar_idiomas_ocr.py --medir .filex-cache\idiomas-nuevos --motor rapidocr --dispositivo cpu
```

- [x] **Independent historical pages.** Of 18 [FoNDUE pages](PLAN-OCR-GPU.md#c2--historical-fondue-broadsheets)
  with reviewed transcripts, 14 were Spanish and four Catalan. Across 72 CPU
  reads, mean page character error rates were 21.44% for Tesseract, 45.78% for
  RapidOCR, 46.75% for PaddleOCR, and 70.50% for EasyOCR. RapidOCR made fewer
  edits to digit sequences. The reference contained only 17 groups.
- [x] **Historical tables.** The [census evaluation](PLAN-OCR-GPU.md#round-6--numbers-and-reading-order-in-two-historical-tables)
  checked 168 amounts. RapidOCR preserved 2 of 12 population rows and 10 of 12
  density rows. Tesseract preserved no complete rows in these crops. Sorting boxes
  increased correct population rows to nine without changing the density count.
  The [row experiment](scripts/ensayar_filas_ocr.py) still needs independent data.
- [x] **Digital inventories.** On [two Spanish inventories](PLAN-OCR-GPU.md#round-7--spanish-inventories-and-two-column-prose),
  RapidOCR on CPU preserved 89 of 101 rows and 796 of 808 cells in order. All
  twelve discrepancies involved descriptions. Row ordering tied on inventories
  and disrupted two-column prose.
- [x] **Scanned inventory.** In the first 13 rows of the
  [livestock inventory](PLAN-OCR-GPU.md#round-8--scanned-inventory-and-prose-reading-order),
  RapidOCR retained all 117 positions, 91 checked fields, and 13 gaps.
  Descriptions and units were assessed only by position. Row ordering reduced
  correct prose positions from 16 to nine. Keep the standard order for prose.
  [Round 9](PLAN-OCR-GPU.md#round-9--split-numbers-multiline-labels-and-gaps-between-codes)
  added split numbers, multiline labels, and internal gaps.
- [x] **PDF handling.** Page selection retains original numbering. Resource
  checks precede rendering. Native text survived around a scanned page.
  `--completar-texto` combines native and recognized lines. The searchable PDF
  evaluation covered two synthetic pages and one inventory page at three
  resolutions. Review the [synthetic benchmark](PLAN-OCR-GPU.md#synthetic-benchmark-of-240-pages)
  separately from real samples.
- [x] **Interfaces.** CLI, MCP, and package versions agree. The offline wheel
  installation passed. MCP and the folder watcher require a new OCR destination.
  Tesseract discovery skips relative paths. See the [changelog](CHANGELOG.md).

### Earlier measurements

The [initial release](https://github.com/edicius2002/FileX/tree/v0.1.0) and the
following stabilization work used 232 entries. Keep these distinct from the
233-entry catalog introduced with EPUB to PPTX.

| Snapshot | Complete | Partial | Warnings | Skipped |
| --- | ---: | ---: | ---: | ---: |
| 0.1.0 | 167 | 53 | 7 | 5 |
| After [OCR and CUDA](https://github.com/edicius2002/FileX/pull/36) and [verification updates](https://github.com/edicius2002/FileX/pull/37) | 218 | 5 | 4 | 5 |
| Round 11 | 228 | 0 | 0 | 5 |

The intermediate baseline at `30a5627` had 650 Windows passes and six skips.
The 232-entry retest completed 20 image, 24 document, and four AVI checks
that had been partial. Three Pandoc page-count warnings were resolved.
The [probe files](filex/sondeo/) contained 172 entries at that point. Reimporting
into another empty cache on the same machine reused all results. For current
maintenance, see [refreshing probes](GUIA-DE-USO.md#refresh-packaged-reference-probes).

Ten PCM comparisons covered five containers to WAV and FLAC. Four AVI outputs
decoded 48 frames and two tones in the expected order. The PDF counter matched
Ghostscript on three one-page files and one six-page Pandoc file. These checks
cannot establish every pixel or page layout.

On Windows x64 with Python 3.11.18 and FFmpeg 8.1.2,
`python -m unittest pruebas.test_rutas_portables.FidelidadAudio` checked a
two-second, 48 kHz MP4 with two tracks and the second marked as default. All four
WAV and FLAC comparisons matched direct PCM from the first track, with and
without certification. `python ci/paquete.py --sin-red` checked the CLI version,
adapter registry, and five wheel probe files.

On 22 December, with the LFS corpus, Docker, and all six engines, 555 of 561
Windows tests passed and six were skipped. There were 299 subtests. The package
check ran concurrently. Exclusions covered three reference GPU checks, a missing
rendering route, a missing raster, and the optional GPU worker. In an offline
`filex-c13` container on Python 3.13.14 without AnyIO or Windows components,
114 of 145 targeted tests passed and 31 were skipped. See [PR #34](https://github.com/edicius2002/FileX/pull/34/checks).

At commit `474227b`, the Windows Python 3.12.10 and FFmpeg 8.1.2 sweep isolated
85 direct FFmpeg pairs using `Grafo([arista])`, `FileX.convertir()`, and
`ffprobe` on corpus files and [reference derivatives](bench/salidas-acuerdo-y-cruce/_preparar_fuentes_r7.py).
It returned 78 passes, four partial AVI checks, and three FLAC warnings.
All 20 video-to-video conversions retained both audio tracks. The other five
engines were unavailable. The planner's MP4 through MP3 to WAV route changed
440,159 of 441,354 PCM16 samples on the first track. The direct route changed
none. This explains why route planning and individual engines need separate tests.

The September inventory had five failed cases. MKV and MOV to M4A subsequently
passed the sweep and need more durations and sample rates. Keep the LibreOffice
DOCX-to-TXT and EPUB-to-PDF exclusions and the Calibre EPUB-to-HTML exclusion.
The [expanded research catalog](bench/aristas-escribibles.md) left 62,557 of
133,717 combinations undetermined. Its population differs from the product catalog.

## 3. Historical inventory status

The [inventory](ESTADO-Y-REPARTO.md) has 132 rows, including 121 closed, six
historical, three open, and two partial. Use `python -X utf8 ci/integridad.py`
to check the count. The product priorities above include additional validation.

| ID | Status | Next step or decision |
| --- | --- | --- |
| N40 | Partial | Repeat the copy and replacement tests on native Linux. |
| C51 | Closed in Round 10 | Distribute the [digest-pinned recipe](docker/Dockerfile.c13). Recertify each changed image ID. |
| C28 | Partial | The recipe includes the tested `msgconvert` dependency. Test a real MSG file and evaluate another FFmpeg build for the ten missing encoders. |
| C36 | Partial | [Round 12](bench/ronda-12.md) observed `roots/list_changed` with the SDK. Test another model and the original interactive client. |
| C7 | Deferred | Evaluate demand using actual production usage. |

For C51, rebuilding packages with `--no-cache` under a different tag retained
the pinned base, the reference image, and 156 native results. The 77 document
entries retained their verdicts. The 41 probes for the alternative image were
refreshed outside the package. N40 remains a separate limitation.

## 4. External validation

Removing a credential from Git history did not rotate it in the research container.
If the old SnapOtter installation still runs, verify rotation and review access
to any copies made before cleanup. Both rotation and the existence of earlier
copies remain unconfirmed. Preserve the evidence described in
[CONTRIBUTING.md](CONTRIBUTING.md).
