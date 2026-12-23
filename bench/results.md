# Phase 2 · Measurements on physical hardware

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/results.md)

Hardware: RTX 3060 12 GB (compute capability **8.6**, driver 572.61) · Windows 10 · Docker 29.4.3 · Python 3.11.9 · Node 22.23.2 · Go 1.22.5 FFmpeg: build N-121159 with `--enable-gpl --enable-libx264 --enable-libx265 --enable-cuda-llvm`

## 1. NVENC — what really speeds up the 3060

| Codifier | Result |
|---|---|
| `h264_nvenc` | ✅ works |
| `hevc_nvenc` | ✅ works |
| `av1_nvenc` | ❌ **`No capable devices found`** |

`av1_nvenc` listed in `ffmpeg -encoders` because the binary was compiled with support, but **Ampere (GA106) he's got no coder AV1 by hardware** — only decoder (`av1_cuvid` yes, it is. Confirmed by executing it, not assumed.

**Rule for FileX:** capacities **probation in time of execution**, not to be deduced from `ffmpeg -encoders`. A failed attempt `av1_nvenc` must automatically degrade to `libsvtav1` on CPU.

### Transcoding 1080p30, 30 s, 4 Mbps
| Codifier | Time |
|---|---|
| `libx264 -preset medium` (CPU) | 12 852 ms |
| `h264_nvenc -preset p4` (GPU) | **3 901 ms** |

**Acceleration: 3,3×**, including decoding and start-up process. With decoding also on GPU (`-hwaccel cuda`) the advantage grows.

## 2. Cold Start — the Fact that Decides the Core Language

Average 25 runs **after heating** (critical: Without heating, Windows Defender inflated the newly compiled binary Go 41 ms to 110 ms).

| Process | Time | On the ground |
|---|---|---|
| `cmd /c exit` (process creation floor in Windows) | 49 ms | — |
| Go, compiled binary | **41 ms** | ~0 |
| Python, naked interpreter | 60 ms | +19 ms |
| Node.js | 74 ms | +33 ms |
| Python + `argparse,json,pathlib,subprocess` | 85 ms | +44 ms |
| **`ffmpeg -version`** (just start the engine) | **61 ms** | +20 ms |
| **`magick` converting a PNG 64×64** | **73 ms** | +32 ms |

### Interpretation — corrects the usual intuition
1. **In Windows, creating a process costs ~40-50 I'll do what I do.** It's the ground, and it's not up to language.
2. **Choosing Go/Rust instead of Python saves ~44 ms by invocation.** Real, but modest.
3. **Any conversion also starts an external motor**: FFmpeg costs 61 just in existence, magick 73 ms for a image of 64×64 (of which ~30 ms are useful work).

I mean, a CLI invocation costs **+ motor ≈ 100-160 ms**, and the language of the core only controls ~40 more than that figure.

4. **For the MCP server, cold startup is almost irrelevant**: the process starts once and remains alive. Rust/Go’s advantage is charged only in the CLI and watcher.

**Conclusion:** the argument "Rust for booting" is much weaker than it seemed. The real lever is not language, it is **avoid processes**: keep the AI sidecar alive and the expensive engines (LibreOffice takes seconds to start; Gotenberg exists precisely for that).

## 3. Test Corpus generated (`corpus/`)
17 files in 5 categories, including pathological cases separating projects:
- `pdf/patologico_escaneado.pdf` — **without text layer** (verified with `gswin64c -sDEVICE=txtwrite`: empty output), tilted 1,7° with sound of gaussian.
- `pdf/tipico_texto.pdf` — with removable (verified) text layer. Contrast to decide OCR vs direct extraction.
- `video/patologico_2pistas.mkv` — 2 audio tracks, to test flow mapping.
- `imagen/patologico_16bit.tif` — 4000×3000 to 16 bits, 72 MB. Memory and color loss test.
- `datos/patologico_bom.csv` — BOM UTF-8, commas inside the field, eslayerd quotes, embedded line step and non-ASCII characters.

## 4. Motors present and absent in the machine
Installed: **ffmpeg** (with NVENC and GPL), **ImageMagick 7.1.2**, **Ghostscript 10.07**, Node 22, Go 1.22.5, CUDA toolkit 11.2, Docker, WSL2 (Ubuntu).
Aussentants: **libvips, LibreOffice, Pandoc, Tesseract, qpdf, Calibre, Inkscape, DuckDB, uv, bun, cargo**.

With ~4 of the ~12 ecosystem engines present, `can_register()` (the transmute pattern) ceases to be a detail: **is the difference between starting with reduced capacities or not starting**.
