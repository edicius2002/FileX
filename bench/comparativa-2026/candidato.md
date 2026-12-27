# FileX 0.3.0rc1 · Windows candidate checks

On 27 December 2026 the local working tree based on `9173d67` ran with
Python 3.11.18, FFmpeg 8.1.2, Ghostscript 10.08.0, ImageMagick 7.1.2-38
and the [document image](MANIFIESTO.md) `filex-c13@3def4d4b4071`.
These are local checks. The candidate has not been published.

## Conversion coverage

| Scope | Total | Full pass | Partial | Warning | Skipped | Failure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Direct entries by engine | 234 | 226 | 3 | 0 | 5 | 0 |
| Multi-step documents | 211 | 186 | 0 | 25 | 0 | 0 |
| Multi-step native engines | 40 | 29 | 0 | 11 | 0 | 0 |

The direct counts include overlapping engines. The [three partial checks and
five exclusions](seguimiento.md) were unchanged. The refreshed package
contains 174 reference measurements across five files. The verifier
fingerprint on Python 3.11 was `f7fcafdbbdf9485e`.

The final plan covers 35 extensions and 1,225 ordered pairs. It classified
35 as identical, 722 as unreachable, 217 as direct and 251 as multi-step.
After certification, HTML to ODT, HTML to RTF, Markdown to RTF and ODT to
HTML changed from multi-step to direct. The [per-route results](rutas_rc1.csv)
include only measurements whose steps match the final plan. The audit
repeated changed paths after the reference timings and local cache were ready.

| Warning by route | [Round 13](../ronda-13.md) | Candidate | What to do |
| --- | ---: | ---: | --- |
| ICO dimensions | 19 | 20 | Check icon sizes or retain the full raster in a larger image format. |
| Single page | 13 | 11 | Keep a document format for a full document. For PDF, PPTX and ODP use `exportar-paginas` for separate images. |
| Single JPEG frame | 5 | 5 | Keep video or animation to preserve the sequence. Use `--fotograma` for an explicit selection. |

The change from 37 to 36 warnings spans different catalogs. It cannot be
attributed to a single fix. Warnings remain visible even when the sample
only has one page. Across 251 routes, final property checks recorded 237
matches, six one-page outputs, five single-frame outputs and three PNGs
without a reference image. The latter were separately rendered and visually
inspected. Markdown and EPUB retained the title and sample sentence. EPUB
also showed an ISO timestamp above the title. TeX retained its expected
title. Visual inspection does not certify layout fidelity across inputs.

## Interfaces and performance

Both HTTP and MCP exported the two-slide fixture from PPTX and ODP to JPEG
and from PDF to PNG. ImageMagick decoded all 12 images. With two retries
enabled, both interfaces made zero extra attempts on a truncated PNG. A
temporarily locked WebP destination on Windows recovered on one retry.
Keeping the destination open exhausted both retries and preserved the other
successful output. The MCP catalog measured 1,991 tokens on this host.

The [integrated CLI profile](perfil_integrado.md) measured an 8.5% reduction
in median time from source. Precompiled performance changed by only 0.325 ms.
All 138 timed outputs passed their byte and alpha comparisons.

## Package and reproduction

The offline check built `filex-0.3.0rc1-py3-none-any.whl` with SHA-256
`10eb490a0fef2fa06cbf25baae6f06f618327ee11978e03463a202001d5ea18b`.
The installed CLI ran from a temporary environment outside the checkout.
It measured 234 entries, imported them in an independent cache and reused
all 234 with identical verdicts and coverage. The hash identifies this
specific local build. Archive timestamps may vary between builds.

From the root, set a fresh `FILEX_CACHE_DIR`, put the six engines on the
local path as in the [manifest](MANIFIESTO.md), and choose unused output
paths. The wheel check needs setuptools 77 or later and wheel installed.

```powershell
$env:PYTHONHASHSEED = "0"
$env:MAGICK_OCL_DEVICE = "OFF"
python ci/paquete.py --sin-red --certificar --guardar-en dist
python -m filex certificar --repetir --timeout 210 --exportar local.json
python scripts/matriz_rutas.py --instalacion --salida plan.json
python scripts/matriz_rutas.py --grupo A3 --ejecutar --auditar --sin-ocr --salida docs.json
python scripts/matriz_rutas.py --grupo B3 --ejecutar --auditar --sin-ocr --salida native.json
python bench/comparativa-2026/resumir_rutas.py plan.json docs.json native.json --salida rutas.csv
```

To split a group among workers, repeat `--origen` for each assigned source.
During the same run, use `--pendientes` with the earlier shard to repeat
changed or unsuccessful paths. Give the summarizer the new reports first
and supply the originals with `--previos`. Use fresh reports after changing
the source, engine builds, fixtures or verification policy.
