# Sidecar Python Persistent on SnapOtter — Engineering Dissection

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-sidecar-protocolo.md)

Source: `repos/orchestrators/SnapOtter/` (under the root of the clone). All routes are related to that root.
Everything claimed here is quoted with `fichero:línea`. What I couldn't verify in the code is explicitly marked as **[not verified]**.

---

## 0. Pre-correction: There is no ephemeral asymmetry/persistent

The starting analysis (`SnapOtter.md:16-18`) says `bridge.ts` does `spawn` by invocation and that only the RCU is persistent. **That's incorrect.** SnapOtter has **three** Python execution routes and **two** of them are persistent:

| Path | Process | Script Python | Interpreter | Where |
|---|---|---|---|---|
| **A** `PythonDispatcher` profile `"ai"` | **persistent** | `dispatcher.py` | shared venv | `bridge.ts:355-529` |
| **B** `PythonDispatcher` profile `"docs"` | **persistent** | `dispatcher.py` (same script, `DISPATCHER_PROFILE=docs`) | shared venv | `bridge.ts:1017-1020`, `dispatcher.py:106-107` |
| **C** `runPerRequest` | **ephemeral, 1 process by invocation** | `<script>.py` direct | shared venv | `bridge.ts:648-802` |
| **D** `OcrRuntimeManager` | **persistent** | `ocr_runtime_entrypoint.py` | **self- interpreter, signed artifact** | `ocr-runtime-dispatcher.ts:615-936` |

Route C **it's not the normal way, it's the fallback**. `run()` first try the persistent dispatcher and only falls to spawn-by-invocation if the dispatcher is not available or if he has just died (`bridge.ts:896-919`). The `spawn(pythonBin, [scriptPath, ...args])` with fallback to `python3` that mentions the previous analysis lives in `bridge.ts:701-764`, inside `trySpawn`, which is the degradation route.

Real asymmetry is not "ephemer vs persistent" but **"unchangeable vv mutable shared vs runtime signed"** (see §4).

---

## 1. Protocol IPC

### 1.1 Transportation: stdin/stdout, JSON bound by lines (NDJSON). No sockets.

Both persistent sidecars use exactly the same transport: `stdio: ["pipe","pipe","pipe"]` and a JSON line by message.

- Route A/B: `spawn(getPythonPath(), [resolve(PYTHON_DIR,"dispatcher.py")], { stdio:["pipe","pipe","pipe"], env: this.buildEnv() })` — `bridge.ts:361-364`.
- Route D: `spawn(runtime.pythonPath, [runtime.entrypoint], { cwd: dirname(runtime.entrypoint), env: buildRuntimeEnv(runtime), shell:false, stdio:["pipe","pipe","pipe"], windowsHide:true })` — `ocr-runtime-dispatcher.ts:638-644`.

Look at it `shell: false` and in the `env` **built from zero** (not inherited): `buildRuntimeEnv` in `ocr-runtime-dispatcher.ts:454-476` returns a frozen object 19 keys; `buildMinimalEnv` in `bridge.ts:38-82` part of `{PYTHONUNBUFFERED, LANG}` and **only** copy 16 variables of a white list (`bridge.ts:43-61`), with the explicit comment not to filter secrets or config of application.

### 1.2 Trama format

**Route A/B** (`bridge.ts:622-631` → `dispatcher.py:361-374`):
```
→ {"id":"<uuid>","script":"remove_bg","args":[...],"_otel":{"traceparent":"...","tracestate":"..."}}\n
← {"id":"<uuid>","stdout":"<texto>","exitCode":0}\n
```
The field `_otel` injects the W3C trace context (`propagation.inject`, `bridge.ts:623-630`) and Python extracts it with `TraceContextTextMapPropagator` (`dispatcher.py:375-381`). The *tracing* crosses the process limit.

**Route D** (`ocr-runtime-dispatcher.ts:603-608` → `ocr_runtime_entrypoint.py:84-114`):
```
→ {"protocolVersion":1,"requestId":"<uuid>","script":"ocr"|"ocr_pdf"|"smoke","args":[...]}\n
← {"protocolVersion":1,"requestId":"<uuid>","ok":true,"result":{...}}\n
← {"protocolVersion":1,"requestId":"<uuid>","ok":false,"error":{"code":"...","message":"..."}}\n
```

The quality difference between A and D is noticeable. D is a contract protocol: version, correlation and `ok/result | ok/error`. And the Node side **validates the entire envelope before accepting it** (`parseResponse`, `ocr-runtime-dispatcher.ts:487-521`): if `protocolVersion` is not 1, if the `requestId` it doesn't match the one sent, or if `ok` it's not a boolean → `"returned a mismatched response envelope"` and the process is killed. Python validates symmetrically (`_validate_request`, `ocr_runtime_entrypoint.py:84-103`).

### 1.3 stderr is a separate channel for progress and diagnosis

On route A/B stderr transports **three different types of JSON event**, line to line parse `bridge.ts:395-449`:
- `{"ready":true,"gpu":true|false}` — startup signal, issued once (`dispatcher.py:354`).
- `{"progress":<int>,"stage":"<str>"}` — live progress (`dispatcher.py:140-142`, emitted by each script, e.g.. `remove_bg.py:7-8`).
- `{"info":"..."}` / `{"warning":"..."}` — diagnostic, forwarded to the Node console (`bridge.ts:431-437`).

What does not stop like JSON accumulates as stderr of the petition (`bridge.ts:444-447`).

Route D **he doesn't do this**. Disclaimer stderr as a data channel deliberately, and the comment explains why (`ocr-runtime-dispatcher.ts:853-857`):

> *"stdout and stderr are independent pipes, so their cross-stream ordering cannot establish request ownership. Keep stderr only as bounded process diagnostics for unexpected successs; never attach a late chunk to the next otherwise-successful request."*

I mean, as soon as you answer a request, `clearProcessStderr()` (`:832-835`, call in `:857`) throw the buffer `stderr` that returns to the core in case of success is literally `""` (`:868`). It is only used to compose the message of an unexpected closure (`:915-920`).

**Consequences for FileX**: if you want live progress *and* strict correlation, you need progress events **with `requestId` inside, by stdout**, not by stderr. SnapOtter had to choose one or another.

