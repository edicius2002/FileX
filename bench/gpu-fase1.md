# GPU evaluation · Phase 1

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/gpu-fase1.md)

**Machine:** RTX 3060 12 GB (compute capability 8.6), driver 572.61, 12 CPU, Windows threads 10.
**Date:** 2026-08-19. **Test harness:** `bench/lib/harness.sh` (exclusive lock, mid-size, `peak_vram`).
**Scripts:** `bench/scripts/`. **Outputs:** `bench/salidas-fase1/`. **Crude records:** `bench/logs/`.

---

## 0. How to read the labels `limpia` / `SUCIA`

De 47 chronometre measurements, **one** it's out `limpia`. This does not mean that the numbers do not go: it means the threshold of the harness (`<10 %` (continuing) is **unreachable on this machine while remote desktop session**, because Chrome Remote Desktop + AnyDesk maintains 3D engine with an average 21,9 %. Label `SUCIA` you have to read it like *"the 3D engine was busy"*, not like *"the data
it's bad"*.

The important thing is that **3D engine and video engine are independent chip drives**. Measured during a 4K transcoding with full GPU pipe:

| Engine | Maximum during encode 4K |
|---|---|
| 3D / computing (`utilization.gpu`) | **27 %** (remote Desktop Noise) |
| **NVENC** (`utilization.encoder`) | **100 %** |
| **NVDEC** (`utilization.decoder`) | **76 %** |

I mean, when NVENC works, he saturates, not the part of the GPU that the remote desktop occupies. **NVENC measurements are defendable despite `SUCIA`.** Where you do have to distrust is in the width of the range: when the minimum and the median almost match (e.g.. `3299–3612 ms`, median `3346`) the data is solid; when the range is shot (`1756–8150`), an external peak has had some repetition and **the median remains
valid but the maximum says nothing**.

### Methodological notice: the first batch was contaminated and repeated

NVENC's first round coincided with PyTorch's download and installation (2,5 GB).
The result was absurd and I leave it written because it is the best illustration of why harness exists:

| Measurement | Contaminated tank | Quiet batch (n=9) | Error |
|---|---|---|---|
| 1080p `h264_nvenc -preset p4` | **14 513 ms** (range 2100–22061) | **1 973 ms** (range 1748–2419) | 7,4× |
| 4K `libx264 -preset medium` | **24 953 ms** (range 16524–62215) | **11 427 ms** (range 9601–24674) | 2,2× |

All the speed figures in this report come out of the **quiet tan** (n=9,
`bench/logs/nvenc_rep.log`). The contaminated batch is in `bench/logs/nvenc.log`.

---

## A. Extended NVENC

Sources: `corpus/video/tipico.mp4` (1080p30, 20 s, 600 frames),
`corpus/video/fuente_4k.mp4` (3840×2160, 30 fps, 10 s, 300 frames, generated with
`testsrc2`), `corpus/video/patologico_2pistas.mkv` (720p + 2 audio tracks).

### A.1 · A.2 — libx264/libx265 versus NVENC

n=9, median. Full process times (includes FFmpeg, demux and mux startup).

| Case | CPU (median/range) | GPU (median/range) | Acceleration | Tag |
|---|---|---|---|---|
| 1080p H.264 `medium` vs `p4` | 5 407 ms / 4808–9586 | **1 973 ms** / 1748–2419 | **2,74×** | DIRTY (picture 17 %) |
| 4K H.264 `medium` vs `p4` | 11 427 ms / 9601–24674 | **4 286 ms** / 3343–7795 | **2,67×** | DIRTY (picture 18–58 %) |
| 1080p HEVC `medium` vs `p4` | 16 598 ms / 14937–41015 | **1 978 ms** / 1902–3453 | **8,39×** | DIRTY (picture 16–18 %) |
| 1080p complete v+a (real transcode) | 5 248 ms / 4809–6049 | **1 762 ms** / 1731–1878 | **2,98×** | **idle** (the GPU) |
| 720p Pathological, 2 audio tracks | 1 358 ms / 1300–1404 | **628 ms** / 620–667 | **2,16×** | DIRTY (picture 18 %) |

**Reads:**

- The **3,3× cited as a reference figure is nuanced**: in H.264 the real advantage is **2,7–3,0×**, no 3,3×. Only the complete case with audio comes to 2,98×.
- Where NVENC takes root is in **HEVC: 8,4×**. `libx265 -preset medium` it's a few 3 times slower than `libx264 -preset medium`, while `hevc_nvenc` it costs the same thing
  `h264_nvenc` (1 978 ms vs 1 973 ms). For hardware encoder, HEVC is free.
