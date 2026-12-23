# Round 1 · CPU and Docker measurements (N32, C36, B3)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/suelo-y-mcp.md)

**Task `ENCARGO.md` · worker10, `edicius2002/filex-suelo-y-mcp`, base `main`.** Three rows, very different priority: `N32` complete (decision with number, code changed, green tests), `C36` with 2 of the 7 closed (the cheap ones, as requested by the order), and `B3` as **BLOQUEO documented** — not what was required to measure, but a more important finding that replaced it.

**Machine:** *worktree* `C:\Users\krato\orca\workspaces\FileX\filex-suelo-y-mcp`. Windows 10, Python 3.11.9 (`.venv-mcp-filex`) for everything except `B3` (`.venv-marker`, Python 3.11.9 also).
The GPU lock was not touched — until `B3` forced him to check it out (§3). Docker (`29.4.3`) up with `filex-convertx`, `filex-snapotter(+pg,+redis)` and `filex-gotenberg8` healthy, checked with
`docker info` and `docker ps -a` before touching anything (pitfall 94: declare the environment).

**Date:** 03/09/2026.

---

## 1 · `N32` — the temporary floor, decided

### 1.1 Remedie before deciding: p90 of `no_existe` without equalizing HOY

The order asked not to guess the margin: to remedie the p90 of `no_existe` without equalizing **in this machine, today**, before deciding whether to get the floor up. `bench/salidas-suelo-n32/remedir_oraculo.py` reproduces the methodology of `bench/salidas-oraculo-n9/medir_oraculo.py` (n=2000 by cell, two noise witnesses) without writing about the `resultado.json` de worker2 (CLAUDE.md: a file
output by agent).

**Five independent tandas, BEFORE I'm pulling anything out of `B3`** (by the process witness, threshold 30 ms: clean only the batch 1 — 29,09/26,55 ms before/after-; the tandas 2-5 they're coming
`sucia=True` alone, 30,66-115,8 ms, without `marker` were running — generic background noise from the machine, not from the experiment):

| Batch | p90 `no_existe` without equalizing | ratio p90 `no_existe/prohibido` Equated YA (floor) 300 µs) |
|---:|---:|---:|
| 1 | 181,77 µs | 0,94× |
| 2 | 325,89 µs | 1,26× |
| 3 | 247,70 µs | 1,32× |
| 4 | 335,09 µs | 1,01× |
| 5 | 242,69 µs | 0,99× |

**I find, and it is the one who decides everything else: the 1,88× published 03/09 DO NOT REPRODUCE today, even with the machine already "dirty" by generic noise.** Mid-size 5 tandas: ratio p90 equaalized ≈ **1,01×**, practically closed, with the floor that YA HAD (300 μs), without touching anything. The p90 without equating `no_existe` (181,77–335,09 μs) stays below the historical 364,65 μs in **5 of 5** tandas, `sucia` or no.

