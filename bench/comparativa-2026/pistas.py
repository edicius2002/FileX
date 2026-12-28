"""Compare decoded V1 tracks independently, keeping the same sample indices."""

import sys
from array import array
from math import sqrt

from evaluar import decode, jobs, root


def pcm(path, i):
    return array(
        "h", decode(path, "-map", f"0:a:{i}", "-ac", "1", "-ar", "44100", "-f", "s16le")
    )


def similarity(a, b):
    n = min(len(a), len(b))
    x, y = a[:n], b[:n]
    return round(
        sum(u * v for u, v in zip(x, y))
        / sqrt(sum(u * u for u in x) * sum(v * v for v in y)),
        6,
    )


src = [pcm(jobs["V1"][0], i) for i in range(2)]
for path in [root / "base" / "V1.mp4", *sys.argv[1:]]:
    for i in range(2):
        track = pcm(path, i)
        print(path, i, len(track), [similarity(track, ref) for ref in src])
