# Machine-wide GPU locking and its limits

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/lock-de-maquina.md)

**Agent L1 · 23 August 2026 · machine (RTX) 3060 12 288 MiB, Windows 10 Home 19045, Git Bash)**
**Task C26** of `ESTADO-Y-REPARTO.md` §3.C, open by `bench/ppp-y-normalizacion.md` §1.3, **plus the inventory veracity sweep.**
**Fridges tocquered:** `bench/lib/harness.sh` (+232 / −13), `bench/lib/censo_gpu.ps1` (new, 50 lines), `ESTADO-Y-REPARTO.md`, and this report.
**Outputs and logs:** `bench/salidas-lock/`.
**Not one single charge was dropped on the GPU:** `nvidia-smi` lock tests use `sleep` and `ffprobe -version`. G4 I was measuring OCR.

---

## 0. What we need to know, in four lines

1. **The statement of C26 I was incomplete, and that's the main conclusion.** Move the lock to `%TEMP%` **he doesn't close the case that motivated him**: session `D:\Work\research\ASR` **would never use that file**, I'm not sure **excludes the cooperative**; who does not cooperate **he just sees it who looks at the card**. That's why the arrangement has **two halves** and the second is the one that's worth.
2. **The base line of this machine is 3 292 / 3 356 / 3 448 MiB occupied** (min / median / max, **n=90 samples to 1 s**), not the ~2,5 GB says `CLAUDE.md` §2 — **MEASURED**. The case of ASR left **534 Free MiB**. Between the two regimes there is an order of magnitude, so the threshold is not delicate: **is aborted below 6 000 Free MiB**.
3. **The orphan lock existed and is reproduced.** `taskkill /F` **does not execute the `trap`**: the file survives and the next agent expected **900 s** now the lock is inside **Windows PID** and the **image name** of its owner, and the recovery is **1 s** — I'm taking the two figures.
4. **And a limit of the machine that refutes half sentence of `CLAUDE.md`:** *«look at the PIDs before blaming the harness»* **you can't automate all here**. In WDDM `nvidia-smi --query-compute-apps=used_memory` returns **`[N/A]` in the 30 processes** and `nvidia-smi pmon` returns *«The feature is not supported in this configuration»*. **VRAM by PID is not observable.** The census added gives **a list of suspects ordered**, never to the guilty.

---

## 1. What the old lock was doing

`bench/lib/harness.sh` line 7, like she was:

```sh
GPU_LOCK="${GPU_LOCK:-D:/Work/research/FileX/bench/.gpu.lock}"
```

and exclusion, `noclobber` with a `trap`:

```sh
while ! (set -o noclobber; echo "$who $$" > "$GPU_LOCK") 2>/dev/null; do
  sleep 5; waited=$((waited+5))
  if [ $waited -ge 900 ]; then ... return 1; fi
done
trap 'gpu_release' EXIT INT TERM
```

**They use it 47 files** (`bench/salidas-corpus-d4/*.sh`, `salidas-k-motor/*.sh`, `salidas-ocr-ppp/*.sh`, `salidas-ppp-norm/*.sh`, `salidas-phys-multi/*.sh`, `bench/scripts/*.sh`…), so any change is in code share.

Had **three** flaws, and the three are measured below.

### 1.1 Defect 1 — the lock is repository (the one that moved C26)

I was already measured in `ppp-y-normalizacion.md` §1.3: a session of Claude in `D:\Work\research\ASR` occupying **11 754 of 12 288 MiB** left a FileX batch **12 minutes without processing a single image**, with FileX Lock **freely and correctly acquired**.

### 1.2 Defect 2 — orphan lock · **MEASURED** (`bench/salidas-lock/prueba_huerfano_viejo.log`)

Reproduced with the old harness copied to `bench/salidas-lock/harness_viejo.sh`:

```
== 1. arranco un tomador del lock (harness VIEJO) ==
[lock] adquirido por victima
-- contenido del lock: victima 45483
-- winpid de la victima: 11656
== 2. lo mato con taskkill /F /T ==
CORRECTO: el proceso con PID 11656 ... ha sido terminado.
== 3. estado del lock DESPUES ==
HUERFANO CONFIRMADO: el fichero sigue ahi -> victima 45483
== 4. cuanto espera el siguiente agente ==
[bloqueado] GPU en uso por: victima 45483
```

