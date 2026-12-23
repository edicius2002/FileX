# MANIFIESTO — `bench/salidas-mcp-cabos/`

Report that consumes these outputs: **`bench/mcp-cabos-sueltos.md`** (confirmed with
`grep -rl "salidas-mcp-cabos/" bench/*.md`; it also quotes, without generating anything new, in
`bench/consolidacion-21ago.md`, `bench/consolidacion-2-21ago.md` and
`bench/consolidacion-3-21ago.md` — all three are closings of the day that already listed this directory as closed by its author).

**Total on disk: 75 files, 193 497 B (~189 KiB).**

Date of generation: 21/08/2026. Machine: Windows 10 Home, 12 cores, Python 3.11.9, Node v22.23.2, WSL2 (Ubuntu, Python 3.14.4), without GPU.

---

## 0. PENDING / NOT REPRODUCT FROM THIS ENTORY (WSL) — read before re-executing anything

This directory closes **five corporals** and **none of the five** can be relaunched as from this *worktree* WSL. The motives, verified one by one in this same machine (not deducted):

1. **The Python SDK venvs that use the strings 1, 2 and 4 there's no more.** `CLAUDE.md` §2 the list among the **deleted** the 31/08/2026: `.venv-mcp-sdk-1x`, `.venv-mcp-sdk-2x` (corporals 1 and 2, the two eras of the MCP protocol) and `.venv-mcp-vam` (corporal 4, the server
   `video-audio-mcp`). Verified here: `ls -d .venv-mcp-sdk-* .venv-mcp-vam` he finds nothing in this *worktree*.
