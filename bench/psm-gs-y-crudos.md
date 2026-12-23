# Ghostscript page segmentation and raw formats

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/psm-gs-y-crudos.md)

**Task R9b · worker2, CPU/Docker lane, `edicius2002/filex-cpu` — continuation after a machine hang.** `C24` was closed on disk from before the hang, without commit;
`C25` (filter and crude third party graphs) had not been started.

**Machine:** *worktree* in `C:\Users\krato\orca\workspaces\FileX\filex-cpu` (no
`D:\Work\research\FileX`; absolute figures are not comparable to the historical figures of `D:`).
RTX 3060 12 288 MiB — **he didn't take the GPU lock**: all this work is CPU (Tesseract, Ghostscript, FFmpeg, ImageMagick). Windows 10, Python 3.11.9. **worker1 was on the GPU lane on the same machine throughout the batch**: `CPU al 100 %` at the time of writing this (`wmic cpu get loadpercentage`), with Docker Desktop and several `python.exe` resident. **The batch is `SUCIA`** in the sense of `CLAUDE.md` §3 — there are no two witnesses of noise or≥9 in
nothing of this report, but **nothing that is measured here is sensitive to the clock**: are `rc`, bytes, and CER determinist on small files, exactly the type of measure that the own rule exempts (“the relative within a batch” does not apply or need to apply here — there are no milliseconds to compare).

**Date:** 03/09/2026.

---

## 0. Status of the machine, verified before writing

- **Docker's upstairs** (`docker info` → version `29.4.3`, `docker ps` list `filex-convertx`,
  `filex-snapotter(+pg,+redis)` and `filex-gotenberg8` ran). He fell with the hang and the order requested to check it before the suite: **MEASURED, UP**.
- **`%TEMP%` of `filex-*` clean**: the barrida 887 orphans who left the previous session have already been made; nothing has been accumulated from this agent (all of its timetables live in
  `bench/salidas-c25-grafos/{in,out,out_crudos}/`, within the repository, and they were deleted after each script — rule §6, non-rule `%TEMP%`).
- **`worker1` continues on the GPU lane**: it didn't touch `filex/gpu.py`, `filex/sidecar.py` nor
  `bench/lib/harness.sh`, and he didn't take the lock at any time.
- **`N30`** (`test_cerrojo.py::test_sin_el_cerrojo_de_maquina_los_dos_procesos_devuelven_ok`) it didn't come red in this batch (§4). If it comes red in another, it's not from this report.

---

## 1. `C24` — the Tesseract embedded in Ghostscript behaves like `--psm 6`

**INFERED by behavioral footprint, not probe directly: there is no switch that displays the parameter.** `gswin64c -h` don't list anything `psm`/`ocr`/`segmentation`, and a
`-dOCRPageSegMode=N` invented does not produce any error or effect — Ghostscript simply does not have that parameter exposed on the outside. The honesty of the label matters as much as the finding: this **no** is a direct measure, it is the strongest conclusion that an indirect experiment allows.

### 1.1 Method: the same way of experiment that has already used this report

`bench/psm-y-rasterizador.md` §4.4 I'm afraid that `--psm 6` **never changes with resolution** (0 of 22 cells) because the machining analysis does not enter that level, while
`--psm 3/4/11` that is a distinguishable footprint. It reproduces the same experiment — vary the resolution, look if the CER moves — on `gs -sDEVICE=ocr` and on Tesseract standalone with `--psm 3/6/11`, with the **same mechanism of variation** (real demonstration via `-r`/`-density`, non-declaration `pHYs` about fixed pixels: that exact experiment cannot be replicated because `-sDEVICE=ocr` rasterizes the PDF itself and not
supports a PNG with a lying header as input — a declared mechanism difference, not hidden).

Documents: `escaneado_d2` and `escaneado_d3` (100 native ppps both), 5 resolutions (75/100/150/200/300 dpi), accentuated evaluator (`norm_acentos`, the same criterion as
`ocr_eval_tildes.py`). **Two documents**, not three — it is the gap that the commission itself requested to declare before the other was declared; it was not spent time on a third party because the bulk of the round was `C25` (§2–§3) and the evidence with two is already consistent with the three tracks.

