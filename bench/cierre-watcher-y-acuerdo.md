# Folder watcher and agreement checks on the CPU and Docker runner

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/cierre-watcher-y-acuerdo.md)

**Branch:** `edicius2002/filex-cpu-cierre`, base `main`. **Environment:** Windows 10, without GPU (not touched the lock). Docker Desktop raised throughout the batch (`docker info` before you start, image `filex-c13:latest` already present locally). Venvs en `D:\Work\research\FileX\` (the
*worktree* he brings none; nothing was installed in them).

Two rows without relationship between themselves, in the order that requested the commission: `C46` first (§1),
`C42` after (§2).

---

## 1 · `C46` — the two guards of the agreement `spa`/`eng` — **MEASURED**

### 1.1 Starting point, quoted, not rediscovered

`bench/acuerdo-y-cruce.md` §2 measured the deal `spa`/`eng` (`difflib.SequenceMatcher(None, spa, eng).ratio()`) on 8 and refuted it as a rule: **2 diagnostic mechanisms** break the separation 4 of the 8 documents —

- **Silence.** `d3` and `d4e` give 0 characters in the two past (`--psm 3`); `difflib` compares two empty chains and da `1,000` — «perfect agreement» about a real CER 100 %.
- **Incentived replacement.** `d4a` (CER `spa` 0,17 %) and `d4c` (CER `spa` 1,68 %) read almost perfectly in Spanish, but `eng` do not omit diacritics: **replace letters** (`ó`→`é`,
  `ñ`→`N`/`fh`…), and `difflib` penalizes that substitution as if it were two arbitrary characters — agreement 0,735 and 0,542, both below the threshold 0,80.

The report itself writes the precedent to replicate for the two missing guards:
**minimum length not empty** (`filex/verificador.py:5383`, `P9_TOKENS_MIN = 8`) and **a comparison that does not penalize substitutions of a accentuated character** — with explicit warning that it normalizes with NFC/NFKD **already tested and not raise the agreement `d4a` above 0,73** (§2.2 of that report: a different metric was required, not a normalization of the entry.

### 1.2 The two guards implemented

Own Script (not touched `bench/salidas-acuerdo-y-cruce/_c20_acuerdo.py`, it's from another lane):
`bench/salidas-c46-guardas/_c46_guardas.py`.

**Save 1 — `GUARDA_TOKENS_MIN = 8`.** Same pattern as `P9_TOKENS_MIN`: a constant named, checked BEFORE comparing `spa` or `eng` standardized (`norm_acentos`, see 1.3) they have less than 8 tokens, the verdict is `no_aplica` on an explicit basis, not a manufactured agreement. With wide margin: documents affected by silence give **0 tokens**; the rest of the
**12 and 96** — there is no case near the threshold that will force it to calibrate it more thin.

**Save 2 — weighted editing distance (`acuerdo_ponderado`), no `difflib`.** Levenshtein full alignment with cost of **replacement** reduced (0,3 instead of 1,0) when **one of the two characters aligned** is a accented vowel or `ñ` — insertion/boarding continue to cost 1,0 always, because they really indicate text missing or left, not a bad letter read in the same position. `acuerdo = 1 − distancia_ponderada / max(len(spa), len(eng))`,
acquitted `[0, 1]` because no cost exceeds 1,0.

Health control before playing Docker (oiled, on synthetic chains):

| Case | `acuerdo_ponderado` |
|---|---:|
| Identic | 1,000 |
| `sensación` vs `sensacién` (accentuated replacement, 1 character) | 0,967 |
| `sol` vs `sel` (replacement NO accent, 1 character) | 0,667 |
| `año` vs `ano` (ñ→n) | 0,900 |

Confirms the property that requested the order: a accented replacement costs little; a replacement of letters without accent (which is a real discrepancy) continues to cost the normal.

### 1.3 Method of remediation — identical to the original, without varying

Tesseract 5.5.0 **standalone** inside `filex-c13` (not Tesseract embedded in
`gswin64c.exe`), `--psm 3` fixed, `docker run --rm --init --entrypoint timeout --workdir /work` with relative routes (mismes two disciplines already documented: `--init` because without him `timeout` remains of PID 1 and `docker run` gives `rc=125` without running anything; `--workdir` + relative route because with absolute route `tesseract` failed with “could not create TXT output file” 8 documents, to the same native dpi (`magick -density N -units PixelsPerInch`). CER = truth,
via `bench/scripts/ocr_eval.py::norm_acentos` (NFC + lowercases + `[a-z0-9áéíóúüñ ]`, the CANIONIC metric accentuated from the 2026-08-28) against the reference of each document (the four legacy, 79 characters without tildes; family `escaneado_d4`, 610 characters 35 accentuated).

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-c46-guardas/_c46_guardas.py
```

