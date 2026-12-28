"""Read-only checks of the common fixtures and FileX outputs. Run after interfaces.py."""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from unicodedata import normalize

import pymupdf as pdf
from referencia import jobs, root


def digest(b):
    return hashlib.sha256(b).hexdigest()


def decode(path, *args):
    return subprocess.check_output(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), *args, "-"]
    )


def tracks(path):
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=index,codec_name,codec_type,sample_rate,channels:stream_tags=language:format=duration",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    for item in info["streams"]:
        if item["codec_type"] == "audio":
            item["pcm"] = digest(
                decode(path, "-map", "0:" + str(item["index"]), "-f", "s16le")
            )
    return info


def image(path):
    return decode(path, "-pix_fmt", "rgba", "-f", "rawvideo")


def clean(t):
    return " ".join(normalize("NFC", t).split())


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        old = row
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(old[j] + 1, row[-1] + 1, old[j - 1] + (x != y)))
    return row[-1]


def scores(t):
    text = clean(t)
    expected = clean(
        Path("corpus/pdf/REFERENCIA-d5.txt").read_text("utf8").strip().splitlines()[-1]
    )
    delta = distance(expected, text)
    return {
        "edits": delta,
        "n": len(expected),
        "cer": round(delta / len(expected), 5),
        "numbers": re.findall(r"\d+", text),
        "codes": [c in text for c in ("7-B", "9-Ñ", "12-K")],
    }


def office(path):
    with pdf.open(path) as doc:
        return [
            {
                "text": clean(page.get_text()),
                "images": len(page.get_image_info()),
                "pixels": digest(page.get_pixmap(dpi=144).samples),
            }
            for page in doc
        ]


def controls(avif):
    assert b"avif" in avif.read_bytes()[4:40] and image(avif)
    assert b"avif" not in Path(jobs["I2"][0]).read_bytes()[4:40]
    video = Path(jobs["V1"][0])
    one = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(video),
            "-map",
            "0:v:0",
            "-map",
            "0:a:0",
            "-c",
            "copy",
            "-f",
            "matroska",
            "-",
        ]
    )
    meta = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "a",
                "-show_streams",
                "-of",
                "json",
                "-",
            ],
            input=one,
        )
    )
    assert len(meta["streams"]) == 1
    assert len([s for s in tracks(video)["streams"] if s["codec_type"] == "audio"]) == 2
    text = (
        Path("corpus/pdf/REFERENCIA-d5.txt").read_text("utf8").strip().splitlines()[-1]
    )
    assert (
        scores(text)["edits"] == 0
        and scores(text.replace("1893", "1894"))["edits"] == 1
    )


def rtf_positions(path):
    # G2 uses a hex fallback in LibreOffice and a literal '?' in Pandoc.
    text = re.sub(
        r"\\u(-?\d+) ?(?:\\'[0-9a-fA-F]{2}|\?)",
        lambda m: chr(int(m[1]) % 65536),
        path.read_bytes().decode("latin1"),
    )
    words = ["Árbol UNO", "9-Ñ", "Pie rojo", "Río DOS", "4.827,31"]
    return [text.find(w) for w in words]


def audit(folder):
    results = {}
    alpha = image(jobs["I1"][0])[3::4]
    assert len(alpha) == 40000
    for case, (src, ext) in jobs.items():
        p = folder / (case + "." + ext)
        if not (folder / (case + ".json")).exists():
            continue
        status = json.loads((folder / (case + ".json")).read_bytes())
        r = results[case] = {
            "source": digest(Path(src).read_bytes()),
            "verdict": status.get("veredicto"),
            "steps": [s["motor"] for s in status.get("saltos", [])],
            "warning": status.get("aviso", ""),
            "issues": [
                h["mensaje"]
                for s in status.get("saltos", [])
                for h in s.get("hallazgos", [])
                if h["severidad"] == "aviso"
            ],
        }
        if not p.exists():
            r["reason"] = status.get("motivo")
            continue
        r.update(sha256=digest(p.read_bytes()), size=p.stat().st_size)
        if case == "I1":
            r["alpha_equal"] = image(p)[3::4] == alpha
        if case == "I2":
            controls(p)
            r["avif"] = b"avif" in p.read_bytes()[4:40]
            r["same_pixel_count"] = len(image(src)) == len(image(p))
        if case == "I3":
            a, b = image(src), image(p)
            r["same_pixel_count"] = len(a) == len(b)
            r["rgb_diff_pixels"] = sum(
                a[i : i + 3] != b[i : i + 3] for i in range(0, len(a), 4)
            )
        if case in ("A1", "V1"):
            r.update(before=tracks(src), after=tracks(p))
        if case == "D1":
            r["pages"] = office(p)
        if case == "G1":
            r["pixels"] = len(image(p)) // 4
        if case == "G2":
            r["positions"] = rtf_positions(p)
            r["image"] = b"\\pngblip" in p.read_bytes()
        if case.startswith("O"):
            if ext == "txt":
                pages = p.read_text("utf8").split("\f")
            else:
                with pdf.open(p) as doc:
                    pages = [page.get_text() for page in doc]
                    r["search_9_ene"] = [len(page.search_for("9-Ñ")) for page in doc]
                    r["search_1893"] = [len(page.search_for("1893")) for page in doc]
                    r["render_sha256"] = [
                        digest(page.get_pixmap(dpi=144).samples) for page in doc
                    ]
                    if case.startswith("O3"):
                        r["band"] = doc[0].get_pixmap().pixel(50, 50)
            r["ocr"] = scores(pages[-1])
            if case.startswith("O3"):
                r["first_page"] = clean(pages[0])
    return results


def interfaces(folder):
    output = {}
    for kind in ("http", "mcp"):
        for case in ("I1", "D1", "B1"):
            key = kind + "-" + case
            data = json.loads((folder / (key + ".json")).read_bytes())
            row = output[key] = {
                k: data[k]
                for k in ("estado", "veredicto", "convertidos", "fallidos")
                if k in data
            }
            if case == "B1":
                paths = sorted((folder / key).glob("*.webp"))
                row.update(
                    names=[p.name for p in paths],
                    identical=all(
                        p.read_bytes() == (root / "base" / "I1.webp").read_bytes()
                        for p in paths
                    ),
                )
            if case == "D1":
                row["pages"] = office(folder / (key + ".pdf"))
            if case == "I1":
                row["identical"] = (folder / (key + ".webp")).read_bytes() == (
                    root / "base" / "I1.webp"
                ).read_bytes()
    output["G3"] = json.loads((folder / "sin-gs-G3.json").read_bytes())["camino"]
    return output


if __name__ == "__main__":
    for name in sys.argv[1:]:
        report = (
            interfaces(root / name)
            if name.startswith("interfaces")
            else audit(root / name)
        )
        (root / (name + "-audit.json")).write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
        )
        print(name, json.dumps(report, ensure_ascii=False))
