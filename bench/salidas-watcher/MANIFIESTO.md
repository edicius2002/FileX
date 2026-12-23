# MANIFIESTO — `bench/salidas-watcher/` (agent U, N4 · N5 · N14)

Report: **`bench/watcher-y-desechables.md`**.

**There's not a binary byte here.** 301 610 B in total, everything `.py`, `.json` and
`.log`. The disposable and temporary files of each probe are deleted at the end; the only thing that is preserved is text, which is what `CLAUDE.md` §6 asks to version.

All orders are launched from the root of the repository (`W` = root in WSL format, `%TEMP%` on Windows). **The ones N14 demand `TMP`/`TEMP` private**:
without that sweeping away disposable from other agents.

---

## Results

| file | bytes | `sha256` (16) | reproduction command |
|---|---:|---|---|
| `posix_tmpfs.json` | 5 095 | `df320c1d7330db68` | `wsl.exe -e python3 $W/bench/salidas-watcher/sonda_posix.py --origen $W/corpus/imagen/tipico.png --dir /tmp/filex-n4 --etiqueta tmpfs --salida $W/bench/salidas-watcher/posix_tmpfs.json --log $W/bench/salidas-watcher/logs/posix_tmpfs.log` |
| `posix_drvfs.json` | 5 207 | `fc8b098a4347b7d5` | like, with `--dir $W/bench/salidas-watcher/tmp-n4 --etiqueta drvfs_mnt_d --salida …/posix_drvfs.json --log …/logs/posix_drvfs.log` |
| `cruce.json` | 1 093 | `bb1c2e65b1509da2` | `python bench\salidas-watcher\cruce_win.py --origen corpus\imagen\tipico.png --dir %TEMP%\filex-cruce --salida bench\salidas-watcher\cruce.json --log bench\salidas-watcher\logs\cruce.log --segundos 30` |
| `incompletos.json` | 18 615 | `4fdb2e87c7a2ac54` | `python bench\salidas-watcher\sonda_incompletos.py --tmp %TEMP%\filex-n5 --salida bench\salidas-watcher\incompletos.json --log bench\salidas-watcher\logs\incompletos.log` |
| `residuo.json` | 5 230 | `aa3c2275d7982303` | `python bench\salidas-watcher\sonda_residuo.py --tmp %TEMP%\filex-n5r --salida bench\salidas-watcher\residuo.json --log bench\salidas-watcher\logs\residuo.log` |
| `desechables.json` | 4 942 | `aaa2dfd70f6a1788` | see «N14 · Private TEMP» down |
| `ventana.json` | 1 342 | `898b46ee55d73d25` | `python bench\salidas-watcher\sonda_ventana.py --tmp %TEMP%\filex-n14-ventana --salida bench\salidas-watcher\ventana.json --log bench\salidas-watcher\logs\ventana.log` |
| `censo_temp.json` | 138 068 | `2b0c9e3d6178eb81` | `python bench\salidas-watcher\censo_temp.py --salida bench\salidas-watcher\censo_temp.json` — **just reading, it doesn't erase anything** |
| `coste_defensas.json` | 1 671 | `648af2d737dc3edf` | `python bench\salidas-watcher\coste_defensas.py --salida bench\salidas-watcher\coste_defensas.json` |

**N14 · Private TEMP** (PowerShell), because there's another agent on the machine:

```powershell
$env:FILEX_TEMP_REAL = $env:TEMP
$P = "$env:TEMP\filex-n14-privado"
Remove-Item -Recurse -Force $P -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $P | Out-Null
$env:TMP = $P; $env:TEMP = $P
python bench\salidas-watcher\sonda_desechables.py `
  --entrada corpus\imagen\patologico_16bit.tif --tmp "$P\salidas" `
  --salida bench\salidas-watcher\desechables.json `
  --log bench\salidas-watcher\logs\desechables.log --matados 5 --espera 1.0
```

---

## Sondas and Arnes

| file | what it does |
|---|---|
| `escritor_lento.py` | slow writer in separate process, with markers `ABIERTO`/`PAUSA`/`CERRADO`. Moments `--solo-leer` and `--flock` (positive control of cooperative locks) |
| `tenedor.py` | process that only has an open file. Portable: is used from Windows and from WSL2 without changing a letter |
| `sonda_posix.py` | N4: seven primitives × five states + cost + census `/proc`. `--medir-ruta` measures a loose route (it is the side WSL2 of the crossing) |
| `prueba_posix.py` | the POSIX body `pruebas/test_watcher_n.py::CerrojoPosix`. Use the real watcher function, not a copy |
| `cruce_win.py` | N4: the four cells of the Windows crossing↔WSL2, with positive control in the two directions |
| `sonda_incompletos.py` | N5: defence matrix, false positives, seen bytes and extreme to extreme with `Vigilante` in five configurations |
| `sonda_residuo.py` | N5: the residue `mp3 -write_xing 0` that the corpus does not have |
| `hijo_convierte.py` | a `filex` really, it turns and lets it kill (`LISTO`/`ARRANCA`/`FIN`) |
| `hijo_desechable.py` | a `filex` with his disposable and **the file already closed** — the window §3.4 |
| `sonda_desechables.py` | N14: damage, good sweep, naive sweep, cost and negative control |
| `sonda_ventana.py` | N14: the primitive `rmtree` isolated (Windows vs. WSL2) and the closed file window |
| `censo_temp.py` | N14: census `%TEMP%` actual. **Just reading** |
| `coste_defensas.py` | cost of the three defences **as they were left in `filex/watcher.py`** |

## Logs

`logs/posix_tmpfs.log`, `logs/posix_drvfs.log`, `logs/cruce.log`,
`logs/incompletos.log`, `logs/residuo.log`, `logs/desechables.log`,
`logs/ventana.log` — cell to cell, with the `condicion_ok` each.
