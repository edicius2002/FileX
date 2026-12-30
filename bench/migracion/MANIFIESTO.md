# FileX migration reference · 28 December 2026

## Scope

A1 uses the Python sources from `8da7911` (0.3.0rc4). The working branch started this measurement at `d94e69e`, with identical `filex/`, launcher and Python packaging files. No candidate backend was enabled. The public baseline consists of [nine fixtures](../../contracts/v1/casos.json), [12 normalized observations](../../contracts/v1/windows.json), their [schema](../../contracts/v1/referencia.schema.json), [direct evidence](directas.csv) and [chain evidence](encadenadas.csv).

Windows x64, CPython 3.11.18, 24 logical CPUs (Intel family 6 model 183), RTX 5060 Laptop with 5,382 MiB free at the second inventory. The suite and audits overlapped. No model weights were loaded for the route audit, which used `--sin-ocr`. GPU certification was outside this run. The container host reported Docker 29.7.2 and image `filex-c13` at `sha256:3def4d4b40713da27a9e98137a0dce169231c1663413042b3752cdcc62e6080f`. It provided LibreOffice, Pandoc and Calibre. The native builds were ImageMagick 7.1.2-38, Ghostscript 10.08.0 and FFmpeg 8.1.2-full_build-www.gyan.dev.

The first inventory saw three engines. A subsequent Docker inspection confirmed both tag spellings resolve to the same image. Certification and both audit reports used all six engines. A separate inventory before certification chose 214 direct pairs and 265 chains. Preserve the same certification cache throughout a run, since the active graph changes with the available evidence.

## Results

| Measurement | Outcome |
| --- | --- |
| Original Python suite | 1,282 discovered, 1,236 passed, 46 skipped, zero failures in 589.848 s |
| Installed package | New virtual environment, CLI and five bundled probes verified. 235 entries each in local certification, import and cache reuse |
| Direct entries by engine | 227 OK, three partial DOCX to PDF checks, five documented skips. Verdicts and coverage match the RC2 fixture table |
| Selected direct routes | 218 distinct pairs, 217 OK and one partial DOCX to PDF conversion through LibreOffice |
| Native chains | 40 executed, 29 OK, 11 warnings. 35 content matches and five single-frame checks |
| Document chains | 221 executed, 194 OK, 27 warnings. 214 content matches and seven single-page checks |
| Graph | 35 extensions, 1,225 ordered pairs, 35 identical, 711 unreachable, 479 reachable |

The five skipped engine entries are two identical-format operations and three exclusions by adapters. None was the selected implementation of a direct route. The suite skipped cases with unavailable optional OCR, imaging, GPU, platform or container prerequisites. The separate six-engine package check used Python 3.13 and `--sin-red --certificar`. The suite was collected before adding the migration tests. Run those separately below.

The strict chain summarizer found no missing content references and no failed steps. A single-page or single-frame comparison only covers the exported subset. Compared with [the original RC2 rows](../comparativa-2026/rutas_rc2.csv), 14 routes changed steps. AZW3 and MOBI to GIF now pass through PNG and report P1. Both warnings are part of this reference. The EPUB and Markdown to PNG checks match the follow-up in [the RC2 audit](../comparativa-2026/cierre_rc2.md).

The first normalization test failed on the missing harness. The first live MCP capture exposed an incorrect client attribute. After changing the harness to read `is_error` with MCP 2.4.0, two independent captures matched exactly. The client emitted a roots deprecation warning. No production MCP code changed. PNG16 deliberately uses a single-row fixture and records G4. The mixed PDF test checks the first-page warning during rasterization. OCR page preservation remains a C3 test. The occupied output test holds the existing destination lock while the CLI runs.

## Reproduction

Use a fresh checkout with Git LFS originals and a prepared engine environment. The 39 LFS paths were materialized and the pointer check passed. Install the optional MCP 2.4.0 SDK and jsonschema for live capture. Generate D1, G1 and O3 in an empty fixture directory using [entradas.py](../comparativa-2026/entradas.py) and its documented dependencies. The runner creates the mono WAV, 16-bit PNG and truncated PNG itself. The other inputs are the public alpha PNG and two-track MKV. Recreated documents can differ in metadata. Inspect differences before accepting a new baseline.

Run in PowerShell from the repository root with the prepared Python interpreter first on PATH. Keep the build identifier reported by each engine constant across the three route reports. A new directory is required for every capture.

```powershell
$run = Join-Path (Get-Location) ".filex-cache/reference-$([guid]::NewGuid())"
New-Item -ItemType Directory -Path $run
$env:FILEX_CACHE_DIR = Join-Path $run 'cache'
$env:MAGICK_OCL_DEVICE = 'OFF'
$env:PYTHONUTF8 = '1'
$env:PYTHONHASHSEED = '0'
$env:FILEX_IMAGEN_DOC = 'filex-c13:latest'
git status --short --branch
git rev-parse HEAD
git lfs fsck --pointers HEAD
python -m filex motores --json
python -X utf8 ci/integridad.py
python -X utf8 -m unittest discover -s pruebas -v
python -X utf8 -m unittest discover -s pruebas -p "test_migracion*.py" -v
python -X utf8 ci/paquete.py --certificar
python -m filex certificar --repetir --timeout 210 --exportar "$run/directas-base.json"
python scripts/matriz_rutas.py --instalacion --salida "$run/plan-base.json"
python scripts/matriz_rutas.py --grupo B3 --ejecutar --auditar --sin-ocr --salida "$run/B3.json"
python scripts/matriz_rutas.py --grupo A3 --ejecutar --auditar --sin-ocr --salida "$run/A3.json"
python -m bench.migracion.directas "$run/plan-base.json" "$run/directas-base.json" --salida "$run/directas.csv"
python bench/comparativa-2026/resumir_rutas.py "$run/plan-base.json" "$run/A3.json" "$run/B3.json" --exigir-referencia --salida "$run/encadenadas.csv"
git diff --no-index -- bench/migracion/directas.csv "$run/directas.csv"
git diff --no-index -- bench/migracion/encadenadas.csv "$run/encadenadas.csv"
python -m bench.migracion.referencia --salida "$run/capture" --comparar contracts/v1/windows.json
python -m bench.migracion.validar --captura "$run/capture/casos.json"
```

Review each exit code. Only host latency, ephemeral job identifiers and known output prefixes are normalized. A change to a warning, observed value, step sequence, publication status or coverage remains visible. Keep full reports, caches, raw logs, binary outputs and personal paths out of Git.

## Capture provenance added in R2

The [reference runner](referencia.py) now writes `<case>/<interface>/procedencia.json` inside each new capture. These local files accompany the unchanged `casos.json` format. [The recorder](procedencia.py) observes the discovery used to create the graph in the actual process, including the CLI, watcher and MCP subprocesses. Each available engine records its build, binary hash or Docker image ID, adapter and common code fingerprints, ordered edges, costs, states and any local or imported profile verdicts. It excludes executable paths, profile notes and file contents. Discovery or recording failures invalidate the observation. Hashing binaries adds work, so use the [separate timing tools](rapido.md) for performance comparisons.

Set the hash seed before starting Python so that HTTP and subprocesses use the same seed. The tagged spelling above reproduced all 12 Windows observations in [R2](../../docs/migracion/ronda-2.md). Check the recorded image and `sondeo.build_distinto` even when the configured name matches, since discovery can fall back to another image. Older captures lack these records.
