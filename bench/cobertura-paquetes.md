# Verification of packaged images and documents

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/cobertura-paquetes.md)

**MEASURED on 22/12/2026** in Windows x64, Python 3.11.18, ImageMagick 7.1.2-38 and Docker 29.7.2 with `filex-c13@3def4d4b4071`.

```sh
python -X utf8 -m unittest pruebas.test_verificacion_cobertura
python -m filex certificar --repetir
```

Compared with 0.1.0, 20 image outputs and 24 documentary conversions passed from partial to complete 16 module tests include geometry controls, compression RLE8, ICO mask, GIF transparency, XML structure, file relationships and sign conservation and cell figures.

When comparing the document text, Unicode and spaces are normalized. This allows detecting loss of characters and order changes, but does not evaluate layout or separation between words. There were four differences when converting HTML to DOCX, EPUB and ODT and converting EPUB to DOCX. Pandoc had incorporated a title or date to the body. Only that prefix is accepted if it matches the metadata of origin, appears in the planned position and structure and the whole of the
body expected remains present.

**PENDING** · Five conversions from Calibre to MOBI or AZW3 partial verification. Variants of documents that do not allow to extract comparable text require independent verification.