### 1.4 Large binary files: NEVER pass through the pipe

This is the most important point in the section. **Binaries are exchanged by file system; CPI only transports routes.**

- OCR: Node rasteriza with sharp and writes to disk — `await image.png().toFile(inputPath)` (`ocr.ts:220`, route built in `ocr.ts:155`), and then send **the route**: `runOcrRuntime("ocr", [inputPath, JSON.stringify(runtimeOptions)], …)` (`ocr.ts:321`).
- Image tools: `remove_bg.py` open it `input_path` (`remove_bg.py:235`) and write the result with `open(output_path,"wb")` (`remove_bg.py:277-278`); by stdout only returns `{"success":true,"model":…,"device":…}` (`remove_bg.py:283`).
- Transcription: `input_path = sys.argv[1]` (`transcribe.py:21`).

The size limits confirm that the design assumes it:

| Limit | Value | Cita |
|---|---|---|
| Maximum request (D) | **64 KB** | `ocr-runtime-dispatcher.ts:87`, cleared in `ocr_runtime_entrypoint.py:19` |
| accumulated stdout (D) | 8 MB | `ocr-runtime-dispatcher.ts:85` |
| accumulated stderr (D) | 1 MB | `ocr-runtime-dispatcher.ts:86` |
| Message of error (D) | 400 characters | `ocr_runtime_entrypoint.py:20,41` |

64 Request KB is a ceiling that physically prevents sending an inline image. And Python defends the plot synchronization with an over-sized request: `readline(MAX_REQUEST_BYTES + 1)` and if it exceeds and does not end `\n`, responds the error and **returns** instead of interpreting the queue as another request (`ocr_runtime_entrypoint.py:202`, `216-224`, `258-259`). That detail is exactly the resincronization bug that a homemade NDJSON protocol usually has.

Route A/B **does not have limit of request size** in Node. It is a sturdy asymmetry for D.

### 1.5 Dirty detail of route A: catch of stdout at descriptor level

`dispatcher.py` no matter how scripts are like modules: `compile()`+`exec()` in the space of the process itself (`dispatcher.py:290-294`). As some scripts manipulate descriptors directly (`remove_bg.py:197-198` does `os.dup(1)` / `os.dup2(2,1)`), the dispatcher cannot use `StringIO`: creates a real pipe, it does `os.dup2(write_fd, 1)` and throw **a draining thread** so that the pipe buffer doesn't fill up and block with >64 KB output (`dispatcher.py:253-278`, comment `:214-217`). Then restore the fd (`:311-321`) and `drain_thread.join(timeout=10)` (`:323`).

This is fragile by construction and the file itself supports it: **there is no process isolation between scripts**, the security frontier is only the allowlist `ALLOWED_SCRIPTS` (`dispatcher.py:13-20`, `62-79`) validated against `^[a-z0-9_]+$` (`dispatcher.py:83`, applied `:222-234`).

---

## 2. Lifecycle of the Persistent Process

### 2.1 Start: lazy, not the boot

`OcrRuntimeManager` **does not start when the server starts**. It's created the first time it's necessary:
- `runOcrRuntime()` check `if (!currentManager?.matches(runtime))` and call `rotateOcrDispatcher()` (`ocr-runtime-dispatcher.ts:1277-1289`).
- `rotateForActivation` → `performRotation` → `new OcrRuntimeManager(runtime, managerClosed)` (`:1097`).

Contrast: the dispatcher of route A **yes** it warms when it starts: `apps/api/src/index.ts:783` flame `await initDispatcher()` right after `app.listen()`, and `init()` sondea `childReady` each 50 ms with a ceiling 30 s (`bridge.ts:842-873`).

The only other D triggers are the features installation route: `handoffOcrDispatcher` (`apps/api/src/routes/features.ts:115`), `probeOcrDispatcher` (`:161`), `rotateOcrDispatcher` (`:164`).

### 2.2 `GenerationLease`: what exactly is it

**It is not a lease of the process or of the GPU.** It's a lease on the **generation of runtime installed on disk**, so that the installer does not delete a file tree that a living process is using. It has two superimposed mechanisms (`ocr-runtime-dispatcher.ts:371-452`):

1. **A `flock` kernel share** on `<aiDataDir>/v3/locks/generations/ocr/<generation>.lock` (`acquireGenerationReadLock`, `:334-369`). It acquires to throw `/usr/bin/flock --shared --nonblock --conflict-exit-code 73 3` with the fd inherited as descriptor 3, or `python3 -c "fcntl.flock(3, LOCK_SH|LOCK_NB)"` if there is no flock (`:298-332`). Lock's stuck to the *open file description* node and the kernel releases it when the fd is closed or when the process dies (`:293-297`).
2. **A JSON-lated file** in `<aiDataDir>/v3/leases/ocr/<generation>/<pid>-<processNonce>-<requestNonce>.json`, rewrite **each 5 s** (`LEASE_HEARTBEAT_MS = 5_000`, `:89`; timer in `:400-414`) with `{schemaVersion:2, family, generation, pid, processNonce, requestNonce, createdAt, heartbeatAt}` (`:417-429`). The writing is atomic: temporary file + `rename` (`writeAtomicJson`, `:157-176`).

The beat is a fault channel, not just telemetry: if a writing fails, the lease invokes `failureHandler` and **that cancels the flight request** (`:400-413` → registered `submit`, `:690`). I mean, losing the ability to renew the lease abort the job.

Scope: **a lease on request**, not by process `runOcrRuntime` (`:1251`) and closes in `finally` (`:1298-1300`); equals `probeManager` (`:1050`, `:1057-1059`). `close()` for the timer, delete the file and close the flock fd (`:436-451`).

Remarkable defensive endurement: each component of the route is validated with `lstat` against symbolic links (`ensureSafeLeaseDirectory`, `:178-221`), the identity of the lock's inode is reverified **after** to acquire the flock (`assertGenerationLockFileIdentity`, `:269-291`, call in `:348` and `:363`), and `generation` you must marry `/^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/` (`:95`, `:335-337`, `:383-385`).

### 2.3 Death detection of the process

Node hooks four events (`attachProcessListeners`, `ocr-runtime-dispatcher.ts:712-722`): `stdout.data`, `stderr.data`, `stdin.error`, `child.error`, `child.close`. And if any pipe doesn't exist, it's overboard immediately (`:719-721`).

