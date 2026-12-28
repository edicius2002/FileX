# Windows and Linux environment checks for FileX 0.3.0rc2

The 27 December 2026 checks used the local [rc2 wheel](rc2.md) with SHA-256
`a8d40a0a83a6cbfc07b991e6d7548bb4ab3a46834e3631cf38151d067cfed7dd`
for the Linux container. The checkout supplied the Windows and WSL2 tests.
All samples were synthetic. No OCR or driver changes were involved.

## Windows GPU and CPU fallback

NVIDIA's RTX 5060 Laptop GPU reported driver 592.27. The driver's
`NvEncodeAPIGetMaxSupportedVersion` returned status 0 and value `0xd0`
(API 13.0). FFmpeg 8.1.2 advertised h264_nvenc, hevc_nvenc and av1_nvenc.
The previous [Windows check](../../PENDIENTE.md#p1--windows-hardware)
recorded a requirement for API 13.1. This run measured only 5,407–5,418 MiB
free during the four conversions. FileX kept its 6,000 MiB guard and
selected CPU before initializing hardware. No successful Windows NVENC
encode was demonstrated. The driver query alone cannot test an encode.

| Input | Requested | Actual encoder | Decoded frames | Result |
|---|---|---|---:|---|
| yuv420p | H.264 | libx264 | 24 | ok |
| yuv420p | HEVC | libx265 | 24 | ok |
| yuv420p | AV1 | libsvtav1 | 24 | ok |
| yuv420p10le | AV1 | libsvtav1 | 24 | ok |

FFprobe confirmed the requested codec, input pixel format and frame count
on every 320 × 180 clip. Each MP4 comment named the actual encoder and
the corresponding NVENC fallback. To repeat from the checkout, use a new
report path with FFmpeg and FFprobe on PATH.

```powershell
nvidia-smi --query-gpu=name,driver_version,memory.free --format=csv
ffmpeg -hide_banner -encoders | Select-String '_nvenc'
python -B -m scripts.medir_nvenc windows-rc2.json
```

To close the remaining hardware check, the four reports must name
`h264_nvenc`, `hevc_nvenc`, `av1_nvenc` and `av1_nvenc`, respectively,
with the same pixel formats and 24 decoded frames per file. A zero exit
status from the existing script also accepts a correct CPU fallback.

## Isolated Linux container on Docker Desktop

We installed the wheel three times in separate ephemeral filesystems in
`filex-native:r5-receta` (image ID `87877b6d07ef`, Python 3.13.14).
The container had no network, GPU or Docker socket. The last two runs also
exported measurements from one cache, imported them into a second fresh
cache and required complete reuse with zero new evaluations.

| Engine | Version | OK | Skipped |
|---|---|---:|---:|
| ImageMagick | 7.1.2-36 Q16 | 67 | 0 |
| Ghostscript | 10.07.1 | 3 | 1 |
| FFmpeg | 8.1.1-4 | 85 | 0 |

All three runs matched the [Windows reference](directas_rc2.csv) on all 156
engine and format entries, including verification coverage. The single
exclusion was PDF to PDF. The import and reuse phases also matched. A
negative control toggling the AVI to MP4 signature coverage bit in memory
caused the [comparison script](linux_rc2.py) to reject that pair.
This check compares verdicts and coverage, without requiring byte identity.

The script clears inherited PYTHONHOME and PYTHONPATH and runs the CLI in
isolated mode by default. The container supplies an explicit pip target,
so only that installation is added to PYTHONPATH and user site packages
are disabled. The last run inherited a different, empty FileX package as
a negative control. It still loaded rc2. Passing the checkout to
`--target` failed the installed package metadata check.

Run the following from the repository root with the same local image and
wheel. CPU affinity assumes CPU 3 is available.

```powershell
docker run --rm --pull never --network none --cpus 1 --cpuset-cpus 3 --memory 512m --read-only --user 1000:1000 --cap-drop ALL --security-opt no-new-privileges `
  --tmpfs /tmp:rw,exec,nosuid,size=256m `
  --mount "type=bind,source=$PWD/dist/filex-0.3.0rc2-py3-none-any.whl,target=/pkg/filex-0.3.0rc2-py3-none-any.whl,readonly" `
  --mount "type=bind,source=$PWD/bench/comparativa-2026/linux_rc2.py,target=/bench/linux_rc2.py,readonly" `
  --mount "type=bind,source=$PWD/bench/comparativa-2026/directas_rc2.csv,target=/bench/directas_rc2.csv,readonly" `
  -w /tmp -e FILEX_CACHE_DIR=/tmp/cache -e MAGICK_OCL_DEVICE=OFF -e HOME=/tmp `
  --entrypoint sh filex-native:r5-receta -ec 'python3 -B -m pip install --target /tmp/installed --no-index --no-deps /pkg/*.whl -q && mkdir -p /tmp/other/filex && touch /tmp/other/filex/__init__.py && PYTHONPATH=/tmp/other python3 -I -B -X utf8 /bench/linux_rc2.py --target /tmp/installed'
```

## Windows and Ubuntu WSL2 document checks

The five local document tests passed on Windows and Ubuntu under WSL2
(kernel 6.18.33.2, Python 3.14.4). These include rewriting, truncating and
extending a sample during copying. Windows also passed the Pandoc test
with an update after copying. The OS blocked replacement of the open file,
so the replacement case was skipped. The Ubuntu distro lacked Docker
integration and skipped both Pandoc cases. Its default PATH also lacked
FFmpeg, ImageMagick and Ghostscript.

Run the following from the checkout on each host with the existing test
image available. Inspect skips separately.

```sh
python3 -B -X utf8 -m unittest -v pruebas.test_documentos_fiabilidad.EntradaDocumental pruebas.test_rutas_portables.EntradaDeContenedor pruebas.test_rutas_portables.DocumentosEnDocker.test_pandoc_lee_copia_si_se_actualiza_el_contenido pruebas.test_rutas_portables.DocumentosEnDocker.test_pandoc_lee_copia_si_se_sustituye_la_entrada
```

## Remaining native Linux check

The present host provides Windows, Docker Desktop and WSL2. An independent
Linux host with all six engines is still required. Run the document tests
above and the following commands on that host with the [same versions](rc2.md)
where possible. Set `WHEEL` to the absolute path of the local rc2 wheel.
A new temporary environment and the script's independent caches keep
measurements separate from earlier installations.

```sh
venv_dir="$(mktemp -d)"
python3 -I -m venv "$venv_dir"
"$venv_dir/bin/python" -I -m pip install --no-index --no-deps "$WHEEL"
MAGICK_OCL_DEVICE=OFF "$venv_dir/bin/python" -I -B bench/comparativa-2026/linux_rc2.py --seis
```

The six-engine comparison expects all 235 entries from rc2. A different
engine build can produce legitimate discrepancies. Review the listed pairs
and environment before calling any discrepancy a regression.
