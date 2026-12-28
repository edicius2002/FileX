"""Page vetoes run after Small, without loading a detector or external samples."""

import unittest
from copy import deepcopy

from filex.proteger_chino_v3 import proteger

_TEXT = "春水初生春林初盛\n曉月照河風吹古樹\n暮雲落日群鳥還山"


class PageGuard(unittest.TestCase):
    def test_prose_with_chinese_numerals_is_not_a_ledger(self):
        original = {
            "lines": _TEXT + "\n一日千里百年樹人",
            "profile": "vertical_rtl",
            "grid": {"crossings": 17, "rows": 2, "columns": 9},
        }
        duplicate = deepcopy(original)
        self.assertFalse(proteger(original))
        self.assertEqual(original, duplicate)

    def test_independent_grid_evidence(self):
        for flag in (
            {"profile": "table"},
            {"reason": "crossing_rules"},
            {"grid": {"crossings": 9, "rows": 3, "columns": 3}},
        ):
            with self.subTest(flag=flag):
                self.assertTrue(proteger({"lines": _TEXT, **flag}))

    def test_currency_or_decimal_evidence(self):
        for amount in (
            "８５０",
            "28.50",
            "伍拾",
            "壹佰圓",
            "十元",
            "一百两",
            "三貫",
            "叁仟",
            "捌佰",
            "¥",
        ):
            with self.subTest(amount=amount):
                self.assertTrue(proteger({"lines": _TEXT + "\n" + amount}))

    def test_amount_filtered_by_small(self):
        for hidden in ("參拾圓", "120", "金額"):
            with self.subTest(hidden=hidden):
                self.assertTrue(proteger({"lines": _TEXT, "pre": {"texts": [hidden]}}))

    def test_manifest_or_labels(self):
        for header in ("姓 名", "名單", "名册", "实收", "簽名", "捐資", "登記表"):
            with self.subTest(header=header):
                self.assertTrue(proteger({"text": header + "\n" + _TEXT}))

    def test_unruled_person_names_and_numbers(self):
        self.assertTrue(proteger({"lines": "李明\n鄭海青\n歐陽思遠"}))
        self.assertTrue(proteger({"lines": ["收一百五十", "收二百四十", "收三百八十"]}))

    def test_no_text_or_metadata_leak(self):
        self.assertTrue(proteger({}))
        self.assertTrue(proteger({"lines": "\n \n"}))
        self.assertFalse(
            proteger({"lines": _TEXT, "reference": "姓名\n一百元", "id": "ledger-10"})
        )