`handleClose` (`:903-935`) is where you decide what mistake you see the core:
1. If there was already `fatalError`, that wins.
2. If there was one left `stdoutBuffer` without `\n` → `"returned a malformed JSON response"` (`:911-913`). Detects a truncated death response in half-writing.
3. If there was an ongoing or queue request → `"exited with code <code> (<signal>): <stderr>"` (`:914-921`), and there he does use the accumulated stderr.

There's also a **activation drift detector**: a `setInterval` each 10 s (`ACTIVATION_WATCH_INTERVAL_MS = 10_000`, `:90`; `watchPublishedActivation`, `:976-981`) which compares the identity of activation on disk with that of the published manager and, if not coincided, unpublished it and puts it to drain (`checkPublishedActivation`, `:960-974`). The timer is cleaned when there is no manager (`:954-957`).

### 2.4 Restart? Depends on the route — and here the two divergen philosophies

**Route A (`bridge.ts`) yes restart, with exponential backoff and a hard roof:**
- `CRASH_WINDOW_MS = 60_000`, `MAX_CONSECUTIVE_CRASHES = 5`, `BASE_BACKOFF_MS = 1_000` (`bridge.ts:262-264`).
- `recordCrash()` (`:316-338`): if the previous crash was more than 60 s, the counter restarted 1; if not, increase 5 crashes → `childFailed = true`, **"disabling permanently"** (`:325-331`). Otherwise, `backoffEnd = now + 1000 * 2^(n-1)` (`:333`).
- `getChild()` respect the backoff and the slippery (`:531-538`).
- The counter gets on 0 when the child points `ready` (`:413`).

**Route D (`ocr-runtime-dispatcher.ts`) DO NOT automatically restart.** There is no respawn logic: `managerClosed` (`:951-958`) just clean up the `Set` and annulment `currentManager`. Next `runOcrRuntime` it'll be broken again (`:1277-1289`) and create a new manager, but he's reactive on demand and **there's no backoff, no crash accountant, no permanent disabling**. A runtime crashing into loop will rearrange on every request.

It's a real D deficiency compared with A. **[Interpretation of me, not a comment from the code]**: D accepts that cost because its startup is protected by *smoke test* (§2.6), which fails quickly and observablely, while A serves 14 heterogeneous tools where an isolated crash should not lay down the set.

**Scheduled recycling** — only in A: `MAX_REQUESTS = int(os.environ.get("DISPATCHER_MAX_REQUESTS","50"))` (`dispatcher.py:332`); when it reaches, the loop breaks and the process comes (`dispatcher.py:426-429`), and Node slips it in the following request. It is the mitigation of memory leaks: restart each 50 D **no** equivalent.

### 2.5 Timeouts

| Path | Default | Cita |
|---|---|---|
| A/B | `PROCESSING_TIMEOUT_S` (env), if not **600 000 ms**; `PROCESSING_TIMEOUT_S=0` deactivate the timeout | `bridge.ts:13`, `20-30`; `env.ts:55` (`PROCESSING_TIMEOUT_S` default 0) |
| D | **600 000 ms** (10 min), not deactivable — `resolveTimeoutMs` rejects ≤0 and I don't pretend | `ocr-runtime-dispatcher.ts:84`, `543-549` |
| A `init()` | 30 000 ms | `bridge.ts:842` |
| Gracia SIGTERM→SIGKILL (D)) | 1 000 ms | `ocr-runtime-dispatcher.ts:88`, `783-790` |

In A, by defeating timeout **kills the entire dispatcher** with SIGTERM, with the explicit reasoning not to leave all the following requests blocked behind the hung script (`bridge.ts:576-590`, comment `:578-579`). And that kill **counts as a crash** — on purpose: the timeout route deliberately *no* get the son in `stoppedChildren`, "so a genuinely hung script still counts as a crash" (`bridge.ts:299-303`).

In D, `timeoutMs` is a **total budget con deadline**, not a timeout for operation: `deadline = performance.now() + totalTimeoutMs` (`:1244`) and each stage consumes the same budget via `remainingTimeoutMs()` (`:551-555`) and `awaitWithDeadline()` (`:557-593`). Waiting for an ongoing rotation will eat your own OCR time. It's more correct than a timeout by stage.

### 2.6 Runtime replacement and flight requests — the best part resolved

Model: **status of global admission** of three values, `"open" | "draining" | "shutdown"` (`ocr-runtime-dispatcher.ts:938`, `942`), one more `Set<OcrRuntimeManager>` of living managers and one `currentManager` *published* (`:940-941`).

**Rotation (`performRotation`, `:1062-1125`) — hot startup before cutting the old:**
1. If the manager already published a house with the descriptor, he is made a *smoke probe* verification (`:1078`). If it fails: `forceAbort` + `await published.closed` + propagate the failure (`:1079-1086`). The comment is the key to design: *"rotate() is a readiness gate, not a passive health query. A published process that cannot prove its sessions is no longer safe to admit."* (`:1081-1082`).
2. If not home: **a new candidate is booted while the old man continues to serve** (`:1097`), he's having a bow `smoke` (`:1104`), activation and admission (`:1105-1109`), and only then `currentManager = candidate` (`:1112`).
3. **The old man is called `beginDrain()`, no `kill()`** (`:1115`).

`beginDrain()` (`:701-705`) put it on `accepting = false` and call `endWhenIdle()`, that **just close stdin when there's nothing in progress or in line** (`:746-756`). Direct answer to the question: **flight requests on the old runtime usually end**. The old process dies when your last request ends, not when the new one arrives.

The probe is real, not a ping: `smoke()` in `ocr_runtime.py:1322-1367` run **an inference sheltered by each model family** (4 backends: `unified`/`korean` × `small`/`medium`, plus the orientation sorter) against a temporary fixture, and requires that it return non-empty text and angle to `{0,90,180,270}`. Node also validates the result with `validateReadinessResult` (`:1028-1041`), which is where the GPU rejection is (`result.device !== "cpu"` → exception) already identified in the previous analysis.

