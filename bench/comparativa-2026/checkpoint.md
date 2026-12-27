# FileX 0.3.0rc1 local checkpoint

The implementation and comparison reports are in commit
`780254d45a9e0e26431f0dd4776581b227c873b2` on
`edicius2002/organize-sequential-work`. Its parent is `9173d67`.
The pre-existing local wheel `filex-0.3.0rc1-py3-none-any.whl` has SHA-256
`10eb490a0fef2fa06cbf25baae6f06f618327ee11978e03463a202001d5ea18b`.
All 43 packaged Python and JSON files matched the candidate after line-ending
normalization. The wheel is a local build artifact.

## Measured in the isolated checkout

The Windows run used Python 3.11.18, the [candidate engines](candidato.md)
and a fresh cache. Git LFS fixtures were materialized from the local corpus
and checked against their pointer hashes. D1 and G1 came from the original
comparison inputs. All 44 tests in the following command passed.

```powershell
python -B -X utf8 -m unittest pruebas.test_presentaciones_r6.ExportarPaginas pruebas.test_verificacion_cobertura pruebas.test_pdf_comprimido
python -B -X utf8 bench/comparativa-2026/referencia.py check V1 A1 I2 D1 G1
```

Run the second command with a new output folder and the inputs described
in the [manifest](MANIFIESTO.md). The explicit case list excludes OCR.
The four negative controls used existing comparison outputs. Each file
matched its recorded SHA-256 in [the original replay](replay.json).
For each example, the same source and target format were passed to
`contrato.verificar` with the fresh output and the control in turn.

| Case | Fresh result | Control and observed rule |
| --- | --- | --- |
| V1 | MP4 passed. ffprobe counted two audio tracks. | convertr default MP4 lost one track. V3 detected the loss. |
| A1 | FLAC passed. ffprobe reported one channel. | VERT A1-trivial.flac changed the channel count. A2 detected the change. |
| I2 | AVIF passed partially. | ConvertX I2im-0503300-tipico.avif contained PNG bytes. G3 flagged the signature. |
| D1 | DOCX to PDF passed. | convertr default PDF collapsed the explicit break. P1 flagged pagination. |
| G1 and G3 | PPTX to JPEG completed. | The tests simulate unavailable Ghostscript routes and check the single-image warning and export refusal. |

The Ghostscript test used simulated availability. No system engine was
uninstalled. External products were not rerun.

## Previously measured direct entries

The [234 direct entries](directas_rc1.csv) summarize the candidate's
existing six-engine certification. The saved input report had SHA-256
`055bbecff87bbc7e88c8dcee5766b4ec6e49915571f64b70a57d524cc7209cbf`.
Each engine recorded verifier fingerprint `f7fcafdbbdf9485e`.
The [sample generator](../../filex/certificacion.py) selects the fixture
by source format and engine. Coverage values are 1 for checked, 0 for
unchecked and empty where no check ran. The original report contained
226 full passes, three partial DOCX to PDF results and five skips.
This checkpoint repeated the targeted controls only. A complete new
certification is scheduled for [stage 6](../../PENDIENTE.md).
