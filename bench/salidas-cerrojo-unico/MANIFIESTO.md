# Outputs from Agent P — `bench/cerrojo-unico.md`

**No binary output.** Everything is `.py`, `.json` and text logs, so it's versioned whole (`CLAUDE.md` §6). The only disposable directory that uses harnesses is created with `mkdtemp`, be ready before and after (R21) and it gets erased inside the harness itself.

**No GPU was used.** The order doesn't need it; `nvidia-smi` was not called once, and it was not taken the GPU lock because there was nothing to protect.

Everything runs from the root of the *worktree*, with `python` 3.11.9 in the PATH.
**Before anything: `git lfs checkout`**, or `corpus/imagen/tipico.png` weighing 130 B and the cost harness can not convert anything (pitfall 34 proposed by N-b).

| File | What it measures | Order exact |
|---|---|---|
| `sonda_maquina.py` / `.json` / `logs/sonda_maquina.log` | §2.1: `Local\` compared with `Global\`, exclusion between two processes, `taskkill /F`, metadata and mutex cost | `python bench/salidas-cerrojo-unico/sonda_maquina.py` |
| `sonda_namespace.py` / `.json` / `logs/sonda_namespace.log` | §2.2: that the object lives **I really do** in `\BaseNamedObjects`, by `NtOpenMutant` with absolute route and negative control | `python bench/salidas-cerrojo-unico/sonda_namespace.py` |
| `sonda_dacl.py` / `.json` / `logs/sonda_dacl.log` | §2.3: the real mutex SDDL with default descriptor and with explicit descriptor | `python bench/salidas-cerrojo-unico/sonda_dacl.py` |
| `sonda_wsl.py` / `.json` / `logs/sonda_wsl.log` | §3: if the lock crosses WSL2, in the **two** addresses, with positive control inside WSL2 | `python bench/salidas-cerrojo-unico/sonda_wsl.py` (needs to need `wsl.exe -d Ubuntu` with `python3`) |
| `sonda_enlaces.py` / `.json` / `logs/sonda_enlaces.log` | §4: b4 — hard link, symbolic link and directory union; and the cost of the NTFS identity | `python bench/salidas-cerrojo-unico/sonda_enlaces.py` |
| `coste_cerrojo_unico.py` / `coste.json` / `logs/coste_cerrojo_unico.log` | §5: the five configurations, breakdown and reference conversion, **all in the same batch**, with the two noise witnesses | `python bench/salidas-cerrojo-unico/coste_cerrojo_unico.py` |

## How the before and after are reproduced without touching `git`

The two new halves are switched off with a variable, just like the
`FILEX_CERROJO_DESTINO` of N-b, to be able to compare **inside the same batch**:

```
FILEX_CERROJO_MUTEX=0      python -m pytest pruebas/test_cerrojo_unico.py -q
FILEX_CERROJO_IDENTIDAD=0  python -m pytest pruebas/test_cerrojo_unico.py -q
```

The first one leaves `1 failed` (b1, `test_dos_directorios_de_candados_distintos_siguen_excluyendose`);
the second, `2 failed` (b4, the two of them `EnlaceComoDestino`). No one's either: `11 passed`.

## Note on a probe that failed, and it's left as it failed

`sonda_namespace.py` try **list** `\BaseNamedObjects` with
`NtQueryDirectoryObject`. The first attempt returned **0 objects and no error** —without `argtypes`, `BOOLEAN` NT is from a byte and not the `BOOL` of four; the second, already with the declared signatures, returns
`NTSTATUS=0x00000105` in the first call. **Two attempts and stop** (`CLAUDE.md` §3). The verdict does not depend on it: it gives `NtOpenMutant` with the absolute route, which is more direct and brings its own negative control (`0xC0000034` on a name invented).
