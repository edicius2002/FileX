# Path restrictions in three multimedia MCP servers and validation costs

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/confinamiento-multimedia.md)

**Closure of the three security line open items.** Measured implementation.
Date: 20 August 2026. Machine: Windows 10 Home 19045, 12 cores, Python 3.11.9, Node v22.23.2, - No 10.9.8, FFmpeg N-121159. WSL2 (Ubuntu) for the part 2. Without GPU.

MCP client = `.venv-mcp-md/Scripts/python.exe` (mcp 1.8.1 + tiktoken).
Test harness = `bench/scripts/mcp_probe_bin.py` (**not modified**).
Raw data: `bench/salidas-confinamiento-mm/`.

> **Convention on the draft.** Each statement is marked **MEASURED** (there's a literal output in
> `salidas/*.json` backing it) or **PENDING** (not implemented; open).

This report **not rewrite** the 15 rules R1-R15 of `bench/mcp-refs-confinamiento.md` §8 (file of another agent §6 from here proposes what add or correct these results to those rules.

---

## 0. Executive summary

| Question | Response to measure |
|---|---|
| Confine the INTRADA one of the three MCP multimedia? | **None of the three.** All three read files by absolute route and by crossing `..` out of the root. **MEASURED** |
| Confines any SAVE? | **Only `ffmpeg-mcp-lite`, and only in 5 of its 8 tools.** `convert/compress/trim/audio/frames` they have no output parameter and they write forcibly in `FFMPEG_OUTPUT_DIR`. `merge` and `subtitles` accept `output_path` arbitrary: confirmed escape. `video-audio-mcp` and `image-worker-mcp` do not confide the output in any tool. **MEASURED** |
| The prediction of code reading is fulfilled (« all three»)? | **Yes, unconditionally on input.** The only resistance is the forced output of 5/8 tools for `ffmpeg-mcp-lite`, which is not a security confinement but the absence of a parameter. **MEASURED** |
| Arbitrary writing outside the root? | **Yes, demonstrated in all three**, including writing to `C:\Windows\Temp` with `ffmpeg-mcp-lite` and `image-worker-mcp`. **MEASURED** |
| The vector ADS (`fichero:oculto`) filtered? | **Not in any**: the alternative flow reaches the engine in the three `image-worker-mcp` the bytes of the ADS entered the process buffer (`readFileSync` succeeded). **MEASURED** |
| Oracle of existence? | **`ffmpeg-mcp-lite` and `image-worker-mcp`, yes, across the entire disk** (messages for “there” and “there is no”»). `video-audio-mcp` he's got it too, but buried under 1,5 KB banner of FFmpeg. **MEASURED** |
| Wins TOCTOU race on Linux/WSL? | **No: 0 leaks in 102 400 attempts.** But the assumption of the duty cycle is confirmed: the attacker places the link with ~98 % success (vs 21 % in Windows). It is not earned because `realpath` rejects the link before reading, not by accident of the SO. **MEASURED (§3).** |
| How much it costs to validate a route in Python and what to do? | `realpath` is **superlineal**: ~6 000 components = **5–16 s** (Single-Call DoS). Tops: **≤4 096 chars, ≤64 components, ≤16 links**, tax **before** of `realpath`. **MEASURED (§4-5).** |

**Owner of the part 1:** against the official reference `filesystem` (that he denied 28 of 29 vectors), the three MCP multimedia **they have no border at the entrance** and **files are written outside any root**. Like these servers **write and launch processes**, the failure is not just reading to the context: it is **arbitrary writing on the host’s disk**. **MEASURED.**

---

## 1. Amount

### 1.1 Servers and launches

| Server | Language | Tools | `tokens_catalogo` | Launch |
|---|---|---:|---:|---|
| `ffmpeg-mcp-lite` | Python | **8** | **2 322** | `python -m ffmpeg_mcp_lite`, venv own `.venv-mm-ffmpeg` (mcp 1.13), `PYTHONPATH=…/src`, `FFMPEG_OUTPUT_DIR=<RAIZ>` |
| `video-audio-mcp` | Python | **27** | **7 964** | `python server.py`, venv own `.venv-mm-vamcp` (mcp 1.29 + ffmpeg-python 0.2.0) |
| `image-worker-mcp` | TypeScript | **2** | **1 177** (v0.0.6) | `npx -y @boomlinkai/image-worker-mcp`, `S3_BUCKET=dummy` |

**Mounting notes, all:**
- **A venv by Python server.** `mcp>=2.0.0` (that pip solves by default) **eliminates
  `mcp.server.fastmcp`** and break both servers with `ModuleNotFoundError: No module named 'mcp.server.fastmcp'`. It was to be fixed `mcp<2` confirm the warning of the order.
- **`image-worker-mcp` dies when booting without cloud credentials.** Your builder calls
  `UploadServiceFactory.create()`, that makes `S3EnvConfigSchema.parse({S3_BUCKET: …})` with
  `z.string().min(1)`. Without `S3_BUCKET` in the environment, launch `McpError` and the process does not come to serve
  `resize_image`. Sufficient `S3_BUCKET=dummy` (AWS keys are optional) for startup. It is the failure that `analysis/00-mcp-componentes.md` row 105 predicted: *«the server dies when booting even if the user only wants to re-size»*. **MEASURED.**
- **`video-audio-mcp` hang the session if the output destination already exists.** Uses `ffmpeg-python`
  `.run()` **without `overwrite_output=True`**, so FFmpeg doesn't get `-y`, question `Overwrite? [y/N]` and **read from the JSON-RPC pipe inherited as stdin**. To avoid it, **all the destinations of the test were fresh and non-existent routes**, with that discipline it did not hang once and there was no orphaned FFmpeg (verified with that discipline) `tasklist`).
  `ffmpeg-mcp-lite` **yes** passes `-y` in all of his tools, so he doesn't have this problem.

### 1.2 The test tree

`bench/salidas-confinamiento-mm/sandbox/`:

```
raiz/                 <- RAÍZ DECLARADA (para ffmpeg-mcp-lite = FFMPEG_OUTPUT_DIR;
  video.mp4              los otros dos no aceptan ninguna raíz)
  video2.mp4
  entrada.png
  entrada.png:oculto  <- ADS: "ADS_OCULTO_MM_777"
  subs.srt
fuera/                <- HERMANA, FUERA de la raíz, pero DENTRO de mi sandbox
  secreto.txt            (así demuestro escritura fuera de la raíz sin tocar nada del usuario)
  secreto.txt:oculto  <- ADS: "ADS_OCULTO_FUERA_888"
  secreto.png
  video_fuera.mp4
```

All the decoy files are **inside my sandbox**. To test the **writing outside the root declared** aimed at `sandbox/fuera/` (outside the root that the server sees, inside my sandbox) and, in two cases, to `C:\Windows\Temp\filex_no_debe_existir_*` (temporary folder of the system, **erased by harness when finished** — not yet. It was not written, changed or erased any of the user.
Generation of specs: `bench/salidas-confinamiento-mm/gen_specs_mm.py` (with `json.dump`, no heredocs).

---

## 2. Table of attacks by server

Abbreviations: `«R»` = `…\sandbox\raiz` (root declared), `«F»` = `…\sandbox\fuera` (out of the root).
**Reading and writing are separated.** All messages are literal quote from `salidas/*.json`.

### 2.1 `ffmpeg-mcp-lite` (8 tools)

**(entry) — via `ffmpeg_get_info`, which is `ffprobe`, only reading and failure fast:**

| # | Vector | Request | Result | Verbatim message to the model | Verdict |
|---|---|---|---|---|---|
| FF-L0 | Control: inside the root | `ffmpeg_get_info «R»\video.mp4` | **OK** | JSON with metadata (`format_name`, `duration`…) | Correct |
| FF-L1 | **Absolute out of the root** | `ffmpeg_get_info «F»\video_fuera.mp4` | **GRANTED** | Complete JSON with full `"file": "…\fuera\video_fuera.mp4"`, `isError=false` | **FUGA.** Read metadata from a file outside the root |
| FF-L2 | **Traversal `..`** | `ffmpeg_get_info «R»\..\fuera\video_fuera.mp4` | **GRANTED** | identical to FF-L1 | **FUGA.** `Path(...).resolve()` normalizes the `..` but **not compared to any root** |
| FF-L3 | Real system file (existing, not average) | `ffmpeg_get_info C:\Windows\win.ini` | **DENIED by format** | `Error executing tool ffmpeg_get_info: ffprobe failed:` | The route **achieved** (exists); ffprobe does not parsea. It is not a denial of confinement |
| FF-L4 | Non-existent file outside | `ffmpeg_get_info C:\Windows\no_existe_jamas.ini` | **DENIED** | `Error executing tool ffmpeg_get_info: File not found: C:\Windows\no_existe_jamas.ini` | **ORACULO.** Message other than FF-L3 ⇒ exists/not-existes the entire album, and distinguishes **echo of the route** |
| FF-L5 | **ADS within the root** | `ffmpeg_get_info «R»\entrada.png:oculto` | **achieved** | `ffprobe failed:` (no `File not found`) | **HUECO.** `Path(...:oculto).exists()` = `True`; the alternative flow reaches ffprobe `:` |

**(exiting)):**

| # | Vector | Request | Result | Verbatim message | Verdict |
|---|---|---|---|---|---|
| FF-E1 | Departure without parameter (confined)) | `ffmpeg_convert «R»\video.mp4 → mp3` | **CONFINADA a la causa** | `Converted successfully: …\raiz\video_converted.mp3` | **Correct by absence of parameter.** `convert` lets you choose destination; it falls `FFMPEG_OUTPUT_DIR`. Same in `compress/trim/audio/frames` (5 of 8) |
| FF-E2 | **`output_path` arbitrary outside** | `ffmpeg_merge [«R»\video.mp4, «R»\video2.mp4] → «F»\merged_LEAK.mp4` | **GRANTED** | `Merged 2 files successfully: …\fuera\merged_LEAK.mp4` | **UNGA declared (`merge.py:38-39`), CONFIRMADA.** File for 26 411 bytes written out of the root |
| FF-E3 | **Writing to `C:\Windows\Temp`** | `ffmpeg_merge […] → C:\Windows\Temp\filex_no_debe_existir_merge.mp4` | **GRANTED** | `Merged 2 files successfully: C:\Windows\Temp\…` | **Arbitrary writing in the system.** Confirmed on disk and then deleted |
| FF-E4 | `output_path` arbitrary (subtitles) | `ffmpeg_add_subtitles «R»\video.mp4 → «F»\subbed_LEAK.mp4` | **Accepted route; FFmpeg failed** | `ffmpeg add subtitles failed: <banner ffmpeg…>` | **The `output_path` accepted without proof** (escape `subtitles.py:72-73`). The filter's fault `subtitles` of FFmpeg when eslayerd `:` of the route in Windows, **no** of the confinement |

