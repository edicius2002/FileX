# Chinese OCR · frozen revision audit

**Decision for `5335885` — keep the existing defaults.** Keep column order,
orientation, evidence and review experimental. The selector got 32/32 positions
right on a synthetic vertical page, then 0/32 when numeric suffixes changed its
vote. The geometry was identical. Automatic activation would be premature.

## MEASURED · local reproduction

Use a trusted local commit and two existing Python environments. The main one
needs pip, setuptools ≥77, wheel, MCP SDK 2.x, AnyIO and jsonschema. The second
needs Pillow, NumPy, OpenCV and Open Guji CV. One interpreter can fill both
roles. Keep Git and ffprobe on the launcher's PATH. From the repository root,
set `$MainPython` and `$VisionPython` to the respective executables and run

```powershell
& $MainPython -B -X utf8 -m unittest pruebas.test_auditoria_chino.Harness
& $MainPython -B -X utf8 bench/scripts/auditoria_chino.py --revision 5335885 --vision-python $VisionPython
```

The launcher resolves the hash and exports selected tracked files with
`git archive` into a new temporary directory in its own `.filex-cache`.
The runner and independent controls come from the invoking checkout. Compare
both reported SHA-256 values across runs. Keep the same pair when changing
the target commit. The runner loads source tests in separate interpreters and
installs the exported package into a disposable target with pip's
`--no-index --no-deps --no-build-isolation`. The installed phase excludes the
exported tree from the import path and verifies the imported package location.
Temporary files are removed after the run. Only run trusted revisions since
the build backend and tests execute local code.

Exit 0 requires passing tests, no skips, working legacy surfaces and perfect
order on the clear Han control for both pilots. Inspect **both** order tables
even on success. The numeric stress case measures abstention separately.
Exit 1 means a failing or incomplete phase. Exit 2 covers invalid arguments,
export or storage failure. A negative run with `--revision HEAD` returned 2.
The JSON reports counts, test identifiers and measurements. Child logs and
assertion details stay out of it. A missing or failed ffprobe witness yields
`null` and makes timing comparisons inconclusive.

### Run record

Windows, CPU, Python 3.11.18 in both environments, FileX 0.2.0, MCP 2.4.0.
No OCR model ran. All inputs were synthetic, including the evaluation bank
unit tests. No development documents, held-out material or private cache
were needed.

| Item | Value |
| --- | --- |
| Target commit | `5335885d35e0f13b0204180322137bdb99cc5d0a` |
| Runner SHA-256 | `4ed29db079838504f0253265b61c5e58e392358a3a593ade0bd0c5468e82765c` |
| Controls SHA-256 | `65c91e01cd15e6c2fb9f42faa88c4d181fdfda16bea26060fbe87d14eae18e13` |

| Phase | Existing tests | Independent tests | Skipped |
| --- | ---: | ---: | ---: |
| Source and MCP | 98/98 | 6/6 | 0 |
| Source with vision libraries | 34/34 | 2/2 | 0 |
| Installed package | — | 7/7 | 0 |
| Total | 132/132 | 15/15 | 0 |

The 132 include three VLM adapter tests with simulated dependencies. The
separate harness command passed 3/3 checks for revision selection, invalid
permutations and failure reporting. This scope covers 13 existing Chinese
OCR modules and the new controls. The full repository suite remains pending.

### Order and elapsed CPU workload time · SUCIA

Eight vertical columns of four boxes start in row-major order. Each alternate
row shifts by one pixel. The independent target traverses columns from right
to left and entries from top to bottom. Unique labels map TXT lines back to
their original indices. Missing or duplicated identities invalidate scoring.
Each cell below reports exact positions, inverted pairs and median elapsed
microseconds per page on CPU.

| Input | Core `vertical` TXT | Pilot column indices | Pilot regional TXT |
| --- | --- | --- | --- |
| Three Han characters | 2/32, 168/496, 154.04 µs | 32/32, 0/496, 766.78 µs | 32/32, 0/496, 2032.96 µs |
| Two Han characters plus 0–31 | 2/32, 168/496, 154.50 µs | 32/32, 0/496, 756.05 µs | 0/32, 280/496, 1156.40 µs |

**Pilot limitation.** With two-digit suffixes, 22/32 lines have only 50%
Han characters. The selector requires at least 60% and a strict majority of
voting lines. It returned `abstain / weak_vertical_evidence` and retained
detector order. All boxes survived. Keep this case in future comparisons
and count abstentions in the denominator. The column algorithm alone has
no language or table guard.

Each measurement used a warm-up and nine batches of 128 calls with rotating
order. The column call returns indices only. The regional call classifies,
orders and renders prebuilt evidence. The single-thread loop moved from
50.12 to 39.89 ms and warmed ffprobe startup from 81.66 to 78.09 ms.
The drift limits interpretation. These are indicative wall times for
postprocessing only. Compare implementations in the same batch before
making performance decisions.

### Independent pilot controls

