"""Only synthetic spreads. No OCR models or public benchmark are required."""

from copy import deepcopy
from unittest import TestCase

from filex.historico_chino_v3 import orden_historico, orden_pautado


def box(x, top=70, bottom=190):
    return [[x, top], [x + 10, top], [x + 10, bottom], [x, bottom]]


def spread():
    labels = ["天地玄黃宇宙洪荒日月"] * 14
    boxes = [box(200 - 11 * i - (30 if i >= 7 else 0)) for i in range(14)]
    boxes[3] = box(167, bottom=152)
    boxes[4] = box(156, bottom=154)
    boxes[5] = box(145, top=58)
    return {
        "boxes": boxes,
        "lines": "\n".join(labels),
        "order": list(range(14)),
        "profile": "vertical_rtl",
        "reason": "tall_han_majority",
    }


class Historical(TestCase):
    def test_raised_start_keeps_every_index(self):
        row = spread()
        before = deepcopy(row)
        self.assertEqual(orden_historico(row), row["order"][5:] + row["order"][:5])
        self.assertEqual(row, before)

    def test_short_title_with_indent(self):
        row = spread()
        labels = row["lines"].splitlines()
        labels[5] = "新詩"
        row["lines"] = "\n".join(labels)
        row["boxes"][5] = box(145, 70, 92)
        row["boxes"][6] = box(134, 81, 180)
        self.assertEqual(orden_historico(row)[0], 5)
        row["boxes"][6] = box(134, 70, 180)
        self.assertEqual(orden_historico(row), row["order"])

    def test_distinct_prefaces(self):
        row = spread()
        labels = row["lines"].splitlines()
        labels[6] = "後學謹序"
        labels[7] = "新序"
        row["lines"] = "\n".join(labels)
        row["boxes"][7] = box(93, top=85, bottom=113)
        # Both an elevated start and a preface would be possible.
        self.assertEqual(orden_historico(row), row["order"])
        row["boxes"][5] = box(145)
        self.assertEqual(orden_historico(row)[0], 7)
        labels[6] = "另一篇文章"
        row["lines"] = "\n".join(labels)
        self.assertEqual(orden_historico(row), row["order"])

    def test_notes_at_top_outside_body(self):
        row = spread()
        row["boxes"].extend([box(88, 10, 38), box(77, 10, 38)])
        row["lines"] += "\n旁注\n上注"
        row["order"][8:8] = [14, 15]
        order = orden_historico(row)
        self.assertEqual(order[-2:], [14, 15])
        self.assertEqual(sorted(order), list(range(16)))

    def test_permuted_detector_indices(self):
        row = spread()
        for name in ["order", "boxes"]:
            row[name].reverse()
        self.assertEqual(orden_historico(row), row["order"][5:] + row["order"][:5])

    def test_ordinary_spread_no_new_section(self):
        row = spread()
        row["boxes"][5] = box(145)
        self.assertEqual(orden_historico(row), row["order"])
        row = spread()
        row["boxes"][4] = box(156, top=120, bottom=154)
        self.assertEqual(orden_historico(row), row["order"])

    def test_guard_table_financial_and_nonvertical(self):
        row = spread()
        for profile in ["table", "mixed", "horizontal", "abstain"]:
            self.assertEqual(orden_historico(dict(row, profile=profile)), row["order"])
        for amount in ["一百元", "二圓", "伍钱"]:
            self.assertEqual(
                orden_historico(dict(row, lines=row["lines"] + amount)), row["order"]
            )

    def test_bad_indices_or_missing_line(self):
        row = spread()
        with self.assertRaises(ValueError):
            orden_historico(dict(row, order=[0] * 14))
        with self.assertRaises(ValueError):
            orden_historico(dict(row, lines=""))
        row["boxes"][0] = []
        self.assertEqual(orden_historico(row), row["order"])


class Ruled(TestCase):
    def sample(self):
        return {
            "boxes": [box(16 * i) for i in range(10)],
            "lines": "\n".join(["天地玄黃宇宙洪荒日月星辰"] * 10),
            "profile": "table",
            "reason": "crossing_rules",
            "order": list(range(10)),
            "grid": {"rows": 4, "columns": 9, "crossings": 10},
        }

    def test_column_prose_does_not_edit_row(self):
        row = self.sample()
        before = deepcopy(row)
        self.assertEqual(orden_pautado(row), row["order"][::-1])
        self.assertEqual(row, before)
        row["grid"]["crossings"] = 36
        self.assertEqual(orden_pautado(row), row["order"])

    def test_abstain_headers_currency_digits_even_rejected(self):
        row = self.sample()
        for marker in ("姓名", "名冊", "姓名欄", "三元", "100", "$"):
            self.assertEqual(
                orden_pautado(dict(row, lines=row["lines"] + marker)), row["order"]
            )
            self.assertEqual(
                orden_pautado(dict(row, pre={"texts": [marker]})), row["order"]
            )

    def test_short_names_and_stacked_entries(self):
        row = self.sample()
        many_names = "\n".join(
            ["陳明"] * 4 + ["天地玄黃宇宙洪荒日月星辰篇章正文外傳"] * 6
        )
        self.assertEqual(orden_pautado(dict(row, lines=many_names)), row["order"])
        row["boxes"][4] = box(48, 195, 245)
        self.assertEqual(orden_pautado(row), row["order"])

    def test_unrecognized_geometry(self):
        row = self.sample()
        self.assertEqual(orden_pautado(dict(row, profile="mixed")), row["order"])
        row["boxes"][0] = []
        self.assertEqual(orden_pautado(row), row["order"])

    def test_numeric_mark_inside_column_stays_protected(self):
        row = self.sample()
        lines = row["lines"].splitlines()
        lines[4] = "/1x"
        row["boxes"][4] = box(64, 70, 100)
        self.assertEqual(orden_pautado(dict(row, lines="\n".join(lines))), row["order"])

    def test_nonidentity_detector_indices(self):
        row = self.sample()
        row["order"] = [7, 8, 9, 0, 4, 5, 1, 2, 3, 6]
        self.assertEqual(orden_pautado(row), list(range(9, -1, -1)))
        with self.assertRaises(ValueError):
            orden_pautado(dict(row, order=[0] * 10))
