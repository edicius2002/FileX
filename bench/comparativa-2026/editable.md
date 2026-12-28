# Editable ODP presentations

The G1 task in the comparison already had a two-slide PPTX and an ODP
export. The missing reverse conversion ranked first because LibreOffice
can perform it and FileX can check slide counts, ordered text and package
structure. CSV to JSON ranked second because it needs an explicit policy
for duplicate headers and type conversion. PDF to editable slides ranked
lower because the current checks cannot certify reconstruction of layout.
This ranking uses the benchmark tasks. It does not estimate market demand.

## Measured

On Windows with the six [checkpoint engines](candidato.md), the new direct
ODP to PPTX step returned all six coverage flags, two slides in order and
the text UNO then DOS. Rendering the round trip to PDF gave identical RGB
pixels on both pages at 96 dpi against the original PPTX rendering. A copy
of the ODP truncated to 200 bytes was rejected with no output. The missing
engine test found no route. A package with a missing empty slide and
identical text now fails P1. These checks do not cover animations or
general layout fidelity. Try the following with fresh output paths.

```powershell
python -m filex --raiz . convertir G1.pptx original.pdf
python -m filex --raiz . convertir G1.pptx original.odp
python -m filex --raiz . convertir original.odp returned.pptx
python -m filex --raiz . convertir returned.pptx returned.pdf
python -m filex.visual original.pdf returned.pdf
python -m unittest pruebas.test_odp_pptx pruebas.test_renovar_sondeos
```

Direct certification measured 235 entries across six engines. There were
227 full passes, three partial results and five skips. Refreshing the 175
packaged probes produced verifier fingerprint `c44facb9f69844ff`.
The resulting plan contained 218 direct pairs and 261 multi-step pairs.
The additional ten reachable ODP targets were AZW3, DOCX, EPUB, HTML,
MD, MOBI, ODT, RTF, TeX and TXT. No old pair became unreachable.
Eight existing multi-step plans changed after the timings changed.
TeX to AVIF, BMP, GIF, ICO, PNG and WebP now go through PDF. TeX to ODT
passes through HTML and TeX to TXT passes through DOCX and EPUB.
These routes require a separate end-to-end audit. A timing refresh can
change the selected intermediate formats.
