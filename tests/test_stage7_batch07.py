"""Verify Batch 07 audit, exclusions and multi-page evidence minima."""

from collections import Counter
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from src.legal_retrieval import stage7_batch07 as batch


class Batch07Tests(unittest.TestCase):
    def test_seeded_queues_filter_prior_ids_hashes_and_unreadable_sources(self):
        rows = [
            {"document_id": key, "sha256": digest, "pages": pages, "error": error,
             "source": f"Federal/{key}.pdf", "jurisdiction": "Federal"}
            for key, digest, pages, error in (
                ("short", "a", 40, None), ("long", "b", 41, None),
                ("lead", "c", 0, None), ("prior", "d", 6, None),
                ("alias", "repeat", 5, None), ("broken", "e", 41, "invalid"),
            )
        ]
        with patch.object(batch, "TERRITORIAL_LEADS", ()):
            queue = batch.queues(rows, {"prior"}, {"repeat"})
            self.assertEqual(queue, batch.queues(rows[::-1], {"prior"}, {"repeat"}))
        self.assertEqual({key: row["document_id"] for key, row in queue.items()},
                         {"FS1": "short", "FL1": "long"})

    def test_three_chunks_are_required_when_each_contributes_unique_text(self):
        pages = {1: {"cleaned_text": "ABC"}, 2: {"cleaned_text": "DE"}}
        spans = [{"pdf_page": 1, "span": [0, 3]}, {"pdf_page": 2, "span": [0, 2]}]
        chunks = [
            {"chunk_id": "a", "page_spans": [{"pdf_page": 1, "span": [0, 2]}]},
            {"chunk_id": "b", "page_spans": [{"pdf_page": 1, "span": [1, 3]}]},
            {"chunk_id": "c", "page_spans": [spans[1]]},
        ]
        self.assertEqual(batch.minimum_cover(spans, chunks, pages), ["a", "b", "c"])
        with self.assertRaisesRegex(ValueError, "collectively cover"):
            batch.minimum_cover(spans, chunks[:2], pages)

    def test_committed_audit_has_disjoint_sources_and_explicit_scope_and_spans(self):
        audit = json.loads(Path("evaluation/stage7-batch07-candidates.json").read_text(encoding="utf8"))
        rows = audit["candidates"]
        self.assertEqual(len(rows), 20)
        self.assertEqual(audit["jurisdiction_counts"],
                         {"Federal": 4, "Khyber Pakhtunkhwa": 4, "Punjab": 6, "Sindh": 6})
        earlier = [row for path in batch.PRIOR
                   for row in json.loads(path.read_text(encoding="utf8"))["candidates"]]
        self.assertTrue({batch.provision_key(row) for row in rows}.isdisjoint(
            batch.provision_key(row) for row in earlier))
        for key in ("document_id", "pdf_sha256"):
            self.assertEqual(len({row[key] for row in rows}), 20)
            self.assertTrue({row[key] for row in rows}.isdisjoint(
                row[key] for row in audit["prior_source_exclusions"]))
        self.assertEqual(Counter(len(row["minimum_evidence_chunk_ids"]) for row in rows),
                         {1: 14, 2: 6})
        self.assertEqual(sum(len(row["pdf_pages"]) == 2 for row in rows), 4)
        self.assertEqual(len(audit["rejected"]), 70)
        self.assertEqual(audit["prior_document_ids_excluded"], len(audit["prior_source_exclusions"]))
        for row in rows:
            self.assertTrue(row["scope_basis"])
            self.assertTrue(row["collective_excerpt_coverage_complete"])
            spans = {part["pdf_page"]: part["span"] for part in row["page_cleaned_char_spans"]}
            self.assertEqual(list(spans), row["pdf_pages"])
            chunks = {chunk["chunk_id"]: chunk for chunk in row["possible_evidence_chunks"]}
            self.assertTrue(set(row["minimum_evidence_chunk_ids"]) <= chunks.keys())
            for chunk in chunks.values():
                self.assertEqual(chunk["coverage"] == "full",
                                 chunk["page_spans"] == row["page_cleaned_char_spans"])
                for part in chunk["page_spans"]:
                    lo, hi = part["span"]
                    start, end = spans[part["pdf_page"]]
                    self.assertTrue(start <= lo < hi <= end)