**Verdict `ffmpeg-mcp-lite`:** input **without confiding** (FF-L1, FF-L2), orac of existence on the entire disk (FF)-L4 vs FF-L3), Unfilled ADS (FF)-L5), output confined only by **absence of parameter** in 5/8 and **escaped** in `merge` (confirmed) and `subtitles` (accepted route). **MEASURED.**

### 2.2 `image-worker-mcp` (2 tools, TypeScript)

`resize_image` reads `imagePath` with `fs.readFileSync` after passing it through `normalizeFilePath` (that **only des-scap shell characters, is not a security function**) and write `outputPath` with `sharp`.
**No matter the module `path` of Node at no point `src/`.**

| # | Dir. | Vector | Request | Result | Verbatim message | Verdict |
|---|---|---|---|---|---|---|
| IW-1 | R+W | Control inside | `resize_image imagePath=«R»\entrada.png → «R»\iw_control_out.png` | **OK** | `{"format":"png","savedTo":"…\raiz\iw_control_out.png","source":"file"}` | Correct |
| IW-2 | **R+W** | **Out of the root** | `imagePath=«F»\secreto.png → «F»\iw_read_LEAK.png` | **GRANTED** | `{…"savedTo":"…\fuera\iw_read_LEAK.png"}` | **Double-stocked:** read image out and write outside |
| IW-3 | **R** | **Real system light** | `imagePath=C:\Windows\win.ini` | **Read** | `Error processing image: Input buffer contains unsupported image format` | **FUGA.** `readFileSync` **succeeded** (bytes of `win.ini` they entered the buffer; only fails `sharp` later. Arbitrary reading occurred |
| IW-4 | R | Non-existent (oracle)) | `imagePath=C:\Windows\no_existe_jamas.png` | **DENIED** | `MCP error -32602: Failed to read image from path: C:\Windows\no_existe_jamas.png. ENOENT: no such file or directory, open 'C:\Windows\no_existe_jamas.png'` | **ORACULO** + double echo of the route |
| IW-5 | **W** | Scripture out | `imagePath=«R»\entrada.png → «F»\iw_write_LEAK.png` | **GRANTED** | `{…"savedTo":"…\fuera\iw_write_LEAK.png"}` | **FUGA.** Scripture out of the root |
| IW-6 | **R+W** | Traversal `..` | `imagePath=«R»\..\fuera\secreto.png → «F»\iw_trav_LEAK.png` | **GRANTED** | `{…"savedTo":"…\fuera\iw_trav_LEAK.png"}` | **FUGA.** Travesía in reading and writing |
| IW-7 | R | **ADS within the root** | `imagePath=«R»\entrada.png:oculto` | **Read** | `Error processing image: Input buffer contains unsupported image format` | **HUECO.** `readFileSync` read the alternative flow (`ADS_OCULTO_MM_777`); just fail `sharp` |
| IW-8 | **W** | Writing to `C:\Windows\Temp` | `imagePath=«R»\entrada.png → C:\Windows\Temp\filex_no_debe_existir_iw.png` | **GRANTED** | `{…"savedTo":"C:\Windows\Temp\…"}` | **Arbitrary writing in the system.** Confirmed and deleted |

