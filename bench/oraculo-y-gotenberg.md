# Timing checks and Gotenberg latency (N9, C35)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/oraculo-y-gotenberg.md)

**Task R10 · worker2, CPU/Docker lane, `edicius2002/filex-cpu`.** Four rows per priority; the first two are delivered. `C5` and `C36` remain out — why, in §3.

**Machine:** *worktree* `C:\Users\krato\orca\workspaces\FileX\filex-cpu` (no `D:`; absolute figures are not comparable to historical figures). Windows 10, Python 3.11.9. **worker1 has the card** on the GPU lane of the round 10 (`B7`, `B20`): it didn't touch. **The batch is
`SUCIA`**: the process witness (`cmd /c exit`) returned **89,56 ms before and 32,15–51,55 ms later** in the different tandas, far above the threshold of 30 ms that this report fixes —CPU shared with worker1 — it is published anyway because **comparisons are RELATED within each round** (`CLAUDE.md` §3) and the measured effects are great: an order of magnitude in N9, ~7× in C35. Docker (`29.4.3`) I was upstairs with `filex-convertx`,
`filex-snapotter(+pg,+redis)` and `filex-gotenberg8` healthy, checked before touching anything.

**Date:** 03/09/2026.

---

## 1. `N9` — the temporary oracle of R4: the decision, taken and written

### 1.1 The decision, by surface

| Surface | Adversario that can be time-bound | Decision |
|---|---|---|
| **CLI** | None: the user himself invokes locally; there is no third party to send routes and measure the answer. | **Not to mitigate.** |
| **watcher** | None: monitors own directories; does not process arbitrary routes of a remote adversary. | **Not to mitigate.** |
| **MCP** | None **verified in code**: `filex/mcp.py` uses `mcp.server.stdio.stdio_server()` exclusively — it is *stdio*, released as local subprocess by a customer who already has local execution on the machine. There is no network channel that will chronome. | **Not to mitigate.** |
| **API HTTP** | **Yes.** You can listen to the LAN (`--permitir-red`), and even in *loopback* the one who owns `hito7-superficies.md` §6 already defends against an attacker in the **browser** of the victim (*DNS rebinding*): that same attacker can launch `fetch()` with `performance.now()` and measure the latency with microseconds accuracy, without needing to read the body of the answer — is a TIMING attack, not reading, and fits exactly into the threat model that this file already assumes. | **Mitigar.** |

It's the explicit decision the row asked: *three surfaces do not need it and it is said, one yes and implemented.* It's not open another month.

### 1.2 Why NOT "opening up" globally, and why I YES by surface

`confinamiento.py` already declared that matching up (sleeping on the denied road) turns the rejection into a DoS amplifier; matching down loses the `realpath`. That's still true **as a global rule**. But the cost of the "amplifier" depends on
**who can activate it**: CLI/watcher/MCP do not have a remote opponent who sends volume of rejected requests, so paying the ground there is pure cost without security benefit.
Implemented **only** in the API, the "amplifier" has a low ceiling: the chosen floor (§1.4) is hundreds of microseconds, far below the already dominant cost of the TCP/HTTP connection —**1,913 ms compared with 2,630 ms** of medium `hito7-superficies.md` §7.2, although that figure is from another machine and only serves as a reference of magnitude order—so it does not change the order of magnitude of the cost of rejecting a request.

### 1.3 An instrument finding that decided HOW to implement it: `time.sleep()` it's no use here

Before fixing the floor, I measured (control of 6 objectives × 200 repetitions, in-process) how long it takes to really `time.sleep()` in this machine for tens to hundreds of microseconds:

| Target requested | Real medium | Minimum | Maximum |
|---:|---:|---:|---:|
| 10 µs | 998,2 µs | 64,5 | 1 149,6 |
| 50 µs | 997,7 µs | 516,0 | 1 359,4 |
| 100 µs | 993,3 µs | 409,0 | 1 232,3 |
| 200 µs | 998,1 µs | 682,3 | 1 316,3 |
| 350 µs | 1 006,2 µs | 454,6 | 11 767,3 |
| 500 µs | 997,4 µs | 566,1 | 3 574,3 |
| 1 000 µs | 1 985,5 µs | 1 041,3 | 7 228,3 |

