"""Retrospective verification. This cannot recover a write census for external jobs."""

import hashlib
import json
import subprocess as sp
from pathlib import Path

from referencia import jobs, root

from filex import contrato

base = root.parent
cases = {
    "A1": [
        root / "base/A1.flac",
        *base.glob("B/vert-out/A1*.flac"),
        *base.glob("A/out/web3/A1-0.flac"),
    ],
    "V1": [
        root / "base/V1.mp4",
        *base.glob("A/out/convertr/V1/normal/*.mp4"),
        *base.glob("B/ca-out/V1*.mp4"),
        *base.glob("B/cx-out/V1*.mp4"),
        *base.glob("B/trans-out/V1*.mp4"),
        *base.glob("B/snap-out/V1*.mp4"),
        *base.glob("A/out/web3/V1*.mp4"),
    ],
    "D1": [
        root / "base/D1.pdf",
        *base.glob("A/out/convertr/D1/normal/*.pdf"),
        *base.glob("B/*-out/D1*.pdf"),
        *base.glob("C/gotenberg/D1/1/*.pdf"),
    ],
    "I2": [
        root / "base/I2.avif",
        *base.glob("B/*-out/I2*.avif"),
        *base.glob("A/out/web3/I2*.avif"),
    ],
}
wrong = root / "mal.avif"
if not wrong.exists():
    wrong.write_bytes(Path(jobs["I2"][0]).read_bytes())
cases["I2"].append(wrong)
for case, outputs in cases.items():
    source, ext = jobs[case]
    for dest in outputs:
        verdict = contrato.verificar(str(dest), str(source), {"destino": ext}, None)
        row = {
            "case": case,
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
            "magic": dest.read_bytes()[:12].hex(),
            "path": dest.relative_to(base).as_posix(),
            "verdict": verdict["veredicto"],
            "issues": [
                (h["regla"], h["severidad"], h["mensaje"])
                for h in verdict["hallazgos"]
                if h["severidad"] != "informativo"
            ],
        }
        if case == "A1":
            row["channels"] = int(
                sp.check_output(
                    [
                        "ffprobe",
                        "-v",
                        "error",
                        "-select_streams",
                        "a:0",
                        "-show_entries",
                        "stream=channels",
                        "-of",
                        "csv=p=0",
                        str(dest),
                    ]
                )
            )
        if case == "V1":
            row["audio_tracks"] = len(
                json.loads(
                    sp.check_output(
                        [
                            "ffprobe",
                            "-v",
                            "error",
                            "-select_streams",
                            "a",
                            "-show_streams",
                            "-of",
                            "json",
                            str(dest),
                        ]
                    )
                )["streams"]
            )
        print(json.dumps(row, ensure_ascii=False))