- The pathological case (2 audio tracks, MKV) **it doesn't break anything**: `-map 0` preserves the two tracks and the acceleration remains in 2,16×. The ground puts it the start of the process, not the codec: 628 ms for 10 s of 720p is practically fixed cost.
- The multiplier **falls as the resolution goes up** (2,74× in 1080p, 2,67× in 4K): the CPU with 12 yarns scale better than it is supposed, and NVENC starts saturating.
- `av1_nvenc` does not exist in Ampere (verified previously: `No capable devices found`).
  For AV1 on this machine there is only CPU route (`libsvtav1`, `librav1e`, `libaom`).

### A.3 — Full GPU Tubic vs Decoded on CPU

Question: How Much Does It Make To Avoid VRAM Copy↔RAM with
`-hwaccel cuda -hwaccel_output_format cuda`?

| Case | Decodifica CPU + GPU encode | All GPUs | Difference |
|---|---|---|---|
| 1080p H.264 | **1 771 ms** / 1756–8150 | 2 001 ms / 1731–4360 | **GPU a 13 % worse** |
| 4K H.264 | 3 346 ms / 3299–3612 | **3 240 ms** / 3195–7313 | GPU a 3 % best |
| 4K → 1080p with climbing | **1 542 ms** / 1526–5515 | 2 071 ms / 2042–4484 | **GPU a 34 % worse** |

**Honest answer: in this machine, avoiding memory does not provide anything measurable.**

- 1080p minimums are identical (1 756 vs 1 731 ms): The copy is not the bottleneck, it is NVENC.
- A 4K the advantage is 3 %, inside the noise.
- With climbing, the GPU route is **clearly worse**. `scale_cuda` to 300 4K frames→1080p takes more than decoded 12 CPU threads, scale with `swscale` and upload the frames: `scale_cuda` uses bilineal interpolation by default and `swscale` use bicob, so they don't exactly do the same job — but for a converter the practical result is the one that counts.
- The first batch (contaminated) suggested the opposite (GPU a 9–14 % better). That the sign of the result changes according to the background noise is precisely the test that **the difference between both routes is below the noise threshold of this machine**.

**Design conclusion:** is not worth complicating FileX filter graph with
`-hwaccel cuda -hwaccel_output_format cuda` filters `_cuda`. Decoding on CPU and encoding on GPU is equal to fast, much more compatible (any input codec, any FFmpeg filter) and does not require duplicating filter chains. The complete GPU pipe would only be justified with several simultaneous 4K flows, where the CPU would be the limit.

### A.4 — Quality: the honest counterpart of speed

Same target bitrate, VMAF (model `vmaf_v0.6.1`, FFmpeg with `--enable-libvmaf`), PSNR and SSIM against the source **bitrate really produced**, because NVENC does not respect the target as well as x264/x265 and that falsees any comparison that only looks at the quality.

#### H.264, 1080p

| Codifier | Objective | Real bitrate | Disengagement | VMAF | PSNR (dB) | SSIM |
|---|---|---|---|---|---|---|
| `libx264 -preset medium` | 2M | 2 026 kbps | +1,3 % | **89,70** | 38,88 | 0,9851 |
| `h264_nvenc -preset p4` | 2M | 2 214 kbps | **+10,7 %** | 88,71 | 38,30 | 0,9824 |
| `h264_nvenc -preset p7` | 2M | 2 161 kbps | +8,0 % | 89,22 | 38,54 | 0,9807 |
| `libx264 -preset medium` | 5M | 5 048 kbps | +1,0 % | **95,71** | 43,74 | 0,9947 |
| `h264_nvenc -preset p4` | 5M | 5 421 kbps | **+8,4 %** | 95,20 | 42,77 | 0,9931 |
| `h264_nvenc -preset p7` | 5M | 5 297 kbps | +5,9 % | 95,60 | 43,32 | 0,9931 |
| `libx264 -preset medium` | 10M | 10 023 kbps | +0,2 % | **98,87** | 52,72 | 0,9991 |
| `h264_nvenc -preset p4` | 10M | 10 785 kbps | **+7,9 %** | 98,55 | 50,29 | 0,9986 |
| `h264_nvenc -preset p7` | 10M | 10 826 kbps | +8,3 % | 98,77 | 51,28 | 0,9987 |

#### HEVC, 1080p

