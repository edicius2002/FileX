# Desktop conversion and OCR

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

The desktop checks destination names with the same rules as the CLI. It validates all input permissions before batch dispatch. Publication of a verified file uses an exclusive rename on Windows or a new hard link on POSIX. Cross-volume conversion first stages a copy in the destination folder. An existing name stops publication, including a name created by another writer during conversion. Filesystems without the required primitive fail closed. Since R3, CLI, HTTP and MCP batches share this publication mechanism. Single conversions on those three interfaces retain their previous policy. Desktop batches still use one worker.

Vite alone cannot authorize files.

## OCR

Choose **Extraer texto · OCR**, select one PDF, PNG or JPEG and choose a separate output folder. FileX writes a new `<name>.ocr.txt` or `<name>.ocr.pdf` and rejects existing names. The engine list describes supported options. It does not check for installed weights. Configure the worker with `FILEX_PY_OCR` before launching the app. Provide local models and engine binaries separately. PDF input requires Ghostscript. Missing OCR resources leave ordinary conversions available.

- TXT preserves native text by default. For PDF, choose a single page or a contiguous range of up to 100 pages. The form also supports completing existing text or forcing a fresh reading. RapidOCR offers experimental document profiles.
- Searchable PDF selects Tesseract on CPU. To replace an existing text layer, choose **Forzar OCR** and confirm rasterization of the chosen pages. The new PDF uses grayscale images. Check layout, reading order and figures against the source.
- Automatic device selection can fall back to CPU. An explicit CUDA request for recognition fails when unavailable. Check the reported engine, device, page counts and warnings. Open the saved file to read the text.

The development host loads the Python module from this checkout. It falls back to `python` on Windows and `python3` elsewhere. Packaging a standalone app and selecting an installed FileX distribution belong to E.

## Responsibility and recovery

- Native code owns file selection, drops, the output picker, interpreter, application data directory and random session ID. Only natively selected files are accepted as inputs. The webview can listen for drop notifications and has no shell or filesystem plugin. Adding or removing a file or changing the output folder starts a new session. Repeating the same selection preserves the session.
- The host accepts `seleccionar_archivos`, `quitar_archivos`, `seleccionar_salida` and `solicitar`. The latter takes a [v1 request](../../contracts/v1/escritorio.schema.json). Transport uses one UTF-8 JSON object per line, up to 65,536 bytes including the newline. Diagnostics use stderr. The native host correlates each reply to the original ID and enforces a 90-second deadline per exchange. Background jobs have their own service timeouts.
- The seven methods are `inspect`, `inspect_batch`, `list_targets`, `convert`, `batch`, `ocr` and `job`. A request has exactly four fields. A response carries version 1, the request ID and one of `resultado` or `error`. An unparseable ID becomes an empty string. Metadata includes job state, verification status, uncovered checks, warning codes, counts and paths. OCR text, binary payloads, raw engine messages and traces stay out of the webview.
- A single selection uses `inspect` to obtain the full metadata and supported OCR settings. Multiple files use `inspect_batch` with 1–32 absolute paths in `entradas`. The frontend also limits encoded groups to fit the line budget. Rust checks every path against the current selection before dispatch. Python checks each path within its read roots. The ordered `elementos` array contains only list metadata (signature, dimensions, transparency and extension warning), with `null` for an individual inspection error. This grouping applies only to inspection.
- For each write, create a unique request ID and keep it with the original arguments. The private session directory depends on the native session and the resolved read roots and optional output root. Its SQLite reservation associates the ID, request fingerprint and job ID before the worker starts. An identical submission retrieves the existing state. A different payload with that ID returns `conflicto`. Queries, results and cancellation require a reservation in this session.
- After transport loss, Rust reconnects once using the same session and request. Python checks the reservation before dispatching any write. If a worker disappeared or a reservation has no job record, treat `incierto: true` as requiring reconciliation. Inspect the destination before authorizing a new write. Use the known job ID with `accion: resultado` for details and honor `sondeo_ms` while working. The desktop adapter caps this recommendation at 150 ms. HTTP and MCP retain their own polling interval.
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

The Windows run passed these cases. An automated Chromium check used simulated native file selection and a real Python worker to exercise partial failure, correction, retry and rejection of existing output. The later R1 check covers native dialogs. All 12 interface observations matched the local pre-C2 capture. The historical A1 difference described above remains open.

## C3 acceptance

Run these checks from the repository root. The live comparison uses the mixed two-page O3 fixture from `bench/comparativa-2026/entradas.py`. Adjust interpreter paths for preinstalled workers. Tesseract needs its executable and language data. RapidOCR needs the corresponding local models and a compatible runtime for CUDA.

```powershell
python -m unittest pruebas.test_ocr_escritorio pruebas.test_ocr_documental pruebas.test_interfaces_chino_v2 pruebas.test_visor_regional -v
$env:FILEX_PY_OCR = (Resolve-Path .venv-ocr-tess/Scripts/python.exe).Path
python -m bench.migracion.ocr_escritorio .venv-compara/inputs/O3.pdf
python -m bench.migracion.ocr_escritorio .venv-compara/inputs/O3.pdf --formato pdf
$env:FILEX_PY_OCR = (Resolve-Path .venv-ocr/Scripts/python.exe).Path
python -m bench.migracion.ocr_escritorio .venv-compara/inputs/O3.pdf --motor rapidocr --dispositivo auto --paginas 2
python -m bench.migracion.ocr_escritorio .venv-compara/inputs/O3.pdf --motor rapidocr --dispositivo cuda --idioma zh-Hans+en
```

Windows results for the same input and options on both interfaces follow. Each run reported `aviso`. TXT bytes matched the CLI. The PDF test forced rasterization and independently read both searchable text layers with Ghostscript. Their text matched.

| Engine | Requested device | Actual device | Output | Pages | Native pages preserved | Characters |
| --- | --- | --- | --- | --- | --- | --- |
| Tesseract | CPU | CPU | TXT | 1–2 | 1 | 818 |
| Tesseract | CPU | CPU | PDF | 1–2 | 0 | 3374 |
| RapidOCR | Auto | CPU | TXT | 2 | 0 | 609 |
| RapidOCR (`zh-Hans+en`) | CUDA | RTX 5060 Laptop GPU | TXT | 1–2 | 1 | 816 |

These results check interface parity. Recognition accuracy was outside this test. Chromium with simulated native selection and a real Python worker verified TXT, the confirmation before rasterization, searchable PDF and switching back to conversion. The later R1 check also covers the native selection dialogs.

## R1 · Native checks on Windows

On 29 December 2026 the development executable ran on a separate Windows desktop with its own temporary WebView2 profile. Automation selected the PNG and destination through the native dialogs. The Rust bridge and Python worker produced a 2,496-byte WebP. A second request for that name was rejected and preserved the original bytes and modification time. For the O3 mixed PDF, forcing OCR required confirmation. The first attempt produced no PDF. After confirmation Tesseract on CPU wrote a PDF. The earlier C3 test covers its search layer.

## R5 · Selection and completion

The [R5 measurements](ronda-5.md) cover single and grouped inspections, time to completion, recovery and cancellation. The [native checks](r5-nativo.md) cover file dialogs and delivery of a Windows Shell data object to the actual OLE drop target, including a 308-character path. The mouse gesture itself remains untested. To check it manually, drag a fixture from Explorer onto the running app, verify its name and signature, then drop it again and check that the list contains one entry. Add a second file from another directory and confirm that the app offers only shared formats.

To withdraw the desktop, close the app and use the Python interfaces. The CLI and MCP require neither Tauri nor Node. No data migration is needed.
