# MANIFIESTO — bench/salidas-runner-autologe/

Outputs of **`C44`** (`bench/runner-autoalojado.md`, worker1, commit `b582ceb`): the design of the runner self-equipped with manual approval. **The three files are text and version** —are the traceability of the report, not regenerable bytes (regla §6 of `CLAUDE.md`)—; they're ready here with their
`sha256` and the order that reproduces them.

> **This manifesto was written by the teacher when consolidating, no worker1.** He uncovered it
> `ci/integridad.py` in verification `C44` (`manifiestos: 1 nuevos`), that is exactly what the check exists for.

| File | Bytes | `sha256` |
|---|---:|---|
| `sonda_lock_ci.py` | 5 470 | `cea93d65cd6474985fd98122d2d000dbdac5fc9374a7b4796ceccc8c59147196` |
| `sonda_lock_ci.json` | 1 206 | `34e614bfecc3132153ce665e1bab0a9b03cd825ba07ec0e35c28af1861049f34` |
| `windows-local.json` | 3 704 | `b1252f72d132a46f09b7845cbd234e950d54ac579da09cd4dc274f4ccd099063` |

## What each one is

- **`sonda_lock_ci.py`** — the harness. Measure the preflight of the GPU lock as a CI job would use: cost of `tomar`/`soltar`, **negative control** (a real living owner is not stolen) and
  **positive control** (`taskkill /F` about a real process and the orphan recovers). It is code, no output: it is versioned by itself.
- **`sonda_lock_ci.json`** — your output.
- **`windows-local.json`** — the census of suitable modules **in local Windows**, produced by
  `ci/sonda_windows.py`. **It's not the runner list** and that's why `C44` **no** wrote
  `ci/windows-apto.json`: the aptitude of an environment is measured *in* that environment (trampas 104), and the runner still doesn't exist.

## Orders reproducing them

From **Git Bash of Windows** —no WSL, for the pitfall 90— in the root of the repository:

```
"/d/Work/research/FileX/.venv-mcp-filex/Scripts/python.exe" \
  bench/salidas-runner-autoalojado/sonda_lock_ci.py

"/d/Work/research/FileX/.venv-mcp-filex/Scripts/python.exe" \
  ci/sonda_windows.py
```

**Both `.json` are not bit to bit reproduced**: they have measured times and the state of the machine of the moment. What is reproduced is the **verdict** —positive and negative controls, and the list of suitable modules—not milliseconds. Declaring it here is the half that prevents the pitfall 59: compare a time of this file with one of another batch measures two machines.
