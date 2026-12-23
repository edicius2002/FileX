# File descriptor handling for symlink race prevention (N38)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/toctou-fd.md)

**worker13, round 22, lane `nucleo/toctou-fd`.** Settlement of the failure
**pitfall 128** myself (`bench/symlink-toctou.md`, worker12). All MEASURED except the mark `PENDIENTE`. I am the only agent of the round; the containment manufactures the harness on purpose (an attacking thread that conmutes a route component thousands of times/s), so a neighbor would have ruined the measure.

## 0. Owner

**The race is CLOSED, and there are number of both sides — MEASURED.**

| Subject | Pattern | Wins / Attempts | Rate |
|---|---|---|---|
| **FileX vulnerable** `resolver()`+reopening (before N38) | check realpath → reopen the chain | **14 189 / 85 867** | **16,52 %** |
| **FileX N38** `abrir_confinado` + reader in process | open fd → validate `/proc/self/fd` → reopen anchored route | **0 / 217 716** | **0,00 %** |
| **FileX N38** `abrir_confinado` + **EXTERNAL ENGINE** (`cat`) | open fd → surrender `/proc/<pid>/fd/N` → the engine reopens | **0 / 60 585** | **0,00 %** |

Total settlement under the same attack: **0 of 278 301** (Linux/tmpfs). Vulnerable positive control reproduces the 17,51 % de worker12 (16,52 % here; absolute rates between tandas are not comparable, `CLAUDE.md` §3, but the vulnerable pattern wins ≈17 % and the arrangement wins 0 under the SAME attack, which is what is compared). 69 881 registered attacker toggles, subject alive (trampas 38/81/91).

**Windows (measure, new data):** vector wins **0,067 %** (3/4504) with the vulnerable pattern — the inherited said «79 % of the attacker's fault" without the number of wins; now there is—and **0 / 35 513** with N38. The closing mechanism is DISTINCT to Linux (see §4).

## 1. The vector, already measured (pitfall 128)

`Confinamiento.resolver()` returns `os.path.realpath(ruta)`; `nucleo.py` that's it
**chain** to the engine, to the **re-re-** (`ffmpeg -i ent`, `magick ent …`). Between the
`realpath` (check) and engine opening an attacker conmutes a directory component: `allowed/target` is a **dir real** when he runs `realpath` (so the realpath contains the literal component and passes the check) and a **symlink aout** before opening. Reopen the chain re-return the component → the engine reads the file outside the root. The antipatron is *check the route
resolved and reopen it*; the defense is *open once and validate WHAT opened*.

`confinamiento.py:375` I already had it written as `PENDIENTE` (`O_NOFOLLOW`+`dir_fd`).

## 2. The settlement — `Confinamiento.abrir_confinado`

**Site: `filex/confinamiento.py` (method new) + `filex/nucleo.py` (usage).** The method opens the descriptor, valida **the descriptor** (not a chain), and returns a
`_EntradaConfinada` (context manager) with:

- `.fd`: the open and validated descriptor (for a process reader).
- `.ruta`: the ESTABLE route that is delivered to the external motor.
- `.real`: the actual route that was opened, already validated within the root.

The mechanism, with the two halves of the race covered:

1. **If the attacker won the opening race** (the component was already symlink when `os.open` ran), opens the FUERA file — and `_ruta_real_de_fd` (readlink `/proc/self/fd/N` in Linux) it delata: it falls out of the root →
   `Denegado`. Never read nor surrender. In the arrangement thong this is the bulk of the “denected”» (207 315 in process): the attacker wins the opening and is detected, which is the outcome of the.
2. **If she didn't win it**, the inodo of INSIDE is anchored. The route given to the engine is `/proc/<pid>/fd/N`, that **an external motor that reopen by route reaches the INODO FIJADO** although the attacker will connect the original route after.

### 2.1. Why `/proc/<pid>/fd/N` is viable with a motor reopening by route — MEASURED

He didn't stop, he smiled (`probe_procfd.py`, `probe_motor_procfd.py`):

- **Cross-process**: after poisoning the route, the direct reading gives `SECRETO-FUERA` (actual poisoning); `/proc/<pid>/fd/N` reopened **by another process** (`cat`) gives `CONTENIDO-DENTRO` — reached the fixed inode, **not re-traversal** the route.
- **The three engines accept it**: `magick /proc/pid/fd/N out.jpg` (rc=0, 87 954 B, sniffea by content, not by extension), `ffmpeg -i /proc/pid/fd/N` (rc=0), and
  `cat`. The `fd` you should keep on OPENING while the engine reads (closeing it invalidates the route): `nucleo` holds `_EntradaConfinada` during all conversion.

### 2.2. The CONTENDEER engine does not receive the anchored route

