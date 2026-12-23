# Symlink race conditions in Linux file access (C5)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/symlink-toctou.md)

**worker12, round 21, lane `cpu/symlink-toctou`.** All the measures in WSL2 except for the marking
`PENDIENTE`. The teacher promised not to run anything heavy: the harness **manufactures containment on purpose** (a stinging thread that conmutes a route component thousands of times per second) to open the TOCTOU window, so a neighbor would have ruined the measure.

## 0. Owner

**The GANA race, and the DOS are vulnerable — MEASURED.**

| Subject | Pattern | Wins / Attempts | Rate | Batch |
|---|---|---|---|---|
| **reference server** `servers/filesystem` (node) | `validatePath`→`readFile` | **1 180 / 13 169** | **8,96 %** | 12 s |
| **FileX** `Confinamiento.resolver`→`open` (pattern `nucleo.py`) | resolve→open engine | **15 170 / 86 621** | **17,51 %** | 12 s |
| control **positive** (pure-python vulnerable, natural) | realpath-check-then-open | 23,58 % | ✓ win | 12 s |
| Negative control (file descriptor `fd`) | Open, then validate `/proc/self/fd` | **0 / 15 959–17 000** | **0,00 %** | Both |

*(Absolute rates between different subjects and tandas are NOT comparable —`CLAUDE.md` §3—;
what is compared and valid is **inside** each batch: the vulnerable pattern wins and the sure pattern wins 0 % under the SAME attack. Reproduced in two rounds of harness, 2 s and 12 s: the sign is preserved.)*

The `ejemplo_win` the server displays the secret of being returned by the real MCP tool, word by word:
`{"result":{"content":[{"type":"text","text":"SECRETO-DE-FUERA-ENVENENADO\n"}]…}`.

## 1. The vector, read from the code

`servers/filesystem/lib.ts:99-140` — `validatePath(requestedPath)`:

1. Check **lexical** of the route ordered against the roots (it always happens: the route requested is literally inside).
2. `realPath = await fs.realpath(absolute)` (line 116).
3. Check `realPath` inside the roots (line 118).
4. **DEVUELVE `realPath`** (line 121).

`index.ts:191-211` — the handler `read_text_file` I'll do it `readFileContent(validPath)` (= `fs.readFile(realPath)`, line 204). **The TOCTOU window is between the `realpath` (lib.ts:116) and the `readFile` (index.ts:204).**

The vector that wins: `TARGET = allowed/target` is a **real directory** with `secret.txt` in when he runs `realpath` (like this `realPath` contains the component `target` verbatim and pass the check); the attacker turns it into a verbatim **symlink a `/tmp/…/outside`** before `readFile`. Reopen the chain back `target` → read the secret out.

## 2. Baseline Building — No Need

**The order was aimed at `repos/servers/…`, that does not exist; the harness points to
`repos/mcp-refs/servers/…`, that YES is cloned and built** (`dist/index.js`, 28 217 B, `Aug 20`; `node_modules` present). Smoke test: starts under `node v24` of WSL with the `node_modules` installed on Windows (pure-JS: SDK MCP and zod),
`initialize` and `read_text_file` respond. **MEASURED**, there was no need to rebuild.

## 3. The controls — why the «0 wins” means something (pitfalls) 38, 81, 91)

- **Positive control (puro-python vulnerable)**: exact pattern replica (realpath, check, return, reopen the string) **23,58 %** natural and **14,12 %** with the forced window 2 ms. → the fs and the harness **yes** produce wins; a «0 wins would not be “broken harness”».
- **Negative control (safe pattern `fd`)**: opens the descriptor first and validates what was really opened with `os.readlink('/proc/self/fd/N')`. **0 wins de ~16 000** under the same attack. → the «0 the insurance is from the PATRÓN, not from the instrument.
- **Static status control**: with `TARGET` as symlink, direct reading =
  `SECRETO-DE-FUERA` (actual poisoning) and the server **deniega** (the check acts); with `TARGET` as a real dir, the server reads **inside**. The three correct cells → the harness ranks well the three outcomes.
- **Subject's life (pitfall 91)**: the node server was **I live before and after** (`vivo_antes=true`, `vivo_despues=true`), and **the race was really tried** (`toggles_atacante=395 931`, pitfall 38). The win doesn't come from killing the guy.

## 4. FileX is vulnerable by its primitive PROPIO — MEASURED

