import json
import subprocess as sp
from difflib import SequenceMatcher

from evaluar import decode, image, jobs, root


def packets(p, i):
    out = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            f"a:{i}",
            "-show_packets",
            "-show_data_hash",
            "sha256",
            "-show_entries",
            "packet=data_hash",
            "-of",
            "json",
            str(p),
        ]
    )
    return [v["data_hash"] for v in json.loads(out)["packets"]]


src = jobs["V1"][0]
p = root / "base/V1.mp4"
for i in range(2):
    a, b = packets(src, i), packets(p, i)
    x, y = [decode(f, "-map", f"0:a:{i}", "-f", "s16le") for f in [src, p]]
    print(
        "V1",
        i,
        len(a),
        len(b),
        SequenceMatcher(None, a, b, autojunk=False).find_longest_match(),
        len(x),
        len(y),
        x.find(y[:16384]),
        y.find(x[:16384]),
    )
    print("edits", SequenceMatcher(None, a, b, autojunk=False).get_opcodes()[:5])
for case, ext in [("I3", "png"), ("I2", "avif")]:
    paths = [jobs[case][0], root / f"base/{case}.{ext}"]
    ms = [sp.check_output(["magick", str(x), "-depth", "8", "rgb:-"]) for x in paths]
    print(case, "IM rgb", len(ms[0]) // 3, len(ms[1]) // 3, ms[0] == ms[1])
    ab = [image(x) for x in paths]
    delta = [abs(a - b) for a, b in zip(*ab)]
    print("FFmpeg diff max,mean", max(delta), round(sum(delta) / len(delta), 3))
    for x in paths:
        print(
            sp.check_output(
                ["magick", "identify", "-format", "%m %wx%h %[orientation]", str(x)]
            ).decode()
        )
for p in [root / "base/G1.jpg", root / "interfaces/G3.jpg"]:
    print(
        p,
        sp.check_output(
            ["magick", str(p), "-format", "%[fx:mean.r] %[fx:mean.b]", "info:"]
        ).decode(),
    )
    print(
        sp.check_output(
            ["tesseract", str(p), "stdout", "-l", "eng", "--psm", "6"],
            stderr=sp.DEVNULL,
        )[:90]
    )
