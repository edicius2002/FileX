# Changelog

This project follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
The package version is defined in [pyproject.toml](pyproject.toml).

## Unreleased

- Run the desktop backend from the Python installation selected by the host. The Windows launcher also supports a separate local FileX directory and a startup check.
- Check MCP upgrades and rollbacks with private job records and verify A1 responses against engine inventories.

## 0.3.0rc4 (local release candidate)

- Run CLI image batches with up to four workers and preserve input indices on failures. Sequential processing remains the default.
- Choose a video compression profile for H.264, HEVC or AV1. Check the encoder and applied CQ or CRF in the result.
- Detect low-byte transparency in 16-bit PNGs and warn about missing pages after explicit DOCX section breaks.
- Refresh the bundled probes for the revised verifier. See the [local comparison](bench/comparativa-2026/rc4.md) for the measured limits.

## 0.3.0rc3 (local release candidate)

- Convert batches with `filex lote` from arguments or standard input, reusing one engine registry.
- Reuse the measured verifier fingerprint on matching CPython 3.11.18 installations. Changed sources or runtimes use the normal AST calculation.
- Report the selected video encoder and CPU fallback reason in conversion results. When FFmpeg reports an NVENC API mismatch, retain the required and available versions.

## 0.3.0rc2 (local release candidate)

- Limit single-conversion CLI discovery to engines reachable from the input.
- Explain how to keep pages, animation frames and full-size images when a single output loses them.
- Compare two PDF renders locally with the optional `python -m filex.visual` command.
- Convert editable ODP presentations to PPTX and reject missing slides. Refresh 175 reference probes.

## 0.3.0rc1 (local release candidate)

- HTTP and MCP accept `todas_las_paginas` for verified page exports and `reintentos` for transient batch failures.
- PDF tree validation now accepts supported files up to 32 MiB. DOCX pagination checks include hyperlinks and static content controls.
- The CLI builds a smaller parser for conversions and page exports. Other commands retain the full command list.
- Export PDF, PPTX and ODP pages as numbered PNG or JPEG files with `exportar-paginas`. LibreOffice now provides the ODP to PDF route.
- HTTP and MCP batch results identify failed inputs by one-based index and reason, with 20 failures per page.
- Direct PPTX to PNG warnings account for Ghostscript availability. DOCX to PDF checks now flag page counts below the minimum implied by explicit page breaks and report partial coverage when pagination cannot be checked.

## [0.2.0](https://github.com/edicius2002/FileX/releases/tag/v0.2.0) · 2026-12-23

### Added

- Experimental OCR for PNG, JPEG, and PDF files. The CLI publishes text atomically
  and reports per-page metadata. RapidOCR, EasyOCR, and PaddleOCR support CPU and
  CUDA. Tesseract runs on CPU.
- The MCP `ocr` tool returns a job identifier. The folder watcher accepts `--ocr`.
  Both store recognized text in the destination and return metadata only.
- Searchable PDF output with Tesseract. Before publication, FileX compares
  the characters recognized on each page with the text Ghostscript reads back.
  See [verification scope](bench/ronda-12.md).
- PDF OCR checks page dimensions before rasterization and preserves native text
  by page. `--paginas 3` and `--paginas 2-4` preserve the original page numbers.
  Use `--forzar-ocr` to reread pages and `--perfil-local` to check the local engine.
- For text output, `--completar-texto` combines native text and OCR on the same page.
  `--por-filas` enables experimental row ordering for tables. RapidOCR, PaddleOCR,
  and EasyOCR can read two columns top to bottom when they detect stable margins.
- Optional Windows setup, a reproducible corpus comparison, and per-stage CUDA
  checks with ONNX Runtime. The synthetic benchmark measures characters, words,
  numbers, and column order on 240 pages. A separate CPU evaluation covers
  18 historical FoNDUE pages with reviewed transcriptions.
- Direct EPUB-to-PPTX conversion with Pandoc and Lua. The filter validates internal
  images before writing slides. The planner considers duplicate titles and authors
  and the risk of losing image references through Calibre EPUB or Markdown.