**Deduplication of concurrent rotations**: `rotationPromise` + `rotationKey = "<view>:<fingerprint>"` (`:944-945`, `:1143`). If another caller wants exactly the same rotation, he's hooked to the same promise (`:1146-1149`); if you want another one, wait for the current one to finish and re-evaluate (`:1150-1157`). The caller who starts the rotation **you can't cancel**: is passed `signal: undefined` to the `performRotation` shared, with the reasoning that "rotation is shared process state" and should not die under the feet of others waiting (`:1162-1170`).

**Off (`finishLifecycle`, `:1303-1334`)**: `drainOcrDispatcher()` → `("draining", false)` → `beginDrain()` to all (`:1320`). `shutdownOcrDispatcher()` → `("shutdown", true)` → `forceAbort()` to all (`:1317-1318`). Both wait `Promise.allSettled(managers.map(m => m.closed))` and then **return the admission to `"open"`** (`:1324-1331`).

**Identity of the runtime — `fingerprint`**: not compared by generation or version, but by **Canonical JSON of the full descriptor** (`captureDescriptor`, `:123-148`), with the correctly ordered keys (`canonicalJsonValue`, `:113-121`). The commentary justifies brutality: *"Reuse is valid only for the exact descriptor captured when the child was spawned"* (`:142-145`) — so the fingerprint covers execution hashes, routes and model sizes, compatibility and activation metadata without depending on the key insertion order.

### 2.7 Internal participation: strictly series

`pump()` (`:724-744`): `if (this.didClose || this.fatalError || this.current) return;` — **one request in flight by process**. The tail is an FIFO array (`:620`, `:691`, `:726`). The following is dispatched only after the previous one (`:878`).

On route A Node *yes* allows multiple open items (mapa) `pending` by id, `bridge.ts:286`), but `dispatcher.py` process `for line in sys.stdin:` strictly in series (`dispatcher.py:361`). The comment `venv-lock.ts:9-11` states that "the persistent dispatcher multiplexes requests by id" — **it's misleading**: multiplex correlation, not execution. In practice it doesn’t matter, because the IA BullMQ pool runs to **in turn 1** (`apps/api/src/jobs/worker.ts:1479`, commented on `env.ts:63-64` and `ai-quota.ts:4`).

---

## 3. Model and VRAM management

### 3.1 The two sidecars do the opposite

**Route A: models DO NOT fall between requests. Only imports are cached.**

This is easy to read badly. `dispatcher.py` preimports heavy bookstores when booting — PIL, mediapipe, numpy, gpu, rembg (`dispatcher.py:191-197`) — with the comment "These imports are the main source of cold-start latency" (`:146-147`). But every request does `exec(code, module_globals)` of the script **from zero** (`:290-294`), and the script builds its session again: `remove_bg.py:223` flame `new_session(model, providers=providers)` in each invocation; `upscale.py` reconstruct the `upsampler` every time; `restore.py:220-223`, `colorize.py:51-55`, `inpaint.py:205-206` they call `safe_onnx_session(...)` in each performance.

I mean,: **the warm-start of route A saves the cost of importing torch/onnx, not the weight loading**. There is no cache of models, there is no LRU, there is no inactivity TTL, there is no limit of coexistence models — because in stationary regime it coexists **zero or one**.

The cleaning is the reverse of that, `_cleanup_after_request()` after **each** request (`dispatcher.py:335-343`, invoked in `:423`):
```python
gc.collect()
import torch
if torch.cuda.is_available():
    torch.cuda.empty_cache()
```
And the recycling to 50 requests (`:332`, `:426-429`) sweep what `gc` not enough.

**Route D: the models YES persist, without eviction, but they are CPU and are tied.**

`OcrRuntime._backend()` memoizes in `self._backends: dict[tuple[str,str], OcrBackend]` (`ocr_runtime.py:1297`, `1313-1321`), and the entrypoint retains the instance between requests (`ocr_runtime_entrypoint.py:198`, `240-251`: `if runtime is None: runtime = runtime_factory()`). The cachea orientation classifier `InferenceSession` in `self._session` (`ocr_runtime.py:722-745`).

**There is no download logic, TTL or memory limit in the runtime OCR.** The limit is structural: maximum 4 backends (`{small,medium} × {unified,korean}`, see the loop `smoke()` in `ocr_runtime.py:1338-1340`) plus orientation, all ONNX on CPU. And the `smoke` plays them all, so in practice **the 5 are loaded from the activation**, not on demand.

Besides, grab yarns: `MAX_ONNX_INTRA_OP_THREADS = 4`, `ONNX_INTER_OP_THREADS = 1` (`ocr_runtime.py:41-42`), applied `sched_getaffinity` (`:192-205`) on `SessionOptions` (`:730-737`).

### 3.2 Memory gates: exist, but are RAM, not VRAM

**There is no VRAM check in the entire repository.** I checked: `grep -rn "vram\|VRAM\|memoryTotal\|gpu_memory\|max_memory"` on `*.ts`/`*.py`/`*.yml` not return **nor a** GPU memory query. `nvidia-smi` is invoked only to obtain the **name** of the GPU (`gpu.py:15-20`), never `--query-gpu=memory.used`.

What there are two RAM gates of the container:

1. `OCR_RUNTIME_MINIMUM_MEMORY_BYTES = 4 GiB` (`runtime-resources.ts:5`), against the `minimumMemoryBytes` **signed** in the index of the artifact (`runtime-index.ts:21`, `290`) through `hasOcrRuntimeMemory` (`runtime-state.ts:222`). Closed failure: if you cannot resolve the limit of the cgroup, return `UNKNOWN_MEMORY_CAPACITY` instead of assuming there's room (`runtime-state.ts:230-232`). The resolution of the cgroup is paranoid: valid `/proc/self/mountinfo`, assembly chains, parent cycles (`runtime-resources.ts:67-198`).
2. `HQ_CPU_MIN_MEMORY_BYTES = 7.5 GiB` for inpainting HQ (`hq-memory-gate.ts:6`), read `/sys/fs/cgroup/memory.max` (`:9-25`). And the comment says just what FileX cares about: *"GPU hosts run it in VRAM, so only CPU inference needs this floor"* (`hq-memory-gate.ts:4-5`) — **on GPU the gate is deactivated without more** (`:32`).