| Codifier | Objective | Real bitrate | Disengagement | VMAF | PSNR (dB) | SSIM |
|---|---|---|---|---|---|---|
| `libx265 -preset medium` | 3M | 3 048 kbps | +1,6 % | 91,56 | 40,21 | 0,9895 |
| `hevc_nvenc -preset p4` | 3M | 3 308 kbps | **+10,3 %** | 90,96 | 39,79 | 0,9870 |
| `hevc_nvenc -preset p7` | 3M | 3 286 kbps | +9,5 % | **91,65** | 40,07 | 0,9877 |
| `libx265 -preset medium` | 6M | 6 081 kbps | +1,3 % | 95,65 | 44,37 | 0,9954 |
| `hevc_nvenc -preset p4` | 6M | 6 485 kbps | +8,1 % | 95,65 | 44,04 | 0,9949 |
| `hevc_nvenc -preset p7` | 6M | 6 547 kbps | +9,1 % | **96,14** | 44,58 | 0,9956 |

#### H.264, 4K @ 20M

| Codifier | Real bitrate | Disengagement | VMAF | PSNR (dB) | SSIM |
|---|---|---|---|---|---|
| `libx264 -preset medium` | 20 718 kbps | +3,6 % | **93,43** | 43,25 | 0,9942 |
| `h264_nvenc -preset p4` | 22 364 kbps | **+11,8 %** | 93,27 | 42,95 | 0,9937 |

**Reads:**

- **NVENC's VMAF deficit is small: 0,16 to 0,99 points with `p4`.** On the VMAF scale that is almost imperceptible; no one distinguishes 95,20 of 95,71 watching the video.
- **But NVENC systematically spends between a 6 % and a 12 % more bits of orders**, while x264/x265 stays in +0,2 % to +3,6 %. That's the real cost and it's the one that's usually omitted: **NVENC is not "a little worse to equal bitrate", it is "almost even spending a 8 % more file"**. Corrected by bits, effective criminalization approaches 10–15 % size for the same quality.
- **`preset p7` practically cancels the quality deficit** (and in HEVC he invests: 96,14 compared with 95,65 from x265 to 6M), but still not fixing bitrate deviation. As p7 on this card costs little more than p4, **p7 is the default choice for a converter**, no p4.
- PSNR punishes NVENC more than VMAF (until 2,4 dB to 10M). It is consistent: NVENC optimizes perception and not quadratic error.
- Notice of validity: the corpus is synthetic (`testsrc2` and similar), with hard edges and patterns that do not represent the natural video well. The absolute values of VMAF must be taken with reservations; **the relative comparison CPU/GPU, which is what was requested, is valid** because they both coded the exact same source.

### A.5 — VRAM during transcoding

`peak_vram` measure memory **total** the card; the own cost column subtracts the base line of the desktop (2 585 MiB at the time).

| Operation | Total Pico | Cost of its own |
|---|---|---|
| 1080p `h264_nvenc` | 2 794 MiB | **209 MiB** |
| 1080p `hevc_nvenc` | 2 789 MiB | **204 MiB** |
| 4K `h264_nvenc` (decodes CPU) | 3 049 MiB | **464 MiB** |
| 4K GPU complete pipe | 3 328 MiB | **743 MiB** |
| 4K, two NVENC sessions in parallel | 3 847 MiB | **1 262 MiB** |

**NVENC is very cheap in VRAM.** A 1080p transcoding can be in 0,2 GB; 4K with full pipe 0,75 GB. compared with the 3–4,5 GB of an AI model, the video is noise in the budget. Two simultaneous NVENC sessions worked smoothly (the modern GeForce no longer imposes the limit of 2 sessions of old).

---

## B. AI Pearl

Environment: `D:\Work\research\FileX\.venv-ai\` (Python 3.11.9). Nothing installed outside the venv.

### B.0 — A installation failure to document

`pip install surya-ocr` **silently destroyed the installation CUDA of PyTorch**:

```
torch 2.6.0+cu124   →   torch 2.13.0        (rueda de PyPI: CPU pura en Windows)
torchvision 0.21.0+cu124 → torchvision 0.28.0
ERROR: torchaudio 2.6.0+cu124 requires torch==2.6.0+cu124, but you have torch 2.13.0
```

After that, `torch.cuda.is_available()` back `False` and **the whole pile would have run on CPU without giving a single mistake**. It was only detected because I checked it explicitly.
Repaired with:

```
pip install --force-reinstall --no-deps torch==2.6.0+cu124 torchvision==0.21.0+cu124 \
    --index-url https://download.pytorch.org/whl/cu124
