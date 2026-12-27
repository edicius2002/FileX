"""Synthetic evidence for the offline handwriting pilot."""

import io
import json
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch

from bench.scripts import manuscritos_chino as pilot

try:
    from PIL import Image
except ImportError:
    Image = None


def box(x, y):
    return [[x, y], [x + 2, y], [x + 2, y + 2], [x, y + 2]]


VIEW = dict(rect=(0, 0, 30, 40), to_upright=0, sha256="a" * 64,
            sample="test", targets=["C1", "C2", "C3"])
SLOTS = dict(C1=(18, 0, 30, 40), C2=(10, 0, 20, 40), C3=(0, 0, 10, 40))


def replay(**kwargs):
    row = dict(text="A\nA\n B ", boxes=[box(23, 10), box(23, 1), box(18, 2)],
               sample="test", variant="v6-small", provider="cpu", sha256=VIEW["sha256"])
    return pilot.audit({**row, **kwargs}, VIEW, SLOTS, "b" * 64)


class ReadingTests(TestCase):
    def test_runs_are_distinct_from_surplus_lines(self):
        self.assertEqual(pilot.stats(" A \nA\n\n B\nA"),
                         dict(lines=4, duplicates=2, longest=2, nonspace=4))
        self.assertEqual(pilot.stats(" \n")["longest"], 0)

    def test_ambiguous_centres_do_not_count_as_misses_or_hits(self):
        result = replay()
        self.assertEqual(result["covered"], ["C1"])
        self.assertEqual(result["missed"], ["C3"])
        self.assertEqual(result["candidates"], {2: ["C1", "C2"]})
        self.assertEqual(result["groups"]["ambiguous"], [2])
        self.assertEqual(result["groups"]["C1"], [1, 0])
        self.assertEqual(result["order"], [0, 1, 2])
        self.assertEqual(result["literal"], "A\nA\n B ")
        self.assertEqual(result["boxes"][2]["polygon"], box(18, 2))
        self.assertIsNone(result["boxes"][2]["confidence"])
        self.assertIsNone(result["truncated"])

    def test_empty_local_result_has_measurable_misses(self):
        result = replay(text="", boxes=[], lines=0)
        self.assertEqual(result["missed"], VIEW["targets"])
        self.assertEqual(result["covered"], [])

    def test_projection_respects_crop_and_rotation(self):
        view = dict(rect=(10, 5, 20, 35), to_upright=90, targets=["C2"])
        self.assertEqual(pilot.project((30, 0), view), (10, 5))
        self.assertEqual(pilot.project((0, 10), view), (20, 35))
        groups = pilot.assign([dict(index=8, polygon=box(3, 2))], view, SLOTS)
        self.assertEqual(groups["groups"]["C2"], [8])
        self.assertEqual(groups["missed"], [])

    def test_text_only_has_no_spatial_claims(self):
        row = dict(sample="test", sha256=VIEW["sha256"], text="x\nx\nx",
                   model="reader", device="cpu", truncated=True)
        result = pilot.audit(row, VIEW, SLOTS, "b" * 64)
        self.assertTrue(result["truncated"])
        self.assertEqual(result["duplicates"], 2)
        for field in ("boxes", "order", "groups", "covered", "missed"):
            self.assertIsNone(result[field])

    def test_reject_stale_partial_and_inconsistent(self):
        for changes in (dict(sha256="c" * 64), dict(complete=False), dict(scores=[1]),
                        dict(text_vertical="bad"), dict(variant="other"), dict(boxes=[None] * 3),
                        dict(ms=-1), dict(truncated="false")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                replay(**changes)

    def test_region_bounds(self):
        for rect in ((0, 0, 0, 1), (0, 0, 2, 3), (-1, 0, 1, 1), (1.1, 0, 2, 1)):
            with self.assertRaises(ValueError):
                pilot.rectangle(rect, (2, 2))

    def test_cut_windows_are_separate_from_detection_misses(self):
        self.assertEqual(pilot.clipped((5, 2, 9, 7), (4, 1, 8, 9)), ["left", "top", "bottom"])
        self.assertEqual(pilot.clipped((0, 0, 9, 9), (2, 1, 8, 9)), [])
        with self.assertRaises(ValueError):
            pilot.clipped((1, 0, 9, 9), (0, 0, 1, 2))

    def test_compare_shared_columns_without_rewriting(self):
        first = replay(text="A\nB\nC")
        second = replay(text="AB", boxes=[box(21, 0)])
        self.assertEqual(pilot.compare(first, second)["reversed_only"], ["C1"])
        self.assertEqual(first["literal"], "A\nB\nC")
        self.assertEqual(pilot.compare(first, first)["equal"], ["C1"])
        self.assertEqual(pilot.compare(first, replay())["changed"], ["C1"])
        self.assertEqual(pilot.compare(first, replay(text="", boxes=[]))["equal"], [])


@skipUnless(Image, "Pillow required for pixel controls")
class PixelTests(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.page = Image.frombytes("RGB", (9, 7), bytes(range(189)))
        self.page.save(self.folder / "demo.png", dpi=(72, 72))
        self.spec = dict(original=str(self.folder / "source.png"), sample="demo",
                         columns=[[2, 1, 5, 6]], edges=[["top"]], latin=[5, 1, 7, 8],
                         tab=[0, 0, 2, 1])
        self.page.save(self.spec["original"])

    def prepare(self, angle):
        crop = self.page.rotate(angle, expand=True).crop((2, 1, 5, 6))
        crop.save(self.folder / "demo_ZH.png")
        return pilot.family(self.spec, self.folder, angle == 90)

    def test_both_orientation_pairs_are_lossless(self):
        _, views = self.prepare(90)
        for a, b in (("demo", "demo_90"), ("demo_ZH0", "demo_ZH"), ("demo_latin0", "demo_latin90")):
            left, right = [Image.open(io.BytesIO(views[k]["data"])) for k in (a, b)]
            self.assertEqual(left.rotate(90, expand=True).tobytes(), right.tobytes())
        self.assertEqual(views["demo_ZH"]["rect"], (2, 1, 5, 6))

    def test_fragment_keeps_cut_flags_and_extra_region(self):
        family, views = self.prepare(0)
        self.assertEqual(family["cut_risk"], [["top"]])
        self.assertEqual(views["demo_C1"]["targets"], ["C1"])
        self.assertEqual(views["demo_tab"]["ccw"], 0)
        self.assertEqual(views["demo_ZH"]["targets"], ["C1"])
        self.assertNotIn("demo_90", views)

    def test_reject_changed_source_or_corner_of_crop(self):
        self.prepare(0)
        crop = self.page.crop((2, 1, 5, 6))
        crop.putpixel((0, 0), (0, 0, 0))
        with self.assertRaises(ValueError):
            pilot.locate(self.page, crop)
        self.page.rotate(180).save(self.spec["original"])
        with self.assertRaises(ValueError):
            self.prepare(0)

    def test_reject_ambiguous_or_wrong_orientation(self):
        blank = Image.new("RGB", (8, 8))
        with self.assertRaises(ValueError):
            pilot.locate(blank, blank.crop((0, 0, 3, 3)))
        with self.assertRaises(ValueError):
            self.prepare(180)

    def test_private_replay_and_duplicate_guard(self):
        self.prepare(90)
        self.page.save(self.folder / "fragment.png")
        self.page.crop((2, 1, 5, 6)).save(self.folder / "fragment_ZH.png")
        layout = self.folder / "layout.json"
        layout.write_text(json.dumps(dict(mixed=self.spec, fragment=dict(self.spec, sample="fragment"))))
        sample = self.folder / "fragment.png"
        row = self.folder / "row.json"
        row.write_text(json.dumps(dict(sample="fragment", model="test", device="cpu",
                                       text="PRIVATE", sha256=pilot.digest(sample.read_bytes()))))
        args = ["--layout", str(layout), "--samples", str(self.folder), "--export", str(row)]
        cache = self.folder / "local"
        with patch.object(pilot, "CACHE", cache), redirect_stdout(io.StringIO()) as output:
            pilot.main(args)
            with self.assertRaises(ValueError):
                pilot.main(args + [str(row)])
        self.assertNotIn("PRIVATE", output.getvalue())
        target = cache / output.getvalue().strip()
        report = json.loads((target / "report.json").read_bytes())
        self.assertEqual(report["runs"][0]["literal"], "PRIVATE")
        for name, view in report["views"].items():
            self.assertEqual(view["sha256"], pilot.digest((target / (name + ".png")).read_bytes()))
