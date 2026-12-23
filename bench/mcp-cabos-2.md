# MCP follow-up on C4 and C5

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/mcp-cabos-2.md)

**Date:** 21 August 2026. Agent **M1**. Machine: Windows 10 Home 19045, 12 cores, Python 3.11.9, Node 22.23.2 (and Node 24.19.0 in WSL2), active remote desktop session (**all SUBJECT by structure**). **Without GPU.** Code and raw data `bench/salidas-mcp-cabos-2/`.

This report closes (or collects) the outstanding **C4** and **C5** of `bench/mcp-cabos-sueltos.md` §7.
Reuse your harnesses (`cabo4_deadlock.py`, `stub_mcp.py`, `cabo1_srv_2x.py`) without modifying them:
variants are copied to my output directory.

> **Convention.** Every statement goes **MEASURED** (there is a literal output that supports it) or
> **PENDING**. Where it contradicts or nuances a project document, it is said and noted.

> **`.mcp.json` It's not touched.** This report did not release any server on the `.mcp.json` of the project: all probes `claude -p` used `--strict-mcp-config --mcp-config <fichero propio en salidas-mcp-cabos-2>`. `git status .mcp.json` returns cleanly. **`~/.claude.json` neither either.**

> **Concurrence.** Running at once: **D3** editing the master documents (`HUECOS.md`,
> `PLAN-ORQUESTADOR.md`, `RESULTADOS-MCP.md`, `ANALISIS-COMPLETO.md`) — **I have not touched them, nor to correct a number**; corrections to this report are due **for the consolidated** (§7). **F1** I was on CPU with `verificador.py`; your containment with my time measures (only C5b) explains that my crossing goes lower than that of `cabo5` — see §5.

---

## 0. Executive summary

