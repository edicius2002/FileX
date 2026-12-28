# AVIF transparency and DOCX pagination in rc4

On 27 December 2026 the local Windows checks used ImageMagick 7.1.2-38,
the original corpus and the [offline tests](../../pruebas/test_fidelidad_rc4.py).
The [verifier](../../filex/verificador.py) still runs these checks without
a subprocess. External decoding below is a separate measurement.

## PNG to AVIF

| Input | Alpha range before | Alpha range after | I2 result |
|---|---|---|---|
| tipico.png (I2) | 1–1 | 0.993912–0.999771 | AV1 plane unverified |
| alpha.png | 0–1 | 0–1 | AV1 plane unverified |
| alpha.png with alpha disabled on export | 0–1 | 1–1 | Detected loss |

The 16-bit PNG reader now considers the low byte even if every high byte
in the row is 255. A pixel with alpha 0xFF00 previously looked opaque.
The bounded AVIF check accepts static non-interlaced RGBA and gray-alpha
PNGs at 8 or 16 bits, plus supported indexed PNGs. Limits are 1 MiB of
input, 2,073,600 pixels and 4,096 pixels on either axis. WebP retains
its smaller budget. A declared auxiliary plane is insufficient to prove
preservation. The I2 input is opaque but the decoded output introduces
slight transparency. Both normal AVIF outputs remain partial. Matching
extrema alone do not establish per-pixel equality.

To reproduce, write results to fresh files, then run the extraction on
each source and destination. The verifier command checks the saved
files retrospectively, so write coverage is unavailable.

```powershell
magick corpus/imagen/tipico.png tipico.avif
magick corpus/imagen/alpha.png alpha.avif
magick corpus/imagen/alpha.png -alpha off dropped.avif
magick tipico.avif -alpha extract -format "%[fx:minima] %[fx:maxima]" info:
python -B -m filex.verificador --entrada corpus/imagen/alpha.png --salida dropped.avif --destino avif
```

## DOCX to PDF

An explicit start of type `nextPage`, `oddPage` or `evenPage` on the
following section now contributes to the page lower bound. The check
counts only boundaries between visible body text. Adjacent breaks
collapse and parity does not imply extra blank pages. A one-page PDF
for two such sections produces a P1 warning. Three sections containing
text passed with a verified three-page PDF tree.

Local python-docx examples with even and odd starts each yielded one
boundary. Continuous and default starts yielded zero. The default
new-page example omitted an explicit type, so its pagination remains
unverified. The three ordinary DOCX probes without explicit breaks
still require partial coverage. Rechecking the saved D1 PDF against
its source retained page coverage.

```sh
python -B -X utf8 -m unittest pruebas.test_fidelidad_rc4 pruebas.test_verificacion_cobertura pruebas.test_pdf_comprimido
```
