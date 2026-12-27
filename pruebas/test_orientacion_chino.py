"""Synthetic controls for regional routing and reversible views."""

import math
from copy import deepcopy
from importlib.util import find_spec
from unittest import TestCase, skipUnless

from bench.scripts import evidencia_chino as evidence
from bench.scripts.orientacion_chino import inspect_grid, project, render, select_region


def box(x, y=40, w=10, h=60):
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


def page(boxes, lines):
    return evidence.adapt(
        {"boxes": boxes, "text": "\n".join(lines)},
        document_id="demo",
        page=1,
        run_id="synth",
    )


def rotate(points, degrees):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    return [[x * c - y * s, x * s + y * c] for x, y in points]


BODY = [box(0), box(20), box(40)]
LINES = ["山水", "春風", "山水"]
TITLE = box(-5, 0, 60, 14)


class Orientation(TestCase):
    def test_permutation_separate_from_optional_heading(self):
        source = page([*BODY, TITLE], [*LINES, "花開"])
        before = deepcopy(source)
        view = select_region(source)
        self.assertEqual(view["profile"], "vertical_rtl")
        self.assertEqual(view["order"], [3, 2, 1, 0])
        self.assertEqual(view["reverse"], [3])
        self.assertEqual(render(source, view), "花開\n山水\n春風\n山水")
        self.assertEqual(render(source, view, headings=True), "開花\n山水\n春風\n山水")
        self.assertEqual(source, before)
        self.assertEqual(
            evidence.render(source, original=True), "\n".join([*LINES, "花開"])
        )

    def test_modern_horizontal(self):
        source = page(
            [TITLE, box(0, 40, 80, 10), box(0, 60, 80, 10)], ["花開", "春風", "冬雪"]
        )
        view = select_region(source)
        self.assertEqual(view["profile"], "horizontal")
        self.assertEqual(render(source, view, headings=True), evidence.render(source))

    def test_numeric_or_mixed_titles(self):
        for title in [
            "春12",
            "花開三月",
            "甲乙２",
            "AB風",
            "春，風",
            "花",
            "山\ufe00水",
        ]:
            with self.subTest(title=title):
                source = page([TITLE, *BODY], [title, *LINES])
                view = select_region(source)
                self.assertEqual(view["reverse"], [])
                self.assertEqual(
                    render(source, view, headings=True).splitlines()[0], title
                )

    def test_footer_side_label_small_type_and_fragmented_column(self):
        for label, body in [
            (box(-5, 120, 60, 14), BODY),
            (box(35, 0, 60, 14), BODY),
            (box(-5, 0, 60, 8), BODY),
            (TITLE, [box(20, y) for y in (40, 110, 180)]),
        ]:
            with self.subTest(label=label, body=body):
                source = page([label, *body], ["花開", *LINES])
                self.assertEqual(select_region(source)["reverse"], [])

    def test_mixed_page_and_regional_slots(self):
        source = page(
            [BODY[0], TITLE, BODY[1], box(0, 120, 60, 10), BODY[2]],
            ["山水", "花開", "春風", "冬雪", "秋月"],
        )
        view = select_region(source)
        self.assertEqual(view["profile"], "mixed")
        self.assertEqual(view["order"], list(range(5)))
        self.assertEqual(select_region(source, [1, 3])["profile"], "horizontal")
        part = select_region(source, [4, 0, 2])
        self.assertEqual(part["profile"], "vertical_rtl")
        self.assertEqual(part["order"], [4, 1, 2, 3, 0])
        self.assertEqual(part["reverse"], [])

    def test_latin_and_han(self):
        source = page(BODY, ["山水", "春風", "Paris"])
        self.assertEqual(select_region(source)["profile"], "mixed")
        self.assertEqual(select_region(source)["order"], [0, 1, 2])

    def test_single_latin_character_in_body_blocks_title_hypothesis(self):
        source = page([TITLE, *BODY], ["花開", "春風A", "冬雪", "山水"])
        self.assertEqual(select_region(source)["reverse"], [])

    def test_sparse_simulated_folio_and_spurious_han(self):
        for boxes, words in [
            ([], []),
            ([TITLE], ["17"]),
            ([BODY[0]], ["山水"]),
            (BODY, ["A", "山", "12"]),
            (BODY, ["山", "月", "光"]),
            (BODY, ["一二", "三四", "五六"]),
            (BODY, ["山水", "7", "8"]),
        ]:
            with self.subTest(words=words):
                view = select_region(page(boxes, words))
                self.assertEqual(view["profile"], "abstain")
                self.assertEqual(view["order"], list(range(len(words))))
                self.assertEqual(view["reverse"], [])

    def test_absent_and_degenerate_shapes(self):
        source = page(
            [BODY[0], None, BODY[2], box(0, w=0)], ["山水", "雲", "春風", "雲"]
        )
        self.assertEqual(select_region(source)["order"], [2, 1, 0, 3])
        source = evidence.adapt(
            {"boxes": BODY}, document_id="demo", page=1, run_id="synth"
        )
        self.assertEqual(select_region(source)["profile"], "abstain")

    def test_round_trip_and_direction(self):
        for turn in (-90, 0, 90, 180):
            for skew in (-5, 0, 3):
                with self.subTest(turn=turn, skew=skew):
                    shapes = [rotate(p, skew - turn) for p in BODY]
                    source = page(shapes, LINES)
                    view = select_region(source, turn=turn)
                    self.assertEqual(view["order"], [2, 1, 0])
                    frame = view["frame"]
                    self.assertAlmostEqual(frame["skew_deg"], skew)
                    for actual, expected in zip(shapes, BODY, strict=True):
                        aligned = project(frame["image_to_layout"], actual)
                        restored = project(frame["layout_to_image"], aligned)
                        for points, goal in [(aligned, expected), (restored, actual)]:
                            for (x, y), (a, b) in zip(points, goal, strict=True):
                                self.assertAlmostEqual(x, a)
                                self.assertAlmostEqual(y, b)

    def test_unreliable_tilt(self):
        source = page([rotate(BODY[0], -8), rotate(BODY[1], 8)], LINES[:2])
        view = select_region(source)
        self.assertEqual(view["profile"], "abstain")
        self.assertFalse(view["frame"]["deskewed"])

    def test_invalid_selection(self):
        source = page(BODY, LINES)
        for indices in [[0, 0], [-1], [3], [True], [0, "1"]]:
            with self.assertRaises(ValueError):
                select_region(source, indices)
        with self.assertRaises(ValueError):
            select_region(source, turn=45)

    def test_table_veto(self):
        view = select_region(
            page([TITLE, *BODY], ["風雨", *LINES]),
            grid={"rows": 3, "columns": 3, "crossings": 9},
        )
        self.assertEqual(view["profile"], "table")
        self.assertEqual(view["order"], [0, 1, 2, 3])
        self.assertEqual(view["reverse"], [])


@skipUnless(find_spec("cv2") and find_spec("numpy"), "Optional CPU image dependencies")
class ImageControls(TestCase):
    def test_grid_vs_frame(self):
        import numpy as np

        gray = np.full((200, 200), 255, dtype=np.uint8)
        for position in (20, 180, 100):
            gray[position, 10:190] = 0
            gray[10:190, position] = 0
            result = select_region(page([], []), grid=inspect_grid(gray))
            self.assertEqual(
                result["profile"], "table" if position == 100 else "abstain"
            )

    def test_simulated_photo_no_reliable_text(self):
        import numpy as np

        # A noise texture only tests the absence of rules and usable OCR.
        gray = np.random.default_rng(12).integers(
            0, 256, size=(512, 512), dtype=np.uint8
        )
        view = select_region(page([box(0)], ["山"]), grid=inspect_grid(gray))
        self.assertEqual(view["profile"], "abstain")