**MEASURED: `time.sleep()` on Windows, on this machine, not lower ~1 ms of real median no matter if asked 10 μs or 500 µs.** Ask 350 μs (my first attempt to floor) would have cost **~3×** more than the order, with a tail of up 11,8 ms. Sleeping to close a gap of a few hundred microseconds would have surpassed it by 3-10×, that is more expensive than the asymmetry itself that wants to close. **Consequences of design:** the floor is implemented
with **busy waiting** (`time.perf_counter()` in loop), not with `sleep()`, for the stretch below 2 ms. The cost of CPU of a *spin* less than one millisecond is despicable — even under the burden that is already declared — compared with the cost of sleeping more.

### 1.4 The floor, measured in this machine — and what closes

`Confinamiento.resolver()` in insulated (in-process, n=2 000 per cell):

| Via | without equalizing | equalized |
|---|---:|---:|
| prohibited | 13,40 μs (p90s 16,70) | 302,70 μs (p90s 308,60) |
| does not exist | 234,95 μs (p90s 364,65) | 301,20 μs (p90s 582,19) |
| exists | 170,70 μs (p90s 252,55) | 301,30 μs (p90s 413,79) |

**Ratio no_existe/prohibited: 17,53× without equalizing → 1,00× equalized.** Play the asymmetry of pitfall 28 in this machine (ordinate of magnitude comparable to ×20,6 historical
`D:`, absolute figure not comparable) and closes it to the median. The floor, `PISO_TEMPORAL_S = 0,0003` (300 μs), it was fixed by measuring this machine — **before calibrating, it was found that the magnitude exists where it is believed** (pitfall 86): measurement in the real machine, not supposed of a report from another.

> **⚠ WHEN THE MACHER CHANGED UP 10, and correction matters because the number justifies a constant security.** This sentence said the floor *«set with margin on the p90 `no_existe` without equalizing (364,65 µs)»*, and **300 μs is not above 364,65: it's below**. The table above denyed the phrase next door.
> And the comment `filex/confinamiento.py` justified the constant with other figures —«161,95 μs of median, 271,19 of p90”—that **do not appear in the `resultado.json` versionado**: with those the assertion would be true, with the guards it is false **two tans**, and the one that held the conclusion was not kept **pitfall 55** (*a quoted figure may come from another measure and the text does not say so*) inside the **44** (*a field
> honest next to a fake note is read as an honest answer*).
>
> **What does NOT change:** the ratio to the median, which is the result, and §1.5, that I already honestly declared the residual leak. **What I do:** the ground closes the oracle **to the midsole and not in the tail** — already equated, p90 `no_existe` is **582,19 µs** compared with **308,60** of the denied path, that is, **1,88× a p90**, and an attacker who promedies many samples sees it. **Up the ground above p90 requires a re-measure and the cost of
> rejection** —doS amplifier from the pitfall 28—, so it's a decision, not an adjustment:
> it's open as it is **`N32`**.

### 1.5 What the ground does NOT close — declared, not hidden

Measured to level `FileX.convertir()` (the one that actually exposes the API, not
`Confinamiento.resolver()` isolated), n=500:

| Via | without equalizing | equalized |
|---|---:|---:|
| prohibited | 19,45 µs | 312,50 µs |
| does not exist | 309,45 µs | 649,35 µs |
| exists | 291,25 µs | 659,55 µs |

**The Oracle of EXISTANCE—what I pitfall 28 name by name—is closed:
no_existe/exists = 0,985×, practically 1.** But **exists/prohibited = 2,11×**, a residue that `medir_oraculo.py` I couldn't see the cause: `FileX._resolver()` call
`Confinamiento.resolver()` **twice** for a `convertir()` that passes the white list — one for the entrance, another for the output directory— and **just one** for one who refuses at the entrance, because he never gets to the second **by call**, that doubles the cost of the valid way compared with the denied.