**Translation for FileX: SnapOtter does not manage VRAM at all.** Your strategy against a GPU OOM is reactivated and tool-based: `torch.cuda.empty_cache()` and reintent with tiles 256 (`upscale.py:177-187`, `227-239`), or degrade to CPU if the CUDA session fails (`remove_bg.py:224-231`, `gpu.py:181-200`, `gif_remove_bg.py:207-215`). Node, on his side, alone *classifies* the OOM a posteriori: SIGKILL/exit 137 → `"Process killed (out of memory) -- try a lighter model or smaller image"` (`bridge.ts:123-128`).

It is viable in a container with dedicated GPU. **It is not viable on a Windows desktop shared with Chrome and Discord.**

---

## 4. Why there are two different sidecars

The answer is not "OCR is special." It's just that **are two incompatible models of trust**, and that's the engineering reason FileX should understand before copying anything.

| | Route A (`dispatcher.py`) | Route D (`ocr_runtime_entrypoint.py`) |
|---|---|---|
| Interpreter | shared venv and **mutable**, `PYTHON_VENV_PATH` or `../../../.venv` (`bridge.ts:86`) | interpreter **inside the signed artifact**, `descriptor.runtime.pythonPath` (`runtime-state.ts:51`, `902`) |
| Installation | pip rewrite `site-packages` warm | unchanging tree by generation, verified by SHA-256 and firm Ed25519 |
| Insulation between tools | **none** (`exec()` in the same process, `dispatcher.py:13-20`) | a single family of tasks |
| Reboot | exponential backoff, 5 crashes → permanent shutdown | none; rotation on demand |
| Protocol | `{id, script, args}`, without version | versioned, with validation of envelope |
| GPU | yes, opportunist | **prohibited** (`ocr-runtime-dispatcher.ts:1033`) |

Route A needs `venv-lock.ts` precisely because his venv is mutable: a job he does `dlopen` of `.so` torch/onnxruntime **while pip rewrites them segfaultea the sidecar** (`venv-lock.ts:1-12`). It is a lock readers/writers preferably to the writer and fast path synchronous (`tryAcquireVenvRead`, `:61-65`), taken around each `run()` (`bridge.ts:945-947`).

The D route needs nothing of that: each generation is a different unchanging directory, and replacing the runtime is to publish another generation and drain the previous one `runtime-state.ts` exists to sustain that immutability.

And the reason for both of them to be **outside** node process is the comment already identified in `env.ts:70`: the limit of address space `SUBPROCESS_MEMORY_LIMIT_MB` applies to FFmpeg/Ghostscript/qpdf/LibreOffice but **no** to the sidecar of IA, *"(torch/CUDA reserve huge virtual space)"* (`env.ts:68-70`).

---

## 5. Mistake management

### 5.1 Route D: explicit taxonomy of three classes, decided in Python

`ocr_runtime_entrypoint.py:134-139` it's the heart:
```python
except ValueError as error:        return _failure(request_id, "invalid-request", str(error))
except FileNotFoundError as error: return _failure(request_id, "file-not-found", str(error))
except Exception as error:         return _failure(request_id, "ocr-runtime-failed", str(error))
```
Three stable codes, repeated in `process_request` (`:154-159`):

| Code | Meaning | The process **is still running** |
|---|---|---|
| `invalid-request` | error **input** (Invalid JSON, version of bad protocol, invalid settings, unenabled script) | yes |
| `file-not-found` | the input file does not exist | yes |
| `ocr-runtime-failed` | decision **model/inference** | yes |

The important operational distinction: **a business error returns `ok:false` and the process persists**; a mistake *protocol* node applies that rule: `handleResponseLine` (`:837-879`) rejects the petition with `"Accurate OCR runtime failed (<code>): <message>"` (`:858-864`) and **keep pumping** (`:878`); but yes `parseResponse` flaw, call `terminate()` (`:847-850`), as compared with an unsolicited response (`:838-842`).

An estimated exception: if the **builder** runtime fails (models do not load), responds the error and **returns** with `exit_after_response = True` (`ocr_runtime_entrypoint.py:240-247`, `258-259`). A runtime that can't build your sessions is worth nothing; better die than failing every request.

Translation string for the core:
- Failure **input/model** → `Error("Accurate OCR runtime failed (<code>): <msg>")` (`:861-863`).
- Failure **process** → message `handleClose` with output code, signal and stderr attached (`:914-921`).
- Failure **status** → specific messages: `"is not active"` (`:1013`, `:1248`), `"activation changed before execution"` (`:1024`), `"dispatcher is unavailable"` (`:669`, `:988`), `"dispatcher is <draining|shutdown>"` (`:995`, `:1240`), `"generation is not ready"` (`:985`), `"exceeded 8388608 bytes"` (`:801`).
- **Abortion** → `Error` with `name = "AbortError"` (`:97-101`).

### 5.2 Route A: classification `operational` vs `bug` and drafting of IBS

Much more elaborate on the Node side. `pythonExitError` (`bridge.ts:111-138`) sort by signal and code:

| Status | Class | Message |
|---|---|---|
| `SIGSEGV` / success 139 | `operational` | `"Process crashed (segmentation fault)"` |
| `SIGKILL` / success 137 | `operational` | `"Process killed (out of memory) -- try a lighter model or smaller image"` |
| Another success ≠0 text OOM | `operational` | reason extracted |
| Another success ≠0 | **`bug`** | reason extracted |

The OOM pattern is `/out of memory|failed to allocate|cudaerrormemoryallocation|cublas_status_alloc_failed|bad_alloc/i` (`bridge.ts:98-99`).

Mistakes are wrapped in `SafeError` **not by style but by a specific reason**: the *scrubber* from Sentry API reduces a `Error` to `"Error: Error"` (NODE-24, commented on `bridge.ts:104-109` and `150-156`). Any mistake that should be made to the operator has to be `SafeError`.

Removal of the motive (`extractPythonError`, `bridge.ts:158-196`): try to parsear stdout/stderr like JSON and read `.error`; if not, take the raw output if it doesn't start `Traceback`; and if it's a traceback, you'll have to stay with it **the last significant line** (`:174-186`).

