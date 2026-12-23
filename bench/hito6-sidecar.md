# Milestone 6 · Sidecar acceptance criteria

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/hito6-sidecar.md)

**Agent S6 · 2026-08-28 · milestone 6 (IA steel) and N23** Outputs and harnesses: `bench/salidas-hito6/` · Code: `filex/sidecar.py`,
`pruebas/test_hito6.py` · Report: this file.

---

## 0. What to take

*(figures and tables, in the sections quoted)*

1. **MEASURED — "two resident models" is not realizable in a process, and not by memory: by DLL.** Cargo `faster-whisper` and then RapidOCR in the same process kills the process **10 of 10** cumshot, with
   `Could not load symbol cudnnGetLibConfig. Error code 127` and
   `rc=0xC0000409`. **Investing the import order, 0 of 10.** The mechanism, probe and non-deducted: in `.venv-ai` there are **two `cudnn64_9.dll` different** —of the `ctranslate2` (266 288 B) and that of `torch\lib` (438 840 B, the only one bringing the eight sub-modules)—, **both of them are loaded at once** and what you decide is **which one loaded first**, because Windows solves the request without route by base name (§2.2, where he also tells me that
   first hypothesis was false and the probe was broken two attempts).
2. **MEASURED — and this CLOSE the slope that `ocr-produccion-sidecar.md` §9 declared as “what is really missing to close the milestone 6»: the sum is not accurate, but you are wrong on the good side.** With the full factorial in **one single tan** (6 alternate phases, n=9 each), audio + OCR + NVENC measured separately add up **3 784 MiB** and measured at the same time, in two processes, they give
   **3 739**: **−45 MiB, the 1,2 %**, with the replicated sign in a second batch (−9). **Adding measured figures separately is CONSERVER**, that is what needs a budget. **But the margin is from the PERFIL, not the system:** with `large-v3` the same sum overestimates the **7,2 %** (§3.1, §6 V7).
3. **MEASURED — robust architecture costs +106 MiB (×1,029).** The two models in a process (with good order) spend **3 633 MiB**; in two processes, **3 739**. Less than 3 % in exchange for removing from the middle a determinist failure that does not release exception (§3.2).
4. **The new criterion is in §4, and its difference with the rewriting proposed by G5 is not the number: it is that it names the TOPHOLOGY of PROCESSES.** The proposal §6.3 from that report presupposed that the two models could live together, which is just what is false here in a process. They retain their three conditions and add two.
5. **MEASURED — the COMPLIANT reference profile, and now it is known from end to end and not adding reports:** *(desk + `distil-large-v3` + RapidOCR PP-OCRv6 small + NVENC 4K, documents up to 8,882 Mpx)*. Self-made cyst **3 739 MiB**; with the documented desktop base in its worst case (3 448) gives **7 187 MiB = 7,02 GB ≤ 8,7** (§3.4). And the RapidOCR cap is
   **reproduces with 7 MiB difference** on the 1 526 published, another day and with another harness, about the same `sha256` pixels (§3.3).
6. **Delivered `filex/sidecar.py`** (stdlib, zero new units): registration with **TTL** and **LRU by VRAM**, admission by the straight `min(ordenada + pendiente × Mpx, tope)` assessed **before each page**, recycled for death and relaunch of the worker, batch in **descending order** and a process of work `(motor, dispositivo)`. **52 new test**, 51 without touching the card (§5).
7. **MEASURED — `stderr` in `PIPE` that no one reads hangs the worker, and with positive control:** without draining, the start **it doesn't end** (12,01 to the top; draining, **0,06 s**. It's a faulty way that only comes with long life processes, and that's why no previous report had seen it (§8.2).
8. **Half-inherited number, and on the bad side:** the RapidOCR straight §5.1 **underestimation 339 MiB** in the middle section (pide 1 117 to 4,352 Mpx where his own report measured 1 456). The margin of 500 MiB's got it covered by 161. It does not invalidate anything published; it does not require that the margin be lowered (§8.3).
9. **N23 done:** `bench/scripts/ocr_motor.py` it's already in **the two voices of noise with a tope of their own** and the resolution of the clock declared (§7).
10. **MEASURED and against what I expected — the lot's COMMAND is a variable of the ENGINE, just like the `k`.** About EasyOCR the descendant wins 5 350 MiB (measured by G5); about RapidOCR, which has its own tope, **loses 77**, with the sign preserved **5 of 5** repetitions and above noise. Do not refute the pitfall 67: the nuance, and now the order is fixed by **minimum repentance with published repentance** (§6, V2).
11. **MEASURED — Audio DURATION moves the VRAM, and that forces a sixth component in the profile.** `large-v3` requests **3 479 MiB** with 11 audio and
    **4 533** with 308: **+1 054, ×1,30**, with a tour of **2 MiB** between repetitions 68 in the audio model: **a budget without the duration inside has the same defect as one of OCR without the megapixels**, and no version of the criterion—not the old nor the proposed rewriting—named it (§4.2 clause C, §6 V7).
12. **A measurement process failure, declared:** edited `filex/sidecar.py` with a batch running and **I left the batch in two populations**. A cumshot died with `AttributeError` —that was the luck—and four previous ones measured another version of the code. The entire batch was pulled and repeated (§8.1).

**PENDING, AND THEY SAY AT THE beginning:** all VRAM stuff comes out of **a** base document re-scalated, **a** card and **a** version of each engine; the audio model has been measured with `distil-large-v3` and `large-v3` but **no** with Docling, the milestone explicitly appoints; and the precision clause is verified on the three documents that already fulfilled it — `d3` and `escaneado_d4` **they're still out of the way
close and do not promise**.

---

## 1. How it was measured

### 1.1 GPU lock, taken **from Python**

`CLAUDE.md` §1 leaves it written **0 of 15 test harnesses `.py` take the lock** and that's still ENDENT `filex/gpu.py` —to implement the protocol `bench/lib/harness.sh`, `O_CREAT|O_EXCL` on
`%TEMP%/filex-gpu.lock`— and therefore **excludes also the 51 files for
`bench/` that use the shell harness**. Unused `filex/cerrojo.py`: its exclusion against the shell is asymmetrical and from the side of the `.py` seems to work (pitfall) 77).

It's taken **once for a batch**, not one for cum: take it and let go 60 times it leaves 59 windows that another one's going to eat, and the **guard** (`GPU_GUARD`, abortion below 6 000 Free MiB) is assessed **before each cumshot**, because the lock only excludes the one who takes it:
`bench/salidas-hito6/run_h6.py`.

