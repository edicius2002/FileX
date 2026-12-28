"""Regression controls for selective column replay on archived OCR."""

from copy import deepcopy
from unittest import TestCase

from filex.orden_chino_v2 import orden


def box(x, y=0, w=10, h=90):
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


def sample(*, table=False, fragment="EE"):
    lines = ["文章古往今來記述"] * 8
    xs = [0, 14, 28, 42, 100, 114, 128, 142]
    if not table:
        lines[-1] = fragment
    return {
        "order": list(range(len(lines))),
        "lines": "\n".join(lines),
        "boxes": list(map(box, xs)),
        "profile": "table" if table else "mixed",
        "reason": "crossing_rules" if table else "multiple_scripts",
    }


class ColumnReplay(TestCase):
    def test_column_prose_with_isolated_marks(self):
        for fragment in ("EE", "CE", "COOOO"):
            row = sample(fragment=fragment)
            snapshot = deepcopy(row)
            self.assertEqual(orden(row), list(reversed(row["order"])))
            self.assertEqual(row, snapshot)

    def test_two_blocks_of_ruled_prose(self):
        row = sample(table=True)
        self.assertEqual(orden(row), list(reversed(row["order"])))

    def test_table_without_gap(self):
        row = sample(table=True)
        row["boxes"] = [box(i * 14) for i in range(8)]
        self.assertEqual(orden(row), row["order"])

    def test_table_with_stacked_cells(self):
        row = sample(table=True)
        row["boxes"][-2:] = [box(142, 0, h=40), box(142, 45, h=40)]
        self.assertEqual(orden(row), row["order"])

    def test_table_with_amounts_and_page_with_latin_words(self):
        row = sample(table=True)
        row["lines"] += "123"
        self.assertEqual(orden(row), row["order"])
        for fragment in ("APPENDIX", "Book", "문서", "圖CE"):
            row = sample(fragment=fragment)
            self.assertEqual(orden(row), row["order"])

    def test_protect_wide_and_sparse_layouts(self):
        row = sample()
        row["boxes"][-1] = box(150, w=70, h=15)
        self.assertEqual(orden(row), row["order"])
        row["boxes"] = [box(14 * i, h=25) for i in range(8)]
        self.assertEqual(orden(row), row["order"])

    def test_preserve_committed_order_and_unsupported_profiles(self):
        row = sample()
        row["order"][0:2] = [1, 0]
        self.assertEqual(orden(row), row["order"])
        for profile in ("horizontal", "abstain", "vertical_rtl"):
            row = dict(sample(), profile=profile)
            self.assertEqual(orden(row), row["order"])
        row = dict(sample(), reason="multiple_axes")
        self.assertEqual(orden(row), row["order"])

    def test_malformed_or_missing_evidence(self):
        row = sample()
        row["boxes"][0] = []
        self.assertEqual(orden(row), row["order"])
        row = dict(sample(), lines="")
        self.assertEqual(orden(row), row["order"])
        with self.assertRaises(ValueError):
            orden(dict(sample(), order=[0] * 8))