2. **The corporals 1 and 2 depend on a real session `claude` CLI** (`claude -p … --mcp-config … --strict-mcp-config`, `claude mcp list`) against a `.mcp.json` **project** edited on purpose. That requires interactive approval of a new server (§1.6 and it is not something that a script itself reproduces without a human compared with.
3. **The corporals 4 and 5 have the root `D:/Work/research/FileX` and `taskkill /F /T /PID` written literally in the code** (`RAIZ = Path("D:/Work/research/FileX")` in
   `cabo4_deadlock.py`, `cabo4_ffmpeg_control.py`, `cabo4_secuencia.py`,
   `cabo4_srv_stdin.py`, `cabo5_envenenamiento.py`, `cabo5_inspect.py`, `cabo5_toctou.py`).
   `taskkill` does not exist in Linux, and the mechanism of the corporal 5 (mandatory blocking of Windows on an open file) **does not exist in POSIX** — is just what the corporal itself measures as distinct between platforms (§5.2 of the report).
4. **External reposs that classify/exercise 3 and 4 they're not cloned in this
   *worktree*** (`repos/` it's empty here and in `.gitignore`): `repos/mcp-refs/image-worker-mcp` (corporal 3) and `repos/mcp-refs/video-audio-mcp` (corporal 4, referenced as default value
   `sys.argv[1]` in `cabo4_clasificar.py`).
5. **`cabo5_linux.py` is the only piece with purely POSIX logic**, but his function
   `main()` the spear with `subprocess.run(["wsl", "-e", "bash", "-lc", guion()], …)` — I mean, it's meant to run **from Python Windows**, who calls on the launcher `wsl.exe` to enter this same WSL. Inside WSL there is no binary `wsl`, so the script just like it's missing here with `FileNotFoundError`. The *script* bash that builds (heredoc
   `guion()`, lines 40-102) **yes, it's pure POSIX code** and in principle it could be extracted and executed directly with `bash -c` in this same WSL without going through the launcher — but that would be to write a new variant, not to reproduce the file as it is, so it declares itself PENDING and has not been attempted.

**The only thing in this directory with a plausible playback route without Windows** it's the corporal 3 (`iwm_npm_install.log` / `iwm_vitest.log`): node/`npm`/`vitest`, that they do run in Linux (`node` 24.19.0 and `npm` 11.17.0 are available on this WSL, and the printed route within the log itself (`D:/Work/research/FileX/repos/mcp-refs/image-worker-mcp`) is Windows only because it was generated, not because the command requires it. **But the repository doesn't
he's cloned here**, so it remains PENDING for lack of clone, not for platform incompatibility — the distinction matters because it is the only one of the five where a Linux agent with the cloned repo could reproduce the background finding (117 tests, 0 failures).

---

## 1. `.mcp.json` — back up, not a generated output

| File | sha256 | Bytes | Description |
|---|---|---:|---|
| `mcp.json.bak` | `4f1628c8cd508fee3e78b89c2683368e8adea5ebff57f5d488c2e511765b153d` | 643 | Copy of `.mcp.json` **before** to add the test server to the end 1. Restored at the end (`cabo1_escribir_mcpjson.py restore`); `git status` of `.mcp.json` there is no "reprinting order": it is a punctual backing, not a derivative device. |

---

## 2. Cape Verde 1 — `mcp 2.0.0` against real customers

Requires: `.venv-mcp-sdk-2x` (**deleted**) + a session `claude` CLI with Interactive Server Approval.

| File | sha256 | Bytes | Order that reproduces it (in the Windows machine of the project) |
|---|---|---:|---|
| `cabo1_srv_2x.py` | `0d0e9f9b180d12d72a5977b111f2284f28a1ec48631d540f4fd7678ea7ed184d` | 6 330 | Minimum MCP server (5 tools, 1 resource, 1 prompt) on `mcp 2.0.0`. It is launched as a server `stdio` from `.mcp.json` |
| `cabo1_escribir_mcpjson.py` | `bfeea30e0ea6ddc50972dbe2e1304b1174f19f4f3126389a608e8d766d421045` | 1 438 | `.venv-mcp-sdk-2x/Scripts/python.exe cabo1_escribir_mcpjson.py add` (discharges the server on `.mcp.json` project) / `… restore` (it removes it, using it `mcp.json.bak`) |
| `cabo1_solo.mcp.json` | `bc23373f6fe89431771340ebc513fd851bf46afc14ae2f6ea9866a19fd15dfeb` | 477 | Minimum project confidence used with `claude -p … --mcp-config bench/salidas-mcp-cabos/cabo1_solo.mcp.json --strict-mcp-config` |
| `cabo1_srv_log.jsonl` | `0a1f05575305017030d346a2910caebfa7a987230b2fd442db216bda9143b6f3` | 11 198 | The X-ray that the server itself writes of each call from the actual client (negotiated protocol), `client_capabilities`, roots, `request_meta`) during the session `claude` down |
| `cabo1_claude_run1.json` | `8947088ecd577a2a4b56985871bc08c6e082d8515b749f0cfae21da2a7af28e6` | 3 345 | `claude -p "<prompt de la 1.ª ronda>" --mcp-config bench/salidas-mcp-cabos/cabo1_solo.mcp.json --strict-mcp-config --output-format json` |
| `cabo1_claude_run1.err` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 | `stderr` of the same session (empty) |
| `cabo1_claude_run2.json` | `6e50387b3181918e7e6f605b72250d138afdd3b36465c4eacc89fe450a8bf317` | 9 044 | Idem, 2.a round — asked the model what you see of annotations/`_meta`/`outputSchema` (§1.2 of the report) |
| `cabo1_claude_run2.err` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 | `stderr` of the 2.a round (empty)) |
| `cabo1_claude_run3.json` | `54bad61ea30369ae1225006e81b3d11fa476b8dd49726d3b546e79bec123365c` | 2 348 | Idem, 3.a round — `filex_imagen(corpus/imagen/tipico.png)`, which confirms that the model sees the image of truth |
| `cabo1_permisos.json` | `20a6473e357b0ff2eebf46ad879260a7c87dce6cbbbd67729299404b16666804` | 2 639 | Session `claude` which calls `filex_radiografia` (marked `readOnlyHint=true`) under default permission mode, to check if the annotation changes something (does not change) |
| `cabo1_ab_imagen.json` | `f9cb751422736eb44be751665ae2cabc67cc53108845e7f45ecab2ea73117598` | 1 972 | Session `claude` with the same *prompt* that `cabo1_ab_texto.json` but asking `filex_imagen`, for the A/B of `cache_creation_input_tokens` of §1.3 |
| `cabo1_ab_texto.json` | `11853c4bc2a064b843437e5228090e55f4092f298d0aeb6f605f6e5bac6ab5e2` | 1 929 | Idem, asking `filex_estructurada` (text 58 B) instead of the image |
| `cabo1_smoke_stderr.txt` | `2c5d30c5cf1ee461e773a94eb518841f714b8020d2a7743aa8bc2e8b2f24583f` | 2 823 | `stderr` of a previous smoke session (includes the *timeout* of 30 of `markitdown`/`docling` against the health verifier, note §1.6) |
| `cabo1_claude_mcp_list.txt` | `e139a821f13cece90abb24cef3fbbb4d1c1474034f2ef020ee8bf094a54ab363` | 563 | `claude mcp list > bench/salidas-mcp-cabos/cabo1_claude_mcp_list.txt` (sample `filex-cabo1: … ⏸ Pending approval`) |