### 1.2 Three controls, each in your section

**A — presence of the notice «Estimating resolution»** (`control_a_estimating.json`): with `-r` declaring the real resolution (not a `pHYs` liar), Tesseract **no** needs to be considered.
`rc=0` in the two, `estimating_resolution: false` both of you **discards** that the footprint §1.3 contaminated by the pitfall `pHYs` (pitfall 29 of `CLAUDE.md`): the ray that consumes `gs` internally declares its resolution of truth.

**B — the curve of CER**, the central comparison (`curva_psm_gs.json`, 10 rows × 4 ways):

| Document | res | `gs` | `psm 3` | `psm 6` | `psm 11` |
|---|---:|---:|---:|---:|---:|
| `d2` | 75 | 3,80 | 1,27 | 3,80 | 2,53 |
| `d2` | 100 | **0,00** | 30,38 | **0,00** | 13,92 |
| `d2` | 150 | 0,00 | 0,00 | 0,00 | 34,18 |
| `d2` | 200 | 0,00 | 0,00 | 0,00 | 5,06 |
| `d2` | 300 | 0,00 | 0,00 | 0,00 | 5,06 |
| `d3` | 75 | 105,06 | 100,00 | 105,06 | 68,35 |
| `d3` | 100 | 165,82 | 100,00 | 113,92 | 183,54 |
| `d3` | 150 | 402,53 | 100,00 | 402,53 | 782,28 |
| `d3` | 200 | 715,19 | 100,00 | 713,92 | 1760,76 |
| `d3` | 300 | 834,18 | 100,00 | 832,91 | 1511,39 |

Three readings:

1. **The curve of `gs` on `d2` flat** (3,80/0,00/0,00/0,00/0,00): route 3,80 points, equal flat as `psm 6` (same exact route, 3,80) and very different from `psm 11` (route 31,65) and of `psm 3` (route 30,38). It's the invariant-a-resolution print §4.4 of `psm-y-rasterizador.md`, reproduced in a new document.
2. **On `d3`, `psm 3` it's flat to the 100,00 % in the 5 resolutions — pure silence — while
   `gs` varieties 105,06 to 834,18 %.** `gs` is not `psm 3`: if it were, `d3` I would have given silence in the 5 cells, and gives hallucinations growing.
3. **`gs` and `psm 6` they match inside 0,04–1,27 points 4 of 5 cells of `d3`** (113,92 vs 165,82 to 100 dpi is the exception, with 51,90 separation points — discussed in §1.4) and
   **exactly in 3 of 5 of `d2`** (150/200/300 dpi, three to three 0,00 %). `psm 11` much more diverges: 1 760,76 % where `gs` gives 715,19 %.

**C — the `rc` of each cell**, to not confuse silence with “not to tear” (pitfall) 25): the
**20 cells of `gs` and the 30 of Tesseract dan `rc=0`**. No zero of the table is a process that didn't start.

### 1.3 What the print does NOT say

`gs` and `psm 6` **are not identical bit-a-bit**: to `d3`/100 dpi differ 51,90 CER points (165,82 compared with 113,92), and in none of the 10 cells the CER is exactly the same except the 3+3 the claim is closer and the order itself requested: **the shape of the curve (invariant to resolution) and the sign of error (increasing, non-silent uprising) coincide with `psm 6` and not with `psm 3` and `psm 11`.** With 10 cells and without access
to the Ghostscript-Tesseract binary inside, this is the strongest thing you can say without crossing the line to "sounded directly».

### 1.4 Close the slope 7 of `invocacion-aristas.md`