And there's a detail that **makes the PID useless that the lock kept**: `$$` in Git Bash is the **PID de msys (45483)**, not the one of Windows (**11656**). Whoever found the file couldn't check anything with `tasklist`, because the number inside is not the one `tasklist` you know,. **Keeping a PID that doesn't help asking about it is the same as not saving it.**

### 1.3 Defect 3 — `peak_vram` wrote in a fixed-name file

```sh
) > /tmp/_vram_samples.txt &
```

`/tmp` in this Git Bash **is `%TEMP%`** (§2.1), I mean, **shared by the whole machine**: two `peak_vram` at the same time — two agents, or two worktrees — were stepping on the samples. No one had noticed it because `peak_vram` goes inside the lock; but the lock was repository, so the protection was exactly the one that this report comes to fix.

---

## 2. The base line of this machine · **MEASURED**

### 2.1 Where he lives `%TEMP%` from Git Bash

```
TEMP  = C:\Users\krato\AppData\Local\Temp
cd /tmp && pwd -W  ->  C:/Users/krato/AppData/Local/Temp
```

**`/tmp` is `%TEMP%`.** Is used `/tmp` and no `$TEMP` because `$TEMP` comes in Windows form with `\`, and a route with backslashes in a bash redirection is a free pitfall (it is the pitfall 19 with another face).

### 2.2 VRAM at rest — 90 samples to 1 s (`bench/salidas-lock/vram-linea-base.log`)

Normal Desk of this Machine: **active remote desktop session** (structural, not closed), Chrome, Discord, Spotify, Wallpaper Engine, Steam, Epic, Notion, Slack, WhatsApp, Docker Desktop, iCUE, two windows from Claude app.

| Magnitude | min | median | p90 | max |
|---|---|---|---|---|
| **Busy VRAM (MiB)** | 3 292 | 3 356 | 3 397 | **3 448** |
| **Free VRAM (MiB)** | 8 996 | 8 932 | 8 891 | **8 840** |
| **Operation (%)** | 14 | 21 | 45 | **57** |

**Two corrections coming out of here:**

- **`CLAUDE.md` §2 says "the desk is occupied ~2,5 GB is permanently." Today they are 3,3 GB.** It's not a mistake of anyone: it's the base line **depends on what it opened**, and therefore the threshold **can't be a handwritten constant on the harness** without declaring when measured. It goes as a variable of environment with its justified default value.
- **The utilization witness that already existed (`gpu_quiet_check`, threshold «< 10 % held») mark `SUCIA` SIEMPRE on this machine**, because the rest goes 14 to 57 %. It's consistent with what the project already knew (*«with the remote session everything comes out SWITCH, it's structural»*), but has a practical consequence: **a sign that's worth 1 it always doesn't separate anything.** The occupation of VRAM does separate the desk (3,3 GB) of intruder (11,8 GB); non-use.

### 2.3 The hard limit: **VRAM by PID is not observable on this machine**

```
$ nvidia-smi --query-compute-apps=pid,used_memory --format=csv
pid, used_gpu_memory [MiB]
1584, [N/A]
7500, [N/A]
...   (30 procesos, TODOS [N/A])

