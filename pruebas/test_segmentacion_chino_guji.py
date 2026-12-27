"""Synthetic Guji projection and evaluation controls, independent of OCR."""

from copy import deepcopy
from importlib.util import find_spec
from types import SimpleNamespace
from unittest import TestCase, skipUnless
from unittest.mock import patch

from bench.scripts import segmentacion_chino_guji as guji
from filex.ocr_chino_pp import vertical


def box(x, y, w=12, h=40):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def run(left, kind="body"):
    return SimpleNamespace(kind=kind, x0=left, x1=left + 12, y0=0, y1=100)


class Projection(TestCase):
    def test_titles_feet_margins_and_bridge_cannot_join_bands(self):
        for scale in (1, 3):
            rects = [
                box(0, 20),
                box(20, 20),
                box(0, 110),
                box(20, 110),
                box(0, 0, 50, 10),
                box(0, 170, 60, 8),
                box(60, 10, 4, 140),
                box(40, 15, 12, 145),
            ]
            bounds = [
                guji._bounds(i, [(x * scale, y * scale) for x, y in p])
                for i, p in enumerate(rects)
            ]
            body, voters = guji._candidates(bounds)
            self.assertEqual([b.index for b in body], [0, 1, 2, 3, 7])
            self.assertEqual([b.index for b in voters], [0, 1, 2, 3])
            bands = guji._bands(body, voters, [scale * y for y in (22, 58, 112, 148)])
            self.assertEqual([[b.index for b in g] for g in bands], [[0, 1], [2, 3]])
            self.assertEqual(guji._bands(body, voters, []), [])

    def test_no_guji_needed_to_abstain(self):
        self.assertEqual(guji.detectar(None, [[], box(1, 2, 40, 10), box(4, 5)]), [])
        self.assertEqual(guji._orders([], [0, 1, 2]), ([], [0, 1, 2], [0, 1, 2]))

    def test_empty_slots_duplicates_offset_and_unassigned(self):
        polygons = [
            box(50, 115),
            box(10, 90),
            box(50, 65),
            box(50, 65),
            box(30, 80),
            box(50, 0),
            box(70, 80),
            box(16, 80),
        ]
        bounds = [guji._bounds(i, p) for i, p in enumerate(polygons)]
        runs = [run(70, "margin"), run(50), run(30, "empty"), run(10)]
        slots = guji._project(bounds, runs, 60)
        self.assertEqual([s["ids"] for s in slots], [[], [2, 3, 0], [], [1]])
        projection, full, missing = guji._orders([slots], [0, 4, 2, 1, 5, 6, 3, 7])
        self.assertEqual(projection, [2, 3, 0, 1])
        self.assertEqual(full, [2, 4, 3, 0, 5, 6, 1, 7])
        self.assertEqual(missing, [4, 5, 6, 7])

    def test_ambiguous_match_abstains_and_duplicate_projection_fails(self):
        slots = guji._project([guji._bounds(0, box(3, 0))], [run(0), run(4)], 0)
        self.assertEqual(guji._orders([slots], [0]), ([], [0], [0]))
        with self.assertRaises(ValueError):
            guji._orders([[{"ids": [0, 0]}]], [0])

    @skipUnless(find_spec("open_guji_cv"), "Optional Guji CPU environment")
    def test_detect_real_runs_in_two_synthetic_bands(self):
        import numpy as np

        image = np.full((240, 160), 255, dtype=np.uint8)
        polygons = []
        for y in (20, 145):
            for x in (25, 55, 85):
                polygons.append(box(x, y, 12, 60))
                for dy in range(0, 60, 10):
                    image[y + dy : y + dy + 3, x : x + 12] = 0
        slots = guji.detectar(image, polygons)
        self.assertEqual(
            [[s["ids"] for s in band] for band in slots],
            [[[2], [1], [0]], [[5], [4], [3]]],
        )


class Evaluation(TestCase):
    def test_section_membership_and_sequence_are_independent(self):
        ref = {"order": [0, 1, 2, 3], "columns": [[0, 1], [2, 3]]}
        lines = ["X"] * 5
        orders = {"a": [1, 0, 2, 3], "b": [0, 1, 2, 3, 4], "c": [0, 1, 2]}
        layouts = {"a": [[[1, 0], [2, 3]]], "b": [[[0, 1], [], [2, 3], [4]]]}
        proposals = {k: guji._sections(v) for k, v in layouts.items()}
        scores = guji.evaluar(ref, orders, lines, lines, layouts, proposals)
        self.assertTrue(scores["a"]["exact_section"])
        self.assertEqual(scores["a"]["order"]["inversions"], 1)
        self.assertFalse(scores["b"]["exact_section"])
        self.assertEqual(scores["b"]["order"]["correct"], 4)
        self.assertEqual(scores["c"]["covered"], 3)
        self.assertIsNone(scores["c"]["order"])

    def test_anchors_keep_unreviewed_amount_slots(self):
        lines = ["Ax", "Bx", "Cx"]
        ref = {"order": [0, 2], "anchors": ["Ax", None, "Cx"], "amount": "x"}
        scores = guji.evaluar(ref, {"test": [0, 2, 1]}, lines, lines, {}, {})
        self.assertEqual(scores["test"]["order"]["correct"], 2)
        self.assertEqual(scores["test"]["exact_slots"], 1)
        self.assertEqual(scores["test"]["amounts"], 3)

    def test_literal_and_rendered_heading_are_separate(self):
        boxes = [box(0, 0, 50, 8), box(10, 25), box(40, 25)]
        lines = ["甲乙", "X", "X"]
        page = {
            "complete": True,
            "boxes": boxes,
            "text": "\n".join(lines),
            "text_vertical": vertical(lines, boxes),
            "scores": [None, 0.9, 0.5],
        }
        before = deepcopy(page)
        review = {"order": [0, 2, 1], "transcript": "乙甲XX"}
        slots = [[{"kind": "body", "ids": [2]}, {"kind": "body", "ids": [1]}]]
        with patch.object(guji, "detectar", return_value=slots):
            result = guji.comparar(page, None, review)
        self.assertEqual(page, before)
        self.assertEqual(result["changed_by_rendering"], [0])
        self.assertEqual(result["orders"]["combined"], [0, 2, 1])
        self.assertEqual(result["review"]["combined"]["literal_edits"], 2)
        self.assertEqual(result["review"]["combined"]["production_edits"], 0)
        self.assertIsNone(result["review"]["guji"]["order"])