### 1.2 The two witnesses, with their own respect

Every cumshot measures **drift** (monohile loop, before and after) and **level** (launch `ffprobe -version`), with **cap 20 s in the witness himself** —returning the cap and marking `SUCIA`—. The verdict goes inside `.json` each run with the four numbers, not just the tag: with the active remote desktop session **everything comes out** structural form and label
alone doesn't report. `bench/salidas-hito6/testigos.py`, and the same logic in
`bench/scripts/ocr_motor.py` (§7).

### 1.3 The instrument, before measuring with it

- **The watch:** `time.perf_counter`, resolution **1e-07 s** read with
  `get_clock_info` and saved in each `.json` (pitfall 62).
- **The VRAM:** `nvidia-smi --query-gpu=memory.used`, **total, never by PID** (pitfall 31), sampling by a thread to **250 ms** during the whole cumshot — the beak occurs **during** the inference and a reading at the end does not see it. The noise of this instrument is measured by G5 in **±43 MiB**, and no difference below that is interpreted here.
- **The base:** all VRAM figures are `delta` on the basis of **own process**. The desk base of these tandas was of **1 626–1 656 MiB**, not the 3 292–3 448 documented; therefore the cost itself is comparable between phases and **absolute margin is calculated separately**, with the base documented in its worst case.

### 1.4 The two variables that the corpus hides, fixed and declared

- **Device** (pitfall 11): `cuda` in all the cells of this report, and goes in the name of each run and in each result of the sidecar.
- **Entrance route** (pitfall 30): **`ruta`** in all, and also in each result. A sidecar that decodes once and distributes the array would have to deliver BGR of three channels and **can't give as a fact that it's equivalent to passing the route**; that way has not been measured here and remains in §9.

### 1.5 The pixels, checked against those he measured before

`bench/salidas-hito6/preparar_h6.py` rasteriza with **Ghostscript** (ImageMagick delegates in it, pitfall 8) same grid that he used G5 and **compares `sha256` with those who published the report**: **5 of 5 they match**. The VRAM part of this report runs on exactly the same pixels as yours, and that's not supposed to: it's checked `pHYs` because the engines of this report
are immune to him (trampas 29) and omission is deliberate.

### 1.6 The CER metric, declared

`bench/scripts/ocr_eval.py`, **imported and not reimbursed**, with the canonical metric **`acentos`**. Each cell carries the key `metrica` (pitfall 55). The reference to the three documents of the precision clause has **79 characters**, so he quantifies **1,27 points by character** (pitfall 9) — equals a criterion *distance of edition 0*, that is an integer, but it would matter for any gradient.

---

## 2. «Two resident models” dies in 10 of 10, and the import order decides

### 2.1 The failure — MEASURED, Determinist

The first one was five phases (A), one of which was the criterion:
**the two models in the same process**, `faster-whisper` first and then RapidOCR, which is the natural order (the sidecar loads the audio and then asks for an OCR).

| phase | cumshot | `rc` | what happened |
|---|---:|---|---|
| `base` | 10 | 0 | control: vacuum process |
| `solo_audio` | 10 | 0 | `distil-large-v3`, load + transcript |
| `solo_ocr` | 10 | 0 | RapidOCR PP-OCRv6 small + R6, folio of 8,88 Mpx |
| `solo_nvenc` | 10 | 0 | `hevc_nvenc`, 20 s of 4K |
| **`coresidente`** | **10** | **`0xC0000409`** | **dies before loading the OCR** |

**10 of 10**, with the same output code and the same message:

```
Could not load symbol cudnnGetLibConfig. Error code 127
```

`0xC0000409` is `STATUS_STACK_BUFFER_OVERRUN`, that in practice is
`__fastfail` with which the CRT deals without exception; and `127` is
`ERROR_PROC_NOT_FOUND`. **There's no exception to Python to capture**: the process disappears 25 in its most dangerous form — a process than **he didn't get to tear it off** compared with one that measured zero—and all that separates them is to have recorded the `rc` of each cell, which is what the harness does.

### 2.2 The mechanism, probed in execution

The comfortable explanation —*«they were sneezing for VRAM»*— it's false: the process dies
**before** to reserve anything, and the phase `solo_ocr` alone consumes 1 529 MiB on a card with more than 8 000 smiling the venv instead of deducting it:

| file | bytes | `sha256` (12) |
|---|---:|---|
| `ctranslate2\cudnn64_9.dll` | 266 288 | `9edbcdff73b0` |
| `torch\lib\cudnn64_9.dll` | 438 840 | `c07cc47f2fa4` |

