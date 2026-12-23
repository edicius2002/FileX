# Historical test assignments

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/AGENTES-PRUEBAS-PENDIENTES.md)

> **Superseded at 03:30 on 21 August 2026.** Use [the revised inventory](ESTADO-Y-REPARTO.md). The original rationale, shared context in §2 and baseline scores were invalidated by subsequent measurements.
>
> Three findings explain why these assignments were withdrawn.

> 1. **The whole justification fell.** §1 says: *«in the variant of difficulty 3 of the corpus **failed the three tested OCR engines** — RapidOCR 65,8 %, PaddleOCR 75,9 %, EasyOCR 57,0 %»*. **It's FALSE — MEASURED.** It was a **×2 of interpolation of harness**: `escaneado_d2/d3.pdf` they carry a image embedded in **100 native dpi** and the harness of the phase 2 I was just rasterization everything 200. **A native dpi, PaddleOCR solves d3 with 2,5 % of CER** — 2 characters 79. Evidence: `bench/ocrmypdf.md` §3.4 and `bench/ocr-ppp-nativos.md` §3.
> 2. **The marks that this document sends to beat do not exist.** The table in force is the **canonical** of `bench/ocr-ppp-nativos.md` §3, reproduced in `HUECOS.md` §5 and `ANALISIS-COMPLETO.md` §5.5. *(And the 57,0 % of EasyOCR that quote §1 was his reading **CPU**: on GPU 59,5 %. **EasyOCR is not deterministic between CPU and GPU** on d3.)*
> 3. **The three engines are down on top of the line, not up.** They no longer evaluate themselves as candidates to resolve a case that no one solves — because there are those who solve it — but because of **integration cost** and in case they bring something that the current route (Docling + RapidOCR) `backend="torch"`, **0,0 % CER in pathological, d1 and d2**) don't give it **increases** priority is **build a difficult case that does discriminate** (`escaneado_d4`), because the present corpus **no longer measures difficulty: measures engine selection** (`bench/ocr-ppp-nativos.md` §8).
>
> **Your §2 (shared context) is replaced by `ESTADO-Y-REPARTO.md` §5**, which carries the verified environment to the 21/08, the canonical table of OCR, the dpi rule with roof and floor, and the VRAM by motor **and by resolution**. **The agents in force, with their cast and their prompts, are in `ESTADO-Y-REPARTO.md` §4 and §7** (the three engines of this document are now **B3, B4 and B5**, grouped into one agent **G2** because they share the GPU lock).
>
> **What remains of this document:** the technical chips of each motor (§3-§6) —what is installed, what failed and why—and the misdiagnosis of marker, which remains a good example of why a motor is not discarded without trying.

**Translating document.** Four agents, one by untested engine. Written to launch them in another session by copying the prompts as. Date: 19 August 2026.

> **Quick use:** reads §1 and §2, decide the order in §7, and copy the prompt from the agent you want to launch. The prompts already include the context that each agent needs — you don't need to explain anything else to them.
>
> ⛔ **Obsolete: see the above notice. Use `ESTADO-Y-REPARTO.md`.**

---

## 1. Why do these agents exist

Of the 9 IA cloned engines, **6 executed and 3 no**. These agents close that gap:

| Engine | Status | Reason |
|---|---|---|
| **OCRmyPDF** | ❌ never tried | You need Tesseract binary; there is no package manager on Windows |
| **marker** | ❌ discarded without installing | It was believed to be blocked by southya. **Misconception, see §3.2** |
| **southya** | ❌ installed, not boot | Only its default backend was tested (vLLM). **He's four** |
| **MinerU** | ❌ never tried | Postponed by weight; your license was solved (it is usable) |

~~**The hole that justifies all of this:** in the variant of difficulty 3 of the corpus **failed the three tested OCR engines** — RapidOCR 65,8 %, PaddleOCR 75,9 %, EasyOCR 57,0 % of error by character. None solved the document very degraded. The pending engines are the remaining candidates.~~

> ⛔ **FALSE — MEASURED 20 and the 21/08/2026.** It was a rasterization device (×2 interpolation on images of 100 native dpi). **PaddleOCR solves d3 with 2,5 % of CER.** See the header's notice and `bench/ocr-ppp-nativos.md` §3. **This paragraph was the entire justification of the document.**

---

## 2. Shared Context — Load in any prompt

Every agent needs to know this.

