"""Synthetic, offline review and selective reread checks."""

import hashlib
import json
import struct
import zlib
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from importlib.util import find_spec
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import Mock, patch

from bench.scripts import evidencia_chino as ev
from bench.scripts import revision_chino as rev

INJECTION = "</script><img src=x onerror=alert(1)>"
ALT = dict(literal="乙", source="pilot", confidence=None)


def image(level=40):
    def chunk(name, payload):
        return (struct.pack(">I", len(payload)) + name + payload
                + struct.pack(">I", zlib.crc32(name + payload)))

    pixels = (b"\0" + bytes([level]) * 8 + bytes([220]) * 8) * 24
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 24, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def evidence(png):
    boxes = [[[-1, 3], [5.2, 3], [6, 25], [0, 23]],
             [[10, 3], [15, 3], [15, 23], [10, 23]], None]
    row = dict(sha256=hashlib.sha256(png).hexdigest(), text="甲\n甲\n" + INJECTION,
               boxes=boxes, scores=[None, 0, 1])
    return ev.adapt(row, document_id="doc", page=1, run_id="reader")


def sidecar(page, indices):
    issue = dict(indices=indices, kind="disagreement", reason=INJECTION,
                 status="unreviewed", alternatives=[dict(ALT)])
    return dict(schema=rev.ALERTS, page_id=page["page_id"], run_id=page["run_id"],
                image_sha256=page["image"]["sha256"], alerts=[issue])


def decision(index, status, correction=None):
    return dict(index=index, status=status, correction=correction,
                at="2026-01-01T12:00:00.000Z", reviewer="test", reason="fixture")


def snapshot(page, png, *decisions):
    return dict(schema=rev.REVIEW, **rev.prepare(page, png)["binding"],
                revision_id="f" * 32, parent_id=None, decisions=list(decisions))


