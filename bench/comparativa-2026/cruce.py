"""Inspect cross-project outputs with the same decoders. Use paths from each run."""

import subprocess as sp
from zipfile import ZipFile

import pymupdf as pdf
from evaluar import clean, image, jobs, root, scores

base = root.parent
alpha = image(jobs["I1"][0])[3::4]
for p in [*base.glob("B/ca-out/I1*.webp"), *base.glob("A/out/convertr/I1/1/*.webp")]:
    print(p, image(p)[3::4] == alpha)
for p in [
    *base.glob("A/out/convertr/V1/normal/default.mp4"),
    *base.glob("B/ca-out/*.mp4"),
    root / "base/V1.mp4",
]:
    print(
        p,
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name",
                "-of",
                "csv=p=0",
                str(p),
            ]
        )
        .decode()
        .split(),
    )
for p in [
    root / "base/D1.pdf",
    *base.glob("A/out/convertr/D1/normal/*.pdf"),
    *base.glob("B/*-out/D1*.pdf"),
    *base.glob("C/gotenberg/D1/1/*.pdf"),
]:
    with pdf.open(p) as doc:
        print(
            p,
            [(clean(page.get_text())[:85], len(page.get_image_info())) for page in doc],
        )
for p in [
    root / "base/O2.pdf",
    root / "base/O3forced.pdf",
    *base.glob("C/ocrmypdf/O?/ppp300-*/salida.pdf"),
    *base.glob("C/ocrmypdf/O?/skip[123]/salida.pdf"),
    *base.glob("C/stirling/O?/skip[123]/salida.pdf"),
]:
    with pdf.open(p) as doc, pdf.open(jobs["O2"][0]) as scan:
        print(
            p,
            scores(doc[-1].get_text()),
            doc[-1].get_pixmap(dpi=144).samples == scan[0].get_pixmap(dpi=144).samples,
            doc[0].get_pixmap().pixel(50, 50),
        )

for p in base.glob("C/gotenberg/G1/todos*/salida.bin"):
    with ZipFile(p) as z:
        print(
            p,
            [n for n in z.namelist() if n.lower().endswith((".jpg", ".jpeg", ".pdf"))],
        )
for p in base.glob("C/docling/O1/es*/salida.txt"):
    print(p, scores(p.read_text("utf8")))
for p in base.glob("B/cx-out/I2*.avif"):
    print(p, p.read_bytes()[:8].hex())
