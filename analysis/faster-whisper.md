# faster-whisper — `SYSTRAN/faster-whisper`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/faster-whisper.md)

25k stars · **MIT** · Python · 4k lines

**Verdict: adopt such as for audio and video to text. Decision without discussion.**

Whisper reimplemented on CTranslate2. 4k lines: a thin wrapper and well done on a C runtime++.

`faster_whisper/utils.py` list the models, including **`large-v3`** and the distiled **`distil-large-v3`** and `distil-large-v2`, significantly faster with minimal quality loss.

**In the 3060:** `large-v3` in `float16` occupies around 5 GB of VRAM. Head with slack in 12 GB, leaving room for Surya to coexist.

Competitive detail: **SnapOtter packet alone `faster-whisper-small`** (`packages/ai/python/transcribe.py`) to not inflate your Docker image. FileX, being local, does not have that restriction and can offer `large-v3` from the first day. It is a free quality advantage.

Selection of device identical to that of SnapOtter: `cuda` with `float16` if there is GPU, `cpu` with `int8` good degradation pattern, copyable.