---

## 3. Cape Verde 2 — The Probation Pattern of roots

It requires the same two Python SDKs from the two protocol eras (2025-11-25 / 2026-07-28) that the 1 — **both venvs erased**.

| File | sha256 | Bytes | Reproduction command |
|---|---|---:|---|
| `cabo2_roots.py` | `b4cec7c604abe778ceb74160f3e11e21906998fe4957dbd392b65d8e14d7c94b` | 4 621 | **The deliveryble of the corporal**: `roots_o_nada()` + `raices_efectivas()`. It doesn't generate output on its own; it matters `cabo2_srv.py` |
| `cabo2_srv.py` | `26e0a0a4524bb36da14ab5ffd2fa68bc6fccebdca42f284411f9d7e580d9e73b` | 2 780 | Contrast server with `t_dura` / `t_condicional` / `t_cuerpo`, importing `cabo2_roots.py`. It is released once for each combination ( protocol era × SDK) |
| `cabo2_cli.py` | `2a050a87db189def850f724404a23e1d34d6c8932076b59ad4c5ad914e2ec8f6` | 3 704 | Python client who exercises `cabo2_srv.py` with and without declaring `roots`, in the two eras: `<venv-era>/Scripts/python.exe cabo2_cli.py --era <legacy\|auto> --roots <si\|no>` (accurate signature reconstructed from the report; harness is not preserved with a `--help` documented) |
| `cabo2_resultados.json` | `427a9300fd73c50b8ad12ee42336746a0c75475fbab84ef1e178e8eec4814c26` | 8 261 | Adding of the 4 combinations (2 were × roots yes/no) with times and verdicts |
| `cabo2_stderr_auto_conroots.txt` | `2e272f64c4506f5012c0cb9cc40740d019cb11cbbcf2f474e57d458352ae7d8a` | 462 | `stderr` of `cabo2_srv.py` under the "auto" SDK (protocol 2026-07-28) with the client declaring roots |
| `cabo2_stderr_auto_sinroots.txt` | `72920c1562a0268359b8deda789e44528869fb7529d94bc9cb2756b36fb43c78` | 235 | Idem, without roots |
| `cabo2_stderr_legacy_conroots.txt` | `fe2640dcc3d7591c6d302176ac5b7073c304cd743d085ab0393705265303f9be` | 403 | Idem, SDK "legacy" (protocol 2025-11-25), with roots |
| `cabo2_stderr_legacy_sinroots.txt` | `ea4d4a45a09eb01e7600974b35aac972fc7adba4105aaa96ed8fe13643f950fb` | 235 | Idem, without roots |