Python side, `sidecar_errors.py` build `{type, message, frames}` (`build_error_envelope`, `:77-83`) where:
- `message` it's just `redact()` (`:45-59`), which replaces URLs, absolute routes, relative keys `uploads|outputs|previews/…`, IPs v4 and v6, emails, user file names, hex ≥16 and literal interlocking long, and truncating to 300 characters.
- `frames` **only retains the frames of the own sidecar directory** and discard the frame `dispatcher.py` so that the traceback starts in the failed script, not in the infrastructure (`:62-74`).

Node picks it up in `extractPythonErrorInfo` (`bridge.ts:204-231`), validating each frame and truncating 20.

**Shipper status errors** (A): `"Python dispatcher exited unexpectedly"` (`:510`), `"Python dispatcher stdin closed unexpectedly"` (`:373`, `:638`), `"Python script timed out"` (`:585`), `"Python script canceled"` (`:242`), `"feature_not_installed"` (`:661`), `"No JSON response from Python script"` (`:1007`).

And there's a valuable architectural warning `bridge.ts:342-346`: `run()` decides to reinvent compared **the exact text of the message** (`bridge.ts:901-903`). Connecting flow control to error strings is debt; FileX should use codes.

### 5.3 Accounting for crashes: distinguishing "I killed him" from "dead died""

`stoppedChildren` is a `WeakSet<ChildProcess>` (`bridge.ts:304`) of children completed **intentionally**. They only count how to crash the closures of children who are not in it (`:384`, `:489-492`, `:515-517`). The comment explains the bug that avoids: a flag of instance (instead of a child) reset by the following spawn would let the `close` of an obsolete child, register a ghost crash and cancel the cool child (`:298-303`). And without this set, `shutdownDispatcher()` — that runs after **each** bundle installation — would exhaust the limit 5 crashes and deactivate the dispatcher forever (`:376-383`).

The brotherly mechanism is the **generation counter**: `this.generation++` in every spawn (`:357-358`), engraved on each request (`:600`), in a way that `close`/`error` late for an obsolete child just touch his own open items (`rejectPendingForGeneration`, `:347-353`; comment `:290-295`). The same concept appears in D as `fingerprint`/`matches()` (`ocr-runtime-dispatcher.ts:648-650`).

---

## 6. Discovery of the interpreter

### 6.1 Route A/B: three-leap heuristic

`getPythonPath()` (`bridge.ts:85-93`), verbatim:
```ts
const venvPath = process.env.PYTHON_VENV_PATH || resolve(__dirname, "../../../.venv");
const venvPython = path.join(venvPath, process.platform === "win32" ? "Scripts/python.exe" : "bin/python3");
return existsSync(venvPython) ? venvPython : process.platform === "win32" ? "python" : "python3";
```
1. `PYTHON_VENV_PATH` or `<repo>/.venv`, with platform dependent layout.
2. If there is no binary, `python`/`python3` of the `PATH`.
3. And if the spawn fails with `ENOENT`, a **second try** with `"python3"` verbatim (`bridge.ts:754-755`), but **only on the ephemeral route** — the persistent dispatcher does not have that re-entry (`:485-505` marks `childFailed = true` before `ENOENT`).

Note: is the only part of Windows conscious code (`Scripts/python.exe`); everything else — flock, `/sys/fs/cgroup`, `dup2`, SIGTERM — is POSIX.

**Units**: they do not discover, they declare. `installed.json` in `<DATA_DIR>/ai/installed.json` it's the record (`feature-status.ts:52`, `185-202`), and the gate is applied **twice**: on Python (`dispatcher.py:239-248` with `TOOL_BUNDLE_MAP`, `:113-128`) and in Node (`feature-gate.ts:56-59` with `SCRIPT_BUNDLE_MAP`, `:13-28`). The duplicate is deliberate: the ephemeral route would step Python gate, so replicate it, with a drift test that keeps the two synchronized maps (`feature-gate.ts:4-12`). Both **they're closed**: a `installed.json` unreadable is read as "nothing installed" (`feature-gate.ts:43-45`, `dispatcher.py:136-137`).

### 6.2 Route D: the interpreter is a signed data, not a search

Here there is no heuristic. The interpreter is an active descriptor field, cryptographically verified before running:

`ActiveRuntimeDescriptor.runtime.pythonPath` is documented as *"Absolute, containment-checked path returned by readActiveRuntime"* (`runtime-state.ts:48-53`).

Full Validation Chain:
1. **Target selection by host**: `selectOcrRuntimeTarget` (`:203-217`) returns `"linux-amd64-cpu-py312"` or `"linux-arm64-cpu-py311"` — and `null` if it's not Linux or if it's no marker `SNAPOTTER_OFFICIAL_CONTAINER=1` (`:211-214`). **Outside the official container, the precise OCR simply does not exist.**
2. **Data collection**: `resolveAiDataDir` (`:219-225`), in order `aiDataDir` → `dataDir/ai` → `$DATA_DIR/ai` → `$AI_DATA_DIR` → `./data/ai`.
3. **Descriptor**: `<aiDataDir>/v3/active/ocr.json`, read and with all the free proof path of symlinks (`inspectActiveRuntime`, `:983-1000`).
4. **Signature**: `verifyRuntimeIndex` validates a signature **Ed25519** about canonical JSON against a trusted key store (`runtime-index.ts:153-212`; `canonicalRuntimeJson` in `:45`; non-reliable key rejection in `:192`).
5. **Memory gate** (§3.2), `runtime-state.ts:230-236`.
6. **Resolution of the path**: `resolveRuntimeFile` (`:554-580`) rejects absolute routes, `\`, empty segments/`.`/`..`, demands low `<v3>/runtimes/ocr/<target>/<generation>` via `isContainedPath`, requires absence of symlinks and that it be a regular file.
7. **Integrity**: the three critical files — `python`, `entrypoint`, `adapter` (`:72`, `:292`) — rehashean SHA-256 (`:910-915`), **like all model files** (`:917-928`) and the full payload tree (`verifyPayloadTree`, `:930-931`).

Only if all that happens is built the descriptor with `pythonPath`/`entrypoint` absolutes (`:955-956`) and `OcrRuntimeManager` can do `spawn(runtime.pythonPath, [runtime.entrypoint])` (`ocr-runtime-dispatcher.ts:638`).

`feature-status.ts` is the one who translates all that into a state of product: `isFeatureInstalled("ocr")` **ignores `installed.json`** and consult the runtime capacity (`:216-218`), with the comment that "an old Paddle entry must not unlock it" (`:1346-1349`). And it makes readable reasons: `"insufficient-memory"`, `"memory-capacity-unknown"`, `"artifact-incompatible"`, `"unsupported-host"` (`:1326-1343`, `:1372-1383`).

### 6.3 Reinforced offline mode

The child's environment forces network isolation, and on route D **twice**: in the `env` spawn (`buildRuntimeEnv`, `ocr-runtime-dispatcher.ts:454-476`: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PIP_NO_INDEX=1`, `NO_PROXY=*`, `SNAPOTTER_NETWORK_DISABLED=1`, `SNAPOTTER_ALLOW_MODEL_DOWNLOAD=0`, `PYTHONNOUSERSITE=1`) and again inside Python **before I import anything** (`configure_offline_environment`, `ocr_runtime_entrypoint.py:23-29`, call in `:170`).