**There are two `cudnn64_9.dll` different in the same virtual environment**, and neither of them is any file: cuDNN 9 is **line**, `cudnn64_9.dll` it's a loading dispatcher `cudnn_graph64_9.dll`, `cudnn_ops64_9.dll`,
`cudnn_engines_*.dll`… **`torch\lib` brings the eight modules; `ctranslate2` bring only the dispatcher.** *(And neither of them exported `cudnnGetLibConfig` by itself: the symbol lives in the sub-modules, which is just what to `ctranslate2` I'm missing.)*

**And here my first hypothesis turned out false, measured against my own probe.** I wrote that *«the second one doesn't get loaded»*. Sounding the living modules of the process (`EnumProcessModules`) in the two orders:

| moment | total modules | `cudnn*.dll` loaded |
|---|---:|---|
| vacuum process | 32 | none |
| **good order**, after building RapidOCR | 139 | the **8 of `torch\lib`** |
| **good order**, after building Whisper | 230 | the 8 **+ of the `ctranslate2`** |
| **bad order**, after building Whisper | 203 | of the `ctranslate2` **+ the 8 of `torch\lib`** |

**Both of them live in memory in the two orders.** What changes is not what is loaded, but what is the **which one loaded first**: Windows resolves a request
`cudnn64_9.dll` **without route** returning the one that is already loaded with that base name. In the bad order, the first is the one `ctranslate2`, and the client that arrives after —`onnxruntime`— receives a unsub-modulous dispatcher and his
`GetProcAddress` of `cudnnGetLibConfig` returns `ERROR_PROC_NOT_FOUND`.

> **And this is not "a known incompatibility" that can be read in the documentation of anyone: it is a property of THIS venv.** Another environment with a single cuDNN would not have it. That’s why the milestone criterion cannot say *«two resident models»* without saying **in how many processes**.

**And the probe was broken two attempts, with the perfect failure:** without declaring
`argtypes`, `EnumProcessModules` received truncated pointers 32 bits, failed, and the probe returned **an empty list on both orders** — read as
*«there's no cuDNN loaded»* and it's a conclusion. **He uncovered positive control**: count the modules as well **totals**, who came out 0. This is pitfall 66 again —*«if a probe returns the same value for two configurations you know are different, the probe is broken»*—, and the check cost a line.

### 2.3 The two outputs, and why the criterion chooses the second

| via | start? | cost | fragility |
|---|---|---:|---|
| `coresidente` — audio and then OCR, 1 process | **no**, 0 of 10 | — | — |
| `coresidente_inv` — OCR and then audio, 1 process | **yes**, 10 of 10 | minor | **depends on the order of a `import`** |
| `dos_procesos` — the OCR in a worker | **yes**, 10 of 10 | +98 MiB | none of this kind |

The middle track works and it is **cheaper** (§3.2), and yet the criterion chooses the third: *a discipline that must be remembered at each point of invocation is not a defense*, and “Remember to import RapidOCR before faster-whisper” is exactly that `import` moved by any refactor — or a new library that brings a third cuDNN — tore the entire sidecar **without one exception to capture**.

---

## 3. Is the budget additive? — the slope that closed the milestone

`ocr-produccion-sidecar.md` §9 he left it written with all the letters:

> *«Not one measure with two models at a time §6.1 SUMA different reporting figures, and the sum is a hypothesis: the assignors could share or sneeze. **PENDING, and that's what's really missing to close the milestone 6**.»*

### 3.1 The factorial, integer and in A single batch — MEASURED

The six alternate phases, 10 cumshots each, **a process by cumshot**, the first of each discarded phase (trapping 7). Measuring the parts in one batch and everything in another would be exactly what the pitfall 59 prohibition.

| phase | n | base med. | **own med.** | min | max | route |
|---|---:|---:|---:|---:|---:|---:|
| `base` (control) | 9 | 1 582 | **0** | 0 | 41 | 41 |
| `solo_nvenc` | 9 | 1 583 | **500** | 418 | 502 | 84 |
| `solo_ocr` @8,882 Mpx | 9 | 1 582 | **1 533** | 1 528 | 1 570 | 42 |
| `solo_audio` `distil-large-v3` | 9 | 1 583 | **1 751** | 1 718 | 1 761 | 43 |
| **of the three parties** | | | **3 784** | | | |
| `coresidente_inv` (1 process) | 9 | 1 582 | **3 633** | 3 610 | 3 679 | 69 |
| `dos_procesos` (the sidecar) | 9 | 1 596 | **3 739** | 3 706 | 3 862 | 156 |

**The answer:**

| topology | measured | amount | difference | ratio | it's over the noise (±43)? |
|---|---:|---:|---:|---:|---|
| two processes | 3 739 | 3 784 | **−45** | ×0,988 | **by 2 MiB** |
| a process | 3 633 | 3 784 | **−151** | ×0,960 | yes |

And the replica that demands the pitfall 36 —*«if you can only measure by difference, repeat the batch and see if the sign is preserved»*—, in another independent batch:
**−9** and **−107**, same sign the two.

> **MEASURED — the sum is NOT accurate, but it is wrong on the right side.** In the architecture of two processes, add the parts **overestimation between 0,2 % and the 1,2 %**; in a process, between 2,9 % and the 4,0 %. **A budget that sums up measured figures separately is therefore CONSERVER**, what was a hypothesis is already a number.

**And the number is not a constant: it is from the PERFIL** (§6, V7). With `large-v3` instead of `distil`, the same sum overestimates the **7,2 %**. The **sign** it is preserved in the three measured profiles — the sum always goes above — so it continues to be worth as **upper**; what is not worth publishing « 1 %» as if it was a system property, it's the pitfall warning 78 in another axis:
**the component varies before you believe the constant.**

### 3.2 The price of robust architecture

| | batch F | batch E |
|---|---:|---:|
| a process (`coresidente_inv`) | 3 633 | 3 642 |
| two processes | 3 739 | 3 740 |
| **price** | **+106 (×1,029)** | **+98 (×1,027)** |

**Less than 3 %**, and in return it is removed from the middle a determinist failure that does not release exception (§2). The cost in time is also measured: the two-process phase takes **13,95 s** median versus **11,54** — and of that difference, most of it is the start of the worker, that in a long-lived steelcar is paid **once**, not per page.

### 3.3 Against published figures, component to component

| component | published (§6.1 of G5) | **measured here** | difference |
|---|---:|---:|---:|
| `distil-large-v3` | 1 847 | **1 751** | −96 |
| RapidOCR PP-OCRv6 small @8,882 Mpx | 1 526 | **1 533** | **+7** |
| NVENC 4K | 743 | **500** | −243 |
| **amount** | **4 116** | **3 784** | −332 |
| the three at a time, two processes | — | **3 739** | |

**The RapidOCR cap is reproduced with 7 MiB difference on 1 526**, in another batch, another day and with another harness: it is the strongest confirmation of this report, and it is worth because the pixels are **the same `sha256`** (§1.5).

**Mandatory balance in the NVENC line (pitfall 79):** my measure comes out of
`ffmpeg -t 20 -i fuente_4k.mp4 -map 0 -c:v hevc_nvenc -b:v 8M -c:a copy -f null NUL`, and the 743 published comes out of another harness with another order. **They are not the same measure and do not fall as if they were**; they stand next to the two orders in sight, and the budget uses mine because it corresponds to the profile that is declared.

### 3.4 The absolute budget

The figures above are `delta` based on the process itself, and the desktop base of these tandas was low (1 582-1 596 MiB). The budget is calculated on the basis **documented in its worst case**, that is what a budget requires:

```
  3 448  escritorio (peor caso documentado, CLAUDE.md §2)
+ 3 739  distil-large-v3 + RapidOCR/PP-OCRv6 small + NVENC 4K, MEDIDOS A LA VEZ
         con documentos de hasta 8,882 Mpx
-------
  7 187  MiB = 7,02 GB   ≤  8 909 MiB (los «~8,7 GB» del criterio)   CUMPLE
```

And with the conservative sum of the published figures would have given **7 564**, that also fulfills: **the verdict doesn't change, but now it's measured and not supposed.**

---

## 4. The new criterion of the milestone 6

### 4.1 What happens to the rewriting that I was given

`ocr-produccion-sidecar.md` §6.3 proposes three conditions, and **all three are good**: the motor roof with its straight, the declared entire profile with the largest document admitted, and the recycled obligatory with its cost. What is missing is what is missing §2 out of the way:

- **condition 2 presupposes that the two models can live together**, and in a process **they can't** with natural cargo order;
- **and its sum remained a hypothesis**, declared as such in his own §9.

I mean, the rewriting is not refuted, **complete**. Two conditions — one of topology and one of verification — are added to it and the number that made it verifiable is placed inside it.

### 4.2 The criterion, drafted

> ## Acceptance of the milestone 6 — IA steel
>
> The sidecar is a persistent Python process with a record of resident models **TTL** and **LRU by VRAM**.
>
> **A · Process Topology.** Every OCR engine lives in its **self-working process**; no process loads at once an audio model and an OCR engine. *(MEASURED: in the same process and with the natural order of load, dies in 10 of 10 with `rc=0xC0000409` and without exception captureable — §2. The price of separation is **+106 MiB, ×1,029** — §3.2.)*
>
> **B · Admission, with the size of the entrance inside.** Before **each page** evaluation `coste = min(ordenada + pendiente × Mpx, tope)` the engine, more
> **500 MiB margin**, against the **Total free VRAM**. If it doesn't fit: **recycle** (kill and re-launch the worker); if after re-recycling it remains unfit:
> **reject**, with the motive and the figures in. Maximum sizes admitted with the 6 000 Free MiB that demands `GPU_GUARD`:
>
> | engine | Mpx admissible | enters a A4 to 300 dpi (8,70 Mpx)? |
> |---|---|---|
> | RapidOCR ONNX PP-OCRv6 small | **without limit** (tope of its own 1 526 MiB) | **yes** |
> | PaddleOCR | 7,37 | **no** |
> | EasyOCR | 4,50 | **no** |
>
> **A straight-less VRAM motor measured does not enter the sidecar**, and one without a hint of his own enters **with** its recycling policy or does not enter.
>
> **C · Profile budget, declared whole and measured at the same time.** The profile is declared with its **six** components —written, audio model, OCR engine, NVENC, **the largest document admitted** and **the maximum duration of audio admitted**— and their total **measures with all living components**, not adding reports.
>
> *(The sixth component is out of a measure of this report and was not in any previous version of the criterion: **the duration of the audio moves the VRAM**.
> `large-v3` requests **3 479 MiB** with 11 audio and **4 533** with 308 —
> **+1 054, ×1,30**, with a tour of 2 MiB between repetitions—. An audio budget without the duration inside has the same defect as one of OCR without the megapixels: it is the pitfall 68 in the other model.)*
>
> | profile | total | verdict |
> |---|---:|---|
> | desk + `distil-large-v3` + RapidOCR/v6 small + NVENC 4K, ≤ 8,882 Mpx, audio 11 s | **7 187 MiB (7,02 GB)** | **meets the requirement** |
> | the same with `large-v3` and audio 11 s | 8 917 MiB (8,71 GB) | **he doesn't fulfill, for 8 MiB** |
> | the same with `large-v3` and audio 308 s | 9 531 MiB (9,31 GB) | **he's not** |
>
> **D · Inactivity download, demonstrated on the card.** The TTL does not empty a dictionary: **returns the VRAM**, and checks by reading the card before and after. *(MEASURED: retained 1 493 MiB, returned 1 552 — §6, V1.)*
>
> **E · Recycled with its published cost.** Kill and relaunch, because waiting does not return a single MiB. *(Point-to-point approach, with the worker's protocol inside: **5,84 s** for RapidOCR — §6, V4.)*
>
> **F · Precision, with its declared metric.** Editing distance **0** in
> `patologico_escaneado`, `escaneado_d1` and `escaneado_d2`, **to their native ppps** (200 / 150 / 100), with production configuration, fixed device and input pathway `ruta`. Metric **`acentos`** (`bench/scripts/ocr_eval.py`).
> **`escaneado_d3` and `escaneado_d4` are out of the way**: no low engine 18,60 % in `d4`, and that margin remains open — the milestone does not close it and does not promise.

### 4.3 The four things that this criterion does and the previous one

1. **Name the maximum input size** (pitfall 68). *«The beak doesn't exceed ~8,7 GB»* it fulfills or does not the same implementation according to which PDF enters; with
   `mpx_max` inside, it's an affirmation that can be checked.
2. **Names the topology of processes.** *«Two resident models»* it doesn't say in how many processes, and here's the difference between working and dying.
3. **Separate to measure of sumar.** Clause C requires that the total be measured with all living. Sumar continues to be used as a cot — and is conservative, §3.1— but no longer as verification.
4. **Says he doesn't cover.** `d3` and `d4` in writing, in the same criterion.
   A criterion that promises what no one has achieved can never be closed.

---

## 5. The sidecar — `filex/sidecar.py`

**Pure Stdlib, zero new dependencies.** `filex` does not have any units by written decision `pyproject.toml`, so here you don't care `torch` nor
`rapidocr`: **engines live in working processes**, one by one
`(motor, dispositivo)`, each under the interpreter of his own venv. It is the same architecture as the pathway `dos_procesos` of §2.3, and measure it §3.

### 5.1 The pieces

| piece | what it does | where the number comes from |
|---|---|---|
| `Motor` | `coste_previsto(mpx) = min(ordenada + pendiente × Mpx, tope)` | `ocr-produccion-sidecar.md` §5.1 |
| `Motor.mpx_admisibles` | **maximum input size** with N MiB free | same as above |
| `Perfil` | the budget of a configuration **whole**, with `mpx_max` inside | §4, clause C |
| `decidir` | `admitir` / `reciclar` / `rechazar`, with the numbers on the verdict | §5.1 of that report |
| `orden_descendente` | the lot, the elder first | refutation §3.4 of that report |
| `megapixeles` | PNG/JPEG geometry **reading the header, in process** | design rule |
| `Trabajador` | process with the model inside; recycle **killing and praying** | §4.1 of that report |
| `Registro` | residents **TTL** and **LRU by VRAM** | milestone approach |

### 5.2 Six decisions that are not obvious, and why

1. **Admission is evaluated before each page, not every N pages.** A page counter doesn't predict anything: 20 pages 1,25 Mpx move 39-42 MiB and **a** of 4,35 move 3 209. A page rejected **doesn't even cause the burden of the model** (test
   `test_rechaza_la_pagina_que_no_cabe_y_no_arranca_nada`).
2. **`reciclar` and `rechazar` are distinguished by what the RETIENE process.**
   `Registro.admitir` calculates the retention `coste_previsto(mpx_max_visto)` the living worker, who is the only thing to recycle can recover. If it doesn’t fit, it is rejected on the ground: *«recirculating twice in a row does not help»*.
3. **`vram_libre()` can return `None`, and `None` it's not zero.** Without reading the card **supports**: confused “there is no GPU” with “the GPU is full” converts a machine without a card into a blocked machine `cpu` it is not budgeted either, and the device goes **in the registration key**, because CPU and GPU do not give the same output (pitfall 11).
4. **A motor without a straight measurement does not enter.** `admitir` starts `KeyError` for the written reason. *«A global constant makes every new engine inherit in silence the ppps that convinced another»* — here would be the VRAM.
5. **`stdin` as a channel is an exception DECLARADA a `stdin=DEVNULL`.** The rule protects against a third-party engine waiting for entry; the worker **is this same file**. Everything else is fulfilled: no shell, argv in array,
   `stderr` captured and captured **never returned raw**, and tope on each request.
6. **Every worker lives in a disposable directory of his own** (R18), censed when ripping and closing, and erased whole: **0 leftovers** in the 10 cumshots `dos_procesos` and verification.

### 5.3 What the tests check without touching the card

`pruebas/test_hito6.py`, **52 tests**, of the **51 they don't use GPUs** and **5 they don't carry any models either, but they do launch real processes** (with a lie engine). That a resource rule can only be exercised with the card in front is not to have test: **no one will fill 12 VRAM's GB really to check that the rejection works**, so the VRAM and the clock are injectable.

Three that deserve mention:

- `test_arranca_pese_a_4000_lineas_de_stderr` — the mode of failure §8.2, with its positive control measured apart.
- `test_una_linea_ajena_al_protocolo_no_mata_al_trabajador` — PaddleOCR prints on your own `stdout`; a line of his would close the worker with “did without answering”, which is a **false diagnosis**.
- `test_la_recta_de_rapidocr_subestima_en_el_tramo_de_en_medio` — §8.3. A test that documents an inherited residue, so that it does not discover production.

And the way they go **on the AST** (pitfall 42), with the proof that the source compiles before comparing anything (pitfall 60): without shell, without new dependencies to the module level, no waiting for subprocess without cap, and the `stderr` engine returned as **type** and not as a text.

---

## 6. Verification, clause by clause

`bench/salidas-hito6/verificar_criterio.py`, with the lock taken and the real sidecar `json/verificacion.json`; noise of the batch: `limpia`.

### V1 · Clause D — TTL returns the VRAM — **MEASURED**

| moment | Used VRAM (MiB) |
|---|---:|
| before loading anything | 1 709 |
| with the living worker, after a folio of 8,882 Mpx | 3 202 |
| 4 s later (TTL of 3 (s) and with the process already dead | **1 650** |

**Retained 1 493 MiB; returned 1 552.** *(Returns 59 more than it retained because the base of the card moved between the two readings: it is inside the ±43 the instrument plus the derivation of the desk **there's nothing left**.)* And the contrast that makes sense to the clause: **waiting without killing the process does not return a single MiB** — that's what he measured G5 with five readings
identical separated by 80 s.

### V2 · The clause that was NOT as expected — the lot order

With=1, the order **ascent** it went cheaper than the descendant, which is the opposite of what G5 she ran into EasyOCR=1 that's not a measure, so he repeated himself with **5 repetitions and the two alternate orders within each**, new process by cell (`orden_lote.py`):

| command | n | median | min | max | route |
|---|---:|---:|---:|---:|---:|
| descendant | 5 | **1 532** | 1 528 | 1 578 | 50 |
| ascent | 5 | **1 455** | 1 448 | 1 498 | 50 |

**Difference −77 MiB, sign preserved in 5 of 5 repetitions, and overcoming the noise ±43.** That is:

> **MEASURED — the batch's COMMAND is a variable of the ENGINE, just like the `k`.** About EasyOCR, which has no cap, the offspring wins **5 350 MiB**; about RapidOCR, which cuts to 2 000 px and yes he has, the descendant **loses 77**.
> The two numbers are measured and **they are not contradicted**: describe different engines **a** order **minimum repentance** —descending—and
> **repentance is published**, which is 77 MiB (the 5 % of the cost of RapidOCR) against a profit 5 350 in the engine where it matters.

This kills the pitfall 67 without refuting: its statement —*«the good order is descending»*— remains the right choice, but **it's not free on all engines**, and whoever reads the pitfall has to know before applying it to a top-notch engine.

### V3 · Clause B — the rejection occurs BEFORE loading the model — **MEASURED**

With the VRAM injected to 900 MiB — you don't need to fill up 12 Real GiB, and **cannot** without stealing the card from another—and asking EasyOCR about 8,882 Mpx:

```
veredicto  : rechazar
motivo     : 10234 + 500 > 900 MiB aun reciclando: esta pagina no cabe en esta maquina
residentes : 0
VRAM movida: 0 MiB
```

**Zero residents and zero MiB moved**: the decision is made with arithmetic, not discovering the jam. And the motive is **the four numbers inside**, which is what separates a hearing verdict from a `False`.

### V4 · Regulation E — recycling, with PID and VRAM on both sides — **MEASURED**

| | |
|---|---|
| VRAM with the model inside | 3 164 MiB |
| VRAM after recycle | **1 820 MiB** |
| cost | **5,842 s** |
| PID before → after | 29 156 → **33 240** (different) |
| `mpx_max_visto` after recycle | **0,0** (the record is forgotten, which is the point) |

**The mechanism is checked, not only the effect** (pitfall 40): the PID changes. A “recycled” that reuses the process would return VRAM by chance or by nothing, and the behavior test would happen the same.

**Comparability:** the **4,08 s** public G5 for RapidOCR are
`import` + engine construction measured within the process; my **5,84 s** are
*close the process + launch it + start protocol + wait the «ready»*, I mean recycling **as the sidecar does**. It's two different orders and **no rest** (pitfall 79). The operational conclusion does not change:
recycling is expensive and therefore politics cannot be “every N pages».

### V5 · Regulation C — the budget declared

The `Perfil` the module reproduces the arithmetic §6.1 of G5 to MiB (7 564 with their published figures), and §3.4 measured from point to end: **7 187 MiB**. The two of them are in compliance; the second is a measure.

### V7 · Clause C — the three profiles, measured from point to end — **MEASURED**

`large-v3` with audio 11 s (batch G, n=9) and with the **308 s** (batch H, n=3 — less repetitions because each run transcribes five minutes of audio and costs 134 the route between them was **100 MiB**, and of **2 MiB** in the audio phase only).

| profile (all `cuda`, via `ruta`, ≤ 8,882 Mpx) | cost of the | + desk 3 448 | verdict (shot) 8 909 MiB) |
|---|---:|---:|---|
| **A** · `distil-large-v3`, audio 11 s | **3 739** | **7 187** (7,02 GB) | **meets the requirement** |
| **B** · `large-v3`, audio 11 s | **5 469** | **8 917** (8,71 GB) | **It does not fulfill — 8 MiB** |
| **C** · `large-v3`, audio 308 s | **6 083** | **9 531** (9,31 GB) | **It's not true** |

> **Row B is the best demonstration why the criterion needed the size of the entrance inside.** The same profile, the same code, the same models: **unfulfilled by 8 MiB with an audio 11 seconds and for 622 with a five-minute.** Without declaring the duration, «`large-v3` + OCR + NVENC does not fulfill» is an affirmation that a few days would go out and others would not.

And addivity, for this profile (batch H, the four phases in the same batch):

| | MiB |
|---|---:|
| `solo_nvenc` | 459 |
| `solo_ocr` @8,882 Mpx | 1 520 |
| `solo_audio` `large-v3` 308 s | 4 575 |
| **amount** | **6 554** |
| **`dos_procesos`, the three at once** | **6 083** |
| difference | **−471 (−7,2 %)** |

**MEASURED — and maize §3.1: overestimation of the sum is NOT a constant, it is from the profile.** With `distil` it's from the **1,2 %** and with `large-v3` of the **7,2 %**. The sign is preserved in the three measured profiles — the sum **always** overestimate—so it continues to be used as a top-down; what is not worth publishing “the 1 %» like it's a system property.

### V6 · Clause F — Precision, Against THIS Implementation — **MEASURED**

`precision_h6.py`, with the real sidecar, device **`cuda`**, via **`ruta`**, engine **RapidOCR ONNX PP-OCRv6 small + R6**, metric **`acentos`** (`bench/scripts/ocr_eval.py`, imported):

| document | native dpi | Mpx | chars | **distance of edition** | CER (`acentos`) | exact sentences | ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| `patologico_escaneado` | 200 | 2,319 | 81 | **0** | 0,0 % | 3 / 3 | 883,1 |
| `escaneado_d1` | 150 | 1,261 | 81 | **0** | 0,0 % | 3 / 3 | 310,8 |
| `escaneado_d2` | 100 | 0,550 | 81 | **0** | 0,0 % | 3 / 3 | 595,0 |

**3 of 3 with distance 0.** It is not an inherited figure: it comes from asking the three pages to the sidecar that is delivered 79 characters **he's not wearing a diacritic**, so the accented and blind metrics give the same here (0,0 and 0,0) — declares that no one reads this 0 as evidence of accented Spanish, which is what measures `escaneado_d4` and **it's still not closed**.

---

## 7. N23 — the two witnesses in `bench/scripts/ocr_motor.py`

**The slope was declared by the author himself** (`ocr-produccion-sidecar.md` §10):
*«`ocr_motor.py` he doesn't take them and declares»*. Without them their milliseconds are worth as relative figure within a batch and nothing else—and not even that, because a batch that coincided with a download made a mistake of **7,4×** and no one saw it.

Post:

- **`testigo_deriva()`** — loop monohilo, before and after. See the drift
  **inside** of the batch.
- **`testigo_nivel()`** — `ffprobe -version`. Go **level** the machine loading, which is to what the monohile is blind: with 12 cores fit in a free core and labeled `limpia` a batch that came out ×6,8.
- **Top of the 20 s in the witness himself**, returning the cap and marking `SUCIA`:
  in the case P3, `ffprobe -version` she's exhausted a timeout 60 s and **invalidated la metricos que came to guard**.
- **`veredicto_ruido()`** returns `limpia`/`SUCIA` **with the four numbers inside**, and it goes in `fin["ruido"]` and at the root of the summary `.json`. The label alone is not worth: with the active remote session everything comes out `SUCIA` by construction.
- And step by step, **the resolution of the watch** (`get_clock_info("perf_counter")`, 1e-07 (s) is written in `meta` (pitfall 62).

Functions go **auto-contenidas** in the file, not imported: `bench/`
`scripts/` is a code shared and cannot depend on the directory of outputs of an agent. The same logic lives in `bench/salidas-hito6/testigos.py` and **duplication is declared on both sites**.

**What N23 It doesn't fix, and we have to say it:** witnesses measure the noise of the tandas **future**. The figures already published by reports that used this harness
**they don't win a retroactive verdict**; they're still relative inside their batch.

---

## 8. What failed, and what I refuted

### 8.1 I broke a batch editing the code that I was measuring

With the factorial batch running, I edited `filex/sidecar.py` to add the drain `stderr` (§8.2). Consequence:

- cumshot 04 of `dos_procesos` died with
  `AttributeError: 'Trabajador' object has no attribute '_drenar_stderr'` —the module was half-released—and left with `rc=1`;
- **and the four previous runners of that phase had measured OTRA version of the code**, without anything saying.

The visible was the luck. What had to be thrown was the whole batch, and it got thrown:
the figures published in §3 they're from a repeat batch **after** the broken version is kept in
`bench/salidas-hito6/json/E_*.json` with this note, because erasing it would be worse.

### 8.2 The `stderr` in `PIPE` that no one reads hangs the worker — with positive control

A `subprocess.run(..., capture_output=True)` he doesn't suffer this: he reads at the end
**long life process** with `stderr=PIPE` and nobody reading stands as soon as the pipe is filled, and the Windows pipe is **64 KiB**. RapidOCR issues a line of `INFO` by weight file; PaddleOCR prints more.

Measured with a lie worker who writes 4 000 lines `stderr` before saying “ready”, with the startup down to 12 on purpose:

| variant | time to result | result |
|---|---:|---|
| **with** the thread that drains | **0,06 s** | start |
| **without** the thread that drains | **12,01 s** | he's exhausted and he dies |

Positive control is what makes the test mean something: without it,
`test_arranca_pese_a_4000_lineas_de_stderr` would be a test that happens always (pitfall) 38). The ring of 50 lines that are preserved **for the human being who debues** and it comes out by a separate method (`Trabajador.diagnostico()`): *never return `stderr` raw* still worth it on the normal road.

### 8.3 The RapidOCR Straight underestimates 339 MiB on the mid-stage

`ocr-produccion-sidecar.md` §5.1 public for RapidOCR
`ordenada 643, 109 MiB/Mpx, tope 1 526`, with **r2=0,7581**, and explains the bad r2 saying *«it's not noise: it's saturation»*. That's true at the end and
**deceptive in the middle**:

| Mpx | model `min(643 + 109·Mpx, 1526)` | measure §3.3 of that report | residue |
|---:|---:|---:|---:|
| 0,550 | 703 | 556 | +147 (overestimate) |
| 1,248 | 779 | 688 | +91 |
| 2,221 | 885 | 944 | **−59** |
| 4,352 | **1 117** | **1 456** | **−339** |
| 8,882 | 1 526 | 1 456 | +70 |

**A model that underestimates is not a top-tight**, and a budget built on it is short right where there is no notice. Here it does not break anything because
**margin 500 MiB's got it covered by 161**, but that makes the margin a piece that supports the model and not a luxury: **get him down 300 MiB would leave the cell 4,352 Mpx in uncovered**. It is written, and with a test that fixes it.

*(Does not invalidate any published number: G5 declared the straight as a loose blanket and did not use it to budget anything. What is corrected is the reading of its r2.)*

### 8.4 What I couldn't refute

- **The descending order of a lot.** Checked in §6 and it comes out as expected: about the production engine, which has its own top, **there's no difference** between ascendant and descendant. It is a zero result **with its mechanism** —the cut to 2 000 px makes the large folios the same array—and therefore says nothing against the EasyOCR measure, which did. A null, unmodified result falls as soon as the engine changes
  (pitfall 56).
- **The Precision clause.** Editing distance 0 in the three documents that already fulfilled it (§6). I haven't moved `d3` nor `escaneado_d4`, and I don't promise.

---

## 9. What this report does not cover

- **Docling hasn't been measured, and the milestone calls him.** The statement calls for *«Docling with RapidOCR in `backend="torch"`»* and here's only **RapidOCR ONNX loose**.
  The backend `torch` has another assignor and **you can't suppose he inherits the cap 1 526 MiB**. It's the same slope that you left G5, and remains open.
- **Half the audio of the milestone is halfway.** The criterion appoints
  *«faster-whisper (`distil` ≤30 s, `large-v3` above)»*; here the two models have been measured and **the threshold 30 s has not been implemented in the sidecar**:
  `filex/sidecar.py` manages OCR engines, and the record of audio models would use the same parts but **is not written or measured**.
- **A single base document for the VRAM.** All the size part comes out of
  `escaneado_d4` if the cost depends on the **contents** (number of detected boxes) and not just the size of the array, here would not be seen.
- **The entrance path `ndarray` not measured.** The sidecar delivers **path** always, that is the way with which all the straights are measured. Sharing an array to several engines is worth up to **12,58 CER points** (pitfall 30) and it's a change of adapter, not sidecar.
- **One actor.** All with a user and a card. Two-user sidecars on the same GPU have not been tested; the `GPU_GUARD` I would see them for total free VRAM, but that's an expectation, not a measure.
- **None of this has been measured on CPU.** The device is set to `cuda` (pitfall 11) and the CPU road of the sidecar has only test of logic.
- **The sidecar is not plugged into `filex/nucleo.py`.** It's a piece with your API and its testing; **who calls him and when** is the work of the milestone that integrates it, and this report does not touch it (that file is from another agent this round).

---

## 10. Rules of the order

| rule | status |
|---|---|
| Write only in `filex/sidecar.py`, `bench/scripts/ocr_motor.py`, `pruebas/test_hito6.py`, `bench/hito6-sidecar.md`, `bench/salidas-hito6/` | **Met.** `git status` at the end of the file does not display any other file |
| Don't touch `filex/verificador.py`, `nucleo.py`, `contrato.py`, `gpu.py`, `cerrojo.py`, `huella.py`, `sondeo*`, `ocr_eval.py`, `harness.sh`, `referencia.json`, reports other than | **Met.** `gpu.py` and `ocr_eval.py` **imported and used**, not edited; `referencia.json` nor open |
| Corpus LFS | `corpus/imagen/tipico.png` I was coming in **130 B**; `git lfs checkout` (266 MB, local warehouse, no network) before anything |
| GPU Lock with `filex/gpu.py` | **Implemented in the five tandas.** It's also the first harness `.py` of the project that takes it (§1.1) |
| Mediums of n≥9 with the two witnesses and 20 s | **Met.** n=10 run by phase, the first discarded (pitfall 7); the two witnesses in the 100+ cumshot |
| Marking MEASURE/PENDENT | **Met** |
| Pitfall 68: the criterion name the size of the entrance | **Met.** `mpx_max` is a compulsory field `Perfil`, and clause B publishes the three admissible sizes |
| Pitfall 62: ask the instrument its resolution | **Met.** Watch (1st)-07 (s) and noise of the VRAM probe (±43 MiB) declared before using them |
| Device fixed (pitfall) 11) | **Met.** `cuda` in everything, and in each result of the sidecar |
| Declared entrance path (pitfall) 30) | **Met.** `ruta`, in each result |
| Explicit timeouts | **Met.** Start, petition, NVENC (`-t` NON-DENTRO, probe and witnesses |
| Two attempts at trouble | **Met.** The choresidence: I try 1 (process itself) dies, try 2 (order invested and two processes) works and is measured. No resting loops |
| Disposable directory and census (R21) | **Met.** A disposable per worker, charged at booting and closing: **0 leftovers**; `git status` clean, except mine |
| Do not version regenerable binaries, but **save the text** | **Met.** The PNGs of the rasterization are erased with `sha256` and exact order in the `MANIFIESTO.md`; **the outputs of OCR in text are left** (row N17) |
| Nothing installed in the venv | **Met.** `.venv-ai` only used to execute |
| Green Suite | **Met.** De **348 passed, 6 skipped** to **398 passed, 8 skipped**. The 348 previous, intact |
| GPU free at end | **Met.** Free lock, **10 380 Free MiB**, and a process census: **zero** processes of Python my living |

---

## 11. Proposed pitfalls for `CLAUDE.md` — **NOT APPLIED**

Rank **82-85, closed**. **They have not been written in `CLAUDE.md`.**

> **82. Two GPU libraries in the same environment can bring the SAME DLL with different content, and then who the FIRST load decides if the other works — MEASURED** (`bench/hito6-sidecar.md` §2). In `.venv-ai` there are **two
> `cudnn64_9.dll`**: of the `ctranslate2` (266 288 B) and that of `torch\lib` (438 840 B, which also brings the seven modules in which cuDNN 9 is heading).
> Importing `faster-whisper` **before** that RapidOCR, the process dies in **10 of 10** with `Could not load symbol cudnnGetLibConfig. Error code 127` and
> `rc=0xC0000409` —`__fastfail`, **without exception to capture**—; by investing in order, **0 of 10**. **Consequences of design: an acceptance criterion that says "two resident models" has to say in what process**, and the safe answer is one by motor, which here costs **+98 MiB (×1,027)**. And the general choir: **when two AI venvs are joined, I'd invent the repeated DLLs before I figured they'd live** — `ctranslate2`, `torch`,
> `onnxruntime` and `paddle` bring yours.

> **83. A `stderr` in `PIPE` that no one reads is a cap 64 KiB, and the process hangs by writing a LOG — MEASURED, with positive control** (same as above §8.2). With a worker who issues 4 000 lines `stderr` before saying “ready»: **without** the thread that drains, the startup **it doesn't end** (12,01 to the top); **with** he's the one who's the one, **0,06 s**. `subprocess.run(capture_output=True)` he doesn't suffer because he reads to
> final, so **the fault mode appears just as you move from invoking a motor to keeping a process alive**, that is what makes a sidecar, and half defensive: the `stderr` drenadoes is kept in a ring **for the human being who debues** and it comes out by a separate method — *never return `stderr` raw* still worth it on the normal road.

> **84. Don't edit the code that is under measurement: the batch is part of two populations and nobody says it — ACID by accident** (same as above §8.1). With a batch 60 cumshots in progress, a change in `filex/sidecar.py` made a run to die with `AttributeError` **and that the previous four of that phase would have measured another version of the code**. The one who died was the lucky one:
> hurts is the one that keeps returning a number. **What to throw is not the broken cumshot, it's the batch**, and the arrangement is a process rule, not code: as long as there is a batch running, the code that measures and the code that is measured **don't touch**.

> **85. A model published as a "top quote" can SUBESTIMAR in the middle section, and its bad r2 was announcing it — MEASURED** (same as above §8.3). The RapidOCR Straight `min(643 + 109·Mpx, 1526)` (r2=0,7581) requests **1 117 MiB to 4,352 Mpx** where his own report measured **1 456**: **−339**, and in two of the five points the residue is negative *«it's not noise, it's the
> saturation»*, that's true **on the end** and false in the middle, it doesn't break anything because the margin of 500 MiB's got it covered by 161 — **and that turns the margin into the piece that supports the model**, so, lowering it leaves a cell in the open. **When you inherit a model with bad r2, tabulate the point-by-point residue before budgeting with it: the r2 explanation is not the residue.**

---

## 12. Files

### Code handed over

| path | description |
|---|---|
| `filex/sidecar.py` | **new.** The sidecar: `Motor`, `Perfil`, `decidir`, `orden_descendente`, `megapixeles`, `Trabajador`, `Registro`, and mode `--trabajador` which runs under the interpreter of each venv |
| `pruebas/test_hito6.py` | **new.** 52 tests: straight, decision, order, geometry, budget, record (TTL/LRU/recycled), worker's protocol and form on the AST |
| `bench/scripts/ocr_motor.py` | **modified (N23).** The two voice-witnesses with their own tip, the verdict in the summary and the resolution of the clock declared |

### Arnes and outputs

| path | description |
|---|---|
| `bench/salidas-hito6/preparar_h6.py` | rasterizes with Ghostscript and **compares `sha256` with the G5** |
| `bench/salidas-hito6/coresidencia.py` | the arne of the factorial: phases `base`, `solo_audio`, `solo_ocr`, `solo_nvenc`, `coresidente`, `coresidente_inv`, `dos_procesos` |
| `bench/salidas-hito6/run_h6.py` | the pitcher, **with the GPU lock taken from Python** |
| `bench/salidas-hito6/testigos.py` | the two witnesses of noise with a stop |
| `bench/salidas-hito6/sonda_cudnn.py` | the inventory of cuDNN and the live modules of the process (§2.2) |
| `bench/salidas-hito6/verificar_criterio.py` | V1-V5: TTL, order, rejection, recycling, budget |
| `bench/salidas-hito6/orden_lote.py` | V2 repeated=5 with the two alternate orders |
| `bench/salidas-hito6/precision_h6.py` | V6: the precision clause with `ocr_eval.py` imported |
| `bench/salidas-hito6/plan_gen.py`, `plan_*.json` | the plans of the batch |
| `bench/salidas-hito6/analisis_h6.py`, `ver.py` | tables of §3 |
| `bench/salidas-hito6/{json,logs,texto}/` | raw results, traces and **OCR and text transcript outputs** |
| `bench/salidas-hito6/MANIFIESTO.md` | how it reproduces everything, with `sha256` of the PNG erased |

### State at the end of the

- **Suite:** **398 passed, 8 skipped**, from **348 passed, 6 skipped**. Both
  `skip` new are the two that have to be: `ConLaTarjeta` (behind
  `FILEX_PRUEBAS_SIDECAR=1`, because the GPU lock is machine and put it in the suite would be to steal the card to whoever is measuring — with the variable set,
  **50 passed**) and `test_png_del_rasterizado` (the ray is erased when it's finished, §6 of the `CLAUDE.md`; geometry is covered by two tests with PNG and JPEG
  **synthetic**, that do not depend on any binary).
- **Huella:** `sondeo.diagnostico()` → `caducados: {}`, `sin_huella: []`,
  `build_distinto: []`. **Checked, not supposed**: `filex/sidecar.py` is a new module that no engine reaches from `verificar()` and from his MRO,
  `bench/scripts/ocr_motor.py` it's not package code.
- **GPU:** lock free, zero OCR or live audio processes, and VRAM back on its base.

---
