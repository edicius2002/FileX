"""Synthetic whole-yuan, association and exact arithmetic controls."""

import base64
import hashlib
import json
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bench.scripts.evidencia_chino import adapt
from bench.scripts.importes_chino import analyze, interpret, main
from bench.scripts.orden_chino_columnas import orden_columnas


def page(*lines):
    # Place the first source box on the left, making order differ from identity.
    boxes = [[[x, 0], [x + 6, 0], [x + 6, 30], [x, 30]]
             for x in range(0, 12 * len(lines), 12)]
    row = dict(text="\n".join(lines), boxes=boxes, sha256="a" * 64)
    return adapt(row, document_id="demo", page=4, run_id="trial", order=orden_columnas(boxes))


def section(first, last, **kwargs):
    return dict(first=first, last=last, source="manual fixture", form="marked") | kwargs


def target(value, **kwargs):
    return dict(expected=value, source="manual control", **kwargs)


def check(p, scope):
    report, sidecar = analyze(p, [scope], enabled=True)
    return report[0]["entries"], sidecar["alerts"][-1]["details"]


class Numerals(TestCase):
    def test_variants_and_zeros(self):
        for token, value in [
            ("零元", 0), ("〇圆", 0), ("兩元", 2), ("弍拾圓整", 20), ("貮拾元正", 20),
            ("贰佰叁拾肆元", 234), ("陸仟零捌拾柒元", 6087), ("六千〇九元", 6009),
            ("貳仟參百零壹圓", 2301), ("拾元", 10), ("十二元", 12), ("廿元", 20),
            ("卅五元", 35), ("卌玖元", 49), ("壱佰伍十陆元", 156),
        ]:
            with self.subTest(token=token):
                result = interpret(token)
                self.assertEqual(result["literal"], token)
                self.assertEqual(result["state"], "proposal")
                self.assertEqual(result["value"], value)
                self.assertIsNone(result["confidence"])

    def test_no_partial_or_decimal_recovery(self):
        for token in [None, "", "元", "玖", "十拾元", "百元", "壹佰貳元", "壹佰零拾元",
                      "七零元", "零伍元", "零零元", "三十零一元", "十佰元", "卅拾元",
                      "肆元三角", "六萬元", "式元", "甲式拾元", "玖式拾元", "1元", "柒 元"]:
            with self.subTest(token=token):
                self.assertEqual(interpret(token)["state"], "abstained")
                self.assertIsNone(interpret(token)["value"])

    def test_uncertain_glyph_is_never_a_digit(self):
        for literal in ("式拾", "式拾元", "式拾圓正"):
            result = interpret(literal)
            self.assertEqual(result["state"], "ambiguous")
            self.assertIsNone(result["value"])
            self.assertEqual(result["literal"], literal)


class Associations(TestCase):
    def test_suffix_must_not_hide_large_units_or_fractions(self):
        p = page("甲壹萬伍仟元", "乙3十元", "丙七角九元", "丁?八元")
        report, _ = analyze(p, [section(3, 0, form="suffix")], enabled=True)
        self.assertTrue(all(e["state"] == "abstained" for e in report[0]["entries"]))

    def test_disjoint_ordered_spans_and_literal_default(self):
        p = page("丙捐九元", "外", "乙元三元", "甲七元")
        original = deepcopy(p)
        scopes = [section(3, 2, form="suffix"), section(0, 0)]
        report, sidecar = analyze(p, scopes)
        self.assertEqual(sidecar["alerts"], [])
        self.assertEqual([r["index"] for r in report[0]["entries"]], [3, 2])
        self.assertEqual(report[0]["entries"][1]["literal"], "三元")
        self.assertEqual(report[0]["entries"][1]["label_span"], [0, 2])
        self.assertIsNone(report[0]["entries"][1]["value"])
        report, _ = analyze(p, scopes, enabled=True)
        self.assertEqual(report[1]["entries"][0]["amount_span"], [2, 4])
        self.assertEqual(report[1]["entries"][0]["value"], 9)
        self.assertEqual(p, original)

    def test_abstain_on_split_merged_total_or_unplaced(self):
        p = page("甲", "捐七元", "丙捐九元丁捐七元", "合計九元", "甲七元乙九元",
                 "乙捐七元", "丙捐?九元", "丁捐七元")
        p["boxes"][5]["polygon"] = None
        p["boxes"][7]["literal"] = None
        sections = [section(2, 0), section(4, 3, form="suffix"), section(7, 5)]
        report, alerts = analyze(p, sections, enabled=True)
        self.assertEqual(len(alerts["alerts"]), 8)
        for scope in report:
            for item in scope["entries"]:
                self.assertEqual(item["state"], "abstained")
                self.assertIsNone(item["value"])

    def test_bad_boundaries_and_unjustified_override(self):
        p = page("甲捐九元", "乙捐七元")
        for scopes in [[section(0, 1)], [section(1, 0), section(0, 0)], [section(2, 1)],
                       [section(1, 0, source="")], [section(1, 0, form="auto")],
                       [section(1, 0, proposals={"1": dict(values=[3], source="guess")})]]:
            with self.assertRaises(ValueError):
                analyze(p, scopes, enabled=True)

    def test_sidecar_and_locality(self):
        p = page("甲捐式拾元", "乙捐式拾元")
        p["boxes"][1]["confidence"] = 0.9
        scope = section(1, 0, proposals={"1": dict(values=[20], source="manual reading")},
                        total=target(40))
        _, sidecar = analyze(p, [scope], enabled=True)
        self.assertEqual(json.loads(json.dumps(sidecar)), sidecar)
        self.assertEqual(sidecar["schema"], "filex.chino.alerts.v1")
        self.assertEqual(sidecar["image_sha256"], "a" * 64)
        self.assertEqual(sidecar["page_id"], "demo:4")
        self.assertEqual(sidecar["run_id"], "trial")
        a, b, total = sidecar["alerts"]
        self.assertEqual(a["indices"], [1])
        self.assertEqual(a["alternatives"], [dict(literal="式拾元", source="trial", confidence=None)])
        self.assertEqual(a["details"]["box_confidence"], 0.9)
        self.assertEqual(a["details"]["candidates"], [20])
        self.assertEqual(b["details"]["candidates"], [])
        self.assertEqual(total["details"]["state"], "incomplete")
        self.assertEqual(total["details"]["missing"], [0])
        self.assertTrue(all(x["status"] == "unreviewed" for x in sidecar["alerts"]))