The cause of the original report was good — *«the difference has to be in the preprocessing that applies each wrapper»* — **was the wrong hypothesis.** Silence (external,
`--psm` 3 factory, without declaring) and hallucination (embebido, `--psm 6` inferred) are **the same engine with a `--psm` by default**, exactly the way `CLAUDE.md` pitfall 8 already documented for the external Tesseract `--psm` at the same time. It is a refutation of the cause that the report itself gave for good before this work — pitfall 58 in pure state, *the fact does not imply the cause*. `bench/invocacion-aristas.md` and `bench/psm-y-rasterizador.md`
they were edited with this correction (completed before starting this round: the work of the previous session, recovered without repeating it).

---

## 2. `C25` — the 9 "Filter graph capacitors": closed, 9/9

`bench/bitrate-por-pista.md` (third pass C25, round 1) classified 9 edges of the residue of P2 by the form of `stderr` (`[af#0:0 …]` / `[vf#0:0 …] Task finished with error code: -22`) as "candidates to another invocation of the filter graph", without downloading to the encoder's message.
This round goes down to that message and finds that **none of the 9 I really needed a GRAFO** (connected to `;`/`[etiquetas]`, the strict sense of `filter_complex`):
just one filter (`-af` or `-vf`) by cell. They are reduced to **three families**, each with its own mechanism, not a single cause of filters»:

| Family | Edges | Real message of the encoder | Arrangement |
|---|---|---|---|
| **A — channel layout ambiguous** | `aptx→isma`, `msbc→ismv`, `tta→h265.mp4` | `[aac] Unsupported channel layout "N channels"` | `-channel_layout {stereo,mono}` explicit |
| **B — fixed coding frequency** | `loas→roq`, `uw→roq` (22 050 Hz); `avi→rco`, `mov→tco` (8 000 Hz) | `[roq_dpcm] Audio must be 22050 Hz` (textual); `g723_1` requires 8 000 Hz without textual message — is external knowledge of the codec, not read of the `stderr` | `-ar` to the exact value that the encoder requires |
| **C — invalid geometry for the encoder** | `webp→rm`, `bmp→3gp` | `h263`: *«The specified picture size of 1920x1080 is not valid... Valid sizes are 128x96, 176x144, 352x288, 704x576, and 1408x1152»*; `rv10`: *«width and height must be a multiple of 16»* and also a roof **4 096 macroblocs** (`Encoding frames with 8040 (>= 4096) macroblocks is not implemented`, to 1920×1072 — multiple 16 but above the roof) | `-vf scale=704:576` (inside the roof `rv10` and one of the 5 valid sizes `h263`) |

**9/9 confirmed broken in base line** (exact reconstruction `argv` of P2, executed in this batch against the same entries — the JSON of P2, reproduces the condition, which is stronger: it confirms that the failure was not an artifact of that machine).
**9/9 arranged** with the filter of a single node (`rc=0`, `bytes>0`, the criterion of the pitfall 75).
**9/9 they're rereading without mistake** with `ffprobe` (`avi→rco` and `mov→tco` need to need `-f g723_1` explicit in reading: it is a format **raw without header**, like PCM, and `ffprobe` not guess it alone — it is not a flaw of the arrangement, it is the nature of the output format).

### 2.1 Positive control of the apparatus

Before you believe any of the 9 cells, the same function `corre()`/`con_cota()` that measures the 9 first applied to a ridge **without known pathology** (`m.tta → .flac`, without layout/frequency/geometry restrictions): `rc=0`, `21 558` bytes, `ffprobe` decodes it without error. If the measuring device (the `subprocess.run` with `stdin=DEVNULL`,
`-t 8` inserted within the order, external timeout 30 s) had a flaw that would produce false successes or failures, this control would have shown it there first, in the simplest case. It is the form of the pitfall 81 (*«the same file against itself has to give r=1»*) adapted to a failure that is not of signal identity but of encoder restriction: the control that corresponds here is not a fidelity comparison, is
prove that the harness does not lie in the easy case before believing in the difficult.

### 2.2 Complete example, for the quote `argv`