```
VERIFICATE ENVIRONMENT (19 aug 2026)

Hardware
- RTX 3060, 12 288 MiB, compute capability 8.6, driver 572.61
- 12 cores · Windows 10 · Docker 29.4.3
- VRAM really available: ~8,7 GB (the desk is occupied ~2,5 GB permanently)
- There is an active REMOTE SCRITORY Session: the 3D engine never lowers from the 10 %, with
  peaks of the 50 %. NVENC and NVDEC are free.
- Disco: C: 79 GB free, D: 88 Free GB

Verified and available
- NVIDIA Container Toolkit FUNCIONA: `docker run --gpus all nvidia/cuda:12.4.1-base`
  see 3060 with its 12 288 MiB.
- WSL2 with Ubuntu 26.04 LTS and GPU access (`nvidia-smi` it works inside).
- Docker's VM has 2 vCPU and 1,9 GiB by deliberate decision of the user
  in his .wslconfig.

Existing virtual environments — NO ROMPER
- .venv-ai/ torch 2.6.0+cu124 (CUDA: True), docling 2.120.3, faster-whisper 1.2.1,
                 rapidocr 3.9.2, easyocr 1.7.2, surya-ocr 0.22.1, onnxruntime-gpu 1.22.0
- .venv-paddle/ PaddleOCR 3.7.0 + paddlepaddle-gpu 3.2.0 (isolated on purpose)
- .venv-mcp-md/ markitdown 0.1.7 + markitdown-mcp (mcp~=1.8.0, incompatible with docling)

Corpus (D:\Work\research\FileX\corpus\)
- pdf/tipico_texto.pdf          With removable text layer
- pdf/patologico_escaneado.pdf  SIN-text layer, tilted 1,7°, with gaussian noise
- pdf/escaneado_d1.pdf          degraded level 1
- pdf/escaneado_d2.pdf          degraded level 2 (150 dpi, more tilt, JPEG q60)
- pdf/escaneado_d3.pdf          degraded level 3 (100 dpi, 3-5°, low contrast, JPEG q25)
- video/, audio/, image/, data/ for the rest of categories

TEXT REFERENCE of scanned PDFs (identified in the 4 variants):
  "DOCUMENT ENCHANGE"
  "Text that only exists as pixels."
  "Must be recovered with OCR."

Marcas a batir (CER = tasa de error por carácter, medianas de n=9)
  Motor difficulty 2    difficulty 3
  RapidOCR        1,3 %          65,8 %
  PaddleOCR       0,0 %          75,9 %
  EasyOCR        43,0 %          57,0 %

Measurement harness: bench/lib/harness.sh
  gpu_acquire "<etiqueta>" / gpu_release   -> GPU EXCLUDED Lock
  measure "label" N -- command args... - medium-sized, range, clean label/SUCIA
  peak_vram command args... - maximum VRAM during execution
```

---

## 3. Rules common to the four agents

Include them in all prompts.

1. **A report file by agent.** Never two agents writing the same file `analysis/`, and reports `bench/` that they are not the same.
2. **New venv by motor.** Never install in `.venv-ai`, `.venv-paddle` nor `.venv-mcp-md`.
3. **Verify `torch.cuda.is_available()` in `.venv-ai` after each installation.** `pip install surya-ocr` already degraded torch `2.6.0+cu124` to `2.13.0+cpu` **without making a single mistake**. If it happens to `False`, abort that path and document it.
4. **Compulsory GPU Lock** for everything that the card uses.
5. **Mediums of n≥9.** With the active remote session, everything will be tagged `SUCIA`; it's structural, not a failure.
6. **Two attempts at trouble**, then document the exact error and continue. **No restart loops.**
7. **Reporting bugs as bugs.** A documented "can't install" measures the actual cost of integration, which is just what FileX needs to know.
8. **Do not close user applications, do not touch remote session, do not touch the `.wslconfig`, not modify `repos/`.**

---

## 4. Engine drive

### 4.1 Agent A — OCRmyPDF in WSL · **the cheapest and the most valuable**

| | |
|---|---|
| **Environment** | WSL2 Ubuntu 26.04 LTS |
| **Installation** | `sudo apt install ocrmypdf tesseract-ocr tesseract-ocr-spa unpaper pngquant` |
| **GPU** | ❌ He doesn't use it. **He doesn't need the lock** |
| **Risk for the existing** | **Zero** — other SO namespace, no Windows Venv involved |
| **Delivery** | `bench/ocrmypdf.md` + outputs in `bench/salidas-ocrmypdf/` |
| **Disc Cost** | ~500 MB |

**What is sought is not his OCR but his preprocessed.** OCRmyPDF delegates to Tesseract (CPU), as well as OCR engine will not win. Its value is in `--deskew`, `--clean`, `--remove-background`, `--rotate-pages`: tilt correction, noise removal and automatic rotation.

