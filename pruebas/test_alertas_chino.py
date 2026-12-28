"""Review hints on synthetic, replayable OCR evidence."""

from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch

from filex import evidencia_chino, ocr_documental
from filex.alertas_chino import alertas


def page(*lines, positions=None, scores=None, native=False, run="main"):
    row = dict(text="\n".join(lines), lines=len(lines), pdf_sha256="a" * 64, scores=scores)
    if not native:
        if positions is None:
            positions = range(len(lines))
        row.update(sha256="b" * 64, boxes=[
            [[0, y], [30, y], [30, y + 4], [0, y + 4]] for y in positions
        ])
    record = evidencia_chino.adapt(row, document_id="demo", page=1, run_id=run)
    return ocr_documental.layout(record, "chino_auto")


def find(groups, hint):
    return [indices for indices, message in groups if hint in message]


class ReviewHints(TestCase):
    def test_location_match_does_not_use_display_position_or_change_evidence(self):
        primary = page("一 二", "山水", "明月")
        primary["order"] = [2, 1, 0]
        secondary = page("明月", "山川", "一二", positions=[2, 1, 0], run="other")
        before = deepcopy((primary, secondary))
        groups = alertas(primary, secondary)
        self.assertEqual(find(groups, "discrepan"), [[1]])
        self.assertEqual(len(groups), 1)
        self.assertEqual((primary, secondary), before)
        self.assertNotIn("山川", repr(groups))

    def test_unmatched_zones_are_not_silently_paired(self):
        primary, secondary = page("春", "夏", "秋"), page("春", "秋", positions=[0, 2])
        self.assertEqual(find(alertas(primary, secondary), "Solo el lector"), [[1]])
        self.assertEqual(find(alertas(secondary, primary), "omisión"), [[]])
        secondary["order"].reverse()
        self.assertEqual(find(alertas(primary, secondary), "distinto orden"), [[]])

    def test_omission_inside_the_same_box(self):
        a = page("山水", "一二", "水水", "空")
        b = page("山和水", "壹貳參", "水山川", " 空 ")
        groups = alertas(a, b)
        self.assertEqual(find(groups, "discrepan"), [[0, 1, 2]])
        self.assertEqual(find(groups, "omisión"), [[0]])

    def test_ambiguous_geometry_uses_text_not_greedy_box_matches(self):
        a = page("山水", "明月", positions=[1, 1])
        b = page("明月", "山川")
        a["order"].reverse()
        self.assertEqual(find(alertas(a, b), "segmentación u orden"), [[0]])

    def test_native_pages_keep_omissions_unlocated(self):
        a = page("壹", "贰", native=True)
        b = page("壹", "贰", "參", native=True)
        groups = alertas(a, b)
        self.assertEqual(find(groups, "omisión"), [[]])
        self.assertEqual(find(groups, "nativo"), [[]])
        self.assertFalse(find(groups, "Puntuación"))
        self.assertFalse(find(groups, "Orientación"))

    def test_refuses_mismatched_inputs_before_comparison(self):
        a = page("山水")
        for field in ("page_id", "source_sha256", "image"):
            with self.subTest(field=field):
                b = deepcopy(a)
                b[field] = {"sha256": "c" * 64} if field == "image" else "d" * 64
                with self.assertRaises(ValueError):
                    alertas(a, b)

    def test_empty_page_and_whitespace_boxes(self):
        self.assertEqual(find(alertas(page()), "sin detecciones"), [[]])
        a = page("山水", "", "　", "山 水", scores=[None, None, 0, 0.0])
        groups = alertas(a)
        self.assertEqual(find(groups, "repetido"), [[0, 3]])
        self.assertEqual(find(groups, "sin texto"), [[1, 2]])
        self.assertEqual(find(groups, "Puntuación"), [[3]])

    def test_record_hints_distinguish_ambiguous_tens(self):
        a = page("張捐式拾元", "李捐廿元", "123", "元旦", "貳拾圓")
        groups = alertas(a, perfil="chino_registros")
        self.assertEqual(find(groups, "nombre"), [[]])
        self.assertEqual(find(groups, "decena"), [[0]])
        self.assertEqual(find(groups, "cifras"), [[1, 2, 4]])
        self.assertEqual(find(alertas(a), "cifras"), [[1, 4]])

    def test_layout_and_handwriting_hints(self):
        a = page("山水", "line")
        self.assertEqual(find(alertas(a), "mixto"), [[]])
        self.assertEqual(find(alertas(a, perfil="chino_manuscrito"), "manuscrito"), [[]])
        a["layout"].update(profile="table")
        self.assertEqual(find(alertas(a), "nombre"), [[]])
        a["layout"].update(profile="vertical_rtl", reverse=[1])
        self.assertEqual(find(alertas(a), "título"), [[1]])

    def test_large_pages_bound_offset_maps_and_duplicate_search(self):
        a, b = page("山水", native=True), page("山水" * 34000, native=True)
        with patch("filex.alertas_chino.comparar", side_effect=AssertionError):
            self.assertEqual(find(alertas(a, b), "Cotejo omitido"), [[]])
            self.assertEqual(find(alertas(b, a), "extensa"), [[]])