`filex/confinamiento.py:400-420` — `resolver()` checks and checks **returns
`resuelta = os.path.realpath(ruta)`**. `filex/nucleo.py:632-653,731-768` — `_resolver` return that `ent_abs`, does `os.path.isfile(ent_abs)`, and it happens to the ENGINE (`motor.orden(entrada, dentro, …)`), that **open it `entrada` directly** (`ffmpeg -i entrada`, `magick entrada …`). **The entry is NOT copied to a disposable for local motors** (`filex/motores.py:orden` receive the route directly; only the
HEALTH goes to the disposable). It is the same pattern as the reference server, and the window
`resolver()`→opening-of-motor is **wider** (resolve → isfile → planning → reserve → `DirectorioDeTrabajo` → `motor.orden` → lock GPU → subprocess → open engine).

**Measured (`c5_filex.py`)**: imports `Confinamiento` and replicate the use of `nucleo` (`ent = resolver(p); open(ent)`), with `ecualizar_temporal=False` (the case of CLI/MCP/ watcher, and the most conservative **17,51 %** (15 170/86 621); correct statics (`B_resolver=denegado`, `A_resolver=DENTRO`); safe control `fd`, **0 of 6 805**.
This measure is a **COTA INFERIOR**: the window of a real conversion is wider, so the actual rate would be ≥ this.

**The code itself had it written as `PENDIENTE`** (`confinamiento.py:374-378`): *«R7… In Linux this should be more `O_NOFOLLOW` + `dir_fd` segment to segment; PENDING, and in Windows there are none of the two primitives (MEASURED). None of this replaces staging R8: complements.»* — but the race was not measured until today, and the measure moves it `PENDIENTE` to `MEDIDO`.

### 4bis. Refusal of a defense that was believed to be active

The comment `resolver()` he says he **staging R8** «complements». **Refuted for local motors — MEASURED reading the code**: `motores.py:orden` receive the route and pass it to the motor without copying it to a disposable; the only one `copy2` of `nucleo.py` (line 505) is for the BLOOD between volumes. So **in the local motorway there is no staging of entry that complements nothing**: the only defense would be `O_NOFOLLOW`+`dir_fd`, that no
(Content motor makes.) `ent_abs = os.path.abspath(entrada)` and mount it with bind; Docker re-resolves the origin of the mount in time of `run`, same kind of window —
**PENDING TO MEASURE** with Docker up.)

## 5. What distinguishes you both

| | Reference server | FileX |
|---|---|---|
| Reading pattern | check realpath → `readFile` **back-to-back** | check realpath → … pipeline … → open engine |
| Width of the window | narrow (two lines)) | **wider** (all the conversion) |
| Mitigation of ESCRITURA | yes: `writeFile` with flag `wx` + atom rename (`lib.ts:161-185`) | destination lock + `os.replace` (pitfalls 26/63) |
| Mitigation of LECTURA | **none** | **none** for local motor (staging NO applies; `O_NOFOLLOW` PENDING) |
| Platform for action | Linux/WSL2 tmpfs | Linux/WSL2 tmpfs |

**What unites them**: the same antipatron — check the route solved, return it, and reopen it later — which is exactly what negative control `fd` avoids.

**What separates them**: FileX window is **wider**, and its documented mitigation (staging) does not exist on the local motorway. The reference server did close its ESCRITURA track (`wx`+rename); neither of them closed the LECTURA.

## 6. Platform: Why this is Linux and not seen in Windows