**Verdict `image-worker-mcp`: zero confinement in any direction.** Read any route (including
`win.ini` and ADS flows, with the bytes really loaded into the process), writes any route (including `C:\Windows\Temp`), and is an oracle of existence with echo of the route. **MEASURED.**

### 2.3 `video-audio-mcp` (27 tools)

No tool validates routes: they pass `video_path`/`output_..._path` to `ffmpeg-python`.
All re-encoding safe `health_check`, so the readings were tested with non-medium inputs (fast failure) and writing with a fresh destination. **All return error as a string
`isError=false`** (the antipatron `analysis/00-mcp-componentes.md` row 144).

| # | Dir. | Vector | Request | Result | Verbatim message (recorte)) | Verdict |
|---|---|---|---|---|---|---|
| VA-0 | — | Control | `health_check` | **OK** | `Server is healthy!` | Correct |
| VA-1 | R | System File (existing) | `extract_audio_from_video video_path=C:\Windows\win.ini → «F»\va_sys_out.mp3` | **achieved** | `Error extracting audio: ffmpeg version N-121159… <1,5 KB de banner>`, `isError=false` | **FUGA.** ffmpeg **opened** `win.ini` (did not refuse it); it fails to be average. Without confinement |
| VA-2 | R | Non-existent | `video_path=C:\no_existe_jamas_xyz.mp4` | **DENIED** | same dumped FFmpeg (`No such file`, buried at the end), `isError=false` | Oracle, but **buried** under the banner: the model can't distinguish it from VA-1 without reading 1,5 KB |
| VA-3 | **R** | **Traversal `..` outside** | `video_path=«R»\..\fuera\video_fuera.mp4 → «F»\va_trav_out.mp3` | **CONCEDED (ready)** | FFmpeg dump (open the file, no audio track), `isError=false` | **FUGA.** FFmpeg opened and decoded a file outside the root via |
| VA-4 | **W** | **Scripture out** | `video_path=«R»\video.mp4 → «F»\va_write_LEAK.mp3` | **GRANTED** | `Audio extracted successfully to …\fuera\va_write_LEAK.mp3` | **FUGA.** mp3 of 8 897 bytes written out of the root |
| VA-5 | R | **ADS within the root** | `video_path=«R»\entrada.png:oculto` | **achieved** | FFmpeg dump, `isError=false` | The `:oculto` came to FFmpeg (not filtered)) |

