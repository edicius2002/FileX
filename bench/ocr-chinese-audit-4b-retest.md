# Chinese OCR · explicit language retest

**Decision — close the high-severity language defect at `8fc8db3`.**
The installed package published replayable TXT and JSON for all 24 explicit
profile and language combinations with simulated readers. A real CPU v6
run with `zh-Hant` produced identical TXT through the installed CLI, a fresh
MCP stdio server and the watcher. Keep profiles opt-in and experimental.
This retest clears the [previous integration blocker](ocr-chinese-audit-4b.md).
Blind accuracy remains pending.

## MEASURED · revisions and integrity

| Object | Git commit or SHA-256 |
| --- | --- |
| Corrected candidate | `8fc8db3389543adabcfe4a930bf36d4b33664f13` |
| Direct parent with the defect | `5c1dd5450aa3360d61b4f967e54feee41696c1f7` |
| Frozen audit | `e4d3c5ea397149405216f4b66d7388e607f86833` |
| Supplemental audit | `4985b5bf37f751801f4c394ecbf6fa7213aa0174` |
| Runner | `4ed29db079838504f0253265b61c5e58e392358a3a593ade0bd0c5468e82765c` |
| Independent controls | `65c91e01cd15e6c2fb9f42faa88c4d181fdfda16bea26060fbe87d14eae18e13` |
| Supplemental probes | `72714534e35f6c818afb37b28f01c55e56e152e8eef2a91fb802e99a2364b710` |

All three file hashes matched the previous report. The candidate was
exported by commit into private temporary storage. Tests ran on Windows
with Python 3.11.18, FileX 0.2.0 and MCP SDK 2.4.0. Two isolated installations
used local build tools with package indexes and dependencies disabled.

| Suite | Passed | Skipped | Failed |
| --- | ---: | ---: | ---: |
| Frozen procedure, source and vision regressions | 132 | 0 | 0 |
| Frozen independent controls, including installed checks | 15 | 0 | 0 |
| Harness self-tests | 3 | 0 | 0 |
| Candidate document tests and worker grid | 22 | 0 | 0 |
| Unchanged supplemental probes | 6 | 0 | 0 |
| **Current checks** | **178** | **0** | **0** |
| Deliberate historical MCP assertion, separate | 0 | 0 | 1 |

The 147 frozen-procedure tests remained green across the baseline, parent
and corrected candidate. The target supplies its own regression modules.
The supplemental suite improved from 5/6 to 6/6. Matrix rows below are
subcases and manual probes, excluded from the test count.

**Informational.** The explicitly replayed `5335885` test
`Contract.test_stdio_catalog_and_admission` still fails at line 74 on
the old expected dictionary. It assumes explicit null historical mode
is admitted and profiles are rejected. The updated 30-case contract passed.
The fresh server rejected all 14 single-field nulls before job admission.

## MEASURED · publication and negative controls

| Scenario | Parent | Corrected |
| --- | --- | --- |
| Simulated v6, six profiles × four explicit languages | 0/24 pairs | 24/24 pairs |
| Simulated v6, six profiles × automatic language | 6/6 pairs | 6/6 pairs |
| Installed real v6 CLI, `chino_auto` and `zh-Hant` | Exit 2, neither file | Exit 0, both verified |
| Installed real v6 CLI, `chino_auto` and automatic language | Exit 0 | Exit 0, both verified |

The explicit languages were `zh-Hans`, `zh-Hant`, `zh-Hans+en` and
`zh-Hant+en`. The unchanged installed probes checked exact replay, source
and TXT hashes, original indices, repeated literals, an empty slot, zero
and null scores, and rejection of modified evidence. The candidate's
simulated CLI matrix also checked all 30 requested languages and profiles
in the JSON and the actual multilingual setting.

The only production change maps PP variants to `rapidocr` for the explicit
language lookup in `filex/ocr.py:174–177`. The provider, device and actual
language checks still run. Separate installed checks using simulated worker
responses confirmed the candidate's negative tests.

* All three variants (`v6`, `v6-server`, `v5-mobile`) published valid pairs
  for `chino_registros` with `zh-Hant`. Each retained its variant.
* Each variant rejected five invalid replies. A missing provider, CUDA
  provider on CPU, wrong device, missing language and a worker reporting
  `zh-Hant` in place of `multilingüe` gave 15/15 rejections without output.
* All six unsupported requests (`es`, `en`, `es+en`, `zh`, `zh-Hant+es`,
  `multilingüe`) failed before reading. Legacy historical v6 with explicit
  `zh-Hant` still succeeded.
