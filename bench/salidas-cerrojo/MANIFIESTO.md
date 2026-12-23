# `bench/salidas-cerrojo/` — MANIFIESTO

Agent outputs **N-b**, task **N1**, 23/08/2026. Report:
[`bench/cerrojo-de-maquina.md`](../cerrojo-de-maquina.md).

**There's no single binary output.** Everything is `.py`, `.json` and logs of text, so everything is versioned. Files that the harnesses generate really — corpus links, `.webp` of the output, dating files—live in
`bench/salidas-cerrojo/desechable/`, that **every harness creates and erases**, and that it is not versioned.

## Pre-requisite

In a **worktree newly created** the `corpus/` are Git LFS pointers and these harnesses fail with `improper image header` (§10 of the report):

```sh
git lfs checkout          # 39 objetos, 266 MB, del almacén local, sin red
```

## How each thing reproduces

Everything from the root of the repository, with `PYTHONIOENCODING=utf-8` (logs carry tildes and the Windows console is cp1252).

| Command | What it produces | Report |
|---|---|---|
| `python bench/salidas-cerrojo/sonda_primitivos.py` | `logs/sonda_primitivos.log` — the three primitive locks are executed, with a real son who kills himself with `taskkill /F` | §3, §5.1 |
| `python bench/salidas-cerrojo/carrera_destino.py --json bench/salidas-cerrojo/carrera.json` | `carrera.json`, `logs/carrera_destino.log` — the fault between processes and the three past closing | §2 |
| `python bench/salidas-cerrojo/coste_cerrojo.py` | `coste.json`, `logs/coste_cerrojo.log` — n=20 000 by cell, with the two noise witnesses | §7 |
| `python bench/salidas-cerrojo/desglose_cerrojo.py` | `desglose.json`, `logs/desglose_cerrojo.log` — where the μs of the lock are going | §7.2 |
| `python bench/salidas-cerrojo/huerfano_y_deteccion.py` | `huerfano_y_deteccion.json`, `logs/huerfano_y_deteccion.log` — owner dead and third party who does not cooperate | §4, §5 |
| `python -m pytest pruebas/test_cerrojo.py -q` | 11 tests, ~10 s | §9 |
| `python -m pytest pruebas/ -q` | **163 passed, 6 skipped** | §8 |

The three harnesses that launch processes **kill with `taskkill /F /T`** and they have explicit tope (300–600 s). None use the GPU.

## The variable that makes the BEFORE reproducible

```
FILEX_CERROJO_DESTINO = maquina (defecto) | proceso | ninguno
FILEX_CERROJO_DIR     = dónde viven los candados (defecto: %TEMP%/filex-destinos)
```

`proceso` is **exactly** the status of the milestone 7 (the `set` in memory and nothing else), and it is what allows to measure the before and after **inside the same batch**. The defect is the safe value: the other two must be asked by hand.

## Warning of figures

The medians `coste.json` they're from **a batch**, with another agent working on the machine and remote desktop session active. **Relatives within the batch are worth; absolutes are not comparable to those in another report** — and in particular 3,2 μs published `hito7-superficies.md` §5.3 **no** are comparable to those 223,0 μs from here, because it also changed the code (§7.1).
