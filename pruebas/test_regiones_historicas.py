"""Synthetic historical layouts. No model weights or real documents needed."""

from importlib.util import find_spec
import json
import unittest

from filex.regiones import MAX_REGIONES, detectar


@unittest.skipUnless(find_spec("cv2") and find_spec("numpy"), "requires the RapidOCR worker")
class RegionesHistoricas(unittest.TestCase):
    @staticmethod
    def sheet(h=400, w=600):
        import numpy as np
        return np.full((h, w, 3), 255, np.uint8)

    def test_preserves_empty_cells_and_marginal_ink(self):
        page = self.sheet()
        for x in (70, 200, 410, 550):
            page[60:331, x] = 0
        for y in (60, 190, 330):
            page[y, 70:551] = 0
        page[100:110, 235:250] = 20
        page[380:385, 5:25] = 230
        original = page.copy()
        regions = detectar(page, "tabla_historica")
        self.assertTrue((page == original).all())
        self.assertEqual(regions, json.loads(json.dumps(regions)))
        cells = [r for r in regions if r["tipo"] == "celda"]
        self.assertEqual([(c["fila"], c["columna"]) for c in cells],
                         [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3)])
        self.assertEqual([c["tinta"] for c in cells], [False, True, False, False, False, False])
        self.assertEqual(cells[1]["bbox"], [200, 60, 410, 190])
        self.assertEqual(regions[-1]["tipo"], "margen")
        self.assertEqual(regions[-1]["bbox"][3], 400)

    def test_register_signature_candidates_without_recognized_characters(self):
        page = self.sheet(610, 1000)
        for x in (85, 245, 363, 421, 496, 593, 688, 741, 805):
            page[:, x] = (40, 40, 200)
        for y in (98, 129, 303, 487):
            page[y, :] = (40, 40, 200)
        for step in range(50):
            page[240+step:243+step, 815+step:818+step] = 0
        regions = detectar(page, "registro_historico")
        self.assertEqual(sum(r["tipo"] == "retrato" for r in regions), 2)
        first, second = [r for r in regions if r["tipo"] == "firma"]
        self.assertAlmostEqual(first["giro"], 45, delta=2)
        self.assertTrue(first["tinta"])
        self.assertFalse(second["tinta"])
        self.assertEqual(second["bbox"], [640, 487, 1000, 610])
        self.assertIn("revisar_firma", second["alertas"])
        page[:, 245] = 255
        partial = detectar(page, "formulario_historico")
        self.assertFalse(any(r["tipo"] == "retrato" for r in partial))

    def test_tall_strip_is_not_vertical_text_by_default(self):
        page = self.sheet(500, 160)
        for y in (40, 210, 390):
            page[y:y+10, 20:30] = 0
            page[y:y+10, 110:120] = 0
        rows = detectar(page, "documento_mixto")
        self.assertEqual([r["fila"] for r in rows], [1, 2, 3])
        boxes = [{"bbox": [x, 40, x+10, 400], "texto": "甲乙"} for x in (20, 110)]
        columns = detectar(page, "documento_mixto", cajas=boxes)
        self.assertEqual([r["columna"] for r in columns], [1, 2])
        self.assertGreater(columns[0]["bbox"][0], columns[1]["bbox"][0])

    def test_diagonal_card_requires_both_frame_and_diagonal(self):
        import cv2
        page = self.sheet(660, 480)
        cv2.rectangle(page, (130, 360), (340, 585), (50, 50, 50), 3)
        self.assertFalse(any(r["tipo"] == "firma" for r in detectar(page, "historico_auto")))
        cv2.line(page, (115, 305), (275, 75), (20, 20, 20), 2)
        regions = detectar(page, "historico_auto")
        sign, = [r for r in regions if r["tipo"] == "firma"]
        self.assertIn("revisar_firma", sign["alertas"])
        self.assertAlmostEqual(sign["giro"], -55, delta=3)
        self.assertLess(sign["bbox"][1], 75)
        self.assertGreater(sign["bbox"][3], 305)

    def test_dense_grid_keeps_last_row(self):
        page = self.sheet(600, 800)
        for x in range(40, 761, 30):
            page[50:551, x] = 0
        for y in range(50, 551, 25):
            page[y, 40:761] = 0
        rows = [r for r in detectar(page, "tabla_historica") if r["tipo"] == "renglon"]
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[-1]["bbox"], [40, 525, 760, 550])
        self.assertIn("tabla_densa_por_filas", rows[-1]["alertas"])

    def test_diagonal_and_horizontal_rules_without_frame(self):
        import cv2
        page = self.sheet(640, 480)
        for y in range(340, 603, 32):
            cv2.line(page, (115, y), (335, y), (30, 30, 30), 2)
        cv2.line(page, (115, 305), (275, 75), (20, 20, 20), 2)
        self.assertFalse(any(r["tipo"] == "firma" for r in detectar(page, "historico_auto")))

    def test_portrait_frame_with_slight_common_slant(self):
        import cv2
        import numpy as np
        page = self.sheet(665, 487)
        frame = np.array([[115, 370], [308, 373], [301, 598], [108, 595]], np.int32)
        cv2.polylines(page, [frame], True, (55, 55, 55), 2)
        cv2.line(page, (145, 318), (320, 76), (35, 35, 35), 2)
        self.assertEqual(sum(r["tipo"] == "firma" for r in detectar(page, "formulario_historico")), 1)

    def test_short_table_at_top_of_page(self):
        page = self.sheet(1000, 800)
        for x in range(40, 761, 120):
            page[50:151, x] = 0
        for y in range(50, 151, 25):
            page[y, 40:761] = 0
        cells = [r for r in detectar(page, "tabla_historica") if r["tipo"] == "celda"]
        self.assertEqual(len(cells), 24)
        self.assertEqual(cells[-1]["bbox"], [640, 125, 760, 150])

    def test_passport_register_has_portraits_at_right(self):
        page = self.sheet(600, 1000)
        for x in (95,215,276,302,342,394,463,521,585,639,698,747,812):
            page[100:464, x] = (60, 60, 150)
        for y in (105,130,290,463):
            page[y, :] = (60, 60, 150)
        regions = detectar(page, "formulario_historico")
        portraits = [r for r in regions if r["tipo"] == "retrato"]
        self.assertEqual([r["bbox"] for r in portraits], [[747,130,812,290], [747,290,812,463]])
        self.assertEqual([r["campo"] for r in regions if "campo" in r], ["retrato", "retrato"])
        self.assertFalse(any(r["tipo"] == "firma" for r in regions))

    def test_single_handwriting_strip_has_no_overlapping_footer(self):
        page = self.sheet(60, 392)
        for y in range(60):
            page[y, 10+y:18+y] = 0
        row, = detectar(page, "manuscrito_latino")
        self.assertEqual(row["tipo"], "renglon")
        self.assertEqual(row["bbox"], [0, 0, 392, 60])

    def test_tall_strip_with_uncertain_bands_is_not_one_line(self):
        page = self.sheet(600, 180)
        page[:, 2:4] = 0
        page[20::25, :] = 0
        zone, = detectar(page, "manuscrito_latino")
        self.assertEqual(zone["tipo"], "texto")
        self.assertIn("segmentacion_incierta", zone["alertas"])
        self.assertIn("revisar_pauta", zone["alertas"])

    def test_original_coordinates_and_bounds(self):
        page = self.sheet(500, 4000)
        page[180:220, 3300:3330] = 0
        region, = detectar(page, "manuscrito_latino")
        x0, y0, x1, y1 = region["bbox"]
        self.assertTrue(0 <= x0 <= 3300 < 3329 < x1 <= 4000)
        self.assertTrue(0 <= y0 <= 180 < 219 < y1 <= 500)

    def test_truncation_is_explicit(self):
        page = self.sheet(1800, 110)
        page[::5, 10:20] = 0
        regions = detectar(page, "manuscrito_latino")
        self.assertEqual(len(regions), MAX_REGIONES)
        self.assertEqual(len(set(r["id"] for r in regions)), MAX_REGIONES)
        self.assertIn("regiones_truncadas", regions[-1]["alertas"])

    def test_blank_keeps_context_without_asserting_absence(self):
        region, = detectar(self.sheet(), "historico_auto")
        self.assertFalse(region["tinta"])
        self.assertIn("revisar_original", region["alertas"])
        with self.assertRaises(ValueError):
            detectar(self.sheet(), "desconocido")
        with self.assertRaises(ValueError):
            detectar(self.sheet()[:, :, 0], "historico_auto")
