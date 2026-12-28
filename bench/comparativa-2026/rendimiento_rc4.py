"""Measure the verified I1 batch in both execution orders."""

import csv
import sys
import tempfile
from pathlib import Path

from lotes_estres import run


def main():
    size = int(sys.argv[1])
    source = Path("corpus/imagen/alpha.png")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "platform",
            "round",
            "workers",
            "count",
            "matched",
            "failures",
            "elapsed_ms",
            "worker_ms",
            "ms_per_file",
            "peak_kib",
            "mid_kib",
            "last_kib",
        ]
    )
    for repeat, order in enumerate(((1, 2, 4), (4, 2, 1)), 1):
        for workers in order:
            with tempfile.TemporaryDirectory() as folder:
                measurements = run(size, source, Path(folder), workers)
            writer.writerow([sys.platform, repeat, workers, *measurements])
            sys.stdout.flush()


if __name__ == "__main__":
    main()
