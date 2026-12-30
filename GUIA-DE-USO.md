# FileX user guide

For local desktop setup, Python selection and MCP rollback, see the
[Windows operations guide](docs/migracion/operacion.md).

For optional visual comparisons of two local PDF files, see the
[visual audit command, exit codes and limits](bench/comparativa-2026/visual.md).

## 1. Requirements

The command-line interface (CLI) requires Python 3.11 or later and at least one conversion engine. Install the engines you need. Run the checks below in the same terminal you plan to use for FileX.

| Task | Requirement | Check |
| --- | --- | --- |
| Audio and video | FFmpeg with the required codecs | `ffmpeg -version` |
| Images | ImageMagick 7 | `magick -version` |
| PDF rendering on Windows | Ghostscript | `gswin64c --version` |
| PDF rendering on Linux or macOS | Ghostscript | `gs --version` |
| Documents and e-books | Docker with the document image | `docker image inspect filex-c13` |

You can convert your own files without downloading the Git LFS corpus. FFmpeg can run on CPU. Optional features such as MCP and optical character recognition (OCR) require additional packages. This guide retains the Spanish command names, JSON keys, and sample paths accepted by FileX.

## 2. Run FileX from a checkout

```sh
git clone https://github.com/edicius2002/FileX.git
cd FileX
python --version
python -m filex --version
python -m filex motores
```

Replace `python` with `python3` or `py -3.12` if needed. Use the same interpreter for certification and conversion.

You can also install FileX in a virtual environment. An editable installation follows changes in your checkout.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\filex.exe motores
```

**Linux or macOS**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/filex motores
```

In the rest of this guide you can replace `python -m filex` with the installed `filex` executable.

### Install native engines with Conda

On Windows x64, run [preparar-filex.ps1](preparar-filex.ps1) from the repository root with Miniconda installed. The script uses the system FFmpeg if available or requests it from conda-forge. It downloads portable ImageMagick 7.1.2-38, checks its SHA-256 digest, and extracts it using `tar.exe`. You need `curl.exe` and a version of `tar.exe` with 7z support. The Conda build tested here lacked AVIF support, so [filex.ps1](filex.ps1) gives priority to the portable build.

```powershell
.\preparar-filex.ps1 -Documentos -Exportar dist\filex-certificacion.json
.\filex.ps1 plan entrada.mp4 salida.wav
```