### 1.4 MEASURED: the two guards close the two diagnostic mechanisms, 4 of 4

| Document | dpi | previous agreement (`difflib`) | new agreement (pondered) | tokens spa/eng | verdict | CER `spa` | CER `eng` |
|---|---:|---:|---:|---:|---|---:|---:|
| `patologico_escaneado` | 200 | 1,000 | 1,000 | 12/12 | `bueno` | 0,00 % | 0,00 % |
| `escaneado_d1` | 150 | 1,000 | 1,000 | 12/12 | `bueno` | 0,00 % | 0,00 % |
| `escaneado_d2` | 100 | 0,983 | 0,975 | 13/13 | `bueno` | 30,38 % | 27,85 % |
| `escaneado_d3` | 100 | **1,000** | — | **0/0** | **`no_aplica`** | 100,00 % | 100,00 % |
| `escaneado_d4a` | 200 | **0,735** | **0,969** | 96/96 | `bueno` | 0,17 % | 7,05 % |
| `escaneado_d4c` | 200 | **0,542** | **0,935** | 96/96 | `bueno` | 1,68 % | 10,91 % |
| `escaneado_d4` | 200 | 0,312 | 0,646 | 62/60 | `ruido` | 50,34 % | 59,06 % |
| `escaneado_d4e` | 200 | **1,000** | — | **0/0** | **`no_aplica`** | 100,00 % | 100,00 % |

(Conserved classification threshold of the original: `≥0,80` = `bueno`, `≤0,70` = `ruido`.)

**The four documents breaking the separation are corrected:**

- `d3`/`d4e`: keep it 1 he pulls them out of comparison instead of giving them `1,000` manufactured —
  **`no_aplica` instead of `bueno` false**.
- `d4a`/`d4c`: keep it 2 the rise of the area `ruido`/`banda` (0,735 and 0,542) to `bueno` clean (0,969 and 0,935), online with your real CER (0,17 % and 1,68 %).
- `d4` it continues correctly in `ruido` (0,646, CER 50,34 %/59,06 %) — the margin between the `ruido` higher (0,646) and the `bueno` lower than the six comparable documents (0,935) is of
  **0,289**, far above the ambiguous band 0,70-0,80 of the original method, and no document already falls into that band.

### 1.5 `escaneado_d2` — pre-existing anomaly, verified reading the text, not a third save

`d2` remember tall (0,975) with a CER `spa` of the 30,38 % — at first sight an additional false reading. **It's not one of the two mechanisms that the commission asked to close** (the original report does not mention it in §2.2) and **I was already like this before this round** (0,983 in measurement
`bench/acuerdo-y-cruce.md`): the two guards don't touch him or get worse.

The text was inspected instead of assuming (the project's rule: probe, not deduce):

```
--- spa ---                          --- eng ---
DOCUMENTO ESCANEADO                  DOCUMENTO ESCANEADO

que solo existe como pixeles.        que solo existe como pixeles.

Ín OCR.                              n OCR.

Texto                                Texto

Debe recuperarse co!                 Debe recuperarse cor
```

The actual content is present and correct: what changes is the **order of the lines** that
`--psm 3` (automatic segmentation of page) decided, plus a couple of cut edges (`co!`/`cor` instead of `con`). The two language passes read the SAME reordering — there is no invention of divergent content between `spa` and `eng`, that is just what the deal is designed to detect (`filex/verificador.py`, comment P9: *"the agreement between two passes of OCR with different languages... = recognized text... = invention"*). As a contrast control, it was read
also `d4` (the only `ruido` real of the 6 comparable): there `spa` and `eng` yes, I do —
`"Debe recuperarse co!"` compared with something like `"eo sobre vemtión volúmanes..."` in `spa` against
`"recnicn sobre weiroan wokumarss..."` in `eng` — invented and different words between the two languages, the actual hallucination pattern.

**Conclusion on `d2`:** the agreement correctly classifies it as “not hallucinated”, which is what it measures. The high CER `d2` is a DISTINCT problem (low line order) `--psm 3`), outside the scope of the two guards of this commission and the original report itself **declared, unresolved** — it's not a new improvised guard without asking for it.

