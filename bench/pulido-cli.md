# Command-line interface refinements

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/pulido-cli.md)

Agent **worker5**, 03/09/2026. Branch `edicius2002/filex-cli`, base `main` in `873942c`.
Unique file tocado: `filex/cli.py`. Zero changes in `nucleo.py`, `verificador.py`, `api.py` no other module — confirmed with `git status --short` before you start and `git diff --stat` when it's over.

> **Summary: two actual Python tracebacks and a documented form of use that was carried by DEATH from the first commit, the three within my single file — ARRIVALS. An inconsistency of output code between `destinos` and `convertir`/`plan` — DOCUMENTED, not blindly corrected because changing a `rc` it breaks the one who already reads it.** The three arrangements are tested against the actual CLI, not deducted. The suite runs clean (`460/460`, and the only failure of a second
> cum isolated as machine noise other than this change — see §3) and `ci/integridad.py` gives 8/9, with the only red expected to be unable to touch `ESTADO-Y-REPARTO.md` (see Method).

---

## 0. Executable summary

| # | Finding | Severity | Action |
|---|---|---|---|
| 1 | `filex a.png b.webp` (short form without `convertir`) **it never worked, ever since the hit commit 1**: `argparse` with a coat `SystemExit(2)` before the code that implements it comes to run | product bug | **ARREGLADO** |
| 2 | `--params` with valid JSON but not-object (`42`, `"texto"`, `[1,2]`, `true`) I was **Python traceback without capturing**, `rc=1` | product bug | **ARREGLADO** |
| 3 | `--params` invalid with `--json` post: the error comes out as **text by plan `stderr`** and `stdout` remains **empty** — there's no JSON to stop | adoption friction | documented, unchanged (see §2) |
| 4 | Same source and destination format: `camino intentado: ` with nothing behind | cosmetics | **ARREGLADO** |
| 5 | A destination format that no engine can write gives `rc=2` in `destinos` and `rc=1` in `convertir`/`plan` — the same mistake, two codes | design inconsistency | **DOCUMENTED, uncorrected** (measure impact before) |
| 6 | Only `convertir` has `--json`; `motores`/`destinos`/`plan` no | product omission | documented as finding |
| 7 | `import os` without using `cli.py` | cleaning | **ARREGLADO** |

All the board is **MEASURED**: executed against the actual CLI in this machine, with the output copied below, not deducted from reading `argparse`.

---

## 1 · Output codes

**Table complete**, already dumped also to the `docstring` of `main()` in the code itself:

| Code | Meaning | Who's returning it |
|---|---|---|
| **0** | Success. Includes: aid shown (without subcommissioning and without subcommissioning 2 positional arguments), `--version`, `-h`, `motores`, `destinos` with destinations found, `plan` with a path found, and `convertir` when `Conversion.ok` it's true | `main()`, `_inventario`, `_destinos`, `_plan`, `_convertir` |
| **1** | Failure **business**: the request was understood but could not be fulfilled — rejected conversion, `plan` without a road, `destinos` of a known format without achievable destinations | `_destinos`, `_plan`, `_convertir` |
| **2** | Error **use/entry**: what `argparse` generates on its own (a hold that is missing, subcommand invalid, `--foo` not recognized) more what validates the code itself — `--params` it's not valid JSON, `--params` is valid JSON but not an object (new, see §3), `destinos` with a format outside the vocabulary, and `FileX()` he couldn't pull it off (`--raiz` invalid) | `argparse` (automatic), `main()`, `_destinos`, `_convertir` |

**A nuance that wasn't written anywhere and now it is** (in the `docstring`): `rc == 0` in
`convertir` **no** means "perfect conversion", means `Conversion.ok`. The verdicts
`ok`, `ok_parcial` and `aviso` share the same `rc=0` — property `Conversion.veredicto` (`filex/nucleo.py:550-560`) only distinguishes between them when `ok` it is true, and that distinction **does not reach the output code**, only to the text (`[ok_parcial]`) or the key
`"veredicto"` JSON. A CI script that only looks `$?` he doesn't know if there was a reported loss; he has to read `veredicto` (or, in `--json`, the homonymous key).

### The actual finding: two identical conditions, two different codes

`_destinos` validates the source format against global vocabulary (`formatos.conocido(ext)`, `filex/cli.py:48`) **before** to play the graph, and if you don't know it,
`return 2`. `_plan` and `_convertir` **they don't make that validation at any point**: they ask for a path to the graph directly, and if there is no motor to write that destination, it is indistinguishable from any other unreachable destination — `return 1`. Verified against the actual CLI, with a format that does not exist in any vocabulary:

