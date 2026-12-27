"""Offline tests with synthetic lines, polygons and image data."""

import hashlib
import json
import struct
import zlib
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bench.scripts import evidencia_chino as ev


def box(x):
    return [[x, 0], [x + 2, 0.5], [x + 2, 8], [x, 7]]


def sample(**changes):
    row = dict(text="A\nA\n B ", lines=3, chars=7, boxes=[box(0), box(4), box(8)],
               scores=[0, None, 0.7], text_vertical=" B \nA\nA")
    return {**row, **changes}


def convert(row, **kwargs):
    return ev.adapt(row, document_id="doc", page=2, run_id="run", **kwargs)


class Evidence(TestCase):
    def test_repeated_lines_survive_round_trip_and_review(self):
        row = sample()
        page = json.loads(json.dumps(convert(row, order=[1, 2, 0])))
        self.assertEqual([b["index"] for b in page["boxes"]], [0, 1, 2])
        self.assertEqual([b["polygon"] for b in page["boxes"]], row["boxes"])
        self.assertEqual([b["confidence"] for b in page["boxes"]], row["scores"])
        self.assertEqual(page["legacy_vertical"]["order"], [2, 1, 0])
        page["boxes"][0]["review"]["correction"] = "X"
        self.assertEqual(ev.render(page), "A\n B \nA")
        self.assertEqual(ev.render(page, original=True), row["text"])
        self.assertEqual(ev.render(page, legacy=True), row["text_vertical"])
        self.assertIsNone(page["boxes"][1]["review"]["correction"])
        row["boxes"][0][0][0] = 999
        self.assertEqual(page["boxes"][0]["polygon"], box(0))

    def test_legacy_reversal_is_separate_from_order(self):
        row = dict(text="甲乙\n X ", boxes=[[[0, 0], [12, 0], [12, 2], [0, 2]], box(3)],
                   text_vertical="乙甲\n X ")
        page = convert(row)
        self.assertEqual(ev.render(page), row["text"])
        self.assertEqual(page["legacy_vertical"]["reverse"], [0])
        self.assertEqual(ev.render(page, legacy=True), row["text_vertical"])

    def test_legacy_ties_match_the_current_reader(self):
        from filex.ocr_chino_pp import vertical

        lines = ["A", "A", "Z", "A"]
        boxes = [box(0), box(0), box(0), box(0)]
        boxes[1][2][1] = 6
        row = dict(text="\n".join(lines), boxes=boxes, text_vertical=vertical(lines, boxes))
        page = convert(row)
        self.assertEqual(page["legacy_vertical"]["order"], [1, 0, 3, 2])
        self.assertEqual(ev.render(page, legacy=True), row["text_vertical"])

    def test_unknowns_and_empty_lines(self):
        row = sample(text="\nA\n", chars=3, text_vertical=None)
        del row["scores"]
        page = convert(row)
        self.assertEqual(ev.render(page), "\nA\n")
        self.assertTrue(all(b["confidence"] is None for b in page["boxes"]))
        self.assertIsNone(page["image"]["sha256"])
        self.assertIsNone(page["image"]["image_to_source"])
        self.assertIsNone(page["engine"]["weights_sha256"]["det"])
        with self.assertRaises(ValueError):
            ev.render(page, legacy=True)
        empty = convert(dict(text="", lines=0, boxes=[], scores=[]))
        self.assertEqual(empty["order"], [])
        self.assertEqual(ev.render(empty), "")
        self.assertEqual(len(convert(dict(text="", boxes=[box(0)]))["boxes"]), 1)

    def test_partial_evidence(self):
        page = convert(dict(text="A", scores=None))
        self.assertIsNone(page["boxes"][0]["polygon"])
        self.assertEqual(ev.render(page), "A")
        page = convert(dict(boxes=[box(0)]))
        self.assertIsNone(page["boxes"][0]["literal"])
        with self.assertRaises(ValueError):
            ev.render(page)
        with self.assertRaises(ValueError):
            ev.render(convert(dict(boxes=[])))
        page = convert(sample(boxes=[box(0), None, box(8)]))
        self.assertIsNone(page["legacy_vertical"])
        self.assertIsNone(page["boxes"][1]["polygon"])

    def test_identity_and_provenance(self):
        transform = [[1, 0, 12], [0, 1, 5], [0, 0, 1]]
        row = sample(weights_sha256={"rec": "f" * 64}, sha256="a" * 64,
                     image_to_source=transform)
        page = convert(row)
        self.assertEqual(page["image"]["image_to_source"], transform)
        self.assertEqual(page["engine"]["weights_sha256"]["rec"], "f" * 64)
        self.assertEqual(page["image"]["sha256"], "a" * 64)
        self.assertEqual(page["page_id"], convert(row, order=[2, 1, 0])["page_id"])
        self.assertNotEqual(page["page_id"], ev.adapt(
            row, document_id="doc", page=3, run_id="run")["page_id"])
        self.assertEqual(page["run_id"], "run")

    def test_reject_misaligned_or_invalid_cache(self):
        for changes in (dict(text="A\nA", chars=3), dict(lines=4), dict(chars=5),
                        dict(boxes=[box(0)]), dict(scores=[]), dict(scores=[0, 1]),
                        dict(scores=[0, 1, 1, 0]), dict(scores=[True, 0, 0]),
                        dict(scores=[0, -0.1, 0]), dict(scores=[0, 1.2, 0]),
                        dict(scores=[0, float("nan"), 0]), dict(boxes=[[], [], []]),
                        dict(boxes=[box(0), box(2), box(float("inf"))]),
                        dict(text_vertical="A\nA\n B "), dict(complete=False),
                        dict(sha256="bad"), dict(weights_sha256={"det": 123}),
                        dict(image_to_source=[[1, 0], [0, 1]])):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                convert(sample(**changes))

    def test_reject_bad_indices_on_input_and_replay(self):
        for order in ([0, 0, 2], [0, 1], [-1, 0, 1], [1, 2, 3], [False, 1, 2], [0, 1.0, 2]):
            with self.subTest(order=order), self.assertRaises(ValueError):
                convert(sample(), order=order)
            page = convert(sample())
            page["order"] = order
            with self.assertRaises(ValueError):
                ev.render(page)
        page = convert(sample())
        page["boxes"][1]["index"] = 0
        with self.assertRaises(ValueError):
            ev.render(page)
        for key in ("order", "reverse"):
            page = convert(sample())
            page["legacy_vertical"][key] = [1, 1, 0]
            with self.assertRaises(ValueError):
                ev.render(page, legacy=True)


