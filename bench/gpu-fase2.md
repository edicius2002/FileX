# GPU evaluation · Phase 2 and OCR feasibility

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/gpu-fase2.md)

**Machine:** RTX 3060 12 GB (compute capability 8.6), driver 572.61, 12 CPU, Windows threads 10.
**Date:** 2026-08-19. **Test harness:** `bench/lib/harness.sh` (exclusive lock `fase2`, medium, `peak_vram`).
**Scripts:** `bench/scripts/ocr_*.py`, `bench/scripts/whisper_precision.py`, `bench/scripts/gen_corpus_ocr.sh`.
**Outputs:** `bench/salidas-fase2/`. **Crude records:** `bench/logs/fase2_*.log`.

---

> ## ⚠️ AVISO AÑADIDO 21/08/2026 — the figures of CER d2 and d3 DO NOT measure the engines
>
> **The figures in this report are those that were measured and retained as.** What changes is their interpretation, and only for difficulties **2 and 3**.
>
> **The harness of this phase rasterized all PDFs to 200 dpi.** Verified about the corpus:
> `corpus/pdf/escaneado_d2.pdf` and `escaneado_d3.pdf` they carry a image embedded in **647×850 px on a page 465,84×612 pt = 100 native dpi**. Rasterize them to 200 dpi is **interpolar ×2**, which converts the JPEG q25 grain into stains of the size of a stroke. (To `patologico_escaneado.pdf`, 1294×1792 on 465,84×645,12 pt = **200 native dpi**, the harness was correct; d0 and d1 are not
> affected in the same way.)
>
> **Consequence:** d2 and d3 markings of tables §1, §3, §4 and §5 —RapidOCR 65,8 %, PaddleOCR 75,9 %, EasyOCR 57,0 % of CER in d3— **are not valid as a measure of the engine's ability to a degraded document**: they measure that much ×2 interpolation. **A native dpi, PaddleOCR solves d3 with 2,5 % of CER**, confirmed three times independently.
> The conclusion "in d3 the three fail" is **false**.
>
> **What does survive as real asymmetry between engines:** **RapidOCR does not resolve d3 to any resolution** (better case 53,2 %). It is model limit, not preprocessed.
>
> The measuring chain is faithful: control `ctrlppp200` reproduce these marks **exactly, 4 of 4**.
> The bias is located in the choice of dpi of the harness, not in the instrument.
>
> **Details, dpi matrix × deskew and design consequences: `bench/ocrmypdf.md` §3.4 and §8.**
> **PENDING:** repeat this phase by rasterization native ppps.

---

## 0. Verdict, first

**Yes, competitive gap no. 4 (GPU-accelerated RCU) is achievable, and it comes out cheaper than the phase 1 I was afraid.** No need for a surya, no marker, no vLLM, no Docker.

| Question | Response to measure |
|---|---|
| Can docling make OCR on GPU? | **Yes**, two different tracks, both verified |
| What is the cheapest way? | `RapidOcrOptions(backend="torch")` — **0 bytes of new installation**, use the torch cu124 that is already in |
| What's the fastest? | `onnxruntime-gpu==1.22.0` + a `rapidocr_params` of two lines |
| Real acceleration, complete docling pipe | **3,1× compared with all-CPU**; **2,2× compared with the stage state 1** |
| Acceleration of isolated OCR | **4,2×** RapidOCR · **10,8×** PaddleOCR · **17,0×** EasyOCR |
| Cost in VRAM | **+1 555 MiB** (backend torch) a **+2 127 MiB** (onnxruntime-gpu) |
| Head above the phase profile 1? | **Yes**: peak 7 702 MiB with whisper `large-v3` resident + OCR-GPU + NVENC, **4 586 Free MiB** |
| More precise motor | **PaddleOCR** (0 % error up to d2), followed by RapidOCR (1,3 %) |
| Lower integration coste | **RapidOCR via docling** — already installed, same API, same process |

**Recommendation:** docling + RapidOCR with `backend="torch"`. It's real GPU, it doesn't cost a new package, it doesn'T touch `onnxruntime`, and avoids the risk of degrading the CUDA installation that destroyed the phase 1. `onnxruntime-gpu==1.22.0` is the next step if you want the 10 % extra speed, in exchange for 346 MB on disk and undocumented parameter.

**PaddleOCR installed without a single mistake and is the most accurate, but lives in its own venv 3,7 GB with its own runtime CUDA.** It's the quality option, not the default option.

---

## 1. Task D — A Corpus of OCR that does discriminate

The suspicion of the order was correct: `corpus/pdf/patologico_escaneado.pdf` it's too clean. **The six engines/configurations solve it with editing distance 0.** As a comparative test, it's worth nothing.

I'll generate three progressively worse variants with ImageMagick 7.1.2 (`bench/scripts/gen_corpus_ocr.sh`), **with the identical reference text** to measure editing distance against the same known chain:

`DOCUMENTO ESCANEADO` · `Texto que solo existe como pixeles.` · `Debe recuperarse con OCR.`

| Variant | dpi | Inclination | Ruido gaussiano | Cross-check | Defocus | JPEG | Size |
|---|---|---|---|---|---|---|---|
| `patologico_escaneado.pdf` (d0, it already existed) | 200 | 1,7° | mild | full | — | — | 8,56 MB |
| **`escaneado_d1.pdf`** | 150 | **+3°** | 0,30 | `+level 8%,92%` | — | q60 | 85 kB |
| **`escaneado_d2.pdf`** | 100 | **−5°** | 0,55 | `+level 22%,80%` | 0,6 px | q40 | 42 kB |
| **`escaneado_d3.pdf`** | 100 | **+5°** | 0,90 | `+level 38%,72%` | 1,1 px | q25 | 41 kB |