```
$ filex destinos xyzinventado
formato desconocido: 'xyzinventado'
rc=2

$ filex convertir corpus/imagen/tipico.png salida.xyzinventado
NO CONVERTIDO — ningún motor disponible escribe 'xyzinventado'
rc=1

$ filex plan corpus/imagen/tipico.png salida.xyzinventado
NO HAY CAMINO — ningún motor disponible escribe 'xyzinventado'
rc=1
```

Is the **same mistake of the user** —order a format that FileX does not know—with two different output codes according to the subcommissioning. **I don't correct it**: the instruction of the order is explicit — changing a `rc` without measuring the impact breaks any script that already depends on the current behavior of either side—and there is no way to measure "what scripts exist outside this repository." It is declared as a finding, in the report and in the
`docstring` of `main()`, so that the next round that can coordinate a contract change will decide with the data on it.

---

## 2 · `--json`: consumerity audit

### It's JSON valid in ALL cases?

**Almost.** With a conversion that comes to `fx.convertir(...)` —whether or not the input file is in place, whether or not it is on the way, whether it is successful or the engine is infeasible—the `stdout` is pure JSON and the warning `--raiz` (if applicable) goes by `stderr`, never mixed. Checked with separate flows:

```
$ filex convertir no-existe.png salida.webp --json 1>stdout.txt 2>stderr.txt
$ cat stdout.txt
{
 "entrada": "no-existe.png", "salida": "salida.webp", "ok": false,
 "veredicto": "fallo", "motivo": "ruta no accesible", "aviso": "",
 "camino": [], "saltos": [], "descartados": []
}
$ cat stderr.txt
aviso: sin --raiz no hay lista blanca (denegar por defecto está desactivado)
$ python -c "import json; json.load(open('stdout.txt'))" && echo JSON_VALIDO
JSON_VALIDO
```

**The real hole is BEFORE you get there.** Validation of `--params` occurs in `_convertir` before looking `args.json`, so a `--params` invalid with `--json` post **does not produce JSON at all**: `stdout` it is empty and the error comes out as plain text by `stderr`, with
`rc=2`:

```
$ filex convertir a.png b.webp --params '{esto no es json' --json 1>stdout.txt 2>stderr.txt
$ cat stdout.txt
(vacío)
$ cat stderr.txt
--params no es JSON válido: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```

A consumer who assumes "con `--json` there's always JSON in there `stdout`» breaks up here with a
`json.loads('')` → `JSONDecodeError`. **I don't change** in this round — wrap up the error
`--params` in the same object JSON is a schema decision (what keys does a mistake that never attempted to convert?) that is not explicitly asked and interacting with the next point—but it is declared: **today, `--json` only warrants JSON when the file
`--params` in itself stopped.** It's exactly the same bug family that motivated the second settlement of the §3 (the crash with JSON valid non-object: the CLI input validation and the CLI output format commitment are two independent code paths that are not spoken.

### The scheme is stable between `ok` and `ok_parcial`/`fallo`?

**Yes, in the top-level keys.** I compared the JSON to a failed conversion before I tried anything (`entrada` non-existent) against one who comes to run a motor and leaves
`ok_parcial`:

| Key | `fallo` (not accessible route) | `ok_parcial` (png→real webp) |
|---|---|---|
| `entrada`, `salida`, `ok`, `veredicto`, `motivo`, `aviso` | present | present |
| `camino` | `[]` | `["png", "webp"]` |
| `saltos` | `[]` | list with 1+ objects `{arista, motor, rc, ms, veredicto, cobertura, hallazgos, sobrantes}` |
| `descartados` | `[]` | list `{camino, motivo}` |

The seven top-level keys are **always**, with empty value (`""`, `[]`) when they do not apply — never absent, never `null` a consumer who does
`d.get("saltos", [])` more is belt and straps, not a need: the key is already.

**And follow the rule of the project not to return `stderr` raw — verified, not supposed.** The dictionary of each step in the JSON includes `s.motivo` (the channel already thought for external consumption, according to the `filex/invocacion.py:121`: *«a response for a model uses
`motivo`, no `err`»*) and **excludes** `s.err` (the `stderr` crude engine, which does appear in the text mode with `-v/--verboso`, never `--json`). Checked reading the dictionary that builds `_convertir` (`filex/cli.py:107-112`): the key `err` he's not on the list.

