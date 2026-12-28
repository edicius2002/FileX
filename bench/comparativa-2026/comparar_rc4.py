"""Read the retained rc4 comparison fixtures. Write a portable outcome ledger."""

import csv
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pymupdf

HERE = Path(__file__).resolve().parent
LAB = Path(".venv-rc4")
FX = Path(".venv-compara/R/rc4")
RPC = FX.parent / "interfaces-rc4"
TOOLS = {
    "FileX": FX,
    "convertr": LAB / "cv2/convertr",
    "convert": LAB / "p2",
    "frogConvert": LAB / "frog/frog",
    "Omniconvert": LAB / "om",
    "convertagent": LAB / "ca3",
    "ConvertX": LAB / "cx2",
    "VERT": LAB / "vert",
    "gotenberg": LAB / "got",
    "SnapOtter": LAB / "snap",
    "transmute": LAB / "trans",
    "morphos": LAB / "morphos",
    "Stirling-PDF": LAB / "stir",
}
EXT = {
    "I1": "webp",
    "I2": "avif",
    "I3": "png",
    "A1": "flac",
    "V1": "mp4",
    "D1": "pdf",
    "G1": "jpg",
    "G2": "rtf",
}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read(p):
    return json.loads(p.read_bytes())


def command(*cmd, data=None):
    return subprocess.check_output(cmd, input=data, timeout=40)


def image(data):
    return (
        command(
            os.environ.get("FILEX_MAGICK", "magick"),
            "-",
            "-format",
            "%m %wx%h",
            "info:",
            data=data,
        )
        .decode()
        .strip()
    )


def pdf(data):
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        return len(doc), " ".join(p.get_text() for p in doc).split()


def main_case(name, case, path):
    if name == "convertr":
        path = path / case / "normal"
    if name == "VERT" or (name == "gotenberg" and case == "G1"):
        with ZipFile(next(path.glob(case + "*.zip"))) as z:
            items = [z.read(f) for f in z.namelist() if not f.endswith(".pdf")]
        if case in ("B1", "G1"):
            return items
        require(len(items) == 1, (name, case))
        return items[0]
    if case == "B1":
        return [f.read_bytes() for f in sorted(path.glob("B1*.webp"))]
    pat = {"convertr": "default", "ConvertX": "I2im-" if case == "I2" else case}.get(
        name, case
    )
    files = sorted(path.glob(pat + "*." + EXT[case]))
    require(files, (name, case))
    return files[0].read_bytes()


def check(name, case):
    if name == "Polyglot":
        return (
            "blocked",
            "Compose rejected the local configuration before startup",
            None,
        )
    path = TOOLS[name]
    if name == "frogConvert":
        if case not in ("G3", "X1"):
            require(read(path / (case + "0.json")).get("isError"), case)
        return "blocked", "No working route in MCP or full REST package", None
    if name == "Omniconvert" or (name == "convertr" and case in ("G1", "G2", "G3")):
        if case != "G3":
            f = (
                path / (case + ".txt")
                if name == "Omniconvert"
                else path / case / "normal/default.txt"
            )
            require("1" == f.read_text(encoding="utf8").splitlines()[1], f)
        return (
            "unsupported",
            "No initial route" if case == "G3" else "No route for the requested pair",
            None,
        )
    if case == "X1":
        if name == "convertagent":
            require(
                "3321 /mcp 404" in (path / "run.log").read_text(errors="replace"), name
            )
            return "inconclusive", "HTTP 404 for standard MCP initialization", None
        if name == "convertr":
            for ext, k in [("webp", "I1"), ("pdf", "D1")]:
                folder = path / k / "normal"
                values = [
                    (folder / (p + "." + ext)).read_bytes() for p in ("default", "http")
                ]
                if k == "D1":
                    values = list(map(pdf, values))
                require(values[0] == values[1], k)
            return (
                "valid",
                "Matched I1 bytes and D1 pages and text across CLI and HTTP",
                None,
            )
        for surface in ("mcp", "http"):
            for target in ("I1", "D1"):
                require(read(RPC / (surface + "-" + target + ".json"))["ok"], surface)
        return "valid", "CLI, HTTP and MCP completed I1 and D1", None
    if case == "G3":
        if name == "FileX":
            require(read(RPC / "sin-gs-G3.json")["veredicto"] == "aviso", case)
            return "valid", "Fallback with single-slide warning", None
        data = [p.read_bytes() for p in sorted(path.glob("G3-*.jpg"))]
        require(len(data) == 2, case)
        return "valid", " / ".join(map(image, data)), b"".join(data)
    if name == "FileX" and case == "B1":
        for s in ("http", "mcp"):
            row = read(RPC / (s + "-B1.json"))
            require(row["convertidos"] == 9 and row["fallos"][0]["indice"] == 10, s)
        return "valid", "9 converted and failure 10 identified on HTTP and MCP", None
    data = main_case(name, case, path)
    if isinstance(data, list):
        formats = [image(d) for d in data]
        require(len(data) == (9 if case == "B1" else 2), (case, formats))
        require(
            all(f.startswith("WEBP" if case == "B1" else "JPEG") for f in formats),
            formats,
        )
        return "valid", f"{len(formats)} decoded images", b"".join(data)
    if case in ("V1", "A1"):
        # MP4 metadata can follow the payload. Give ffprobe a seekable file.
        with TemporaryDirectory() as folder:
            source = Path(folder) / (case + "." + EXT[case])
            source.write_bytes(data)
            streams = json.loads(
                command(
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=codec_type,channels",
                    "-of",
                    "json",
                    str(source),
                )
            )["streams"]
        audio = [s["channels"] for s in streams if s["codec_type"] == "audio"]
        require(audio, case)
        return "valid", f"Audio tracks {len(audio)}, channels {audio}", data
    if case == "D1":
        pages, words = pdf(data)
        require(words, name)
        return "valid", f"Pages {pages}, text extracted", data
    if case == "G2":
        header = data.lstrip().startswith(b"{\\rtf")
        return (
            ("valid" if header else "invalid"),
            ("RTF header present" if header else "No standalone RTF header"),
            data,
        )
    decoded = image(data)
    fmt = {"I1": "WEBP", "I2": "AVIF", "I3": "PNG", "G1": "JPEG"}[case]
    ok = decoded.startswith(fmt) or (
        fmt == "AVIF" and decoded.startswith("HEIC") and b"avif" in data[:40]
    )
    return ("valid" if ok else "invalid"), decoded, data


def main():
    rows = []
    with (HERE / "resultados.csv").open(encoding="utf8") as fh:
        for row in csv.DictReader(fh):
            name = row["proyecto"].split("/")[-1]
            case = row["caso"]
            if case.startswith("O"):
                continue
            state, detail, data = check(name, case)
            rows.append(
                (
                    row["proyecto"],
                    case,
                    state,
                    detail,
                    hashlib.sha256(data).hexdigest() if data else "",
                )
            )
    require(len(rows) == len({r[:2] for r in rows}) == 72, len(rows))
    with Path(sys.argv[1]).open("x", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("project", "case", "status", "observation", "sha256"))
        writer.writerows(rows)


if __name__ == "__main__":
    main()
