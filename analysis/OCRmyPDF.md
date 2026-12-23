# OCRmyPDF — `ocrmypdf/OCRmyPDF`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/OCRmyPDF.md)

34.5k stars · **MPL-2.0** · Python · 41.1k lines

> ⚠️ **Verdict revoked 21/08/2026 after running it.** What follows is the original code analysis; its conclusion on the preprocessed **was disproved when measured**. See the notice at the end and `bench/ocrmypdf.md`.

**Veredicto (original, code reading): use as a quality reference and as a compatibility route, not as the main OCR engine.**

The de facto standard to add text layer to scanned PDFs. Delegates in **Tesseract**, that is, **Pure CPU**: 0 files with CUDA in 41k lines.

Its true value is not the OCR but all around it: automatic rotation, inclination correction, noise removal, optimisation of the resulting PDF and preservation of the original. That plumbing work is exactly what the case demands `corpus/pdf/patologico_escaneado.pdf`, bowed 1,7 grades, with gaussian noise and without text layer.

**MPL-2.0** it's copyleft *by file*: can be combined with proprietary code whenever modified MPL files are published. Much more permissive than AGPL.

**Paper on FileX (original)):** default route for PDF scanned to PDF searchable, as compatible and tested, with Surya on GPU as high quality and speed route. Its preprocessed image is the reference to imitate.

---

## Revocation — MEASURED (21/08/2026)

**«Your preprocessed image is the reference to imitate» is false.** It was implemented in WSL2 (ocrmypdf 16.13, tesseract 5.5, unpaper 7.0; closure of units 502 MB) and **your preprocessing does nothing**. Checked pixel to pixel with `magick compare`: `--deskew`, `--clean-final` and `--rotate-pages` produces an output image **bit identical** not to use them, in the three degraded variants.

| Flag | What does it really do |
|---|---|
| `--remove-background` | `NotImplementedError: temporarily not implemented` (rc=15), in the 4 variants |
| `--deskew` | Delegates to `tesseract --psm 2`, which returns `Deskew angle: 0.0000` **even on a spinned synthetic page 5° exact**. It's always inert |
| `--clean-final` | Invoca unpaper with `--no-grayfilter --no-blackfilter --no-deskew`; activate them by hand **destroys** text (d2: 30,4 % → 100 % CER) |

AND **degraded**: through its cycle rasterize→JPEG→PDF/A takes to RapidOCR in difficulty 2 of **1,3 % to 44,3 % of CER**. Cost: `--rotate-pages` 4.645 ms and the full package 5.914 ms **without changing a single pixel**, compared with 1.480 ms of base case.

**Current Paper in FileX: None.** It doesn't go in like a motor (100 % CER in difficulty 3, empty sidecar) or preprocessor. It would only make sense as a PDF/A packager for use, and there it does not touch any competitive opening.

**What did come out of trying** is the finding that reopen the gap 5, and it doesn't have to do with OCRmyPDF: the harness of the phase 2 **I was rasterization 200 dpi a PDF whose image is embedded 100 dpi**. A native dpi, PaddleOCR solves the difficulty 3 with **2,5 % of CER**. The conclusion of architecture is not "to add a preprocessed stage" but rather **read the ppps of the embedded image and not oversample** — a decision, not a stage, and cheaper than what was done.

**Note on Tesseract:** OCRmyPDF needs the real binary and **he can't take advantage of it** the Tesseract embedded in Ghostscript 10.07. See `PLAN-ORQUESTADOR.md` §2.
