# Historical Chinese OCR over MCP

This report records the original baseline. The
[integrated experiment](ocr-chinese-integration.md) adds two optional fields,
rejects explicit nulls and updates the probe to test the current contract.

At revision `0f02051`, the FileX catalog and a fresh local stdio server
returned the **same OCR input schema**. This worker's active tool declaration
also included `chino_historico`. A separate session reported it missing.
The cause of that difference remains open.

## Reproduce offline

From the checkout, use a trusted Python with MCP SDK 2.x, AnyIO and
`jsonschema`. The FileX core has no dependency on this benchmark.

```sh
python -B -X utf8 bench/scripts/diagnostico_mcp_chino.py
python -B -X utf8 -m unittest pruebas.test_diagnostico_mcp_chino pruebas.test_chino_historico
```

The probe runs `python -m filex ocr --help`, `python -m filex.mcp --catalogo`
and `python -m filex.mcp --raiz <temporary-root>` with the same executable,
checkout and isolated temporary storage. It restricts executable discovery
to the temporary directory to avoid unrelated conversion and Docker probes.
It initializes an SDK client, lists tools and calls only this disposable
server. The active session comparison is a separate manual observation.
No installed service needs to change.

Use trusted local worker environments. To compare an isolated checkout
with an existing installation, repeat the first command with process-local
`FILEX_PY_OCR`, `FILEX_PY_VLM` and `FILEX_MODELOS_CHINOS` pointing to the
two CPU worker interpreters and Chinese model cache. These settings affect
the inventory probe only. It queries distribution metadata with isolated
Python, streams ONNX files through the adapter's SHA-256 verifier and checks
VLM file presence and size. No model imports, inference or downloads.

Exit 0 means matching reader lists, schema hashes, FileX versions and expected
job admission. Exit 1 indicates drift and 2 a failed probe or unsupported SDK.
Missing weights do not change the contract result. The tests also pin the
schema validation matrix. With SDK 1.x or no SDK the stdio test skips.

## Observations

| Surface | Result |
| --- | --- |
| Core `ocr.CHINO_HISTORICO` | `v6`, `v6-server`, `v5-mobile`, `glm`, `tonggu`, `consenso` |
| CLI help and parser | Same six. A bare `--chino-historico` selects `v6`. Omission leaves historical mode off. |
| Serialized catalog | Optional string enum with the six values. Only `entrada` and `salida` required. Extra fields forbidden. |
| Fresh `initialize` and `tools/list` | FileX 0.2.0, Python 3.11.18, MCP SDK 2.4.0. Same 12 properties and complete OCR input schema as the catalog. |
| Active worker declaration | All 12 names and six reader values match. Only the rendered tool signature was available. Server version, interpreter and raw response unknown. |
| Previously reported session | Field absent according to the observer. No raw listing from that connection available here. |

Both local OCR input schemas had SHA-256
`41b5035b47186666822e852c1bd594a091f9aa9e3b985a22714e208248c3baf3`
over sorted, compact UTF-8 JSON with literal Unicode. The shell's default
Python 3.13.13 had MCP SDK 1.30.0 and failed the probe's version check.
There is no evidence that either active session used that interpreter.

**Minimum missing check.** On the affected connection, compare the raw
`tools/list` OCR property names and enum with the client's rendered declaration
at the same time. Record `initialize.serverInfo.version` and a local schema
digest. If the raw field exists, check client filtering and cached declarations.
If it is missing on the wire, check the running interpreter, imported FileX
revision and process start relative to the change. `filex.mcp.construir`
builds its tool list once per server instance. Different launches, an older
running process and client caching remain hypotheses. Keep process details,
paths and raw traffic local. A matching package version alone cannot establish
the revision.

## Admission matrix

Every request used a synthetic invalid PDF, CPU and a pre-existing TXT.
An admitted call returned a job ID. Polling `job` with `accion=resultado`
confirmed failure at overwrite protection, before any reader ran. The target
remained unchanged. Rejections returned an immediate error without a job.
The probe reports classifications only. Schema validation uses the returned
OCR schema independently of dispatch.

| Case | Schema | Service |
| --- | --- | --- |
| Omit historical mode, or select any of the six readers with `zh-Hant` | Pass | Admit 7 |
| Unknown reader, boolean, 71 dpi, proposed `perfil_documental` or `salida_json` | Fail | Reject 5 |
| Historical mode with `es`, PaddleOCR, `por_filas`, `perfil_local` or `completar_texto` | Pass | Reject 5 |
| Explicit `chino_historico: null` | Fail | Admit 1 |

The flat schema omits cross-field constraints. Core validation requires TXT,
the default RapidOCR motor, and `auto` or a supported Chinese language for
historical mode. PDF page selection and forced OCR remain available.
The service forwards `None` to the core, where it has the same meaning as
omission. Clients should omit inactive options. Decide whether to enforce
non-null strings at the MCP boundary before changing this observed behavior.

## CPU inventory

The isolated checkout fell back to the server interpreter and lacked the
worker distributions and local weights. Selecting the existing CPU environments
and model cache produced the same schema and admission results.

| Component | Local evidence with explicit worker settings |
| --- | --- |
| PP worker | Python 3.11.18, RapidOCR 3.9.2, onnxruntime-gpu 1.29.0 installed. All six pinned ONNX hashes matched. |
| `v6` | Small v6 detector and recognizer with shared classifier. |
| `v6-server` | Same v6 detector, v5 server recognizer and shared classifier. |
| `v5-mobile` | Mobile v5 detector and recognizer with shared classifier. |
| `glm`, `tonggu` | Python 3.12.10, Transformers 5.3.0, Torch 2.9.1+cpu, Pillow 13.0.0. Each had nonempty config, processor config, tokenizer and single safetensors file. VLM integrity unverified. |
| `consenso` | Core uses `v6`, `v6-server` and `glm`, keeping the first transcript. The two PP readers share a detector. |

These checks establish file availability. Runtime providers, loadability,
PDF rasterization, transcription accuracy, latency and memory remain unmeasured.
The server advertises the same choices even when workers are unavailable.

## Proposed additive contract

1. Keep existing calls, watcher settings, TXT defaults and the historical
   reader enum. Add optional `perfil_documental` (`--perfil-documental`)
   with `chino_moderno`, `chino_historico`, `chino_registros`,
   `chino_manuscrito`, `chino_mixto` and `chino_auto`. Without a profile,
   retain legacy behavior. Historical and register profiles can specify a
   reader or default to `v6`. Reject explicit historical readers with other
   profiles until a compatible policy exists. Preserve horizontal order on
   uncertain automatic decisions. Validate centrally before starting a job.
2. Add optional `salida_json` (`--salida-json`) as a distinct local destination
   alongside TXT. Preserve CLI `--json` for metadata. The sidecar alone holds
   versioned evidence, source and model fingerprints, original indexed boxes,
   nullable scores, literal readings, order permutations and separate review
   fields. Mark missing geometry explicitly.
3. Confine and reserve both destinations before work. Stage privately, verify
   UTF-8, schema, page coverage, permutation integrity and exact TXT reconstruction.
   Publish without replacement. On partial failure, clean up only outputs
   owned by this job and report failure without claiming a verified pair.
4. Preserve asynchronous `ocr` and `job`. Return verified `ruta_salida` and,
   only when requested and verified, `ruta_json`, plus bounded counts,
   profile, verdict and controlled warnings. Keep text, boxes, alternatives,
   images, raw errors and model locations local. Test duplicate destinations,
   cancellation, failed verification and a failed second publish before rollout.