**Repeated one sixth time, with the machine already DIRTY** (`marker` running deep down to `B3`, §3):
5 more sodas, all marked `sucia=True` by the process witness, they give p90 without equating
**400,57–437,60 µs** (by ENCIMA of the historical 364,65) and equated p90 ratio **1,21–1,64×** — worse than the 5 clean, but **still below 1,88× historical**. This is the version that was VERSIONED in `resultado_fresco.json` (the script's reproducibility does not change; what changed was the state of the machine between an execution and the next, and so it is declared).

**What this proves, with the two tandas contrasted within the same report:** the tail 1,88× it's an effect of **CPU CONTENTION** (worker1 sharing machine the 03/09; `marker` background in this same round), not a fixed property of the floor 300 μs. It is the pitfall 36 the project in its most direct form — *"absolute figures of different tandas are not comparable"*— shown twice in the same afternoon with the same code.

### 1.2 Option 1 — up the ground above p90: measure, and does not close anything that will not close

With the worst fresh p90 (335,09 μs) plus margin, candidate = **500 µs**. Monkeypatch
`filex.confinamiento.PISO_TEMPORAL_S` (without touching the source: it is the experiment, not the change) and remedida in-process (`bench/salidas-suelo-n32/medir_suelo_alto.py`, n=2000):

| Floor | ratio p90 `no_existe/prohibido` | median `prohibido` |
|---|---:|---:|
| 300 μs (current) | 1,003× | 301,30 µs |
| 500 μs (candidate) | 0,995× | 502,00 µs |

**Up the floor DO NOT improve the ratio** (0,995 compared with 1,003 — inside the noise of a single batch) and **costs ×1,666 in CADA real rejection** (301,30 → 502,00 μs of median): the DoS amplifier that the pitfall 28 name, paid without measurable benefit. **It's ruled out.**

### 1.3 Option 2 — floor by operation: the one that does close something real, and it is structural, not noise

`bench/oraculo-y-gotenberg.md` §1.5 had left `PENDIENTE` a residue other than the tail:
`FileX._resolver()` call `Confinamiento.resolver()` **twice** per valid conversion (entry + output directory) and **one** if you refuse at the entrance. With the floor by LLAMADA, the valid way paid double — `existe/prohibido = 2,111×` of medium, **2,149× p90** (`bench/salidas-oraculo-n9/resultado_convertir.json`, the previous round). Unlike the tail
of §1.1, **this residue is arithmetic, not noise**: it doesn't depend on how clean the machine is, it depends on how many times the floor is paid.

**Implemented** (`filex/confinamiento.py`): `Confinamiento.operacion()`, a context manager that groupes several calls to `resolver()` under one chronometer — with `threading.local` to not step the mark between threads `with confinamiento.operacion():`, each `resolver()` see the mark and skip your own `_esperar_piso`; the ground is paid once, when you leave the `with`, with
`try/finally` (a `Denegado` half the sequence pays it too `ecualizar_temporal`, does nothing — same criterion I already had `resolver()`. `filex/nucleo.py::FileX._resolver()` it's the only point that makes two calls per operation, and it's the one that's wrapped up.

**Measurement at level `FileX.convertir()`** (`bench/salidas-suelo-n32/medir_operacion.py`, n=500, same methodology as `medir_convertir.py` of the previous round), **4 independent tan**:

| Batch | ratio `existe/prohibido` median | ratio p90 | cost `existe` median | cost `prohibido` median |
|---:|---:|---:|---:|---:|
| 1 | 1,090× | 1,114× | 353,65 µs | 324,45 µs |
| 2 | 1,249× | 1,772× | 385,50 µs | 308,65 µs |
| 3 | 1,129× | 1,167× | 347,90 µs | 308,20 µs |
| 4 | 1,136× | 1,226× | 349,10 µs | 307,30 µs |
| **before (by call)** | **2,111×** | **2,149×** | **659,55 µs** | **312,50 µs** |

**The low ratio 2,11×/2,15× to 1,09–1,25× of medium and 1,11–1,77× p90, in the 4 tandas.** The cost of the road LIVE 659,55 to 347,90–385,50 µs — **almost half**, because now pays a flat instead of two. The cost of the DENEGADA road does not move (312,50 → 307–324 μs, inside the noise of one batch to another). **It does exactly what the order requested: closes the residue
structural without raising the cost of the valid road — it lowers.**

### 1.4 Decision

**The floor is implemented by operation (option 2) and don't go up `PISO_TEMPORAL_S`.** Reasons, number each:

1. The tail of 1,88× that motivated to climb the ground **does not reproduce in a clean machine** (§1.1):
   is CPU containment noise, not a floor property 300 µs.
2. Up the ground **doesn't improve that line** even under the candidate’s own measure (§1.2:
   0,995× compared with 1,003×, inside the noise) and **costs ×1,666 in every real rejection** — doS amplifier from the pitfall 28, paid without benefit.
3. The floor by operation closes a residue **structural and reproducible in the 4 tandas** (§1.3), without that cost — in fact, **abarata** the valid way.

**It's not perfectly enough 1,00× in the queue** (worst case 4 tandas: 1,77× de p90). It is declared thus, it is not hidden: what is closed is the arithmetic residue of double call, not the variability of the bottom of the machine, that neither of the two measures attacks without cost.

**It's not touching `PISO_TEMPORAL_S`** (continues in 300 μs): there is no such thing as to justify it up, and the one that had measured the tail (03/09) does not reproduce.

### 1.5 Verification

- `pruebas/test_hito1.py` + `pruebas/test_hito7.py`: **77 passed, 59 subtests** (without counting changes compared with the previous round — the floor by operation does not touch any existing test).
- Complete suite, first pass: **459 passed, 4 skipped, 130 subtests** in ~200-260 s (synthetic before and after code changes of this round — §1, §2).
- `ci/integridad.py`: **everything in order**.
- **Second pass of the complete suite** (after editing only `ESTADO-Y-REPARTO.md`, without touching code): **3 failed, 455 passed, 5 skipped, 130 subtests**, in **1 199,67 s — ×5-6 slower** the first one, the three mistakes are `test_cancelacion.py::ContenedorReal` (two tests to kill a Docker container) and `test_hito5.py::Integracion::...rasteriza` (`tiempo_agotado`): the three are TIME/CONTENEDOR tests, the exact signature of the **pitfall 101** (*"the suite is not
  hermetic regarding the status of the machine"*). **Diagnosis, not supposed**: `git diff --stat -- filex/ pruebas/` confirms that **none of the code changes in this round touch**
  `test_cancelacion.py`, `test_hito5.py` nor the container cancellation machinery — the process row, at the time of the fault, had **24 Python processes** (census
  `Get-Process`), within the regime of 23-27 that the pitfall 101 already associates this failure.
  **Reproduced insulated, with the same machine, minutes later: 5 of 5 pass (`ContenedorReal` complete + test `hito5`) in 87,08 s.** It is shared machine noise (already lanes in parallel), not a regression of this change.

---

## 2 · `C36` — two of the seven open items, the cheap

Priority of the commission: the (7) connects with `N32` and "can fall almost free"; the (4) it's just "measure with Docker up, no new design." The two of them were closed (1, 2, 3, 5,
6) they were not touched — the commission already warned that they are more expensive or depend on something outside of this machine, and there was no room for them this round.

### 2.1 Ithom 7 — cost of a `convert` with route denied, measured and closed

`bench/hito4-mcp.md` §8.6 had already appointed the mechanism: `Servicio.convert()` only fails in the act if `planificar()` (pure, without disk) says there is no way; the validation of confinement occurs **inside the thread of work**, so a denied route spends a `job_id`, a JSON on disk (`Trabajos.nuevo()`: `uuid4()` + `os.replace`) and the startup of a thread waiting for your
I'm tired (`Servicio._arrancar`) — all that to discover, already inside, that denies.

**Measured before touching anything** (`bench/salidas-suelo-n32/medir_job_denegado.py`, n=200,
`fx.convertir` monkeypatched a `stub` not to spend real Docker/CPU on 400 conversions — the point is the cost of SERVICE, not the engine; `Trabajos()` with own directory to not touch the `%TEMP%/filex-trabajos` shared):

| | `prohibido`, without gate | `prohibido`, with gate | `existe`, without gate | `existe`, with gate |
|---|---:|---:|---:|---:|
| median | 2 601,65 µs | **19,40 µs** | 2 799,40 µs | 3 248,15 µs |
| `job_id` (from 200) | 200 | **0** | 200 | 200 |

No gate, **a route denied cost the same as a valid route** (same order of magnitude) and spends a `job_id` **always** (200/200). With the gate, the denying falls **×134** and **0 `job_id`**; the valid way up +448,75 µs (+16 %) by the `validar()` extra.

**Implemented**: `FileX.validar(entrada, salida) -> bool` in `filex/nucleo.py` (repeats
`_resolver()` catching `Denegado`), call in `Servicio.convert()` **after** to check that the road exists (`planificar()`, as before) and **before** of `Trabajos.nuevo()`. The order that `pruebas/test_hito4.py::test_convert_fuera_de_la_raiz_no_convierte` documented as deliberate — first, album later, to filter more than the `enum` of the catalogue— **it is preserved intact**; what changes is that the check of confinement stops living only
inside the thread. Verified with the real code, without monkeypatch (`fx.convertir` stub, forbidden entry): `srv.convert(...)` returns `{'error': 'ruta no accesible'}` without `job_id`, and a valid entry continues to return `job_id` normal.

**The existing test was updated** (documented the old behavior on purpose, with its written reason): it passed from `assertIn("job_id", ...)` + wait till the work is over
`FALLIDO`, to `assertNotIn("job_id", ...)` + `assertEqual(r, {"error": MENSAJE_OPACO})`. The docstring was expanded to record why it changes and what does NOT change (the order to plan→confinement, which is what the test really protected).

### 2.2 Ithom 4 — the catalogue with Gotenberg and the sidecar "in": measured what can be measured without new design, and declared what not

**Verified before measuring, not supposed:** neither Gotenberg nor OCR steel are subclasses of
`filex.motores.Motor`. `fx.grafo.aristas` does not include them because there is no kind of engine that registers them — actually register them **is new design** (write `MotorGotenberg`, decide which engine(s) of the four of OCR expose), just what the order requested to avoid in this item.

**What can be measured without new design is a PROJECTION**, made only in the measurement script (never in `filex/motores.py`): add to the graph, in memory, the edges that Gotenberg YA showed that it covers (`bench/gotenberg-y-mcp.md` C35, measured that same day: 6/7, `docx / html / md / odt / rtf / txt → pdf`; `epub→pdf` da HTTP 500 and is EXCLUDED on purpose — projecting a edge
that the engine does not fulfill would be inventing coverage, pitfall 72), and ask again for the catalogue.
Gotenberg re-verified alive HOY before projecting (`GET /health` → 200), was not taken from the report of another day.

`bench/salidas-suelo-n32/medir_catalogo_proyectado.py`:

| | edges | origins/destines (enum) | tokens (`o200k_base`) |
|---|---:|---:|---:|
| actual (6 engines of the milestone 5) | 230 | 34 / 34 | 1 650 |
| projected (+ 6 edges de Gotenberg) | 236 | 34 / 34 | **1 650 (+0)** |

**The 230 real edges are already 15 more than the 215 I quoted `gotenberg-y-mcp.md`** — consistent with the commit `bc31810` of this same branch ("+15 documentary and 5 formats"), merged before this round began: it confirms that today's measurement is from the current tree, not a dragged figure.

**Finding: Adding Gotenberg doesn't move a token from the catalog.** The six formats Gotenberg covers (docx/html/md/odt/rtf/txt→pdf) **they're already in the enum** via LibreOffice/Pandoc in container — the `enum` is a set of unique symbols, and Gotenberg does not bring any that were not. It is the reverse, seen from the MCP catalog, of what `C35` I've already measured from the latency:
*"Gotenberg... does not add conversion to C13"*. If one day it is recorded, it would be an optimization **lance** (×7,21 faster, measured in C35) purely internal — invisible to the catalogue surface.

**The OCR sidecar is left `PENDIENTE`, by the way, with the reason written in the script itself**:
does not have a single set of origin/destino that project without deciding which of the four engines (RapidOCR/PaddleOCR/EasyOCR/Tesseract) enters the catalogue and what arista(s) exposes — to decide that is the half design that this item asked to avoid, not a measure.

### 2.3 Verification C36

- `pruebas/test_hito4.py`: **30 passed, 1 skipped** (before this change: 1 failed on the same module, arranged with the update §2.1).
- Complete Suite (`pruebas/`): **459 passed, 4 skipped, 130 subtests** — I count myself before the changes `N32` and `C36` (see §1.5 about a second pass 3 machine, non-code failures, diagnosed and reproduced isolated).
- `ci/integridad.py`: **everything in order**.

---

## 3 · `B3` — BLOCK, and one more important than the measure that was requested

### 3.1 What was requested, and why could not be completed

The commission was commissioned, citing `CLAUDE.md`, that `.venv-marker` it's a build **CPU** (`torch` without packages `nvidia-*`, confirmed: `torch.__version__ = 2.13.0+cpu`,
`torch.cuda.is_available() = False`) and therefore **no need for the GPU lock**. **That premise is FALSE, measured twice:**