Methodological detail that cost an iteration: `-level` **increase** the contrast; the one that
**reduces** is `+level`. The first batch was deceptively cleaned by that sign. Also the noise has to be applied **after** to compress the range, or the cut to black/white eats it.

The result is a scale that really discriminates against:

- **d0 and d1**: all engines are right 100 %. Control services.
- **d2**: separates EasyOCR (43 % of RapidOCR (1,3 %) and PaddleOCR (0 %).
- **d3**: nobody gets back more than the headline, it's the floor of the scale.

> ⚠️ **FIXED on 21/08/2026 (see header warning).** «d3 breaks everyone» is an artifact of harness:
> d2 and d3 are **100 native dpi** and rastered 200. Native dpi **PaddleOCR solves d3 with 2,5 % of CER**; RapidOCR does not solve it to any resolution. `bench/ocrmypdf.md` §3.4.

`escaneado_d3.pdf` remains readable to a human — I visually verified — so measure the real margin that remains to be won, not an impossible.

---

## 2. Task A — Can you docling make OCR on GPU? Yes, and in two ways

### A.0 — What OCR engines docling offers 2.120.3

```
OcrEngine: ['auto', 'easyocr', 'tesseract_cli', 'tesseract', 'ocrmac', 'rapidocr']
```

AND `RapidOcrOptions` accepts four backends of inference:
`onnxruntime`, `openvino`, `paddle`, `torch`.

| Engine | Accept GPU? | Status in this machine |
|---|---|---|
| `rapidocr` + `onnxruntime` | Yes, with `onnxruntime-gpu` **and an override** | **Measured** — see A.2/A.3 |
| `rapidocr` + `torch` | **Yes, without installing anything** | **Measured** — see A.4 |
| `rapidocr` + `paddle` | Yes, in theory | **Untested**: I would demand `paddlepaddle-gpu` inside `.venv-ai`, the conflict torch/paddle that the commission ordered to avoid |
| `rapidocr` + `openvino` | No (it's CPU/iGPU Intel) | Irrelevant in NVIDIA |
| `easyocr` | Yes (`use_gpu=True`, go for torch) | **Measured** — see §3 |
| `tesseract` / `tesseract_cli` | **No**, Tesseract is CPU by design | **Not installed** in the machine (`which tesseract` → I didn't install it: even if it worked, it wouldn't bring GPU, which is what was being measured |
| `ocrmac` | — | Just macOS |

### A.1 — First try: `onnxruntime-gpu` 1.29.0 → **silent failure, again**

Clean installation (uninstallation) `onnxruntime`, install `onnxruntime-gpu==1.29.0`, 148 MB).
Routine check:

```python
ort.get_device()               # -> 'GPU'
ort.get_available_providers()  # -> ['TensorrtExecutionProvider', 'CUDAExecutionProvider', 'CPUExecutionProvider']
```

**The two signals say there's GPU.** By creating the real session:

```
[E:onnxruntime:Default, provider_bridge_ort.cc:2395] Error loading
  "...\onnxruntime\capi\onnxruntime_providers_cuda.dll"
  which depends on "cublasLt64_13.dll" which is missing. (Error 126)
[W] Failed to create CUDAExecutionProvider. Require cuDNN 9.* and CUDA 13.*
session.get_providers()  # -> ['CPUExecutionProvider']
```

**`onnxruntime-gpu` 1.29.0 demands CUDA 13.** This machine has toolkits 12.6 and 12.8, and torch is compiled against 12.4. The session is created without exception and runs on CPU.

This is it **exactly the same pattern as the disaster `surya-ocr` in the phase 1**: the battery degrades to CPU without a single error, and is only detected if it is explicitly checked, but with an aggravating: here not even `get_available_providers()` it serves as a check, because
**list of suppliers that cannot be called**. The only valid verification is
`session.get_providers()` on a session already created.

> **Design Requirements for FileX:** verify the supplier **on a real session**, no on the list of available. `get_available_providers()` reflects how the package was compiled, not what the machine can execute.

### A.2 — Second attempt: `onnxruntime-gpu` 1.22.0 → **works**

`docling-slim` declares `onnxruntime-gpu<1.24`, so the version 1.29 that had installed was out of the rank that the authors themselves support. Instalé **1.22.0** (214,9 MB download, 346 MB on disk), which is compiled against CUDA 12.x + cuDNN 9.

```
ort 1.22.0  session.get_providers() -> ['CUDAExecutionProvider', 'CPUExecutionProvider']
```

PP-OCRv6 isolated detection model, entry 1×3×960×960, n=11, median:

| Provider | Median | Rank | VRAM |
|---|---|---|---|
| `CPUExecutionProvider` | **174,5 ms** | 169,6–180,2 | — |
| `CUDAExecutionProvider` | **15,0 ms** | 14,3–16,5 | +379 MiB |

**11,6× in the detection model.** There's the gap 4.

Operating detail: in Windows, `onnxruntime-gpu` need CUDA/cuDNN DLL on the search route. **No need to install cuDNN**: the ones that bring `torch 2.6.0+cu124` in
`torch/lib/` (`cudnn64_9.dll` and company) serve, enough
`os.add_dll_directory(os.path.dirname(torch.__file__) + "/lib")` before importing
`onnxruntime`. This machine worked even without that step, because the toolkits CUDA 12.6 and 12.8 they're already in the `PATH` of the system — but **FileX can't count on that** and must add the directory explicitly.

### A.3 — The docling fault: `use_cuda` he doesn't get to the engine

With the functional CUDA EP, docling **I was still doing OCR at CPU**. Instrumented
`onnxruntime.InferenceSession` to register the supplier of each session (`SONDA_ORT=1` in `bench/scripts/ocr_docling.py`):

```
{"evento":"sesion_ort","modelo":"PP-OCRv6_det_small.onnx","providers":["CPUExecutionProvider"]}
{"evento":"sesion_ort","modelo":"ch_ppocr_mobile_v2.0_cls_mobile.onnx","providers":["CPUExecutionProvider"]}
{"evento":"sesion_ort","modelo":"PP-OCRv6_rec_small.onnx","providers":["CPUExecutionProvider"]}
```

The cause is in `docling/models/stages/ocr/rapid_ocr_model.py`. Docling calculates `use_cuda` correctly and writes it where it is not read:

```python
params = {
    "Det.use_cuda": use_cuda,                      # <- docling escribe aquí
    "Cls.use_cuda": use_cuda,
    "Rec.use_cuda": use_cuda,
    "EngineConfig.paddle.use_cuda": use_cuda,      # <- y aquí para paddle
    "EngineConfig.torch.use_cuda":  use_cuda,      # <- y aquí para torch
    # There is no "EngineConfig.onnxruntime".use_cuda"
}
```

But `rapidocr/inference_engine/onnxruntime/provider_config.py` read it from somewhere else:

```python
self.cfg_use_cuda = engine_cfg.get("use_cuda", False)   # engine_cfg = EngineConfig.onnxruntime
```

**Docling stuffed `EngineConfig.paddle.use_cuda` and `EngineConfig.torch.use_cuda` but forget it
`EngineConfig.onnxruntime.use_cuda`.** Result: the default backend —onnxruntime — is the only one of the four that never sees the GPU.

It is arranged from the outside, without patching docling, using the escape `rapidocr_params`:

```python
RapidOcrOptions(
    backend="onnxruntime",
    rapidocr_params={
        "EngineConfig.onnxruntime.use_cuda": True,
        "EngineConfig.onnxruntime.cuda_ep_cfg.device_id": 0,
    },
)
```

With that, all three sessions go out `['CUDAExecutionProvider', 'CPUExecutionProvider']` and time per document falls from 1,16 s a 0,53 s.

> This is a debt of real integration: **an undocumented parameter that needs to be maintained** and that can be broken in any version of docling. It is the strongest argument in favor of the backend track `torch`, that doesn't need it.

### A.4 — `backend="torch"`: OCR on GPU without installing anything at all

RapidOCR 3.9.2 including a PyTorch engine (`rapidocr/inference_engine/pytorch/`) which loads the same PP-OCR models in format `.pth` and executes them with `torch`. As `.venv-ai` you got it
`torch 2.6.0+cu124`, **no need to install a unit**, and docling yes filled
`EngineConfig.torch.use_cuda` correctly, so **works without any override**:

```python
RapidOcrOptions(backend="torch")   # y AcceleratorDevice.CUDA. Eso es todo.
```

Verified in the two configurations `onnxruntime`:

| Environment | d0 | d1 | d2 | d3 | VRAM pico |
|---|---|---|---|---|---|
| with `onnxruntime-gpu` 1.22 installed | 0,74 s | 0,59 s | 0,54 s | 0,53 s | 3 692 MiB |
| with `onnxruntime` **CPU** 1.23.2 installed | 0,83 s | 0,66 s | 0,63 s | 0,59 s | 3 817 MiB |

The difference between both rows is noise from the remote session (the second batch came out with a peak of the 24 %). **The important thing is that the second row exists: the backend `torch` da OCR en GPU con `onnxruntime` CPU installed.** Downloading Cost: 62 MB of pesos `.pth`, that RapidOCR brings only the first time.

### A.5 — Table A: docling, complete pipe

Median of **n=9 hot conversions within the same process** (so the start of the interpreter or the load of models is not measured `tiempo / CER`.

| Configuration | d0 (200 dpi) | d1 (150 dpi, 3°) | d2 (100 dpi, −5°) | d3 (100 dpi, 5°) | VRAM pico | Cost of its own |
|---|---|---|---|---|---|---|
| `docling_cpu` — all CPU, fastocr/onnx | 1,80 s / 0,0 % | 1,62 s / 0,0 % | 1,61 s / 0,0 % | 1,59 s / 58,2 % | 2 141 MiB | **0** |
| `docling_cpu_torch` — all CPU, backend torch | 2,35 s / 0,0 % | 2,22 s / 0,0 % | 2,13 s / 0,0 % | 2,12 s / 58,2 % | 2 257 MiB | 0 |
| `docling_cuda_ocrcpu` — **phase status 1** | 1,29 s / 0,0 % | 1,16 s / 0,0 % | 1,07 s / 0,0 % | 1,09 s / 58,2 % | 2 968 MiB | +827 |
| **`docling_cuda_ocrgpu`** — onnxruntime-gpu | **0,71 s / 0,0 %** | **0,53 s / 0,0 %** | **0,48 s / 0,0 %** | **0,51 s / 58,2 %** | 4 268 MiB | **+2 127** |
| **`docling_cuda_torch`** — backend torch | 0,83 s / 0,0 % | 0,66 s / 0,0 % | 0,63 s / 0,0 % | 0,59 s / 58,2 % | 3 817 MiB | **+1 555** |
| `docling_easyocr_cpu` | 8,12 s / 0,0 % | 8,62 s / 0,0 % | 8,62 s / 40,5 % | 8,09 s / 75,9 % | 2 290 MiB | 0 |
| `docling_easyocr_gpu` | 0,98 s / 0,0 % | 0,76 s / 0,0 % | 0,77 s / 40,5 % | 0,90 s / 75,9 % | 5 122 MiB | +2 977 |

**Reads:**

- About d1, total acceleration is **1,62 → 0,53 s = 3,06×**. Faced with the state in which the phase 1 left the system (OCR on CPU with GPU layout), the gain is **2,19×**.
- **The output is identical on CPU and GPU, character to character, in the three configurations of RapidOCR and in the two of EasyOCR.** Moving the OCR to the GPU does not cost precision.
- The backend `torch` costs **572 MiB less than VRAM** that `onnxruntime-gpu` and it's just a 10–20 % slower, with the budget 8,7 GB of the phase 1, those 572 MiB matters.
- **Eye with backend `torch` on CPU**: 2,1–2,3 compared with 1,6 s de onnxruntime. If FileX decides backend by device, on CPU you should use `onnxruntime` and in CUDA `torch`.
- EasyOCR on CPU is **unusable** inside docling: 8,1–8,6 s per page, five times slower than RapidOCR. And above is the least accurate.

---

## 3. Task B — EasyOCR

**Installation: clean and without scares.** `pip install easyocr` in `.venv-ai` solved `torch` as *already satisfied* and he didn't try to touch it:

```
torch 2.6.0+cu124  cuda True  NVIDIA GeForce RTX 3060
```

Installed `easyocr-1.7.2`, `scikit-image-0.26.0`, `imageio`, `tifffile`, `python-bidi`,
`ninja`, `lazy-loader` and **degraded `sympy` of 1.14.0 to 1.13.1**, that's just what it is
`torch 2.6.0` order. Weight: 16 MB package, ~130 MB with units, **94 MB of models** (`craft_mlt_25k.pth` + `latin_g2.pth`) downloaded to `~/.EasyOCR`.

It's the opposite case of `surya-ocr` in the phase 1: **EasyOCR is the educated neighbor of the torch stack.** Declares `torch` without fixing version and pip respects it.

### Speed: is where the GPU is most noticed

Insulated motor, without docling, on the rasterized pages to 200 dpi, median n=9:

| | d0 | d1 | d2 | d3 |
|---|---|---|---|---|
| CPU | 6 660 ms | 6 972 ms | 6 998 ms | 6 345 ms |
| **CUDA** | **538 ms** | **410 ms** | **442 ms** | **513 ms** |
| **Acceleration** | **12,4×** | **17,0×** | **15,8×** | **12,4×** |

**EasyOCR is the engine that most wins with the GPU: up to 17×.** It is also the most VRAM consumes: **+2 079 MiB** isolated, **+2 977 MiB** inside docling.

### Precision: is the worst of all three

| Document | CPU | CER CUDA |
|---|---|---|
| d0 | 0,0 % | 0,0 % |
| d1 | 0,0 % | 0,0 % |
| **d2** | **43,0 %** | **43,0 %** |
| d3 | 57,0 % | **59,5 %** |

> ⚠️ **d2 and d3 measured with ×2 of over-sampling** (100 native dpi rasterized to 200). They are not worth as a motor capacity measure. See header warning and `bench/ocrmypdf.md` §3.4.

About d2, EasyOCR messes the lines and confuses characters:
`documento escaneado solo existe texlo con ocr debe recuperarse pixeles` — mix the reading order of the two sentences. RapidOCR on the same document is wrong in **one character** (`coma` instead of `como`).

**A detail that deserves constancy:** on d3, EasyOCR **is not determinist between CPU and GPU** (distance 45 vs 47). It is the only CPU/GPU discrepancy of the entire phase 2, and appears only when the entry is so degraded that the model works at the edge of its trust threshold. It does not invalidate anything, but **FileX cannot promise identical output between devices with EasyOCR**.

---

## 4. Task C — PaddleOCR

**Installation: correct to the first attempt, in separate venv, without touching `.venv-ai`.**

```
python -m venv .venv-paddle                                   # Python 3.11.9
pip install paddlepaddle-gpu==3.2.0 \
    -i https://www.paddlepaddle.org.cn/packages/stable/cu126/
pip install paddleocr                                          # -> paddleocr 3.7.0 + paddlex 3.7.2
```

`paddlepaddle-gpu` 3.2.0 brings your own runtime CUDA to wheels `nvidia-*` (`cublas 12.6.4.1`, `cudnn 9.5.1.17`, `cufft`, `curand`, `cusolver`, `cusparse`,
`nvjitlink`), so **does not depend on the toolkits of the system or on the DLL of torch**. That's precisely why you need your own venv: I would go for a second full set of CUDA bookstores next to those of torch.

Official verification:

```
GPU Compute Capability: 8.6, Driver API Version: 12.8, Runtime API Version: 12.6
PaddlePaddle works well on 1 GPU.
```

AND `torch` in `.venv-ai` continued `2.6.0+cu124 / True` after. **The isolation worked.**

**Cost: 3,73 GB of venv + 139 MB of models** (`~/.paddlex`). It is, with difference, the most expensive installation of the phase.

### Speed and precision

| | d0 | d1 | d2 | d3 |
|---|---|---|---|---|
| CPU | 2 446 ms | 2 424 ms | 2 546 ms | 2 221 ms |
| **GPU** | **274 ms** | **224 ms** | **217 ms** | **198 ms** |
| **Acceleration** | **8,9×** | **10,8×** | **11,7×** | **11,2×** |
| **CER** (identical CPU/GPU) | 0,0 % | 0,0 % | **0,0 %** | 75,9 % |

> ⚠️ **The 75,9 % d3 measures the ×2 of harness oversample, not the engine.** To the 100 native dpi document, **PaddleOCR solves d3 with 2,5 % of CER** (and with the image embedded without sterling, same). See header and header warning `bench/ocrmypdf.md` §3.4.

**PaddleOCR is the most accurate bank: the only one that solves d2 without a single error.** And on GPU it's just as fast as RapidOCR (198–274 ms compared with 210–275 ms), which makes sense —RapidOCR executes the same PP-OCR models, only exported to ONNX.

Counter-action measures:

- **Charge: 24,8 s en GPU** compared with 3,5–8,6 s from the others. It is the slowest start of the entire bank. For a resident sidecar is a unique cost; for a process on request is prohibitive.
- About d3 is the one who least recovers (only the holder): it is accurate or quiet, not invented.
- It needs separate process. Integrating it into FileX means **a second sidecar** with his own venv 3,7 GB and its own runtime CUDA competing for VRAM with the first.

---

## 5. Master comparison table of motors

Insulated motor on the rasterized pages 200 dpi (without the docling machining stage), median n=9. `Coste propio` = VRAM peak less the desktop base line.

> ⚠️ **The four columns of CER d2 and d3 are not valid as a capacity measure of the engines**:
> those two documents are of **100 native dpi** and here they rastered 200 (×2 interpolation).
> The Time Columns and VRAM **yes** native dpi: **PaddleOCR d3 = 2,5 %**; RapidOCR does not resolve d3 to any resolution (better case 53,2 %). See header and header warning `bench/ocrmypdf.md` §3.4.

| Engine | Disp. | Charge | VRAM Crest | d0 | d1 | d2 | d3 | CER d0 | CER d1 | CER d2 | CER d3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **RapidOCR** (PP-OCRv5 mobile, ONNX) | CPU | 3,5 s | +14 MiB | 967 ms | 924 ms | 763 ms | 827 ms | 0,0 % | 0,0 % | 1,3 % | 70,9 % |
| **RapidOCR** | **CUDA** | 8,6 s | **+1 344 MiB** | **275 ms** | **220 ms** | **211 ms** | **210 ms** | 0,0 % | 0,0 % | 1,3 % | 65,8 % |
| **EasyOCR** (CRAFT + latin_g2) | CPU | 5,3 s | +144 MiB | 6 660 ms | 6 972 ms | 6 998 ms | 6 345 ms | 0,0 % | 0,0 % | 43,0 % | 57,0 % |
| **EasyOCR** | **CUDA** | 5,5 s | **+2 079 MiB** | 538 ms | 410 ms | 442 ms | 513 ms | 0,0 % | 0,0 % | 43,0 % | 59,5 % |
| **PaddleOCR** (PP-OCRv5, is) | CPU | 3,9 s | +165 MiB | 2 446 ms | 2 424 ms | 2 546 ms | 2 221 ms | 0,0 % | 0,0 % | **0,0 %** | 75,9 % |
| **PaddleOCR** | **CUDA** | **24,8 s** | **+1 486 MiB** | **274 ms** | **224 ms** | **217 ms** | **198 ms** | 0,0 % | 0,0 % | **0,0 %** | 75,9 % |

GPU acceleration per motor (median over the four documents):

| Engine | Acceleration | Commentary |
|---|---|---|
| EasyOCR | **12,4–17,0×** | The one that wins the most, the one that VRAM costs the least |
| PaddleOCR | **8,9–11,7×** | The most precise, the one that takes the most |
| RapidOCR | **3,5–4,2×** | The least he wins... because his CPU version is already the fastest |

**Significant and contraintuitive reading:** RapidOCR wins "poco" with the GPU not because its GPU route is bad, but because **your CPU route is excellent** (763–967 compared with the 2,4 of Paddle and the 6,7 on GPU the three converge to ~200–500 ms. If compared **the best of CPU against the best of GPU**, the real gain of the gap 4 is
**763 → 198 ms = 3,9×**, no 17×. EasyOCR's big factors measure above all how bad it is to implement it on CPU.

**Comparibility note:** the isolated bank uses PP-OCRv5 *mobile* for RapidOCR, while docling solves PP-OCRv6 *small*. That's why the d3 CERs from tables A and this don't match exactly (65,8 % compared with 58,2 %). Within each table the comparison is homogeneous; between tables, no.

---

## 6. Task E.1 — `large-v3` compared with `distil-large-v3` about real voice

The phase 1 left the signal (`distil` produced a 16 % more characters than expected) but not measurement. Here it is, with WER and CER against the known reference.

**Corpus:** `corpus/audio/habla_jfk.flac` (11 s, known text) and `habla_largo.flac` (308 s, 28 repetitions). I added two realistic degradations in `bench/salidas-fase2/audio/`:

- `jfk_ruido` / `largo_ruido`: white noise added (`anoisesrc a=0.05`, `amix`)
- `jfk_telefono`: band 300–3 400 Hz re-sampled to 8 kHz (phone quality)

Reference (22 words): *"And so my fellow Americans ask not what your country can do for you ask what you can do for your country"*.

| Model | Task | Duration | Time | TR | Prob. language | Referral words ref/hip | **WER** | **CER** |
|---|---|---|---|---|---|---|---|---|
| `large-v3` | jfk clean | 11 s | 1,82 s | 6,0× | 0,912 | 22 / 22 | **0,00 %** | **0,00 %** |
| `large-v3` | jfk **with noise** | 11 s | 1,14 s | 9,6× | 0,954 | 22 / 22 | **0,00 %** | **0,00 %** |
| `large-v3` | jfk **telephone 8 kHz** | 11 s | 1,16 s | 9,5× | 0,936 | 22 / 22 | **0,00 %** | **0,00 %** |
| `large-v3` | long clean run | 308 s | 110,63 s | 2,8× | 0,966 | 616 / **616** | **0,00 %** | **0,00 %** |
| `large-v3` | long **with noise** | 308 s | 116,07 s | 2,7× | 0,942 | 616 / **616** | **0,00 %** | **0,00 %** |
| `distil-large-v3` | jfk clean | 11 s | 0,92 s | 11,9× | 0,978 | 22 / 22 | **0,00 %** | 0,00 % |
| `distil-large-v3` | jfk **with noise** | 11 s | 0,78 s | 14,2× | 0,986 | 22 / 22 | **0,00 %** | 0,00 % |
| `distil-large-v3` | jfk **telephone 8 kHz** | 11 s | 0,72 s | 15,2× | 0,980 | 22 / 22 | **0,00 %** | 0,00 % |
| `distil-large-v3` | long clean run | 308 s | 28,51 s | 10,8× | 0,989 | 616 / **641** | **4,55 %** | 4,59 % |
| `distil-large-v3` | long **with noise** | 308 s | 32,26 s | 9,5× | 0,985 | 616 / **637** | **4,38 %** | 3,95 % |

### The result is clean and not ambiguous

**`large-v3` transcribed the five cases with WER = 0,00 %.** It didn't fail with white noise and the phone band 8 kHz. The audio degradation I prepared **he couldn't make him make a mistake**.

**`distil-large-v3` in short clips and fails only in long.** The exact diagnosis, counting how many times the start of the sentence appears (the reference has 28):

| Output | "and so my fellow americans" | "ask not" | Words |
|---|---|---|---|
| `large-v3` long clean run | **28** | **28** | **616** |
| `large-v3` long with noise | **28** | **28** | **616** |
| `distil` long clean run | **29** | **30** | 641 |
| `distil` long with noise | **27** | **29** | 637 |

**It's not that `distil` understand the words worse: it is that it loses the thread in the seams between windows of 30 s.** Duplicate a fragment here, step another one there. `large-v3` nails the 28 exact repetitions in the two conditions.

### E verdict.1

| Criterion | `large-v3` | `distil-large-v3` |
|---|---|---|
| WER in short clips (≤30 s) | 0,00 % | **0,00 % — tie** |
| WER in long audio (308 s) | **0,00 %** | 4,4–4,6 % |
| Real time factor, long | 2,8× | **10,8× (3,9× faster)** |
| VRAM after loading | 3 077 MiB | **1 597 MiB** |
| VRAM peak in inference | 3 229 MiB | **1 711 MiB** |

**Loss of quality `distil` YES, IT'S ON THE MIND OF THE 1 518 MiB savings, but only below the window 30 s.** The rule for FileX:

- **Audio ≤ 30 s** (clips, voice notes, fragments): `distil-large-v3`. Misma precision, 4× faster, half of VRAM. There is no counterpart.
- **Long-range** (videos, podcasts, meetings): `large-v3`. A 4,5 % WER's transcription of an hour are hundreds of words invented or lost, and in subtitles the error accumulates as desincronization. It is not acceptable in a converter.
- If two simultaneous flows are needed, the second instance must be `distil` **and should attend to only short work**.

*(Noise note: the batch `distil` he came out with a spike 78 % GPU utilization — the worst of the entire phase — so its absolute times are the least reliable in the report. WER does not depend on the GPU load and is not affected.)*

---

## 7. Task E.2 — Docling on CPU versus CUDA: the phase 1 she stayed short

The phase 1 concluded that *"time is practically identical (6 % difference)"* between CPU and CUDA (13,5 compared with 14,35 s for three PDFs). **That conclusion was distorted by cold measurement**: the 13,5 s included the load of models, which dominates when there are only three documents on one page.

Mid **warm**, with n=9 conversions within the same process, the result changes completely.

### Just machematic (`do_ocr=False`) — layout and table structure models

| Document | CPU (n=9) | CUDA (n=9) | Acceleration |
|---|---|---|---|
| `tipico_texto.pdf` | 0,73 s / 0,68–5,46 | **0,13 s** / 0,12–4,99 | **5,6×** |
| `trivial.pdf` | 0,70 s / 0,67–0,79 | **0,11 s** / 0,10–0,12 | **6,4×** |

*(The maximum range in CUDA corresponds to the first repetition, which loads the models.)*

### Pipeline complete with forced OCR on the same PDF with text layer

| Document | CPU | CUDA + OCR-GPU | Acceleration |
|---|---|---|---|
| `tipico_texto.pdf` | 2,01 s | **0,58 s** | **3,5×** |
| `trivial.pdf` | 1,14 s | **0,29 s** | **3,9×** |

### Correction to phase 1

**The GPU provides 5,6–6,4× in the part of machetation**, not the 6 % that was deduced in cold, which the phase 1 measured really was the start cost, not the inference cost 8 of the phase 1 —*"FileX should rot small PDFs to CPU"*— **it should be revised**:

- It is correct if the sidecar loads the models on request (then the start dominates and the GPU does not compensate).
- **It's wrong if the sidecar is a resident**, that is just what the phase itself is 1 recommended at its point 1. With models already in VRAM, **each document leaves between 3,5× and 6,4× faster on GPU, whether large or small**.

The two recommendations of the phase 1 they contradicted each other, with the resident sidecar,
**everything goes to GPU**.

---

## 8. Updated VRAM co-existence and budget

`bench/scripts/coexistencia_ocr.sh` — whisper `large-v3` resident **+** docling with OCR in CUDA **+** NVENC 1080p transcoding `p7`, simultaneous:

| Step | Total VRAM | Increase |
|---|---|---|
| 0 · base line (written + remote session) | 2 271 MiB | — |
| 1 · + whisper `large-v3` resident | 5 346 MiB | +3 075 |
| 2 · + docling with OCR-GPU on-going | 6 118 MiB | +772 |
| 3 · + NVENC 1080p finished (rc=0) | 7 406 MiB | +1 288 |
| **Total sampling stencil** | **7 702 MiB** | **+5 431** |
| **Free VRAM remaining** | **4 586 MiB** | |

The three ONNX sessions were confirmed at `['CUDAExecutionProvider', 'CPUExecutionProvider']` all the test, and **docling kept 0,52–0,57 s/** with the shared GPU: without measurable degradation against the 0,48–0,53 s solo.

### Revised budget (on 8 888 MiB, the phase 1 assigned to FileX)

| Output | MiB | Change over phase 1 |
|---|---|---|
| whisper `large-v3` (inference peak) | 3 229 | −1 296 (adjusted measurement) |
| docling CUDA, layout + tables | 910 | = |
| **OCR on GPU, backend `torch`** | **+728** | **new** (1 555 − 827 already accounted for) |
| NVENC 4K | 743 | = |
| **Full profile summa with OCR-GPU** | **5 610** | |
| **Leftover breath** | **3 278** | |

**The GPU OCR fits with slackness.** With `onnxruntime-gpu` instead of the backend `torch` the cost rises to +1 300 MiB and the soot goes down to 2 706 MiB: It's still fit, but it's another argument for backend `torch`.

---

## 9. What was installed and how much he occupied

| Concept | Download | On disk | Final State |
|---|---|---|---|
| `onnxruntime-gpu` 1.29.0 | 148,2 MB | — | **uninstalled** (demands CUDA 13) |
| `onnxruntime-gpu` **1.22.0** | 214,9 MB | 346 MB | **installed** in `.venv-ai` |
| `easyocr` 1.7.2 + units | ~120 MB | ~130 MB | installed `.venv-ai` |
| EasyOCR models (`~/.EasyOCR`) | 94 MB | 94 MB | downloaded |
| Weights `.pth` from RapidOCR (backend torch) | 32 MB | 84 Total MB `rapidocr/models` | downloaded |
| **`.venv-paddle` complete** (`paddlepaddle-gpu` 3.2.0 cu126 + `paddleocr` 3.7.0 + `paddlex`) | ~1,6 GB | **3,73 GB** | installed |
| PaddleOCR models (`~/.paddlex`) | 139 MB | 139 MB | downloaded |
| Corpus OCR new (`escaneado_d1/d2/d3.pdf`) | — | 136 kB | in `corpus/pdf/` |
| Degraded audio (`bench/salidas-fase2/audio/`) | — | 46 MB | generated |
| Exit and rastered pages | — | 65 MB | in `bench/salidas-fase2/` |
| **Net disk consumption** | | **≈ 6 GB** | of the 14 GB authorized |

Growth of environments: `.venv-ai` 5,41 → **5,94 GB** (+0,53 GB);
`.venv-paddle` **3,73 GB** (new).
Free space at the end: **D: 89 GB · C: 79 GB** (part of C consumption: pip cache, purgable with `pip cache purge`).

**No Docker image downloaded.** It didn't touch `analysis/`, `bench/docker.md` nor
`bench/gpu-fase1.md`.

### Verified final state of the environments

```
.venv-ai      torch 2.6.0+cu124   cuda True
              onnxruntime-gpu 1.22.0  ['TensorrtExecutionProvider','CUDAExecutionProvider','CPUExecutionProvider']
              docling 2.120.3 · rapidocr 3.9.2 · easyocr 1.7.2 · faster-whisper 1.2.1

.venv-paddle  paddle 3.2.0  compiled_with_cuda True  device_count 1
              paddleocr 3.7.0 · paddlex 3.7.2
```

`torch.cuda.is_available()` was checked **after each of the five facilities** and he went out `True` in all. **The CUDA PyTorch facility survived intact throughout the phase 2.**

---

## 10. Implications for FileX design

### 1. The gap is not 4 it's closed, and the engine is the one that was already installed

Docling + RapidOCR with `backend="torch"` da OCR en GPU con **zero new facilities**, 3,1× faster than the CPU route and with identical output character to character. Neither SnapOtter (CPU by design), nor OCRmyPDF (Tesseract), nor the series docling offer it. **The cost of integration is a configuration line.**

```python
po.ocr_options = RapidOcrOptions(backend="torch", force_full_page_ocr=True)
po.accelerator_options = AcceleratorOptions(device=AcceleratorDevice.CUDA)
```

### 2. Select the backend by device, not globally

| Device | Backend | Reason |
|---|---|---|
| CUDA | `torch` | 0,59–0,66 s/p · +1 555 MiB · without overrides |
| CPU | `onnxruntime` | 1,6 s/page; backend `torch` on CPU is a 37 % slower |

### 3. Verify the provider about a real session, not on the list of available

It is the most important operational finding of the phase. `onnxruntime-gpu` 1.29.0 announces
`CUDAExecutionProvider` in `get_available_providers()` and `get_device() == 'GPU'`, and still creates all sessions on CPU because it lacks `cublasLt64_13.dll`. The *health check* the sidecar should create a test session and check `session.get_providers()[0]`, and **to fail loudly** if it is not the expected EP. It is the ONNX version of the point 7 of the phase 1.

### 4. If used `onnxruntime-gpu`, fix `<1.24` and add the directory of DLL torch

`docling-slim` it already states that (1.29.0) I was out of that range, and in Windows you have to call
`os.add_dll_directory(os.path.dirname(torch.__file__) + "/lib")` before importing
`onnxruntime`: the cuDNN 9 torch enough and avoid installing cuDNN apart.

### 5. The patch `EngineConfig.onnxruntime.use_cuda` it's debt, not solution

Docling 2.120.3 filled in `use_cuda` for the backends `paddle` and `torch` but **not to stop
`onnxruntime`**, that is the one that uses by default. If FileX takes the onnxruntime route you have to keep that one `rapidocr_params` and **test it on every docling update**, because the day they fix it up the override could crash
`torch`.

### 6. PaddleOCR: the quality option, in a second sidecar or in none

It's the only engine with 0 % error in d2 and is as fast as RapidOCR on GPU. But it costs a venv of 3,7 GB with its own runtime CUDA, 24,8 loading s and a separate process. **It's only worth it if a high-quality OCR business case appears that justifies a second sidecar.** For the general converter, RapidOCR is at a distance character for a cost fraction.

### 7. EasyOCR: Discarded

He's the one who wins the most with the GPU (17×) and the worst one does: 43 % error in d2, +2 977 MiB inside docling, and **non-determinist between CPU and GPU** a converter that promises the same result in any machine can't use it.

### 8. Transcription: `distil` only for short clips

`distil-large-v3` inexpensive with `large-v3` (WER 0,00 %) in clips of 11 s, even with white noise and telephone band, and it's 4× faster with half of VRAM, but in audio 308 produces **4,4–4,6 % WER for double and step fragments in the seams of windows 30 s**. Operating Umbral: **`distil` below 30 s, `large-v3` above.**

### 9. Correcting the recommendation not 8 of the phase 1

*"FileX should rot small PDFs to CPU"* is born of a cold measurement. With the resident sidecar that the very phase 1 recommended, maquetation goes **5,6–6,4× faster on GPU** and the complete pipeline **3,5×**, also in documents on a page. **With resident models, everything goes to GPU.**

### 10. The corpus de prueba must hurt

`patologico_escaneado.pdf` I was 3/3 and distance 0 I was just going down to the six engines 100 dpi with inclination of 5°, compressed contrast and JPEG q40 appeared the actual differences (0 % Paddle · 1,3 % RapidOCR · 43 % EasyOCR). **FileX needs this corpus in his regression suite**, or any engine change will pass the tests without anyone notice of degradation.

---

## Appendix — where is everything

| Path | Contents |
|---|---|
| `bench/scripts/gen_corpus_ocr.sh` | Genera `escaneado_d1/d2/d3.pdf` with ImageMagick |
| `bench/scripts/ocr_eval.py` | Common Metric: editing distance by phrase + global CER |
| `bench/scripts/ocr_docling.py` | Docling with motor/backend/parameterable device (`SONDA_ORT`, `FORZAR_ORT_CUDA`, `SIN_OCR`, `REPS`) |
| `bench/scripts/bench_ocr_docling.sh` | Docling configuration matrix with `peak_vram` |
| `bench/scripts/ocr_motor.py` | Insulated engine bank (RapidOCR / EasyOCR / PaddleOCR) |
| `bench/scripts/whisper_precision.py` | WER and CER `large-v3` compared with `distil-large-v3` |
| `bench/scripts/coexistencia_ocr.sh` | whisper resident + OCR-GPU + NVENC simultaneous |
| `bench/logs/fase2_*.log` | Crude outflows of all the tandas |
| `bench/salidas-fase2/*__resumen.json` | Times, VRAM and metadata of each cumshot |
| `bench/salidas-fase2/*.txt` | Text recognized by each engine and document |
| `bench/salidas-fase2/img/` | Rasterized pages to 200 dpi for the isolated bank |
| `bench/salidas-fase2/audio/` | `jfk_ruido`, `jfk_telefono`, `largo_ruido` |
| `bench/salidas-fase2/tmp_corpus/` | ImageMagick Intermediate and Visual Inspection Cuts |
| `corpus/pdf/escaneado_d1.pdf` | 150 dpi, 3°, moderate noise, JPEG 60 |
| `corpus/pdf/escaneado_d2.pdf` | 100 dpi, −5°, loud noise, low contrast, JPEG 40 |
| `corpus/pdf/escaneado_d3.pdf` | 100 dpi, 5°, very strong noise, very low contrast, JPEG 25 |
| `.venv-paddle/` | PaddleOCR isolated environment (3,73 GB) |
