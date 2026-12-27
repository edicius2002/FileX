"""Synthetic layout controls. No OCR engine or private files required."""

from copy import deepcopy
from unittest import TestCase

from bench.scripts.orden_chino_columnas import (
    metricas_orden,
    orden_actual,
    orden_columnas,
)
from filex.ocr_chino_pp import vertical


def box(x, y, w=12, h=40, slope=0):
    return [
        [a + slope * b, b] for a, b in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))
    ]


class ColumnOrder(TestCase):
    def test_jitter_and_skew(self):
        for slope in (0, 0.1, -0.1):
            for delta in (1, 2):
                with self.subTest(slope=slope, delta=delta):
                    boxes = [
                        box(0, 3, slope=slope),
                        box(20 + delta, 45, slope=slope),
                        box(20, 0, slope=slope),
                        box(-delta, 47, slope=slope),
                        box(20 - delta, 90, slope=slope),
                    ]
                    self.assertEqual(orden_columnas(boxes), [2, 1, 4, 0, 3])
                    if slope == 0:
                        self.assertNotEqual(
                            vertical(list("ABCDE"), boxes).splitlines(), list("CBEAD")
                        )

    def test_tall_margin_does_not_connect_bands(self):
        boxes = [box(16, 75), box(0, 0), box(40, 0, h=120), box(0, 77), box(17, 2)]
        self.assertEqual(orden_columnas(boxes), [2, 4, 1, 0, 3])

    def test_multiple_fragments_per_axis_in_two_bands(self):
        boxes = [
            box(0, 0),
            box(21, 1),
            box(1, 49),
            box(22, 50),
            box(0, 130),
            box(20, 131),
            box(1, 178),
            box(22, 180),
            box(45, 0, h=220),
            box(5, -20, 60, 10),
        ]
        expected = [9, 8, 1, 3, 0, 2, 5, 7, 4, 6]
        for permutation in (list(range(len(boxes))), list(reversed(range(len(boxes))))):
            shuffled = [boxes[i] for i in permutation]
            self.assertEqual(
                [permutation[i] for i in orden_columnas(shuffled)], expected
            )

    def test_repeated_boxes_keep_their_identity(self):
        boxes = [box(0, 2), box(20, 3), box(20, 3), box(22, 46)]
        before = deepcopy(boxes)
        self.assertEqual(orden_columnas(boxes), [1, 2, 3, 0])
        self.assertEqual(boxes, before)

    def test_narrow_neighbors_need_real_overlap(self):
        boxes = [box(0, 1, 4), box(4, 2, 4), box(30, 0), box(50, 0), box(70, 0)]
        self.assertEqual(orden_columnas(boxes), [4, 3, 2, 1, 0])

    def test_scale_and_translation_preserve_two_bands(self):
        boxes = [box(0, 75), box(20, 76), box(0, 0), box(20, 2)]
        for scale in (0.25, 1, 4):
            changed = [
                [(scale * x - 30, scale * y - 50) for x, y in points]
                for points in boxes
            ]
            self.assertEqual(orden_columnas(changed), [3, 2, 1, 0])

    def test_baseline_ties_and_repetitions(self):
        boxes = [box(0, 0, h=60), box(0, 0), box(0, 0), box(0, 0)]
        self.assertEqual(orden_actual(["B", "A", "B", "B"], boxes), [1, 2, 3, 0])
        self.assertEqual(orden_actual([], []), [])
        with self.assertRaises(ValueError):
            orden_actual(["A"], [])

    def test_title_and_digits_stay_literal(self):
        lines = ["34", "甲乙", "12"]
        boxes = [box(0, 20), box(0, 0, 40, 10), box(20, 20)]
        self.assertEqual(
            [lines[i] for i in orden_columnas(boxes)], ["甲乙", "12", "34"]
        )
        self.assertEqual(vertical(lines, boxes).splitlines(), ["乙甲", "12", "34"])

    def test_horizontal_and_uncertain_pages_keep_input_order(self):
        boxes = [box(0, 10, 80, 8), box(90, 10, 40, 8), box(0, 30)]
        self.assertEqual(orden_columnas(boxes), [0, 1, 2])
        self.assertEqual(
            orden_columnas([box(0, 0, 10, 10), box(20, 0, 10, 10)]), [0, 1]
        )

    def test_empty_and_degenerate_boxes_keep_slots(self):
        self.assertEqual(orden_columnas([]), [])
        self.assertEqual(orden_columnas([[], []]), [0, 1])
        self.assertEqual(
            orden_columnas([box(0, 0), [], box(10, 0, 0), box(20, 0)]), [3, 1, 2, 0]
        )


class OrderMetrics(TestCase):
    def test_subsequence_positions_and_inversions(self):
        self.assertEqual(
            metricas_orden([9, 1, 2, 3, 8, 0], [0, 1, 2, 3]),
            {"correct": 0, "total": 4, "inversions": 3, "pairs": 6},
        )
        self.assertEqual(
            metricas_orden([8, 9, 2, 1, 0], [2, 0, 1]),
            {"correct": 1, "total": 3, "inversions": 1, "pairs": 3},
        )

    def test_incomplete_or_ambiguous_matches_do_not_score(self):
        for order, expected in [([1], [1, 2]), ([1, 1], [1]), ([1], [1, 1]), ([], [])]:
            with (
                self.subTest(order=order, expected=expected),
                self.assertRaises(ValueError),
            ):
                metricas_orden(order, expected)
