# Desktop conversion · C1 and C2

## Run the development build

Use the [workspace setup](README.md). From the repository root, point the native host at a trusted Python 3.11+ interpreter. Add any installed engines to the shell search path before launching the app.

```powershell
$env:FILEX_PYTHON = (Resolve-Path .venv-migracion/Scripts/python.exe).Path
npm.cmd --prefix apps/desktop ci --ignore-scripts
npm.cmd --prefix apps/desktop run tauri -- dev
```

## Convert files

1. Use **Elegir archivos** or drop files into the desktop window. **Añadir archivos** accepts more files, including files from a different folder. Check the detected signature and dimensions next to the name. The app starts with read access only.
2. Choose a destination format shared by the selected inputs. The app asks FileX for the targets of each source extension and shows their intersection. JPEG, WebP and AVIF offer an optional quality adjustment. The engine default remains selected initially.
3. Choose **Elegir carpeta** and select a results directory separate from the application's local state. Each output keeps the input stem and uses the canonical target extension. Remove or rename inputs with conflicting output names.
4. Use **Convertir**. A running job displays its state until Python reports an outcome. Cancellation stays pending until the job actually ends. Check verification warnings, missing controls and the numbered failures. Correct failed inputs in place and use **Reintentar fallidos** to submit only those entries. Successful files remain in place.
5. If transport fails, use **Recuperar trabajo**. The app requests the known job or repeats the original submission with its original ID. For an uncertain outcome, check the destination before starting a new request.

The desktop checks destination names with the same rules as the CLI. It validates all input permissions before batch dispatch. Publication of a verified file uses an exclusive rename on Windows or a new hard link on POSIX. Cross-volume conversion first stages a copy in the destination folder. An existing name stops publication, including a name created by another writer during conversion. Filesystems without the required primitive fail closed. The default CLI, HTTP and MCP publication policy is unchanged.

Vite alone cannot authorize files. OCR controls belong to C3.

The development host loads the Python module from this checkout. It falls back to `python` on Windows and `python3` elsewhere. Packaging a standalone app and selecting an installed FileX distribution belong to E.

## Responsibility and recovery

- Native code owns file selection, drops, the output picker, interpreter, application data directory and random session ID. Only natively selected files are accepted as inputs. The webview can listen for drop notifications and has no shell or filesystem plugin. Changing the selection starts a new session.
- The host accepts `seleccionar_archivos`, `quitar_archivos`, `seleccionar_salida` and `solicitar`. The latter takes a [v1 request](../../contracts/v1/escritorio.schema.json). Transport uses one UTF-8 JSON object per line, up to 65,536 bytes including the newline. Diagnostics use stderr. The native host correlates each reply to the original ID and enforces a 90-second deadline per exchange. Background jobs have their own service timeouts.
- The six methods are `inspect`, `list_targets`, `convert`, `batch`, `ocr` and `job`. A request has exactly four fields. A response carries version 1, the request ID and one of `resultado` or `error`. An unparseable ID becomes an empty string. Metadata includes job state, verification status, uncovered checks, warning codes, counts and paths. OCR text, binary payloads, raw engine messages and traces stay out of the webview.
- For each write, create a unique request ID and keep it with the original arguments. The private session directory depends on the native session and the resolved read roots and optional output root. Its SQLite reservation associates the ID, request fingerprint and job ID before the worker starts. An identical submission retrieves the existing state. A different payload with that ID returns `conflicto`. Queries, results and cancellation require a reservation in this session.
- After transport loss, Rust reconnects once using the same session and request. Python checks the reservation before dispatching any write. If a worker disappeared or a reservation has no job record, treat `incierto: true` as requiring reconciliation. Inspect the destination before authorizing a new write. Use the known job ID with `accion: resultado` for details and honor `sondeo_ms` while working.
- Closing the app closes stdin. Python requests cancellation and joins the local workers. Rust waits up to eight seconds for the interpreter and then terminates and reaps it if needed. A fresh app launch requires fresh folder selection. Recovery covers Python restarts within the same native session. The preview has no cross-launch session browser. Local job records remain under the application's local data directory in `sessions`.

## Checks

```powershell
& $env:FILEX_PYTHON -X utf8 -m unittest pruebas.test_escritorio pruebas.test_destinos_escritorio pruebas.test_lote_cli -v
npm.cmd --prefix apps/desktop test -- --run
npm.cmd --prefix apps/desktop run build
cargo test --locked --manifest-path apps/desktop/src-tauri/Cargo.toml --all-features
```

The schema test uses the optional `jsonschema` package installed in the migration CI job. Offline tests simulate OCR. Rust tests use a real child interpreter, simultaneous queries, forced interpreter loss and graceful shutdown. The development check on Windows also converted a real PNG to WebP with ImageMagick. Repeating the ID after restarting Python recovered the same completed job and preserved the output modification time.

All 12 normalized observations of CLI, HTTP, MCP and watcher matched an isolated checkout of `9c5061e` under the same conditions. Compared with the [historical A1 capture](../../contracts/v1/windows.json), both versions differed in the rejected alternatives for DOCX and PPTX to PDF. Selected paths, coverage, warnings and outcomes matched. The cause of the historical difference remains open. Keep the original capture and the strict comparison in place.

## C2 acceptance

With ImageMagick on PATH and the original Git LFS alpha PNG available, run `python -m bench.migracion.lotes_escritorio`. It uses temporary files, tests one bad input at positions 1, 5 and 10 of ten, then checks 41 failures across three pages. It corrects and retries only failed inputs and compares bytes and modification times for earlier successes.

The Windows run passed these cases. An automated Chromium check used simulated native file selection and a real Python worker to exercise partial failure, correction, retry and rejection of existing output. The native dialog and OS drag gesture still need a manual desktop check. All 12 interface observations matched the local pre-C2 capture. The historical A1 difference described above remains open.

To withdraw the desktop, close the app and use the Python interfaces. The CLI and MCP require neither Tauri nor Node. No data migration is needed.