```
# base (P2, third time): rc=-22, 0 B
ffmpeg -nostdin -y -i m.aptx -map 0:a -c:a aac -ar 96000 -sample_fmt fltp -f ismv -t 8 salida
#   [aac] Unsupported channel layout "2 channels"

# arrangement: rc=0, 17604 B, decoding ffprobe (aacc, 96000 Hz, stereo)
ffmpeg -nostdin -y -i m.aptx -map 0:a -c:a aac -ar 96000 -sample_fmt fltp \
  -channel_layout stereo -f ismv -t 8 salida
```

The 9 complete rows (`argv` of the two tracks, `rc`, bytes, the exact line of the `stderr` that identifies the cause, and the result of `ffprobe`) they're in
`bench/salidas-c25-grafos/resultado_c25.json`.

### 2.3 What this does not close

- **It's not touched `filex/motores.py`** to apply these arrangements in production — it is cause research, no change in behavior. Applying them would require deciding where the production comes from `-channel_layout`/`-ar`/`-vf scale` correct by PAR (coder, entry), not a fixed table: `aac` accepts non-ambiguous layouts of other entries without declaring anything, so the rule is not "declared always", it is "declared when the decoder delivers a layout
  generic”, which is just what the error message itself says — one more case for the project rule **sound the capacity in execution, reading the engine message, not deducting it**.
- **`bmp`/`webp` to `704×576` deforms the appearance** (source 16:9, target 11:9): is the nearest valid size within the macrobloc roof `rv10`, not the one who preserves the aspect relationship `-vf "scale=704:576:force_original_aspect_ratio=decrease,pad=704:576"` the look at the cost of bars — that variant was not measured in this round.
- **`w64 → amr`** (the tenth cell of the residue of C25) it's still closed like in the round 1: two attempts already spent, `Function not implemented` opening `libopencore_amrnb`, codec support failure, not invocation. No reintent.

---

## 3. `C25` — the depth of third-party crudes: closed, and the risk was not the one that seemed to

`bench/invocacion-aristas.md` §11 pending 2: *«All measured are files that ImageMagick himself wrote to 16 bits `.rgb` of 8 bits of another origin would give trash with the same flag, and you don't know how many people have it to 8 bits.»* The rule of the same report is prescribed in §4.1 — *«derives the depth of bytes ÷ pixels... and chooses by MRI, not by
`rc=0`»* — never proved against a crude that was NOT from the convention 16 bits of ImageMagick Q16-HDRI.

### 3.1 Method

A genuinely RGB crude 8 bits/channel, written by **ffmpeg**, not by ImageMagick — another real origin, not a simulation with the same tool:

1. `ffmpeg -f lavfi -i testsrc2=size=96x64 -frames:v 1 referencia.png` — synthetic image with edges and degraded (a single colored image does not distinguish `depth=8` of
   `depth=16` by MRI: there is a need for variation).
2. `ffmpeg -i referencia.png -f rawvideo -pix_fmt rgb24 tercero_8bit.rgb` — the “third cross”»: 8 actual bits/channel, written by a decoder/coder other than that produced all rows of the original table.
3. **The candidate rule, without looking at the origin**: `bytes_totales ÷ (ancho·alto) ÷ 3 canales × 8` — only bytes and geometry, the same information that would be declared by a user in production.
   `18 432 B ÷ (96·64) ÷ 3 × 8 = 8,0` → the rule predicts **8 bits/channel**.
4. Sweep `-depth {8,16}` (the same closed space used by the original report) reading with ImageMagick, and RMSE against the reference with `magick compare -metric RMSE` (pitfall 5:
   never SSIM).

### 3.2 Result

| `-depth` | Reads? | MRI against reference |
|---:|---|---:|
| **8** (the one who predicts the rule) | yes | **0 — exact** |
| 16 (the one who would blindly assume the ImageMagick convention) | **no**: `rc=1`, `unexpected end-of-file` | — (there is no file to compare) |

