# Agent T's outputs — N10, N11 and N13

Report: `bench/cancelacion-entre-procesos.md`.
All is text: there is no binary output to delete. **The GPU was not used and no container was released** (`docker ps -a` before and after: the same six of all time, `filex-convertx`, `filex-snapotter`, `filex-snapotter-pg`,
`filex-snapotter-redis`, `filex-gotenberg8` and `filex-gotenberg` — new zero, orphan zero).

| File | Bytes | `sha256` |
|---|---:|---|
| `arnes_procesos.py` | 13 929 | `eca6e9b91543007ecb7e636538b2c0f5e7a6811b9a9bc3bae9434bc276d33540` |
| `n10_medidas.json` | 3 461 | `01e59339b45560669bcdc1c37124ab6762e9c07622f08d27d942fd00b7d8c406` |
| `sonda_afinidad.py` | 4 364 | `50295990c79c27ec33d3ceb2eeb672fcc09f6cede4c06706efe3be49670cdc44` |
| `sonda_afinidad.json` | 540 | `0b69c9c824007b5fe4b672f910b5f74d752c10f22153b893b6ac3bb4ac15cb4e` |
| `sonda_posix.py` | 12 119 | `2b0c98edbd361eacebfb45d32887bf0a03815ba4ee64d918be40794016f595b4` |
| `sonda_posix.json` | 1 416 | `00025619e8875dc5c4e126f5e3477a35f043f303e62fc9c6d9cfda7f3922a489` |
| `logs/arnes_procesos.log` | 3 090 | `c76e3b4ee29af10b64eb7bdfde64e037fb724548f4da5e261ca1e2037b3dd4ff` |
| `logs/sonda_afinidad.log` | 542 | `6d10dba305bfbea5f9a5f9b526163dd60d9842ef84105fa5ff0e9fc97f8158e1` |
| `logs/sonda_posix.log` | 1 477 | `cf36e7a36b5a318219b64e983ac70e4151570e91c8faf23c6bbad7fb90a35f39` |
| `logs/sondeo_antes.log` | 33 | `23e5105edf064691e359f6e63466249e1bf69e17575e841a572a93ab72610f00` |
| `logs/sondeo_despues.log` | 203 | `87757088643a495b3c97b813f1e843d5aa8daf1048445faacc8c20cf6274d4c5` |

## How each one reproduces — EXACT orders

All from the root of the repository (or the *worktree*), with the `python` system (3.11.9). **`corpus/` has to be downloaded from LFS**: if
`corpus/imagen/tipico.png` weighing 130 B instead 42 855, `git lfs checkout` first (trampas 34).

### `n10_medidas.json` + `logs/arnes_procesos.log`

```
python bench/salidas-cancelacion-procesos/arnes_procesos.py --n 9 --micro 200
```

Tarda ~7 min: half `sin_canal` of M1 lets end nine conversions of
`corpus/video/tipico.mp4 → webm` whole, what's just being measured.
`--n 2 --micro 20` gives the same way ~1 min to check that the harness runs. The log was obtained by redirecting the output:

```
python bench/salidas-cancelacion-procesos/arnes_procesos.py --n 9 --micro 200 > bench/salidas-cancelacion-procesos/logs/arnes_procesos.log 2>&1
```

Launch processes `filex` really through `pruebas/hijo_de_trabajo.py`, that
**is part of the harness and the set of tests at the same time** and that's why he lives in
`pruebas/`, not here.

### `sonda_afinidad.json` + `logs/sonda_afinidad.log`

```
python bench/salidas-cancelacion-procesos/sonda_afinidad.py
```

Seconds. Windows only: in POSIX cell C is declared `aplica: false`.

### `sonda_posix.json` + `logs/sonda_posix.log`

**INSIDE is executed WSL2**, and from PowerShell, not from Git Bash —Git Bash translates the route `/mnt/...` and the attempt fails with a `No such file` that mixes the two routes—:

```
wsl -e python3 /mnt/d/Work/research/FileX/bench/salidas-cancelacion-procesos/sonda_posix.py
```

Write down the JSON **next to the script**, I mean in the `/mnt/d` from Windows. Measure over `/tmp/filex-n13`, which is **ext4**, not about `/mnt/d`: measure the lock on drvfs would be to measure the bridge and not POSIX.

### `logs/sondeo_antes.log` and `logs/sondeo_despues.log`

Same order, before and after touching `filex/invocacion.py`:

```
python -c "from filex.motores import sondear_todos; from filex.sondeo import diagnostico; import collections,json; ms=sondear_todos(); c=collections.Counter(); [c.update([getattr(a.estado,'name',str(a.estado))]) for m in ms for a in m.aristas]; print(dict(c)); print(json.dumps(diagnostico()['caducados'],ensure_ascii=False))"
```

`sondeo_antes.log` **can not reproduce on the current tree**: measures the state before the change, and return to it is `git stash` or look at the commit father.
It's preserved because it's the half that makes sense to the other.
