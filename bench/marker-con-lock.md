# Running Marker with the GPU lock held (B3)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/marker-con-lock.md)

**Lane `gpu/`, round 14, worker1.** Branch `gpu/marker-con-lock`.
Harnesses and outputs in [`bench/salidas-marker-lock/`](salidas-marker-lock/).

**What was it that you asked for:** the measure `B3` outstanding from 19/08 —time, VRAM peak and CER `marker` on `corpus/pdf/tipico_texto.pdf`—, by the **road (a))** that [`bench/suelo-y-mcp.md`](suelo-y-mcp.md) §3.3 left written and failed to prove: *take the GPU lock and let it `marker` use the card*.

**What's up:** **`B3` closes by BLOQUEO, with root cause measured and with the trace of the subject ahead** — and the cause is not of `marker`, nor the lock, nor the VRAM, nor the invocation:

> **The vLLM container that `surya` spear can't start on this machine, because your PyTorch is compiled against CUDA 13.0 and the driver of the machine is CUDA 12.8.** It is a property of the pair (image, driver), not the order, and no environment variable `marker`/`surya` changes.

That makes the discards separate from `B3`, `B4` (and `B5` (MinerU — the three *«by container vLLM»*— in **a single machine fact**, that now has number.

Everything was measured with **other agent working on the CPU lane**: machine **no** I was clear, and every tan goes with his two witnesses.

---

## 0 · Start, checked before measuring anything

| Check | Result | Why |
|---|---|---|
| `git lfs checkout` in the *worktree* | 39 objects, 266 MB, local warehouse | pitfall 34 |
| **Size** of `corpus/pdf/tipico_texto.pdf` | **3 219 B** | pitfall 107: a pointer *exists*; checks the size |
| `python ci/integridad.py` | 9 of 9 green, 111 pitfalls without gaps | — |
| `filex.gpu` importable from `.venv-marker` | yes, by `sys.path`, **without installing anything** | `CLAUDE.md` §1: protected venv |

The harness checks the size of the entrance itself and declares **blocked** if they're not 3 219 B, for a *worktree* without LFS produces a mistake and not a fake CER.

---

## 1 · The mechanism, probed: why a `torch` CPU does not prevent the GPU container

`suelo-y-mcp.md` §3.2 measured the **done** —`marker` starts `docker run --gpus device=0` although his
`torch` whatever `+cpu`— and left the **cause** as a guess: *«probably because it detects the GPU of the MÁQUINA... not the interpreter's ability»*. The guess was correct and now it's located (**MEASURED** by reading the code installed):

`.venv-marker/Lib/site-packages/surya/inference/__init__.py`, `_has_nvidia_gpu()`:

| Line | Criterion | In this machine |
|---|---|---|
| 38 | `torch.cuda.is_available()` | **False** — `torch 2.13.0+cpu` |
| 47 | `os.path.exists("/dev/nvidia0")` | False — it's Windows |
| **50-56** | **`shutil.which("nvidia-smi")` + `nvidia-smi -L`** | **True** — `C:\Windows\System32\nvidia-smi.exe` |

`_autodetect_backend()` (63-68) returns `"vllm"` as soon as that's true, docstring says why there is a third criterion: *«the torch wheel can be newer than the driver... that would quietly tune us to the backend CPU of flame.cpp on a machine that should run vllm»*.
**The check that exists to not be mistaken with the driver is exactly the one that here leads to an image that the driver does not support.**

**General implications:** «this venv is CPU, then you don't need the lock" is fake **any** the criterion of "does the lock need?" cannot be a property of the interpreter, because the library looks at the **machine**.

### 1.1 Versions, and a property note

| Package | Version |
|---|---|
| `marker-pdf` | 2.0.0 — **editable**: the code lives in `repos/ai-engines/marker`, not in the venv |
| `surya-ocr` | 0.22.1 |
| `torch` (venv) | 2.13.0+cpu (`torch.cuda.is_available() = False`, verified) |

That `marker` be editable imports by `CLAUDE.md` §1: your source is low `repos/`, which is
**untouchable**. None of this order is edited.

### 1.2 The adjustments that decide

`surya/settings.py` is a `BaseSettings` **without `env_prefix`**: each field is fixed with a variable of environment **of the same name**.

| Adjustment | Defect | Line |
|---|---|---|
| `SURYA_INFERENCE_BACKEND` | `None` (car) | 49 |
| `SURYA_INFERENCE_AUTOSTART` | `True` | 51 |
| `SURYA_INFERENCE_STARTUP_TIMEOUT` | **`600.0`** | 73 |
| `VLLM_DOCKER_IMAGE` | `vllm/vllm-openai:v0.20.1` | 96 |
| `VLLM_GPU_TYPE` | `4090` (**no entrance `3060`** in your table) | 99 |
| `VLLM_GPU_MEMORY_UTILIZATION` | **`0.85`** | 104 |

*(The `0.85` date **of the source**, confirmed by second track: the vLLM itself prints
`'gpu_memory_utilization': 0.85` in its `non-default args`. The line of orders that captured my harness came out **truncated** in log —`--gpu-memory-utilization 0`—, and taking it from there would have been publishing a `0`.)*

---

## 2 · What changed in the machine from the 31/08

This is not a third re-entry of the same problem: **two of the three worker barriers10 were no longer** (MEASURED on 04/09).

| `suelo-y-mcp.md`, 31/08 | Today |
|---|---|
| `docker images` → **no image `vllm/*`**; I try 1 it's gone **432 s** pulling her away | **`vllm/vllm-openai:v0.20.1` present, 31,8 GB**, `Metadata.LastTagTime = 2026-09-03T21:33:33Z` |
| — | `~/.cache/datalab/surya/` bring it in `fast_layout_server.log` and `ocr_error_server.log` **of the 03/09**: the local servers of southya already ripped off well here |
| — | The runtime `nvidia` **exists** (`docker info` → `nvidia:{nvidia-container-runtime}`) |

**And a correction `CLAUDE.md` §1, that is a data of expired environment and not a rule that changes** (MEASURED): The table describes `.wslconfig` as *«the 2 vCPU and 1,9 GiB of the VM of Docker»*. Today's file says **`memory=10GB`** and **`processors=6`**, and `docker info` confirms it from the other side: **10 429 259 776 B (9,71 GiB) and 6 CPU**. The rule—not touching it—is worth it; what expired is the figure with which it is justified, and with it any reasoning of
type *«that doesn't fit in Docker's VM»*. I was about to use it as a hypothesis myself.

---

## 3 · I'm trying to try 1 — the pure path (a)

```
D:\Work\research\FileX\.venv-marker\Scripts\python.exe \
  bench/salidas-marker-lock/medir_marker_lock.py --etiqueta i1 --tope 1500 --espera-lock 300
```

# That's what he's throwing `marker_single <pdf> --output_dir <desechable>/out --output_format markdown`, **without
`--mode` and without `TORCH_DEVICE`**: the way (a) as, letting `marker` choose.

### 3.1 The unlink, with `rc` per cell

**MEASURED** (`resultado_i1.json`, `log_i1.txt`):

| Magnitude | Value |
|---|---|
| `rc` of `marker_single` | **1** |
| Duration | **643,87 s** |
| He cut my cap off 1 500 s? | **No** (`tope_alcanzado = false`): he died alone |
| RSS feed (process + children) | 2 246,3 MB (nn=2 573 samples to 0,25 s) |
| **VRAM Pico (machine total))** | **2 083 MiB** (n=586 to 1 (s), on **1 999** base |
| Output `.md` | **does not exist**, 0 B |
| `docker run` seen by the | **36 s** (worker10: 432 s and 20 s) |
| New containers at the end | **0** · killed: 0 · orphans: 0 |
| Written out of fate | **0 files** |
| Lock | taken in 7,41 ms, **released** |
| Witnesses | drift **×1,55** (38,79 → 60,07 (ms); level **×0,54** (88,6 → 47,63 ms) → **`SUCIA(deriva ×1,55)`** |

**There is no CER to publish, and to say it is part of the result.** Without `.md` there is no text: to publish a "CER" = 100 %» would be the fault of the pitfall 99 —a motor that did not run puncture just like one that read nothing. The harness leaves it written in the JSON (`nota_trampa_25`) instead of filling the gap with a number.

### 3.2 Prediction registered before measuring, REFUTED

The commit `b5db2f7`, done **before** to launch, left written: *«vLLM will ask 0,85 × 12 288 = 10 444 MiB and there's ~10 100 free, so a bug is expected by VRAM»*. The number was soda: the beak was **2 083 MiB on 1 999 base, +84 MiB**, and the tour of the 586 samples go from 1 997 to 2 083 — the vaivén of the desk, whose tour `lock-de-maquina.md` §2.1 measured in 156 MiB with n=90. **vLLM died without reservation VRAM**: the failure occurs *before* of the budget
it gets checked, so arithmetic reasoning pointed to a place where it doesn't happen.

*(Notice of instrument: `12 288 − libre` and `memory.used` are not the same measure to the MiB, and the noise of the instrument is of ±43 MiB (`ocr-produccion-sidecar.md`). The +84 it's not zero; the firm is that there's no trace of a reservation ~10 GB.)*

### 3.3 The new one compared with the 31/08: the container ARRANCA

`suelo-y-mcp.md` measured twice a container **never came to be created** (*«I kept pulling the image»*). Today it starts: `docker ps -a` he gave it to him `Up 16 seconds` and then `Up About a minute`, and vLLM 0.20.1 printed banner, `non-default args` and model configuration before dying with
`RuntimeError: Engine core initialization failed. See root cause above.`

**And the root cause of that death is what the attempt 1 you can't say**, not for self-reliance:
`marker` he asks for it and does not get it. His trace—the subject’s— ends up like this:

```
surya.inference.backends.spawn.SpawnError: vllm server failed to become healthy at
http://127.0.0.1:59179 within 600.0s.
--- last vllm server logs ---
Error response from daemon: No such container: surya-vllm-59179
```

### 3.4 A failure of the AJENO instrument: the pitfall 25 in third party code

`spawn.py:341-350` does just what to do, with the written comment:

> *«Take logs from the server itself **before** that the cleanup will take the container (`--rm`), because if not the real reason of the failure is lost and all you see who calls is this timeout.»*

**And he loses himself the same.** `_capture_server_logs` (`spawn.py:141-151`) does
`docker logs --tail 100 <nombre>`, and by then **the container no longer exists**: he went on his own and `--rm` it erased at that moment, not at the `_cleanup()` the defence covers the case *«alive but insane»* and **not the case “did»**, that is the one that happens:
`--- last vllm server logs ---` followed `No such container`.

**And I fell into the same stone a minute later**: seeing the `Engine core initialization failed` I threw a `docker logs <nombre>` to keep it whole and he answered `No such container` — I had gone between my tail reading and my order §4 throw the container
**without `--rm`** and record with `docker logs -f` **from the start**.

---

## 4 · The probe: Why the container dies

It's not an attempt to measure `B3`: it is the instrument that converts “could not” into “cannot be done for this”. It reproduces the order **built from the source** (`vllm.py:143-198` + defects of
`settings.py`), with three changes **of the instrument and none of the subject**: without `--rm`, with
`--name` and unique (`filex-b3-sonda-<epoch>`) and with log recorder on continuous.

**MEASURED** (`resultado_sonda_vllm.json`, `log_contenedor_sonda.txt`, 166 lines):

| Magnitude | Value |
|---|---|
| `docker run` | **rc=0** — the container is created and ripped |
| State along 34 probes | `running` of 1,1 s a 102,9 s |
| **Die to the** | **109,2 s** |
| **`docker inspect`** | **`exited｜ExitCode=1｜OOMKilled=false`** |
| Used VRAM Pico (total) | **2 231 MiB** — the base of the machine |
| `docker rm -f` | **rc=0**; `sobrevive = False` |
| Lock | taken in 8,14 ms, released |

**`OOMKilled=false` closes by number the memory hypothesis**, both VRAM and VM RAM — which was my other suspicion, now that the VM has 9,71 GiB and no 1,9.

### 4.1 The root cause, with the trace ahead

`log_contenedor_sonda.txt`, lines 63 and 101 (appears twice: in the `EngineCore` and repropating):

```
RuntimeError: The NVIDIA driver on your system is too old (found version 12080).
Please update your GPU driver ... Alternatively, go to: https://pytorch.org to install a
PyTorch version that has been compiled with your version of the CUDA driver.
```

And the two versions they face, **measures each on its side**:

| Side | Value | How it was measured |
|---|---|---|
| **The machine** | driver **572.61**, **CUDA 12.8** (= `12080`) | `nvidia-smi` |
| **The image** | **`torch 2.11.0+cu130`**, `torch.version.cuda = 13.0` | `docker run --rm --entrypoint python3 vllm/vllm-openai:v0.20.1 -c "import torch; …"` |

The `12080` of the message **is exactly the CUDA 12.8 of this machine**, so the attribution is not dependent on interpreting anything: the number the container says to have found is the one that
`nvidia-smi` public from outside.

**This is structural.** The lock doesn't fix it, the VRAM, or the VRAM `--mode`, nor `TORCH_DEVICE`, or any of the four levers of §5: **is the pair (image, driver)**. The only two outputs touch things a worker doesn't decide:

1. **Update the NVIDIA driver of the machine.** It's the user, and **risk measured compared with the**: `.venv-ai` (torch cu124), `.venv-paddle` and `.venv-mcp-md` are declared
   *fragile, not installing* in `CLAUDE.md` §1, and the pitfalls 12 and 13 it's the two of that same family. **No proposal**: is written for those who have that decision.
2. **Fijar `VLLM_DOCKER_IMAGE` a compiled image against CUDA 12.x.** It's the only real lever, and its cost is in sight: **dozens of GB** download, without guarantee that an older vLLM will serve `datalab-to/surya-ocr-2` with `--speculative-config mtp`, that is recent.
   **PENDING**, and with the saving that to prove it changes the subject.

### 4.2 This is pitfall 13 again, on another path

`CLAUDE.md` pitfall 13 says: *«`onnxruntime-gpu` 1.29.0 demands CUDA 13 and falls to CPU in silence»*.
This is it **the same machine fact with another engine and other fault mode**: the GPU ecosystem has gone to CUDA 13 and this machine is in 12.8. There he fell to CPU in silence; here he revells the 109 s with `ExitCode=1`. **The border is the same and is no longer a package: it is from the machine.**

---

## 5 · The way (b), without spending an attempt to find out

`suelo-y-mcp.md` §3.3 left the road (b) as *«find and verify a way to deactivate the backend vLLM ... untested»*. This is the (a) and **don't try**; leaves the map sounded by reading, marked `PENDIENTE` intentionally.

| Palanca | What would I do | Status |
|---|---|---|
| `marker_single --disable_ocr` | `builders/document.py:63` he doesn't call the `OcrBuilder`; `scripts/convert.py:182-192` **it doesn't matter** `SuryaInferenceManager` | **PENDING** |
| `SURYA_INFERENCE_AUTOSTART=False` | `spawn.py:261-265` starts `SpawnError` **instead of** `docker run` | **PENDING** |
| `SURYA_INFERENCE_BACKEND=llamacpp` | avoids the container, but demands `llama-server`, **absent from the PATH** and without packet manager | **PENDING**, probably dead |
| `SURYA_INFERENCE_URL=<servidor>` | is attacked to an existing OpenAI-compatible server | **PENDING** |

Two notices **MEASURED** for reading, saving an entire attempt:

1. **`--mode fast` it couldn't work.** Just change the model *layout* (`builders/layout.py:88-93`, local rf-detr); **recognition** keep going to the VLM (`marker/models.py:54`,
   `builders/ocr.py:99`). I'm trying 2 of worker10 did not fail for bad luck: `--mode` does not make that decision.
2. **`--mode quality` does not exist** (`config/parser.py:86`: `click.Choice(["balanced","fast"])`), and with `torch` CPU `converters/pdf.py:127-135` **I'll be right `fast` only**. That is, worker10 explicitly passed the value that the program was going to take on its own — **it wasn't a second mitigation, it was the same**.

**And no lever "does work" the OCR.** In Southya 0.22.1 `recognition/`, `layout/` and
`table_rec/` they don't bring model anymore — only `__init__.py` and `schema.py`, delegated to the manager—so, **no backend of local recognition in torch**. What they give is a **decision** instead of a container. The likely outcome of the road (b) is *«marker doesn't make OCR on this machine»*, no *«marker makes OCR on CPU»*.

---

## 6 · Lock: the pitfall 88 reproduced in this batch, and refined

The order compels us to `tomar()`/`soltar()` instead of the `with` by the pitfall 88. The pitfalls 59 and 79 they force the other: **measure also the historical version in the very batch** before publishing a ratio `GPU_LOCK` pointing to a file **control** not to touch the real lock (`medir_lock.py`, **median n=9**):

| Camino | Median | Rank | Pitfall 88 (23/08) |
|---|---|---|---|
| `tomar()` + `soltar()` | **0,858 ms** | 0,768-7,796 | 1,341 ms |
| `with gpu.Lock(...)` | **47,179 ms** | 42,683-52,245 | 47,483 ms |
| `guardia()` alone | **48,720 ms** | 46,213-65,006 | (`nvidia-smi`, 46,9 ms) |
| **Ratio `with` / `tomar+soltar`** | **×54,99** | | ×35,4 |

**The conclusion of the pitfall 88 confirmed and its ratio is not transferred.** The `with` reproduces the centess (47,179 compared with 47,483 (ms) and `guardia()` alone costs **more than the `with` whole**, confirming that *all* the cost of `with` the guard is not the lock: `tomar+soltar` returns **0,858** compared with 1,341 ms, and with this the ratio passes from ×35,4 to
**×55,0**. If I had divided my 0,858 between its 47,483 would have published ×55,3 and would have been successful by luck; **the ratio is of the batch, the fact is of the code.**

*(The `tomar()` cold of the first use of a process is more expensive: 7,41 more in the attempt 1 and 8,14 ms in the probe, consistent with the 7,796 maximum n=9. A harness that takes the lock once pays that value, not the median.)*

---

## 7 · Cleaning check, and a difference between my two harnesses

**I'm taking it when I'm done:**

```
lock:         fichero inexistente · gpu.esta_libre() = True · gpu.dueno() = None
docker ps -a: los 5 de FileX en marcha + los 2 `Created` del 03/09 (16:17 y 16:24), AJENOS
nvidia-smi:   2 022 MiB usados · 10 094 MiB libres  (base: 1 999 / 10 117)
```

No container `surya-vllm-*` nor `filex-b3-sonda-*` survives; no file outside the destination. **The two containers in `Created` they're from the 03/09, before this round, and they haven't touched**; both `filex-gpu-mutex.*.json` of `%TEMP%` they're from the **31/08**, 0 B and others, either.

### 7.1 My harness left DOS live processes 50 minutes, and the disposable with them

**This was found by the final verification, not the harness, and it is the most actionable finding of the day.**

When he found that nothing was left, the disposable of the attempt appeared 1 —
`%TEMP%\filex-b3-i1-uuw_ncz5`— **still on disk**, with the `shutil.rmtree` of the `finally` failing with:

```
PermissionError [WinError 32] El proceso no tiene acceso al archivo porque está siendo
utilizado por otro proceso: 'C:\Users\krato\AppData\Local\Temp\filex-b3-i1-uuw_ncz5'
```

**And the directory was VACÍO**, so it wasn't an open file: it was the **`cwd`**. The complete chain, MEASURED:

1. My harness passes `cwd=desechable` to `marker_single` (pitfall 21: there are engines that write in the
   `cwd`, so they get one to use and throw).
2. `surya` start **local torch servers** with
   `subprocess.Popen([sys.executable, "-m", <server>, …])` (`common/batch_service/client.py:47-71`) — of the `fast_layout` and `ocr_error`, that **no** they're Docker but processes, and **inherit the
   `cwd`**.
3. `marker_single` dies with `rc=1`… **and they don't.** Your descriptors say it with name and time:
   `~/.cache/datalab/surya/fast_layout_server.json` (`pid 41452`, **04/09 08:15:47**) and
   `ocr_error_server.json` (`pid 31624`, **04/09 08:16:00**) — I try 1 he ripped off the
   **08:15:34**. `tasklist` I gave them **live ~50 minutes later**.
4. With that one `cwd` retained, the directory cannot be deleted.

**Causal test, no correlation:** the same `rmtree` that I returned `WinError 32` **works at the first** after a `taskkill /F` a those two PIDs. A change, an effect.

**And the fault is mine, in two places, the two of the same kind:**

- **I just kill the tree on the emergency road.** My loop makes
  `if tope_alcanzado or proc.poll() is None: <matar hijos y padre>`. When `marker` **ends up alone** —that's what happened—that branch doesn't run and **orphans stay**. The cleaning was written for the rare case and not for the normal.
- **`shutil.rmtree(..., ignore_errors=True)` he swallowed it.** The `finally` tried to erase, failed, and
  **he didn't record it anywhere**: JSON declares the disposable as if it had been erased.
  It's a silence that I made, exactly from the family that this project carries 111 pitfall documenting.

None of this invalidates the measures of §3 and §4 —orphans are two servers of layout 3,9 MB of RSS each, do not touch the GPU and appear *after* of the `rc`—, but **is just the material of the pitfall 47**: *«a `taskkill /F` no `finally`: leave a disposable R18 by conversion to flight, and `%TEMP%` he came to 978 directories in less than five hours»*. There was no need for a `taskkill`: **enough the engine ends normally and leaves alive children.**

It's already clean: the two killed PIDs and the disposable erased, verified with `os.path.exists`.

### 7.2 A defect of MY instrument, with positive control

The coordinator observed, from the outside, that after the probe the lock file named
`B3-sonda-vllm` with a `winpid` already dead, while my JSON declared
`lock_libre_tras_soltar = True`. When I went to look at him **the file no longer existed**, so **I can't say the mechanism of that particular episode** and I leave it as an observation—a plausible explanation is not a mechanism (pitfall 36)—.

**What is left of MEASURE, with positive deterministic control, is that my field could not have seen it.** Writing a lock file with a dead and old owner, about a `GPU_LOCK` control:

| Status | `gpu.esta_libre()` | `gpu.dueno()` |
|---|---|---|
| file lock **present**, owner of a foreigner dead | **`True`** | **`None`** |

**The two functions look at the mutex `Global\`, not the file.** So a harness that declares "freelock" with `esta_libre()` he's declaring *«the mutex is free»*, which is **half of the exclusion**: while 24 of the 25 test harnesses `.py` continue to take `O_CREAT|O_EXCL` about the file (pitfall 96), an orphan file **is** exclusion for them and **is** invisible to this check, it's the average exclusion of the pitfalls 77 and 96 view from the side of the *witness* in
time on the side of *taken*, and the pitfall 44 in its exact form: **an honest field — the mutex is free — with a name that promises more than it looks.**

A harness that means "I didn't leave the lock" has to check **the two populations**:
`esta_libre()` **and** `os.path.exists(gpu.fichero_lock())`. My two harnesses checked one.

---

## 8 · What's left `PENDIENTE`

- **The measure `B3` (time/VRAM/CER `marker`) still does not exist, and by the way (a) will not exist in this machine** while the driver is CUDA 12.8. It's not a work slope: it's a cause block.
- **`VLLM_DOCKER_IMAGE` with an image `cu12x`** — the only lever that could relive the path (a). Tens of GB and no guarantee that it will serve the model. **PENDING**, and change the subject.
- **The whole path (b)** (§5): the four levers are located and no one executed.
- **If `.venv-marker` (1 205 MB) departs or stays** on the protected list: it remains the teacher's decision. With today there is a new argument that before there was no —**your OCR engine cannot work on this machine with this driver**—, but the decision is not mine.
- **It hasn't been measured** if `marker` produces something useful with `--disable_ocr` about a PDF with a text layer, which is just the case `tipico_texto.pdf`. It's the cheapest way to get out `B3` of the blockade and **it's not touching**.

---

## 9 · Proposed text for the teacher

**I haven't edited `ESTADO-Y-REPARTO.md` nor `CLAUDE.md`** (there is another worker within). I propose:

### 9.1 Report registration (Table of §1), for that `ci/integridad.py` pass

`ci/integridad.py` today **`FALLA: informes-registrados`** with
`marker-con-lock.md` — and **it's correct that I fail**: the report exists and is not quoted. **I haven't checked it out because the record lives in `ESTADO-Y-REPARTO.md`**, that the order forbids me to play for having another worker inside. The other eight checks are in green:

> | 04/09 | **`bench/marker-con-lock.md`** (worker1, lane `gpu/marker-con-lock`) | **`B3` closed by BLOQUEO, with the root cause measured — and it is not the one that no one expected.** Take the GPU lock (camino (a) `suelo-y-mcp.md` §3.3) and letting it `marker` use the card, `marker_single` gives **`rc=1` to the 643,87 without producing `.md`**. The container **yes, it does** this time (the image was already in, 31,8 GB, tagged the 03/09) and dies to the **109,2 s** with **`ExitCode=1`, `OOMKilled=false`** and `RuntimeError: The NVIDIA driver on your system is too old (found version 12080)`: the image brings **`torch 2.11.0+cu130`** and the machine is **driver 572.61 / CUDA 12.8**. **It's not VRAM** —peak 2 083 MiB on 1 999 base, +84 MiB, and `OOMKilled=false`—, what **refutes the prediction that this same report recorded before measuring** (`b5db2f7`: «it'll fail for VRAM, 0,85×12 288 = 10 444 > 10 100»). It's the pair (image, driver): the pitfall 13 again, with another engine and without falling to CPU in silence. Also located the mechanism that `suelo-y-mcp.md` §3.2 left as a guess — `surya/inference/__init__.py:50` uses **`nvidia-smi -L` as the Third Criteria** of `_has_nvidia_gpu()`, that's why a `torch +cpu` it does not prevent anything—and why `--mode fast` could not work (only change the layout; `--mode quality` and with CPU torch `fast` was already the defect. Reproduced in this batch the pitfall 88: `tomar+soltar` **0,858 ms** compared with `with` **47,179 ms** (n=9) → **×55,0**, and `guardia()` alone costs more than the `with` whole. Proposal **pitfall 112** within the report |

### 9.2 Row `B3` inventory line 285, three columns)

> | **B3** | *(the tachado and the worker10)* … **CAUSA RAÍZ MEASURED 04/09/2026 per worker1** (`bench/marker-con-lock.md`), **along the way (a): with the GPU lock taken and letting it `marker` use the card.** The container **start** —image `vllm/vllm-openai:v0.20.1` it's already on the machine, 31,8 GB, `LastTagTime` of the 03/09, and the 31/08 I wasn't—and **dies to the 109,2 s with `ExitCode=1` and `OOMKilled=false`**: `RuntimeError: The NVIDIA driver on your system is too old (found version 12080)`. The image brings **`torch 2.11.0+cu130`** (measured with `docker run --entrypoint python3`) and this machine is **driver 572.61 / CUDA 12.8**. **`marker_single` returns `rc=1` to the 643,87 and does not produce `.md`, so there's no CER to publish** —publish 100 % it would be the pitfall 99—. **It's not VRAM**: peak 2 083 MiB on 1 999 base. **It is of the pair (image, driver) and does not prevent any variable of environment `marker`/`surya`**: the two outputs are to update the driver — user decision, with `.venv-ai`/`.venv-paddle`/`.venv-mcp-md` declared fragile compared with them—or `VLLM_DOCKER_IMAGE` with an image `cu12x`, tens of GB and no guarantee. **`B3` closes by decision, just like `B4` (and `B5` (MinerU), and for the SAME mechanism — which now has number: the vLLM container cannot work on this machine with this driver, and that converts three separate discards into a single machine fact.** It's not the cheapest way to get him out of the block: `marker_single --disable_ocr` about a PDF **already has a text layer**, that is fair the case of `tipico_texto.pdf` | 🔴 **CLOSED BY BLOCK, root cause measured (driver CUDA 12.8 vs image cu130)** · `bench/marker-con-lock.md` |

### 9.3 Withdrawal of a datum expired `CLAUDE.md` §1

The row of `.wslconfig` says *«the 2 vCPU and 1,9 GiB of the VM of Docker»*. **Today they are `memory=10GB` and `processors=6`**, confirmed from the other side by `docker info` (9,71 GiB, 6 CPU). The rule does not change; the number does, and is used to reason.

### 9.4 Nominee pitfalls (if the teacher accepts them, **at the end**, as 112 and 113)

Both of them come out of flaws **my own instrument**, not the engines measured 112 is the most actionable: it affects any project harness that gives a `cwd` disposable to a motor that boots own servers.

> 112. **A motor can TERMINATE well and leave live children who hold the disposable for their `cwd`, and written cleaning for the emergency road is not executed in the normal — 04/09 with causal test** (`bench/marker-con-lock.md` §7.1). `marker_single` died with `rc=1` and **their two local southern servers were still alive ~50 minutes** —`fast_layout` (`pid 41452`) and `ocr_error` (`pid 31624`), with the `Popen([sys.executable, "-m", <server>])` and therefore **children who inherit `cwd`**—, so the `shutil.rmtree` of the `finally` failed with **`WinError 32` about a directory**: it wasn't an open file, it was the `cwd`. The same `rmtree` **works at the first** behind a `taskkill /F` two mistakes made it invisible: (a) the slaughter of the tree was under `if tope_alcanzado or proc.poll() is None`, that is **only on the road of exception**, and the engine ended alone; and (b)) **`ignore_errors=True` the bug was swallowed without registering**, so the JSON declared the disposable erased 47: there was a need for a `taskkill` to leave disposable orphans; **here's enough that the engine is usually finished**. And expand the 37 on the other side: the children were watched **Docker** —that they did kill themselves with `docker rm -f`— and not the children **process**, in Southya 0.22.1 are half of the architecture (`cleanup_kind: "process"` compared with `"docker"`, and the descriptor himself says so). **Kill the tree also when the process successfully leaves, and that the removal of the disposable REGISTRates its failure instead of swallowing it.**
>
> 113. **A witness of "I didn't leave the lock" can look at only one of the two exclusion populations, and the field that says it is honest — 04/09 with positive control** (`bench/marker-con-lock.md` §7.2). `gpu.esta_libre()` and `gpu.dueno()` consult **mutex `Global\`**; with a lock file **present** and of the owner of a dead man return **`True`** and **`None`**. Pitfall 96 he's already measured *the old one is still the exclusion until the last consumer is mined* —**24 of 25 test harnesses `.py` take `O_CREAT|O_EXCL` about the file**—, so an orphan file **is** exclusion for them and **it's invisible** for this witness, it's the pitfall 44 in its exact form: **the field says the truth (“the mutex is free”) and its name promises something else (“the lock is free”»)**, and that's why no one argues **both**: `esta_libre()` **and** `os.path.exists(gpu.fichero_lock())`. Corolary that expands the 77: **half exclusion is worse than any, and half TESTIGO is worse still**, 'Cause the good half reports in green.