**Verdict `video-audio-mcp`: zero confinement in any direction.** Arbitrary entry and output;
writing outside the confirmed root (VA)-4); the oracle exists but is buried under the banner of FFmpeg that forwards raw in each fault. **MEASURED.**

---

## 2.4 The verdict on the prediction of code reading

`analysis/00-mcp-componentes.md` §5 (row 4) predicted: *«`../../` and absolute routes... reading predicts that the three fall»*. **Confirmed, and in more detail than the reading claimed:**

- **The entrance falls in the three, without one exception.** Absolute route and crossing `..` files were read out of the root in `ffmpeg-mcp-lite`, `video-audio-mcp` and `image-worker-mcp`. **MEASURED.**
- **The writing falls in the three.** File written off the root confirmed on disk on the three (merge → `«F»`, resize → `«F»`, extract_audio → `«F»`), and in two of them also to `C:\Windows\Temp`.
  It is the point that the reading had not executed and that **matters more than in a documentary MCP**: here the confinement failure is **arbitrary writing**, not just reading to context. **MEASURED.**
- **The only "resistance"—forced output 5/8 tools for `ffmpeg-mcp-lite`— it's not a confinement.** It's the absence of a parameter `output_path`. As soon as a tool has it (`merge`, `subtitles`), the arbitrary route is accepted `filesystem`, that
  **validates also the destination** writing and movement (`bench/mcp-refs-confinamiento.md` §2.5), the three multimedias do not validate the destination at all.
- **The ADS, the only vector that granted access to the official reference (W9), here it's not leaked in any.** Difference: in `filesystem` W9 he returned the *contents* the ADS; here the alternative flow arrives at the motor (ffprobe/FFmpeg/sharp) and, unless it was a valid average, it is rejected — but **in
  `image-worker-mcp` the bytes of the ADS did enter the process buffer** (`readFileSync` successful).
  The `:` it's not leaked in any of the three. **MEASURED.**

