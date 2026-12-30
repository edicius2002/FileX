# Contributing to FileX

FileX combines a conversion tool with reproducible engineering research. Start with
the [user guide](GUIA-DE-USO.md), [priorities](PENDIENTE.md), and
[work inventory](ESTADO-Y-REPARTO.md). Read [the engineering notes](CLAUDE.md)
before changing engine invocation, verification, or process management.

For the optional Rust and TypeScript workspace, see the [migration setup](docs/migracion/README.md). Python development and the CLI still work independently.

## 1. Continuous integration

| Workflow | Coverage |
| --- | --- |
| [Integrity](.github/workflows/integridad.yml) | Nine checks on documentation, references, and evidence. |
| [Linux](.github/workflows/suite.yml) | Test discovery on Python 3.11, 3.12, and 3.13. A weekly job compares the runner measurements with [the Linux inventory](ci/linux-apto.json). |
| [Windows](.github/workflows/windows-tests.yml) | Test discovery on NTFS with Python 3.11. Manual measurements retain per-module logs for comparison with [the Windows inventory](ci/windows-hosted-apto.json). |
| [Migration checks](.github/workflows/migracion.yml) | Offline contracts, schema validation, standalone Python packaging and Linux/Windows desktop and probe builds. |
| [Windows GPU](.github/workflows/windows-gpu.yml) | Explicitly requested GPU tests on a self-hosted runner. |

Windows downloads only `trivial.png`, `tipico.png`, and `tipico.jpg` from Git LFS
for ImageMagick conversions. Linux skips the LFS download. List any cases that
require additional corpus files, containers, or a GPU. When adding modules, run
the inventory jobs and review measurements from both hosted runners before
updating the corresponding JSON files.

The hosted workflows install AnyIO for MCP session tests. Python 3.11 also builds
and installs the package in a temporary environment. Use `--sin-red` for the
package check if setuptools 77 or later and wheel are already installed.

```sh
python -X utf8 ci/integridad.py
python -X utf8 -m unittest discover -s pruebas -v
python ci/paquete.py
```

To check engine capabilities, run `python -m filex motores --json` and
`python -m filex certificar --repetir`. Report certification and test suite results
separately. Keep local machine reports and caches outside version control.

## 2. Coordinate work by resource

Choose a branch prefix that identifies the resources and modules you will change.

| Prefix | Resource | Responsibility |
| --- | --- | --- |
| `gpu/` | RTX 3060 under an exclusive lock | `filex/gpu.py`, `filex/sidecar.py`, `bench/lib/harness.sh` |
| `cpu/` | CPU and Docker | `filex/verificador.py`, `filex/motores.py`, `filex/api.py`, `filex/nucleo.py` |
| `nucleo/` | Shared components | Coordinate changes across areas before editing. |
| `orden/` | Documentation and inventory | Documentation, indexes, and evidence records. |

Avoid concurrent edits to another contributor's modules. Each agent writes a
separate output file. For example, use `gpu/psm-resolution` or `cpu/ocr-agreement`.
The resource boundaries reflect the concurrency failures in pitfalls 33 and 90.

## 3. Classify research claims

- **MEASURED** requires the result, sample size, environment, and reproduction command.
- **PENDING** identifies an inference, a claim from external documentation, or work
  awaiting verification. Verify the claim before using it to make a design decision.

Report installation and execution failures. They are evidence of integration cost.
When a result overturns an earlier conclusion, record the correction and link to the
original evidence.

## 4. Report test coverage

Include these four details with every suite total in a pull request.

1. **Interpreter and platform.** On 31 August 2026, WSL Python reported 414 passes
   and Windows Python reported 408. The six `win32` tests depend on the interpreter.
2. **Environment.** Record engine versions and Docker availability. In the same
   historical run, stopping Docker skipped 12 tests, including milestone 5 and real
   container cancellation. With Docker available the run had 420 passes, two skips,
   and zero failures.
