# Disposition of the 36 multi-step warnings

[One row per route](warnings.csv) preserves the original route, findings and
observed property result from [the checkpoint](rutas_rc1.csv). Counts refer
to routes rather than the number of findings. Multiple ICO entries in one
file may each have a size warning.

| Cases | Constraint of the tested conversion | Action |
|---|---|---|
| 11 P1 | The automatic PDF raster step selects one page, including when the image container supports sequences. | Convert the book to PDF, then use `exportar-paginas` for all pages or `--pagina N` for one. |
| 5 I-SEQ | One JPEG cannot retain the sequence or audio. | Preserve the video or select a frame with `--fotograma N`. |
| 20 I1 | The ICO writer caps each side at 256 and maintains proportions. A matching sample still loses resolution. | Preserve the source and keep a full-size PNG for single images. |

The conversion now includes the alternative in the relevant step findings.
No warning was suppressed. The 36 rows describe the measured route set,
not a claim that every later plan uses the same engines.

## Measured controls

55 tests passed with the Windows engines. The G1 two-slide presentation
exported as JPEG warned on P1. The two-track MKV converted through GIF to a
single JPEG warned on I-SEQ. The 1920 by 1080 JPEG yielded a 256 by 144 icon
with I1. The 16-bit PNG at the same size was rejected on I4 for unrequested
precision loss. Requesting 8 bits explicitly retained the I1 warning.
An 8-bit request changes the contract and must be a user choice.

Run `python -m unittest pruebas.test_avisos_salida pruebas.test_ico_r3 pruebas.test_secuencias_r11 pruebas.test_verificacion_cobertura pruebas.test_pdf_comprimido`.
Use `convertir` with the [G1 input](MANIFIESTO.md), `corpus/video/patologico_2pistas.mkv`
and both `corpus/imagen/tipico` fixtures to repeat the integration checks.