On route A is opt-in: `SNAPOTTER_ALLOW_MODEL_DOWNLOAD` it must be worth it `"1"`/`"true"`, if the offline flags are not strengthened (`bridge.ts:74-80`), and scripts explicitly check if the model is missing before letting the library try to download it (`remove_bg.py:218-223`, `transcribe.py:37-41`).

---

## 7. What to copy in FileX and what to do different

Context that commands: **RTX 3060 of 12 GB with ~3,3 GB already occupied by the desk → ~9 Real, variable and non-exclusive GB.** SnapOtter assumes a Linux container with dedicated GPU. That difference invalidates several of its decisions.

### 7.1 Copy verbatim

1. **A persistent process by JSON line on stdin/stdout, with over versioning.** Copy the contract from route D, not the A: `{protocolVersion, requestId, script, args}` → `{protocolVersion, requestId, ok, result|error{code,message}}` (`ocr-runtime-dispatcher.ts:603-608`, `ocr_runtime_entrypoint.py:84-103`). Validation of envelope with rejection by `requestId` unaligned (`:495-502`) costs 20 lines and removes a whole class of bugs from disincronization.
2. **File system binaries, never by pipe.** The IPC transports routes and adjustments; the sidecar reads and writes on disk (`ocr.ts:220,321`; `remove_bg.py:235,277`). With a tough limit of request (SnapOtter): 64 KB, `ocr-runtime-dispatcher.ts:87`) to make the impossible mistake instead of improbable.
3. **`readline(MAX+1)` + if the oversized plot doesn't end in `\n`** (`ocr_runtime_entrypoint.py:202`, `216-224`). It's the difference between a protocol that recovers and one that poisons.
4. **Replacement by rotation with drainage, not by kill.** Tore the candidate, to pass him a *smoke test real* (inference tied, not a ping), publish it, and only then `beginDrain()` of the previous, who dies when he finishes his last request (`ocr-runtime-dispatcher.ts:1095-1116`; `beginDrain`/`endWhenIdle` in `:701-705`, `:746-756`). It's the only way to recharge a model without aborting ongoing jobs.
5. **Generation / fingerprint counter on each request.** Without him, the `close` late for a dead process corrupts the new process open items — the bug is explained in `bridge.ts:290-303`.
6. **Distinguish "I killed him" from "dead""** with a `WeakSet` by son, not with a flag of authority (`bridge.ts:298-304`). And not counting your own reboots as crash: in FileX there will be many (model change, VRAM pressure, hot recharge).
7. **Exponential backoff with ceiling**, route A: window 60 s, 5 crashes, `1000 * 2^(n-1)` ms, counter to zero when receiving `ready` (`bridge.ts:262-264`, `316-338`, `413`). Route D **he doesn't have this and it's his worst lack** — don't replenish it by default.
8. **`env` built from zero, not inherited** (`bridge.ts:38-82`, `ocr-runtime-dispatcher.ts:454-476`). Especially in a MCP, where the parent process can carry customer credentials.
9. **PII writing in error messages and frames only of the code itself** (`sidecar_errors.py:45-74`). FileX processes user files: routes and names go on each traceback.
10. **Global Deadline Shared Instead of Timeout By Stage** (`ocr-runtime-dispatcher.ts:551-593`, `1244`). Waiting for a cold start should consume the caller's budget.

### 7.2 Make different — the critical

**(a) VRAM explicit budget. SnapOtter has none and must be built.**

Verified: zero GPU memory queries in the repo; `nvidia-smi` only used for the name (`gpu.py:15-20`). Its gates are of RAM of the cgroup (`runtime-resources.ts:5`, `hq-memory-gate.ts:6`) and on GPU the gate simply deactivates (`hq-memory-gate.ts:32`). Your response to the OOM is reactive: `empty_cache()` + I'm re-intento with tile 256 (`upscale.py:177-187`), or degrad to CPU (`gpu.py:181-200`).

With ~9 Non-exclusive GB Needs the opposite: **admission before loading**. Consult real free VRAM (`nvidia-smi --query-gpu=memory.used,memory.total` or NVML), maintain a stated cost by model, and **reject or evict before attempting to load**. Reserve a security mattress — the user's desk claims VRAM unannounced, and whoever loses on a Windows OOM can be Chrome, not you.

**(b) Registration of models with LRU + TTL inactivity. SnapOtter has none of the two.**

Verified: `dispatcher.py` no cachea models between requests (recharge on each `exec`, `:290-294`) and `ocr_runtime.py` without eviction (`:1313-1321`) 'Cause they're 5 ONNX sessions on CPU. None of the two policies serve FileX: the first waste the warm-start (which is *the* metric of a MCP) and the second overflow 9 GB as soon as Whisper large-v3 coexists (~3 GB in fp16), an OCR on GPU and an upscaler.

What is needed: a cache of models with key, LRU tied by **bytes de VRAM** (not by number of models), inactivity TTL to return VRAM when the user stops working, and forced eviction before pressure. The download should be real: release the reference, `gc.collect()`, `torch.cuda.empty_cache()` — `dispatcher.py:335-343` gives the recipe, only SnapOtter executes it *after each request* instead of *under pressure*.

