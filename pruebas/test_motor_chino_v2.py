"""Offline V2 contract tests. No OCR models, network, or image libraries required."""

import json
import sys
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from filex import ocr_chino_v2 as engine


class SimulatedReader:
    text_score = 0.5

    def __init__(self):
        self.cache = None
        self.calls = []

    def attach(self, cache, *, orient):
        assert orient
        self.cache = cache

    def __call__(self, angle):
        self.calls.append(angle)
        if angle == 180:
            raise engine.capture.NoDetection()
        texts = ["大學之道在明明德", ""]
        scores = [0.92 if angle == 90 else 0.75, 0]
        boxes = [[[1, 1], [6, 1], [6, 9], [1, 9]], [[8, 1], [10, 1], [10, 9], [8, 9]]]
        self.cache.update(
            crops=["a", "b"],
            pre={
                "boxes": boxes,
                "scores": scores,
                "texts": texts,
                "status": ["kept", "empty"],
                "shapes": [[5, 8], [2, 8]],
                "natural": [],
                "classified_180": [],
                "threshold": self.text_score,
            },
        )
        return SimpleNamespace(txts=texts[:1], boxes=boxes[:1], scores=scores[:1])


def evidence(result, motor):
    assert motor == "v6"
    return {
        "text": "\n".join(result.txts),
        "lines": len(result.txts),
        "boxes": result.boxes or [],
        "scores": list(result.scores),
        "grid": None,
        "weights_sha256": {},
    }


class MotorV2(TestCase):
    def setUp(self):
        self.reader = SimulatedReader()
        self.load = self.enterContext(
            patch.object(
                engine.pp,
                "_crear_lector",
                return_value=(self.reader, {"proveedor": "CPUExecutionProvider"}),
            )
        )
        self.enterContext(
            patch.object(
                engine.capture,
                "attach",
                side_effect=lambda e, *a, **kw: e.attach(*a, **kw),
            )
        )
        self.enterContext(patch.object(engine.pp, "_evidencia", side_effect=evidence))
        self.enterContext(
            patch.object(
                engine,
                "_input",
                return_value=(SimpleNamespace(shape=(12, 20, 3)), "a" * 64),
            )
        )
        np = SimpleNamespace(
            rot90=lambda src, k: -k * 90, ascontiguousarray=lambda x: x
        )
        self.enterContext(patch.dict(sys.modules, {"numpy": np}))
        self.medium = self.enterContext(
            patch.object(engine.retry, "medium_engine", return_value=object())
        )

    def test_bad_options_rejected_before_loading(self):
        for args in [
            ("v6", "0", "cpu"),
            ("rapido", "360", "cpu"),
            ("libro", "auto", "auto"),
            ("medio", 0, "cuda"),
        ]:
            with self.assertRaises(ValueError):
                engine.cargar(*args)
        self.load.assert_not_called()

    def test_rotation_reprojects_to_input_and_reuses_one_pipeline(self):
        read, _ = engine.cargar("libro", "auto", "cpu")
        result = read("unused", evidencia=True)
        detail = result["v2"]
        self.assertEqual(detail["rotation_clockwise"], 90)
        self.assertEqual(result["boxes"][0][0], [1, 10])
        self.assertEqual(detail["small"]["boxes"][0][0], [1, 1])
        self.assertEqual(detail["source_indices"], [0])
        self.assertEqual(detail["input_hw"], [12, 20])
        self.assertIsNone(detail["rotation_scores"]["180"])
        self.assertEqual(self.reader.calls, [0, 90, 180, 270])
        self.assertEqual(self.reader.cache, {})
        self.assertEqual(read("unused"), result["text"])
        self.load.assert_called_once_with("v6", "cpu")
        self.medium.assert_not_called()
        json.dumps(result, allow_nan=False)

    def test_manual_angle_and_blank_page(self):
        read, _ = engine.cargar("rapido", "180", "cpu")
        data = read("unused", evidencia=True)
        self.assertEqual(self.reader.calls, [180])
        self.assertEqual(data["lines"], 0)
        self.assertEqual(data["v2"]["order"], [])
        self.assertEqual(data["v2"]["rotation_clockwise"], 180)

    def test_second_pass_preserves_small_and_crops(self):
        read, _ = engine.cargar("libro-medio", "90", "cpu")
        with patch.object(
            engine.retry, "infer", return_value=[("天地玄黃宇宙洪荒", 0.98)]
        ) as second:
            data = read("unused", evidencia=True)
            read("second")
        self.medium.assert_called_once_with(self.reader, "cpu")
        self.assertEqual(second.call_count, 2)
        self.assertEqual(second.call_args.args[1], ["b"])
        self.assertEqual(data["lines"], 2)
        self.assertEqual(data["text"], "大學之道在明明德\n天地玄黃宇宙洪荒")
        self.assertEqual(data["v2"]["small"]["texts"][1], "")
        self.assertEqual(data["v2"]["recovered"], [1])
        self.assertEqual(data["v2"]["medium"]["provider"], "CPUExecutionProvider")
        self.assertEqual(
            data["v2"]["medium"]["weight_sha256"], engine.retry.MEDIUM_SHA256
        )
        self.assertEqual(self.reader.cache, {})

    def test_invalid_filtering_fails_without_leaking_cache(self):
        read, _ = engine.cargar("rapido", "0", "cpu")
        with (
            patch.object(
                engine.pp,
                "_evidencia",
                side_effect=lambda r, m: dict(evidence(r, m), text="wrong"),
            ),
            self.assertRaisesRegex(ValueError, "crop indices"),
        ):
            read("unused")
        self.assertEqual(self.reader.cache, {})

    def test_inference_errors_not_treated_as_blank(self):
        read, _ = engine.cargar("rapido", "auto", "cpu")
        with (
            patch.object(engine.pp, "_evidencia", side_effect=RuntimeError("failed")),
            self.assertRaisesRegex(RuntimeError, "failed"),
        ):
            read("unused")
        self.assertEqual(self.reader.cache, {})