### The three subcommands have `--json`?

**No — just `convertir`.** `motores`, `destinos` and `plan` they don't accept `--json` at all:
passing it causes a mistake `argparse` (`unrecognized arguments: --json`, `rc=2`), not an alternative output:

```
$ filex motores --json
filex: error: unrecognized arguments: --json
rc=2
$ filex destinos png --json
filex: error: unrecognized arguments: --json
rc=2
$ filex plan a.png b.webp --json
filex: error: unrecognized arguments: --json
rc=2
```

**It's a real omission, not a documented decision.** `destinos` and `plan` in particular, the type of query that a pipeline would want to automate («what formats do I come from X?», «what way would it be used?») and today only give text for humans. I do not implement it in this round — adding a new JSON scheme for three subcomandos is an API design decision, not a polished one, and the order asks to audit, not to expand surface—but it remains as a recommendation
explicit for the following.

---

## 3 · Cases limit, tested against the actual CLI

Each block is a real transcript (`stdout`+`stderr` combined except otherwise stated), not a description of what "must" pass.

### Input file that does not exist

```
$ filex convertir no-existe-de-verdad.png salida.webp
aviso: sin --raiz no hay lista blanca (denegar por defecto está desactivado)
NO CONVERTIDO — ruta no accesible
rc=1
```

Message of course, `rc=1` (business Mistake). The same message (“unaccessible”) produces it a file that exists but is outside a confined root with `--raiz` — is **intentionally** (R4 in `CLAUDE.md`): distinguishing “no exists” from “prohibited” converts the converter into an oracle of what is in the other disk. It is not a new finding, it is a rule of the already known project that
I confirmed that it is still applied in the CLI.

### Fate format that no engine can write

```
$ filex convertir corpus/imagen/tipico.png salida.formatoinventado999
aviso: sin --raiz no hay lista blanca (denegar por defecto está desactivado)
NO CONVERTIDO — ningún motor disponible escribe 'formatoinventado999'
rc=1
```

Message of course. See §1 for code inconsistency with `destinos` on the same situation.

### `--params` with invalid JSON

```
$ filex convertir a.png b.webp --params '{esto no es json'
aviso: sin --raiz no hay lista blanca (denegar por defecto está desactivado)
--params no es JSON válido: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
rc=2
```

It was well managed — clear message, `rc=2`. **What was NOT covered** it's JSON
*without any valid* but a guy who's not an object before the arrangement of this round:

```
$ filex convertir corpus/imagen/tipico.png salida.webp --params '42'
aviso: sin --raiz no hay lista blanca (denegar por defecto está desactivado)
Traceback (most recent call last):
  File "filex\cli.py", line 216, in <module>
    raise SystemExit(main())
  File "filex\cli.py", line 212, in main
    return args.func(fx, args)
  File "filex\cli.py", line 91, in _convertir
    conv = fx.convertir(args.entrada, args.salida, pedido, timeout=args.timeout)
  File "filex\nucleo.py", line 650, in convertir
    pedido = dict(pedido or {})
TypeError: cannot convert dictionary update sequence element #0 to a sequence
rc=1
```

Reproduced with four valid JSON values and non-object: `42` (`TypeError: 'int' object is not iterable`), `"texto"` (`ValueError: dictionary update sequence element #0 has length 1; 2 is required`), `[1,2,3]` (`TypeError: cannot convert dictionary update sequence element #0 to a sequence`) and `true` (`TypeError: 'bool' object is not iterable`) — the four with full traceback, `rc=1` indistinguishable from any real program error. `null` it's the only one
exception **no** revitalize: `dict(None or {})` falls on the side of the `or` and da `{}`, so
`--params null` today (and will continue to be equivalent) to not passing `--params`.

**Cause:** `json.loads()` accepts any JSON top-level value, not just objects; `_convertir` I was just catching `JSONDecodeError` (syntax failure) and let the rest pass without checking the type until `filex/nucleo.py:650` try `dict(pedido or {})` about something that is not a mapping or `None`.

