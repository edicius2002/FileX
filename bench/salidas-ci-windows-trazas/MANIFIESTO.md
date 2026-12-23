# Outputs of `bench/ci-windows-trazas.md` — the TREATMENTS `windows-latest`

Everything here is measured **inside a runner `windows-latest` hosted by GitHub**, never on the project machine: the fitness of an environment is measured
**in** that environment (trampas 104). Running it here only applies as a control that the instrument works, and so it was used (see below)).

## What's up

| File | Description | Run |
|---|---|---|
| `sonda_causa_windows.py` | Probe of the **cause**: subject to control the hypothesis that come out of the traces (short name 8.3, Git LFS pointers), more Docker and engines. C1 carries three cells and a positive control; C5 separates the two layers. | — |
| `windows-hosted-medido-33826410849.json` | `ci/sonda_windows_hosted.py` **with traces**, BEFORE the guards: 5 modules not suitable, **36 traces** with its traceback. It is the state that the report classifies. | 33826410849 |
| `logs-33826410849/` | The output **in full** of `unittest -v` of the 18 modules in this implementation. | 33826410849 |
| `sonda-causa-windows-33827215958.json` | The cause probe **which refuted the first hypothesis** with its own negative control (`puede_leer_con_raiz_RESUELTA: false`). It is preserved because refutation is the result, not a draft. | 33827215958 |
| `windows-hosted-medido-33827476219.json` | The measure **backing `ci/windows-hosted-apto.json`**: 14 apts, 23 traces. | 33827476219 |
| `sonda-causa-windows-33827476219.json` | The cause probe **with the third cell**, the mechanism (`puede_leer_TODO_RESUELTO: true`). | 33827476219 |
| `logs-33827476219/` | Full departure from 18 modules in the implementation that is frozen. | 33827476219 |

**The `.log` and the `.json` they version on purpose**: are cheap text and are the traceability of the report (`CLAUDE.md` §6). There's no single binary here, and the 396 KB directory is compressed text.

## The exact orders

Shoot the measure (needs `gh` authenticated and *workflow* exists in the default branch — worker4 measured it: if not in `main`, the API responds
`HTTP 404: not found on the default branch`):

```
gh workflow run windows-tests.yml --ref <rama> -f medir=true
gh run download <run_id> --repo edicius2002/FileX --name windows-hosted-medido
```

The artifact brings `ci-windows-hosted-medido.json`, `sonda-causa-windows.json` and
`ci-windows-hosted-logs/`; here they are renamed with the number of executions ahead, because **a table without its execution is not comparable**.

Control of the instrument in the project machine — **I have to give
`el 8.3 NO explica el fallo` and `es_puntero_lfs: false`**, 'Cause here he is
`%TEMP%` a probe that said "yes" in the two machines would be broken (pitfall) 66), and that control ran:

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe ^
  bench\salidas-ci-windows-trazas\sonda_causa_windows.py --json local.json
```

## What's not there, and why

There are no conversion outputs or stresters: nothing measured here produces bytes that must be saved. The Actions device expires alone; what matters — JSON and logs — is versioned.
