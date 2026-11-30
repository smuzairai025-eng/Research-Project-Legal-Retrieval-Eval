"""Verify Batch 05 minimum covers and prior-source exclusions."""

import json
from pathlib import Path
import unittest
from unittest.mock import patch

from src.legal_retrieval import stage7_batch05 as batch


class Batch05Tests(unittest.TestCase):
    def test_minimum_cover_ignores_only_whitespace_and_breaks_ties(self):
        pages = {1: {"cleaned_text": "AB C"}, 2: {"cleaned_text": "DEF"}}
        spans = [{"pdf_page": 1, "span": [0, 4]}, {"pdf_page": 2, "span": [0, 3]}]
        chunks = [
            {"page_spans": [spans[0]], "chunk_id": "left"},
            {"page_spans": [spans[1]], "chunk_id": "right"},
            {"page_spans": [spans[0]], "chunk_id": "alternative"},
        ]
        self.assertEqual(batch.minimum_cover(spans, chunks, pages), ["alternative", "right"])
        self.assertEqual(batch.minimum_cover(spans, chunks + [
            {"page_spans": spans, "chunk_id": "full"},
        ], pages), ["full"])
        with self.assertRaisesRegex(ValueError, "collectively cover"):
            batch.minimum_cover(spans, chunks[:1], pages)

    def test_queues_are_order_independent_and_filter_prior_id_and_hash(self):
        rows = [
            {"document_id": did, "sha256": checksum, "pages": pages, "error": error,
             "source": f"Federal/{did}.pdf", "jurisdiction": "Federal"}
            for did, checksum, pages, error in (
                ("one", "a", 1, None), ("two", "b", 40, None), ("long", "c", 41, None),
                ("prior", "d", 2, None), ("alias", "repeat", 3, None), ("broken", "e", 3, "bad"),
            )
        ]
        with patch.object(batch, "TERRITORIAL_LEADS", ()):
            result = batch.queues(rows, {"prior"}, {"repeat"})
            self.assertEqual(result, batch.queues(rows[::-1], {"prior"}, {"repeat"}))
        self.assertEqual({row["document_id"] for row in result.values()}, {"one", "two", "long"})
        self.assertEqual(result["FL1"]["document_id"], "long")

    def test_saved_candidates_exclude_previous_sources_and_record_minima(self):
        source = Path("evaluation/stage7-batch05-candidates.json")
        audit = json.loads(source.read_text(encoding="utf8"))
        earlier = [r for f in batch.PRIOR for r in json.loads(f.read_text(encoding="utf8"))["candidates"]]
        candidates = audit["candidates"]
        self.assertEqual(len(candidates), 20)
        self.assertEqual(audit["prior_document_ids_excluded"], len(audit["prior_source_exclusions"]))
        for field in ("document_id", "pdf_sha256"):
            excluded = {row[field] for row in audit["prior_source_exclusions"]}
            self.assertTrue({row[field] for row in candidates}.isdisjoint(excluded))
        self.assertTrue({batch.provision_key(r) for r in candidates}.isdisjoint(
            batch.provision_key(r) for r in earlier))
        multi = set()
        for row in candidates:
            minimum = row["minimum_evidence_chunk_ids"]
            chunks = {c["chunk_id"]: c for c in row["possible_evidence_chunks"]}
            self.assertTrue(set(minimum) <= chunks.keys())
            self.assertTrue(row["collective_excerpt_coverage_complete"])
            if len(minimum) > 1:
                multi.add(row["candidate_id"])
                self.assertTrue(all(c["coverage"] == "partial" for c in chunks.values()))
            else:
                self.assertEqual(chunks[minimum[0]]["coverage"], "full")
        self.assertEqual(multi, {"B05-04", "B05-09", "B05-17"})