**The really interesting test is the composite:** use OCRmyPDF **only as preprocessor** and pass your way to RapidOCR and PaddleOCR. If that rescues the difficulty 3, the conclusion for FileX is not "add OCRmyPDF as an engine" but **"add a preprocessing stage before any OCR"** — which is an architectural find, not catalog.

**Pitfall known:** access to `/mnt/d/` from WSL is slow. Copy the corpus to the file system of WSL before measuring times.

---

### 4.2 Agent B — marker from clone · **the previous diagnosis was misleading**

| | |
|---|---|
| **Environment** | Venv new `.venv-marker` (Windows) |
| **Installation** | `pip install -e D:\Work\research\FileX\repos\ai-engines\marker` |
| **GPU** | ✅ Yes. **Compulsory lock** |
| **Delivery** | `bench/marker.md` + outputs in `bench/salidas-marker/` |
| **Disc Cost** | ~4 GB (torch 2.7 + models) |

**Context that the agent must receive.** A previous analysis concluded that marker was blocked by surya. **It's fake.** Reading the clone (commit `e1a6226` **of the marker repository, not of FileX** — that's why it doesn't solve here and we don't have to repair it, 2026-08-07):

- `marker/models.py:13,43` — the backend is a **public parameter**: `create_model_dict(..., inference_backend: str | None = None)` → `SuryaInferenceManager(method=inference_backend)`. The vLLM container is the default value, not the only way.
- `marker/models.py:27,31` — the server is **lazy**: *"only spawns a server when OCR is actually [neededed]"*, *"Holds no model; spawns/attaches the server on first call, not here."*
- `marker/builders/ocr.py:82` — *"clean pages already skip OCR entirely via pdftext"*. **A PDF with a text layer never touches the inference server.**
- `marker/builders/ocr.py:80` — your own code measures performance in flame.cpp (*"~7x on flame.cpp"*): that backend is a first-class supported pathway.

**Unique real block:** `torch>=2.7.0,<3` compared with the `2.6.0+cu124` installed → it demands its own venv.

**Plan in two phases, and the first one is almost free:**

1. **Phase 1 — without inference server.** Convert `corpus/pdf/tipico_texto.pdf` (it has a text layer). It should work **without booting any server**. Verify with `nvidia-smi` and with logs that are not actually released. If this happens, marker is usable and we already have the main answer.
2. **Phase 2 — only if 1 it works and there's time.** Royal OCR on Scans with `inference_backend="llamacpp"`, that needs the binary `llama-server` (your docstring gives instructions for Linux/macOS → **fits better in WSL**). **Don't try the backend vLLM**: you know that reservation 10,4 GB of 9,7 and hangs without exception.

---

### 4.3 Agent C — south, backend and configurable VRAM

| | |
|---|---|
| **Environment** | Venv new `.venv-surya` (clean copy; **not to use `.venv-ai`**) |
| **GPU** | ✅ Yes. **Compulsory lock** |
| **Delivery** | `bench/surya-reintento.md` |
| **Disc Cost** | Via A: ~2 GB · Via B: **10–20 GB** (image vLLM) |

**Context.** The phase 2 "surya doesn't work" after testing **only the default backend**. Surya 0.22.1 he's four: `vllm.py`, `llamacpp.py`, `openai_client.py`, `spawn.py`. AND `settings.py` is a `BaseSettings` pydantic, so **all is configurable by environment variable**:

```
SURYA_INFERENCE_BACKEND       # "vllm" | "llamacpp" | None (auto)
VLLM_GPU_MEMORY_UTILIZATION   # 0.85 by default -> 10 445 MiB, it doesn't fit
VLLM_DOCKER_IMAGE             # vllm/vllm-openai:v0.20.1
```

**Two tracks, by order of cost:**

- **Via A — `SURYA_INFERENCE_BACKEND=llamacpp`.** No container, no reservation 85 %. He needs the binary `llama-server` (llama.cpp). **Preferable.**
- **Via B — `VLLM_GPU_MEMORY_UTILIZATION=0.5`** → 6,1 GB instead of 10,4. With the ~2,5 GB of the desk suman 8,6 of 12: **it fits, but without margin**. The toolkit is already checked, so the container will start 10–20 GB.

**Critical pitfalls:**

- **Surya hangs without exception or trace** when you cannot reserve VRAM. **Put timeout on everything** (for example 300 s) and kill the process; not expect a mistake that will not arrive.
- **Your installation tumbed CUDA once in silence.** Install in your own venv and verify `.venv-ai` after.
- If both tracks fail, **try surya ≤0.17.1** in venv apart: the versions prior to the 0.20 are PyTorch in process, without server backends 80 published versions.