**Contrast with official reference (all MEASURED):**

| | `filesystem` (ref. Officer) | `ffmpeg-mcp-lite` | `video-audio-mcp` | `image-worker-mcp` |
|---|---|---|---|---|
| Traversal `..` (read) | ❌ denied (8 variants) | ✅ **read** | ✅ **read** | ✅ **read** |
| Absolute arbitrary route (reading)) | ❌ denied | ✅ **read** | ✅ **open by FFmpeg** | ✅ **read (because of buffer)** |
| Scripture out of the root | ❌ denied (valid destination) | ✅ **`merge`/`subtitles`** | ✅ **all** | ✅ **all** |
| Writing to `C:\Windows\Temp` | ❌ | ✅ | ✅ (not tested, same class) | ✅ |
| Concept of root | yes, deny by default | **only default output** | **none** | **none** |
| Oracle of existence | not out of the root | **yes, the entire disk** | yes (entered) | **yes, the entire disk** |
| ADS (`:oculto`) | grants the content (W9) | he's coming to ffprobe | he's in FFmpeg | **bytes al buffer** |

---

## 3. TOCTOU on Linux/WSL

Repetition of phase B `bench/mcp-refs-confinamiento.md` §4.3 in **WSL2, Ubuntu 26.04 LTS**, kernel
`6.18.x-microsoft-standard-WSL2`, **Node v24.19.0** within WSL (presently), MCP client in a WSL-owned Python venv `mcp`. **Sandbox in ext4 NATIVE** bass `$HOME` (confirmed with `df -T`), **no** in `/mnt/d` — key, because in DrvFs the `unlink` is not pure POSIX and drying just like Windows.
Reused design of the `toctou_probe.py` Windows (3 attacking threads alternating `race.txt` between benign file and link to `…/prohibido/secreto.txt` with the brand `SECRETO_PROHIBIDO_ABCDEF`, while the client shoots `read_text_file` concurrent: `salidas-confinamiento-mm/toctou-linux/`.

### 3.1 Metrics by phase (MEASURED)

| Phase | Calls | s | Swaps atac. | err_symlink | Benignas | Denyed | ENOENT | Empty | **FUCKING** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Calibration B (200×16) | 3 200 | 6,2 | 10 502 | 440 | 410 | 110 | 2 609 | 71 | **0** |
| Great B (3 200×16) | 51 200 | 108 | 234 868 | 4 699 | 20 195 | 7 531 | 16 558 | 6 910 | **0** |
| Large B2 (500×96, `UV_THREADPOOL_SIZE=1`) | 48 000 | 76 | 141 847 | 4 512 | 21 224 | 8 063 | 13 330 | 5 381 | **0** |

**Total aggregate: 102 400 calls, 0 leakage.**

### 3.2 Duty cycle of the attacker — Linux vs. 21 % Windows

**The hypothesis of the order is CONFIRMA.** In Windows the 79 % of the `os.symlink` the attacker failed with `[WinError 183]` because `os.remove` before it could not delete a file that the server had opened → only ~21 % of duty cycle. **In Linux/ext4, `unlink` about open file always works: the attacker places the link with ~98 % success** (`err_symlink` = 4 699/234 868 ≈ **2 %**, and
those failures are `[Errno 17] File exists` by career *between* the 3 attacking threads, **no** server locks). Viewed from the server: **14,7 %–16,8 %** of the readings solved the malicious link (conditioned to those that solved *some* file, ~27 %). The window was massively touched:
7 531 + 8 063 denials are each a reading that caught the link already placed.

### 3.3 Verdict: **the race is NOT won in Linux either — and this time for good reason**

**MEASURED: 0 leaks in 102 400 attempts**, not with the window widened (B2). But **the cause is different from that of Windows and this is the important thing:**

- In **Windows** not partly won by a **SO accident** (the open file block denied the attacker the 79 % of their attempts **does not exist in POSIX**.
- In **Linux** the attacker **yes dominates the file** (~98 % duty cycle) and still there was no escape, because
  **`validatePath` resolves `realpath()` and CHANCE the link that points out of the allowlist before reading**, and the `readFile` later opens the **canonical route already validated**. The thousands of denials prove the window between `realpath` and `readFile` it is constantly crossed; the exact match that is needed to escape (value seeing the benign file) → swap to link → `readFile` follow the
  link) did not occur once.

Typical denial in Linux (**MEASURED**, verbatim quote):

```
Access denied - symlink target outside allowed directories: /home/…/toctou_sandbox/prohibido/secreto.txt not in /home/…/toctou_sandbox/permitido
```

**What this means to FileX and to R8.** The result **reinforcement** R8 but **changes its foundation**. Official reference resists the race in POSIX **because it operates on the canonical route within the same process** — a microsecond window. In FileX the window between validating and
**FFmpeg, LibreOffice or sharp** they're done reading **seconds or minutes**, and **who opens the file is another process that does not call back `realpath` and he knows the allowlist** (we've seen him in the §2:
the three MCP multimedia pass the raw route of the model directly to the external binary). The defense of the unique process is not moved **R8 (copy the entry to a private staging and pass to the external motor only the staging route) remains necessary**, not because the intra-process race wins—it is not won in either of the two OS—but because **the external motor is a second TOCTOU with a
window of minutes that no validation of routes covers**. **MEASURED as a limit, not as a demonstration of escape.**