If PowerShell blocks local scripts and your policy permits them, run the following commands from a trusted checkout. The execution policy applies only to the new process.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\preparar-filex.ps1 -Documentos -Exportar dist\filex-certificacion.json
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\filex.ps1 motores
```

On managed computers, follow the applicable policy. You can run `python -m filex` directly with the engines on your `PATH`. The setup script checks all three native engines. With `-Documentos` it also requires the three document engines.

To reuse a trusted report, copy it to the target computer and run `.\preparar-filex.ps1 -Documentos -Importar informe.json`. Setup retains successful local results, imports compatible measurements, and runs the remaining checks. `-Documentos` requires Docker and builds the image only if missing. Omit it to avoid that download. Each run checks available engines, including those in existing Docker images.

If FFmpeg is already on your `PATH`, you can install Python 3.11, ImageMagick, and Ghostscript in a project environment. In a Conda-enabled terminal at the repository root, run the first command once.

```sh
conda create --prefix ./.venv-motores --override-channels -c conda-forge python=3.11 pip setuptools wheel imagemagick ghostscript
conda activate ./.venv-motores
python -m filex motores
```

On Windows, the launcher detects `.venv-motores` at the repository root. You can use it without activating the environment in every new terminal.

```powershell
.\filex.ps1 motores
.\filex.ps1 certificar --motor ffmpeg
```

### Enable LibreOffice, Pandoc, and Calibre

Start Docker with Linux container support. If the document image is missing, build it from the repository root. The build may download several gigabytes.

```sh
docker build --platform linux/amd64 -f docker/Dockerfile.c13 -t filex-c13 docker/
python -m filex motores
```

FileX looks for local images in this order — `FILEX_IMAGEN_DOC`, `filex-c13`, then `ghcr.io/c4illin/convertx:latest`. A rebuild can produce a different image from the same recipe. The [reproducibility report](bench/contenedor-publicable.md) records a case that invalidated 40 historical probes. Repeat certification after rebuilding.

**Shared directories.** Docker resolves the input path again at mount time. When the core holds a validated file descriptor it creates a private copy for the container. In [N40](bench/toctou-fd.md), a real Pandoc run with a simulated mismatch between path and descriptor preserved the validated content. A live link replacement race still requires testing. Use trusted directories where other users cannot replace files or links during conversion.

## 3. Certify an installation and reuse results

Certification runs each engine directly on temporary samples generated on your machine. For FFmpeg, these include two-second videos with two audio tracks. Testing an engine in isolation prevents another route from masking its failure. Certification is optional, requires no Git LFS corpus, and uses its own temporary directory. Omit the global `--raiz` flag for this command.

```sh
python -m filex motores --json
python -m filex certificar --motor ffmpeg
python -m filex certificar --exportar informe.json
```

In the inventory, `estados` includes historical references and `certificacion` counts compatible results stored locally. The second command limits testing to FFmpeg. The third covers all available engines and exports UTF-8 JSON. **Choose a new report path. Export replaces an existing file.** Valid engine names are `ffmpeg`, `imagemagick`, `ghostscript`, `doc_libreoffice`, `doc_pandoc`, and `doc_calibre`.

FileX stores measurements in `%LOCALAPPDATA%\filex` on Windows and `$XDG_CACHE_HOME/filex` or `~/.cache/filex` elsewhere. Set `FILEX_CACHE_DIR` to use a private, writable directory. Later runs reuse compatible successes and retry failures. To repeat successful checks as well, or change the timeout per engine invocation, use the following options.

```sh
python -m filex certificar --motor ffmpeg --repetir --timeout 60
python -m filex certificar --json
```

### Transfer results to another machine

1. On the source machine, run `certificar --exportar informe.json`.
2. Install FileX and the engines on the target machine. Transfer the report through a trusted channel.
3. With FileX installed, run the following commands in the directory containing the report. If running from a checkout, adjust the report path.

```sh
python -m filex motores --json
python -m filex certificar --importar informe.json
python -m filex certificar
```

Import checks the platform, architecture, Python major and minor versions, engine build, and fingerprints of the code and executable or image. It validates the selected records before replacing local profiles for those engines. If only FFmpeg matches, use `certificar --motor ffmpeg --importar informe.json`. Import alone runs no conversions. The last command supplies missing measurements.

On different installations, use `python -m filex certificar --importar informe.json --completar`. This keeps local successes, imports compatible results, and tests missing, incompatible, or failed entries using locally available engines.

Check `evaluadas`, `reutilizadas`, and `resumen` for each engine in `certificar --json`. In `motores.ffmpeg.aristas["mkv>mp4"]`, for example, `importada` identifies the source and `fecha` records the test date. The planner applies compatible results on later runs. A `fallo` excludes an edge. An `error` retains its reference classification.

**Import reports only from trusted sources.** Matching fingerprints establish compatibility but cannot authenticate the author. Repeat the tests with `--repetir` after changes to permissions, drivers, codecs, or system settings. Keep local reports and caches out of Git.

### Interpret certification results

- Check skipped entries before quoting a total. Same-format operations and document conversions blocked by known failures are excluded.
- `error` can indicate a missing sample or timeout. `fallo` means the engine ran and FileX rejected the conversion. Read `motivo` for details.
- Exit code 0 allows warnings and partial checks. Code 1 indicates unavailable selected engines, missing successful results, execution failures, or file errors. Code 2 indicates incorrect usage or an invalid or incompatible report. Check `motores` for unavailable engines even when all available ones passed.
- Certification applies to the tested sample, engine, format, and settings. Run `convertir` on representative files too. Check multiple audio tracks and subtitles for video, and inspect text, pages, and images for documents.

### Refresh packaged reference probes

Maintainers should use Python 3.11, all six engines, an empty private `FILEX_CACHE_DIR`, and a new local report. Regular users can stop after local certification.

```sh
python -m filex certificar --repetir --exportar informe.json
python scripts/renovar_sondeos.py informe.json
python scripts/renovar_sondeos.py informe.json --escribir
python -X utf8 -m unittest pruebas.test_sondeo
```

Before running `--escribir`, review failures, warnings, and exclusions. The script checks environment compatibility and the local origin of selected measurements. Each invocation also runs Calibre's internal EPUB-to-EPUB step with a temporary sample. The CLI excludes same-format conversions. Only `--escribir` replaces the five JSON files under `filex/sondeo`. Review their 175 entries and keep the report outside Git. Changing the Docker image invalidates 43 document probes.

### Test native engines in a Linux container

With the local `filex-c13` document image available, run these PowerShell commands from the repository root to test ImageMagick, Ghostscript, and FFmpeg in a separate Linux image.

```powershell
docker build --platform linux/amd64 -f docker/Dockerfile.nativos -t filex-native:prueba docker/
docker run --rm --network none --cpus 1 --memory 512m --mount "type=bind,source=$PWD/filex,target=/app/filex,readonly" -w /app -e FILEX_CACHE_DIR=/tmp/cache -e MAGICK_OCL_DEVICE=OFF -e HOME=/tmp --entrypoint python3 filex-native:prueba -B -X utf8 -m filex certificar --repetir --json
```

For a different local tag, add `--build-arg BASE=filex-c13:etiqueta` at build time. Debian may update ImageMagick when installing plugins. Check `magick -list format` for AVIF write and SVG read support. This container has no Docker socket and certifies only the three native engines. Testing all six engines on an independent Linux installation remains pending.

## 4. Plan a route and convert files

### Audio and video
FileX extracts the first audio track in file order. For multilingual content, check that order before conversion. The track marked as default may be different.

For a video conversion, check `saltos[].video.codec_video_real` in CLI JSON or `video.codec_video_real` in the HTTP or MCP conversion summary. When FileX falls back to CPU, `video.degradado_motivo` explains why. If FFmpeg reports an NVENC API mismatch, the message includes the required and available versions and any reported minimum driver version. A memory or driver initialization failure during probing selects CPU for that job. FileX may retry NVENC on the next job. The GPU memory reserve can also trigger CPU fallback.

AV1 with NVENC uses 4:2:0 in the probe and the conversion. Both 8-bit and 10-bit input are supported. Conversion from 4:4:4 reduces chroma resolution. An encoder listed by FFmpeg may still fail to initialize with the installed driver. Run `python -m scripts.medir_nvenc informe.json` from the checkout to check your configuration. The four-sample report includes the actual encoder, pixel format, and decoded frame count. A successful run may have used CPU.

Use `python -m scripts.medir_nvenc informe.json --exigir-nvenc` to require
hardware in all four samples. The report includes the memory threshold,
encoder decision and reason for any CPU fallback.

#### Video compression profiles

Choose `calidad` to favor detail, `equilibrio` for the existing explicit
codec settings or `reduccion` to favor a smaller file. Set `codec_video`
to `h264`, `hevc` or `av1` and choose an MP4 or MKV target. A profile
cannot be combined with `crf`, `bitrate_video`, stream copying or frame
selection. No existing default changes when this option is omitted.

```sh
python -m filex --raiz . convertir input.mkv output.mp4 --params '{"codec_video":"hevc","perfil_video":"reduccion"}' --json
```

The example uses POSIX shell quoting. For PowerShell with the optional
Windows launcher, use the command below. Review `perfil_video`,
`calidad_constante` and `codec_video_real` in the JSON video object.
The number is CQ for NVENC and CRF for CPU encoders. Compare the
[measured file sizes and quality](bench/comparativa-2026/video_rc4.md)
within a single encoder. Actual savings depend on the source.

#### Optional Windows NVENC profile

The [Windows measurements and setup](bench/comparativa-2026/nvenc_windows.md)
use a local copy of FFmpeg 8.0.1 Full with NVENC API 13.0. The profile checks
both executable hashes and sets a 4,096 MiB free-memory threshold for this
process only. Use trusted local inputs. The standard CLI retains its existing
engine settings and 6,000 MiB default. Run these commands from the checkout.

```powershell
python -m scripts.nvenc_windows --comprobar nvenc.json
python -m scripts.nvenc_windows entrada.mkv salida.mp4 --codec hevc --perfil reduccion
```

The launcher checks the portable directory first. If missing, it looks
for the same verified pair of binaries in absolute PATH directories.
The conversion command accepts `h264`, `hevc` or `av1` and uses the current
directory as its allowed root unless you specify `--raiz`. Choose a new MP4
filename. FileX can select CPU if the hardware probe fails. Check the encoder
printed to standard error. Use the first command for a strict hardware test.

### Batch conversion

Create an empty output directory under an allowed root. Run one process for all inputs with a common target format.

```sh
mkdir converted
python -m filex --raiz . lote webp converted first.png second.png --json
```

For long lists, use `-` as the only input and supply one path per line on standard input. Each file keeps its base name. The CLI rejects duplicate or existing output names before processing. Batch publication also refuses to replace a file created by another writer during conversion. Mixed input formats trigger full engine discovery.

To process images concurrently, add `--trabajadores 2`, `3` or `4`. Each
input and the target must be PNG, JPG, BMP or WebP and each input format
must differ from the target. The default is one worker. Start with two,
then check elapsed time and memory on your files. More workers can slow
down a small batch.

Use `--reintentos 1` or `--reintentos 2` to retry transient failures. The default is zero retries. Check `convertidos`, `veredictos` and `fallos` in JSON. Failure indices start at 1 in input order. Successful outputs remain available if another input fails. Correct the failed inputs and submit only those entries to the same directory.

### Route selection

The planner prioritizes text preservation and avoiding losses before comparing execution times. It penalizes intermediate 16-bit WAV and FLAC files that may round samples, and PDF intermediates that could lose transparency or bit depth when rendered. Check the plan for remaining risks.

Routes have at most four steps. Animated GIFs produced from video cannot serve as intermediate files for PNG or BMP because ImageMagick would create one file per frame. A single-image GIF can be converted to PNG or BMP.

### Extract a frame
Use `--fotograma N` with MP4, MKV, MOV, WebM, AVI, or GIF. The index starts at 1 and counts decoded frames in the first video stream, excluding attached cover art. To preview and extract frame 24, run the following commands.

```console
filex plan entrada.mp4 captura.png --fotograma 24
filex convertir entrada.mp4 captura.png --fotograma 24
```

FFmpeg writes PNG directly. JPEG and BMP also require ImageMagick. JPEG accepts `calidad` and `fondo`. In the API or MCP, put `{"fotograma": 24}` in `parametros`. An out-of-range index fails the conversion and preserves any prior output. These routes require an explicit index and are measured separately from the default catalog.

For GIF to PDF or TIFF, FileX composites each frame before writing its page.

### Select a page or slide
Ghostscript produces one image when rendering PDF to JPEG or PNG. The same applies to BMP through PDF. Without a page number, FileX uses the first page and warns when the source has multiple pages or the count is uncertain. Convert PDF to TIFF to retain all pages. The planner prefers TIFF as an intermediate for ICO and BMP.

Use `--pagina N`, starting at 1. For PPTX or ODP to JPEG or PNG this selects a route through PDF, even when LibreOffice can export PNG directly. Direct PPTX-to-PNG export produces one image. FileX warns if the presentation contains multiple slides, including hidden slides, or if the count is unknown. It suggests `--pagina` only when the installed engines support that route. The index refers to the intermediate PDF, which may omit hidden slides.

```powershell
filex plan diapositivas.pptx segunda.jpg --pagina 2
filex convertir diapositivas.pptx segunda.jpg --pagina 2
filex convertir informe.pdf portada.png --pagina 1
```

In Python use `pagina`. Supply it in `parametros` for the service and MCP, or in `--params` for the CLI.

```python
fx.convertir("diapositivas.pptx", "segunda.jpg", {"pagina": 2})
fx.convertir("libro.mobi", "pagina.bmp", {"pagina": 2})
```

An invalid page or a route that does not render PDF through Ghostscript leaves any prior output intact. Choose either `--pagina` or `--fotograma`. For image-to-PDF conversions, `dpi` always means dots per inch, even if the original PNG uses pixels per centimeter.

### Export all pages

To keep slides editable, run `filex convertir original.odp returned.pptx`
with the LibreOffice engine. A missing slide fails verification, even when
its text was empty. Review the appearance separately for complex layouts.

For image exports, choose a new folder under an existing writable directory. Ghostscript renders the pages. For PPTX and ODP, FileX first creates one PDF using LibreOffice.

```sh
python -m filex --raiz . exportar-paginas diapositivas.pptx imagenes --json
python -m filex --raiz . exportar-paginas informe.pdf fotos --formato jpg
```

The first command writes `imagenes/pagina-001.png`, `imagenes/pagina-002.png` and so on. The JSON includes the intermediate PDF verdict, if applicable, and coverage and findings per page. In Python, use `fx.exportar_paginas("diapositivas.odp", "imagenes", formato="png")`. Inspect the returned conversion's `ok`, `veredicto` and `saltos`. The timeout applies to each engine invocation.

For HTTP, send the following body to `POST /convertir`. For MCP, pass the same fields to `convert`. Use absolute paths inside the configured roots.

```json
{
  "entrada": "C:/trabajo/diapositivas.odp",
  "salida": "C:/trabajo/imagenes",
  "todas_las_paginas": true,
  "formato_destino": "jpg"
}
```

Omit `parametros`. The default format is PNG. Use the returned `job_id` to request `accion="resultado"`. Successful results include `paginas`, `directorio_salida` and a filename pattern such as `pagina-%03d.jpg`, with numbering from 1. Check `veredictos` and the intermediate PDF verdict when present. A failed export reports zero published pages and identifies `pagina_fallida` when the failure occurred during a page conversion.

FileX checks each image before publishing the folder. It refuses an existing destination, a failed page, a slide count mismatch (including omitted hidden slides) or a PDF whose page tree it cannot validate. The tree check supports a subset of PDF layouts up to 32 MiB and 4,096 objects. It limits decompression to 2 MiB and parsing to 100,000 tokens. Individual page selection remains available for other PDFs. The checks establish counts and file properties. Review the rendered images for layout and text fidelity.

For DOCX to PDF, FileX compares the minimum page count implied by explicit breaks between visible body text with the verified PDF count. This includes text in hyperlinks and static content controls within the supported nesting depth. A shortfall raises `P1`. With complex fields, missing traceable breaks or an unreliable page count, `4_pedido` is false. Extra pages from natural wrapping are allowed. The check cannot establish exact break positions.

### Export icons
Each ICO image fits within 256 × 256 pixels. FileX preserves the aspect ratio and warns when it reduces an image. Smaller images retain their dimensions by default. For `ancho` or `alto`, specify an integer from 1 to 256. Incompatible dimensions prevent publication. For example, a 320 × 180 image becomes 256 × 144.

Each composited frame of an animated GIF becomes a static image in the icon. A viewer may show only one image. Animation timing is lost. For TIFF, FileX compares up to 64 pages in order and rejects output if it cannot count the entire source. Checking dimensions in a multi-image ICO does not establish color or transparency fidelity.

### Create presentations
For TXT to PPTX, FileX prefers ODT when available. AZW3 and MOBI books pass through EPUB. EPUB to PPTX requires Pandoc with Lua in the Docker image. The filter rejects external or missing images. To produce ODP, LibreOffice converts the resulting PPTX.

FileX stores the title and author in PPTX properties and adds the EPUB date to the description. This avoids an automatic metadata slide and preserves repeated body content and graphical covers. Review D9 warnings when Pandoc exposes image descriptions as visible text. Verify the order of multiple authors. Markdown intermediates can lose embedded images. For documents without a title or author, Calibre may supply the temporary filename or `Unknown`.

### Run a conversion
Place an MKV with audio in a working directory and choose an unused output name. When running from the repository, you can use a subdirectory and adjust the paths accordingly.

```sh
python -m filex destinos mkv
python -m filex plan entrada.mkv salida.mp4
python -m filex --raiz . convertir entrada.mkv salida.mp4
```

`destinos` lists formats reachable with available engines. `plan` uses the extensions to calculate a route and show alternatives without performing a conversion. The content determines whether that route can succeed. Extracting MP3 from a silent video, for example, requires an audio stream.

Place the global `--raiz` option before the subcommand. Repeat it to allow multiple existing directories. Both source and destination must be under authorized roots. **Omitting `--raiz` allows paths without an allowlist.** The CLI warns when converting without it. The message `ruta no accesible` covers both missing files and access outside the allowed roots.

```sh
python -m filex --raiz entradas --raiz salidas convertir entradas/foto.png salidas/foto.webp --json
```

To reproduce the two-audio-track example from the checkout, download the Git LFS objects if needed.

```sh
git lfs pull
python -m filex --raiz . convertir corpus/video/patologico_2pistas.mkv ejemplo.mp4 --json
```

## 5. Verify the output

At each step FileX checks the file signature, streams, properties, requested operation, and files written by the engine. The alpha channel has a separate coverage field. See the [verifier](filex/verificador.py) and [verification contract](filex/contrato.py) for format-specific checks.

| Verdict | Meaning | Recommended action |
| --- | --- | --- |
| `ok` | All applicable checks passed. | Review the route if you need a specific property preserved. |
| `ok_parcial` | A check was incomplete. | Inspect `cobertura` for each step. |
| `aviso` | Conversion finished with a finding. | Review `hallazgos` before accepting the file. |
| `fallo` | The operation failed or the contract rejected the output. | Inspect `motivo` and the executed steps. |

For automation use `convertir … --json`. Exit code 0 covers `ok`, `ok_parcial`, and `aviso`. Code 1 indicates rejection and code 2 indicates a usage or input problem. For complete verification, require `veredicto == "ok"` and inspect `saltos`, `cobertura`, and `hallazgos`. Warnings take precedence over partial results regardless of step order. Keep the originals until you have reviewed the result.

In the tested Calibre profile, EPUB to MOBI or AZW3, MOBI to AZW3, and MOBI or AZW3 to EPUB compare text, title, authors, and image descriptions. Changes trigger D9. The reader accepts up to 1,000,000 bytes per book, 64 PalmDB records or 32 EPUB entries, and up to 2,000,000 expanded bytes. Encryption, unsupported indexes, or illustrations without visual comparison can yield `ok_parcial`. Check covers, fonts, and layout separately.

### Transparency in small PNG to WebP conversions

For supported still images up to 65,536 pixels and 1 MiB per file, FileX
checks whether non-opaque pixels in the PNG survive as transparency in the
WebP. An entirely opaque result triggers `I2` if the source actually used
transparency. The check cannot establish identical alpha values at every
pixel. If the verifier cannot evaluate a required alpha plane, expect
`4_alfa: false` in the step's coverage. Larger inputs, interlaced PNGs and
16-bit PNGs can require a separate review. See the [test results](bench/ronda-13.md).

### Connect an MCP client on Windows

Use the Python environment prepared by the [Windows launcher](filex.ps1).
Install the optional SDK there and check the catalog before connecting.

```powershell
.\.venv-motores\python.exe -m pip install "mcp>=2,<3"
.\filex.ps1 mcp --catalogo
```

Copy the `filex` entry from [the template](.mcp.json.ejemplo) into the client's
stdio server configuration. Replace `<RAIZ>` with the checkout directory and
`<ARCHIVOS>` with the directory of trusted files the server may access.
Use absolute paths with forward slashes. The other servers in the template
are optional. When the client supplies roots, access is limited to their
intersection with the server roots.

After `convert` or `batch`, call `job` with the returned `job_id` and
`accion="resultado"`. Check the final state before accepting outputs.
For a single conversion, `sin_verificar` lists any uncovered checks by
one-based step. For example, `4_alfa` means the verifier could not establish
whether a required input or output plane used transparency. For strict batches, require
`estado == "completed"` and `veredictos.ok == n`. The `convertidos` count also
includes partial results and warnings. Cancelled batches count only attempted files.

New batch results include `fallos`, with up to 20 entries ordered by the original
input list. Each entry has a one-based `indice` and a controlled `motivo`. To collect
another page, pass the returned `siguiente_pagina_fallos` value as `pagina_fallos`
to the same job. For example, use `job(job_id, accion="resultado", pagina_fallos=2)`
or `GET /trabajos/{id}?accion=resultado&pagina_fallos=2`. Counts apply to the
whole job. Older records may have counts alone.

After correcting the inputs, submit a new batch containing only
`[entradas[f["indice"] - 1] for f in fallos]` using the failures collected across
all pages. Keep the original input order until you have mapped the indices.
Unattempted items in a cancelled job require separate handling.

For parallel image batches, the server operator can set `--trabajadores-lote`
to 1–4 when starting `python -m filex.api` or `python -m filex.mcp`. Keep
your existing `--raiz` arguments. The default is 1. This option belongs
to the server command line. The request and its single job ID stay the same.
Each server runs one parallel batch at a time. Other parallel batches wait
and can be cancelled. Single-file requests and sequential batches can still
run concurrently. Unsupported formats and duplicate destination names
use the sequential path. The desktop bridge continues to use one worker.

HTTP and MCP retain per-item errors. An existing file gives
`destino_existente`, and a name already published by this batch gives
`destino_repetido`. A missing or replaced output at the final check gives
`salida_no_disponible`. FileX compares file identity, size and modification
time at that point. Changes after the check are outside this guarantee.
On POSIX, the destination filesystem must support hard links for exclusive
publication. Single-file conversions keep their previous overwrite policy.

For transient failures, set `reintentos` to 1 or 2 in MCP `batch` or HTTP
`POST /lote`. The default is 0. Only a timeout or an occupied destination
qualifies. FileX waits 250 ms before the first retry and 500 ms before the second.
Cancellation interrupts the wait. When enabled, `reintentos_realizados` counts
extra attempts across the job. Each input contributes one final verdict.
Correct rejected files before submitting them again.

## 6. Experimental OCR

From a Windows x64 checkout, prepare the private RapidOCR environment once with Python 3.11. Include `-Cuda` to install NVIDIA libraries in that environment. Omit it for CPU-only use. Setup downloads packages and models and verifies the three weight files.

```powershell
.\scripts\preparar-rapidocr.ps1 -Cuda
.\filex.ps1 --raiz . ocr corpus\pdf\escaneado_d1.pdf lectura.txt --dispositivo auto --json
```

This example requires the PDF corpus file from Git LFS and Ghostscript in the engine environment or on `PATH`. Image-to-text recognition needs only the OCR engine. Choose a new output file in an existing directory under an allowed root.

```powershell
.\filex.ps1 --raiz . ocr foto.jpg foto.txt --dispositivo cpu
.\filex.ps1 --raiz . ocr pagina.png pagina.txt --dispositivo cuda
.\filex.ps1 --raiz . ocr informe.pdf informe.txt --ppp 200 --timeout 120 --json
.\filex.ps1 --raiz . ocr informe.pdf extracto.txt --paginas 2-4 --json
.\filex.ps1 --raiz . ocr mixto.pdf combinado.txt --completar-texto
.\filex.ps1 --raiz . ocr inventario.png tabla.txt --por-filas --dispositivo cpu
.\filex.ps1 --raiz . ocr escaneo.pdf buscable.pdf --motor tesseract --ppp 200
```

### Chinese, Spanish and English

Use `--idioma` on the CLI or folder watcher and `idioma` in Python or the
MCP `ocr` tool. FileX reports the request as `idioma_pedido`. The effective
configuration appears as `idioma` on recognized pages. Native pages keep
their existing text. The selector does not translate text or detect its language.

| Selection | Tesseract | EasyOCR |
| --- | --- | --- |
| `auto` (default) or `es+en` | spa+eng | es+en |
| `es` or `en` | spa or eng | es or en |
| `zh-Hans` (Simplified Chinese) | chi_sim | ch_sim |
| `zh-Hant` (Traditional Chinese) | chi_tra | ch_tra |
| `zh-Hans+en` or `zh-Hant+en` | Adds eng | Adds en |

RapidOCR and PaddleOCR keep their multilingual model for all selections.
For Chinese TXT, start with RapidOCR. The Chinese `--perfil-local` control
requires recognition of both the year and the character 年. Other selections
retain the existing control. Each requested language has a separate profile.

```powershell
.\filex.ps1 --raiz . ocr escaneo.pdf simplificado.txt --idioma zh-Hans --perfil-local --json
.\filex.ps1 --raiz . ocr foto.png tradicional.txt --idioma zh-Hant --dispositivo cpu
.\filex.ps1 --raiz . ocr informe.pdf informe.txt --idioma es --motor paddleocr --dispositivo cpu
.\filex.ps1 --raiz . ocr report.pdf report.txt --idioma en --motor rapidocr
.\filex.ps1 --raiz . ocr escaneo.pdf buscable.pdf --motor tesseract --idioma zh-Hans+en
```

After base setup, the [language installer](scripts/preparar_idiomas_ocr.py)
adds the two Chinese Tesseract files. Optional switches add the English and
Chinese EasyOCR weights to existing CPU or CUDA environments. The installer
checks SHA-256 and refuses to replace different local files. Use
`--origen DIRECTORY` for offline installation from unpacked weights.

```powershell
.\.venv-motores\python.exe scripts\preparar_idiomas_ocr.py
.\.venv-motores\python.exe scripts\preparar_idiomas_ocr.py --easyocr --easyocr-gpu
```

Chinese searchable PDFs are experimental. Check for inserted spaces, missing
lines and changes to reading order against the original. Keep a separate
RapidOCR transcript. The [local test results](PENDIENTE.md#ocr-language-checks)
cover horizontal printed text.

### Experimental historical records and forms

Use a regional profile to compare fields in a scanned register. The default
RapidOCR worker needs its local model files, NumPy and OpenCV. Tesseract runs
separately on CPU with the requested language (Spanish and English for
`auto`). If it is unavailable, check `paginas_sin_contraste`. An unavailable
reader is distinct from a successful empty reading.

```powershell
.\filex.ps1 --raiz . ocr registro.pdf lectura.txt --paginas 2 --forzar-ocr --perfil-documental registro_historico --salida-json lectura.json
```

| Profile | Use |
| --- | --- |
| `historico_auto` | Look for portrait cards with a diagonal signature area, two-entry registers, ruled tables, columns or line bands. |
| `registro_historico` | Expect a register. Flag missing grid evidence. |
| `formulario_historico` | Check card and register templates and flag unconfirmed layouts. |
| `tabla_historica` | Look for grid intersections without imposing portrait or signature fields. |
| `manuscrito_latino` | Locate horizontal lines and try bounded context. Uses the standard print reader. |
| `documento_mixto` | Separate tall Han detections from remaining horizontal bands on mixed pages. |

The six profiles accept RapidOCR to a new TXT file. Omit `por_filas`,
`perfil_local`, `completar_texto` and `chino_historico`. PDF pages retain
their native text unless forced. Rasterized pages use color for red rules.
For MCP, restart the local server after updating the checkout. Call `ocr`
with absolute paths permitted by the session, then poll `job` with
`accion="resultado"`. Both switches below default to true for regional
profiles. CLI equivalents for disabling them are `--no-verificar-cobertura`
and `--no-recuperar-omisiones`.

```json
{
  "entrada": "D:/Archivo/registro.pdf",
  "salida": "D:/Archivo/lectura.txt",
  "salida_json": "D:/Archivo/lectura.json",
  "paginas": "2",
  "forzar_ocr": true,
  "perfil_documental": "registro_historico",
  "verificar_cobertura": true,
  "recuperar_omisiones": true
}
```

The TXT follows proposed region order and retains unassigned RapidOCR lines
at the end. A field with ink and no alphanumeric reading can receive a
candidate marked `[Revisar …]`. Verify these candidates, numbers, names and
signature zones against the original. The optional private JSON
(`filex.ocr-regiones/1`) keeps the initial readings, boxes, coordinates,
angles, attempted crops, alerts and comparisons. Coordinates use original
raster pixels with exclusive right and bottom bounds. Crop transforms map
pixel centers. Scores depend on the engine. The comparison uses Tesseract
words grouped from TSV, so spacing can differ from a previous TXT run.

Up to 256 regions and 16 selective RapidOCR retries are proposed per page.
Dense grids can fall back to horizontal bands marked `tabla_densa_por_filas`.
This preserves row context but leaves individual cells unverified. A signature
crop can also contain the printed label. Its angle may differ from the ink.
Check `regiones_truncadas`, `limite_de_reintentos` and `cajas_sin_region`.
Each crop is limited to 16 megapixels. Worker evidence is limited to 8 MiB
per reply and document evidence to 32 MiB. Split dense PDFs with `--paginas`.
Agreement and its length-based ceiling never certify a transcription.

To recover initial text without inferred region order or retry candidates,
use `filex.ocr_historico.render(document, original=True)` on the parsed JSON.
For a private visual review, the following checkout utilities accept trusted
local files. Use a fresh output directory. The viewer verifies the source and
raster hashes, requires NumPy and OpenCV, and rasterizes PDF pages with
Ghostscript. It produces `index.html` and individual crops. The optional
TrOCR pilot needs an existing local model and a separate environment with
Pillow, torch, transformers and safetensors. It accepts single-line Latin
crops. Its output stays separate for review.

```powershell
python -m bench.scripts.revisar_regiones registro.pdf lectura.json revision --pagina 2
python -m bench.scripts.probar_htr_local modelo_local revision/renglones candidatos.jsonl
python -m bench.scripts.diagnostico_lecturas carpeta_de_lecturas_previas --paginas Paginas.csv
```

The last utility independently summarizes previously saved comparison
records with `giro`, `rapidocr`, `tesseract` and `comparacion` fields. The
optional CSV identifies the reviewed subset and verifies its reading hashes.
Omit the CSV to count all scored readings in the directory. This utility
does not run OCR. Keep source pages and all related crops together when
reserving independent evaluation data. Measure omissions, exact numbers,
name character errors and row associations against reviewed fields.

### Chinese OCR with editable local review

From the Windows checkout, use the local OCR environment described below.
For PDF files, make Ghostscript available on the current shell's PATH.
Choose a new output name in an existing private folder.

```powershell
$env:Path = "$PWD\.venv-motores\Library\bin;$env:Path"
.\.venv-motores\python.exe -m filex --raiz . ocr scan.png lectura.txt --revision-chino --dispositivo cuda
.\.venv-motores\python.exe -m filex --raiz . ocr book.pdf registro.txt --paginas 3-4 --perfil-documental chino_registros --revision-chino --contrastar-chino --dispositivo cuda
```

The CLI flag `--revision-chino` selects `chino_auto` unless you specify
another Chinese profile. It publishes TXT, matching JSON evidence and an
editable HTML file with the same stem. Use `--salida-json` to change the
evidence path. All three paths must be new. The HTML contains private
images and readings. Keep it local. The viewer accepts up to 48 MiB of
combined input rasters and 96 MiB of HTML. For larger scans, work in
page ranges or reduce `--ppp`. Native PDF text has no associated raster
unless you use `--forzar-ocr`.

Open the HTML in a browser. Select an image box or a line to locate its
counterpart. Check the alerts, edit lines, change their order, omit a line
or choose **Invertir título** for a suggested heading. Line breaks can
restore missing text. **Guardar revisión** downloads a separate JSON with
your changes. Choose **Reanudar** in the same HTML to load that download.
**Exportar TXT** downloads the current transcription of all pages, including
unreviewed lines. The initial evidence stays unchanged. Closing the tab
discards unsaved changes. The JSON exported by the viewer is tied to this
specific run and differs from the evidence produced by the OCR.

Optional `--contrastar-chino` runs a second local reader sequentially
(v6-server, or v6 when v6-server is primary). It needs both sets of weights
and can be slow on CPU. It adds an alternate reading and warns about
differences. A failed reader prevents publication. Agreement, low scores
and repeated text are review cues. Check names, amounts, possible omissions
and their positions against the scan. The CLI viewer is separate from the
three-reader historical consensus. The watcher continues to produce TXT only.

For MCP, call `ocr` with a new TXT path. Use forward slashes in Windows JSON
paths. Both paths must be inside the configured roots.

```json
{
  "entrada": "scan.pdf",
  "salida": "lectura.txt",
  "paginas": "1-2",
  "idioma": "zh-Hant",
  "perfil_documental": "chino_registros",
  "dispositivo": "cuda",
  "revision_chino": true,
  "contrastar_chino": true
}
```

Poll `job` with the returned `job_id` and `accion` set to `resultado`.
After completion, open `ruta_revision` locally. The result also includes
`ruta_salida`, `ruta_json` and `alertas_revision`. The server keeps OCR text
and images out of the reply. Omit `contrastar_chino` for a single reader.
Without `revision_chino`, the existing TXT and optional JSON flow remains
available. Restart the stdio server and refresh the tool list after updating
if the client still advertises the old schema.

The default `auto` device attempts CUDA and can fall back to CPU.
`--dispositivo cuda` requires CUDA for inferred pages. Chinese PP profiles,
standalone PP variants and explicit Chinese RapidOCR jobs use a minimum of
4,096 MiB of free VRAM. The 7,500 MiB warning remains active. An explicit
`GPU_LIBRE_MIN_MIB` overrides the minimum. Other engines, including GLM
and three-reader consensus, retain their previous 6,000 MiB default.

### Chinese OCR V2 for scans and books

V2 is opt-in. Start with `--chino-v2 rapido` for upright printed Chinese.
Omit `--chino-v2` to keep the existing OCR behavior. V2 reads PNG, JPEG
and PDF and writes TXT. It keeps native PDF text where available. Use
`--forzar-ocr` on a PDF if its text layer is wrong. The rotation and
recognition options apply only to pages that need OCR.

| `--chino-v2` | What it does |
| --- | --- |
| `rapido` | Read with PP-OCRv6 Small and preserve the orientation of long vertical columns. |
| `medio` | Also reread selected crops with PP-OCRv6 Medium on the same page. |
| `libro` | Use Small with column ordering and write a separate book view. |
| `libro-medio` | Combine book output with the selective Medium pass. |

For `libro` and `libro-medio`, compare `lectura.txt` and `lectura.libro.txt`
against the scan. The latter can place a section heading first or read
ruled prose as columns. Both files keep the same recognized lines and may
be identical. Use the primary file for records and verify each name and
amount manually. The reader can skip changes on pages that look like
tables or registers. This safeguard can also miss mistakes or block useful
corrections.

Use `--giro-chino` to specify the **clockwise correction** in degrees,
`0` (default), `90`, `180` or `270`. Use `auto` for uncertain orientation.
It evaluates four directions per scanned page and takes longer. The
examples assume Ghostscript on PATH for PDFs, local model files, and new
output names in an existing private directory.

```powershell
.\.venv-motores\python.exe -m filex --raiz . ocr scan.png page.txt --chino-v2 rapido --giro-chino 90
.\.venv-motores\python.exe -m filex --raiz . ocr book.pdf lectura.txt --paginas 3-4 --chino-v2 libro-medio --revision-chino --dispositivo cuda
```

V2 uses `chino_auto`. Keep the default RapidOCR motor and choose `auto`,
`zh-Hans` or `zh-Hant` for the language. Omit `--chino-historico`,
`--contrastar-chino`, `--por-filas`, `--perfil-local` and `--completar-texto`.
Use `--salida-json` for private evidence or `--revision-chino` for evidence
and an editable HTML review of the primary reading. The device options
are `auto`, `cpu` and `cuda` as described above.

For MCP, send the following arguments to `ocr`. The `giro_chino` value is
a string, including when specifying an angle. Both interfaces require a V2
mode when you supply a rotation.

```json
{
  "entrada": "book.pdf",
  "salida": "chapter.txt",
  "paginas": "3-4",
  "chino_v2": "libro",
  "giro_chino": "auto",
  "revision_chino": true
}
```

Use `job` with the returned `job_id` and `accion=resultado`. Book modes
include `ruta_libro` alongside `ruta_salida`. Open the files locally.
The reply contains metadata only. Keep all outputs private.

**Model setup.** Use the [local PP reader](#historical-chinese-in-vertical-columns)
with RapidOCR 3.9.2. For `medio` or `libro-medio`, also download
[PP-OCRv6_rec_medium.onnx from RapidAI 3.9.2](https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.9.2/onnx/PP-OCRv6/rec/PP-OCRv6_rec_medium.onnx).
Save it under `opciones-v2` in the directory specified by
`FILEX_MODELOS_CHINOS` or, in a checkout, under
`.filex-cache/ocr-chino/opciones-v2`. In PowerShell, run
`Get-FileHash -Algorithm SHA256 .\PP-OCRv6_rec_medium.onnx` in that folder.
The expected hash is
`eef444829dbbe18d7fea59a3f6eb75647518d2b3a9568d27c92e42940204894b`.
FileX checks local weights before use. See the
[V2 measurements and limits](bench/ocr-chinese-v2.md) for accuracy,
rotation and resource checks.

### Experimental Chinese document profiles

Choose a profile explicitly to keep the original box readings and try
column ordering. The examples assume an existing private directory,
an input file and the local RapidOCR worker described below.

```powershell
python -m filex --raiz . ocr scan.png scan.txt --dispositivo cpu --perfil-documental chino_auto --salida-json scan.json
python -m filex --raiz . ocr book.pdf register.txt --paginas 2-3 --forzar-ocr --dispositivo cpu --perfil-documental chino_registros
```

| Profile | TXT view |
| --- | --- |
| `chino_moderno` | Original detector order |
| `chino_historico` | Right-to-left columns when the page has strong vertical evidence |
| `chino_registros` | Same column rule with a warning to check names and amounts |
| `chino_manuscrito` | Original order and a warning. Uses the print reader, with no handwriting model. |
| `chino_mixto` | Preserve mixed layouts. Use columns only on confidently vertical pages. |
| `chino_auto` | Same conservative page decision as mixed mode |

All six select PP-OCRv6 Small with R6 by default. The historical and
register profiles also accept `--chino-historico v6`, `v6-server` or
`v5-mobile`. Keep the default motor, TXT output and `auto` or a Chinese
language. Omit `--por-filas`, `--perfil-local` and `--completar-texto`.
PDF pages retain native text unless forced to rasterize. Profile mode
never reverses a heading. Without a profile, existing OCR and historical
reader behavior continue unchanged.

The optional `--salida-json` requires a new local JSON path and a profile.
V2 and editable review can select the profile automatically.
It stores **private text and coordinates**. Keep both outputs private.
The separate `--json` flag prints CLI metadata. See the
[evidence and replay guide](bench/ocr-chinese-integration.md) for limits,
verification and manual review.

MCP `ocr` takes the same profile names in `perfil_documental` and the
optional path in `salida_json`. Omit inactive fields. Use `job` with
`accion=resultado` to retrieve `ruta_salida` and, when requested,
`ruta_json` after successful verification. The watcher still supports
historical OCR. Its `--params` accepts a profile for TXT only and rejects a
fixed JSON destination shared across jobs.

### Historical Chinese in vertical columns

Use `--chino-historico` after the two paths for a vertical scan. The default
variant is `v6`. With the default `auto`, FileX tries CUDA and retries
the entire document on CPU if the GPU is busy, memory is insufficient
or a model cannot run on CUDA. Consensus restarts all three readers on
the same device. Cancellation and timeouts stop the job. Use
`--dispositivo cpu` to leave the GPU free or `--dispositivo cuda` to
require GPU execution. The CLI allows 600 seconds per page
per model in this mode. For modern horizontal text, keep the standard OCR
order with `--idioma zh-Hans` or `--idioma zh-Hant`.

```powershell
.\filex.ps1 --raiz . ocr pagina.png lectura.txt --chino-historico
.\filex.ps1 --raiz . ocr libro.pdf cotejo.txt --paginas 3 --forzar-ocr --chino-historico consenso --json
```

| Variant | Local reader |
| --- | --- |
| `v6` | RapidOCR with PP-OCRv6 Small and R6 detection settings |
| `v6-server` | PP-OCRv6 Small detector with the PP-OCRv5 Server recognizer |
| `v5-mobile` | PP-OCRv5 Mobile detector and recognizer |
| `glm` | GLM-OCR direct recognition |
| `tonggu` | TongGuOCR direct recognition |
| `consenso` | Keep `v6` and flag differences with `v6-server` and `glm` |

PP readers group overlapping boxes into bands, then read each band from
right to left. They reverse wide headings containing only Han characters.
Inspect mixed layouts, modern headings, handwriting, names and amounts.
GLM and TongGu read the image directly and may invent or repeat text.
All variants use TXT output. Keep the default motor and omit `--por-filas`,
`--completar-texto` and `--perfil-local`. PDF pages with sufficient native
text retain their existing order unless you choose `--forzar-ocr`.

Consensus runs each model separately. A failed model prevents publication.
The TXT preserves the primary reading. In CLI JSON, each OCR page has a
`discrepancias` list with zero-based Unicode character offsets into that
page, counting line breaks. The end is exclusive. An empty range points to
a possible omission. Whitespace alone never triggers a disagreement.
Large or repetitive mismatches can flag the entire page. Agreement does
not establish accuracy. MCP accepts `chino_historico` with the same values.
The watcher accepts `--ocr rapidocr --chino-historico consenso`. Both
summarize affected page numbers in `paginas_con_discrepancias`.

For an optional visual review, save the CLI JSON from the same run as
the TXT. The local [review script](scripts/revisar_consenso_chino.py)
creates an HTML copy with highlighted disagreements. Keep the HTML private
because it includes the transcript.

```powershell
.\filex.ps1 --raiz . ocr pagina.png pagina.txt --chino-historico consenso --json | Out-File pagina.json -Encoding utf8
.\.venv-motores\python.exe scripts\revisar_consenso_chino.py pagina.txt pagina.json revision.html
```

The readers load local weights only. Keep the following directories under
`.filex-cache/ocr-chino` in the checkout or set `FILEX_MODELOS_CHINOS`
to an absolute directory with the same layout.

- **PP models.** Use RapidOCR 3.9.2 with its three pretrained v6 and
  classification files. For the v5 variants, place
  `ch_PP-OCRv5_det_mobile.onnx`, `ch_PP-OCRv5_rec_mobile.onnx` and
  `ch_PP-OCRv5_rec_server.onnx` from [RapidAI 3.9.2](https://www.modelscope.cn/models/RapidAI/RapidOCR/files?Revision=v3.9.2)
  in `ppv5/models`. FileX checks the SHA-256 digest of each weight it uses.
- **Visual models.** Use a dedicated Python 3.12 environment with PyTorch
  2.9.1, torchvision 0.24.1, Transformers 5.3.0 and Pillow. Select its
  Python executable with `FILEX_PY_VLM` or use `.venv-ocr-vlm` for CPU
  and `.venv-ocr-vlm-gpu` for CUDA. Put the tokenizer, processor, chat
  template, configuration and safetensors files for
  [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR/tree/2e85a62840ccac27daa451df36c736c4636b8628)
  in `vlm/glm` or [TongGuOCR](https://huggingface.co/jzzh2004/TongGuOCR/tree/0ead38f11dfcf4bb81aa200f20a413cc027c8575)
  in `vlm/tonggu`. Consensus needs GLM and the two PP readers it compares.

### Review figures before using a transcript

For Spanish scans, run two local CPU engines on the same pages. Start
with a short range if the PDF is large. Use new filenames.

```powershell
.\filex.ps1 --raiz . ocr entrada.pdf lectura.txt --motor rapidocr --dispositivo cpu --ppp 300 --perfil-local --json
.\filex.ps1 --raiz . ocr entrada.pdf control.txt --motor tesseract --dispositivo cpu --ppp 300 --perfil-local --json
.\.venv-motores\python.exe scripts\contrastar_cifras_ocr.py lectura.txt control.txt
```

The [comparison script](scripts/contrastar_cifras_ocr.py) reads two UTF-8 TXT
files locally, up to 100 pages and 16 MiB each. It uses FileX page breaks.
If both runs started with `--paginas 7-10`, pass `--inicio 7` to the script.
For mixed PDFs, use the same text options in both runs. If both retain native
text, their agreement says nothing about text inside images.

The JSON lists pages to review and the one-based position of the first
different numeric token. It omits the values. Exit code 1 indicates a
discrepancy, a blank page or a page-count mismatch. Code 2 indicates invalid
input. Code 0 means no such issue was found. Check `sin_cifras` for pages
with no detected numbers. Shared errors, missing digits in both readings and
changes to letters in identifiers can escape this check. Always verify
critical fields against the original page.

For searchable PDFs, a page warning flags changes in text or digit order between
Tesseract's word log and the text Ghostscript read back. Different column
orders can cause this warning. This check cannot catch an error that was
already present in Tesseract's recognition.

### Recognition options and limits
- **Device.** `auto` tries CUDA for RapidOCR when memory and the GPU are available. On admission or provider failure, FileX restarts the document on CPU and reports the reason. Explicit `cuda` fails if the GPU is unavailable. Cancellation or timeout interrupts the job.
- **Text output.** TXT uses UTF-8 and separates pages with `\n\f\n`. The JSON summary includes the device, provider, model, timings, and character counts by page. It omits the transcription. A blank-page warning can mean recognition failed. Review numbers, accents, and reading order even with `ok`.
- **Page selection.** `--paginas 3` selects page 3. `--paginas 2-4` selects pages 2 through 4. Numbering starts at 1. JSON preserves source page numbers. A missing requested page prevents publication. Omit the option to process the entire PDF.
- **Resource limits.** Inputs can be up to 256 MiB. Each operation accepts up to 100 pages at 72–400 dpi (default 200). Before rendering, FileX checks limits of 50 megapixels per page, 32,768 pixels per side, and 500 megapixels per selection. Extracted text is limited to 16 MiB in total. Reserve temporary space for the entire document. The timeout applies to Ghostscript and each page read. Engine startup has a separate deadline.
- **Native text.** If a page contains at least ten alphanumeric characters, FileX keeps the native text and warns that text in images may be missing. Otherwise it runs OCR and retains native lines absent from recognition. `--forzar-ocr` rereads every selected page. TXT loses the original layout.
- **Mixed pages.** For PDF to TXT, `--completar-texto` processes every selected page with OCR and prepends missing native lines. FileX compares whole lines case-insensitively and preserves repetitions. Review ordering and possible duplicates when OCR changes a word. This option conflicts with `--forzar-ocr`.
- **Scanned tables.** `--por-filas` groups RapidOCR, PaddleOCR, or EasyOCR boxes by height and reads left to right. It compares slopes from −6% to +6% in 0.5 percentage point steps on a sample of up to 256 boxes, then applies the selected slope to all boxes. This experimental mode emits a warning and retains one line per box. It cannot reconstruct empty cells. Avoid it for two-column prose. Native PDF text retains Ghostscript's order.
- **Searchable PDF.** Use `--motor tesseract` on CPU with the selected language data (default `spa+eng`), `pdf.ttf`, and Ghostscript. `--perfil-local` is unavailable for PDF output. The timeout covers the entire Tesseract batch. Output is limited to 256 MiB. Ghostscript rereads each page before publication. FileX warns about pages without text. Inspect numbers and selection in a viewer. PDF inputs are rendered in grayscale and lose links, forms, and signatures. Replacing native text requires `--forzar-ocr`. Keep the original.
- **Local profile.** `--perfil-local` first checks recognition on a Ghostscript control sample. FileX checks the weights, engine, device, versions, and adapter code. JSON reports creation or reuse in `perfil_local`. If all pages use native text, this field is `null`. Profiles live in the `ocr` cache subdirectory. The check blocks Python socket connections in the worker. Native libraries and external programs need separate isolation.

### Other engines and CPU environments

Install only the engines you plan to use. The Tesseract setup requires an existing Tesseract 5 installation and adds Spanish and English data to the private environment. Tesseract and EasyOCR setup use `py -3.12` by default. PaddleOCR uses 64-bit Python 3.11.

```powershell
.\scripts\preparar-comparadores.ps1 -Motor Ambos
.\scripts\preparar-paddle.ps1
.\filex.ps1 --raiz . ocr pagina.png tesseract.txt --motor tesseract --dispositivo cpu
.\filex.ps1 --raiz . ocr pagina.png easy.txt --motor easyocr --dispositivo cpu
.\filex.ps1 --raiz . ocr pagina.png paddle.txt --motor paddleocr --dispositivo cpu
```

The checkout looks for interpreters alongside the source. For a package installation, set `FILEX_PY_OCR` to the OCR engine's Python executable. GLM and TongGu use `FILEX_PY_VLM` instead. Review the [measured results and limitations](PLAN-OCR-GPU.md) before choosing.

### OCR through MCP and the folder watcher

Install the OCR engine on the machine running FileX. In MCP, call `ocr` with paths allowed by the session roots. For a scanned invoice, adapt the following example to your local paths.

```json
{"entrada":"D:/datos/factura.png","salida":"D:/datos/factura.pdf","motor":"tesseract","dispositivo":"cpu"}
```

Call `job` with the returned `job_id` and set `accion` to `resultado` or `cancelar`. The job records metadata. The output file contains the recognized text. Cancellation during a read can take until that read finishes. OCR jobs require a new output path.

To monitor a directory from a checkout, first create the input and output folders. Use the same interpreter you normally use for FileX.

```powershell
python -m filex.watcher --raiz . --vigilar .\entrada --salida .\leidos --destino txt --ocr tesseract --json
```

The watcher accepts PNG, JPEG, and PDF. Use `--destino pdf` with Tesseract to create searchable PDFs. PDF-only options in `--params`, such as `{"forzar_ocr":true}`, restrict input to PDFs. Recursive scans skip the output directory. Use `--conservar-extension` to distinguish files with matching stems and different extensions.

Searchable PDF verification compares character frequencies on each page against the Tesseract word record. Check selection order and figures visually. A page without recognized words produces a warning.

### PaddleOCR and EasyOCR with NVIDIA CUDA

Prepare the CPU models first. Install GPU variants in separate environments. PyTorch and PaddlePaddle require several gigabytes of downloads. In a checkout, leave `FILEX_PY_OCR` unset so FileX can select each engine's environment. Request `--dispositivo cuda` explicitly for these engines. Both use CPU in `auto` mode.

```powershell
.\scripts\preparar-paddle-gpu.ps1
.\scripts\preparar-easy-gpu.ps1
.\filex.ps1 --raiz . ocr informe.pdf paddle-gpu.txt --motor paddleocr --dispositivo cuda --json
.\filex.ps1 --raiz . ocr informe.pdf easy-gpu.txt --motor easyocr --dispositivo cuda --json
```

On the local GPU corpus, RapidOCR had the lowest mean error and PaddleOCR the lowest median page error. Startup and content affect total time. See the [reproducible comparison](PLAN-OCR-GPU.md) and the [240-page synthetic benchmark](PLAN-OCR-GPU.md#synthetic-benchmark-of-240-pages) covering invoices, tables, and columns. Evaluate words and figures separately. The three engines that return text boxes attempt to reconstruct two-column reading order. In tables with long phrases, check that each cell stays associated with its row.