### 1.6 Outcome of the rule

**With the two guards set, the agreement separates `bueno`/`ruido`/`no_aplica` correctly in the 8 of 8 documents** (6 with well-qualified verdict against the CER, with margin 0,289 between classes, and 2 properly excluded by the guard 1 instead of making an agreement). The only honest health is `d2` (§1.5): the agreement classifies his absence of hallucination well, but a CER 30 % under the label `bueno` can be read as a "false" reading if the criterion
the truth used is CER-strict instead of hallucination-strict — the evidence of the two readings is declared **you don't decide here which is the right one**, because it's a design decision
`filex/verificador.py`, not of this measurement.

**Proposed rule** (not implemented — `filex/verificador.py` it's the one who keeps it from):

```python
# Substitute of P9_TOKENS_MIN + P3, for spa/eng outside Ghostscript.
GUARDA_ACUERDO_TOKENS_MIN = 8       # mismo patron, P9_TOKENS_MIN
COSTE_SUST_ACENTO = 0.3             # bench/salidas-c46-guardas/_c46_guardas.py
COSTE_SUST_NORMAL = 1.0
UMBRAL_BUENO = 0.80
UMBRAL_RUIDO = 0.70

# verdict:
#   tok_spa < GUARDA_ACUERDO_TOKENS_MIN or tok_eng < ... -> "no_aplica"
#   acuerdo_ponderado(spa, eng) >= UMBRAL_BUENO           -> "good"
#   acuerdo_ponderado(spa, eng) <= UMBRAL_RUIDO            -> "noise"
#   if not - rigid "banda" (does not decide)
```

Data, script and `MANIFIESTO.md` in `bench/salidas-c46-guardas/`.

---

## 2 · `C42` — `test_watcher_n` in `ext4` native WSL2 — **MEASURED, it continues to be unplayed**

### 2.1 Real state before beginning — more advanced than what the commission described

The commission (reduced by quoting `bench/ci-y-contrato.md`) it's for good **three** previous attempts:
`DrvFs` of this *worktree*, `tmpfs` of `/tmp` in WSL2, `overlay2` of a Docker container — and ask for a room, in `ext4` native.

**That fourth attempt is already committed in `main`** (`bench/huella-y-runner.md` §2.1, commit
`42f090d`, ancestor of this branch — verified with `git merge-base --is-ancestor`): with
`TMPDIR=/home/edicius/ext4-tmp` (ext4 real, confirmed by his author with `mount`) but **the code running from `/mnt/c/...` (DrvFs)** and Python 3.14.4, returned **19/19 in green (2 jumped)**.
This fact is declared here instead of repeating the same experiment without knowing it — the pitfall 95 of the project (*"before you believe a block, look if it's already solved"*) applied backwards: before repeating a job, see if it's already done.

**What that fourth attempt did NOT do, and it is just what this commission asks for explicit**: move ALL the repository (code + corpus) to the file system WSL2, not just the `TMPDIR`. That's the real difference between the attempt to `huella-y-runner.md` and here — it is not a fifth redundant attempt, it is the first to close that distinction.

### 2.2 Confirmed `ext4` GENUINE for three independent tracks, before running anything

```
$ wsl.exe -e bash -c 'mount | grep -E " / | /home"'
/dev/sdf on / type ext4 (rw,relatime,discard,errors=remount-ro,data=ordered)

$ wsl.exe -e bash -c 'stat -f -c "%T (%i)" /home/edicius/filex-c42-ext4'
ext2/ext3 (ee3340dacce320d4)

$ wsl.exe -e bash -c 'df -T /home/edicius/filex-c42-ext4'
Filesystem     Type  1K-blocks     Used Available Use% Mounted on
/dev/sdf       ext4 1055762868 13807900 988251496   2% /
```

All three match: `ext4` actual (`stat -f` reports the family `ext2/ext3`, that's like `statfs` identify ext2/3/4 — there's no ambiguity with `mount` and `df -T` saying `ext4` explicit side).
`/home/edicius` is at the SAME assembly point that `/` (there's no line `/home` separate
`mount`): is the native root of Ubuntu installation in WSL2, not a `/mnt/c/...`.

### 2.3 Royal copy of the repository inside `ext4`, without `git clone` (avoid LFS pointers)

`git clone` I would have brought the files from `corpus/` that `test_watcher_n` needs to need (`tipico.png`,
`trivial.wav`, `patologico_bom.csv`) as Git LFS pointers if the remote WSL2 did not have the local store (pitfall) 34) — the REALES files already present in the *worktree* Windows (non-pointed verifieds per size: `tipico.png` 42 855 B, no 130 B):

