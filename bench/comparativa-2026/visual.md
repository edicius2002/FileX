# Optional visual audit

Run `python -m filex.visual reference.pdf output.pdf` with PyMuPDF installed
in a local review environment. The core conversion commands retain their
standard-library dependency set. Use trusted local documents. This separate
tool reads both files and sends JSON to standard output. It never modifies
the PDFs or changes the conversion verdict.

Both renders use RGB at 96 dpi. The exit codes are 0 for identical renders,
1 for a count, dimension or pixel change, 2 for a usage or read error and 3
for incomplete evidence. Eight or more pixels with an absolute difference
above 12 on any channel trigger a change. Other nonidentical pixels yield
partial evidence. The region is a half-open rectangle in pixels. The audit
stops at unequal page counts. More than 100 pages or 8 million pixels on
a page leaves coverage partial. This comparison does not validate text,
fonts, semantics, accessibility, or features outside the rendered region.

## Measured on two documents

With PyMuPDF 1.28.2, 35 visual and verification tests passed, including
DOCX fixtures with and without explicit breaks. Generate D1.pdf and G1.pdf
with FileX from the [two original fixtures](MANIFIESTO.md). Set PYTHONPATH
to the repository root, then run
`python bench/comparativa-2026/visual_controls.py D1.pdf G1.pdf`.

| Control | D1 | G1 |
|---|---|---|
| Saved again | Identical | Identical |
| Light tint on blank margin | Partial | Partial |
| Missing page | Count changed | Count changed |
| Image moved 10 points | 7,765 pixels | 9,637 pixels |
| Text partly covered | 144 pixels | 652 pixels |
| Color patch | 755 pixels | 756 pixels |

All eight planted changes were detected. Neither unchanged render nor the
two tinted controls raised a change alert. These synthetic examples do not
estimate false alarm rates on unrelated documents or different renderers.