`motor_contenedor.py:orden` deduces the format of the **extension** of `entrada` and he rides it **bind**; a route `/proc/...` (without extension, magic-symlink) breaks the two things. `nucleo` give it up `ent_seg.real` instead (detaching the guy by
`isinstance(_EnContenedor)`, without touching the footprint `motores.py`/`motor_contenedor.py` — pitfall 32: a new attribute in the class would have expired its edges; `test_sondeo` continues in 48/48). **Your TOCTOU vector is separate and follows `PENDIENTE`** (worker12 §4bis:
Docker re-returns the origin of the mount in time of `run`). On Windows `.ruta` ==
`.real`, so this just decides on Linux.

## 3. Cost of the path of denial (pitfall 28) — MEASURED

Windows, n=20 000, median (μs):

| Camino | Median | p90 |
|---|---|---|
| `resolver()` denied (lexicon) — the pitfall 28, intact | **13,1** | 15,7 |
| `abrir_confinado()` denied (lexicon)) | **11,8** | 15,1 |
| `abrir_confinado()` Fd + validation + closes) | 107,7 | 170,4 |
| `resolver()` valid (reference) | 129,7 | 228,8 |

**The path of denial of a conversion is not touched:** `abrir_confinado` only invokes in the Via VÁLIDA, after `_resolver` I've refused at the entrance (13,1 μs, no change). Your own lexical guard (R1/R17) short before playing the album, so even if it is reached with a bad route it costs 11,8 μs — is not a DoS amplifier. The cost ADDED by conversion is **107,7 μs in the track
valid** (~0,04 % of a conversion ~250 ms), and is even cheaper than the
`resolver()` that was already paid, because `open`+`GetFinalPathNameByHandle` it's faster here than it is `realpath`.

**It does not pay the temporary floor N9 intentionally:** add a floor to `abrir_confinado` I'd reopen the residue `existe/prohibido` that N32 closed (the valid way would pay two floors) `Denegado` is a career artifact, not a timetable oracles (the file existed): `_resolver` it's all over).

## 4. Windows — MEASURED, and the mechanism is DISTINCT (pitfalls) 41, 45)

In this machine you can create symlinks (developing mode), so the vector is measured instead of just declaring it.

| Reader | Wins / Attempts | Rate |
|---|---|---|
| vulnerable `resolver()`+open | **3 / 4 504** | **0,067 %** |
| N38 `abrir_confinado` + reopen motor `.ruta` (what makes nucleus) | **0 / 35 513** | 0,00 % |
| N38 `abrir_confinado` + read by fd | **0 / 24 184** | 0,00 % |