$ nvidia-smi pmon -c 1
The feature is not supported in this configuration
Not supported on the device(s)
```

It's the known behavior of **WDDM** (the GPU manages the system, not the driver in TCC mode). **Consequences of design, not a detail:** no automation *«look at the PIDs»* you can say **who** the VRAM has been eaten on this machine. The maximum you can do is **list candidates with your order line**, that does say what repository they come from:

```
30208  python.exe  D:\Work\research\edicius-hq\services\api\.venv\Scripts\python.exe -m uvicorn ...
34120  node.exe    "node" "D:\Work\research\edicius-hq\node_modules\.bin\..\vite\bin\vite.js"
```

That's it `bench/lib/censo_gpu.ps1`. **It's a list of suspects, and it's declared as such in the text itself that prints.**

---

## 3. What makes the lock new

### 3.1 Mitad 1 — exclusion

| Before | Now |
|---|---|
| `bench/.gpu.lock` (inside the repository) | **`/tmp/filex-gpu.lock` = `%TEMP%`**, the same file for any copy or *worktree* of FileX of this user |
| Contents: `etiqueta pid_msys` | `etiqueta<TAB>pid_msys<TAB>**winpid**<TAB>**imagen**<TAB>epoch<TAB>cwd` |
| A dead owner left the file forever | Who finds it **check if the owner lives** and he recovers it |
| `gpu_release` erased the file outside of the | **Just erase it if it's yours** (compare the pid), so that it is not taken from whoever has recovered it |

**How it checks if the owner lives, and why so.** `tasklist /FI "PID eq <winpid>"` **and also the image name**. The second is not decorative paranoia: `CLAUDE.md` §3 I'm sure you'll let him know *«A living PID isn't always the one you think»* (all three `soffice` that survived 37 minutes to a `taskkill /F /T`), and in Windows the PIDs are reused. If the PID exists but belongs to `chrome.exe`, **he's not the owner of the lock**: it's a recycled number.

**The race when he gets back** closes with a `mkdir "$GPU_LOCK.robo"`, which is also atomic in Windows: only one of those who expect to delete the orphan file.

**The LEGADO Lock.** Change the Lock site **opens during the transition just the hole that the change comes to close**: a batch torn up before with the old harness continues to take `bench/.gpu.lock` and I wouldn't see the new one, so `gpu_acquire` look **also** the old file: if your owner lives, wait; if he is orphaned, deletes it and follows. It is a twenty lines and disappears alone when there are no old tans left.

### 3.2 Mitad 2 — detection (the one that closes the case of ASR)

After taking the lock — moment in which anyone is occupying the card **is, by definition, someone who does not cooperate**— `gpu_acquire` look at the free VRAM:

| Free VRAM | What it does | Why that number |
|---|---|---|
| **≥ 7 500 MiB** | normal | The floor is observed from the desk **8 840** free; 7 500 remains **1 340 MiB below**, that they are **8,6× the tour of the desk** (156 MiB). Don't shoot it on the desk |
| **6 000 – 7 500** | measures and **mark the batch `SUCIA(vram_libre …)`**, e prints the census | Doubt band: there is a small batch, but the number is not comparable |
| **< 6 000 MiB** | **refuses to measure** (`rc=2`), release the lock and print the census | Above the own cost of the most expensive engine measured (**EasyOCR +4 430 MiB**, `ocr-ppp-nativos.md` §7.2) and **very** above the **534 MiB** that left the case of ASR |

**The decision, and why to abort and not measure:** the documented fault mode **is not "a worse number»**. It's (a)) **an entire batch without result** —12 minutes without processing an image—or (b), worse, **a bad number tagged `limpia`**, that's exactly what happened three times in a day with the noise witnesses (V1 ×6,8 «idle», P1 drift 0,83 with the process witness to ×7,18, P3 ×94,6). **To refuse is zero and reversible; to measure with the card of others costs the batch and, if no one notices it, contaminates a report.** That's why the defect is `GPU_GUARD=abortar`, with three explicit outputs for those who know what he does: `avisar` (measures and mark `SUCIA`), `esperar` (probe to `GPU_GUARD_ESPERA_MAX`, 900 (s) e `ignorar`.

### 3.3 New surface, whole

```
GPU_LOCK              /tmp/filex-gpu.lock     (sobrescribible, como antes)
GPU_LOCK_DIR          /tmp
GPU_LOCK_LEGADO       D:/Work/research/FileX/bench/.gpu.lock
GPU_LIBRE_AVISO_MIB   7500
GPU_LIBRE_MIN_MIB     6000
GPU_GUARD             abortar | avisar | esperar | ignorar
GPU_GUARD_ESPERA_MAX  900
GPU_MARCA_PROPIA      FileX      (lo que distingue un proceso propio de uno ajeno)
GPU_PS                ruta absoluta a powershell.exe

funciones nuevas:  gpu_libre_mib · gpu_ocupacion_ajena · gpu_censo_ajeno
funciones intactas en nombre, firma y contrato:
                   gpu_acquire · gpu_release · measure · peak_vram
                   gpu_state · gpu_quiet_check
