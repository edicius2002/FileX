# GPU: workloads accelerated by the RTX 3060 (12 GB, compute capability 8.6)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-gpu.md)

## The sharing of the ecosystem

| Repo | CUDA/NVENC lighters | Accelerate? |
|---|---:|---|
| ConvertX | 0 | ❌ |
| VERT | 0 | ❌ (WASM: impossible by design) |
| transmute | 0 | ❌ |
| gotenberg | 0 | ❌ |
| morphos | 0 | ❌ |
| Stirling-PDF | 0 | ❌ (571k Java lines, not a) |
| **SnapOtter** | **46** | ✅ partial |
| docling | 37 | ✅ |
| MinerU | 15 | ✅ |
| southya | 15 | ✅ |
| marker | 7 | ✅ |
| faster-whisper | 5 | ✅ |
| markitdown | 0 | ❌ (he doesn't need it) |
| OCRmyPDF | 0 | ❌ (Tesseract is CPU) |

**The ecosystem is split in two.** Conversion orchestrators ignore the GPU completely; the documentary AI engines use it thoroughly. Only SnapOtter crosses the line, and incompletely.

## Measured in your machine

### Video (ver `bench/results.md`)
| Codifier | Status | 1080p30, 30 s |
|---|---|---|
| `h264_nvenc` | ✅ | **3 901 ms** |
| `hevc_nvenc` | ✅ | — |
| `av1_nvenc` | ❌ `No capable devices found` | — |
| `libx264` (CPU) | ✅ | 12 852 ms |

**3,3× acceleration.** Ampere doesn't have a coder AV1 by hardware (yes decoder `av1_cuvid`), despite the fact that `ffmpeg -encoders` list `av1_nvenc`: the binary was compiled with support that the card does not have. **Smiling in execution, never trust the encoder list.**

### Documents and AA
- **Surya**: `VLLM_DTYPE = "bfloat16"` requires compute capability ≥ 8.0. **You 3060 is 8.6**: enter the fast way (T4) no.
- **Docling**: `AcceleratorDevice` with `AUTO/CPU/CUDA/cuda:N/MPS/XPU` and `cuda_use_flash_attention2`, in Ampere.
- **Marker**: autodetecta (`torch.cuda.is_available()` → `cuda`).
- **faster-whisper**: `large-v3` in float16 occupies one 5 GB. Head next to Surya in 12 GB.

### Proposed VRAM budget (12 288 MiB)
| Component | VRAM approx. |
|---|---:|
| faster-whisper `large-v3` fp16 | ~5 GB |
| Surya (detction + recognition + machining)) | ~3-4 GB |
| Margin for NVENC and peaks | ~2 GB |
| **Total** | **~11 GB, adjusted but viable** |

Charge Docling **and** Surya **and** whisper at the same time is risky **download by inactivity**: keep the model warm and release the rest instead of preloading all.

## The two specific gaps of FileX

1. **OCR on GPU.** SnapOtter blocks the OCR on CPU by design: `ocr-runtime-dispatcher.ts:1033` throw exception if `result.device !== "cpu"`. Surya in the 3060 it's much faster and more accurate. **No one today offers OCR accelerated on a universal converter.**
2. **NVENC in video conversion.** No orchestrator uses it, not even those who already integrate FFmpeg. It is a change of a line in the invocation with 3,3× back measured.

Both are cheap to implement and none exists on the market. Along with the multi-high graph (`00-hueco-multisalto.md`) and MCP, form the four FileX differentiators.