def png():
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload)))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 12, 8, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(13 * 8))) + chunk(b"IEND", b""))


class LocalOutput(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.enterContext(patch.object(ev, "ROOT", self.root))
        self.image = self.root / "secret.png"
        self.image.write_bytes(png())
        self.cache = self.root / "secret.json"
        self.row = sample(sample="secret", sha256=hashlib.sha256(png()).hexdigest())
        self.cache.write_text(json.dumps(self.row), encoding="utf8")
        self.args = [str(self.cache), "--image", str(self.image), "--document-id", "doc",
                     "--run-id", "run", "--page", "2"]

    def invoke(self, *args):
        log = StringIO()
        with redirect_stdout(log), redirect_stderr(log):
            code = ev.main([*self.args, *args])
        self.assertNotIn("secret", log.getvalue())
        self.assertNotIn(" B ", log.getvalue())
        return code

    def test_opt_in_and_no_clobber(self):
        self.assertEqual(self.invoke(), 0)
        out = self.root / ".filex-cache"
        self.assertFalse(out.exists())
        for _ in range(2):
            self.assertEqual(self.invoke("--save"), 0)
        paths = list(out.rglob("page.json"))
        self.assertEqual(len(paths), 2)
        self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())
        page = json.loads(paths[0].read_bytes())
        self.assertEqual(page["image"]["size_px"], [12, 8])
        self.assertEqual(paths[0].with_name("original.txt").read_bytes(), self.row["text"].encode())
        self.assertNotIn("secret", paths[0].read_text(encoding="utf8"))

    def test_fail_closed(self):
        self.image.write_bytes(png() + b"changed")
        self.assertNotEqual(self.invoke("--save"), 0)
        self.image.write_bytes(png())
        self.cache.write_text(json.dumps(dict(self.row, sample="wrong")), encoding="utf8")
        self.assertNotEqual(self.invoke("--save"), 0)
        self.cache.write_text("secret", encoding="utf8")
        self.assertNotEqual(self.invoke("--save"), 0)
        self.cache.write_text('{"text":"X",' + json.dumps(self.row)[1:], encoding="utf8")
        self.assertNotEqual(self.invoke("--save"), 0)
        self.assertFalse((self.root / ".filex-cache").exists())

    def test_null_fields_stay_unknown_on_disk(self):
        row = dict(self.row, scores=None, boxes=None)
        self.cache.write_text(json.dumps(row), encoding="utf8")
        self.assertEqual(self.invoke("--save"), 0)
        path, = (self.root / ".filex-cache").rglob("page.json")
        page = json.loads(path.read_bytes())
        self.assertTrue(all(b["confidence"] is None and b["polygon"] is None
                            for b in page["boxes"]))
        self.assertFalse(path.with_name("vertical.txt").exists())

    def test_redirected_cache_is_rejected(self):
        other = self.root / "elsewhere"
        with patch.object(Path, "resolve", return_value=other):
            self.assertNotEqual(self.invoke("--save"), 0)
        self.assertFalse(other.exists())
        self.assertEqual(list((self.root / ".filex-cache").iterdir()), [])