```

---

## 4. The test · **MEASURED** (`bench/salidas-lock/prueba_harness_nuevo.log`, `prueba_legado.log`, `compat-run_a_png.log`)

| # | What test | Result |
|---|---|---|
| **P0** | Syntax and 6 functions continue to exist | `bash -n` OK · **6 of 6 present** |
| **P1** | `GPU_LOCK` remains overwritten by environment | **OK** |
| **P2** | Cycle acquire / release | OK; content `prueba-P2|46130|39540|bash|1787490226|…` |
| **P3** | **Orphan Lock**: `taskkill /F` the owner and acquisition of the following | *«HUERFANO detected (because of death-P3' pid 34668 dead): free him»* → **acquired 1 s**. The old man was waiting **900** |
| **P4** | Lock with owner **live** | **20 waiting without stealing.** There are no false orphan positives |
| **P5** | Detection with clear card (8 816 Free MiB) | Arrange |
| **P6** | Detection with the occupied card *(simulated by raising the threshold, without touching the GPU)* | **`rc=2`, printed census, and let the lock go when you're aborting** |
| **P7** | `GPU_GUARD=avisar` | He's a bit too much and he's a bell |
| **P8** | `measure` continues to work and mark VRAM | `[SUCIA(pico 47%)]` in a case and `[SUCIA(vram_libre 8796MiB)]` in the other. **Line format intact** |
| **P9** | `peak_vram` with PID sample file | `pico_vram_total_MiB=3322 rc=0`, without waste |
| **P10** | Census of aliens | 22 processes, ordered by RAM resident, the largest **169 MB** — I mean, **none with CUDA loaded**, consistent with 3 355 Baseline MiB |
| **P11** | Lock **legacy** with owner alive | Wait without acquiring |
| **P12** | Lock **legacy** orphan | It erases, warns and follows |

### 4.1 The compatibility test that matters: **a real script, without modifying**

It is not enough to test the harness against itself **`bench/salidas-k-motor/run_a_png.sh` such as is in the repository**, with `GPU_LIBRE_MIN_MIB=20000` to get the detection to go off and the script comes out of its own `|| exit 1` **before touching the card** (G4 I was measuring):

```
[gpu] OCUPADA por terceros: 8736 MiB libres < 20000 de mínimo
[gpu] censo de procesos ajenos (no se puede atribuir VRAM por PID en WDDM):
CENSO_AJENOS 26 (ordenados por RAM residente; …)
...
[gpu] ABORTO: la tarjeta está ocupada por un tercero. …
rc=1                      <- el `|| exit 1` del propio script
--- lock residual? --- No such file or directory
```

**A script 2026-08-22 against the old harness loads the new, arrives to `gpu_acquire`, gets the return code that waits, it goes clean and leaves no lock.** It's the compatibility evidence, not a guess.

**What has not been tested and declared:** the way **full positive** of a real script — acquire and measure the GPU— **not implemented**, because the order forbids the card and there was an agent (G4) measuring. It is tested by parts (P2, P5, P8 with `ffprobe`), no end to end with CUDA load. **PENDING from the first real batch that someone throws.**

---

## 5. What does not solve this — without ornaments

1. **A lock doesn't force to cooperate with those who don't take it.** It's half the wording of C26 that was false, and it is worth it to be written: **move the file to `%TEMP%` would not have avoided the case of ASR.** What's preventing it is **to refuse to measure**, and that **does not release the card**: the intruder is still there *«he's a bad guy, and you don't know»* to *«don't measure and tell you why»*. It's an improvement of honesty, not availability.
2. **`%TEMP%` it's BY USER, not by machine.** Two different Windows users would have two locks *this is it* project is irrelevant (all agents run as `krato`), but a **mutex with name** Windows would be the right mechanism and **can not be taken from shell** without adding a unit. **PENDING, declared.**
3. **He doesn't cross the VM WSL2.** The `/tmp` ubuntu is another file system. A container using the GPU does not see this lock — today there is none, but the hit 5 he put Docker in the way.
4. **Detection is an instant, not a surveillance.** He looks at himself when he acquires; if the intruder comes **half** of a batch 40 minutes, mark `SUCIA` of `measure` you'll take it on the next call, but the measures already done don't re-label back.
5. **The census names suspects, not guilty** (§2.3). With 22–26 processes and without VRAM by PID, **ordered by resident RAM and already**. If someone wants the culprit really, there is another way (NVML in high mode, or the same way `nvidia-smi` with the GPU on TCC, which on a desktop machine with connected monitor is not an option).
6. **The threshold is of this machine and this day.** 6 000 MiB leaves a base line 3,3 GB. If the user opens a game, the desk is eaten 6 GB and harness will refuse to measure **right** — but someone will read the message as a harness failure. That's why the message says the number you've seen.
7. **Lock only exists in shell.** See §6.

---

## 6. Python hole, declared though not fixed

**MEAN BY Census of the Tree:**

- **None `.py` of the repository calls `gpu_acquire` neither mentions `GPU_LOCK`**: 0 results.
- **15 files `.py` invocation `nvidia-smi`** (the `ocr_lote_*.py`, `docling_lote_*.py`, `survey_norm.py`, `ocr_motor.py`, `whisper_precision.py`, `gpuwatch.py`…), that is, **miden GPU**.
- Most of them are saved because **he throws them a `.sh` that he does take the lock**. **Two:** `bench/scripts/whisper_precision.py` and `bench/scripts/gpuwatch.py` **are not invoked since any `.sh`** — only from `gpu-fase1.md` and `gpu-fase2.md`, or be on hand.

**It's a real hole**: any agent who throws one of those two, or writes a new harness on Python, **use the GPU without lock and without detection**, and the rest of the agents don't know. **I don't fix it here** because modifying 15 arneses ajenos contradice *«a file by agent»*, but it's like a row **C38** the cheap form would be a `filex/…` or a `bench/lib/gpu_lock.py` to redeployment the same four operations **the same file** of `%TEMP%` — lock format is already intended for that (fields separated by tabulator, Windows PID inside).

And the same problem, a layer above: **`filex/` he doesn't have GPU lock at all** (`hito7-superficies.md` §5.4: appearances `nvenc`/`cuda` in the package **are three comments**) → row **N7**.

---

## 7. The sweep of the inventory — count and **address** of error

`ESTADO-Y-REPARTO.md` had **1 009 lines** and **63 rows of open items**. It was dated 22/08 and **his report table was cut off 21/08 at 14:00**.

### 7.1 What was wrong, by direction

| Direction | Rows | What | What did he do to the project |
|---|---|---|---|
| **He said "Over" what was being closed** | **8** | `B12`, `B15`, the **five** duplicate historical rows (`B17`, `B18`×2, `B19`, `B14`) that they carried `🔴 NUEVO` although his replacement closed them three rows higher, and **`M1 · Cabos MCP`** in the §4 | **The project was thought to be more backward than it is.** And it's not safe: `B15` as outstanding **when he had already uncovered an arithmetic failure of one year in the dpi rule** |
| **I didn't record work that already existed** | **15 reports without a single appointment**, that open **24 new rows** | The four milestones (`hito3-mudanza`, `hito4-mcp`, `hito5-documental`, `hito7-superficies`), the three probes (`sondeo-imagemagick/-ffmpeg/-documental`), `consolidacion-4-22ago`, and seven prior to inventory | **The project was believed to be more advanced.** The entire construction of the package `filex/` —four surfaces, 129 tests— **and all his debt** it's the §3.New N |
| **Fake or disfased** | **8** | `C31` (**the two figures were false**), `C24` (it wasn't the wrapper, it was the `--psm`), `B11` (redefined for the second time), `B16` (there's a second cliff), `A7` (already decided in fact by four reports), `C16` (shares corpus with C28), `C5` (the vector is already identified), `G2` in the §4 | **It's the worst of all three**: a row that exists and says something false **leads work towards a problem that is no longer the one**. `C31` called for fixing a `read()` when the guilty one is `d["csv_filas"]`, and called «colision without false positive» to **a false positive alive** |
| **Machine choice** | **21 of 63 rows** | The ones they used `✅` in the state cell instead of a color emoji, plus the `🔴` inside text tagged | A `grep` I was **32 red** and that number **it didn't mean anything** |

### 7.2 Two corrections to what I was told — **refutations, and that's why they're written**

- **«`G2 · Motores restantes` he says without launching.»** **Halfway, and half that fails is the big deal.** An agent **with the label G2** yes, he ran 22/08 — but he did **B17+B18+B14** and wrote `bench/psm-y-rasterizador.md`. **The order B3+B4+B5 it didn't happen**: `bench/motores-restantes.md` **it doesn't exist in the whole tree**, `bench/salidas-marker/` he's got only one `logs/` vacuum and marker, surya and MinerU **they don't have one measure**. The row **stays 🔴**, with clarification. *(Same with «M1», that names **two** agents other than: `mcp-cabos-2.md` the 21/08 and `k-por-motor.md` the 22/08. **Agent labels are being reused and that has already produced a misreading.**)*
- **«The file contradicts itself” — confirmed, with the exact site.** `M1 · Cabos MCP` I said `🔴 sin lanzar` in the §4 while `C4` I said *«CLOSED on 22/08 by M1 (`bench/mcp-cabos-2.md`)»* and `C5` *«half closed»* in the §3. **Fixed.**

### 7.3 How it fits

**87 rows, 87 emojis, one by row and in the last column.** Verified machine:

```sh
awk '/^## 3\. Inventario/{f=1} /^## 4\. El reparto/{f=0} f' ESTADO-Y-REPARTO.md \
  | grep -E '^\| (~~)?\*\*[ABCN][0-9]+'                                          \
  | grep -o '🔴\|🟡\|🟢\|⚫' | sort | uniq -c
      5 ⚫      44 🔴      6 🟡      32 🟢