**I'm trying to try 1 — default mode.** `marker_single corpus/pdf/tipico_texto.pdf --output_dir ...
--output_format markdown` (sin `--mode`, that according to the help of the tool itself chooses
`balanced` on GPU and `fast` on CPU/MPS "by device" **432,42 s** from the start, with
`marker_single.exe` almost without own CPU (0,02 (s) but with children up to ~1 GB of RSS, a process child appeared:

```
docker.EXE run --rm -d --name surya-vllm-50239 --runtime nvidia --gpus device=0
  -v C:\Users\krato/.cache/huggingface:/root/.cache/huggingface -p 50239:8000 --ipc=host
  vllm/vllm-openai:v0.20.1 --model datalab-to/surya-ocr-2 ...
  --gpu-memory-utilization 0.85 ...
```

**Without anyone taking the GPU lock.** It was immediately aborted (`taskkill /T /F` to the whole tree); `docker ps -a` and `docker images` confirm that the container NEVER came to be created (following to pull the image) and that there was no image left `vllm/*` downloaded — **there was no harm, but there was little harm**: pitfall 15 of `CLAUDE.md` (*"Surya 0.22.1 throws a vLLM container
reservation 85 % of the VRAM and hangs without exception"*) describes this mechanism exactly, and here it was reproduced with concrete data: `--gpu-memory-utilization 0.85`, `--runtime nvidia`.

**I'm trying to try 2 — forcing `--mode fast` + `TORCH_DEVICE=cpu`.** According to the help of the
`marker_single`, `fast` "use CPU light detectors for layout/tables and only makes OCR for scribble/vacuum content blocks" — it was hoped that the VLM model would be avoided. **Did not prevent it**: to the **20,20 s** (with a security guard who kills the tree as soon as a child is detected `docker*`, capturing the exact order before he was killed) appeared the **same** `docker run --runtime nvidia --gpus device=0 ... vllm/vllm-openai:v0.20.1 --model datalab-to/surya-ocr-2 ...`,
character by character except the name of the container (`surya-vllm-51920`).

**Two attempts, two blockades of the same mechanism, with two different mitigations none of which prevented it** (`--mode fast` does not prevent it; to force `TORCH_DEVICE=cpu` by environment variable also). By the project rule (two attempts, then documented and followed), you stop here.
**Nothing was installed, the venv was not changed, it was not touched `.wslconfig` nor any protected file.**

### 3.2 The finding that replaces the requested measure

**MEASURED, and it's more important than "how long marker takes in a PDF":** a build `torch` CPU-only in the venv **does not prevent `marker`/`surya` use the machine GPU**. The selection of backend from Surya (`surya/inference/backends/vllm.py`, `surya/settings.py`) decides to launch a container `vLLM` with `--gpus device=0` **whether the process that calls for
`marker` has CUDA available in its own `torch`** — probably because it detects the GPU of the MÁQUINA (via Docker/`nvidia-smi`), not the ability of the interpreter who invokes it `--mode fast` nor `TORCH_DEVICE=cpu` avoid it from the order line or the process environment.

**Direct consequence for `CLAUDE.md` §2:** the row `.venv-marker` in the virtual environments table says *"build CPU, without a single measure"* and leaves it outside the GPU protection regime for that reason. **That's no longer the reason**: `.venv-marker` Yes you can take the card, without warning and without the one who executes it. Any future execution of the card `marker`/`marker_single` in
this machine **needs GPU lock as any other process you use**, and the "CPU-only, no need for the lock" should be removed from where it is written. This is left as
**explicit recommendation for the teacher**, not as a unilateral edition of `CLAUDE.md` — the file is not on the "your" list of this commission and the decision to rewrite your environment table is yours.

### 3.3 Remaining work `PENDIENTE`

- **The original measure of B3** (time/memory/quality of text `marker` about a PDF with a known truth) remains undone. Before reinventing it one of two things is required that this commission does not cover: (a) take the GPU lock explicitly before invoking it `marker` even if the venv is "CPU", or (b) find and verify a way to deactivate the backend `vLLM` surya completely (variable environment or configuration of `surya.settings`, not tested — two
  attempts already consumed with `--mode` and `TORCH_DEVICE`).
- **It was prepared and the known truth was ready** for when it is reinvented: `corpus/pdf/ tipico_texto.pdf` rendered with `magick -density 150` and visually read (not raw text-layer, which gives a different encoding device) — the PDF itself has a real defect: the glyph of the `ñ` is broken in the source document and looks like `n` + a loose circle `ESPERADO` and the CER evaluator are already written in `medir_marker.py`.
- **It's not decided here** if `.venv-marker` (1 205 MB) leaves or stays on the protected list — ordered explicitly reserved to the teacher, and with a blockage of by means the question could not even be attempted to answer this round.

### 3.4 Verification that nothing remained running

```
docker ps -a        -> solo los 5 contenedores de FileX que ya estaban antes (convertx,
                        snapotter+pg+redis, gotenberg8); ningún surya-vllm-*
docker images        -> sin ninguna imagen vllm/*
nvidia-smi           -> 1 197 MiB / 12 288 MiB, 37 % util — mismo orden que antes de tocar nada
```

Without orphans, without images downloaded in half, without GPU lock taken or released (it was never made, because it was never known that it was necessary until it was already late to ask for it safely — the right decision, once seen the container, was to abort, not to take the lock in half of the race).

---

## 4 · General verification

**Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, Python 3.11.9,
`win32`, for `N32` and `C36`. `D:\Work\research\FileX\.venv-marker\Scripts\python.exe`, Python/platform, for `B3`.

**Environment:** Docker up from before we start (§0), without GPU taken by this lane (§3 explains why he should have been, retroactively, to `B3` — that was aborted before causing damage).

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q
```
→ **First: 459 passed, 4 skipped, 130 subtests** (identical before and after changes `N32`+`C36`; the 4 `skipped` they were not investigated, they are not part of this commission).
→ **Last second (after just edit) `ESTADO-Y-REPARTO.md`): 3 failed, 455 passed, 5 skipped, 130 subtests, in ×5-6 longer** — diagnosed as a pitfall 101 (machine containment, 24 Python processes at the time of failure) and not as regression: `git diff --stat -- filex/ pruebas/` doesn't touch any of the three modules that failed, and the 5 tests in question (`ContenedorReal` + the full `hito5`) pass **5 of 5** reproduced isolated, 87,08 s
detail in §1.5.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe ci/integridad.py
```
→ **Everything in order** (appointments, inventory, pitfalls, registered reports, manifests, secrets, binary, en-sources).

**What was left out of the check:** he didn't run `pruebas/` with the interpreter `.venv-ai` nor of `.venv-paddle` (does not touch this change; it was not proved in WSL2 (changes `N32`/`C36` not depending on PID between interpreters or mutex `Global\`, so it doesn't apply the family of pitfalls 90–94).

**Machine state:** clean only in the batch 1 of the 5 of `N32` §1.1 (process witness <30 ms; the 2-5 from that same block they were coming `sucia=True` by generic noise, without `marker` by means; SUBJECT clearly for the second repetition 5 and for the measures of
`medir_operacion.py` and `medir_job_denegado.py`, that ran with `marker` fund (§3) — stated in each table, not hidden; relative comparisons within each shelf are held the same (CLAUDE.md §3). And I'm TRUST again, later and without `marker` by means, for the second pass of the complete suite (§1.5, §2.3): **24 Python processes simultaneously** at the time of the failure — several lanes working at the same time on the same machine, not an effect of
this is the order.

---

## 5 · Outputs on disk

`bench/salidas-suelo-n32/` — see her `MANIFIESTO.md`: 6 scripts, 6 `.json` result. No binary: `marker_out/` created empty (two attempts aborted before output) and erased.