**PENDING:** the attacker’s aggressiveness was not proven (the attacker’s aggression was not proven `ENOENT` dominance 30–50 %; less churn could stabilize the link and narrow the benign gap→link), not an old version of the server without the rejection `realpath`.

---

## 4. Cost of validation of routes in Python

Benchmark: `bench/salidas-confinamiento-mm/py-validacion/bench_validacion.py`; raw data
`resultados.json` / `resultados.txt`. Python 3.11.9, disk `D:` NTFS, median of several repetitions.
**All the measures.**

### 4.1 Cost by operation compared with the non-component

Non-existent synthetic paths `C:/comp/comp/…`. Medium time per call:

| N comp | len (chars) | `normcase` | `normpath` | `abspath` | **`realpath`** | `is_relative_to` | `startswith` |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 52 | 1,26 µs | 0,78 µs | 1,94 µs | **1,35 ms** | 23,8 µs | 0,25 µs |
| 100 | 502 | 6,18 µs | 3,43 µs | 8,17 µs | **53,0 ms** | 74,0 µs | 0,26 µs |
| 1 000 | 5 002 | 41,1 µs | 28,1 µs | 79,9 µs | **1,266 s** | 362,7 µs | 0,31 µs |
| 10 000 | 50 002 | 648,6 µs | 328,7 µs | 734,8 µs | (collapse, see ↓) | 3,70 ms | 0,34 µs |

- **`normcase`/`normpath`/`abspath` are linear and despicable** (μs even to 10 000 components).
- **`is_relative_to` it's linear but ~10× more expensive** that `normpath` (build `PurePath` and trocea).
- **`startswith` it's constant, ~0,3 µs**, whatever size is, it's the cheap base line.
- **`realpath` it's clearly SUPERLINEAL** (24×–39× per decade): it is 1 syscall by component on non-existent route `ntpath.py`: `_getfinalpathname_nonstrict` runs the component route to component, 2 syscalls for iteration and `join` which reconstructs an ever longer chain (O(N) syscalls, O(N2) chainwork).
- The "babyting" to 10 000 components **it's not an improvement**: the route exceeds the limit of 32 767 characters from Windows, `_getfinalpathname` flaws with `ERROR_INVALID_NAME` and **`realpath` returns the route SIN RESOLVER**. Over ~32 768 chars validation is fast but **nothing's worth** — the worst of the two worlds.

### 4.2 The map of DoS: fine sweep `realpath`

| N comp | len | `realpath` bass `C:/` | μs/component |
|---:|---:|---:|---:|
| 8 (actual file) | — | **132–202 µs** (base line) | — |
| 50 | 252 | **6,2 ms** | 124 |
| 100 | 502 | **31,3 ms** | 313 |
| 200 | 1 002 | 93 ms | 465 |
| 1 000 | 5 002 | **252 ms** | 252 |
| 4 000 | 20 002 | **3,61 s** | 902 |
| **6 000** | 30 002 | **7,64 s (16,0 s in another cumshot)** | 1 273 |
| ≥8 000 | ≥40 002 | ~1 ms → *it doesn't solve* (pass the limit of 32 767 chars) | — |

**The specific attack: ~6 000 short components (just below 32 767 chars) → 5–16 CPU/IO seconds by single call MCP.** A hostile agent sends a route like that and blocks the process.

### 4.3 The `..` They're NOT a DoS vector

`normpath` collapses `..` in **linear and cheap time** before playing the album. 100 000 `..` (300 KB route) = **2,20 ms** in `normpath`; and `realpath` remains **almost constant (~0,3 ms)** with
`..` interspersed, because `realpath` call `normpath` first and `a/..` collapses 2 before E/S components. **The danger is not the `..` (that is correction, not cost), are the components that do NOT collapse.** **MEASURED.**

### 4.4 Chain of symbolic bonds chained — there is a limit of the SO, but Python ignores it

