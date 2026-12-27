# Chinese OCR · independent follow-up on the frozen integration

**Recommendation — hold profile integration for a language fix.** The candidate
recovers all 32 positions on both synthetic layouts. Explicit Chinese language
selection fails after admission on every tested profile. Keep legacy defaults
and retain the experimental label after fixing and retesting. The reserved
sample stayed closed.

## MEASURED · high severity product defect

All six profiles passed with `idioma=auto`. All 24 combinations of these profiles
and `zh-Hans`, `zh-Hant`, `zh-Hans+en` or `zh-Hant+en` passed admission, then
raised `ValueError("motor OCR desconocido")` on a simulated v6 image response.
No TXT or JSON was left. Legacy `chino_historico=v6` with `zh-Hant` still worked.

The installed CLI reproduced this with **real CPU v6** on a generated PNG.
From the disposable installation described below, use fresh destination names.

```powershell
& $MainPython -B -m filex --raiz . ocr audit.png lang.txt --perfil-documental chino_auto --dispositivo cpu --salida-json lang.json --idioma zh-Hant --json
& $MainPython -B -m filex --raiz . ocr audit.png auto.txt --perfil-documental chino_auto --dispositivo cpu --salida-json auto.json --json
```

The first call exited 2 with the message above. The second exited 0 and
published both files with one indexed box. The two runs used the same raster.
The only recognition option changed was the requested language.

At the candidate revision, `filex/ocr.py:263` passes the PP variant to
`_leer`. The explicit-language check at line 174 calls `resolver("v6", idioma)`.
`filex/idiomas_ocr.py:27` rejects this identifier. Admission had resolved the
supported engine name `rapidocr`. Use the engine's language mapping for PP
variants and keep the worker provider and multilingual checks. Retest all 30
profile cases and the installed CLI. Add explicit-language successes to
stdio and watcher coverage before releasing. For local experiments, omitting
the language selects the working automatic path.

## MEASURED · identity and counts

The branch remained on the [baseline auditor](ocr-chinese-audit.md) while
the launcher exported the candidate by hash. Both targets share the same
runner and independent controls byte for byte.

| Object | Hash |
| --- | --- |
| Baseline and candidate parent | `5335885d35e0f13b0204180322137bdb99cc5d0a` |
| Candidate | `5c1dd5450aa3360d61b4f967e54feee41696c1f7` |
| Auditor commit | `e4d3c5ea397149405216f4b66d7388e607f86833` |
| Runner SHA-256, both runs | `4ed29db079838504f0253265b61c5e58e392358a3a593ade0bd0c5468e82765c` |
| Controls SHA-256, both runs | `65c91e01cd15e6c2fb9f42faa88c4d181fdfda16bea26060fbe87d14eae18e13` |
| Separate profile probes SHA-256 | `72714534e35f6c818afb37b28f01c55e56e152e8eef2a91fb802e99a2364b710` |

| Suite | Passed | Skipped | Failed |
| --- | ---: | ---: | ---: |
| Frozen procedure, baseline | 147 | 0 | 0 |
| Frozen procedure, candidate | 147 | 0 | 0 |
| Harness self-tests, candidate run | 3 | 0 | 0 |
| Candidate's additional document and worker grid tests | 18 | 0 | 0 |
| Separate installed profile probes | 5 | 0 | 1 |
| Deliberate replay of obsolete MCP assertion | 0 | 0 | 1 |

Each 147 comprises 98 source and 34 vision tests from the respective target,
plus 6 independent pilot, 2 independent vision and 7 independent installed
tests. The target's own tests can change between commits. One additional
profile probe contains the entire 30-case matrix. Count its 24 rejected
combinations separately from the test count.

**Informational · obsolete test assumption.** Replaying only
`Contract.test_stdio_catalog_and_admission` from the baseline against the
candidate failed at the exact case dictionary comparison on line 74. The
old assertion expected admission of explicit null historical mode and
rejection of the profile. The candidate has a 30-case matrix, adds profiles
and rejects nulls. Its updated assertion passed. The language defect above
is independent of that contract change.

## MEASURED · order and controls

Each cell shows positions correct out of 32 and inverted pairs out of 496.
The core legacy path remained unchanged. The regional selector now invokes
`tall_han_number_columns` on the numeric suffix fixture.

| Fixture | Legacy, both | Column indices, both | Regional baseline | Regional candidate |
| --- | --- | --- | --- | --- |
| Han | 2, 168 | 32, 0 | 32, 0 | 32, 0 |
| Han and decimal suffixes | 2, 168 | 32, 0 | 0, 280 | 32, 0 |

The frozen controls retained 9/9 ruled cells in row order, with zero
vertical triggers on the six horizontal, mixed, sparse and empty fixtures.
The separate candidate test carried a pixel grid through the worker's
evidence conversion to the automatic profile. The same tall cells **without**
grid evidence selected columns. Unruled tables remain a coverage risk.
Identity, heading, discrepancy, amount, correction and cache tests stayed green.