**Fixed** in `filex/cli.py`, with a checkup `isinstance(pedido, dict)` right after
`try/except` existing, same `rc=2` that the case of JSON invalid (is the same family of error: "What you gave me in `--params` it's no use»):

```
$ filex convertir corpus/imagen/tipico.png salida.webp --params '42'
aviso: sin --raiz no hay lista blanca (denegar por defecto está desactivado)
--params debe ser un objeto JSON ({...}), no int
rc=2

$ filex convertir corpus/imagen/tipico.png salida.webp --params '[1,2,3]'
--params debe ser un objeto JSON ({...}), no list
rc=2
```

Also tested `null` still works as before (there is no regression) and the case
`ok` normal (`{"ancho":800}`) not affected.

### Without `--raiz`

Confirmed in text mode and in `--json`, with separate flows to check it out (not heard): the warning **always** exits via `stderr`, never plumes in the JSON `stdout` (see the block §2). An additional detail I checked and it is not a failure: the notice **only** appears for the subcommand `convertir` (`filex/cli.py`, condition `args.orden == "convertir"`);
`motores`, `destinos` and `plan` they don't show it even if they don't get it `--raiz`. It is correct by design — those three subcomandos do not read or write any user files, so there is no confining that notices missing.

### `filex convertir` without arguments, and with only one

```
$ filex convertir
usage: filex convertir [-h] [--params PARAMS] [--timeout TIMEOUT] [--json] [-v] entrada salida
filex convertir: error: the following arguments are required: entrada, salida
rc=2

$ filex convertir entrada.png
usage: filex convertir [-h] [--params PARAMS] [--timeout TIMEOUT] [--json] [-v] entrada salida
filex convertir: error: the following arguments are required: salida
rc=2
```

Both are messages of `argparse`, in English (as the commission itself clears, it is not the project code), of course, with `rc=2`. No tracebacks.

### Additional Finding did not explicitly order, but discovered really testing: the short form was dead

The comment in the code itself (`# «filex a.png b.webp» sin subcomando: la forma corta del hito 1`) documents a functionality that **never executed, since the commit `6e66406` (Milestone 1)**. Prior to settlement:

```
$ filex corpus/imagen/tipico.png salida.webp
usage: filex [-h] [--version] [--raiz RAIZ] {convertir,motores,destinos,plan} ...
filex: error: argument orden: invalid choice: 'corpus/imagen/tipico.png' (choose from 'convertir', 'motores', 'destinos', 'plan')
rc=2
```

**Root cause**, confirmed by reading the code and playing on a Python console:
`add_subparsers(dest="orden")` of `argparse`, although it's not `required=True`, go on **validating** any value that appears in that position against the list of subcommissions as soon as
`p.parse_args(argv)` he sees it — and `corpus/imagen/tipico.png` is not `convertir`, `motores`,
`destinos` nor `plan`, so `parse_args` up `SystemExit(2)` **within the call itself**, on the line `args = p.parse_args(argv)` of `main()`. The code block that should rewrite `argv` with `convertir` front (`if args.orden is None: ...`) lives **after** of that line and never reach when there is 2 loose arguments. The interpreter never executes that block. Confirmed with `git show
6e66406:filex/cli.py`: el código muerto es idéntico al del primer commit, once meses de historia sin que nadie lo ejercitara (no hay ninguna prueba en `pruebas/` que invoque `cli.main()` with only 2 positional arguments).

It's not a traceback — it's worse in one sense and better in another: **worse** because the error message ("invalid choice") does not give any track that the problem is that the word is missing `convertir`, and **best** 'Cause at least he's got `rc=2` clean instead of a trace. It also counts as "real product hail" according to the criterion of the commission itself: a behavior documented in the code itself that has never worked.

**Fixed**: short-form detection moved to **before** of `parse_args`, rewrite
`argv` (by `"convertir"`) when there is exactly 2 arguments that do not start with `-` and the first is not one of the four known subcommissions. Verified:

```
$ filex corpus/imagen/tipico.png salida.webp
aviso: sin --raiz no hay lista blanca (denegar por defecto está desactivado)
C:\...\salida.webp   [ok_parcial]
  png→webp [imagemagick]  rc=0  384 ms  contrato 5/6 → ok_parcial
      ...
rc=0
```

**Known and documented limitation of the arrangement, not hidden:** the heuristics that decide "son 2 loose arguments" filters by `not a.startswith("-")` — the same heuristic that already used the original dead code, without change of criterion, only of **when** that means combining the short form with the `--raiz` (`filex --raiz X a.png b.webp`) **it's not working**: value `X` of `--raiz` it doesn't start with `-`, so it counts as a third "solute" argument and the
heuristics does not detect the pattern 2. It is exactly the behavior that the original code — if it had been achievable — would have had; it is not a new regression, it is the same design limitation, now visible instead of buried under a bug that made the question irrelevant. If you want the short form to coexist with `--raiz`, need a filter that knows which options of the higher level consume a value, and that is a new design decision, not a polish — the
I leave it as a recommendation, not implement it.

### Non-regression verification of the three arrangements

```
$ filex --version                              # rc=0, sin cambios
$ filex                                        # ayuda, rc=0, sin cambios
$ filex convertir                              # error argparse, rc=2, sin cambios
$ filex convertir a.png                        # error argparse, rc=2, sin cambios
$ filex convertir tipico.png out.webp --json   # ok=true, veredicto=ok_parcial, sin cambios
$ filex convertir tipico.png out.webp --params null   # sigue funcionando como antes
```

And the full suite, cumshot **twice** (the second one after removing `import os`, §4):

```
D:\...\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q
# cumshot 1: 460 passed, 3 skipped, 130 subtests passed in 244.97 s
# cumshot 2: 459 passed, 1 failed, 3 skipped, 130 subtests passed in 235.31 s
#   FAILED test_cancelacion_procesos.py::Ducky::test_un_working_sin_dueno_vivo_...
#   → reexecuted that SOLO module, isolated: 15 passed en 26.87 s

D:\...\.venv-mcp-filex\Scripts\python.exe ci/integridad.py
# 8/9 OK, 1 Expected FALLA (registration-reports) — see Method
```

**The failure of the Rifle 2 this is pitfall 101((b) `CLAUDE.md`, reproduced live, not a regression of mine.** `test_cancelacion_procesos` is quoted by name in that pitfall as sensitive to the load of the machine (×3,4 slower low containment, with `ronda 12` of `filex-gpu` and
`filex-cpu` running parallel according to the own commission). `git diff --stat` confirms that the only file touched in the entire round is `filex/cli.py` —nothing `filex/trabajo.py` nor process cancellation—and the isolated module gives **15/15** before blaming the change, check if you played code (regulatory of the pitfall itself): you did not touch it.

**Declaration of environment of the cumshot** (pitfalls 94/101/103 of `CLAUDE.md`): interpreter
`Python 3.11.9 win32` (`.venv-mcp-filex`), with Docker up (`doc_libreoffice`, `doc_pandoc` and
`doc_calibre` they're out `✓` in `filex motores`, so the container `filex-c13` was alive all round 3 `skipped` they are honest and do not depend on my change: a second physical volume is missing (`test_cerrojo.py`), missing the raster `bench/salidas-hito6/` (`test_hito6.py`) and lack `FILEX_PRUEBAS_SIDECAR=1` with the card (`test_hito6.py`) — none of the three touches `filex/cli.py`.

---

## 4 · Passed of simplicity (not priority)

With the margin that was left behind the three previous points, light review of `filex/cli.py` complete:

- **`import os` without using** — the first commit was left; all the route management lives in
  `nucleo.py`. Eliminated.
- Names, structure of the four functions `_inventario`/`_destinos`/`_plan`/`_convertir` and
  `construir_parser()`: clear, without dead abstractions, without comments explaining the WHAT instead of the PORQUÉ (existing comments quote project rules — R14, N9, N20 via
  `_consola_utf8`— which is exactly the type of comment worth it). I found nothing but touching without getting out of the file's scope.

---

## Method

- Everything was tested against the interpreter `python -m filex.cli` real on this machine — never described memory or deduced reading `argparse`—, with the files of the `corpus/` of the repository (`corpus/imagen/tipico.png`) for real conversions.
- The temporary files of the tests were written in the temporary work directory of the session or within the own *worktree* and they were wiped out after each block was finished; `git status --short` he's clean `filex/cli.py` (verified before closing).
- The three arrangements are deliberately minimal and local to `filex/cli.py`: no one changes an output code that will work, no one changes a schema key `--json` that already existed with valid data — all three convert one **crash or a dead code** the only inconsistency of output code that does exist (`destinos` vs. `convertir`/`plan`, §1) she's left **without touching**, documented, because there is
  contract prior to the use of a third party.
- `ci/integridad.py` gives **8/9 OK and 1 FALLA Awaited**: `informes-registrados` points out that
  `bench/pulido-cli.md` (this file) is not yet quoted in `ESTADO-Y-REPARTO.md`. It is the direct consequence that the order prohibits touching that file — it manages the one who integrates the lanes in parallel — not a failure of this work: the other 8 checks (cookies, inventory, pitfalls, un-emoji-per-fila, manifests, secrets, binary, en-course) remain in green exactly as before writing this report.