3. **Exclusions.** Identify skipped cases and explain why each was unavailable.
4. **Machine state.** Report CPU load, competing tasks, and GPU lock ownership.
   In one 544-second run at 50% CPU load, `test_cancelacion_procesos` had two failures.
   Three consecutive quiet runs passed all 15 cases. A held GPU lock can also
   produce an expected failure.

These figures illustrate environment sensitivity. Use fresh measurements for your
change. See pitfalls 94 and 101.

## 5. Investigate failures

- **Git LFS pointers.** A new worktree once produced 15 failures and 136 passes.
  `git lfs checkout` restored files already available locally without a download
  (pitfall 34). Run `git lfs pull` when the objects are missing.
- **Untracked reference data.** The 53 historical reference outputs are absent from
  new clones. `referencia.json` contains absolute paths remapped by basename
  (pitfall 89).
- **Pruned artifacts.** Check `MANIFIESTO.md` for the exact regeneration command
  before treating an absent output as a blocker (pitfall 95).

Compare the relevant code with `git diff --stat <before> <after> -- filex/ pruebas/`
before attributing a failure to a merge.

## 6. Manage repository size and evidence

Keep regenerable binary outputs out of Git. An earlier repository pack reached
986 MB, of which 99.9% was binary. Remove large disposable results you generated
after recording their names, SHA-256 digests, sizes, and exact regeneration commands
in `MANIFIESTO.md`. The checker also accepts names beginning with `MANIFIESTO-`
and ending in `.md`.

Preserve evidence that cannot be reproduced. For example, the containers behind
`bench/salidas-competidores/` change over time. Record any exception in
[the evidence register](ci/evidencia-irreproducible.txt) with a reason and a link
to the supporting document (pitfall 106).

[The integrity checker](ci/integridad.py) compares the current tree against
[the historical baseline](ci/heredado.json). It reports new issues and requires
resolved entries to be removed from the baseline. The three loose binaries and
17 missing manifests recorded on 1 September 2026 have been resolved. Both lists
are now empty. New loose binaries and missing manifests fail CI.

The `corpus/` directory uses Git LFS. Fetch its objects for tests that need real files.

## 7. Submit a change

```sh
git switch -c orden/documentation
python -X utf8 ci/integridad.py
git status --short
```

External contributors should work in a fork and open a pull request against `main`.
Commit reviewable changes early and regularly. Automated sessions without GitHub
credentials should hand off a committed branch to the maintainer. Authentication
is local to the session, and uncommitted work is harder to recover after expiry.

Use the [pull request template](.github/pull_request_template.md).

- Put research reports in `bench/`, one per agent. Register each in section 1 of
  [the inventory](ESTADO-Y-REPARTO.md). CI checks registration.
- Update the relevant inventory rows and the **Expected count** line in section 3.
- Append new pitfalls to [the engineering notes](CLAUDE.md). Keep existing numbers
  stable because other documents cite them. Update the count in the README and
  section 10 of the inventory when applicable.
- Flag any references to commits on the branch being merged. A squash merge followed
  by branch deletion can make those references unreachable. Preserve the branch
  or cite a commit that will remain available (pitfall 115).
- Verify commit references with `git cat-file -e <hash>`. Document external
  references and intentionally unreachable examples in [the citation register](ci/citas-ajenas.txt).

## 8. Engine invocation rules

See section 5 of [the engineering notes](CLAUDE.md) for the underlying measurements.

- Start each engine in a separate process with an argument array, a closed standard
  input (`stdin=DEVNULL`), and no shell. Inspect the files the engine writes.
- Set explicit timeouts inside the invoked command. In one test, three stalled
  `soffice` processes survived termination of their parent by 37 minutes.
- Give each conversion a disposable working directory. Some engines write into it.
- Probe capabilities at runtime. An FFmpeg build may list `av1_nvenc` even when
  the encoder cannot start.
- Keep raw standard error out of model responses.
- After two attempts at a problem, record the exact failure and proceed to independent work.