class Review(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.enterContext(patch.object(rev, "ROOT", self.root))
        self.png = image()
        self.page = evidence(self.png)
        self.alert = sidecar(self.page, [0, 1])
        self.review = snapshot(self.page, self.png, decision(0, "corrected", "丙"))

    def test_order_crop_and_unlocated_alternative(self):
        before = deepcopy(self.page)
        self.assertEqual(rev.prepare(self.page, self.png)["pending"], [])
        loose = sidecar(self.page, [])
        view = rev.prepare(self.page, self.png, [loose, self.alert], self.review)
        self.assertEqual(view["columns"], [1, 0, 2])
        self.assertEqual(view["order"], [0, 1, 2])
        self.assertEqual(view["rects"], [[0, 3, 6, 24], [10, 3, 15, 23], None])
        self.assertEqual(view["alerts"], loose["alerts"] + self.alert["alerts"])
        self.assertEqual(view["pending"], [1])
        self.assertEqual(view["boxes"][0]["literal"], view["boxes"][1]["literal"])
        self.assertIsNone(view["boxes"][0]["confidence"])
        self.assertEqual(self.page, before)

    def test_no_crop_for_unplaced_or_outside(self):
        self.page["boxes"][1]["polygon"] = [[30, 0], [40, 0], [40, 24], [30, 24]]
        alerts = [sidecar(self.page, [1, 2]), sidecar(self.page, [])]
        self.assertEqual(rev.prepare(self.page, self.png, alerts)["pending"], [])

    def test_alert_validation(self):
        for field in ("schema", "image_sha256", "run_id", "page_id"):
            with self.assertRaises(ValueError):
                rev.prepare(self.page, self.png, [{**self.alert, field: "wrong"}])
        for change in ([dict(indices=ids) for ids in ([0, 0], [-1], [3], [True], [0.0], None)]
                       + [dict(status="accepted"), dict(details=[]), dict(reason="")]
                       + [dict(alternatives=[dict(ALT, confidence=v)])
                          for v in (False, -0.1, 2, float("nan"))]):
            bad = deepcopy(self.alert)
            bad["alerts"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                rev.prepare(self.page, self.png, [self.alert, bad])

    def test_reject_mismatched_image_or_evidence(self):
        with self.assertRaises(ValueError):
            rev.prepare(self.page, image(25))
        wrong = dict(self.page, image=dict(self.page["image"], size_px=[24, 16]))
        with self.assertRaises(ValueError):
            rev.prepare(wrong, self.png)
        for key, value in (("literal", "new"), ("index", True), ("polygon", [[0, 0]] * 4)):
            page = deepcopy(self.page)
            page["boxes"][1][key] = value
            with self.assertRaises(ValueError):
                rev.prepare(page, self.png, review=self.review)

    def test_review_validation(self):
        for field in ("schema", "image_sha256", "run_id", "page_id", "revision_id", "evidence_sha256"):
            with self.assertRaises(ValueError):
                rev.prepare(self.page, self.png, review={**self.review, field: "../bad"})
        d = self.review["decisions"][0]
        for changes in ([d, d], [dict(d, index=-1)], [dict(d, index=False)], [dict(d, index=3)],
                        [dict(d, reviewer=" ")], [dict(d, reason=None)], [dict(d, at="bad")],
                        [dict(d, status="accepted")], [dict(d, correction="")]):
            with self.assertRaises(ValueError):
                rev.prepare(self.page, self.png, review=dict(self.review, decisions=changes))

    def test_safe_html_and_separate_revisions(self):
        one = rev.save(self.page, self.png, [self.alert], self.review)
        previous = (one / "imported.json").read_bytes()
        later = dict(self.review, revision_id="e" * 32, parent_id=self.review["revision_id"],
                     decisions=[decision(0, "doubtful")])
        two = rev.save(self.page, self.png, review=later)
        self.assertNotEqual(one, two)
        self.assertEqual((one / "imported.json").read_bytes(), previous)
        self.assertEqual(json.loads((two / "imported.json").read_bytes()), later)
        html = (one / "index.html").read_text(encoding="utf-8")
        self.assertNotIn(INJECTION, html)
        self.assertNotIn("innerHTML", html)
        self.assertIn("default-src 'none'", html)
        data = json.loads(html.split('type="application/json">')[1].split("</script>")[0])
        self.assertEqual(data["boxes"], self.page["boxes"])
        self.assertEqual(data["parent_id"], self.review["revision_id"])
        self.assertEqual(data["decisions"], self.review["decisions"])

    def test_cli_and_opaque_failure(self):
        image_path = self.root / "page.png"
        image_path.write_bytes(self.png)
        args = []
        for name, value in (("page", self.page), ("alerts", self.alert),
                            ("loose", sidecar(self.page, [])), ("review", self.review)):
            path = self.root / (name + ".json")
            path.write_text(json.dumps(value), encoding="utf-8")
            if name == "page":
                args.extend([str(path), str(image_path)])
            else:
                args.extend(["--review" if name == "review" else "--alerts", str(path)])
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(rev.main(args), 0)
            self.assertTrue((self.root / out.getvalue().strip()).is_file())
            path.write_bytes(b'{"decisions":[],"decisions":[]}')
            self.assertEqual(rev.main(args), 1)
            path.write_bytes(b'null')
            self.assertEqual(rev.main(args), 1)
        self.assertNotIn(str(self.root), err.getvalue())
        self.assertEqual(len(list((self.root / ".filex-cache").iterdir())), 1)

    def test_redirected_cache(self):
        with patch.object(Path, "resolve", return_value=self.root):
            with self.assertRaises(ValueError):
                rev.save(self.page, self.png)

    def test_no_reader_for_accepted_or_corrected(self):
        self.review["decisions"].append(decision(1, "accepted"))
        reader = Mock()
        output = rev.reread(self.page, self.png, [self.alert], self.review, reader=reader,
                            model_sha256="a" * 64, config={})
        reader.assert_not_called()
        self.assertEqual(output["alerts"], [])
        self.assertFalse((self.root / ".filex-cache").exists())

    def test_validate_before_reading_and_deduplicate_regions(self):
        alerts = [self.alert, sidecar(self.page, [1]), sidecar(self.page, [])]
        self.assertEqual(rev.prepare(self.page, self.png, alerts)["pending"], [1, 0])
        reader = Mock()
        for digest in (None, "x" * 64, "../file"):
            with self.assertRaises(ValueError):
                rev.reread(self.page, self.png, alerts, reader=reader, model_sha256=digest, config={})
        alerts.append(sidecar(self.page, [-1]))
        with self.assertRaises(ValueError):
            rev.reread(self.page, self.png, alerts, reader=reader, model_sha256="a" * 64, config={})
        reader.assert_not_called()
        self.assertFalse((self.root / ".filex-cache").exists())

    @skipUnless(find_spec("PIL"), "Pillow needed for pixel crops")
    def test_reader_reuse_and_invalidation(self):
        reader = Mock(return_value=ALT)
        self.review["decisions"].append(decision(1, "doubtful"))

        def run(png=self.png, model="a", config=None, page=None):
            page = page or evidence(png)
            review = snapshot(page, png, *self.review["decisions"])
            output = rev.reread(page, png, [sidecar(page, [0])], review, reader=reader,
                                model_sha256=model * 64, config=config or {})
            self.assertEqual(rev.prepare(page, png, [output])["pending"], [1])
            return output["alerts"][0]["details"]["cache_hit"]

        self.assertFalse(run())
        crop, _ = reader.call_args.args
        self.assertEqual(crop.size, (5, 20))
        self.assertEqual(crop.getpixel((0, 0)), (220, 220, 220))
        self.assertTrue(run())
        self.assertFalse(run(model="b"))
        self.assertFalse(run(config={"rotation": 90}))
        self.assertFalse(run(png=image(0)))
        page = deepcopy(self.page)
        page["boxes"][1]["polygon"][0][0] += .25
        self.assertFalse(run(page=page))
        self.assertEqual(reader.call_count, 5)
        for cache in (self.root / ".filex-cache").glob("reread-*.json"):
            record = json.loads(cache.read_bytes())
            record["alternative"]["literal"] = "changed"
            cache.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(ValueError):
            run()
