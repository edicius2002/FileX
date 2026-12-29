# Desktop bridge · C1

## Run the development build

Use the [workspace setup](README.md). From the repository root, point the native host at a trusted Python 3.11+ interpreter. Add any installed engines to the shell search path before launching the app.

```powershell
$env:FILEX_PYTHON = (Resolve-Path .venv-migracion/Scripts/python.exe).Path
npm.cmd --prefix apps/desktop ci --ignore-scripts
npm.cmd --prefix apps/desktop run tauri -- dev
```

Select **Choose folders** and authorize a read folder and a results folder in the two native pickers. Choose data directories separate from the app's local state. The preview displays the PNG destinations available in that installation. This check creates no conversion output. Vite alone cannot open a native session. Conversion controls, collision handling and OCR screens belong to C2 and C3.

The development host loads the Python module from this checkout. It falls back to `python` on Windows and `python3` elsewhere. Packaging a standalone app and selecting an installed FileX distribution belong to E.

## Responsibility and recovery

- Native code owns the folder pickers, interpreter, application data directory and random session ID. The webview receives no shell or filesystem plugin. Selecting two folders again starts a separate session. Cancelling either picker leaves the existing session unchanged.
- The host accepts `seleccionar_raices` and `solicitar`. The latter takes a [v1 request](../../contracts/v1/escritorio.schema.json). Transport uses one UTF-8 JSON object per line, up to 65,536 bytes including the newline. Diagnostics use stderr. The native host correlates each reply to the original ID and enforces a 90-second deadline per exchange. Background jobs have their own service timeouts.
- The six methods are `inspect`, `list_targets`, `convert`, `batch`, `ocr` and `job`. A request has exactly four fields. A response carries version 1, the request ID and one of `resultado` or `error`. An unparseable ID becomes an empty string. Metadata includes job state, verification status, uncovered checks, warning codes, counts and paths. OCR text, binary payloads, raw engine messages and traces stay out of the webview.
- For each write, create a unique request ID and keep it with the original arguments. The private session directory depends on the native session and both resolved roots. Its SQLite reservation associates the ID, request fingerprint and job ID before the worker starts. An identical submission retrieves the existing state. A different payload with that ID returns `conflicto`. Queries, results and cancellation require a reservation in this session.
- After transport loss, Rust reconnects once using the same session and request. Python checks the reservation before dispatching any write. If a worker disappeared or a reservation has no job record, treat `incierto: true` as requiring reconciliation. Inspect the destination before authorizing a new write. Use the known job ID with `accion: resultado` for details and honor `sondeo_ms` while working.
- Closing the app closes stdin. Python requests cancellation and joins the local workers. Rust waits up to eight seconds for the interpreter and then terminates and reaps it if needed. A fresh app launch requires fresh folder selection. Recovery covers Python restarts within the same native session. The preview has no cross-launch session browser. Local job records remain under the application's local data directory in `sessions`.

## Checks

```powershell
& $env:FILEX_PYTHON -X utf8 -m unittest pruebas.test_escritorio -v
npm.cmd --prefix apps/desktop test -- --run
npm.cmd --prefix apps/desktop run build
cargo test --locked --manifest-path apps/desktop/src-tauri/Cargo.toml --all-features
```

The schema test uses the optional `jsonschema` package installed in the migration CI job. Offline tests simulate OCR. Rust tests use a real child interpreter, simultaneous queries, forced interpreter loss and graceful shutdown. The development check on Windows also converted a real PNG to WebP with ImageMagick. Repeating the ID after restarting Python recovered the same completed job and preserved the output modification time.

All 12 normalized observations of CLI, HTTP, MCP and watcher matched an isolated checkout of `9c5061e` under the same conditions. Compared with the [historical A1 capture](../../contracts/v1/windows.json), both versions differed in the rejected alternatives for DOCX and PPTX to PDF. Selected paths, coverage, warnings and outcomes matched. The cause of the historical difference remains open. Keep the original capture and the strict comparison in place.