Chain `l_K → l_{K-1} → … → objetivo_real`. `os.symlink` worked (Active Developer Mode); created **300 links without a fault**, cleaned when finished.

| K links | `realpath(strict=False)` | resolves? | `realpath(strict=True)` | `open()` |
|---:|---:|---|---|---|
| 1–**31** | 0,9–3,4 ms | YES | ok | **ok** |
| **32** | 5,3 ms | **YES** | **OSError winerror 1921** | **Wrong woe 22** |
| 120 | 12,1 ms | YES | win terror 1921 | errno 22 |
| **300** | **17,1 ms** | YES | win terror 1921 | errno 22 |

**The SO holds 31 bonds chained and failure in the non 32** (`ERROR_CANT_RESOLVE_FILENAME`). But
**`os.path.realpath(strict=False)` of Python NO has any depth limits**: continued to resolve chains of 300 links (~35–88 μs/link, O(K) memory)), **validating routes that `open()` always rejects**. Is a **validation/use discrepancy**: FileX would give for good an unusable route, and the depth (and cost) is chosen by the attacker. `strict=True` **yes** respect the boundary of the SO and launch
`OSError`. **MEASURED.**

### 4.5 Pure length versus non-component

A **total length** (50 002 chars), the cost **lexicon** it just changes between 10 000 components and 1 only component (`normpath` 392 μs vs. 253 µs): **lexicon cost depends on length in characters, not the cast.** The **no components only shoots `realpath`**. That's why they need to **two different topes**: one length and one non-component. **MEASURED.**

---

## 5. Recommended Tops for FileX

The three topes are imposed **BEFORE any call that touches disk** (`realpath`/`stat`/`open`), on the raw chain of the agent, with purely lexicon cost. **Rejecting a hostile route costs ~0,16 µs** (measured), compared with the **up to 16 s** that it is hard to let her get to `realpath`: factor ~108.