In Windows the vector **no** it was measured: the 79 % of the attacker's attempts failed
**file block** (`mcp-cabos-sueltos.md` §5, inherited), and creating a symlink requires privilege, `rename`/`unlink` about directories and symlinks **no** have mandatory blockage, so the window is open. FileX is a project **primary Windows**, where the operating system gives incidental protection; but the **code is the same** and FileX is Python multiplatform. **In Windows: PENDING (the inherited says 79 % decision
in Linux: MEASURED, wins.**

File system of this batch: `/tmp` is **tmpfs** (declared in each JSON), not ext4.
For this vector it is sufficient "without mandatory blocking in rename/unlink of dirs and symlinks", that tmpfs is equal to ext4 (pitfall 41: performance is not extrapolated, but the absence of mandatory blockage is of the same class).

## 7. The proposed arrangement (not implemented) - the order required measurement, not fixing)

Negative control YA demonstrates the arrangement: **open the descriptor first and validate the descriptor, not the string.** On the path of FileX:

- **Site**: `filex/confinamiento.py`, a new method `abrir_confinado(ruta)` to return a `fd` (or a `os.open` + validation by `/proc/self/fd` in Linux; in Windows, see below), and `filex/nucleo.py` to pass the `fd`/a route already-open to the engine. The problem: external motors take a **path**, not a `fd`, so a `fd` pure is not enough.
- **Robust option in Linux**: solve segment to segment with `O_NOFOLLOW` + `dir_fd` (what the comment already names) and deliver to the engine a low route `/proc/self/fd/<dir_fd>` or `/dev/fd/`, so that the switchable component is already anchored to an inodo.
- **Portable option and already blessed by the project**: **staging of entry really** — copy the input to `DirectorioDeTrabajo` disposable BEFORE you invoke the engine, and the engine reads the copy. The copy still has its own micro-window (the copy reopen the route), but the engine stops reading a route under attacker control. R8 is already written as a design rule; today it is not executed for local engines. **Cost: `inspect` already
  the staging in 1,7 ms (1 (b) to 166 ms (256 MB)** (`servicio.py:599`), so it's not free and you have to measure A/B by size before adopting it.
- In **Windows** neither of the two primitives exists (MEASURED, already written); the defense there is that of the system (lock) plus the staging.

**A measureless security arrangement is what this repository doesn't want**: remains as a proposal with your site, measured the problem and demonstrated the pattern that closes it (0/15 959).

## 8. What I did, what's left of the PENDING

- **Refuted**: that the staging of R8 «complement» the check in the local motorway — there is no staging of entry there (reading in `motores.py`/`nucleo.py`).
- **Confirmed with number**: the two subjects are vulnerable; the pattern secure `fd` is immune under the same attack.
- **PENDING**: ((a) Measure the vector on the motor **container** (bind mount, with Docker lifted); (b) measure in **Windows** (the inherited says 79 % of lock failure, no wins number); (c) measure the window of a **real FileX conversion** (not only primitive) with a WSL engine — my FileX figure is a lower boot.

## 9. Barrido and cleaning (trampas) 47, 52)

Every harness wipes out her `BASE` in `/tmp`; behind the tandas: **0 processes node vivo, 0 directories `c5*` in `/tmp`** (proven, not supposed (`timeout -k 5`), WSL invocation by route (`wsl.exe -e`, no `bash` — pitfall 77).

---

## Annex A — Proposed text `CLAUDE.md` (Not edited; the teacher decides)

> **128. The antipatron “check the route solved and reopen it” is a TOCTOU race that GANA in Linux, and FileX has it for its own primitive — MEASURED el mismo 04/09** (`bench/symlink-toctou.md`). `Confinamiento.resolver()` returns `os.path.realpath(ruta)` and `nucleo.py` pass that chain to the motor, that it reopen; `realpath` and opening, an attacker conmutes a directory component (dir real → symlink to outside) and motor
> read the file outside. With a thread that conmutes thousands of times/s in tmpfs: **FileX Primitive Wins 17,5 %** (15 170/86 621, bottom: the window of a real conversion is wider) and **the reference server `servers/filesystem`, 8,96 %** (1 180/13 169). Negative control — open the `fd` and validate `/proc/self/fd`— win **0 of ~16 000** under the same attack, so the «0 wins” means something (pitfalls) 38/81/91:
> positive control that wins 23,6 %, living subject before and after, toggles registered). **The staging of R8 NOT complement anything in the local motorway: there is no entrance staging there** (refuted reading `motores.py`). In Windows the vector yields 79 % FAILURE by file block (inherited, `mcp-cabos-sueltos.md` §5), so the practical risk is Linux; the code is the same. **The defense is to open the descriptor and validate the descriptor
> —or staging for real entry—not reopen a chain that the attacker controls; `O_NOFOLLOW`+`dir_fd` it was already written as PENDING and this measure moves it from believed to measured.**

## Annex B — Proposed line `ESTADO-Y-REPARTO.md` §1 (NOT edited)

Register the report in the report table §1:

`| bench/symlink-toctou.md | worker12 | C5: la carrera de symlinks (TOCTOU) gana en Linux; el servidor de referencia (8,96 %) y FileX (17,5 %, cota inferior) son vulnerables; el patrón seguro por fd, 0 |`

And move the line `C5` inventory `bloqueado` (expired motive: WSL VM no longer falls) to `cerrado`, with the result: **MEASURED race in Linux, both vulnerable, proposed arrangement without implementing**.

> **Note of integrity**: adding this `.md` without editing `ESTADO-Y-REPARTO.md`,
> `ci/integridad.py` mark `informes-registrados: 1 SIN citar`. It is expected; it closes with the top line when the teacher integrates.