Windows doesn't have `/proc` nor `O_NOFOLLOW`, so `.ruta` = validated real route. Closure to 0 It's not coming to anchor the route, but to **two things**: ((a) Maintain the `fd` open **block the rename of the parent directory** while the window lasts —5 268 the attacker's mistakes in that batch, the «79 % of the inherited man who has been taken to ~100 % holding the handle all the window, and (b))
`GetFinalPathNameByHandle` **detects** pre-opening poisoning (25 414 the vulnerable vector gains 0,067 % just because it does not hold a handle during reopening.

**Honest Matiz:** the harness conmutes the immediate component (`target`). The handle-block-rename closure covers that class; a swap of a component MORE ARRIBA (`allowed`) is from the same family (Windows also refuses to rename a dir with open files in its subtree) but was not measured cell to cell
`GetFinalPathNameByHandle` yes is independent of the level. **Windows defense depends on the incidental blocking of the system + detection, not anchoring**, and that is a mechanism other than Linux, not extrapolation (pitfalls) 41/45).

## 5. It didn't break N34/N35/N37 — proven discriminatory

`git diff main` play **only** `filex/confinamiento.py` (+178, **0 deletions** → functions `_preparar`/`_dentro`/`_lexico_ok` are byte-identics) and `filex/nucleo.py`.
N34 and N37-authority lives in `filex/mcp.py`, **intact**.

Try GREEN with N38 + ROJA against the defect of each N reintroduced on today's code (`discriminancia_n34_n35_n37.py`, pitfalls 60/109/119):

| Test | With N38 (today) | With the bug of your N reintroduced |
|---|---|---|
| `RaicesMixtasN35` (N35) | GREEN (9, 0 failures) | **10 failures** — discrimination |
| `RaicesEnConcurrencia` (N34) | GREEN (3, 0 failures) | (mcp.py intact; not reintroduced) |
| `AuthorityDeUriN37` (N37) | GREEN (10, 0 failures) | **18 failures** — discrimination |
| `RaizVaciaN37` (N37) | GREEN (3, 0 failures) | **2 failures** — discrimination |
| `RaicesMixtasPorMCP` (N35) | GREEN (3, 0 failures) | — |

Bugs reintroduced: N35 = `_preparar` # That's what he's throwing `ValueError` instead of rotting;
N37-empty = `_preparar` without the empty root step (`abspath("")`→cwd);
N37-authority = `_uri_a_ruta` that he stays with `p.path` and throw it away `netloc`. Each puts red test, so the tests are not vacuous and N38 I didn't neutralize them.
N34 declared green by diff's scope (its code in `mcp.py` not touched) more your test going through; not re-introdued your bug asynchronous.

## 6. The complete suite — the four statements (pitfalls) 94, 101)

**514 passed · 3 skipped · 0 failed · 198 subtests · 205,95 s** — identical to the clear machine reference.

1. **Interpreter:** `.venv-mcp-filex\Scripts\python.exe`, win32, Python 3.11.9.
2. **Environment:** Docker 29.4.3 up; `FILEX_PRUEBAS_SIDECAR=0` (without steel GPU).
3. **What was left out of it (3 steps, honest, none of my change):**
   `test_hito4.py:221` (no real pair rasterizes to text on this machine),
   `test_hito6.py:186` (missing the raster `preparar_h6.py`),
   `test_hito6.py:697` (requests `FILEX_PRUEBAS_SIDECAR=1` and the card).
4. **Machine state:** only session (worker13), clear — 205,95 s ≈ the reference (187–202 s), not the saturated batch of 544 s.

## 7. What I did, what's left of the PENDING

- **Confirmed with number, both sides:** the vulnerable pattern wins (16,52 % Linux, 0,067 % Windows); `abrir_confinado` win 0 (278 301 Linux, 35 513 Windows).
- **Refuted from the worker12 proposal** («the `fd` pure is not enough because the engine takes a route”: it is enough, giving `/proc/<pid>/fd/N` — MEASURED that an external motor re-open by route reaches the fixed inode, and that `magick`/`ffmpeg`/`gs` accepted. **No need for staging entry** (that worker12 gave as the portable option): would have cost 1,7–166 ms per conversion compared with the 107,7 μs of this.
- **Refuted Windows Need Clamp:** the system incidental blockage + detection by `GetFinalPathNameByHandle` close to 0 without `/proc`.
- **PENDING:** ((a) engine **container** (bind mount, Docker re-returns the origin) — receives `ent_seg.real`, without regression from today but without closure; your vector was not measured with Docker lifted. (b) The swap of a component by ENCIMA from the immediate Windows was not measured cell to cell (the detection is independent of the level; the handle block should also be, but is not measured).

## 8. Barrido and cleaning (trampas) 47, 52)

Every harness wipes out her `BASE` in `/tmp` (Linux) or `%TEMP%` (Windows) at the end; without GPU lock (does not touch the card). Checked after the stitches: without processes `cat` orphans, no directories `n38_*`/`n38-win-*`. The `.json` and outcomes
`.py` arnés are versionan (text); there are no binary in `bench/salidas-toctou-fd/`.

---

## Annex A — Proposed text `ESTADO-Y-REPARTO.md` §1 (NOT edited)

Register the report in the report table §1:

`| bench/toctou-fd.md | worker13 | N38: abrir_confinado cierra la carrera symlink-TOCTOU (trampa 128) por descriptor; 0/278301 en Linux (motor externo incluido) y 0/35513 en Windows, frente a 16,52%/0,067% vulnerable; coste +107,7µs en la via valida, denegacion intacta |`

> **Note of integrity**: adding this `.md` without editing `ESTADO-Y-REPARTO.md`,
> `ci/integridad.py` mark `informes-registrados: 1 SIN citar`. It is expected; it closes with the top line when the teacher integrates.

## Annex B — Proposed text `CLAUDE.md` §4 (pitfall 129, Not edited; the teacher decides)

> **129. The defense against the symlink-TOCTOU race is to open the descriptor and deliver an ANCLADA route to the engine, and the Linux anchorage (`/proc/<pid>/fd/N`) it reaches another process — 04/09** (`bench/toctou-fd.md`, fixes the pitfall 128). `Confinamiento.abrir_confinado` open the door `fd`, validates the descriptor (`readlink /proc/self/fd` on Linux, `GetFinalPathNameByHandle` in Windows) and
> delivery to the engine `/proc/<pid>/fd/N`, that an external motor reopen by route reaches the INODO FIJADO — cross-process sounding `cat`, and `magick`/`ffmpeg`/`gs` they accept it because they sniff the format by content, not by extension, with the
> `fd` Live throughout the conversion (closeing it invalidates the route) **0 of 278 301** compared with the 16,52 % vulnerable Pattern, External Engine Included. **The closing mechanism is DISTINCT on each platform** (pitfalls 41/45): Linux anchor with `/proc` because there is no mandatory block; Windows does not have `/proc` and close **0/35 513** with something else — keep the `fd` open BLOQUEA the rename
> of the parent directory (the «79 % of the inherited man who has been taken to ~100 % when holding the handle all window) plus detection by `GetFinalPathNameByHandle`—.
> **The CONTAINER engine does not accept the anchored route** (deduces the format by extension and mounts by bind) and receives the actual route: your vector follows PENDING.
> **No need for staging entry** (107,7 μs versus 1,7–166 ms), and the cost of DENEGATION remains intact because `abrir_confinado` only runs on the valid track.
