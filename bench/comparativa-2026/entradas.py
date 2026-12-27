"""From the workspace root, using python-docx and PyMuPDF. Creates isolated test inputs."""

import hashlib
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import docx
import pymupdf as pdf

base = Path(".venv-compara/inputs")
(base / "B1").mkdir(exist_ok=True, parents=True)
img = Path("corpus/imagen/alpha.png")
data = img.read_bytes()
assert data.startswith(b"\x89PNG")
for i in range(1, 11):
    (base / "B1" / f"{i:02}.png").write_bytes(data if i < 10 else data[:16])

d = docx.Document()
d.add_heading("UNO 9-Ñ", 0)
t = d.add_table(rows=2, cols=2, style="Table Grid")
for cell, text in zip(t._cells, ["Código", "Importe", "7-B", "4.827,31"]):
    cell.text = text
d.add_page_break()
d.add_heading("DOS 12-K", 1)
d.add_picture(str(img), width=docx.shared.Inches(2))
d.save(base / "D1.docx")
doc = pdf.open()
page = doc.new_page()
for i, color in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    page.draw_rect((30, 40 + i * 25, 560, 62 + i * 25), color=color, fill=color)
for j in range(2):
    for i in range(3):
        page.insert_text(
            (50 + j * 270, 160 + i * 50),
            f"Columna {j + 1} fila {i + 1} 9-Ñ",
            fontsize=14,
        )
with pdf.open("corpus/pdf/escaneado_d5.pdf") as scan:
    doc.insert_pdf(scan, from_page=0, to_page=0)
doc.save(base / "O3.pdf", no_new_id=True)
assert len(doc) == 2 and doc[0].get_text().count("9-Ñ") == 6

for name, color in [("rojo", (1, 0, 0)), ("azul", (0, 0, 1))]:
    pix = pdf.Pixmap(pdf.csRGB, pdf.IRect(0, 0, 140, 60), False)
    pix.set_rect(pix.irect, [v * 255 for v in color])
    pix.save(base / f"{name}.png")
for ext, md in [
    ("pptx", "# UNO\n\n![](rojo.png)\n\n# DOS\n\n![](azul.png)"),
    (
        "epub",
        "# Árbol UNO\n\nCódigo 9-Ñ\n\n![Pie rojo](rojo.png)\n\n# Río DOS\n\nImporte 4.827,31",
    ),
]:
    path = base / ("G1.pptx" if ext == "pptx" else "G2.epub")
    raw = subprocess.check_output(
        [
            "docker",
            "run",
            "--rm",
            "-i",
            "--network",
            "none",
            "--read-only",
            "--tmpfs",
            "/tmp",
            "-v",
            f"{base.resolve()}:/work:ro",
            "-w",
            "/work",
            "-e",
            "SOURCE_DATE_EPOCH=1700000000",
            "--entrypoint",
            "pandoc",
            "filex-c13:latest",
            "-f",
            "markdown",
            "-t",
            ext,
            "--slide-level=1",
            "--metadata",
            "title=",
            "--metadata",
            "identifier=urn:isbn:9780000000002",
            "-o",
            "-",
        ],
        input=md.encode(),
    )
    path.write_bytes(raw)
for path in [base / "D1.docx", base / "G1.pptx", base / "G2.epub"]:
    with ZipFile(path) as z:
        assert not z.testzip()
        files = [(i.filename, z.read(i)) for i in z.infolist()]
    if path.suffix == ".pptx":
        slides = [
            f
            for f, b in files
            if f.startswith("ppt/slides/slide") and f.endswith(".xml")
        ]
        assert len(slides) == 2, slides
    with ZipFile(path, "w") as z:
        for f, b in files:
            z.writestr(
                ZipInfo(f), b, compress_type=0 if f == "mimetype" else ZIP_DEFLATED
            )
for path in sorted(base.rglob("*")):
    if path.is_file():
        print(path, hashlib.sha256(path.read_bytes()).hexdigest())
