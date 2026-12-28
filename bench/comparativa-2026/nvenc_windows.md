# Windows NVENC and conversion performance

**Measured on 27 December 2026.** FileX rc2 at `3dcfc2f`, Windows x64,
Python 3.11.18 and an RTX 5060 Laptop GPU with 8,151 MiB reported memory.
The optional [launcher](../../scripts/nvenc_windows.py) runs from the
checkout. The rc2 wheel, system driver and installed FFmpeg are unchanged.

## Hardware diagnosis

The driver 592.27 reported NVENC API 13.0 through
[`NvEncodeAPIGetMaxSupportedVersion`](https://docs.nvidia.com/video-technologies/video-codec-sdk/13.1/nvenc-video-encoder-api-prog-guide/index.html).
With 5,244 MiB free and a 4,096 MiB guard, the installed FFmpeg 8.1.2 Full
failed direct H.264, HEVC and AV1 probes. Each reported required API 13.1,
found API 13.0 and minimum driver 610.00. The [SDK 13.1 requirements](https://docs.nvidia.com/video-technologies/video-codec-sdk/13.1/read-me/index.html)
also specify driver 610 or later. Lowering the guard alone left a separate
driver incompatibility.

| FFmpeg Full | Minimum MiB | Free MiB before jobs | Result on four samples |
|---|---:|---:|---|
| 8.1.2 | 4,096 | 5,311 | Probe failed with code −40. CPU output verified. |
| 8.0.1 | 6,000 | 5,311 | Memory check selected CPU before probing. |
| 8.0.1 | 4,096 | 5,353 | Hardware verified for all four. |

The [per-job records](nvenc_windows.csv) cover H.264 and HEVC at 8 bits and
AV1 at 8 and 10 bits. FFprobe decoded 24 frames at the requested pixel
format in each 320 × 180 sample. The strict diagnostic checks both the
decision recorded during conversion and the output metadata. The 8.0.1
Essentials build also passed NVENC but lacked libsvtav1, so the profile
uses Full to retain CPU fallback for AV1. A separate HEVC conversion of
the two-track MKV passed six FileX checks and retained both AAC tracks.

## Measured Full HD performance

The [video runs](video_windows.csv) used a synthetic 48-frame, 1920 × 1080,
24 fps FFV1 clip without audio. One process alternated CPU and GPU order
for ten pairs per codec. The CPU control limited the candidate list to
the same build's software encoder. The hardware arm retained normal FileX
selection, locking and memory checks. Every output was checked for its
encoder, codec, dimensions, pixel format and decoded frame count. The
second series passed all 60 conversions. A first series stopped when a
HEVC job selected libx265. The cause of that isolated fallback is unknown.
It was excluded in full. The benchmark now logs the decision on a fallback.

Median wall time covers the FileX conversion call, including verification
and guard checks. It excludes source preparation, setup, external FFprobe
and SSIM checks. Discard the first pair per codec, leaving nine per arm.
The GPU runs had the same output sizes and scores across all repetitions.

| Codec | CPU ms | NVENC ms | CPU / NVENC | Bytes CPU / NVENC | SSIM CPU / NVENC |
|---|---:|---:|---:|---:|---:|
| H.264 | 1,307.99 | 869.10 | 1.50× | 478,197 / 1,191,603 | 0.975185 / 0.981017 |
| HEVC | 4,645.04 | 883.10 | 5.26× | 1,103,001 / 1,486,358 | 0.980606 / 0.982579 |
| AV1 | 3,023.45 | 929.43 | 3.25× | 1,789,317 / 1,969,816 | 0.980642 / 0.983361 |

FileX uses encoder-specific default quality controls. File size and SSIM
differ between arms. These measurements establish performance at the
tested defaults on one shared host. They do not establish equal-quality
speedups or a safe minimum for arbitrary inputs. Free memory readings
before the 60 jobs ranged from 5,271 to 5,341 MiB. Exactly 4,096 MiB
available was never observed.

## Windows startup cost

For the [I1 PNG control](imagen_windows.csv), fresh CLI calls took a median
1,988.457 ms versus 144.628 ms per call with one reused FileX instance.
Initialization of that instance took 1,475.257 ms after imports. Ten
alternating pairs remained after discarding one warmup pair. All 22 WebP
outputs had the reference SHA-256 and all six checks. Reuse amortizes
startup over repeated jobs. A separate instrumented CLI trace attributed
much of discovery time to computing the verifier's AST fingerprint and
scanning temporary work directories for abandoned jobs. Both checks remain
enabled. The [Linux CLI comparison](rc2.md#timing-on-the-same-i1-cli-workload)
used different hardware conditions and software. Its numbers cannot be
combined with this run.

## Reproduce

Use Python 3.11 or later and trusted local files. From the checkout on
Windows, place the two pinned executables in the directory below. Skip
download and extraction when they are already available. The archive
digest comes from the [WinGet 8.0.1 manifest](https://github.com/microsoft/winget-pkgs/blob/master/manifests/g/Gyan/FFmpeg/8.0.1/Gyan.FFmpeg.installer.yaml).
The binaries are local to this workspace and excluded from Git.

```powershell
$folder = Join-Path $PWD '.venv-nvperf'
New-Item -ItemType Directory -Force -Path $folder | Out-Null
$zip = Join-Path $folder 'ffmpeg-8.0.1-full_build.zip'
if (Test-Path -LiteralPath $zip) { throw 'Choose an unused archive path' }
$url = 'https://github.com/GyanD/codexffmpeg/releases/download/8.0.1/ffmpeg-8.0.1-full_build.zip'
Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing -TimeoutSec 240
if ((Get-FileHash -LiteralPath $zip).Hash -ne '467CDE100A47ED4B03A897988AEB4A296890C1E2B2D2864204657D002BC5FB90') { throw 'Unexpected archive' }
tar.exe -xkf $zip -C $folder ffmpeg-8.0.1-full_build/bin/ffmpeg.exe ffmpeg-8.0.1-full_build/bin/ffprobe.exe
if ($LASTEXITCODE -ne 0) { throw 'Check the extraction directory' }
```

Use a fresh output path for each command. The launcher sets the memory
threshold and binary search path in its own Python process only. The
standard CLI continues using the usual environment.

```powershell
python -m scripts.nvenc_windows --comprobar hardware.json
python -m scripts.nvenc_windows corpus/video/patologico_2pistas.mkv pistas.mp4 --codec hevc
python -B -m unittest pruebas.test_perfil_nvenc
```

For the timing scripts, use a new PowerShell session with the original
[engine setup](MANIFIESTO.md). Run the image control before selecting
the portable FFmpeg build. The timing scripts require unused CSV names.

```powershell
$env:PYTHONPATH = "$PWD"
$env:PYTHONHASHSEED = "0"
$env:MAGICK_OCL_DEVICE = "OFF"
python -B bench/comparativa-2026/imagen_windows.py imagen.csv
$bin = Join-Path $PWD '.venv-nvperf/ffmpeg-8.0.1-full_build/bin'
$env:PATH = "$bin;$env:PATH"
$env:FILEX_FFMPEG = Join-Path $bin 'ffmpeg.exe'
$env:GPU_LIBRE_MIN_MIB = "4096"
$env:GPU_GUARD = "abortar"
python -B bench/comparativa-2026/video_windows.py video.csv
```
