"""Conservative profile selection when reviewing several views of one page."""

from copy import deepcopy
from unittest import TestCase

from filex import evidencia_chino, ocr_documental, orientacion_chino


def rect(x, y, w=8, h=30):
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


def page(words, shapes):
    row = dict(text="\n".join(words), boxes=shapes)
    return evidencia_chino.adapt(row, document_id="sample", page=3, run_id="test")


class ReviewLayout(TestCase):
    def test_selected_order_is_distinct_from_proposed_order_and_heading(self):
        original = page(
            ["春雨", "夏日", "秋風", "冬雪"],
            [rect(10, 30), rect(40, 30), rect(70, 30), rect(4, 2, 80, 14)],
        )
        before = deepcopy(original)
        columns = ocr_documental.layout(original, "chino_historico")
        self.assertEqual(evidencia_chino.render(columns), "冬雪\n秋風\n夏日\n春雨")
        self.assertEqual(columns["layout"]["reverse"], [3])
        for profile in ("chino_moderno", "chino_manuscrito"):
            with self.subTest(profile=profile):
                view = ocr_documental.layout(columns, profile)
                self.assertEqual(view["order"], [0, 1, 2, 3])
                self.assertEqual(view["layout"]["order"], [3, 2, 1, 0])
                self.assertEqual(evidencia_chino.render(view), "春雨\n夏日\n秋風\n冬雪")
                suggestion = orientacion_chino.render(view, view["layout"], headings=True)
                self.assertEqual(suggestion, "雪冬\n秋風\n夏日\n春雨")
                self.assertEqual(ocr_documental.layout(view, "chino_auto"), columns)
        self.assertEqual(original, before)

    def test_table_and_mixed_script_veto_numbered_labels_in_every_profile(self):
        shapes = [rect(x, y) for y in (2, 35) for x in (2, 24)]
        labels = ["山水０１", "山水０２", "山水０１", "山水０４"]
        grid = dict(crossings=9, columns=3, rows=3)
        candidate = ocr_documental.layout(page(labels, shapes), "chino_auto")
        self.assertEqual(candidate["order"], [1, 3, 0, 2])
        self.assertEqual(candidate["layout"]["reason"], "tall_han_number_columns")
        for source, rules, expected in (
            (candidate, grid, "table"),
            (page(labels[:-1] + ["Lima"], shapes), None, "mixed"),
        ):
            for profile in ocr_documental.PERFILES:
                with self.subTest(profile=profile, expected=expected):
                    result = ocr_documental.layout(source, profile, grid=rules)
                    self.assertEqual(result["layout"]["profile"], expected)
                    self.assertEqual(result["order"], [0, 1, 2, 3])
                    self.assertEqual(result["layout"]["reverse"], [])
                    self.assertEqual(
                        evidencia_chino.render(result),
                        evidencia_chino.render(source, original=True),
                    )