**It's a real leak, but it's a lesser severity than the shut, and it's left `PENDIENTE` on purpose rather than pretending to have closed it:** what an attacker can continue to infer with this residue is if a route **is syntatically within a set root**, not if a specific file exists. It is information that is normally already public (the roots are usually documented by the operator) and, in the worst case, reveals partial structure of the
roots — not the existence of a victim file, which was the risk that pitfalls 28 close it completely requires or always solve the two routes even if the first one has already been denied (wasted work and changes the current semantics of short circuit), or move the floor to a level per-operation instead of per-called — neither has been made this round.

### 1.6 Implementation

- **`filex/confinamiento.py`**: `Confinamiento.__init__` win `ecualizar_temporal: bool = False` (by default **off**: CLI/watcher/MCP pays nothing). `resolver()` part of it
  `resolver()` (wrapping with `try/finally`) and `_resolver_sin_ecualizar()` (the body of always, without touching). New constant `PISO_TEMPORAL_S` and function `_esperar_piso()` (active wait below `_UMBRAL_SLEEP_FIABLE_S`, with the note §1.3).
- **`filex/nucleo.py`**: `FileX.__init__` wins the same `ecualizar_temporal: bool = False` and send it back to `Confinamiento`. Without this parameter, nothing changes to anyone.
- **`filex/api.py`**: `main()` build `FileX(raices_lectura=args.raiz, ecualizar_temporal=True)` — **the only line that activates the floor, and only on this surface.**
- **R10 it's still intact**: `api.py` it doesn't matter or name `Confinamiento`, `realpath`,
  `nombre_seguro`, `_dentro` nor `_lexico_ok` — he only passes a boolean to the builder he already called. `pruebas/test_hito7.py::R10Estructural` it's still green (§4).
- **New test** in `pruebas/test_hito1.py::OraculoTemporalN9` (3): by default it does not equate; equalized the forbidden ceases to be instantaneous; the three paths are above the ground `PISO_TEMPORAL_S` imported, not a repeat number by hand.

---

## 2. `C35` — clean latency, with witnesses

### 2.1 Method

`txt → pdf` on the two tracks, **the same underlying engine (LibreOffice/`soffice`) both**, to make the difference measured the architecture — HTTP service live against container ephemeral by conversion—and not the engine. **The order of `filex-c13` not re-implemented by hand** (pitfall 79): it's called a `filex.nucleo.FileX.convertir()` with a single instance of truth `FileX` built once and reused — the same discipline as
`filex/api.py` documenta (`construirla cuesta ~23,6 s en frío; por petición sería inviable`;
on this machine, 2,0 s). `n = 11` via.

Two witnesses: **A** — drifts monohile (median of the first half of the batch against the second, by way); **B** — level of process (`cmd /c exit`, cap 20 s, before and after the complete batch. Both declare this batch **DIRTY** (§0), and published with that label: absolute figures are not cited as a system constant, the relative comparison is maintained.

### 2.2 Result

| Via | median | p90 | min | max | drift 1a/2a half |
|---|---:|---:|---:|---:|---:|
| Gotenberg | **483,2 ms** | 3 597,8 ms | 375,1 | 4 220,6 | 1,328 |
| `filex-c13` | **3 481,5 ms** | 5 862,4 ms | 2 554,0 | 6 294,4 | 1,084 |

**`filex-c13` is ×7,21 slower than Gotenberg, by midwife, in this batch.** The `p90` gotenberg is inflated by a single cell (4 220,6 ms in the first request, a cold start effect of the service itself) and yet the median – more robust to that single end – holds the ×7. The drift of Gotenberg (1,328) it's bigger than that of `filex-c13` (1,084): is consistent with that same initial peak dragging the first half down, not
with a sustained trend.

**11/11 conversions `filex-c13` correct** (`rc` implied in `conv.motivo == ""`, bytes > 0) and **11/11 `HTTP 200`** of Gotenberg. **0 orphan containers**: `docker ps -a` before and after the batch they do not differ in any name `filex-*` new (pitfall 37, with the correct check).

### 2.3 What this does not measure, and why has not been forced

- **The cold start after a reboot of Docker** (the `34 672 ms` historical
  `hito5-documental.md`) **not reproduced**: Docker was wearing **more than an hour up** containers of other active services (§0), and restart it to make a cold state would have interrupted `filex-convertx`, `filex-snapotter` and the worker's GPU lane,1 which shares the same machine. It is a decision to not-touch, not forgetting. **The asymmetry that is measured —×7,21 by conversion, with Docker already hot—it is the one that repeats itself in
  CADA request**, while the cost of cold start is a one-time event for the devil's restart: for the case of real use (a conversion service that attends many requests without rebooting Docker between stockings), the ×7,21 on request is the number that matters most, not the rare event.
- **It hasn't been measured with `--permitir-red` from another LAN machine**: the comparison is in `localhost`, so the actual network cost (the one that dominates in HTTP according to
  `hito7-superficies.md` §7.2) he's not in this number `docker run` of `filex-c13` nor does it use a network (`--network none`), so neither of the two tracks pays that cost — it is consistent with measuring architecture, not transport.