| Cape Verde | Verdict | What changes the most |
|---|---|---|
| **C4a — the 20 without running `video-audio-mcp`** | **CLOSED. 20 of 20 hang; BUT exceptions** | With entries that arrive at the writing phase, **the 20 they make deadlock**. The 3 that they "repond" were **early FFmpeg bugs for my inputs** (source without audio; `-f mkv` invalid), no defenses. Confirm, not refute, the mechanism, now on **26 of the 26 tools that play FFmpeg** |
| **C4b — issues Claude Code `roots/list_changed`?** | **MEASURED: declares the capacity. FileX CAN cachear roots by session** | Claude Code 2.1.238 announces `roots: {listChanged: true}` in `initialize`. The actual issue of the notification is PENDING (headless does not change roots), but **the declared capacity is the design decision**: cachear and invalidate with notification |
| **C4c — exposes resources and prompts to MODEL?** | **NO. Declaring them is cost without return** | The client **yes** flame `resources/list` and `prompts/list` in each session, but **the model responds “NONE»** in both conditions. FileX **should not spend catalog** resources and prompts |
| **C4d — the DIFERTED MCP tools arrive?** | **CLOSED, AND COST MODEL CHANGE.** In real session, **Yes, deferred** | Heavy and lightweight catalogue → **TOTAL input tokens identical (26.941 = 26.941)** with internal tools present; the model literally says «*Their schemas are NOT loaded*». Just with `--tools ""` and few tools the catalog is loaded **anxious** (Δ 3.298 tok ×2,0–2,6 of `saturacion` measured in the anxious regime |
| **C5a — symlinks race in Linux** | **BLOCKED BY VM instability WSL2.** Mechanism and harness ready | The VM of Ubuntu (cap 1,9 GiB, **`.wslconfig` untouchable**) it became irresponsive (`Wsl/Service/0x8007274c`) when launching the Node server under containment. The vector is identified and the primitive that enables it is already MEASURED in `cabo5_linux.json` |
| **C5b — exact cross `inspect` vs staging** | **CLOSED WITH NUMBER.** Cross-check ~70 MB (this batch) / ~94 MB (batch of `cabo5`) | Model: `cruce_MB ≈ ffprobe_ms × copia_MBps / 1000`. The `inspect` **in process** costs **0,04–0,06 ms**, ≈1.000× below `ffprobe`: for `inspect`, the staging **never** offset. R8 is formulated together with R18 (§5.3) |

---

## 1. C4a — The 20 tools for `video-audio-mcp` not executed

`mcp-cabos-sueltos.md` §4 classified them 27 by AST and executed **6 representatives** (6/6 hang up), leaving **20 in the PENDING by exhaustiveness**. The order: confirm or refine it; and **a tool that does NOT hang would be more interesting than twenty if**.

**Test harness:** `c4a_deadlock_resto.py`, adapted copy `cabo4_deadlock.py` (Raw JSON-RPC, devil reader, **timeout hard 18 s**, `taskkill /F /T` tree, new session per case, inventory
`ffmpeg.exe`). Each tool was called **with the pre-existing output** (garbage 152 B) and with valid minimum entries of the corpus. Classification of the response in three, not two:
`DEADLOCK` · `RESPONDE(exito)` (refute) · `RESPONDE(error-ff)` (failure **before** of the overwriting prompt — not refute, is an early failure for invalid entries).

### 1.1 Direct result — MEA (`c4a_resultados.json`, `c4a_retry3.json`, `c4a_cvf_matroska.json`)

First (20 tools): **18 DEADLOCK, 3 RESPONDS(error-ff), 0 success.** The 3 which responded they did so in **<105 ms** with the trash **intact (152 B)** — i.e., FFmpeg failed before touching the output. The three re-executed by correcting the cause (regulatory “two attempts»):

| Tool | 1.past | Cause of early failure | 2.a past (repeated) |
|---|---|---|---|
| `add_image_overlay` | RESPONDS(error-ff), 102 ms | source `trivial.mp4` **without audio track** (the attempt *audio copy* fails) | with `tipico.mp4`: **DEADLOCK** (18,2 s) |
| `add_subtitles` | RESPONDS(error-ff), 95 ms | idem, no audio | with `tipico.mp4`: **DEADLOCK** (18,2 s) |
| `convert_video_format` | RESPONDS(error-ff), 95 ms | `target_format="mkv"` → ffmpeg: **`Requested output format 'mkv' is not known`** (the valid name is `matroska`), error of muxer **before** of the prompt | with `target_format="matroska"`: **DEADLOCK** (18,2 s) |

**Verdict: 20 of 20 - They hang up.** No tool appeared that did not hang: the three candidates were **artifacts of my entrances**, not defenses of the code 6 of the previous report, **26 of the 26 tools that play FFmpeg** in `video-audio-mcp` make the entire MCP session deadlock when the output route already exists. Distribution:

```
DEADLOCK confirmado por ejecución : 26 / 26  (G1: 9, G2: 15, G3: 2)
  - informe anterior (cabo4)      :  6
  - este informe (C4a)            : 20  (18 directas + 2 con audio + 1 con formato válido)
health_check (no toca ffmpeg)     : responde (control positivo)
```

### 1.2 A nuance on the mode of failure that should be recorded

`convert_video_format` is of **G1** (via `_run_ffmpeg_with_fallback`). With a format **invalid** his behavior is not hanging up, but his behavior is not **return an error** («*Primary method failed... Requested output format 'mkv' is not known*») in ~5 s, **without overwriting**. I mean, the fallback wrapper **converts into error** what would be a deadlock **only when FFmpeg fails before he gets to the muxer**. As soon as the format is valid and the graph comes to write, the deadlock reappears.
The conclusion does not change—the mechanism is the same—but it delimits **where** the fallback masks him:
only in early arguments, never on the normal path.

> **`RESULTADOS-MCP.md` §8.1 and `mcp-cabos-sueltos.md` §4: CONFIRMED AND THEIR CLOSED scope.** The «reproduced in 6, the 20 the remaining PENDING» passes to **26/26 reproduced by execution**. The defense remains the one of always: **`stdin=DEVNULL` in the process builder** (only defense that does not forget in a point of invocation, because there are no points of invocation: there is one).

---

## 2. C4b — Emite Claude Code `notifications/roots/list_changed`?

**Method.** The probe server (`c4_probe_srv.py`) records `params` of the `initialize`.
Each session `claude -p` fired `initialize`. **MEASURED** (`c4_log_pesado.jsonl`,
`c4_log_ligero.jsonl`, four identical sessions):

```json
{"ev": "initialize", "protocolVersion_pedido": "2025-11-25",
 "client_capabilities": {"roots": {"listChanged": true}, "elicitation": {}},
 "clientInfo": {"name": "claude-code", "version": "2.1.238", ...}}
```

**Claude Code 2.1.238 declares `roots.listChanged: true`.** In the MCP protocol, that capacity declares the side **send** `notifications/roots/list_changed` when your root list changes.
That is: **the customer is committed to warning.**

> **Design decision for the MCP layer (hythm 4): FileX CAN cachear the roots by session** and
> **invalidate the cache upon receiving `notifications/roots/list_changed`**, instead of calling
> `roots/list` in each operation, this closes the note `cabo2` §2.3 («cachelos per session, invalidating `list_changed`, is the server's own work»): **the actual client supports the mechanism on which that cache depends.**
>
> **(singed)):** *watch a real emission* in headless mode (`claude -p`) there's no way to change the roots in the middle of the session, so the
> **capacity**, not an observed emission. For the design is sufficient: the cache is programmed with invalidation and, if the client never emits, the cache simply does not invalidate until the end of the session, which is the correct default behavior.

---

## 3. C4c — Express Claude Code resources and prompts to the MODEL?

The probe server declares `capabilities.resources` and `capabilities.prompts`, **a remedy** (`filex://probe/nota`) and **a prompt** (`filex_probe_prompt`), and record all reading. The model was asked, with an explicit prompt and **without letting him use tools**, to list your MCP resources and prompts.

**MEASURED, two facts to be separated:**

1. **The CLIENT does list them.** In each session the log shows `resources/list` (n=1) and
   `prompts/list` (n=1), right after `tools/list`. This **update** observation
   `mcp-cabos-sueltos.md` §1.7 («recorded zero readings»): *it wasn't that the client didn't ask;
   I didn't ask the model to use them*. The client **yes** question.

2. **But the MODEL doesn't see them.** In both conditions (with and without internal tools) the literal answer was **«NONE — I don't see MCP resources or MCP prompts available in my current context»** (`c4_out_penum_*.json`, point 3).

> **Verdict: Declaring resources and prompts is COST SIN RETORNO for the model.** As already happens with the annotations (`mcp-cabos-sueltos.md` §1.2), what the client reads from the protocol **it doesn't cross to the model**. **FileX should not spend catalog on resources or prompts** with Claude Code as an objective client; if you want to provide data "drawn by the server" one day, you will have to do so **as a tool**, that is the only channel the model sees.

---

## 4. C4d — The DIFERRED MCP tools are generally available?

**The question of more value.** `saturacion-herramientas.md` §3.6 measured the catalogue to be paid
**×2,0–2,6 in each shift**, and on that rests the budget **≤1.200 tokens** of
`RESULTADOS-MCP.md` §4. **If the tools arrive diferred, that cost model changes whole.**

### 4.1 The experiment: heavy vs light, with and without internal tools

Two catalogues with the **themselves 6 names and schemes** and descriptions of very different size (`c4_gen_catalogos.py`): **heavy** (~18.000 serialization chars, ~4.500 tok) and **light** (~2.300 chars, ~575 tok). The Discriminationer: If Claude Code injects the catalogue **whole** in context ( anxious loading), heavy duty ~3.900 tok more on request; if only injects
**names** and it differs the rest, the cost is almost identical `claude -p` with a request **no need for tools**, `--output-format json`, neutral cwd (without `CLAUDE.md`), model Haiku **total entry = `input + cache_creation + cache_read`** (invariant to cache cast).

**MEASURED** (`c4_out_pmin_*.json`):

| Status | internal tools | registry | **TOTAL INFORMATION (tok)** |
|---|---|---|---:|
| `pmin_pesado_deftools` | **yes** (real session) | heavy | **26.941** |
| `pmin_ligero_deftools` | **yes** (real session) | light | **26.941** |
| `pmin_pesado_notools` | no (`--tools ""`) | heavy | 11.188 |
| `pmin_ligero_notools` | no (`--tools ""`) | light | 7.890 |

- **With internal tools present (the actual session of Claude Code): heavy and light give the total SAME, 26.941 = 26.941.** The ~3.300 tokens of descriptions **they don't get to the context**.
- **With `--tools ""` (condition `saturacion`): heavy − light = 3.298 tok**, that's exactly the size of the catalog **yes** he's burdened anxiously.

### 4.2 The qualitative confirmation: the model says it with all the letters

With a request that asks you to paste the description of a tool **without looking for her** (`c4_out_penum_*.json`):

- **Real session (with internal tools):**
  > «(2) **NO_VEO_DESCRIPCION** — system-reminder explicitly indicates that "*Their schemas are NOT loaded*", so I just see the names of the deferred tools, not their descriptions.»
- **With `--tools ""`:** model **paste the full heavy description** of `probe_convert`.

AND **generalizes beyond FileX**: with `--tools ""` but **40 tools** MCP, the model no longer sees the entire description («*truncated... ends with [truncated]]*», `c4_out_penum_40_notools.json`, total 34.207 tok). That is, the anxious burden is a **small catalog regimen**; above a certain size — or as soon as there are internal tools — Claude Code **differ or trunca** the catalogue.

