# Round 12 · OCR through MCP and the folder watcher

**23 December 2026 · Windows x64 · Python 3.11.** Conversion counts come from
[Round 11](ronda-11.md). OCR has a separate evaluation.

## Integration and privacy

Using MCP SDK 2.4.0, a client connected over standard input and output first
advertised folder A. It then switched to folder B and sent
`notifications/roots/list_changed`. Four file inspections triggered two root
queries. After the notification the server denied access to A and allowed access
to B. The SDK issued a deprecation warning for the roots capability. Observation
in the original interactive client is still pending.

The folder watcher ran Tesseract on a synthetic PNG and wrote the expected
13 characters to TXT. Tests with a simulated engine covered rejection of invalid
options and paths before job creation, cancellation during recognition,
preservation of an existing destination, and exclusion of recognized text from
job results. The watcher skips its output directory.

```powershell
python -X utf8 -m unittest pruebas.test_ocr.SuperficiesOCR pruebas.test_hito4.ServidorReal pruebas.test_buscable_r11
python ci/paquete.py --sin-red
```

An isolated installation of the 0.2.0 wheel retained all five probe files.
The client integration test requires the MCP SDK. The searchable PDF test
requires Ghostscript and Tesseract with Spanish and English language data.

## Searchable PDFs

On the first page of the livestock inventory from Round 8, Tesseract 5.5.0
recognized 410 words at 400 dpi. Ghostscript extracted the embedded text.
After Unicode normalization and removal of whitespace, character frequencies
matched on each page. A separate test covered a synthetic two-page PDF.

The simulated checks include a blank page, an offset page range, and a changed
digit. Comparing character counts detects characters lost when creating a PDF.
Accuracy relative to the source, word positions, and selection order require
independent checks.

## Environment and limitations

In a disposable container based on `filex-c13:latest`, `msgconvert` failed to
load `Email::Address`. After installing `libemail-address-perl` 1.913-1, both
`perl -c /usr/bin/msgconvert` and the help command succeeded. The build recipe
includes that dependency. Rebuild the full image and test a real MSG file
before advertising that conversion.

The GPU had 5,796 MiB free, below the 6,000 MiB minimum. The extended CPU
benchmark still needs consolidation. RapidOCR completed D2 with three starts,
20 warm reads, and batches of 1, 10, and 50 pages. Concurrent workloads prevent
interpreting these as isolated timings. The measurements exclude native Linux
and a second physical machine.