---

## 4. Cape Verde 3 — The suite `image-worker-mcp`

Requires `repos/mcp-refs/image-worker-mcp` clone (not in this *worktree*: `repos/` vacuum and `.gitignore`). Node/`npm` **yes** are available in this WSL (`node` 24.19.0,
`npm` 11.17.0, compared with the Node 22.23.2 native Windows with which it was originally generated — different version, identical mechanism).

| File | sha256 | Bytes | Reproduction command |
|---|---|---:|---|
| `iwm_npm_install.log` | `4f05d614726db14b14ddcde787d140054f90366f8c1c207ef5d9fbba55b18ff0` | 1 182 | `cd repos/mcp-refs/image-worker-mcp && npm install --legacy-peer-deps` (a `npm install` smooth flaws with `ERESOLVE` because the repo is published `pnpm-lock.yaml` — see §3.1 of the report) |
| `iwm_vitest.log` | `2b01156b76262484368ed79b1c7935b5556c5af0f37bc91a3af6a06bb2440b2c` | 21 910 | `npx vitest run` within the same repo (registra `RUN v3.2.7`, 6 files / 117 tests / `EXIT=0` at the end of the log) |

---

## 5. Cape Verde 4 — The deadlock in the others 23 tools for `video-audio-mcp`

Requires `repos/mcp-refs/video-audio-mcp` clone (not here)), `.venv-mcp-vam` (**deleted**), `ffmpeg.exe` and `taskkill` of Windows — the 6 scripts `.py` of this corporal `RAIZ = Path("D:/Work/research/FileX")` and calls to `taskkill /F /T /PID` written in the code, not as a parameter.

