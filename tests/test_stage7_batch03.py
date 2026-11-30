"""Tests for Batch 03 selection and the committed evidence audit."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from src.legal_retrieval import stage7_batch03 as batch03


class Batch03Tests(unittest.TestCase):
    def test_seeded_queues_stable_and_screen_invalid_sources(self):
        rows = [
            {"document_id": identifier, "jurisdiction": "Federal", "pages": pages,
             "error": error, "source": f"Federal/{identifier}.pdf"}
            for identifier, pages, error in (
                ("one-page", 1, None), ("short", 40, None), ("long", 41, None),
                ("duplicate", 2, None), ("unreadable", 7, "error"), ("extra", 55, None),
            )
        ]
        with patch.object(batch03, "PREFIXES", {"FS": 2, "FL": 1}), patch.object(
            batch03, "SUPPLEMENT", {"SX1": "extra.pdf"},
        ):
            excluded = {"duplicate"}
            # Prevent the scoped supplemental lead from competing in the federal stratum.
            rows[-1]["jurisdiction"] = "Punjab"
            queue = batch03.regional_queues(rows, excluded)
            self.assertEqual(queue, batch03.regional_queues(rows[::-1], excluded))
            self.assertEqual({queue["FS1"]["document_id"], queue["FS2"]["document_id"]},
                             {"one-page", "short"})
            self.assertEqual(queue["FL1"]["document_id"], "long")
            self.assertEqual(queue["SX1"]["document_id"], "extra")

    def test_base_provision_deduplication_handles_label_styles(self):
        original = {"instrument": "Illustrative Act, 1932", "provision": "§7-A(2)"}
        variant = {"instrument": "ILLUSTRATIVE ACT 1932", "provision": "s. 7-A(4)"}
        self.assertEqual(batch03.provision_key(original), batch03.provision_key(variant))
        self.assertNotEqual(batch03.provision_key(original),
                            batch03.provision_key({**variant, "provision": "s. 7-B"}))

    def test_committed_shortlist_audit_spans(self):
        path = Path(__file__).resolve().parents[1] / "evaluation/stage7-batch03-candidates.json"
        audit = json.loads(path.read_text(encoding="utf-8"))
        candidates = audit["candidates"]
        self.assertEqual(audit["seed"], batch03.SEED)
        self.assertEqual(audit["jurisdiction_counts"],
                         {"Federal": 4, "Khyber Pakhtunkhwa": 4, "Punjab": 6, "Sindh": 6})
        self.assertEqual(len({row["pdf_sha256"] for row in candidates}), 20)
        self.assertEqual(len({batch03.provision_key(row) for row in candidates}), 20)
        self.assertEqual({row["candidate_id"] for row in candidates
                          if not row["single_chunk_contains_full_excerpt"]}, {"B03-01"})
        for row in candidates:
            with self.subTest(candidate=row["candidate_id"]):
                start, end = row["pdf_page_cleaned_char_span"]
                spans = []
                for chunk in row["possible_evidence_chunks"]:
                    lo, hi = chunk["pdf_page_cleaned_char_span"]
                    self.assertTrue(start <= lo < hi <= end)
                    self.assertEqual(chunk["coverage"], "full" if (lo, hi) == (start, end) else "partial")
                    spans.append((lo, hi))
                self.assertEqual(min(lo for lo, _ in spans), start)
                self.assertEqual(max(hi for _, hi in spans), end)
