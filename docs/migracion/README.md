# FileX migration workspace

Read the [migration handoff](HANDOFF.md) for the current decision, open issues and steps to resume. The [R1 audit](auditoria-r1.md) prioritizes the next changes. Use the [quick checks](../../bench/migracion/rapido.md) for routine performance work.

This branch starts at `8da7911` (FileX 0.3.0rc4). The [implementation plan in Spanish](../superpowers/plans/2026-12-28-migracion-rust-python-typescript.md) records the proposed rollout, evidence and rollback criteria. The [A1 measurement record](../../bench/migracion/MANIFIESTO.md) includes a reproducible six-engine audit and the recorded interface responses.

## What works now

| Path | Responsibility |
| --- | --- |
| `filex/`, `pyproject.toml` | Existing Python package, CLI, MCP, HTTP, watcher, jobs, conversion and OCR |
| `Cargo.toml`, `Cargo.lock`, `rust-toolchain.toml` | Shared Rust workspace, dependency resolution and compiler selection |
| `apps/desktop/` | Private TypeScript preview with Vite and Vitest |
| `apps/desktop/src-tauri/` | Development window that embeds the built frontend |
| `docs/migracion/requirements-dev.txt` | Python tools for building the wheel and experimenting with native extensions |

The [desktop app](escritorio.md) uses a persistent Python worker to inspect files, find common formats and convert individual files or batches. It can also [extract text or create searchable PDFs](escritorio.md#ocr). Installers come later. Its development version is independent of the Python release. Using the CLI requires only the [existing Python setup](../../GUIA-DE-USO.md). No Rust, Node or desktop dependency enters the Python wheel.

## Reproduce the development environment

Run these commands from the repository root. Use a separate environment for this branch. Leave the OCR, CUDA and engine installations in place. The examples use PowerShell, Python 3.13, Node 24 and the Windows MSVC toolchain with C++ Build Tools, a Windows SDK and WebView2. The Python package still supports 3.11+. On Linux use `bin/python` in the virtual environment, `npm` and the system development libraries for Tauri 2, including WebKitGTK 4.1.

### Python

```powershell
python -m venv .venv-migracion
$py = ".\.venv-migracion\Scripts\python.exe"
& $py -m pip install --only-binary=:all: -r docs/migracion/requirements-dev.txt
& $py -m pip check
& $py -X utf8 -m filex --version
& $py -X utf8 ci/integridad.py
& $py -X utf8 ci/paquete.py --sin-red
```

The package check builds and installs a wheel in a temporary environment. It checks the CLI and packaged probes. Full certification requires the six engines and a fresh cache as specified in A1.

For a focused regression check, make the existing engines available in the current shell. If they live in another worktree, use the absolute path to that worktree's prepared environment. Keep the migration interpreter and the current checkout on the Python import path.

```powershell
$engines = (Resolve-Path .venv-motores).Path
$env:Path = "$engines\ImageMagick;$engines\Library\bin;$env:Path"
& $py -X utf8 -m unittest pruebas.test_lote_cli pruebas.test_lotes_paralelos pruebas.test_sondeo pruebas.test_perfiles pruebas.test_verificacion_cobertura
```

A local Windows smoke test with CPython 3.13, maturin 1.17.2 and PyO3 0.29.3 compiled and imported an isolated sample extension. Maturin reported a dependency on Miniconda's `zlib.dll`. At B1, inspect native dependencies and test the optional wheel on a clean interpreter without the build environment on its search path. The sample is disposable and excluded from Git.

### Desktop

Use rustup with the pinned toolchain. If rustup is installed outside the shell search path, the following adjustment applies only to this session.

```powershell
$env:Path = "$HOME\.cargo\bin;$env:Path"
rustc --version
cargo --version
node --version
npm.cmd --prefix apps/desktop ci --ignore-scripts
npm.cmd --prefix apps/desktop test -- --run
npm.cmd --prefix apps/desktop run build
cargo fmt --all --check
cargo build --workspace --locked --features custom-protocol
cargo clippy --workspace --locked --all-targets --all-features -- -D warnings
cargo test --workspace --locked --all-features
```

The first build downloads dependencies. Keep `Cargo.lock` and `apps/desktop/package-lock.json` in Git. The custom protocol embeds `apps/desktop/dist`, so build the frontend first. For an interactive preview, run `npm.cmd --prefix apps/desktop run tauri -- dev`. It uses a loopback server on port 1420 and fails if that port is busy.

The two native icons come from `apps/desktop/src/filex.svg`. Generate them with `npm.cmd --prefix apps/desktop run tauri -- icon src/filex.svg -o ../../.filex-cache/desktop-icons` and copy only `icon.ico` and `icon.png` to `apps/desktop/src-tauri/icons/`.

## Boundaries for the next changes

1. **A1** captured public behavior and engine evidence before changes to production code. Keep raw measurements and host paths under `.filex-cache/`. Publish only sanitized cases, the manifest and normalized comparisons.
2. **A2** completed the [two-session PNG to WebP study](../../bench/migracion/estudio.md). The [decision](../../bench/migracion/decision.md) keeps persistent Python. The Rust probe is benchmark-only. A native reader still needs measurements per format.
3. **B** may add a separate PyO3 distribution built with maturin. The root package retains setuptools. Keep Python authoritative during comparisons and reject stale evidence for the native backend.
4. **C1** connects the desktop to one persistent Python service. Rust owns native capabilities, Python owns each conversion and publication, and TypeScript presents validated metadata. C2 checks all final names before dispatch and publishes desktop conversions exclusively. [C3](escritorio.md#c3-acceptance) uses the existing local OCR workers and compares their output with the CLI.
5. [Migration checks](../../.github/workflows/migracion.yml) validate the recorded contracts, standalone Python packaging and desktop builds on Linux and Windows. Existing Python and GPU workflows remain separate. Live engine audits, performance runs and release testing are outside this workflow.

To stop using the preview, close it and run the existing Python commands. Preparation requires no data migration, global PATH changes or changes to the MCP launchers.