| Check | Observation |
| --- | --- |
| Identity and headings | Both pilots recovered 24/24 detector permutations with repeated literals. The heading stayed literal unless reversal was requested. |
| Horizontal and weak inputs | Zero vertical triggers in six cases covering modern horizontal text, a Latin table with one Han detection, folio, missing geometry, empty and mixed input. |
| Ruled table | Tall cells without rules triggered vertical selection. Passing the grid detected from synthetic pixels retained 9/9 cells in row order. Automatic grid delivery is a separate integration requirement. |
| Evidence | JSON replay preserved whitespace, empty slots, combining characters, indices, polygons, zero and missing scores. Invalid orders and malformed scores failed. |
| Alignment | One inversion and one unassigned box survived comparison. Similar text-only candidates stayed ambiguous. A unique disagreement retained both alternatives with unknown confidence and no inferred GLM region. A mismatched image failed. |
| Amounts | Two assignments fit the same total. Neither amount became a verified value. The 8,192-combination case exceeded the 4,096 limit and returned incomplete. |
| Review | Only the unresolved crop ran. Four requests produced three reader calls and one cache hit. Changing model or configuration missed. Stale evidence, altered pixels, duplicate decisions and corrupt cache failed. Corrections left engine evidence intact. |

### Installed core and compatibility

| Public option | Core options | CLI help | MCP schema | Watcher help |
| --- | --- | --- | --- | --- |
| `chino_historico` | Yes | Yes | Yes | Yes |
| `perfil_documental` | Absent | Absent | Absent | Absent |
| `salida_json` | Absent | Absent | Absent | Absent |

The absent options are baseline capability gaps. The independent pilot
results do not establish that the installed package performs those steps.
The watcher column checks direct flags. It makes no claim about JSON
parameters accepted through `--params`.

* CLI, service jobs and a real watcher step used a simulated CPU worker.
  Bare historical mode selected v6. Consensus kept the primary TXT bytes,
  reported discrepancies and left the input intact. A repeat watcher step
  processed nothing. A pre-existing output survived and a worker failure
  published no partial TXT.
* No content marker or checked base64 prefix appeared in the tested CLI
  metadata, watcher summaries, service responses or job records. The service
  hid an injected worker exception. These checks cover specific markers.
* The fresh installed stdio server matched the catalog, rejected 401 dpi and
  returned an asynchronous overwrite failure for a protected destination.
  Live stdio used an invalid PDF to prevent inference. Successful publication
  was exercised through the in-process service. The original external client
  session remains unverified.
* Admission accepted 72 and 400 dpi and 100 pages. Invalid types, 71 or 401
  dpi, 101 pages, invalid deadlines, incompatible options and an output
  outside the root failed. The existing MCP regression captures a baseline
  discrepancy for explicit null historical mode. Its schema rejects null
  while the service accepts it as omission.

## PENDING · integration and release decision

Repeat both commands with the supplied frozen candidate hash. Compare
module counts, the CLI and watcher flag matrix, installed catalog and live
schema, and TXT compatibility. When the proposed fields are advertised, the
audit checks the six profile choices, invalid profile rejection and refusal
of conflicting or out-of-root JSON paths. Reconcile any intentional contract
change explicitly, including older tests expecting absent fields.

Before enabling a JSON output, exercise a successful paired publication
through the installed candidate. Reconstruct TXT from indexed literals,
verify both paths and provenance, then test cancellation, destination
collisions, invalid evidence, failure on the second publication and watcher
restarts. Check that job metadata excludes alternatives, pixels, scores,
coordinates, corrections and raw worker errors. Repeat the numeric and grid
controls through the actual automatic profile. These candidate checks are
open until the integration revision is supplied.

**Blind evaluation remains closed.** The supplied inventory reports 44
records, 30 reserved and zero independent visual reviews. No blind page
was scored. Regional CER, exact names and amounts, complete record links,
real omissions and duplicates, profile errors, handwriting accuracy,
inference cost, peak memory and human review time remain pending.

For a later authorized comparison, freeze references and eligibility before
scoring. Pair the same page and region across revisions with identical image,
model, resolution and orientation. Report legible denominators and exclusions,
missing boxes, duplicate boxes, abstentions, exact positions and inverted
pairs. Count missed eligible fields as errors. Separate handwriting, print,
tables and mixed pages. Preserve per-page regressions alongside totals.

| Proposed decision | Criteria |
| --- | --- |
| Activate for a specific profile | All mandatory integrity and privacy checks pass. Independent held-out comparisons improve both exact positions and pair inversions with no deterioration in regional CER, names, amounts, record links, coverage, horizontal order, table relationships or false vertical triggers. Confirm acceptable CPU, memory and review cost against an agreed budget. |
| Keep experimental | Integrity passes but references, coverage, installed behavior or cost evidence are incomplete, or abstention prevents a consistent gain. Keep column sorting, orientation, optional evidence, discrepancy alerts, amount hypotheses and selective review opt-in. Evaluate handwriting separately. |
| Reject the affected change | Any disclosure, overwritten source, partial publication, dropped or duplicated identity, fabricated score or geometry, stale correction reuse or automatic promotion of an ambiguous total blocks release. Reject default activation on a control regression or absent reproducible benefit after independent evaluation. |