```
$ wsl.exe -e bash -c '
    DEST=/home/edicius/filex-c42-ext4
    cp -r /mnt/c/.../filex-cpu-cierre/filex "$DEST/"
    cp -r /mnt/c/.../filex-cpu-cierre/pruebas "$DEST/"
    cp -r /mnt/c/.../filex-cpu-cierre/bench/salidas-watcher "$DEST/bench/"
    cp /mnt/c/.../corpus/imagen/tipico.png "$DEST/corpus/imagen/"
    cp /mnt/c/.../corpus/audio/trivial.wav "$DEST/corpus/audio/"
    cp /mnt/c/.../corpus/datos/patologico_bom.csv "$DEST/corpus/datos/"
  '
3,0 MiB copiados
```

Just the subset that `pruebas/test_watcher_n.py` it matters (`filex.cerrojo`, `filex.trabajo`,
`filex.watcher` and its import chain, **all in the standard library** — verified by reading `import`/`from` of `nucleo.py`, `formatos.py`, `servicio.py`, `confinamiento.py`: without third party units, consistent with `pyproject.toml` — pitfall 80). No venv needed inside WSL2: `python3` system (3.14.4) sufficient.

### 2.4 Method Finding, before you set the first result: `TMPDIR` by default WSL2 is `tmpfs`, no `ext4`

`pruebas/test_watcher_n.py` creates your work directory with `tempfile.mkdtemp(prefix=...)`
**without `dir=`** in the classes that matter (`BarridoDeHuerfanos`, `PacienciaDelWatcher`,
`CoherenciaDeclarada`), which solves `tempfile.gettempdir()`. Checked in this WSL2:

```
$ wsl.exe -e bash -c 'python3 -c "import tempfile; print(tempfile.gettempdir())"; mount | grep " /tmp "'
/tmp
tmpfs on /tmp type tmpfs (rw,nosuid,nodev,nr_inodes=1048576)
```

A first run SIN Fix `TMPDIR` would have tried the watcher over `tmpfs`, not about `ext4` — exactly the file system that the second attempt (previous round) already discarded. It was corrected BEFORE reporting anything: `export TMPDIR=/home/edicius/filex-c42-ext4-tmp` (same assembly point `ext4`, verified with `stat -f` on that exact route before using it).

### 2.5 MEASURED: three clean runs, code and `TMPDIR` both of you `ext4` real — Still Not Play

```
$ wsl.exe -e bash -c '
    cd /home/edicius/filex-c42-ext4
    export TMPDIR=/home/edicius/filex-c42-ext4-tmp
    python3 -m unittest pruebas.test_watcher_n -v
  '
Ran 19 tests in 0,111s / 0,328s / 0,094s / 0,107s (cuatro corridas)
OK (skipped=2)          — las cuatro veces
```

**19/19 in green, 2 jumped for the right reason** (`no hay wsl.exe: no se puede medir POSIX` — inside WSL2 there is no `wsl.exe` to invoke; `el primitivo de Windows solo existe allí` —
`os.replace(p,p)` Windows does not apply in Linux), verified by reading the message of each
`skipTest`, not just the count (tramp) 38: record that the condition was given, not only the result. Repeated four times (one with `-v` complete, three control) — **zero failures, zero intermitence**, about the strictest file system of the five proven environments so far: code, corpus and temporary directories, all three in `ext4` genuine.

### 2.6 Balance of the five attempts — the file system hypothesis loses support again

| # | Environment | Code in | `TMPDIR`/temporary | Result |
|---|---|---|---|---|
| 1 | `DrvFs` of this *worktree* | DrvFs | DrvFs | without reproducing |
| 2 | `tmpfs` of `/tmp` in WSL2 | (not stated in the original report) | `tmpfs` | without reproducing |
| 3 | `overlay2` of a Docker container | overlay2 | overlay2 | without reproducing |
| 4 | `ext4` (`bench/huella-y-runner.md` §2.1) | **DrvFs** | `ext4` (`TMPDIR` fixed-wing fixed) | without reproducing |
| 5 | `ext4` (here) | **ext4** | `ext4` (`TMPDIR` fixed, verified) | without reproducing |

