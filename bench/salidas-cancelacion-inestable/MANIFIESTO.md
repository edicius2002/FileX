# MANIFIESTO — outputs from `bench/cancelacion-inestable.md` (N36, worker8, round 18)

All of this here is **text** —`.py`, `.json` and `.log`—, that's what it is §6 of
`CLAUDE.md` send version: they are the traceability of the report and weigh **241 KB** the 48 logs. **There's no single binary**, so there's nothing rotten or anything this list has to teach to regenerate by absence (pitfall 95).

**Logs are active, not by-product.** Pitfall 103 paid for channeling `tail` just the output from the past that failed: here every pass of pytest is saved **in full**, and from those files, the five traces of §2 of the report.

---

## 1. Entity of all measures

| What | Value |
|---|---|
| Interpreter | `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` — CPython **3.11.9**, `win32` |
| pytest | **9.1.1**, without plugins (`pip list \| grep pytest` it's just one line) |
| Docker | **29.4.3**, up (12 images) for the complete suite |
| Corpus | LFS materialized: `corpus/imagen/tipico.png` = **42 855 B** |
| Machine | **Don't worry** — processes of other living projects, §0 of the report |
| Date | 04/09/2026 |

**Branch:** `cpu/cancelacion-inestable`. The report **does not quote any commit from this branch** —deliberately, by the pitfall 115: a `--squash` with a branch erased would kill the quote—so you don't need to file it so that the report will still solve.

---

## 2. Test harnesses

| File | Bytes | `sha256` (16) | What it does |
|---|---|---|---|
| `tanda.py` | 6 321 | `c28a052218e9cd6b` | Repeat a selection of pytest `n` sometimes saving the entire output in `logs/`, with level, drift and `ffmpeg` and alive, `--carga N` as an independent variable declared |
| `sonda_n36.py` | 7 431 | `fb1a94a601f4a75b` | Reproduces **only** stage N36 outside pytest, recording the subject's trace: `aviso_cerrojo`, `cerrojo.esta_libre` before canceling, the full dictate `job(…, "cancelar")` and its `ms` |
| `sonda_dueno_muerto.py` | 9 629 | `c81b6032a57ab8f3` | A/B causal of the kill: variant **A** (`taskkill /F /T` on the `Popen`, what the harness did) against **B** (the owner first by his real PID). Decide **who wrote** the state reading `resultado` JSON's work |

> **Notice about `sonda_dueno_muerto.py`, and it's in his own docstring:** their first version was the grandchildren with a CIM consultation **before** of the `taskkill`. That consultation costs ~1 s and **I masked the race**: I was 20 of 20 green cells.
> Files `sonda-dueno-muerto-A-carga0.json` and `-A-carga12.json` they're from that version and **are preserved as control that does not discriminate** (pitfall 116), not as evidence of the mechanism `-A-carga8-d0.0.json`.

---

## 3. Results

| File | Bytes | `sha256` (16) | Balance |
|---|---|---|---|
| `tanda-piloto-modulo.json` | 1 095 | `02e7f983061a4be6` | module, load 0, n=3 → **3/3** clean |
| `tanda-modulo.json` | 4 450 | `7cdb999e59e909aa` | module, load 0, n=12 → **10/12** |
| `tanda-modulo-carga8.json` | 3 639 | `d6b59d11c33bddd4` | module, load 8, n=8 → **3/8** (inherited status) |
| `tanda-control-modulo-killviejo.json` | 2 397 | `8baab7621b87df46` | module, load 8, n=6, **kill old without the leak** → **6/6** |
| `tanda-control-killviejo.json` | 2 308 | `e7cfe6b90d1fee68` | **only** `DuenoMuerto`, load 8, n=6, old kill command → **6/6** (the “unlocked 3/3» of the master, with mechanism) |
| `tanda-arreglo-carga8.json` | 3 033 | `8f3c492ddb43dcc1` | module, load 8, n=8, **settlement** → **8/8**, orphans 0 |
| `sonda-n36-carga0.json` | 5 553 | `65e9a6f0edf617ae` | N36 isolated, without charge, n=8 → **8/8** |
| `sonda-n36-carga12.json` | 5 573 | `f2d64d22fc53cac4` | N36 isolated, **12 loading processes**, n=8 → **8/8** |
| `sonda-dueno-muerto-A-carga0.json` | 4 286 | `2e9afabd309c4a39` | variant A **with the CIM delay**, n=10 → 10/10 `working` (**non-discrimination**) |
| `sonda-dueno-muerto-A-carga12.json` | 4 307 | `11e77d92aeba3329` | same, under load 12, n=10 → 10/10 (**non-discrimination**) |
| `sonda-dueno-muerto-A-carga8-d0.0.json` | 6 256 | `9adc91556cce24dd` | variant A **without delay**, load 8 → **reproduces** the failure outside pytest |

**`logs/`** — 48 files, 241 KB. A pytest-by-file pass, with its name
`<etiqueta>-<NN>.log`, more `tanda-*.out` (driver's output) and the two of the complete suite.

---

## 4. The exact orders that reproduce it

From the root of the repository, with `PYTHONIOENCODING=utf-8` and
`PY=.venv-mcp-filex\Scripts\python.exe`:

```sh
# The inherited state (we need to reverse tests/before the arrangement to see it):
$PY bench/salidas-cancelacion-inestable/tanda.py \
    --etiqueta modulo --n 12 --sel pruebas/test_cancelacion_procesos.py
$PY bench/salidas-cancelacion-inestable/tanda.py \
    --etiqueta modulo-carga8 --n 8 --carga 8 --sel pruebas/test_cancelacion_procesos.py

# The arrangement, the same burden:
$PY bench/salidas-cancelacion-inestable/tanda.py \
    --etiqueta arreglo-carga8 --n 8 --carga 8 --sel pruebas/test_cancelacion_procesos.py

# N36 with and without declared load:
$PY bench/salidas-cancelacion-inestable/sonda_n36.py --n 8 --carga 0
$PY bench/salidas-cancelacion-inestable/sonda_n36.py --n 8 --carga 12

# The A/B of the kill. `--demora 0` is mandatory: with delay, non-discrimination.
$PY bench/salidas-cancelacion-inestable/sonda_dueno_muerto.py \
    --n 12 --variante A --carga 8 --demora 0

# The complete suite (Docker lifted)):
$PY -m pytest pruebas -q -rs -p no:cacheprovider
```

**To play the inherited state** we have to go back `pruebas/` a before the arrangement. The correct form is `git checkout <commit> -- pruebas/` or
`git show <commit>:<fichero> >`, **never `git stash push <fichero>`**, that on a already committed file does nothing and returns 0 without warning (pitfall 119). And then you have to **check by interrogating the file** that the reversion occurred, not to the mandate that was believed to be.

---

## 5. A warning to the one who repeats this

**The state inherited from the harness left 3 `ffmpeg.exe` encoded VP9 to `-threads 4` for each module pass**, live ~20-60 after pytest finished `pruebas/` to play it, **counts orphans before and after** —`tanda.py` he already does it—and put them down before you measure anything else, or you'll be measuring your own remains **0**.
