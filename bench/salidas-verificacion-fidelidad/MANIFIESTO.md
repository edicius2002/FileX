# MANIFIESTO — `bench/salidas-verificacion-fidelidad/`

Report: **`bench/verificador-fidelidad.md`** (deliveredable declared on your line 5 and #"All in `bench/salidas-verificacion-fidelidad/`" on the line 483).

**MEASURED on 01/09/2026** (reading `medir_fid.py`, not an assumption: the script is a single bank with six subcomandos (`alfa`, `contrato`, `reglas`,
`fidelidad`, `texto`, `fallos`, see your docstring, lines 5-11); each writes his own `<subcomando>.json` with `guardar()` (line 77-81, only JSON) and the `.txt` homonym is the capture of the `stdout` of the same invocation (the script prints each row with `print()` do not use GPU. Import `verificador` from `bench/scripts/verificador.py` (**no**
`filex/verificador.py`) and `trabajos` from `bench/salidas-verificacion/` (line 22-27), and several leen subcomandos `corpus/` (Git LFS) and
`bench/salidas-referencia/` (routes ripped by base name, pitfall 89).

## Source

| File | Size | SHA-256 |
|---|---:|---|
| `medir_fid.py` | 19 592 B | `a60eaa20fb38cd333cbf9291314a266f9dd5f96c3c7a7acf69f6f15a92c9ca35` |

## Outputs — exact order by subcommission

| File (.json + .txt) | Size JSON | SHA-256 JSON | Size TXT | SHA-256 TXT | Command |
|---|---:|---|---:|---|---|
| `alfa` | 6 485 B | `aa9d009130deed5a7491bcaec7c0dd5445345188cef47667814df361c63de03e` | 1 480 B | `05ff3d3ee789331b7cf0a5e14c7f49e051d6fb55bc4e9edf82fd4f044d457491` | `python bench/salidas-verificacion-fidelidad/medir_fid.py alfa > bench/salidas-verificacion-fidelidad/alfa.txt` (the `.json` writes it the script itself) |
| `contrato` | 68 381 B | `7fada118123e49224fce2282fa561a4fb7349a238257dec885950a8470518b28` | 495 B | `fa12468046deced4a90474df18982d0592fdaf8033ed8a66f6732a3c325c9deb` | `python bench/salidas-verificacion-fidelidad/medir_fid.py contrato > bench/salidas-verificacion-fidelidad/contrato.txt` |
| `reglas` | 3 432 B | `fda15b946f8155c18cef1b2a53aff8243876887aeab619140079b140ef1d2a8d` | 1 567 B | `2bfabfc543121bb4287f3fa97896d845185f21a131b2a960f642ed0339713e41` | `python bench/salidas-verificacion-fidelidad/medir_fid.py reglas > bench/salidas-verificacion-fidelidad/reglas.txt` (median n≥9) |
| `fidelidad` | 25 477 B | `a5e17f304bf602d57729f406d936bc2b16c74819663940ba836745258410e18e` | 4 224 B | `cd0bf52d74cd236183ee6026a734bf654109dd4e5bb3321a303e022ac72ed0d0` | `python bench/salidas-verificacion-fidelidad/medir_fid.py fidelidad > bench/salidas-verificacion-fidelidad/fidelidad.txt` |
| `texto` | 2 246 B | `7b376f63643e7a305508fb865ac11140b8380a79eb658d174cb7177bd48e7acc` | 1 113 B | `861f52c7b847dc3c3fa3a71dcb048dfa4e4497ba31e35fd3dc2c6e0f029a517d` | `python bench/salidas-verificacion-fidelidad/medir_fid.py texto > bench/salidas-verificacion-fidelidad/texto.txt` |
| `fallos` | 4 993 B | `a58d50ff42a6bb98187e27fbb7eec50759611af308d6e4400015ef269c817572` | 1 059 B | `bfa3a10484b939fd4204fc14a6eeea7132ff7cc2674c198034438a26ec0b99d2` | `python bench/salidas-verificacion-fidelidad/medir_fid.py fallos > bench/salidas-verificacion-fidelidad/fallos.txt` |

## Exception of reproducibility, declared

- `reglas.json`/`reglas.txt` bring medium time (n≥9): **not reproduced to the millisecond** between machines or tandas (project rule: the absolute numbers of different tandas are not comparable), only the order of magnitude and the ranking between rules.
- Depends on `bench/scripts/verificador.py` (dude, no `filex/verificador.py`) and of `bench/salidas-verificacion/trabajos.py`: if either of us changes behavior, the output stops playing byte to byte even if the command is the same (code trail, pitfall 32).
- This agent (worker2, WSL2) verified the hashes/tamaños on the current tree but did not remove the entire bank (requires `corpus/` via Git LFS and the 53 gold standard outputs).
