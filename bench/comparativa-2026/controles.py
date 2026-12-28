"""Supplementary checks using the same reference as the main comparison."""

import json
from pathlib import Path

import pymupdf as pdf
from evaluar import digest, jobs, root, scores


def record(folder):
    rows = []
    for k in range(1, 4):
        path = folder / f"rapid{k}.txt"
        if path.exists():
            text = path.read_text("utf8")
            rows.append(
                dict(
                    case="O1",
                    engine="RapidOCR",
                    attempt=k,
                    sha256=digest(path.read_bytes()),
                    **scores(text),
                    mismatch="9-N" if "9-N" in text else None,
                )
            )
    return rows


def main():
    extra = {}
    extra["pdf_reviews"] = {}
    for pattern in (
        "ocrmypdf/O?/ppp300-*",
        "ocrmypdf/O?/skip[123]",
        "stirling/O?/skip[123]",
    ):
        for f in sorted((root.parent / "C").glob(pattern + "/salida.pdf")):
            with pdf.open(f) as doc:
                extra["pdf_reviews"][f.relative_to(root.parent).as_posix()] = scores(
                    doc[-1].get_text()
                )
    extra["G3_page2"] = [
        json.loads((root / "alternativas" / f"G3segunda{i}.json").read_bytes())[
            "motivo"
        ]
        for i in (1, 2, 3)
    ]
    extra["rapidocr"] = record(root / "alternativas")
    for pos in (0, 4):
        path = root / "lotes" / str(pos)
        data = json.loads((path / "result.json").read_bytes())
        extra[f"batch_position_{pos + 1}"] = {
            "succeeded": data["convertidos"],
            "failed": data["fallidos"],
            "mentions_failed_input": "10.png" in json.dumps(data),
            "outputs": sorted(f.name for f in path.glob("*.webp")),
        }
    p = root / "alternativas/G1segunda.jpg"
    extra["second_slide"] = {
        "sha256": digest(p.read_bytes()),
        "bytes": p.stat().st_size,
    }
    extra["inputs"] = {
        str(path).replace("\\", "/"): {
            "bytes": path.stat().st_size,
            "sha256": digest(path.read_bytes()),
        }
        for path in sorted(
            set(
                [Path(job[0]) for job in jobs.values()]
                + list((root.parent / "inputs/B1").glob("*.png"))
                + [Path("corpus/pdf/REFERENCIA-d5.txt")]
            )
        )
    }
    Path(__file__).with_name("controles.json").write_text(
        json.dumps(extra, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
