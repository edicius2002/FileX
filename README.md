# FileX

[![Integrity](https://github.com/edicius2002/FileX/actions/workflows/integridad.yml/badge.svg?branch=main)](https://github.com/edicius2002/FileX/actions/workflows/integridad.yml)
[![Linux](https://github.com/edicius2002/FileX/actions/workflows/suite.yml/badge.svg?branch=main)](https://github.com/edicius2002/FileX/actions/workflows/suite.yml)
[![Windows](https://github.com/edicius2002/FileX/actions/workflows/windows-tests.yml/badge.svg?branch=main)](https://github.com/edicius2002/FileX/actions/workflows/windows-tests.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**FileX converts files locally and checks what survived the conversion.** It detects installed
engines, plans a direct or multi-step route, and verifies the output of each step. For example,
when converting MKV to MP4, FileX compares the input and output tracks to detect missing audio.

[Get started](#quick-start) · [User guide](GUIA-DE-USO.md) · [Release notes](CHANGELOG.md) · [Known limitations](PENDIENTE.md) · [Contributing](CONTRIBUTING.md)

This checkout contains the local **0.3.0rc4** release candidate. The published
[0.2.0 release](https://github.com/edicius2002/FileX/releases/tag/v0.2.0) predates these changes. FileX is intended for
**trusted local files**. Available conversions and verification coverage depend on the engines,
their versions, and the source file. Review warnings before automating a workflow.

## Quick start

Use Python 3.11 or later and install at least one engine. The core CLI uses the Python
standard library. For this example, put FFmpeg on your `PATH` and place a file named
`input.mkv` in the repository root. Choose a new output filename.

```sh
git clone https://github.com/edicius2002/FileX.git
cd FileX
python -m filex motores
python -m filex destinos mkv
python -m filex plan input.mkv output.mp4
python -m filex --raiz . convertir input.mkv output.mp4 --json
```

The CLI uses Spanish command names. `motores` lists engines, `destinos` lists reachable
formats, `plan` previews a route, and `convertir` runs it. `--raiz .` limits file access
to the current directory. Without this option the CLI has no directory allowlist.

For a group of images, create an empty output folder and use one process
for the entire batch. With ImageMagick available, run the following.

```sh
mkdir converted
python -m filex --raiz . lote webp converted first.png second.png --json
```

The [batch guide](GUIA-DE-USO.md#batch-conversion) covers lists read from
standard input, optional parallel workers, retries and failure indices.
For video, see the [compression profiles](GUIA-DE-USO.md#video-compression-profiles)
and [local comparison](bench/comparativa-2026/rc4.md).

From this checkout, `python -m filex --raiz . exportar-paginas slides.pptx images --json`
creates a new folder of numbered PNG files with a verification report for each slide.
See [engine requirements and limits](GUIA-DE-USO.md#export-all-pages).

### Windows setup

On Windows x64 with Miniconda and Docker running, use PowerShell to prepare the engines,
certify the installation, and save the report for reuse.

```powershell
.\preparar-filex.ps1 -Documentos -Exportar dist\filex-certificacion.json
.\filex.ps1 motores
.\filex.ps1 --raiz . convertir input.mkv output.mp4
```

Omit `-Documentos` to skip building the Docker image. The script creates `.venv-motores`.
The [user guide](GUIA-DE-USO.md) covers downloads, PowerShell execution policies, manual
installation, and importing reports.

## Choose an engine

| Task | Engine | Deployment |
| --- | --- | --- |
| Audio, video, and video-to-GIF conversion | FFmpeg | Local executable |
| Images and image-to-PDF conversion | ImageMagick 7 | Local executable |
| PDF pages to images | Ghostscript | Local executable |
| Documents, slides, and spreadsheets | LibreOffice | Docker |
| Structured text and document conversion | Pandoc | Docker |
| E-books | Calibre | Docker |

Missing engines are excluded from route planning. Use `python -m filex motores --json`
to check the current installation. To extract a single frame, run
`python -m filex --raiz . convertir input.mp4 frame.png --fotograma 24`.
Frame numbers start at 1. When extracting audio, FileX selects the first audio track,
even if the container marks a different track as the default.

## Verify a result

Certification is optional. Run `python -m filex certificar --motor ffmpeg` for one engine
or `python -m filex certificar --repetir --json` to repeat the local checks. FileX can
reuse compatible measurements and still verifies each file you convert.

Read `veredicto` in the JSON result and inspect each step before accepting an output.

| Verdict | Interpretation |
| --- | --- |
| `ok` | The output passed all applicable checks for this operation. |
| `ok_parcial` | Some properties could not be checked. Review the reported coverage. |
| `aviso` | A check found an issue, such as a reduction to one frame. Review the output. |
| `fallo` | The operation failed. Inspect the reason before retrying. |

Both `aviso` and `ok_parcial` can return exit code 0. For strict automation, check
the verdict alongside the process exit code.

## Interfaces and OCR

Use the CLI for individual jobs, the [MCP server](filex/mcp.py) for agent tools, the
[folder watcher](filex/watcher.py) for incoming files, or the [local HTTP API](filex/api.py)
for application integration.

**Experimental OCR** is available from a source checkout through the CLI, MCP, and folder
watcher. Recognize text in PNG, JPEG, and scanned PDF files with RapidOCR, PaddleOCR, or
EasyOCR on CPU or supported NVIDIA CUDA installations. Tesseract runs on CPU and can
produce searchable PDFs. PDF inputs are rasterized in grayscale for searchable output.
Check figures, reading order, and selection against the original.

[OCR setup](GUIA-DE-USO.md#6-experimental-ocr) · [Performance and quality](PLAN-OCR-GPU.md) · [Integration checks](bench/ronda-12.md)

## Measured coverage

On 26 December 2026, [Round 13](bench/ronda-13.md) repeated the [Round 11](bench/ronda-11.md)
checks with all six engines on Windows x64 and Python 3.11. Each direct conversion used a sample and the installation's default
parameters. Multi-step routes were evaluated separately. OCR has its own checks.

| Evaluation | Total | Passed | Partial | Warnings | Skipped | Failed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct conversions | 233 | 228 | 0 | 0 | 5 | 0 |
| Document routes | 203 | 177 | 0 | 26 | 0 | 0 |
| Native engine routes | 40 | 29 | 0 | 11 | 0 | 0 |
| **All multi-step routes** | **243** | **206** | **0** | **37** | **0** | **0** |

The 37 warnings cover 19 ICO reductions, 13 single-page outputs, and five single-frame
JPEG outputs. The five direct skips include PDF to PDF, EPUB to EPUB, and three operations
blocked by the adapters. Direct counts include overlapping engine capabilities.

The [follow-up checks](bench/comparativa-2026/seguimiento.md) added ODP to PDF and
tested 234 direct conversions. The [editable presentation route](bench/comparativa-2026/editable.md)
adds ODP to PPTX, bringing the direct count to 235. The checkout includes
[175 reference probes](filex/sondeo/).
The remaining 60 entries come from adapter tables. These measurements apply to the tested samples and environment.

For earlier measurements, see [benchmarks](BENCHMARKS.md), the [report index](BENCHMARKS.md#report-index),
and the [project history](ESTADO-Y-REPARTO.md). Reports distinguish **MEASURED** results
from **PENDING** work. Reproduction instructions accompany the evidence in each
`MANIFIESTO.md`. [Evidence exceptions](ci/evidencia-irreproducible.txt) identify results
that depend on changing external versions.

The research archive, engineering notes and historical plans include machine translations.
For details that depend on precise wording, consult the [Spanish snapshot](https://github.com/edicius2002/FileX/tree/fc9f4ed).
Historical figures may use a decimal comma. Commands, API names, test inputs and recorded
output keep their original spelling.

## Development

```sh
python ci/integridad.py
python -X utf8 -m unittest discover -s pruebas -v
python ci/paquete.py
```

The checks cover documentation integrity, test discovery, and installation into an
isolated environment. Some tests require Git LFS files (`git lfs pull`), optional
packages, Docker, or specific engines. GPU tests run separately on a self-hosted runner.
Report the interpreter, environment, skipped tests, and machine load with any test count.

[Contribution guidelines](CONTRIBUTING.md) · [Engineering notes and 129 documented pitfalls](CLAUDE.md) · [Roadmap](PLAN-RONDAS.md) · [Architecture](PLAN-ORQUESTADOR.md) · [Ecosystem research](ANALISIS-COMPLETO.md) · [Evaluated hypotheses](HUECOS.md)

## License

FileX is available under the [MIT License](LICENSE). External engines and the projects
covered by the research retain [their own licenses](analysis/00-licencias.md).