- Page selection with `pagina` in Ghostscript routes and frame selection with
  `fotograma`. BMP through PDF defaults to page one and warns when the page count
  exceeds one or remains uncertain.
- A reproducible route matrix for the catalog and local installation, with optional
  temporary samples and per-step verdicts. A Linux test image includes ImageMagick
  plugins for SVG input and AVIF output.
- Additional checks for BMP, ICO, GIF, AVI audio and video, packaged document text,
  and compressed pages in Pandoc PDFs. The PDF reader handles incremental revisions
  with compressed generation-zero cross-reference streams and hybrid references
  using a classic table and supplemental `/XRefStm`. The AVI reader recognizes
  OpenDML DIB24 indexes.

### Changed

- EPUB, MOBI6, and AZW3 checks compare body text, authors, titles, and image
  descriptions in supported small books. The MOBI6 writer preserves descriptions
  per occurrence. Illustrated books may receive partial coverage without a visual
  comparison. Routes through Pandoc EPUB also check text and navigation.
- The planner favors packaged resources for AZW3 and MOBI to ODT, avoiding
  duplicated metadata through HTML. D9 compares simple Markdown tables with PPTX
  cells and checks slide identifiers against DOCX, ODT, or EPUB anchors.
- Direct PPTX-to-PNG conversion warns about multiple slides, including hidden ones,
  or an uncertain slide count. Animated GIF to JPEG warns about a single-frame
  result. GIF to PDF or TIFF composites each frame before writing the page.
  PDF-to-ICO routes favor TIFF to retain pages.
- ICO output preserves aspect ratio within 256 × 256 pixels and reports reductions.
  FileX checks GIF frame counts, TIFF page counts, and consistency between ICO
  directory entries and embedded DIB or PNG dimensions.
- Warnings take precedence over partial checks regardless of step order.
- The NVENC probe distinguishes memory pressure and initialization failures.
  Transient failures allow a GPU retry on the next job.
- All 173 packaged probes were refreshed. The interim result of 223 complete checks
  and five partial Calibre checks reached **228 complete and five skipped out of 233**
  in [Round 11](bench/ronda-11.md). EPUB-to-PPTX output can still warn about
  visible captions.

### Fixed

- Concurrent probes share the verification fingerprint and engine registry only
  after they are complete. Tesseract discovery ignores relative search paths.
- FileX checks confined document inputs against the private copy before Docker
  starts and rejects changes detected during copying.
- Corrected AVI timing padding, route choices that risk precision or transparency,
  and cleanup of temporary files on Windows.
- A6 compares the first audio track's bit depth between lossless codecs.
  Four false warnings for AAC and Opus conversion to FLAC were removed.

## [0.1.0](https://github.com/edicius2002/FileX/tree/v0.1.0) · 2026-12-22

### Local certification and portability

- `filex certificar` tests direct conversions on locally generated samples. Repeat
  measurements, filter by engine, and transfer compatible trusted reports. Use
  `filex motores --json` to inspect local coverage. See the [user guide](GUIA-DE-USO.md).
- Import validates the fields and coverage of each measurement. Commands using
  `--raiz` distinguish the root from filenames. Windows recognizes short 8.3 root
  names. The launcher loads the checkout package even when a document directory
  contains a file with the same name.
- Audio extraction selects the first track. A test compares decoded PCM in WAV
  and FLAC with and without certification when another track is marked as default.
- Linux and Windows discover the full suite and test installation outside the
  repository. MCP session tests use AnyIO. The Windows x64 setup script is
  `preparar-filex.ps1`. The package includes five probe files.
- CPU fallback after insufficient VRAM no longer requests GPU access for output
  metadata. SVT-AV1 uses constant bitrate when a bitrate is requested.
  All 85 direct pairs were retested and 70 FFmpeg probes updated.
- Audio extraction avoids unnecessary lossy steps. Destination enumeration follows
  planner constraints.
