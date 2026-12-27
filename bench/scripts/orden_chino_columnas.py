"""Offline comparison with the historical vertical reader."""

import argparse
import json
from itertools import combinations
from pathlib import Path

from filex.ocr_chino_pp import vertical
from filex.orden_chino_columnas import _bounds, _layout, _permutation, orden_columnas


def orden_actual(textos, cajas):
    """Replay vertical() on nonempty polygons using distinct sortable labels.

    Production breaks geometry ties by rendered text. Encode that order in
    fixed-width decimal ranks so the heading rule cannot reverse a label.
    """
    lines = [vertical([text], [box]) for text, box in zip(textos, cajas, strict=True)]
    # For equal lines at the same top and axis, the first sort used the bottom edge.
    indices = sorted(
        range(len(lines)), key=lambda i: (lines[i], max(y for _, y in cajas[i]), i)
    )
    labels = [""] * len(lines)
    for rank, index in enumerate(indices):
        labels[index] = str(rank).zfill(len(str(len(lines))))
    order = [indices[int(label)] for label in vertical(labels, cajas).splitlines()]
    if "\n".join(lines[i] for i in order) != vertical(textos, cajas):
        raise ValueError("Production order could not be reproduced")
    return order


def metricas_orden(orden, referencia):
    """Score the reference subsequence by identity. Require complete, unique matches."""
    ranks = {index: rank for rank, index in enumerate(referencia)}
    sequence = [ranks[i] for i in orden if i in ranks]
    n = len(referencia)
    if not n or len(ranks) != n or sorted(sequence) != list(range(n)):
        raise ValueError("Expected every reference ID exactly once")
    return {
        "correct": sum(i == rank for i, rank in enumerate(sequence)),
        "total": n,
        "inversions": sum(a > b for a, b in combinations(sequence, 2)),
        "pairs": n * (n - 1) // 2,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "pages", type=Path, nargs="+", help="Cached JSON files containing boxes"
    )
    args = parser.parse_args()
    for path in args.pages:
        page = json.loads(path.read_bytes())
        boxes = page["boxes"]
        layout = _layout(boxes)
        order = _permutation(len(boxes), layout)
        result = {"page": path.stem, "order": order, "bands": layout}
        if "text" in page and all(boxes):
            baseline = orden_actual(page["text"].splitlines(), boxes)
            result["baseline"] = baseline
            if baseline:
                result["agreement_with_baseline"] = metricas_orden(order, baseline)
        print(json.dumps(result))


if __name__ == "__main__":
    main()
