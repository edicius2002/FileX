# Outputs of `bench/roots-concurrencia.md` (N34, round 15, worker3)

Report: [`bench/roots-concurrencia.md`](../roots-concurrencia.md).

**It's all text and it's versioned in whole** (`CLAUDE.md` §6: the `.json` results, scripts and logs are cheap text and are traceability).
There are no binaries to rot.

**Performing and environment of all the tandas:**
`.venv-mcp-filex\Scripts\python.exe` — **3.11.9, win32**, `mcp` **2.0.0**, Docker 29.4.3 with 12 images. Machine **don't clear up**: other worker on the same lane (CPU) 42 %, 424 processes, 12 `python` live).

| File | `sha256` | Bytes | Correct order that reproduces it |
|---|---|---|---|
| `sonda_carrera.py` | `f823cd610f4e3da573b1e4cfe9c358f3a5255775447c49cf4c7379359f018417` | 29 938 | (source; versiona) |
| `carrera_despues.json` | `6ceafee8f80d2a93bf29a3ee703484f51d83f2a4cdef59d396428120be8d835b` | 22 694 | `.venv-mcp-filex/Scripts/python.exe bench/salidas-roots-concurrencia/sonda_carrera.py bench/salidas-roots-concurrencia/carrera_despues.json` |
| `log_despues.txt` | `099e0e69e95f589e607c31664bc13be4c00764dc9cea59c175e3061a6667588b` | 22 944 | the same order, with `> bench/salidas-roots-concurrencia/log_despues.txt 2>&1` |
| `carrera_antes.json` | `e04e0df0e477718a70d1538cfbc3a87be02409e188ded318ceb6e86510ccf659` | 17 922 | **see the note below**: the same order with `filex/mcp.py` **prior to settlement** |
| `log_antes.txt` | `32b65eeabd1da37db605cd4fa7b95823e999121dba57a74b1a22900eabd20fdb` | 18 170 | with the redirected output |
| `suite.txt` | `0ef2614b3dfa97e31c59eb8776b87183058c80cb3cf5e39a4c4a36fb12198b75` | 7 529 | `.venv-mcp-filex/Scripts/python.exe -m unittest discover -s pruebas -p "test_*.py"` |

## The `sha256` identify STAS tandas, are not a target to reproduce

The JSONs are wearing **milliseconds, microseconds and temporary directory routes**, so re-show the order gives a file with **another `sha256`**: the hash serves to know if the file read is the one that was published, not to verify a correcting. **What does have to reproduce are the categorical cells** —`roots_list_llamadas`, `el_orden_cambia_el_estado_final`,
`sella_un_confinamiento_mas_ancho_que_la_interseccion`, `hay_fuga`—, which are deterministic and are the ones that decide the row **are not comparable to those of another batch** (`CLAUDE.md` §3).

## The batch `antes` it does not reproduce with the order alone, and it must be said

`carrera_antes.json` he's measured **with `filex/mcp.py` prior to the settlement N34** and with a version of the probe that **I didn't have any** cells `N8` neither the subject `A_Historico`. Play it byte to byte demands that tree; **what does reproduce today, and that's what matters, is your CONTAIN**: the row
`A_historico` of `carrera_despues.json` reimplements the `asegurar` back the same answers in the cells that decide the row —
`roots/list` 1/2/4/8 with N=1/2/4/8, `el_orden_cambia_el_estado_final: true`,
`sella_un_confinamiento_mas_ancho_que_la_interseccion: true`—.

It's deliberate: **positive control of harness is the subject with the defect, preserved inside the probe** (report §1.1, proposed pitfall 116), just so that the evidence of "how it was before" does not depend on a tree that no longer exists nor on a commit hash that a `--squash` kill (tramp) 115).

## What's inside each JSON

Eight cells, each with what would refract it next (pitfall 111):

| Cell | What it measures |
|---|---|
| `N0_*` | Control of harness: double that yields against double that does not yield, **about the historical subject** (pitfalls 114 and 116) |
| `N1_escalado` | `roots/list` with N=1/2/4/8 concurrent tools, by candidate |
| `N2_divergencia` | The **two termination orders** the same pair of answers, and if the final state changes |
| `N3_sellado_por_fallo` | If a `roots/list` failed seal a confine **wider** that the intersection of R13 |
| `N5_cache_caliente` | The cost of the road 99 % of the calls, n=200 |
| `N5_roots_list_que_no_vuelve` | What a lock held during the `await` with a mute client |
| `N6_par_atomico_para_corrutinas` | On the **AST** (pitfall 42): if there's any `await` between the two state scriptures |
| `N7_raiz_de_unidad` | The escape of the `except ValueError`, with its normal root control next door |
| `N8_raices_mixtas` | The **price** of the settlement N7: a root that does not confine is taken ahead of those who do |