```

Verified final state: `torch 2.6.0+cu124`, `cuda True (12.4)`, `RTX 3060`, compute capability `(8, 6)`, `bf16 True`.

**This is not an anecdote, it is a design requirement**: on Windows, the wheels `torch` pyPI are only CPU, and any unit that declares `torch` you can degrade the GPU to CPU in a routine update. FileX needs to fix the torch version, use the PyTorch index and **verify `torch.cuda.is_available()` in the start of the sidecar**, I'm not going to be a good person `False`.

### B.1 — faster-whisper

`large-v3` and `distil-large-v3`, both in `float16`, `device="cuda"`, `beam_size=5`.
Corpus: `corpus/audio/` + audio extracted from `corpus/video/tipico.mp4`. As the original audio corpus are synthetic tones of 8 s (inutiles to measure transcription), add
`corpus/audio/habla_jfk.flac` (11 real voice, known transcription) and
`corpus/audio/habla_largo.flac` (308 s, 28 repetitions of the previous).

#### Charging times

| Model | Cold load (includes download) | Hot charge (in process) | Hot charge (full process, n=7) |
|---|---|---|---|
| `large-v3` | 159,6 s (2,88 GB downloaded) | 4,0–8,5 s | median **9 389 ms** / 7914–27875 · DIRTY |
| `distil-large-v3` | 53,3 s (1,41 GB downloaded) | 2,3–2,7 s | — |

The hot load measured with `measure` (9,4 (s) includes the start of the Python interpreter and the initialization of CTranslate2; the load of the model itself are 4–8 s. **For the sidecar the conclusion is the same: you cannot pay this on request.**

#### VRAM

| Model | Just loaded | Pico during inference |
|---|---|---|
| `large-v3` fp16 | **+3 082 MiB** | **+4 525 MiB** |
| `distil-large-v3` fp16 | **+1 605 MiB** | **+1 847 MiB** |

Note that the inference of `large-v3` add **1,4 GB above the loaded model** (beam search buffers and the encoder). The budget cannot be calculated with the size of the model: the inference peak must be used.

#### Speed and correction

| Model | Audio | Duration | Time | Real time factor | Output |
|---|---|---|---|---|---|
| `large-v3` | habla_jfk | 11,0 s | 1,56 s | **7,0×** | the right one 100 % |
| `large-v3` | habla_largo | 308,0 s | 111,37 s | **2,8×** | 3 049 chars (waited) ~3 024) |
| `distil-large-v3` | habla_jfk | 11,0 s | 0,90 s | **12,3×** | the right one 100 % |
| `distil-large-v3` | habla_largo | 308,0 s | 26,17 s | **11,8×** | 3 500 chars (**+16 % more**) |

- `distil-large-v3` is **4,3× faster** in the long file and uses **2,5× less VRAM**.
- But it produces a 16 % more text than expected on a repeat content audio:
  there is duplication of segments. `large-v3` he stuck the length (3 049 vs 3 024 expected).
  The fine precision comparison is phase matter 2, but the signal is already there.
- Both of them transcribed the JFK fragment **word for word without a single mistake**.

#### Unspoken audio speakers — important finding

The sinusory tones of the original corpus produced invented text:

| Input | `large-v3` | `distil-large-v3` |
|---|---|---|
| `tipico.mp3` (tone, 8 s) | `Thanks for watching!` | (7 chars) |
| `trivial.wav` (tone, 8 s) | `Thanks for watching!` | (13 chars) |
| audio `tipico.mp4` (20 s) | `Thank you for watching.` | (9 chars) |

Detected language probability: **0,35–0,37** compared with 0,91–0,97 in the audio with real voice. **FileX should use that threshold as a filter**: below ~0,5 of trust in language, transcription is probably hallucinated and must be discarded or marked, not delivered as a result.

### B.2 — docling

`AcceleratorDevice.CUDA`, `do_ocr=True`, `do_table_structure=True`.

#### Does it really use the GPU? Yes — with test

| Test | CUDA | CPU |
|---|---|---|
| VRAM Delta (`nvidia-smi`) | **+827 MiB** | **0 MiB** |
| `torch.cuda.max_memory_allocated()` | **575,2 MiB** | — |
| `torch.cuda.max_memory_reserved()` | **698,0 MiB** | — |
| Total time of 3 PDF | 13,5 s | 14,35 s |

Memory is reserved and assigned via torch: **is not a `device="cuda"` decorative**. But
**time is practically identical (6 % difference)**: in documents of a page, the cost is in the start and in the part of CPU, not in the layout inference.

#### Important tape: Docling OCR runs on CPU

`onnxruntime 1.29.0` only
`['AzureExecutionProvider', 'CPUExecutionProvider']`. The docling OCR engine (RapidOCR/PP-OCRv6 on ONNX)) **not touch the GPU**. What goes to GPU is the layout model and table structure (`docling-layout-heron`, `docling-models`, in torch).
To have OCR on GPU with docling you would have to install `onnxruntime-gpu`.

#### Time per document (hot, CUDA)

| Document | Time | Characters extracted |
|---|---|---|
| `tipico_texto.pdf` | 6,07 s | 158 |
| `patologico_escaneado.pdf` | 0,92 s | 81 |
| `trivial.pdf` | 0,50 s | 10 |

Downloaded models: 0,49 GB.

### B.3 — southya: **DO NOT FUNCIONA on GPU in this machine**

I report it as a failure, without making up.

`surya-ocr 0.22.1` **it's no longer a PyTorch model in process**. His architecture has changed:
`SuryaInferenceManager` wraps a backend that speaks the OpenAI protocol of chat completions, and chooses backend automatically (`surya/inference/__init__.py`):

```python
def _autodetect_backend() -> str:
    # NVIDIA GPU → vllm, mps/cpu → flamecpp
    if _has_nvidia_gpu():
        return "vllm"
    return "llamacpp"
