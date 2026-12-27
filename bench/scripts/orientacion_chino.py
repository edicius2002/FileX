"""Offline regional direction and reversible heading hypotheses for fixed OCR."""

import argparse
import hashlib
import json
from pathlib import Path

from filex import evidencia_chino as evidence
from filex.orientacion_chino import project, render, select_region
from filex.rejilla_chino import inspect_grid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, nargs="?", help="One local pilot JSON")
    parser.add_argument("--image", type=Path, help="PNG for the grid check (OpenCV)")
    parser.add_argument("--turn", type=int, choices=(-90, 0, 90, 180), default=0)
    args = parser.parse_args()
    if not args.cache and not args.image:
        parser.error("Supply a cache or image")
    if args.cache:
        raw = args.cache.read_bytes()
        page = evidence.adapt(
            json.loads(raw),
            document_id="local",
            page=1,
            run_id="replay",
            image=args.image,
            cache_sha256=hashlib.sha256(raw).hexdigest(),
        )
    else:
        page = evidence.adapt({"boxes": []}, document_id="local", page=1, run_id="grid")
    grid = None
    if args.image:
        import cv2
        import numpy as np

        gray = cv2.imdecode(
            np.frombuffer(args.image.read_bytes(), np.uint8), cv2.IMREAD_GRAYSCALE
        )
        if gray is None:
            parser.error("Could not decode the image")
        grid = inspect_grid(gray)
    print(json.dumps(select_region(page, grid=grid, turn=args.turn)))


if __name__ == "__main__":
    main()
