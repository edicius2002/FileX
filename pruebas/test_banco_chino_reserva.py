"""Synthetic holdout and evaluator tests. No corpus or OCR dependencies."""

import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from bench.scripts.banco_chino_reserva import (
    catalog,
    digest,
    duplicate,
    fingerprint,
    linked_pages,
    local,
    private,
    score,
    select,
    template,
)


class IndexJoin(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.paths = {k: self.root / k for k in ("cut", "index", "sources", "closing")}
        self.paths["readings"] = self.root
        self.literal = self.root / "D1_0001.txt"
        self.literal.write_bytes(b"unverified")
        source = self.root / "one.pdf"
        source.write_bytes(b"sample")
        with self.paths["sources"].open("w", newline="") as stream:
            csv.writer(stream).writerows(
                [
                    ["id", "original", "sha256", "bytes", "paginas_o_imagen"],
                    ["D1", source.name, fingerprint(source), 6, 2],
                ]
            )
        with self.paths["closing"].open("w", newline="") as stream:
            csv.writer(stream).writerows(
                [
                    ["stem", "documento", "pagina", "sha256_txt"],
                    ["D1_0001", "D1", 1, fingerprint(self.literal)],
                ]
            )
        cut = {
            "total": 1,
            "fuentes_sha256": {"sources": fingerprint(self.paths["sources"])},
            "paginas": [
                {
                    "stem": "D1_0001",
                    "id": "D1",
                    "pagina": 1,
                    "ruta": source.name,
                    "sha256": fingerprint(source),
                    "bytes": 6,
                    "acuerdo": 2,
                }
            ],
        }
        self.paths["cut"].write_text(json.dumps(cut))
        rows = [
            [
                f"D1_{n:04d}",
                "D1",
                n,
                rotation,
                source.name,
                0,
                20,
                30,
                agreement,
                0,
                0,
                0,
                0,
                "cpu",
                "test",
                "ok",
            ]
            for n, rotation, agreement in [(1, 0, 2), (1, 90, 1), (2, 0, 80)]
        ]
        self.paths["index"].write_text("actualizar({}," + json.dumps(rows) + ");")

    def test_join_ignores_rotations_and_resolves_local_links(self):
        pages, audit = catalog(self.paths)
        self.assertEqual(audit["rotations_skipped"], 1)
        self.assertEqual(
            [p["origin"] for p in pages.values()], ["low_agreement", "outside_cut"]
        )
        self.assertFalse(any("unverified" in str(p) for p in pages.values()))
        report = self.root / "notes.md"
        report.write_text("[example](one.pdf#page=2) [crop](D1_0001.png)")
        (self.root / "D1_0001.png").touch()
        self.assertEqual(linked_pages(self.root, [report], pages), set(pages))

    def test_tampered_closure_or_index_fails(self):
        self.literal.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            catalog(self.paths)
        self.literal.write_bytes(b"unverified")
        self.paths["index"].write_text("actualizar({},[]);")
        with self.assertRaises(ValueError):
            catalog(self.paths)

    def test_paths_are_confined(self):
        with self.assertRaises(ValueError):
            local(self.root, "..")
        with self.assertRaises(ValueError):
            private("public.json")


class Split(TestCase):
    def setUp(self):
        self.pages = {
            str(i): {"doc": doc, "source": doc, "page": n, "origin": "low_agreement"}
            for i, (doc, n) in enumerate(
                [("a", 1), ("a", 2), ("a", 3), ("b", 1), ("c", 1)]
            )
        }
        pool = {
            "count": 1,
            "per_family": 1,
            "origin": "low_agreement",
            "documents": ["a"],
            "stratum": "print",
            "split": "page_holdout",
        }
        self.plan = {
            "controls": {"0": "print"},
            "exclude": [],
            "required_links": ["0"],
            "families": {},
            "seed": "seed",
            "pools": [
                pool,
                {**pool, "documents": ["b", "c"], "split": "source_holdout"},
            ],
        }

    @staticmethod
    def inspect(item):
        h = digest(str(item).encode())
        return {"pixels": h, "signatures": [int(h, 16)]}

    def test_order_independent_and_reports_blocked(self):
        bank, audit = select(self.pages, self.plan, {"0", "1"}, None, self.inspect)
        other, _ = select(
            dict(reversed(self.pages.items())),
            self.plan,
            {"0", "1"},
            None,
            self.inspect,
        )
        self.assertEqual(bank, other)
        self.assertEqual(audit["blocked"], 2)
        self.assertEqual(bank[1]["page"], 3)
        self.assertEqual(
            [p["split"] for p in bank], ["control", "page_holdout", "source_holdout"]
        )

    def test_cannot_relax_exclusions_or_relabel_related_sources(self):
        with self.assertRaises(ValueError):
            select(self.pages, self.plan, set(), None, self.inspect)
        with self.assertRaises(ValueError):
            select(self.pages, self.plan, {"0", "1", "2"}, None, self.inspect)
        self.plan["families"] = dict.fromkeys("abc", "same")
        with self.assertRaises(ValueError):
            select(self.pages, self.plan, {"0"}, None, self.inspect)

    def test_exact_and_rotated_duplicates(self):
        a = {"source": "a", "page": 2, "pixels": "x", "signatures": [255, 65280]}
        b = {**a, "source": "b"}
        self.assertEqual(duplicate(a, [a]), "source_page")
        self.assertEqual(duplicate(b, [a]), "pixels")
        self.assertEqual(
            duplicate({**b, "pixels": "y", "signatures": [65024, 254]}, [a]), "similar"
        )
        self.assertIsNone(duplicate({**b, "pixels": "y", "signatures": [3855]}, [a]))

    def test_duplicate_of_control_cannot_fill_quota(self):
        def copy(_item):
            return self.inspect(self.pages["0"])

        with self.assertRaises(ValueError):
            select(self.pages, self.plan, {"0"}, None, copy)


class Evaluation(TestCase):
    def setUp(self):
        self.units = [
            {"id": "a", "text": "ab", "name": "a", "amount": "1"},
            {"id": "b", "text": "cd", "name": "b", "amount": "1"},
            {
                "id": "c",
                "text": None,
                "name": None,
                "amount": "2",
                "excluded": {"text": "cut", "name": "uncertain"},
            },
        ]
        self.reference = {
            "pixels": "sample",
            "status": "verified",
            "provenance": "independent_visual",
            "reviewer": "r",
            "profile": "horizontal",
            "regions": [{"id": "body", "ordered": True, "units": self.units}],
        }
        self.prediction = {
            "pixels": "sample",
            "profile": "vertical",
            "units": [{**self.units[1], "owner": "b"}, {**self.units[0], "owner": "b"}],
        }

    def test_only_verified_independent_matching_evidence(self):
        for patch in (
            template(self.reference),
            {"provenance": "ocr"},
            {"status": "provisional"},
            {"pixels": "other"},
            {"reviewer": ""},
        ):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                score({**self.reference, **patch}, self.prediction)

    def test_swap_preserves_cer_but_detects_order_link_and_missing_unit(self):
        result = score(self.reference, self.prediction)
        self.assertEqual(result["cer"]["body"], [0, 4])
        self.assertEqual(
            result["metrics"],
            {
                "name": [2, 2],
                "amount": [2, 3],
                "association": [1, 2],
                "coverage": [2, 3],
                "omitted": [1, 3],
                "duplicates": [0, 2],
                "spurious": [0, 2],
                "positions": [0, 3],
                "inversions": [1, 1],
                "comparable_pairs": [1, 3],
                "abstention": [0, 1],
                "false_vertical": [1, 1],
            },
        )

    def test_unmatched_duplicates_literal_edits_and_unordered_regions(self):
        self.reference["regions"].append(
            {"id": "footer", "ordered": False, "units": [{"id": "d", "text": "é"}]}
        )
        self.prediction["units"].extend(
            [
                {"id": "b", "text": "cd"},
                {"id": "x", "text": "!"},
                {"id": "d", "text": "e\u0301"},
            ]
        )
        result = score(self.reference, self.prediction)
        self.assertEqual(result["cer"]["footer"], [2, 1])
        self.assertEqual(result["metrics"]["duplicates"], [1, 5])
        self.assertEqual(result["metrics"]["spurious"], [1, 5])
        self.assertEqual(result["metrics"]["positions"], [0, 3])

    def test_abstention_keeps_denominators(self):
        self.reference["profile"] = None
        result = score(
            self.reference, {"pixels": "sample", "profile": "abstain", "units": []}
        )
        self.assertEqual(result["cer"]["body"], [4, 4])
        self.assertEqual(result["metrics"]["abstention"], [1, 1])
        self.assertEqual(result["metrics"]["false_vertical"], [0, 0])
        self.assertEqual(result["metrics"]["inversions"], [0, 0])
        self.assertEqual(result["metrics"]["comparable_pairs"], [0, 3])

    def test_no_silent_exclusions_or_ambiguous_ids(self):
        del self.units[-1]["excluded"]["name"]
        with self.assertRaises(KeyError):
            score(self.reference, self.prediction)
        self.units[-1] = self.units[0]
        with self.assertRaises(ValueError):
            score(self.reference, self.prediction)
