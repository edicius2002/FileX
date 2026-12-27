"""Synthetic tests for the offline alignment pilot."""

import hashlib
import json
import struct
import zlib
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from itertools import combinations, permutations
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from bench.scripts import alineacion_chino as alignment
from bench.scripts import evidencia_chino as evidence

DIGEST = "c" * 64
PRIMARY = "v6-small"
SERVER = "v6-server"


def rect(x, y=0, w=8, h=32):
    return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]


def page(run, entries, **kwargs):
    row = {
        "variant": run,
        "sha256": DIGEST,
        "lines": len(entries),
        "text": "\n".join(t for t, _ in entries),
        "boxes": [p for _, p in entries],
        **kwargs,
    }
    return evidence.adapt(row, document_id="demo", page=1, run_id=run)


def transcript(text):
    return {"model": "glm", "sha256": DIGEST, "text": text}


def compare(a, b, text=""):
    return alignment.compare(page(PRIMARY, a), page(SERVER, b), transcript(text))


def alerts(sidecar, kind, source=SERVER):
    return [a for a in sidecar["alerts"] if a["kind"] == kind and a["details"]["source"] == source]


class Alignment(TestCase):
    def test_permutations_with_identical_literals_and_jitter(self):
        lines = [("X", rect(x, y)) for y in (0, 100) for x in (30, 10)]
        jitter = [("X", rect(x + 1, y + 1)) for y in (0, 100) for x in (30, 10)]
        for perm in permutations(range(4)):
            _, report = compare(lines, [jitter[i] for i in perm])
            result = report["comparisons"][SERVER]
            expected = sum(a > b for a, b in combinations(perm, 2))
            self.assertEqual(result["order"]["original"]["inversions"], expected)
            self.assertEqual(result["order"]["columns"]["inversions"], 0)
            self.assertEqual(result["primary"]["geometry"], 4)
            self.assertEqual(
                [r["details"]["other"][0]["index"] for r in result["records"]],
                [perm.index(i) for i in range(4)],
            )

    def test_incompatible_proposals_for_one_interval_remain_separate(self):
        result, _ = compare([("A𠀀BCD", rect(10))], [("AXBCD", rect(10))], "A YBCD")
        changes = [a for a in result["alerts"] if a["kind"] == "literal"]
        self.assertEqual([a["details"]["primary_interval"] for a in changes], [[1, 2], [1, 2]])
        self.assertEqual([a["alternatives"][1]["literal"] for a in changes], ["X", " Y"])
        self.assertEqual([a["alternatives"][1]["source"] for a in changes], [SERVER, "glm"])

    def test_swapped_lines_only_change_order(self):
        lines = [("A", rect(30)), ("B", rect(10))]
        result, report = compare(lines, lines[::-1], "B\nA")
        self.assertEqual([a["kind"] for a in result["alerts"]], ["order", "order"])
        self.assertEqual(alerts(result, "order")[0]["indices"], [0, 1])
        order = report["comparisons"][SERVER]["order"]
        self.assertEqual(order["original"]["inversions"], 1)
        self.assertEqual(order["columns"]["inversions"], 0)
        self.assertEqual(report["comparisons"]["glm"]["order"]["columns"]["inversions"], 1)

    def test_exclusive_boxes_in_both_directions_and_shifted_column_numbers(self):
        a = [("A", rect(60)), ("B", rect(40)), ("C", rect(20)), ("D", rect(20, 100))]
        b = [("B", rect(41, 1)), ("C", rect(20)), ("D", rect(20, 100)), ("A", rect(0))]
        result, report = compare(a, b)
        missing = alerts(result, "unassigned")
        self.assertEqual([m["indices"] for m in missing], [[0], []])
        self.assertEqual(
            [m["details"]["possibly_missing_from"] for m in missing], [SERVER, PRIMARY]
        )
        self.assertEqual(missing[1]["details"]["other"], [{"index": 3}])
        comparison = report["comparisons"][SERVER]
        self.assertEqual(comparison["equal_groups"], 3)
        first = comparison["records"][0]["details"]
        self.assertEqual(first["primary_regions"], [(0, 1)])
        self.assertEqual(first["other_regions"], [(0, 0)])
        self.assertEqual(report["positions"][PRIMARY][3]["zone"], 1)

    def test_split_merge_and_interval_across_boundaries(self):
        whole = [("ABCD", rect(0))]
        pieces = [("CD", rect(1, 16, h=16)), ("AB", rect(0, h=16))]
        for left, right in ((whole, pieces), (pieces, whole)):
            result, report = compare(left, right)
            self.assertEqual(len(alerts(result, "segmentation")), 1)
            self.assertFalse(alerts(result, "literal"))
            comparison = report["comparisons"][SERVER]
            self.assertEqual(comparison["primary"]["geometry"], len(left))
            self.assertEqual(comparison["other"]["geometry"], len(right))
            self.assertEqual(comparison["equal_groups"], 1)
        result, _ = compare(pieces, [("AXYD", rect(0))])
        (change,) = alerts(result, "literal")
        self.assertEqual(change["indices"], [1, 0])
        self.assertEqual(change["details"]["primary_interval"], [1, 3])
        self.assertEqual([alt["literal"] for alt in change["alternatives"]], ["BC", "XY"])

    def test_horizontal_partition_and_weak_fragment(self):
        whole = [("ABC", rect(0, w=60, h=8))]
        pieces = [(t, rect(i * 20, w=20, h=8)) for i, t in enumerate("ABC")]
        _, report = compare(whole, pieces[::-1])
        self.assertEqual(report["comparisons"][SERVER]["equal_groups"], 1)
        result, _ = compare(whole, pieces[:1])
        self.assertEqual(len(alerts(result, "ambiguous_geometry")), 1)

    def test_real_repeats_are_distinct_and_text_ties_are_unresolved(self):
        lines = [("echo", rect(10)), ("echo", rect(30))]
        result, report = compare(lines, lines[::-1], "echo\necho")
        self.assertEqual(report["comparisons"][SERVER]["equal_groups"], 2)
        (repeated,) = alerts(result, "duplicate", PRIMARY)
        self.assertFalse(repeated["details"]["overlapping"])
        self.assertEqual(repeated["indices"], [0, 1])
        for side in ("primary", "other"):
            counts = report["comparisons"]["glm"][side]
            self.assertEqual(counts["ambiguous"], 2)
            self.assertEqual(counts["text"], 0)
        self.assertEqual(len(alerts(result, "ambiguous_text", "glm")), 4)

    def test_overlapping_duplicates_and_many_to_many_abstain(self):
        two = [("A", rect(10)), ("A", rect(11))]
        for other in (two[:1], two):
            result, report = compare(two, other)
            self.assertTrue(alerts(result, "duplicate", PRIMARY)[0]["details"]["overlapping"])
            self.assertEqual(len(alerts(result, "ambiguous_geometry")), 1)
            self.assertEqual(report["comparisons"][SERVER]["primary"]["geometry"], 0)

    def test_missing_geometry_and_transcript_offsets(self):
        left = [("ABCDE", None), ("123", rect(0, w=0))]
        result, report = compare(left, [("123", None), ("ABCDE", rect(20))], "\nABCXE\n\nZZ")
        self.assertEqual(report["comparisons"][SERVER]["primary"]["text"], 2)
        self.assertNotIn("glm", report["positions"])
        (change,) = alerts(result, "literal", "glm")
        self.assertEqual(change["details"]["other"], [{"span": (1, 6)}])
        self.assertNotIn("other_regions", change["details"])
        self.assertEqual(change["details"]["other_interval"], [3, 4])
        unlinked = alerts(result, "unassigned", "glm")
        self.assertEqual(unlinked[-1]["indices"], [])
        self.assertEqual(unlinked[-1]["details"]["other"], [{"span": (8, 10)}])
        self.assertEqual(unlinked[-1]["alternatives"][0]["literal"], "ZZ")

    def test_interval_scores_and_original_evidence(self):
        left = page(PRIMARY, [("ABC", rect(20)), ("D", rect(0))], scores=[0.8, 0])
        right = page(SERVER, [("AC", rect(20)), ("E", rect(0))])
        before = deepcopy((left, right))
        result, _ = alignment.compare(left, right, transcript("ABC\nD"))
        self.assertEqual((left, right), before)
        self.assertEqual(set(result), {"schema", "page_id", "run_id", "image_sha256", "alerts"})
        self.assertEqual(result["schema"], "filex.chino.alerts.v1")
        self.assertEqual(
            (result["page_id"], result["run_id"], result["image_sha256"]),
            ("demo:1", PRIMARY, DIGEST),
        )
        self.assertTrue(all(a["status"] == "unreviewed" for a in result["alerts"]))
        first, second = alerts(result, "literal")
        self.assertEqual(first["details"]["other_interval"], [1, 1])
        self.assertEqual([a["literal"] for a in first["alternatives"]], ["B", ""])
        self.assertEqual([a["confidence"] for a in first["alternatives"]], [None, None])
        self.assertEqual([a["confidence"] for a in second["alternatives"]], [0, None])

    def test_missing_literal_and_truncated_glm(self):
        pairs = [("A", rect(20))]
        result, report = alignment.compare(
            page(PRIMARY, pairs),
            page(SERVER, pairs, text=None),
            {**transcript(""), "truncated": True},
        )
        self.assertEqual(report["comparisons"][SERVER]["unknown_groups"], 1)
        self.assertEqual(len(alerts(result, "missing_literal")), 1)
        self.assertEqual(len(alerts(result, "truncated", "glm")), 1)

    def test_correlation_separates_configured_and_observed_hashes(self):
        left = page(PRIMARY, [], weights_sha256={"rec": DIGEST})
        right = page(SERVER, [], weights_sha256={"rec": DIGEST})
        result, report = alignment.compare(left, right, transcript(""))
        self.assertEqual(result["alerts"], [])
        c = report["correlation"]
        self.assertFalse(c["independent_votes"])
        self.assertTrue(c["det"]["same_configured_weights"])
        self.assertIsNone(c["det"]["same_observed_weights"])
        self.assertFalse(c["rec"]["same_family"])
        self.assertTrue(c["rec"]["same_observed_weights"])

    def test_page_and_image_mismatches_rejected(self):
        left, right = page(PRIMARY, []), page(SERVER, [])
        for peer, glm in (
            (page(SERVER, [], sha256="a" * 64), transcript("")),
            ({**right, "page_id": "demo:2"}, transcript("")),
            (right, {**transcript(""), "sha256": None}),
        ):
            with self.assertRaises(ValueError):
                alignment.compare(left, peer, glm)