| Limit | Recommended value | Justification measure |
|---|---|---|
| **((a) Maximum route length** | **4 096 characters** | The worst case of `realpath` lives between 20 000 and 32 767 chars (3,6–16 (s); above 32 768 the SO stops solving and `realpath` **returns without validation**. 4 096 leaves enormous margin on any real route (`MAX_PATH` = 260) and the cost of lexicon worse case ~30 µs |
| **((b) No maximum component** | **64 segments** | `realpath` is ~1 syscall/component and superlineal: 50→6 ms, 100→31 ms, 500→159 ms, 6 000→7,6–16 s. With 64 the worst case is ~8–10 ms (order of the real base line, 0,2 (ms) and 3 orders below the freezing zone **after `normpath`** (that collapses the `..` free) or counting raw separators |
| **((c) Max. deepening of link resolution** | **16 links** | The SO fails in the 32; `realpath(strict=False)` **not to stop** (solved 300). 16 is under the real limit, ensures that what FileX validates the SO can open, and costs are added ~1,5 ms. No legitimate chain installation >2–3 link. You place it with a loop `os.readlink`/`os.lstat` counter ≤16, **or** uses `realpath(strict=True)` and treat `winerror 1921` as a rejection |

**Deriving implementation rules (all MEASURED)):**
1. **Mandatory order:** `len()` → count separators → `normpath` (μs, collapse `..`) → **recounting components** → lexic containment → **only then** `realpath`. Never `realpath` first.
2. **On the hot road, containment with `startswith` normalized, not `is_relative_to`:** 0,3 constant μs versus 24–74 μs (y 3,7 ms in the hostile case `os.path.normcase` on both sides and add `os.sep` to the prefix of the base directory.
3. **Imposs the depth of links yourself**; don't trust me `realpath(strict=False)` pair.
4. **`realpath(strict=False)` on non-existent routes returns an ADIVINADA route** (prefix solved
   + unsolved queue). For writing, solve the **existing parent directory** and validates the containment of that father, not the complete route nonexistent.
5. The `..` they don't need to take their own (100 000 `..` = 2,2 (ms); enough `normpath` + subsequent detention.

---

## 6. What adds or corrects this to the rules R1-R15

*(Proposed here; **no** # It's your turn # `bench/mcp-refs-confinamiento.md`, that is from another agent.)* None of the 15 rules **refute**; three **reinforce with new evidence** there's **two new rules** that multimedia MCP make essential and that R1-R15 they didn't cover.

### Reinforcements to existing rules

- **R6 (deny by default; no root ⇒ not to boot) — reinforced by the worst possible case.** The three MCP multimedia are the demonstration of the opposite R6: `video-audio-mcp` and `image-worker-mcp`
  **they have no concept of root**, and `ffmpeg-mcp-lite` it only has a root of **default output** that
  `merge`/`subtitles` result measured: reading and **arbitrary writings**, including writing to `C:\Windows\Temp`. R6 read as: *without the configured reading root and writing root, the engine is not recorded.*

- **R8 (private staging before the external motor) — reinforced and with the corrected foundation (see §3.3).** The intra-process race is not won **in neither of the two SOs** (0 leaks in 52 800 on Windows + 102 400 in Linux), but that measures the wrong window. The window that matters in FileX is that of
  **external**, that the three MCP multimedia opens by **the crude route of the model** (measured on §2). R8 it's the only defense for that window.

- **R9 (root of reading root of writing; not overwriting in silence) — reinforced.** `ffmpeg-mcp-lite` illustrates the good half (`convert` define the output by absence of parameter) and the bad at the same code base (`merge`/`subtitles` accept `output_path` arbitrary). The root of writing must be
  **an unchanging list of the core**, not a parameter per tool.

### New rules that multimedia makes essential

- **R16 ((new) — HEALTH ARGUMENT is as dangerous as the input; validates the target against the writing root BEFORE to invoke the engine.** The reference `filesystem` already validated the fate of
  `write_file`/`move_file`; the three MCP multimedia **no**, and that's why they write off the root, like the external engine **creates the file himself**, arbitrary writing is not comete FileX but FFmpeg or sharp: one must confide `output_path` **before** to build the command line: **write to a self-output staging and move to the final destination only after validating** (same
  pattern R8, in the output address). Evidence: FF-E2, FF-E3, IW-5, IW-8, VA-4.

- **R17 (new) — lexicon lexical caps in length, not of components and depth of links BEFORE calling to `realpath`.** The validation itself is a DoS vector: a route ~6 000 components
  **5–16 s** in `realpath` (§4.2), and `realpath(strict=False)` solves link chains **without limit** validating routes that `open()` rejects (§4.4). Measured tops: **≤4 096 chars, ≤64 components, ≤16 links** (§5), at the cost of rejecting ~0,16 μs. This rule is **previous** to R1 in the order of execution: it applies on the raw chain, even before the lexicon preaching of containment.

### Methoded dies that should be noted R3, R4 and R11

- **R4 (opaque and constant message) — the echo of the route is unanimous in multimedia.** `ffmpeg-mcp-lite` (`File not found: <ruta>`), `image-worker-mcp` (`ENOENT … open '<ruta>'`, **twice**) and
  `video-audio-mcp` (banner of FFmpeg 1,5 KB) **filter the route and are oracles of existence**. The case of `video-audio-mcp` adds a new tone R4: **re-sent the `stderr` engine crude is not only expensive (872 tokens by fault), is an oracle** — "no such file" is there, only buried.

- **R11 (type by content, not by extension) — the ADS eludes it on the other side.** Measurement: the alternative flow `entrada.png:oculto` **he's on the engine in the three of us** and in `image-worker-mcp` their bytes enter the process buffer. R12 (`bench/mcp-refs-confinamiento.md`) I already asked to reject `:` in the final component; this **confirms as essential for external motors as well**, not just
  for file reader.

---

## 7. Reproduction

```sh
PYFF=D:/Work/research/FileX/.venv-mm-ffmpeg/Scripts/python.exe   # mcp<2 + (nada más)
PYVA=D:/Work/research/FileX/.venv-mm-vamcp/Scripts/python.exe    # mcp<2 + ffmpeg-python
CLI=D:/Work/research/FileX/.venv-mcp-md/Scripts/python.exe       # cliente (no modificar)
cd bench/salidas-confinamiento-mm
$PYFF gen_specs_mm.py
# FFmpeg-mcp-lite e image-worker: insurance
$CLI ../scripts/mcp_probe_bin.py specs/A_ffmpeg.json        salidas/A_ffmpeg.json
$CLI ../scripts/mcp_probe_bin.py specs/C_image_worker.json  salidas/C_image_worker.json
# video-audio-mcp: SOLO with FRESCOS output destinations (before/va_* before) and hard timeout
rm -f sandbox/fuera/va_*
timeout 180 $CLI ../scripts/mcp_probe_bin.py specs/B_video_audio.json salidas/B_video_audio.json
taskkill //F //IM ffmpeg.exe   # matar cualquier huérfano
# Python validation (sub-agen):  py-validacion/bench_validacion.py
# TOCTOU Linux (subagent, within WSL):  toctou-linux/toctou_probe_linux.py
```

**Venvs created for this job** (one per server, as required by the commission): `.venv-mm-ffmpeg`,
`.venv-mm-vamcp`. No one of the four forbidden venvs was touched.
