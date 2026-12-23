# Surya and Marker — `datalab-to/surya` and `datalab-to/marker`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/surya-marker.md)

Surya: 21.3k stars · Apache-2.0 · 13.5k lines · 15 CUDA Marker files: 38.9k stars · Apache-2.0 · 16.5k lines · 7 CUDA files

**Verdict: Surya is the piece that materializes FileX's competitive advantage, because it makes OCR on GPU right where SnapOtter resigns.**

**Surya** makes OCR, machining analysis, reading order and recognition of tables in more than 90 languages. **Marker** is the PDF layer to Markdown built on Surya.

### The data that matters for your hardware
`surya/settings.py:100-102`:
```python
# bfloat16 needs an Ampere+ GPU (compute capability >= 8.0). On older cards
# (e.g. T4 / Turing) vllm refuses to start with bf16 -- set float16 there.
VLLM_DTYPE: str = "bfloat16"
```
**Your RTX 3060 is compute capability 8.6**, verified with `nvidia-smi --query-gpu=compute_cap`. It meets the requirement: enters the fast path of bfloat16, not the compatibility. Lot sizes are configurable (`DETECTOR_BATCH_SIZE`, `FAST_LAYOUT_BATCH_SIZE`) to adjust to 12 GB.

Marker autodetects the device: `TORCH_DEVICE_MODEL` returns `cuda` if `torch.cuda.is_available()`.

**Both Apache-2.0**, without copyleft obligations. Notice: *weights of models* can carry own license. Verify in Hugging Face before any commercial use, because code and weights are licensed separately.

**Position in FileX:** Surya and Marker on GPU are the direct response to the lock `device !== "cpu"` snapOtter. It is the most defending advantage detected in all of the research.