```

*(The second filter is not decorative: without it **the legend itself tells itself** and they go out 47/8/35/7. Verified.)*

**New wings: 24.** `A9` · `B20`–`B26` · `C32`–`C38` · **section `N` whole (`N1`–`N9`), which is the debt of the package `filex/` and I had no place to live.** There are the three things the order asked to add explicitly: **the process destination lock (N1)**, **the three pitfalls proposed and without applying (N8)** and **the two debts of `filex/sondeo.py` (N2 and N3)**.

They also corrected **two blocks from the §5 «shared context»**, that is the one that sticks in the prompts of new agents and therefore **propagates mistakes**: dpi formula (it was shaped with arithmetic failure) and the GPU lock block.

---

## 8. Proposal `CLAUDE.md` — **not implemented**, go to the END

`hito7-superficies.md` §10 already put the pitfalls on the line **26, 27 and 28**, this would be the **29**, and **depends on the other three getting in first or resuming**; the text is left and the file is not touched.

> **29. The VRAM by PID is not observable in this machine, so “Look at the PIDs” cannot be automated — MEASURED** (`bench/lock-de-maquina.md` §2.3). In WDDM, `nvidia-smi --query-compute-apps=used_memory` returns **`[N/A]` in the 30 processes** and `nvidia-smi pmon` returns *«The feature is not supported in this configuration»*. The only thing that can be attributed is **order line**, which does say of what repository the process comes from: a census by `Get-CimInstance Win32_Process` gives **suspects ordered**, never the culprit, and on the other side: **the total is worth**, because the two regimes are at an order of magnitude —**desk 3 292-3 448 Busy MiB (n=90); the intruder of ASR left 534 Free MiB**—. **Decide by VRAM LIBRE TOTAL, not by PID.** AND **the use is not worth for this**: at rest goes from 14 to the 57 %, so the witness «< 10 %» marks `SUCIA` always and doesn't separate anything.

---

## 9. What opens this report

| # | Pending | Where is it |
|---|---|---|
| 1 | **A real machine lock**: mutex with Windows name, or file outside of `%TEMP%` that crosses users. Today is **per user** | §5 point 2 |
| 2 | **Lock in Python** — 0 of 15 arnes take it; two (`whisper_precision.py`, `gpuwatch.py`) **he doesn't throw them `.sh`** | **C38** |
| 3 | **The lock in `filex/`** — it doesn't exist, and **N1** (the destination lock, also of process) is the same problem with another resource. **Close them with the same mechanism** | **N1**, **N7** |
| 4 | **Verify the positive path from end to end** with actual CUDA load in the first batch that is released | §4.1 |
| 5 | **Calibrate the threshold in another machine**, or do it automatic: today the 6 000 MiB is coming out of a base line of a day. A measurable option: `gpu_acquire` show the base line when the lock is very free and save it | §5 point 6 |
| 6 | **Remove the block from the legacy lock** when there are no sodas ripped off with the old arc | §3.1 |

---

## 10. Files

| File | Description |
|---|---|
| `bench/lib/harness.sh` | The harness, **298 lines** (+232 / −13). `sha256` starts by `dd30e181` |
| `bench/lib/censo_gpu.ps1` | The census of other processes, 50 lines. `sha256` starts by `7788c0f9` |
| `bench/salidas-lock/vram-linea-base.log` | The 90 samples from the base line |
| `bench/salidas-lock/prueba_huerfano_viejo.sh` / `.log` | Reproduction of orphan with the harness **old** |
| `bench/salidas-lock/harness_viejo.sh` | Copy of the previous harness, to be able to reproduce |
| `bench/salidas-lock/prueba_harness_nuevo.sh` / `.log` | P0–P10 |
| `bench/salidas-lock/prueba_legado.sh` / `.log` | P11–P12 |
| `bench/salidas-lock/compat-run_a_png.log` | The compatibility test with a real script without modifying |
| `bench/salidas-lock/censo-ajeno.log` | Departure from the ordered census |
| `bench/salidas-lock/ESTADO-antes-sed.bak` | Backup of inventory before automatic past |

**No binary output.** Everything is `.md`, `.sh`, `.ps1` and text logs.