- For an input with a validated descriptor, the core prepares a private copy for
  the container. A real Pandoc run tested a simulated mismatch between the file
  path and the open descriptor.
- Documentation separates historical measurements from local results and updates
  [project priorities](PENDIENTE.md).

### Initial research completion · 2026-09-04

- Added the [Windows workflow](.github/workflows/windows-tests.yml) and documented
  [Docker image limitations](bench/contenedor-publicable.md).
- Fixed a symbolic link race in native engines. The [confinement report](bench/toctou-fd.md)
  describes the remaining container boundary.
- The [September reference suite](bench/raices-mixtas.md), section 8, recorded
  501 passes, three skips, zero failures, and 179 subtests. It documents the
  interpreter, environment, omissions, and machine load.

## Development history · 2026-08-20 to 2026-09-03

The repository began with commit `f0a0858`. Section 7 of the
[implementation plan](PLAN-ORQUESTADOR.md) records the milestone dates.

### Added

Commit `907de96` on 28 August completed the seven planned milestones.

1. **Engine registry, graph, and CLI** (22 August, commit `6e66406`). Added a
   directed graph with per-edge costs and the `convertir`, `motores`, `plan`, and
   `destinos` commands. FFmpeg and ImageMagick covered approximately 75% of formats.
   Two-step planning explained why rendering was disfavored for text-capable targets.
2. **NVENC probing and fallback** (28 August, commit `c980927`). HEVC used
   `hevc_nvenc` by default. Unavailable `av1_nvenc` fell back to `libsvtav1`
   and recorded `filex.degradado_de` in the output.
3. **Verification contract** (22 August, commit `c2f6a59`). Five checks inside
   conversion covered signatures, streams, properties, requested results, and
   unexpected writes. They caught three failures reproduced from other tools.
4. **MCP** (22 August, commit `c2f6a59`). The original five tools used the CLI
   engine registry and a default-deny path allowlist.
5. **Document container** (22 August, commit `0c35af2`). The `filex-c13` image
   used LibreOffice, Pandoc, and Calibre for DOCX, XLSX, PPTX, ODT, and EPUB to PDF
   with a timeout inside the container.
6. **OCR and transcription worker** (28 August, commit `2a939ef`). A persistent
   Python process managed VRAM with LRU eviction, expiration, and per-page admission
   estimates. Tests of faster-whisper and Docling with RapidOCR motivated a worker
   per engine and device after two models in one process caused silent termination.
7. **Folder watcher and local HTTP API** (23 August, commit `5ff449a`). All four
   interfaces shared a core. Structural tests guard against duplicate path
   resolution and engine invocation.

Repeated `--raiz` options allow multiple roots. With confinement enabled, missing
and forbidden paths share one error message. Commit `62ba538` on 1 September
introduced integrity and Linux workflows. Nine checks cover live commit references,
inventory totals, one status marker per row, continuous pitfall numbering, report
registration, manifests, secret detection, binary files outside LFS, and stale
work-in-progress headings.

### Changed

- Commit `710d4ab` on 31 August moved the corpus to Git LFS. Public release
  preparation removed a local research credential from 65 revisions with
  `git filter-repo --replace-text` and recovered 598 MB from retired environments.
- Commit `42f090d` on 2 September recorded the interpreter used for code
  fingerprints. Previously, changing Python versions invalidated 215 stamped edges.
- The project selected a self-hosted runner for GPU, NTFS, and local containers,
  with manual approval for external pull requests. Runner registration remains
  outside the repository.

### Fixed

The verification contract detected a misleading extension, a missing audio track
from a two-track MKV, and an unreported reduction from 16 to 8 bits. The original
ConvertX and SnapOtter operations had reported success.

## Evidence and corrections

Use `git log --oneline` and the reports cited in section 7 of the
[implementation plan](PLAN-ORQUESTADOR.md) to check milestones and measurements.
If a summary conflicts with a benchmark, report the discrepancy and use the
underlying evidence in `bench/` as the reference.