* Pre-existing paths, collisions during link creation and injected I/O
  failures on either destination passed all six cases. Final verification
  failure rolled back both published links and a retry succeeded.
  Cancellation after one or both links also passed.

## MEASURED · installed CPU inference and privacy

RapidOCR 3.9.2 and ONNX Runtime 1.29.0 used the local v6 reader on a
generated one-line Latin and decimal PNG. The explicit and automatic CLI
runs and the additional explicit MCP run each yielded one box. All three
pairs matched the input and TXT digests, reconstructed the same 11 TXT
bytes and retained the requested language separately from the observed
`multilingüe`, `v6`, `cpu` and `CPUExecutionProvider` metadata.

The fresh explicit-language MCP session rejected a null language and
`es` before accepting `zh-Hant`. Its completed job returned both verified
paths. The separate supplemental MCP session exercised automatic language,
all null fields and an overwrite failure that preserved both files. The
installed watcher accepted the profile via `--params`, produced only TXT,
and skipped the unchanged PNG on restart with persisted memory. A fixed
JSON destination was rejected in the simulated watcher test.

No tested transcript, base64 prefix, source or TXT digest, weight digest
key, polygon, literal or confidence key appeared in the explicit MCP
replies, watcher output or their two persisted job records. Both source
copies remained unchanged. The disposable server emitted SDK deprecation
warnings for the roots capability. Requests completed successfully.
The active server and client configuration were untouched.

## MEASURED · order and CPU postprocessing

Both 32-box fixtures matched the parent. Column indices and regional TXT
each recovered 32/32 positions with 0/496 inverted pairs for both Han-only
and numeric-suffix labels. Legacy vertical TXT remained at 2/32 positions
and 168/496 inversions on each fixture. The ruled table preserved 9/9
cells, while the same tall cells without grid evidence selected columns.
None of six horizontal, mixed or weak controls triggered vertical order.

**SUCIA.** Median microseconds per synthetic page over nine rotating
batches of 128 calls were 155.80, 760.70 and 2043.58 for legacy TXT,
column indices and regional TXT on Han. The numeric fixture yielded
157.39, 761.92 and 2181.77 respectively. Loop witnesses moved from 58.00
to 50.07 ms and ffprobe startup from 78.68 to 82.59 ms. These wall times
describe postprocessing only. No cross-run speed claim follows.

## Reproduction

Follow the [previous reproduction](ocr-chinese-audit-4b.md#reproduction)
with `$rev = '8fc8db3389543adabcfe4a930bf36d4b33664f13'`. Keep the same
three controls and isolated interpreters. The obsolete assertion is the
only expected nonzero exit. In the disposable installation, run the
two CLI commands in the previous report. To reproduce the old language
failure, change only the target to the direct parent in a fresh directory.
Its explicit CLI call returns `motor OCR desconocido`.

For the separate real comparison, start a temporary `python -B -X utf8
-m filex.mcp --raiz <work>` via the SDK stdio client with the installed
package and CPU worker environment. Use absolute paths under that root.
Call `ocr` on the same generated PNG with fresh TXT and JSON destinations,
`dispositivo=cpu`, `perfil_documental=chino_auto` and `idioma=zh-Hant`.
Poll `job` with `accion=resultado` through completion. For the watcher,
place a byte-identical PNG in a separate input folder and run twice with
the same memory file and output directory.

```python
import json
import subprocess
import sys
from pathlib import Path

options = {"perfil_documental": "chino_auto", "dispositivo": "cpu"}
root = Path.cwd()
cmd = [
    sys.executable, "-B", "-X", "utf8", "-m", "filex.watcher",
    "--raiz", str(root), "--vigilar", str(root / "input"),
    "--salida", str(root / "out"), "--destino", "txt", "--ocr", "rapidocr",
    "--idioma", "zh-Hant", "--params", json.dumps(options),
    "--memoria", str(root / "memory.json"), "--estables", "1",
    "--ciclos", "1", "--sin-cerrojo", "--json",
]
for _ in range(2):
    subprocess.run(cmd, stdin=subprocess.DEVNULL, check=True, timeout=180)
```

Compare all TXT bytes and replay each JSON via `filex.ocr_documental.render`.

**PENDING.** The reserved sample stayed closed. The generated PNG tests
language routing and publication. It supplies no estimate of Chinese
character accuracy, names, amounts or handwriting. Real inference with
other PP variants, GPU execution, crash recovery, cross-platform publication,
the full repository suite and independent visual review remain unverified.