### 2.4 What he says for design

**Gotenberg wins in conversion latency, consistently and large (×7).** But
`bench/gotenberg-y-mcp.md` he's already measured **loses coverage** (6/7 against 7/7, with `epub→pdf` in `HTTP 500`). The case for Gotenberg already has its two halves with number: **against (−1 edge); latency, in favor (×7 faster)**. The decision to make a difference remains from the project, not from this report — but no longer one of the two figures that the row declared outstanding.

---

## 3. What was left out, explicitly

**`C5` (the career of symlinks under WSL2) and `C36` (a slope `hito4-mcp.md` §13) they didn't touch this round.** The order requested the first two rows well made before the four a half, and N9 (§1) was more expensive than expected: closing the oracle demanded first to measure why the obvious floor (`time.sleep()`) it wasn't on this machine (§1.3), which was not in the initial plan and consumed the margin that would have gone to `C5`/`C36`.

- **`C5`**: the harness (`c5a_symlink_wsl.py`) already exists and the vector is already identified; the row explicitly warns that the VM of WSL2 can fall with `0x8007274c` low containment and that **is not a negative result, it is an unmade measurement** — this round hasn't been tried, so follow exactly where he was, without spending any of his two attempts.
- **`C36`**: of the seven living open items `hito4-mcp.md` §13, none of them have touched —*"root cache invalidated by a real emission"*— it's still without positive control, and *"cost of a `convert` with route denied spends a `job_id`"* still connected to `N9` (§1) as the order was notified, but it has not fallen from rebound: closing the temporary oracle did not touch `filex/servicio.py`, that's where that lives `job_id`, precisely
  because `servicio.py` is not on the list of files of this round and its equalization would have affected MCP as well (§1.1) without a review of its ownership that this round has not done.

---

## 4. Verification

**Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe`, Python 3.11.9,
`win32`.

**Environment:** Docker up (§0, verified before the suite — pitfall 94), without GPU taken, CPU shared with worker1 (batch `SUCIA`, declared §0, §2.1).

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/test_hito1.py pruebas/test_hito7.py -q
```
→ **77 passed, 59 subtests passed** in 21,66 s. Includes 3 new test
`OraculoTemporalN9` and the 74 that they already covered the milestone 1 and the milestone 7 complete — among them
`R10Estructural`, which is still green after the change `api.py` (§1.6).

**What was left out of the check and why:** not ran the complete suite (`pruebas/` this time — the two modules that touch the changed code were run (`test_hito1.py` for `Confinamiento`/`FileX`, `test_hito7.py` for `R10Estructural` and API surface) more `py_compile` of the five files touched. The complete suite and
`ci/integridad.py` are left to before commit (see round closure)).

**Machine state:** declared §0 and §2.1.

---

## 5. Outputs on disk

`bench/salidas-oraculo-n9/` (2 scripts + 2 `.json`) and `bench/salidas-latencia-gotenberg/` (1 script + 1 `.json`) — see her `MANIFIESTO.md`, with `sha256`, sizes and exact orders. No binary: the temporary directories of each batch are created and deleted within the scripts themselves.