class Arithmetic(TestCase):
    def setUp(self):
        # Invented amounts with a known part of 241 and three unresolved slots.
        self.p = page("A捐貳佰肆拾壹圓", *["B捐式拾圓"] * 3)
        self.options = {str(i): dict(values=[10, 20, 30], source="stress test")
                        for i in (1, 2, 3)}
        self.scope = section(3, 0, total=target(301), proposals=self.options)

    def test_uniform_and_nonuniform_solutions_stay_unreviewed(self):
        entries, result = check(self.p, self.scope)
        self.assertEqual(result["state"], "multiple")
        self.assertEqual(result["fixed_sum"], 241)
        self.assertEqual(result["required"], 60)
        self.assertEqual(result["checks"][0]["baseline_residual"], 30)
        values = {tuple(x["value"] for x in sol) for sol in result["solutions"]}
        self.assertEqual(len(values), 7)
        self.assertIn((20, 20, 20), values)
        self.assertIn((10, 20, 30), values)
        self.assertEqual([e["value"] for e in entries], [None, None, None, 241])
        self.assertEqual(result["status"], "unreviewed")

    def test_subtotals_localize_changes_and_conflict(self):
        self.scope["subtotals"] = [target(10, first=3, last=3), target(30, first=3, last=2)]
        _, result = check(self.p, self.scope)
        self.assertEqual(result["state"], "compatible")
        self.assertEqual([(x["index"], x["delta"]) for x in result["solutions"][0]],
                         [(3, 0), (2, 10), (1, 20)])
        self.scope["subtotals"][1]["expected"] = 20
        _, result = check(self.p, self.scope)
        self.assertEqual(result["state"], "incompatible")
        self.assertTrue(all(0 in c["residuals"] for c in result["checks"]))

    def test_impossible_total_and_exact_integers(self):
        for expected in (302, 2**60 + 1):
            self.scope["total"] = target(expected)
            _, result = check(self.p, self.scope)
            self.assertEqual(result["state"], "incompatible")
            self.assertEqual(result["solutions"], [])
            self.assertEqual(min(result["checks"][0]["residuals"]), expected - 331)
        for bad in (True, 301.0, -1):
            self.scope["total"] = target(bad)
            with self.assertRaises(ValueError):
                check(self.p, self.scope)

    def test_known_mismatch_and_limit(self):
        _, result = check(self.p, section(0, 0, total=target(240)))
        self.assertEqual(result["checks"][0]["residuals"], [-1])
        self.options["1"]["values"] = list(range(500))
        _, result = check(self.p, self.scope)
        self.assertEqual(result["state"], "incomplete")

    def test_one_local_choice_does_not_resolve_ambiguity(self):
        for proposal in self.options.values():
            proposal["values"] = [20]
        entries, result = check(self.p, self.scope)
        self.assertEqual(result["state"], "compatible")
        self.assertEqual([e["state"] for e in entries[:3]], ["ambiguous"] * 3)
        self.assertEqual([e["value"] for e in entries[:3]], [None] * 3)


class Replay(TestCase):
    def test_private_round_trip_and_stale_review(self):
        with TemporaryDirectory() as tmp, patch("bench.scripts.importes_chino.ROOT", Path(tmp).resolve()):
            root = Path(tmp)
            cache, image, review = (root / f for f in ("demo.json", "demo.png", "review.json"))
            image.write_bytes(base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUB"
                "AScY42YAAAAASUVORK5CYII="))
            row = dict(text="X捐式拾", boxes=[[[0, 0], [1, 0], [1, 1], [0, 1]]],
                       sha256=hashlib.sha256(image.read_bytes()).hexdigest())
            cache.write_text(json.dumps(row), encoding="utf-8")
            config = dict(cache_sha256=hashlib.sha256(cache.read_bytes()).hexdigest(),
                          page_id="demo:4", run_id="trial", sections=[section(0, 0)])
            review.write_text(json.dumps(config), encoding="utf-8")
            args = [str(cache), str(image), str(review), "--page", "4", "--document-id",
                    "demo", "--run-id", "trial", "--interpret"]
            with redirect_stdout(StringIO()) as output:
                self.assertEqual(main(args), 0)
            folder = root / ".filex-cache" / json.loads(output.getvalue())["folder"]
            self.assertEqual(json.loads((folder / "alerts.json").read_bytes())["alerts"][0]["kind"],
                             "amount.ambiguous")
            self.assertNotIn("式", output.getvalue())
            cache.write_bytes(cache.read_bytes() + b" ")
            with redirect_stderr(StringIO()):
                self.assertEqual(main(args), 1)