**SUCIA · CPU wall time.** Candidate medians in microseconds per synthetic
page over nine rotating batches of 128 calls were 157.70, 760.14 and
2033.53 for legacy TXT, column indices and regional TXT on Han. Numeric
suffixes yielded 157.62, 756.20 and 2137.87 respectively. The loop witness
moved from 52.63 to 50.34 ms and ffprobe from 81.55 to 82.46 ms. The
baseline numeric selector abstained, so its elapsed time covers different
work. Separate runs do not establish a speed change.

## MEASURED · interfaces, privacy and publication

* Windows Python 3.11.18, installed FileX 0.2.0, MCP SDK 2.4.0. The frozen
  install and a second disposable install for the extended probes excluded
  the checkout from imports. Core, CLI and the fresh stdio schema exposed
  both new options. All six legacy readers remained advertised.
* The watcher has no direct flags for the two new fields. Its documented
  `--params` route produced TXT with a profile, rejected a fixed JSON path
  before reading, and did not repeat the job on restart with saved memory.
  This check used a simulated reader.
* A new stdio server rejected 14/14 single-field nulls before issuing job IDs.
  Real RapidOCR 3.9.2 with ONNX Runtime 1.29.0 on CPU then completed a paired
  job with automatic language. A repeat failed on overwrite protection.
  Both destination paths matched, and the repeat preserved both files.
  The full transcript, synthetic marker, tested geometry and score keys,
  and source and TXT digests were absent from captured replies and both
  persisted job records. These checks are limited to the tested representations.
* The independent replay checked source, raster and TXT hashes, detector
  indices, complete permutations, detector-order and selected literals, and
  rejection after editing a literal. The simulated automatic-language runs
  preserved repeated and empty slots and distinguished zero from null scores.
* Pre-existing destinations, collisions at link creation and injected I/O
  errors passed for each destination, six cases in all. A final verification
  error with both links already present removed both outputs. Existing
  sentinel bytes and source bytes survived, no staging files remained in the
  output directory and retries succeeded. Candidate tests also covered
  cancellation after one or both links. Two filenames can still be briefly
  visible before job completion. Crash recovery remains unverified.

## Reproduction

Use the baseline environments and a local `$OcrPython` with Pillow, RapidOCR
and the installed v6 weights. All three variables hold absolute interpreter
paths. Run in a fresh PowerShell session at the auditor checkout. The first
two commands after assigning the revision are the unchanged controls.

```powershell
$rev = '5c1dd5450aa3360d61b4f967e54feee41696c1f7'
& $MainPython -B -X utf8 -m unittest pruebas.test_auditoria_chino.Harness
& $MainPython -B -X utf8 bench/scripts/auditoria_chino.py --revision $rev --vision-python $VisionPython

$probe = (Resolve-Path bench/scripts/auditoria_chino_perfiles.py).Path
$work = Join-Path (Resolve-Path .filex-cache).Path ('profiles-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $work | Out-Null
& $MainPython -B -c "import sys, pathlib, io, zipfile; from bench.scripts.auditoria_chino import snapshot, run, ROOT; w=pathlib.Path(sys.argv[1]); print(snapshot(sys.argv[2],w)); zipfile.ZipFile(io.BytesIO(run(['git','archive','--format=zip',sys.argv[2],'pruebas/test_ocr_documental.py'],ROOT))).extractall(w/'source'); (w/'old_contract.py').write_bytes(run(['git','show','5335885:pruebas/test_diagnostico_mcp_chino.py'],ROOT))" $work $rev
$env:TEMP = $env:TMP = $env:FILEX_CACHE_DIR = $work
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:CUDA_VISIBLE_DEVICES = ''
$env:HF_HUB_OFFLINE = '1'
$env:FILEX_PY_OCR = $OcrPython
Set-Location -LiteralPath (Join-Path $work source)
& $MainPython -B -m unittest pruebas.test_ocr_documental.Document
& $VisionPython -B -m unittest pruebas.test_ocr_documental.WorkerGrid
$env:PYTHONPATH = $work
& $MainPython -B -m unittest old_contract.Contract.test_stdio_catalog_and_admission
Set-Location -LiteralPath $work
$env:PATH = $work
$env:PYTHONPATH = Join-Path $work site
& $MainPython -B -m pip install --no-index --no-deps --no-cache-dir --no-build-isolation --no-compile --target site ./source
& $OcrPython -B -c "from PIL import Image,ImageDraw,ImageFont; img=Image.new('RGB',(540,140),'white'); ImageDraw.Draw(img).text((30,20),'AUDIT 64132',fill='black',font=ImageFont.truetype('arial.ttf',56)); img.save('audit.png')"
& $MainPython -B -X utf8 $probe
```

The obsolete assertion and the supplemental language test each exit 1 on
this candidate. Run the CLI pair above in the same disposable folder for
the real-language reproduction. Keep generated outputs local. No active
server or deployment configuration is involved.

**PENDING.** Independent visual review, blind accuracy, field and record
precision, unruled tables, manuscript accuracy, overall inference cost,
memory, CUDA, other filesystems and the existing client's cached schema
remain unmeasured. No reserved pages or private OCR outputs were opened.
