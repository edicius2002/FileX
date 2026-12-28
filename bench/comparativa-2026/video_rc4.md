# Video compression profiles

The optional `perfil_video` parameter requires `codec_video` and an MP4 or MKV
target. The three profiles set constant quality using the selected encoder.
NVENC uses CQ in variable bitrate mode. CPU fallback uses CRF. Equal
numbers across these encoders do not imply equal visual quality.
Avoid combining the profile with `bitrate_video`, `crf`, stream copy or
frame extraction. FileX rejects conflicting requests before an NVENC probe.

| Profile | H.264 | HEVC | AV1 |
|---|---:|---:|---:|
| `calidad` | 26 | 24 | 26 |
| `equilibrio` | 30 | 28 | 30 |
| `reduccion` | 34 | 32 | 34 |

With an explicit codec, `equilibrio` gives the same FFmpeg command as the
previous default. Existing requests without these parameters are unchanged.
For example, pass `{"codec_video":"hevc","perfil_video":"reduccion"}` as
conversion parameters. CLI JSON reports `perfil_video`, `calidad_constante`
and `codec_video_real` in the step's `video` object.

## Windows

From the checkout, the [optional Windows launcher](../../scripts/nvenc_windows.py)
first checks the [portable installation](nvenc_windows.md#reproduce).
When that directory is absent, it can use a copy of the same FFmpeg 8.0.1
Full and FFprobe binaries from an absolute directory on PATH. Both SHA-256
values must match. If the private installation exists but fails validation,
the command stops. The launcher configures the child environment for this
invocation only and retains the 4,096 MiB free-memory guard.

```powershell
python -B -m scripts.nvenc_windows input.mkv output.mp4 --codec hevc --perfil reduccion --json
```

The launcher supports MP4 output only. If NVENC cannot be used, read
`degradado_motivo` in the conversion JSON. The software encoder can still
complete the request. To require hardware in a diagnostic run, use
`python -B -m scripts.nvenc_windows --comprobar new-report.json`.

## CPU measurements

All [nine CPU conversions](video_rc4_cpu.csv) passed on Windows with
FFmpeg 8.0.1 Full. Each output decoded to 120 frames at 640 × 360. The
[test script](video_rc4.py) simulates unavailable NVENC at the capability
probe and runs the real CPU encoder, FileX verifier, FFprobe frame checks
and FFmpeg SSIM comparison. It checks the selected profile, CRF number
and codec as well as the monotonic relationship on this short clip.
Each series lists `calidad`, `equilibrio` and `reduccion` in that order.

| CPU encoder | Bytes | SSIM | Savings from equilibrio to reduccion |
|---|---|---|---:|
| libx264 | 336,118 / 204,916 / 148,118 | 0.991618 / 0.983273 / 0.975017 | 27.72% |
| libx265 | 453,255 / 308,076 / 169,657 | 0.995276 / 0.990836 / 0.981451 | 44.93% |
| libsvtav1 | 589,811 / 505,011 / 407,405 | 0.996420 / 0.995310 / 0.993500 | 19.33% |

Every size reduction came with a lower SSIM. The input was a five-second
synthetic pattern without audio. Other jobs were active on the host,
so elapsed times are diagnostic only. The CPU and GPU experiments use
different resolutions. To repeat from the checkout with the portable
build in place, set `PYTHONPATH` to the checkout root and run
`python -B bench/comparativa-2026/video_rc4.py cpu.csv`.

## NVENC follow-up

The first attempt stopped before encoding because free memory was
3,233 MiB. A later attempt began with 4,989 MiB available but another
job held the GPU lock. Neither attempt produced an output. The final
attempt began with 4,981 MiB available. All [12 NVENC jobs](video_rc4.csv)
passed with 120 decoded frames per output. Across the sampled conversions
the GPU reached 70 °C and retained at least 4,575 MiB free. The
`equilibrio` and `reduccion` sizes and SSIM scores matched the
[rc3 numeric settings](nvenc_largo.md). Each series below again lists
`calidad`, `equilibrio` and `reduccion` in order.

| NVENC output | Bytes | SSIM | Savings from equilibrio to reduccion |
|---|---|---|---:|
| Full HD H.264 | 4,226,629 / 2,714,359 / 1,660,398 | 0.996801 / 0.992286 / 0.986614 | 38.83% |
| Full HD HEVC | 4,977,458 / 3,393,796 / 2,121,108 | 0.997890 / 0.995297 / 0.989115 | 37.50% |
| Full HD AV1 | 6,055,823 / 4,709,642 / 3,544,466 | 0.998537 / 0.997428 / 0.995692 | 24.74% |
| 4K HEVC | 13,726,725 / 12,900,627 / 7,929,293 | 0.996027 / 0.996004 / 0.990592 | 38.54% |

Use the portable pair for this [benchmark](../../scripts/nvenc_largo.py).
The same synthetic inputs, encoder settings, frame and pixel format checks,
SSIM calculation and guards as the [rc3 run](nvenc_largo.md#method) apply.
Each sample contains 120 frames over five seconds with no audio. FileX
must record the requested profile, quality number and hardware encoder.
The harness checks the order of both size and SSIM for this specific input.
SSIM compares decoded pictures to the input clip. One conversion per
setting cannot establish repeatable timings. Workload, source codec,
presentation motion and CPU fallback can all change output sizes.

```powershell
python -B -m scripts.nvenc_largo video-rc4.csv --perfiles
python -B -m unittest pruebas.test_perfiles_video pruebas.test_perfil_nvenc pruebas.test_nvenc_largo
```
