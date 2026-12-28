"""Selective rereading must not silently rewrite amounts or combine literals."""

import math
import unittest

from filex.selectivo_chino_v2 import aceptar, seleccionar


def box(h):
    return [[0, 0], [10, 0], [10, h], [0, h]]


class Reread(unittest.TestCase):
    def test_select_weak_and_tall_in_original_order(self):
        texts = ["正常文本", "可能漏字", "相似文字", "書" * 20, "漢字", "", "不明"]
        boxes = [box(h) for h in (45, 105, 40, 155, 24, 35, 0)]
        self.assertEqual(
            seleccionar(boxes, texts, [0.98, 0.98, 0.84, 0.97, 0.94, 0.1, 0.35]),
            [1, 2, 3, 5],
        )
        self.assertEqual(seleccionar([], [], []), [])
        with self.assertRaises(ValueError):
            seleccionar(boxes, texts, [])

    def test_lock_both_directions_of_numeric_or_financial_change(self):
        for token in (
            "0",
            "８",
            "⑩",
            "〇",
            "一",
            "壹",
            "貮",
            "拾",
            "萬",
            "元",
            "圓",
            "¥",
            "￥",
            "＄",
            "錢",
            "角",
            "银",
        ):
            with self.subTest(token=token):
                amount = "捐款合計" + token
                self.assertEqual(seleccionar([box(30)], [amount], [0.3]), [])
                self.assertFalse(aceptar("捐款合計", 0.3, amount, 0.98))
                self.assertFalse(aceptar(amount, 0.3, "捐款合計明", 0.98))

    def test_score_and_output_validation(self):
        for score in (None, math.nan, math.inf, -1, 1.2):
            self.assertEqual(seleccionar([box(30)], ["文本"], [score]), [])
            self.assertFalse(aceptar("文本誤字", score, "文本正字", 0.98))
            self.assertFalse(aceptar("文本誤字", 0.3, "文本正字", score))
        for bad in (
            "",
            "abc",
            "的的的的的",
            "文字\n文",
            "文□字",
            "文�字",
            "文\u2028字",
        ):
            self.assertFalse(aceptar("", 0.25, bad, 0.99))

    def test_recover_previously_filtered_line(self):
        self.assertTrue(aceptar("", 0.0, "康熙字典", 0.95))
        self.assertFalse(aceptar("", 0.0, "康熙字典", 0.89))
        self.assertTrue(aceptar("康熙字曲", 0.48, "康熙字典", 0.89))
        self.assertFalse(aceptar("康熙字曲", 0.48, "完全無關", 0.99))

    def test_avoid_deleting_or_replacing_good_readings(self):
        self.assertTrue(aceptar("康熙字曲", 0.80, "康熙字典", 0.92))
        self.assertFalse(aceptar("康熙字曲", 0.93, "康熙字典", 0.99))
        self.assertFalse(aceptar("康熙字曲", 0.80, "康熙字", 0.99))
        self.assertFalse(aceptar("康熙字曲", 0.85, "康熙字典", 0.89))
        self.assertFalse(aceptar("康熙字曲", 0.8, "康熙字曲", 0.99))

    def test_long_line_punctuation_keeps_all_original_glyphs(self):
        old = "資治通鑑古代史料記錄文獻"
        self.assertTrue(aceptar(old, 0.99, "資治通鑑，古代史料記錄文獻。", 0.95))
        self.assertFalse(aceptar(old, 0.99, "資治通鑑，古代史料記錄文章。", 0.95))
        self.assertFalse(
            aceptar(old + "？", 0.99, "資治通鑑，古代史料記錄文獻。", 0.95)
        )
