# Windows NVENC under longer and 4K workloads

## Measured on 27 December 2026

All [nine Windows runs](nvenc_largo.csv) received an `ok` verdict with
the requested NVENC encoder. Each short output decoded to 120 frames.
The 60-second Full HD HEVC conversion retained all 1,440 frames and
produced 38,495,725 bytes with SSIM 0.994776. Its FileX call took 3.177 s,
including 3.150 s reported by the engine. This is one timed observation
on a shared host. A one-minute source exercised the GPU for only a few
seconds.

| Output | CQ | Bytes at each CQ | Size reduction | SSIM at each CQ |
|---|---:|---:|---:|---:|
| Full HD H.264 | 30 → 34 | 2,714,359 → 1,660,398 | 38.83% | 0.992286 → 0.986614 |
| Full HD HEVC | 28 → 32 | 3,393,796 → 2,121,108 | 37.50% | 0.995297 → 0.989115 |
| Full HD AV1 | 30 → 34 | 4,709,642 → 3,544,466 | 24.74% | 0.997428 → 0.995692 |
| 4K HEVC | 28 → 32 | 12,900,627 → 7,929,293 | 38.54% | 0.996004 → 0.990592 |

The four smaller files all scored lower on SSIM. The strongest size
reduction with an SSIM above 0.99 on these short inputs was 4K HEVC at
CQ 32. That choice applies only to the sample tested. To request it on a
configured installation, pass `{"codec_video": "hevc", "crf": 32}` to the
FileX Python API. Production defaults remain unchanged.

There were 53 telemetry samples across nine jobs. The highest observed
temperature was 58 °C during the one-minute input. The minimum observed
free memory was 4,841 MiB in both 4K runs. The same 4K jobs reached 100%
encoder utilization in at least one reading. Some short jobs recorded
zero peak utilization because of the sampling interval. These readings
cannot establish sustained thermal stability or performance with only
4,096 MiB available. The tests cover one synthetic pattern per resolution
and one encode per case. They exclude real-world scene changes, long
audio tracks and sustained concurrent sessions.

Local negative controls rejected insufficient VRAM, missing telemetry,
a temperature at the stop threshold, the wrong frame count and a simulated
software fallback. A sample with 4,096 MiB free at 81 °C passed the
threshold check.

## Separate thermal load

A [direct FFmpeg control](../../scripts/nvenc_termico.py) paced a
3840 × 2160 testsrc2 generator at 60 fps for 46 seconds. The same
portable FFmpeg build used `hevc_nvenc`, CQ 28 and variable bitrate.
It reported all 2,760 frames and the end-of-stream marker after 46.187 s.
This control uses the null muxer, so it measures sustained encoder
activity only. The nine FileX cases above provide the output checks.

Across [132 GPU readings](nvenc_termico.csv), temperature started at 58 °C,
peaked at 61 °C and ended at 60 °C. The median temperature was 60 °C
in both the first and last ten seconds with reported frames. The 128
running samples with positive frame counts had a minimum of 4,790 MiB
free, median encoder utilization of 60% and a peak of 84%. The lowest
free memory across all samples was 4,522 MiB before starting FFmpeg.
Neither stop threshold was reached.

The [three-minute repeat](nvenc_termico_180.csv) completed 10,800 frames
in 180.015 s at the requested pace. Across 518 readings, temperature
peaked at 63 °C and free memory stayed at or above 4,416 MiB. The median
temperature for each successive minute with reported frames was 62, 61
and 61 °C. The 514 active readings had 52% median encoder utilization
and a 78% peak. This was a paced encoder test with no output file.
Full sustained saturation, longer sessions, other GPUs and operation at
exactly 4,096 MiB free remain untested.

## Method

This follow-up uses the [portable Windows profile](nvenc_windows.md)
with FFmpeg 8.0.1 Full, an RTX 5060 Laptop GPU and driver 592.27. It
uses CPU-generated H.264 sources from FFmpeg testsrc2 at 24 fps with
libx264, CRF 16, ultrafast and four threads. The five-second scenes are
1920 × 1080 and 3840 × 2160. Stream copying the first scene twelve times
produces a 60-second, 1,440-frame Full HD input. All clips are silent.

The [harness](../../scripts/nvenc_largo.py) uses the FileX machine lock,
checks free GPU memory before each conversion and stops if a sample
reports less than 4,096 MiB free or at least 82 °C. These limits apply to
this experiment. A monitor queries nvidia-smi after each 250 ms wait.
Readings include all GPU users, and short peaks can fall between samples.
The conversion timer includes FileX verification. It excludes source
creation, initial engine discovery, lock acquisition and the independent
output checks. The first call per codec can include hardware probing.

The harness requires FileX to accept the output and the MP4 comment to
record the exact hardware encoder requested. FFprobe counts decoded frames
and checks the codec, dimensions and 8-bit YUV 4:2:0 format on both sides.
FFmpeg calculates full-frame SSIM after aligning decoded frames by index.
The score compares against the compressed source. Higher values indicate
greater structural similarity. FileX maps its `crf` request to `-cq` in
NVENC variable bitrate mode. Each short pair raises the default CQ number
by four while holding all other settings fixed.

## Reproduce

Use the [profile setup](nvenc_windows.md#reproduce), a fresh Python process
and an unused CSV filename. Run from the repository root. Keep 2 GiB free
for temporary files. The harness removes its temporary clips on exit.

```powershell
python -B -m scripts.nvenc_largo nvenc-long.csv
python -B -m scripts.nvenc_termico nvenc-thermal.csv
python -B -m scripts.nvenc_termico nvenc-thermal-180.csv --seconds 180
```