### 4.3 What happens to the cost model `RESULTADOS-MCP.md` §4

> **The cost model of catalog `RESULTADOS-MCP.md` §4 (and the ×2,0–2,6 of
> `saturacion-herramientas.md` §3.6) It is NOT supported for the actual deployment of FileX and it is necessary to rebuild / re-account it:** they were measured under `--tools ""` with few tools — the **regimen anxious**—, but in a normal session of Claude Code, where FileX server **with the ~15 internal tools**, the catalogue arrives **deferred** (only names), and their cost per turn is **≈0 until the model searches for the tool**. The heavy pair/light proves:
> **26.941 = 26.941 tokens** with catalogues that differ in ~3.300. The budget ≤1.200 tokens is still a good one **hygiene names** (names are always injected, but **stop being the multiplier ×2,0–2,6 per turn** the plan assumed.

**Matices to be kept not to over-cut:**
- The cost **it's not zero**: the **names** of the 4 tools are injected in each turn, and there is a `tools/list` what disappears from the hot road is the body of the catalog (descriptions + schema), which is just what the tokens budget measured.
- Is **behavior of a version** (Claude Code 2.1.238) and depends on **total number of tools** in the session, not just FileX. If a user connects **only** FileX with
  `--tools ""`, I would return to the anxious regime. **The design should not bet everything on the differentiation**:
  the argument of "short tools, short names" continues to be used as floor.
- The other face already measured by `saturacion` **it doesn't change**: a catalogue **too much spitting** produces silent failures (15–17 %). The difference encompasses the large catalog, but **no** rehabilitates reducing coverage `convert`.

---

## 5. C5 — Two confinement measures

### 5.1 C5a — The race of symlinks in Linux against `servers/filesystem` — BLOQUEADO

**The vector, identified by reading the code** (`lib.ts:99-140`, `index.ts:191-211`): `validatePath()` resolves `fs.realpath(absolute)`, checks that the realPath falls into the roots and **returns that realPath**; the handler does after `readFileContent(realPath)`. The TOCTOU window is **between the resolution of the realpath and the read**. Return the realPath **closes** the easy vector (a symlink that
`realpath` collapses disappear from the realPath, but **leave it open** the difficult:

- status **A** — `target` is a **real directory** with `secret.txt` inside (inside the root)) →
  `realpath` gives `allowed/target/secret.txt` verbatim → **passes**;
- status **B** — `target` is a **symlink → /outside** → `realpath` gives the route out → **deniega**;
- **WIN** — `validatePath` falls on A (pass and return `allowed/target/secret.txt`) and the `readFile` later falls into B (with `target` already symlink) → **read the secret out**. The attacker conmutes
  `target` between dir real and symlink with `rename`/`unlink`/`symlink`.

**Why this is different from Windows.** In Windows the 79 % of the attacker's attempts failed
**file block** (`mcp-cabos-sueltos.md` §5, in POSIX **there is no mandatory blockage**:
`os.rename`, `os.remove` and `os.symlink` on road components are allowed without restriction —
**already** in `cabo5_linux.json` (the four “YES” vectors in Linux. The primitive race needs **is available in Linux and locked in Windows**, that is exactly what makes the Windows measure “not complete” for this case.

**Status: BLOCKED, not refuted.** The harness that drives the **real server** (`dist/index.js`) by stdio and run attacker + customer in loop is written and ready (`c5a_symlink_wsl.py`). But **the Ubuntu VM WSL2 it became irresponsive** halfway: it worked when it started (`node v24.19.0`, `uname` correct) and, when launching the Node server under containment, began to return **`Wsl/Service/0x8007274c`** all calls, including `wsl echo alive`. Is
consistent with **cap 1,9 GiB** of the VM (`.wslconfig`, **untouchable**) running out of Node under the SWITZ session. **I didn't execute `wsl --shutdown`**: he would have killed the Docker containers that the project has on purpose (SnapOtter, ConvertX, Gotenberg). Four attempts to revive the VM failed; documented and followed (regulatory of "two attempts"»).

> **What remains:** the exact vector, and that its enabling primitive (swap component without blocking) **exists in Linux and not in Windows**. **What's left of the PENDING:** the **success rate** empirical loop against the real server, which requires the VM WSL2 stable. The harness is removed as when the VM returns: `C5A_DUR=12 python3 c5a_symlink_wsl.py`.

### 5.2 C5b — The exact crossing point between `inspect` and staging R8 — CLOSED

**Test harness:** `c5b_cruce_inspect.py`, median n≥9 with **the two noise witnesses** (monohile loop for drift + `ffprobe -version` for level, with top 20 s). Measure, on a curve of sizes: **COPIA** al staging (`shutil.copyfile`, synthetic), **External INSPECT** (`ffprobe`, actual average) e **INSPECT in process** (open + read 64 KiB header).

**MEASURED** (`c5b_cruce_inspect.json`; twilight, with F1 measuring at CPU at once):

| Size | Copy (median)) | MB/s | | Real light | `ffprobe` | inspect in process |
|---:|---:|---:|---|---|---:|---:|
| 1 MB | 1,69 ms | 593 | | `trivial.mp4` (0,5 MB) | 42,9 ms | **0,057 ms** |
| 25 MB | 19,3 ms | 1.293 | | `tipico.mp4` (15,5 MB) | 54,3 ms | 0,064 ms |
| 50 MB | 40,1 ms | 1.247 | | `patologico_16bit.tif` (68,7 MB) | 72,9 ms | 0,056 ms |
| 90 MB | 71,6 ms | 1.258 | | `fuente_4k.mp4` (122 MB) | 59,6 ms | 0,041 ms |
| 128 MB | 99,2 ms | 1.291 | | | | |
| 256 MB | 223,0 ms | 1.148 | | **median ffprobe** | **57,0 ms** | **~0,05 ms** |

**The POPIA crossing == `ffprobe`:** interpolated in **72 MB**, by model in **70 MB** in this batch (median copying) 1.225 MB/s ≥50 MB). In the batch `cabo5`, with copy to 1.628 MB/s `ffprobe` 57,8 ms, the crossing was on **~94 MB**. The difference is the **disk under load**: the copy is slower with the machine contained, so the cross **drops**. The way it doesn't depend on the batch:

> **`cruce_MB ≈ ffprobe_ms × copia_MBps / 1000`.** With `ffprobe` ≈ 57 ms constant, the crossing lives between **~70 MB (disco to 1,2 GB/s, counting) and ~95 MB (disco to 1,6 GB/s, loose)**. Under, copying is despicable; above, staging exceeds the operation (a 122 MB, copy costs
> **1,7–2,8× the `ffprobe`**; `cabo5` myself 1,32× with your disk faster).

### 5.3 R8 + R18: the exception of `inspect`, and number

The order was warning that **R18 stopped being hygiene and goes to cost requirement** (`bench/contrato-quinto-punto.md`: without disposable work directory the fifth point of the contract costs **3,66 ms over 1.000 files, ×8,6 the entire contract**), and the exception of R8 maybe we should have it **along with R18**. When measuring the crossing, the two converge on the same site:

- **R8** (copying the entry to a private staging) protects a **external motor that goes to READ**. `inspect` does not deliver the route to any external motor: **lee headers in process**.
- **R18** (disposable work directory, censed upon completion) abarata el **fifth point** operations **WELL, THERE'S A GOOD AWAY**. `inspect` **he doesn't write anything**: there is no census to be made.

`inspect` is, therefore, the operation that **it doesn't need the staging R8 neither the disposable directory R18**: it's a process reading, on site, no effects, and the number seals it:

> **The exception of R8 for `inspect`, with his number:** the `inspect` **in process** that the operation actually runs costs **0,04–0,06 ms**; the staging that R8 I'd impose it on him
> **1,7 ms (1 (b) to 166 ms (256 MB)**, crossing the cost of `inspect` external (`ffprobe`, ~57 (ms) around the **70–95 MB** according to the disc `inspect`, the staging is **30× more than 3.000× the operation, in exchange for zero security** (a reading of headers in process never delivers the route to a foreign reader). **`inspect` is in process and on site: free R8 and — not producing output — also R18.** This converges with `RESULTADOS-MCP.md` §12 (that he took off
> `ffprobe` of contract for cost) and `coste-verificacion.md` (reading in process 145× cheaper): you arrive at the same site for security, for verification cost and for staging cost.

---

## 6. The two mandatory sentences

1. **The cost model of catalog `RESULTADOS-MCP.md` §4 to redo it / re-acquaint it:** your multiplier ×2,0–2,6 per turn was measured in the **regimen anxious** (`--tools ""`, small catalog), but in the actual session of Claude Code 2.1.238 MCP tools arrive **deferred** —heavy and light catalogue **26.941 = 26.941** input tokens, and the model says «*the
   schemes are NOT loaded*»— so the body of the catalog **not paid per turn**; only names injected.

2. **The exception of R8 for `inspect` is written with this number:** the staging costs **1,7 ms to 166 ms** (growing with size, crossing the `ffprobe` of ~57 ms in **~70–95 MB** according to the disk) while the `inspect` **in process** that would protect costs **0,04–0,06 ms** — of 30× to >3.000× operation for zero security; **`inspect` is done in process and on site, free
   of R8 and, for not writing out, also of R18.**

---

## 7. What changes in the master documents (for D3 / who consolidates — **I don't touch it**)

| # | Document and site | What do you say today | What's the status of this report |
|---|---|---|---|
| 1 | `RESULTADOS-MCP.md` §4 / `saturacion` §3.6: registry ×2,0–2,6 per turn; budget ≤1.200 tok | Multiplier per turn as real cost | **RE-ACOTAR.** In real session the tools arrive **deferred**: heavy=light=26.941 tok (§4). The ×2,0–2,6 it's from the **regimen anxious** (`--tools ""`). Names are paid; the body is not |
| 2 | `RESULTADOS-MCP.md` §8.1 / `mcp-cabos-sueltos.md` §4: deadlock reproduced 6, 20 PENDING | 6 of 26 for implementation | **CLOSED: 26/26 for implementation, 0 exceptions** (§1). The 3 «answers» were early bugs for entries |
| 3 | `mcp-cabos-sueltos.md` §1.7: resources/prompts «zero readings, no requests» | PENDING | **CLOSED.** The client **yes** flame `resources/list` and `prompts/list`, but **the model doesn't see them** («NONE”: declaring them is cost without return (§3) |
| 4 | `mcp-cabos-sueltos.md` §1.7: `list_changed`? | PENDING | **Capacity MEASURED:** `roots.listChanged: true`. FileX can **cachear roots by session** and invalidate with notification (§2) |
| 5 | `RESULTADOS-MCP.md` §10 R8 (exception `inspect`) | Exception declared, staging 1,32× | **With number and next to R18:** staging 1,7–166 ms vs inspect in process 0,04–0,06 ms; crossing ~70–95 MB; free of R8 **and** R18 (§5.3) |
| 6 | `RESULTADOS-MCP.md` §13 / `mcp-cabos-sueltos.md` §7: symlinks in Linux | PENDING | **Still pending** — harness ready, VM of WSL2 fall (`0x8007274c`) low containment; vector and primitive enabler already identified/measures (§5.1) |

---

## 8. Evidence Index — `bench/salidas-mcp-cabos-2/`

See `MANIFIESTO.md`. Work directories (`c4a_trabajo`, `c5_trabajo`, `c5_staging`) generated and **they've been wiped out**; the output directory occupies **~260 KB**, text.