**Five environments, five clean results, zero reproductions.** I'm trying 5 is the only one who puts ALL—code, corpus and temporal—on the same `ext4` genuine at the same time, and does not reproduce. The original working hypothesis (*"stability behaves differently `ext4`"*) with this fifth data, weaker than was already behind the room: it is not a difference from DÓNDE the code lives compared with where the time is living, or if the file system of the code
it's DrvFs or `ext4` — with the two controlled variables and in `ext4` the bug still doesn't appear.

**What remains undisposed, exactly as he left the attempt declared 4, and none of the five covers it**: `glibc`/kernel `ubuntu-latest`, the concrete mounting options of the runner, the own **Python 3.11.16** (attempts 4 and 5 ran with them 3.14.4 — there is no `python3.11` installed in this WSL2 shared, and nothing was installed, for the same reason as the attempt 4 he said: it is not
a proper environment of this branch, and the project asks not to install where it is not necessary, or specific containment/parallelism of the runner of GitHub Actions.

### 2.7 Decision: remains declared, not forced

**No writing `skipUnless` new** and it's not your turn `ci/linux-apto.json` (explicit instruction of the order). No fault has been seen with the eyes in any environment — the rule of the project (pitfall 44, and the discipline that the four previous attempts have already been imposed) remains the right one: without seeing it, there is nothing to honestly armor.

**Cleaning:** the working copy (`/home/edicius/filex-c42-ext4`, `/home/edicius/filex-c42-ext4-tmp`) it was deleted after it was finished — it is not part of the deliverable, it is an ephemeral copy for the experiment (it was not touched `/home/edicius/ext4-tmp`, that is from the previous attempt and is not mine).

---

## 3 · Verification of this PR

- **MEASURED — Integral suite**, `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q`:
  **460 passed, 3 skipped, 130 subtests passed, 0 failed**, in 256,59 s. A single run — clean at first attempt, without a second to rule out machine noise (regulatory of the project: the second run is for DESAMBIGUAR a red, not a fixed procedure).
- **Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` = **3.11.9**, the same as seals `filex/sondeo/*.json` (no sound file was touched or fingerprinted on this branch **3.14.4** of the §2 is an environment of WSL2 completely apart, without connection to the sealing or the Windows Suite.
- **Environment:** Windows 10, *worktree* in `C:\`. Docker Desktop **UP** all the way through the (`docker info` before `C46`; without orphan containers later — each `docker run` of
  `_c46_guardas.py` take a ride `--rm`, and none were thrown without `--rm`/`--init`). WSL2 used only for `C42` (§2), in an isolated process that does not touch the Windows suite or the probe.
  Corpus **LFS downloaded** (not pointers): verified by size before copying anything to WSL2.
- **What was left out and why:** the anomaly `escaneado_d2` in `C46` (§1.5, CER high with agreement `bueno` — is not one of the two mechanisms of this commission, declared and not forced to a third guard); the `--psm` of Tesseract 5.5.0 inside `filex-c13` (it didn't swept, same reason as the round 7: mix two questions — pitfall 78); in `C42`, Python 3.11 inside WSL2 (there is no binary installed in this WSL2 shared and nothing was installed) and the GitHub runner himself
  (out of the scope of this machine).
- **Machine state:** without visible containment during the batch — the suite ran clean to the first, without the pattern of containment failures that other rounds declare (pitfall 101). Docker and WSL2 simultaneously without degrading Tesseract times in an abnormal way (1,0-3,5 s by pass, consistent with the figures of the round 7).
- **`ci/integridad.py`:** `PYTHONIOENCODING=utf-8 ...\python.exe ci/integridad.py` → **9/9 in green** (`Todo en orden.`) at the time of executing it, **before writing this report and its
  `MANIFIESTO.md`**. Once added `bench/cierre-watcher-y-acuerdo.md` and
  `bench/salidas-c46-guardas/` (with its `MANIFIESTO.md`), the check `informes-registrados` of that script requires that the name of this file be quoted in `ESTADO-Y-REPARTO.md` — and **"No one writes in the teachers except the consolidation agent"** (`ESTADO-Y-REPARTO.md` §4, "Containment, in a sentence"), rule that this worktree has no permission to step.
  **It declares itself like this, without forcing it**: it's to be expected that `ci/integridad.py` marque
  `informes-registrados` in red until the consolidation registers this delivery, as it happened to `bench/huella-y-runner.md` in the commit `42f090d` de worker2 (quoted in §2.1) before the master checked it out.

## 4. Delivery

`worker9`, CPU/Docker lane. Commit on `edicius2002/filex-cpu-cierre`. No PR is pushed or open — the teacher does.