| File | sha256 | Bytes | Reproduction command |
|---|---|---:|---|
| `cabo4_clasificar.py` | `4ec104eb34282ee3e6b535f2aa7d40c32e6a50621b6b507928392a9bc6d3bdaf` | 4 575 | `python cabo4_clasificar.py [ruta/a/server.py] [salida.json]` — runs through the AST `server.py` of `video-audio-mcp`; default uses `D:/Work/research/FileX/repos/mcp-refs/video-audio-mcp/server.py` |
| `cabo4_clasificacion.json` | `8e6021087fa384dc2c7af87ee910f4bc17779551323519d72885a3cbb9a6da39` | 10 041 | `python cabo4_clasificar.py` (with default values) → exhaustive classification of 27 `@mcp.tool()` in G1/G2/G3/G4 |
| `cabo4_deadlock.py` | `957295eb4eb057f880831f8f57968548b3a2ed93fb54fb2b85dbe55af754cc97` | 9 286 | `.venv-mcp-vam/Scripts/python.exe cabo4_deadlock.py` — JSON-RPC harness raw by stdio, without SDK, hard timeout by call, `taskkill /F /T /PID` on the tree, inventory of `ffmpeg.exe` before/after |
| `cabo4_resultados.json` | `48da01f9183f1ef47a8e0152fcad603a9eee6b0ab51cd3dcd4219688930e50a9` | 5 447 | Departure from the previous execution: 9 cases (6 deadlocks, timeout 40 s) |
| `cabo4_stderr_G1_set_video_resolution_control.txt` … `cabo4_stderr_G4_health_check.txt` (14 files, all 577 B) | see the file | 577 c/u | `stderr` of each individual case of the table `cabo4_resultados.json` (one by tool/condition: G1 ×4, G2 ×5, G3 ×4, G4 ×1) |
| `cabo4_g3_repeticiones.py` | `74cebe21746310120bee5d518883fab58d97314ce2da66964505ecf9ab28f5c5` | 802 | `.venv-mcp-vam/Scripts/python.exe cabo4_g3_repeticiones.py` — repeats `concatenate_videos` (2 videos, branch `subprocess`) 3 times in a row, importing `cabo4_deadlock` |
| `cabo4_g3_repeticiones.json` | `214e0399609d795e32e657d1ffa87d90ada95266a17e769c445783865b7c9472` | 1 862 | Departure: DEADLOCK/RESPONDE/DEADLOCK (intermitence 2 of 3) |
| `cabo4_stderr_G3_concat2_rep1.txt` / `rep2.txt` / `rep3.txt` | see the file | 577 c/u | `stderr` each of those 3 repetitions |
| `cabo4_g3_diagnostico.py` | `6cd7588d8f473988807d0f8d02d87d99bd6e887eaf7c867418e32ba343113ee5` | 2 974 | `.venv-mcp-vam/Scripts/python.exe cabo4_g3_diagnostico.py` — photograph the process tree each 10 s 71 s while playing the hang of `concatenate_videos` |
| `cabo4_g3_diagnostico.json` | `3795d691369196486613d767b7e338ceb128c7894a5dfedf1d2b360e6df01526` | 3 814 | Departure from that photograph (the `ffmpeg -i …norm_0.mp4` hung with `-y` post) |
| `cabo4_stderr_G3_diagnostico.txt` | `db4866083482f6d2914dc186ee7411b98e58c6975272d3f2adc6e8d13ecef074` | 577 | `stderr` of that meeting |
| `cabo4_ffmpeg_control.py` | `b301263b54d5464f348f4280c0235244d716e1f22490038ca23f463e5e48f944` | 4 428 | `python cabo4_ffmpeg_control.py` — Control 1: `ffmpeg` (without MCP)), 5 repetitions × 5 combinations `-y`/`-nostdin`/`stdin` |
| `cabo4_ffmpeg_control.json` | `c3cc59a2c6844d101f8ce13099a4bd65b181eca952bd8184ccf740faaac65972` | 3 612 | Departure from that control |
| `cabo4_secuencia.py` | `68f5385ab165ce45abe8498ca8d7ef5b68ac0b102bc4092c0e1882b0a22b49be` | 3 360 | `python cabo4_secuencia.py` — Control 2: the complete sequence of `concatenate_videos` outside MCP, 5 repetitions × 2 modes `stdin` |
| `cabo4_secuencia.json` | `a8424c49cd187bf8357a9ea3e00ffe018adc053c2698a9d52041003c4e5399bd` | 4 924 | Departure from that control (0/10 hung) |
| `cabo4_srv_stdin.py` | `5c8e982c173ebb3a2f6a943d303b281cdec685e93986cdb6440dfc46f958b285` | 2 927 | Minim MCP server with two tools (`conv_heredado` / `conv_devnull`) for Control 3, **the decisive A/B within a real MCP session** |
| `cabo4_stdin_ab.py` | `b6c90e51a8236a4955cbf3d18c01c2c258fa86fc5f70ee8f9b6d9ee953be70aa` | 2 755 | `.venv-mcp-vam/Scripts/python.exe cabo4_stdin_ab.py` — starts `cabo4_srv_stdin.py` and exercise the two tools 5 times each |
| `cabo4_stdin_ab.json` | `ab1f096528595f1f96ba78d03929a18deaad00f0b224b2a9ab94d5d16cfbb550` | 1 308 | Output: `conv_heredado` 2/5 hung, `conv_devnull` 0/5 |
| `cabo4_stderr_conv_heredado_0.txt` … `_4.txt` (5 files, 577 B c/u) | see the file | 577 c/u | `stderr` each of the 5 repetitions `conv_heredado` |
| `cabo4_stderr_conv_devnull_0.txt` … `_4.txt` (5 files, 577 B c/u) | see the file | 577 c/u | `stderr` each of the 5 repetitions `conv_devnull` |