**The rule is right.** And the fault mode of the opposite direction is more informative than the slope meant: read a crisp NATIVAMENT OF 16 BITS with `-depth 8` (the case
`invocacion-aristas.md` §4.1 already) **consumes half of the file and delivers, in silence, an image with the exact geometry requested and rubbish pixels** — dangerous failure, because it does not warn. Read a genuinely crude **8 bits** with `-depth 16` it does the opposite: asks for double bytes of which the file has, ImageMagick detects it and **refuse to write anything** (`rc≠0`, zero output files). The two depth errors are NOT symmetrical:
about-to take depth (`8→16`) is self-protective; sub-summer (`16→8`) the bytes-by-pixel rule avoids the first by construction (releasing the correct value instead of assuming it) and the second directly cannot occur if the rule applies — only happens if someone steps and assumes it 16 blind, that is just the custom that the table of
`invocacion-aristas.md` §4.2 normalized without wanting to measure only its own seeds.

### 3.3 What this leaves open — and what does NOT close

- **A single format (`rgb` flat, without alpha), one geometry, one external producer (FFmpeg).** It does not prove that the rule is generalized `bgra`/`cmyk`/`bayer`/OTRAS tools (a camera, a scanner driver, MATLAB...), only **the premise of the rule —derivating instead of assuming — is solid against at least one real and non-ImageMagick origin**.
  The original slope was asking *«you don't know how many people have it 8 bits»*: that remains a question of prevalence in the real world, not measurable since this repository, and it continues **PENDING** in that strict sense.
- **No production code has been touched.** It's confirmation that the rule
  *proposed* in `invocacion-aristas.md` §4.1 it doesn't have the hole that the slope 2 feared;
  there is no rule implemented in `filex/` to close.
- **The case `bayer`/`bayera`** (separate balance, §4.3 of the original report: "there is no ideal trivial reference for a CFA mosaic".

---

## 4. Verification

**Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, Python 3.11.9,
`win32` — the interpreter of Windows that requires the pitfall 94/105 for the `skipUnless` platform and code print measure what they say to measure.

**Environment:** Docker up (§0), without GPU taken, CPU shared with worker1 to 100 % loading at the time of the batch.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q
```
→ **453 passed, 3 skipped, 1 failed, 127 subtests** in 244,66 s.

**What was left out and why:** the 3 `skipped` are the honest of always (raster absent from
`bench/salidas-hito6/preparar_h6.py` and `FILEX_PRUEBAS_SIDECAR=1` + card) — no milestone was touched 6/sidecar this round **1 failed** (`test_cancelacion_procesos.py::DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra`)
**it's machine state, not this job**: refurbished in isolation (module alone, without the rest of the suite competing for CPU) da **15 passed en 49,05 s, 0 failed**. It's exactly the way the pitfall is 101 — a watch-sensitive test fails under multi-core containment and passes clean with the quiet machine — and `git status`/`git diff --stat -- filex/` confirm that **this round didn't touch a single line `filex/`**: there's no code change that
he couldn't have broken it.

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe ci/integridad.py
```
→ flaws first with `UnicodeEncodeError: 'charmap' codec can't encode character '\u26ab'` when printing the emoji ⚫ of the summary `inventario` — **is the Windows console on `cp1252`, not the check**: with `PYTHONIOENCODING=utf-8` same order **9/9 checks `OK`** (`citas`, `inventario`, `un-emoji-por-fila`, `trampas`, `informes-registrados`,
`manifiestos`, `secretos`, `binarios`, `en-curso`) and `Todo en orden.`. The environment nuance is explicitly declared because it is just what the pitfalls are 94/104 ask: the same command may behave differently according to something of the environment that is neither the code nor the interpreter — here, the terminal code page.

**Machine state:** declared §0.

---

## 5. Outputs on disk

`bench/salidas-psm-gs-y-crudos/` (33 files, inherited from the previous session — commited upon starting this round, see `MANIFIESTO.md` there) and `bench/salidas-c25-grafos/` (4 files: two scripts, two `.json`; intermediate binaries regenerate to flight and do not version, rule §6 — see `MANIFIESTO.md` there, with `sha256`, exact sizes and orders).
