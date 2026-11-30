"""Test held-out sampling and frozen passage coverage."""

import unittest

from src.legal_retrieval.stage7_batch02 import excerpt_and_chunks, sample_queues


class Batch02Tests(unittest.TestCase):
    def test_seeded_queues_are_order_independent_and_exclude_prior_ids(self):
        rows = [
            {"document_id": key, "jurisdiction": "Federal", "error": error, "pages": pages}
            for key, error, pages in (
                ("prior", None, 5), ("short-a", None, 6), ("short-b", None, 40),
                ("long", None, 41), ("unreadable", "invalid", 90),
            )
        ]
        expected = sample_queues(rows, {"prior"})
        self.assertEqual(expected, sample_queues(list(reversed(rows)), {"prior"}))
        self.assertEqual({row["document_id"] for row in expected.values()}, {"short-a", "short-b", "long"})
        self.assertEqual(expected["FL1"]["document_id"], "long")

    def test_qualified_passage_can_be_covered_by_multiple_chunks(self):
        raw = "5. Duty.\nAct promptly.\nProvided that an exception applies.\n6. Next."
        split = raw.index("Provided")
        chunks = [
            {"chunk_id": key, "page_start": 1, "page_end": 1, "run_page_start": 1,
             "start_offset": start, "end_offset": end}
            for key, start, end in (("one", 0, split), ("two", split, len(raw)))
        ]
        passage, span, evidence = excerpt_and_chunks(
            raw, "5. Duty.", "6. Next.", 1, {1: {"cleaned_text": raw}}, chunks,
        )
        self.assertEqual(passage, "5. Duty. Act promptly. Provided that an exception applies.")
        self.assertEqual(span, [0, raw.index("\n6.")])
        self.assertEqual([item["coverage"] for item in evidence], ["partial", "partial"])
        with self.assertRaisesRegex(ValueError, "Uncovered"):
            excerpt_and_chunks(raw, "5. Duty.", "6. Next.", 1, {1: {"cleaned_text": raw}}, chunks[:1])


if __name__ == "__main__":
    unittest.main()
