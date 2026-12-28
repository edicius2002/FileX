# Chinese OCR · Initial local release checks

## Editable review and GPU

The [CLI guide](../GUIA-DE-USO.md#chinese-ocr-with-editable-local-review)
describes the private three-file output. In Windows on an RTX 5060 Laptop
GPU the following runs used CUDA. Times are primary model page timings
reported by the worker. They exclude startup, comparison and publication.

| Input | Primary | Secondary | Primary time | Alert groups |
| --- | --- | --- | ---: | ---: |
| Historical print, development | v6 | v6-server | 11.62 s | 3 |
| Historical register, development | v6 | v6-server | 8.90 s | 5 |
| Generated simplified print, isolated wheel | v6 | — | 7.42 s | 0 |

The print run explicitly set the 4096 MiB minimum. The register used the
new default and reported CUDA for both models with 5339 and 4987 MiB free
at the respective checks. The isolated 0.2.0 wheel selected CUDA in auto
mode at 5286 MiB. Unit tests simulated 4095 and 4096 MiB. Actual operation
at the exact boundary remains unmeasured. The minimum concerns available
memory at admission. It does not reserve memory or guarantee a fit.

The historical print TXT was byte-identical on CPU and GPU. The redundant
CPU v6-server trial was stopped after the CUDA run completed. A CPU PDF
raster test at 150 dpi reproduced the traditional print reference after
whitespace normalization. All three TXT files from the two historical
pages and PDF replayed byte-for-byte from their evidence. Local Chromium
tests covered export, edit, reorder, omission, heading reversal, save,
resume, invalid page separators, alternate reading and box selection.

Two executions of the same 212-test selection passed across complementary
Python environments. The OCR environment passed 209 and skipped three.
The MCP environment passed 206 and skipped six. Together they covered
211 distinct tests. The WSL-specific test remained unavailable.
The [holdout](ocr-chinese-holdout.md) stayed closed. No archival accuracy,
handwriting recognition or automated name-to-amount validation is claimed.

## MCP review check

The release branch and local checkout each processed a synthetic traditional
Chinese image through a fresh stdio server with both review flags enabled.
Both reported CUDA for the primary and secondary readers, returned the
three paths and one review alert, and replayed the exact TXT from JSON.
The primary text matched the reference after whitespace normalization.
The alternate reading is for visual review only.

## CPU interface checks

**27 December 2026.** The working checkout passed six real CPU reads of
two generated horizontal pages. The CLI, a fresh local MCP stdio server
and the folder watcher produced identical UTF-8 TXT bytes for each script.
Each CLI and MCP job also published a JSON file that replayed to the exact
TXT and matched its source digest. Both watcher restarts skipped the
unchanged input. The watcher published only TXT.

| Language | Edits per page | Digit edits | CLI (s) | MCP (s) | Watcher (s) | Restart (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Simplified, zh-Hans | 0/112 | 0/25 | 19.063 | 21.274 | 16.648 | 1.936 |
| Traditional, zh-Hant | 0/112 | 0/25 | 16.749 | 19.480 | 15.810 | 2.366 |

Each reading used the explicit language and the chino_auto profile on
Windows with PP-OCRv6 Small, RapidOCR 3.9.2, ONNX Runtime 1.29.0,
Python 3.11.18 and MCP SDK 2.4.0. The [fixture generator](../scripts/validar_idiomas_ocr.py)
provides both references and the Unicode NFC metric with whitespace
collapsed. These are two distinct inputs reused across three interfaces.
The run gives no estimate for archival pages, handwriting or new sources.
Each timing is one wall-clock observation under concurrent load including
process startup and shutdown. MCP also includes client setup and polling.

## Reproduce from the checkout

Use the local Windows OCR environment with the three v6 weights and the
FileX environment with the MCP SDK. Supply the existing generated fixture
directory or prepare a fresh one with the first command. The extra MCP
server exits after each reading. The active server stays untouched.

~~~powershell
.\.venv-ocr\Scripts\python.exe -B -X utf8 scripts\validar_idiomas_ocr.py --preparar .filex-cache\ocr-chino\v1-interfaces\fixtures
$env:Path="$PWD\.venv-motores\Library\bin;$PWD\.venv-motores\Scripts;$PWD\.venv-motores;$env:Path"
.\.venv-motores\python.exe -B -X utf8 -m bench.scripts.interfaces_chino .filex-cache\ocr-chino\v1-interfaces\fixtures
~~~

The measured run used the existing generated directory
.filex-cache/idiomas-r14/muestras. The [probe](scripts/interfaces_chino.py)
keeps each run under .filex-cache/ocr-chino/v1-interfaces/ in a fresh
private directory. It exits nonzero on a failed check or reference mismatch.
The final run used a local environment that permits Windows asyncio to
create its internal loopback socket pair. In the restricted shell, two
attempts stopped at client event-loop initialization before the MCP server
could start. Both blocked processes were closed. No external service,
held-out page or GPU inference was used.