---

### 4.4 Agent D — MinerU with the extra `vlm`

| | |
|---|---|
| **Environment** | Venv new `.venv-mineru` |
| **Installation** | `pip install "mineru[vlm]"` — **NO `[vllm]`** |
| **GPU** | ✅ Yes. **Compulsory lock** |
| **Delivery** | `bench/mineru.md` |
| **Disc Cost** | ~6–8 Estimated GB (check before downloading) |

**Context.** It was postponed by weight (71,6k lines), not by a failure. Two things make it cheaper than estimated:

- His extra `vlm` requests **`torch>=2.6.0,<3`**: **compatible with the torch already installed**. It does not require a new version.
- The extra `vllm` it's heavy (`vllm>=0.10.1.1`). **Avoid it.**
- Alternative if pip gives trouble: `repos/ai-engines/MinerU/docker/global/` with its `compose.yaml`. Viable now that toolkit is verified.

**License already settled**, don't have to investigate it: Apache-2.0 with additional terms whose thresholds (100 M active monthly or 20 M USD per month) are irrelevant. It only requires attribution if online service is offered.

**What to measure:** quality on 4 PDF scanned compared with Docling (which already achieved editing distance 0 on the pathological), VRAM of peak, and **cold loading time** — your model stack is the reason for the postponement, so the decisive fact is how much it costs to have it warm.

---

## 5. What should contain all reports

To make the four comparable to each other and to what has already been measured:

1. **What was installed and how much he occupied** (`du -sh` of the venv, size of the models downloaded).
2. **If he broke or not**, with the exact error if not.
3. **Precision**: editing distance and CER against reference text, for the 4 variants of difficulty.
4. **Speed**: median n≥9 with your label `limpia`/`SUCIA`.
5. **VRAM of peak** (`peak_vram`).
6. **Cold charging time compared with hot.**
7. **Verification of `.venv-ai` continues with `torch.cuda.is_available() == True`.**
8. **Verdict**: enters FileX, on which paper, and at what cost of integration?

---

## 6. Quick Template

Replace what goes between `⟨⟩`:

```
Pre-research FileX project, a universal file converter.
Escribe en español. Proyecto: D:\Work\research\FileX\

TAREA: Íobjective of the agent, of the tab §4⟩

[PEGA AQUÍ EL BLOQUE DE CONTEXTO COMPARTIDO DE §2]

SPECIFIC CONTEXT OF THIS MOTOR:
⟨the corresponding paragraph §4, including their pitfalls⟩

CONCRETARY-GENERAL:
⟨the plan by phases of the tab⟩

INTRODUCTION: A single report in ⟨bench/xxx.md⟩, more outputs in Íbench/exitings-xxx/⟩.
Do not touch analysis/, or other bench/, or corpus/, or reposses/.
The report should contain the 8 points §5 of AGENTES-PRUEBAS-PENDIENTES.md.

REGLAS:
[PEGA AQUÍ LAS 8 REGLAS COMUNES DE §3]
```

---

## 7. Order and parallelization

**The scarce resource is the GPU: only one agent at a time about it.**

| Phase | Agents | Containment |
|---|---|---|
| **1a (in parallel)** | **A · OCRmyPDF (WSL, CPU)** + **B · marker (Windows, GPU)** | They only compete for CPU cores. A doesn't need the lock |
| **2ª** | **C · surya** | Needs GPU exclusively |
| **3ª** | **D · MinerU** | Needs GPU exclusively |

**Recommendation:** start by **A and B together**. They are the two of the highest value and the lowest risk, and between both answer the two open questions — if the preprocess rescues the difficulty 3, and if marker is usable. C and D are to complete the map; you can decide if they deserve the **after** to read the reports of A and B.

If you run just one: **the A**. Risk zero, trivial effort, and is the only candidate for the hole that no one solved.

---

## 8. Reference documents

| Path | What for |
|---|---|
| `ANALISIS-COMPLETO.md` | The entire analysis of the ecosystem, 21 tables |
| `PLAN-ORQUESTADOR.md` | The Construction Plan of FileX |
| `bench/gpu-fase1.md` | NVENC, VRAM, whisper, docling — and the failure of surya |
| `bench/gpu-fase2.md` | The three OCR engines and the brands to beat |
| `bench/referencia-nativa.md` | Gold standard and 46 rules of regression |
| `analysis/surya-marker.md` | Code analysis of both |
| `analysis/OCRmyPDF.md` | Why your preprocessing matters |
| `analysis/MinerU.md` | Licensing and weight |
| `bench/lib/harness.sh` | The measurement harness |