```

In this self-detaching machine `vllm`. And the backend vllm **throws a Docker container** (`surya/inference/backends/vllm.py`):

```
docker run --rm -d --name surya-vllm-<puerto> --runtime nvidia --gpus device=<n>
    -v ~/.cache/huggingface:/root/.cache/huggingface -p <puerto>:8000 --ipc=host
    vllm/vllm-openai:v0.20.1 --model datalab-to/surya-ocr-2 --dtype bfloat16
    --gpu-memory-utilization 0.85 --max-model-len 18000 ...
```

Referred default configuration of the package itself:

| Adjustment | Value |
|---|---|
| `VLLM_DOCKER_IMAGE` | `vllm/vllm-openai:v0.20.1` |
| `SURYA_MODEL_CHECKPOINT` | `datalab-to/surya-ocr-2` |
| `VLLM_DTYPE` | `bfloat16` |
| `VLLM_GPU_MEMORY_UTILIZATION` | **0.85** |
| `VLLM_GPU_TYPE` | `4090` (default value, not the real card!) |
| `SURYA_INFERENCE_STARTUP_TIMEOUT` | 600 s |

**What happened exactly:**

1. **I'm trying to try 1** — Ancient API (`surya.foundation.FoundationPredictor`):
   `ModuleNotFoundError: No module named 'surya.foundation'`. That API no longer exists in 0.22.1.
2. **I'm trying to try 2** — New API (`SuryaInferenceManager` + `RecognitionPredictor(full_page=True)`):
   the builder returns in 0,98 s (it's lazy), and the **OCR first call hangs indefinitely**. Without exception, without trace, without container created (`docker ps -a` shows no `surya-vllm-*`), without image download (`docker events` without image events), without an increase of VRAM. It was blocked in the server’s health probe. I killed it after twice overtaking the time margin.

**Why didn't I force him:**

- `vllm` is not installed or officially installed on Windows (`vllm_instalado: false`,
  `llama_cpp_instalado: false`).
- The GPU route requires Docker with `--runtime nvidia`, which in Windows means Docker Desktop with GPU pass per WSL2. Docker 29.4.3 is present but occupied by another project agent (containers `filex-*` and `bench/docker.md` it's the territory of that agent.
- The image `vllm/vllm-openai:v0.20.1` round 10–20 GB. Bringing her would have consumed almost the entire budget 25 GB for a component that also **it doesn't fit**: with
  `--gpu-memory-utilization 0.85` vLLM would reserve 0,85 × 12 288 = **10 445 MiB**, more than the ~9 760 MyB free. I would have failed because of VRAM's lack even working.
- Decision taken before downloading anything, as requested by the commission.

**On the road `bfloat16`** (what was requested to check: the card **yes, it does**.
`torch.cuda.is_bf16_supported() == True`, compute capability `(8, 6)` ≥ 8.0, and Southya define `MODEL_DTYPE_BFLOAT = torch.bfloat16` and `VLLM_DTYPE = "bfloat16"`. But **that road lives inside the vLLM container**, so it's unreachable here `MODEL_DTYPE` Python Process is `torch.float16`, no bf16.

**VRAM of Surya: not measured.** There's no data because the engine never got loaded.

### B.4 — marker: **discarded with criterion, not tried**

`marker-pdf 2.0.0` declares:

```
Requires-Dist: surya-ocr<0.23.0,>=0.22.1
Requires-Dist: torch<3,>=2.7.0
Requires-Dist: transformers<6,>=5.12.1
```

Two reasons not to install it:

1. **Hereda the blockade of surya**: exacts the version 0.22.1–0.22.x, the one that needs the vLLM server in Docker. It wouldn't have worked on GPU.
2. **`torch>=2.7.0` I would break the CUDA installation again**: in Windows, pip would solve a PyPI wheel without CUDA, repeating the B disaster.0 and leaving whisper and docling also on CPU.

Proven metadata without installing anything (`pip download --no-deps`, 195 kB:
the full reinstall of the battery.

### B.5 — The central question: how many models fit at the same time?

#### VRAM-based cyst (separate measurement)

| Engine | Just loaded | Pico in use |
|---|---|---|
| Desk + remote session (baseline) | — | **2 086 – 2 590 MiB** |
| faster-whisper `large-v3` fp16 | 3 082 MiB | **4 525 MiB** |
| faster-whisper `distil-large-v3` fp16 | 1 605 MiB | **1 847 MiB** |
| docling CUDA (layout + tables) | 827 MiB | **910 MiB** |
| NVENC 1080p | — | **209 MiB** |
| NVENC 4K (full library)) | — | **743 MiB** |
| NVENC 4K × 2 parallel | — | **1 262 MiB** |
| southya | *without data — it does not start* | *no data* |
| marker | *not installed — see B.4* | *not installed* |

#### Test 1 — 3 resident models + NVENC 4K above

`bench/logs/coexistencia.log`, `bench/scripts/ia_coexistencia.sh`:

| Step | Total VRAM | Increase |
|---|---|---|
| 0 · base line | 2 145 MiB | — |
| 1 · + whisper `large-v3` | 5 220 MiB | +3 075 |
| 2 · + docling CUDA | 6 130 MiB | +910 |
| 3 · + whisper `distil-large-v3` | 7 652 MiB | +1 522 |
| 4 · + NVENC 4K transcoding | **8 557 MiB (picture)** | +905 |
| **Total on base line** | | **+6 412 MiB** |
| **Free VRAM remaining** | | **3 731 MiB** |

NVENC transcoding ended correctly (`rc=0`) with the three resident models.

#### Test 2 — simultaneous active interference (the realistic case)

`bench/logs/coexistencia_activa.log`: whisper `large-v3` transcribing 308 audio s, docling converting three PDF and NVENC transcoded 4K, **all at once**.

| Metric | Value |
|---|---|
| Total VRAM Pico | **7 446 MiB** |
| Increase on the base line | **5 283 MiB** |
| GPU usage pipe | 100 % |
| **Free VRAM remaining** | **4 842 MiB** |
| Cost in performance — whisper | 2,8× → **2,3× real time (−18 %)** |
| Cost in performance — docling (`tipico_texto.pdf`) | 6,07 s → **8,54 s (+41 %)** |

Nothing failed. **The three engines live without memory and without CUDA errors.**

#### Resulting VRAM budget

On 12 288 Total MB:

| Output | MiB | Commentary |
|---|---|---|
| Desk + Remote Session | **2 600** | use the maximum observed, not the average |
| Safety margin | **800** | fragmentation, desk peaks, driver |
| **Available for FileX** | **8 888** | ~8,7 GB |
| whisper `large-v3` (inference peak) | 4 525 | the one who sends |
| docling CUDA | 910 | |
| NVENC 4K | 743 | |
| **Full profile summa** | **6 178** | |
| **Leftover breath** | **2 710** | |

**Profiles that fit:**

| Profile | Cost | Head in 8 888 MiB? |
|---|---|---|
| whisper `large-v3` + docling + NVENC | 6 178 MiB | **Yes**, with 2,7 GB of holgura |
| whisper `distil` + docling + NVENC × 2 | 4 019 MiB | **Yes**, with 4,9 GB of holgura |
| 2 × whisper `large-v3` | 9 050 MiB | **No** |
| whisper `large-v3` + `distil` + docling + NVENC | 8 025 MiB | Right — 0,9 GB of margin, risky |

---

## C. Functional verification

Outputs in `bench/salidas-fase1/`. Verifier: `bench/scripts/verificar_ocr.py`.

### PDF scan without text cap — actual precision of the OCR

Original text of the document: `DOCUMENTO ESCANEADO`,
`Texto que solo existe como pixeles.`, `Debe recuperarse con OCR.`

| Engine | Exact phrases | Editing distance | Verbatim output |
|---|---|---|---|
| **docling CUDA** | **3/3** | **0** in the three | `DOCUMENTO ESCANEADO Texto que solo existe como pixeles. Debe recuperarse con OCR.` |
| **docling CPU** | **3/3** | **0** in the three | identical |
| southya | *no output* | — | the engine didn't start |

**docling recovered the scanned text without a single error character**, and the output of the route CUDA is byte a byte identical to that of CPU (the expected thing: the OCR runs on CPU in both cases, as documented in B.2).

### PDF with text layer

`docling_cuda_tipico_texto.pdf.md`:

```
FileX - documento de prueba con texto seleccionable Segunda linea: acentos aeiou n ˆ
y simbolos % &amp; @ Tabla:  Col A    Col B    Col C 1        2        3
```

Correct in structure and table, with two defects: **accents are lost** (`aeiou n ˆ` instead of `áéíóú ñ`) and the `&` departs as an HTML entity `&amp;`. Both are text normalization problems that FileX will have to correct in the postprocess layer — no GPU failures.

### Transcription

| Check | Result |
|---|---|
| `large-v3` about real voice | **Right to the 100 %** |
| `distil-large-v3` about real voice | **Right to the 100 %** |
| Both on synthetic tones | **Alucinan** (`Thanks for watching!`) — see B.1 |

### Video

The 20 generated files in `bench/salidas-fase1/video/` open properly and `ffprobe` confirms the expected resolution, codec and duration 2 audio tracks preserve both with `-map 0`.

---

## Budget consumed

| Concept | Size |
|---|---|
| Virtual Environment `.venv-ai` (torch cu124, faster-whisper, docling, surya) | 5,41 GB |
| Models downloaded to Hugging Face cache | 4,78 GB |
| · `Systran/faster-whisper-large-v3` | 2,88 GB |
| · `Systran/faster-distil-whisper-large-v3` | 1,41 GB |
| · `docling-project/docling-models` + `docling-layout-heron` | 0,49 GB |
| 4K source generated + test outputs | 0,93 GB |
| **Total** | **≈ 11,1 GB** of the 25 GB authorized |
| Image `vllm/vllm-openai` **not downloaded** (decision, see B.3) | ~10–20 GB avoided |
| Free space in D: at the end | 91,7 GB |

---

## Implications for the design of FileX steel

### 1. The sidecar must be a resident process, not an executable on request

`large-v3` it's late **4–8 s to load the model** and **9,4 full process s** (measured with n=7). Docling reserves his models in the first `convert()`. Paying that for each converted file is unviable. The sidecar starts once, loads what corresponds to it and attends requests.

### 2. VRAM budget: **8,7 GB for FileX, not one more**

Book 2,6 GB for desktop and remote session (maximum observed, not medium) and 0,8 GB of margin. The recommended profile —whisper `large-v3` + docling + NVENC— consumes
**6,2 GB and leave 2,7 GB of holgura**, verified with the three active loads at the same time.

Two tough rules coming out of the measurements:

- **Inference peak budgeter, not model size.** `large-v3` occupancy 3,1 GB loaded but arrives **4,5 GB** transcribing 3,1 GB causes OOM in production.
- **A single instance of `large-v3`.** Two can't fit (9,1 GB). If two simultaneous transcription flows are required, the second must be `distil-large-v3` (1,8 GB of peak).

### 3. NVENC is practically free in memory: always give it to the video

209 MiB at 1080p, 743 MiB to 4K with full pipe. **The video is never what fills the VRAM.** The sidecar can transcode while the AI models are loaded without even thinking if it fits `distil` instead of `large-v3` can accommodate up to two simultaneous NVENC 4K sessions with 4,9 GB leftover.

### 4. `hevc_nvenc` it's the jewel: 8,4× — no `h264_nvenc`

The acceleration of H.264 is 2,7–3,0×, not the 3,3× I was just saying, but **HEVC on GPU is 8,4× faster than `libx265 -preset medium` and it costs the same as H.264 in NVENC**.
When the destination admits HEVC, FileX should prefer it: it gets better compression and saves the greatest time factor of the entire video lane.

### 5. Use `preset p7`, no `p4`

`p7` eliminates almost all the quality deficit (and in HEVC exceeds x265) and on this card it costs little more **always correct the target bitrate**: NVENC Delivers 6–12 % more bits of orders, while x264/x265 remain in +0,2–3,6 %. If FileX promises an output size, you have to ask NVENC between a 7 % and a 10 % less of the real target, or use `-maxrate`/`-bufsize` to collect.

### 6. Do not build complete GPU pipes

`-hwaccel cuda -hwaccel_output_format cuda` **it doesn't bring anything measurable** (−13 % to +3 %, inside noise) and with climbing is a 34 % **worse**. Decoding on CPU and encoding on GPU is equal to fast, accepts any input codec and any FFmpeg filter, and avoids maintaining two parallel filter chains. Reside it only if multiple concurrent 4K flows appear.

### 7. Compulsory CUDA check when booting

The B incident.0 is the most serious operating risk detected: `pip install surya-ocr` degraded torch to a CPU wheel **without visible error**, and the whole pile would have run on CPU in silence:

- fix `torch==2.6.0+cu124` with the explicit PyTorch index;
- check `torch.cuda.is_available()` when it starts and **to fail loudly** if it's fake;
- expose the torch version and the device name in your health endpoint;
- freeze the environment (`pip freeze`) and not allow for transitional resolutions `torch`.

### 8. The docling OCR is on CPU: it is a hidden bottleneck

`onnxruntime` installed only has CPU supplier. The layout and table models go to GPU, but the recognition of characters no. For large batches of scanned documents you have to install `onnxruntime-gpu` and measure again. **With documents on a page, the GPU does not provide anything** (13,5 s CUDA vs 14,35 s CPU): FileX should route small PDFs to CPU and book the GPU for batches, releasing VRAM for transcription.

### 9. Anti-alucination filter in transcription, mandatory

Whisper returns `Thanks for watching!` on a pure tone, with total aplome `language_probability`: **0,35–0,37 in audio not spoken compared with 0,91–0,97 in real voice**. FileX must rule out or mark all transcription below ~0,5. Without that filter, a universal converter will generate invented subtitles for any voiceless video.

### 10. surya and marker are left out of the sidecar until further notice

It's not a preference, it's an architecture restriction: **`surya-ocr` 0.22.1 is not a library in process, it is a client of a vLLM server in Docker**. Meterlo in FileX would mean:

- add Docker with `--runtime nvidia` as a hard dependence on the sidecar;
- a image of 10–20 GB;
- **and yet it wouldn't fit**: `--gpu-memory-utilization 0.85` reservation 10,4 GB, more than the 9,7 Free GB. That adjustment should be lowered and `VLLM_MAX_MODEL_LEN`, and `VLLM_GPU_TYPE` comes by default `4090`, not in one 3060.

`marker-pdf 2.0.0` inherits the blockade (fix `surya-ocr>=0.22.1,<0.23.0`) and also demands
`torch>=2.7.0`, what would repeat the B disaster.0.

**Recommendation:** docling covers the case of tested OCR —3/3 exact sentences, editing distance 0 about the scanned PDF—without any of these dependencies. If in the future it is necessary to go south, the realistic path is **click on an earlier version that runs torch in process**, and verify it before committing.

---

## Appendix — where is everything

| Path | Contents |
|---|---|
| `bench/scripts/bench_nvenc.sh` | Original NVENC Tanda (contaminated)) |
| `bench/scripts/bench_nvenc_repeticion.sh` | Tanda NVENC quiet, n=9 — **the good** |
| `bench/scripts/bench_calidad.sh` | VMAF / PSNR / SSIM, CPU vs GPU |
| `bench/scripts/gpuwatch.py` | VRAM monitor and use with base line |
| `bench/scripts/ia_whisper.py` | faster-whisper (modes: `todo`, `solo_carga`, `residente`) |
| `bench/scripts/ia_docling.py` | docling CUDA/CPU |
| `bench/scripts/ia_surya.py` | southya — **non-functional**, preserved as evidence |
| `bench/scripts/ia_coexistencia.sh` | Resident models + NVENC |
| `bench/scripts/ia_coexistencia_activa.sh` | Simultaneous active interference |
| `bench/scripts/verificar_ocr.py` | Precision verification of the RCU |
| `bench/scripts/instalar_ia.sh` | Installation of the venv |
| `bench/logs/` | All raw outputs |
| `bench/salidas-fase1/video/` | Video files generated |
| `bench/salidas-fase1/video/calidad/` | Samples used for VMAF |
| `bench/salidas-fase1/ia/` | Transcribing, Docling Markdown, Verification |
| `corpus/audio/habla_jfk.flac` | Actual added voice (11 s, known transcription) |
| `corpus/audio/habla_largo.flac` | Actual added voice (308 s) |
| `corpus/video/fuente_4k.mp4` | 4K source generated with `testsrc2` |