def png():
    def chunk(kind, data):
        return (
            struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"\0\0"))
        + chunk(b"IEND", b"")
    )


class Command(TestCase):
    def test_private_output_and_rejection_before_second_save(self):
        # Match the resolved project root even when Windows TEMP uses an 8.3 alias.
        with TemporaryDirectory() as tmp, patch.object(evidence, "ROOT", Path(tmp).resolve()):
            image = Path(tmp) / "demo.png"
            image.write_bytes(png())
            args = ["--document-id", "demo", "--page", "1", "--image", str(image)]
            for flag, variant in (("small", PRIMARY), ("server", SERVER), ("glm", "glm")):
                path = Path(tmp) / flag / "demo.json"
                path.parent.mkdir()
                row = {
                    "variant": variant,
                    "sha256": hashlib.sha256(png()).hexdigest(),
                    "text": "synthetic_" + flag,
                    "model": "glm",
                }
                path.write_text(json.dumps(row))
                args.extend(["--" + flag, str(path)])
            out = StringIO()
            with redirect_stdout(out):
                self.assertEqual(alignment.main(args), 0)
            self.assertNotIn("synthetic_", out.getvalue())
            cache = Path(tmp) / ".filex-cache"
            folder = cache / json.loads(out.getvalue())["folder"]
            self.assertTrue(json.loads((folder / "alerts.json").read_bytes())["alerts"])
            self.assertTrue(
                json.loads((folder / "alignment.json").read_bytes())["image"]["verified"]
            )
            image.write_bytes(b"invalid")
            with redirect_stderr(StringIO()):
                self.assertEqual(alignment.main(args), 1)
            self.assertEqual(list(cache.iterdir()), [folder])