**(c) Conteo recycling (50 requests, `dispatcher.py:332`) it's a run-off patch, not a policy.** If you measure the use of VRAM you can replace it with a real condition: recycle when the resident memory exceeds a threshold. A half-time reboot destroys the warm-start that justified the entire sidecar.

**(d) Non-replication `exec()` in the same process space.** `dispatcher.py:13-20` admits that there is no isolation between scripts and that the security border is an allowlist. That forces stdout to capture by `dup2` + drenade thread (`:253-278`), a global compatibility shim for basicsr/torchvision (`:161-189`), and to have a segfault in a tool take forward all the others. **Import modules with typical functions and returns structures**, no `exec` with `sys.argv` patched.

**(e) Progress with `requestId`, by stdout.** SnapOtter had to choose: route A has progress but no reliable correlation (`bridge.ts:420-427` to share the event *all* the open items of that generation), and the path D has strict correlation and that is why **rule out stderr** (`ocr-runtime-dispatcher.ts:853-857`). For a watcher and a MCP you need both: put the progress events in the stdout itself with your `requestId` and a type of discrimination.

**f) Error codes, not string comparison.** `bridge.ts:901-903` decide if to continue comparing `err.message` with two exact verbatims, and the commentary `:344-346` he says that we have to keep them verbatim `error.code` (`ocr_runtime_entrypoint.py:134-139`). Copy D.

**(g) Windows is a first citizen, and that breaks down half implementation.** The only conscious point of Windows is `Scripts/python.exe` (`bridge.ts:90`). They don't serve on Windows: `flock` (`ocr-runtime-dispatcher.ts:298-332`), `/sys/fs/cgroup` (`runtime-resources.ts:7-11`, `hq-memory-gate.ts:10`), `os.dup2` on pipes (`dispatcher.py:253-278`), `SIGTERM`/`SIGKILL` (`:778`, `:785`), `sched_getaffinity` (`ocr_runtime.py:193`), mode `0o2770`/`0o660` (`:92-93`), and `selectOcrRuntimeTarget` returns `null` outside Linux (`runtime-state.ts:211`). For local generation lease, a lockfile with PID+lacquer and process vitality validation is sufficient; the flock is for multiple API replicas on a shared volume, a problem FileX does not have.

**(h) Do not copy the Ed25519 signature device or complete tree verification.** `runtime-index.ts:153-212` and `runtime-state.ts:900-931` (rehash SHA-256 of interpreter, entrypoint, adapter, each model and all payload in **each** descriptor reading) exist because SnapOtter distributes signed devices to third-party self-hosted installations. FileX runs local. A hash of the model file when installing is provided; rehashearing a model tree on each activation costs seconds of I/O for nothing.

**(i) Yes, I copy two ideas of that cheap and valuable appliances:** the **fingerprint canon** to decide to reuse the process (`ocr-runtime-dispatcher.ts:113-121`, `140-147`) and the **closed** of the resource gates — if you can't determine the available memory, say "unknown capacity" and deny, don't assume there is room (`runtime-state.ts:230-232`, `feature-status.ts:1379-1381`). With VRAM shared with the desk, that discipline is exactly what prevents the user from dropping.

**(j) Your resignation is your advantage, confirmed in the code.** `validateReadinessResult` **raises an exception** if the runtime OCR reports any `device` different from `"cpu"` (`ocr-runtime-dispatcher.ts:1033`), and `_read_provider` rejects any provider that is not exactly `["CPUExecutionProvider"]` (`ocr_runtime.py:1305-1311`), with layered threads 4 (`:41-42`). Transcript with `faster-whisper-small` fixed (`transcribe.py:35`). It is not forgetfulness: it is reproducibility purchased with speed 9 GB of VRAM, OCR on GPU and whisper `large-v3` in fp16 are real differentiation — **but only if (a) and (b) exist first**, because loading both at once without VRAM budget is exactly how you reach the OOM that SnapOtter avoids waiving.

### 7.3 Suggested Architecture for FileX (synthesis)

**A single persistent steel**, snapOtter fork comes from having a shared mutable venv (which you need) `venv-lock.ts`, `bridge.ts:940-947`) compared with a signed unchanging runtime. If FileX installs its dependencies in an unchanging way by environment, that reason disappears and with it all the locks appliance.

- **Protocol**: NDJSON versioned D, with progress events linked to stdout and stable error codes.
- **Concurrence**: series inside the sidecar (like both, `ocr-runtime-dispatcher.ts:724-726` and `dispatcher.py:361`), with the queue at Node/Python core. Under shared VRAM, running two models at once is how you reach the OOM.
- **Cycle of life**: lazy start on the first request (such as D), rotation with drainage for hot recharge, backoff with ceiling (of A), reboot by measured memory pressure instead of by fixed count.
- **Models**: LRU cache tied by VRAM + TTL inactivity bytes + eviction under pressure. **It's the piece that SnapOtter doesn't have and that FileX can't not have.**
- **Fallback ephemeral**: consérve (`bridge.ts:896-919`). It is cheap and converts a fallen sidecar into performance degradation instead of indisposability — just what a MCP server needs.

---

### Appendix: Not Verified

- I haven't found **none** mechanism to download models by inactivity, TTL or limit of coexistence on either of the two routes. The search covered `unload|lru_cache|_MODEL_CACHE|OrderedDict|maxsize|empty_cache|del model|gc.collect` on `packages/ai/python/*.py` and `vram|VRAM|nvidia-smi|memoryTotal|gpu_memory|max_memory|GPU_MEMORY` I affirm his absence; if he existed under another name, I have not located him.
- I haven't read `install_runtime.py` (3390 lines) or `install_feature.py` (1526), the artifacts, the affirmations of the *contents* of generation (that the interpreter goes inside the artifact) are supported by the consumer — `descriptor.runtime.pythonPath` content `<v3>/runtimes/ocr/<target>/<generation>` (`runtime-state.ts:902`, `554-580`) — not in the producer.
- `docker/feature-manifest.json` there is no checkout (my grep didn't return anything), so sizes and `minimumMemoryBytes` by bundle `feature-status.ts:1305-1311` I couldn't inspect them.
- Recommendations §7.2 ((a), (b) and (g) are my criteria applied to restriction 9 GB, no decisions present in SnapOtter.