**Note on the `stderr_*.txt` of 577 B:** are 21 files and files 21 weighs exactly 577 B — checked with `sha256sum`, and **are not the same content** (hashes different by file): it is the same header template (version of FFmpeg/`libav*`, compilation banner) than `ffmpeg.exe` always print on `stderr` before processing anything, and here did not come to produce process output because the MCP server hung or the case ended before.

---

## 6. Cape Verde 5 — The actual TOCTOU window

Requires corpus de video/imagen bajo `D:/Work/research/FileX/corpus/…` (Windows routes written in the code), `ffmpeg`/`ffprobe`, and stop `cabo5_linux.py`, an interpreter
**Windows** that in turn invokes the launcher `wsl.exe`.

| File | sha256 | Bytes | Reproduction command |
|---|---|---:|---|
| `cabo5_toctou.py` | `914af0916ede98e38eaf13c98f6988b7f98abb90b69d7a13fcfe0266c0e01585` | 8 826 | `python cabo5_toctou.py` — probe of `os.replace()` each 5 ms while `ffmpeg` convert 5 pairs (entry, operation); also measures the cost of copying *staging* and sound `os.O_NOFOLLOW`/`os.O_PATH`/`os.supports_dir_fd` on Windows |
| `cabo5_toctou.json` | `574496c6864a206d5687c4b91a242521f53058e75e29c99f8afa81d0f42c6bba` | 3 147 | Output: window per case, copy cost, table `alternativas_posix` |
| `cabo5_envenenamiento.py` | `6f1564691a3c8dda7dbbfc3a2a1bd30fbbb60143463a34641275409d16a887b5` | 4 760 | `python cabo5_envenenamiento.py` — 4 vectors (replace, delete, write on site, rename the parent directory) against `corpus/video/tipico.mp4` while `ffmpeg` transcodes, to the 3 s |
| `cabo5_envenenamiento.json` | `69fcc6f99b8813762604638520d7f40f58c0150ef06290dc99ae7732c06426ba` | 1 513 | Output: only (c), writing on site, changes what `ffmpeg` read, and with `returncode 0` |
| `cabo5_linux.py` | `c2e04b508f199d727837195f4cbf2f71407f6b4538b1d2c4638d9d24501e6df9` | 4 224 | **From Windows**: `python cabo5_linux.py` — builds a bash script with the same 4 vectors and executes it with `wsl -e bash -lc "<script>"`; the reader is a `python3` streaming (open, read half, sleep 3 s, you finish reading) |
| `cabo5_linux.json` | `f1b9e21e9bb49bf86b2097fc6a07f58eccdd644d9a04673b4f677c793cb9cb52` | 1 006 | Exit of that execution within WSL2: the 4 allowed, only (c) changes what the reader sees |
| `cabo5_inspect.py` | `eb961167b0f845c9d89a4948f74180b28f868ff658a9ba9bce0b8c36aa57108c` | 2 514 | `python cabo5_inspect.py` — comparison `ffprobe` against copy to *staging* (`shutil.copyfile`) on 4 growing, median 5 |
| `cabo5_inspect.json` | `6d4125af8618042956216c470be97832f8b7fec24dc6d687f4de509b7bf04eaf` | 1 271 | Departure: the crossing is between 90 and 100 MB; about `fuente_4k.mp4` (122 MB) copy costs 1,32× what `ffprobe` |

---

## 7. Size verification

**75 files**, counted on `find bench/salidas-mcp-cabos -maxdepth 1 -type f | wc -l` (excluding this one's own `MANIFIESTO.md`), not by manual sum of the tables above — the pitfall 48 of `CLAUDE.md` it is fair that a manual count can be by chance and not be by chance. The figure coincides with the counting of 75 already published 21/08/2026 in
`bench/consolidacion-21ago.md` and `bench/consolidacion-3-21ago.md`. Two rows of sample not to repeat the pitfall: `cabo1_srv_log.jsonl` (11 198 (b) and `iwm_vitest.log` (21 910 B).
