"""Offline tests for the fixed, one-based RRF prototype."""

import unittest

from src.legal_retrieval.hybrid_rrf import RRF_CONFIG, fuse, read_json


class HybridRRFTests(unittest.TestCase):
    """Check RRF scores, missing contributions, rank depth, and ties."""

    config = read_json(RRF_CONFIG)

    def test_equal_weight_one_based_scores_and_missing_contributions(self):
        rows = fuse(["lexical", "shared"], ["dense", "shared"], self.config)
        self.assertEqual([row["chunk_id"] for row in rows], ["shared", "dense", "lexical"])
        self.assertEqual(rows[0]["score"], 2 / 62)
        self.assertEqual(rows[1]["score"], 1 / 61)
        self.assertIsNone(rows[1]["bm25_rank"])
        self.assertIsNone(rows[2]["dense_rank"])
        self.assertEqual([row["rank"] for row in rows], [1, 2, 3])

    def test_depth_one_hundred_applies_before_fusion(self):
        lexical = [f"lex-{n}" for n in range(1, 102)]
        dense = [f"dense-{n}" for n in range(1, 102)]
        rows = {r["chunk_id"]: r for r in fuse(lexical, dense, self.config)}
        self.assertEqual(len(rows), 200)
        self.assertEqual(rows["lex-100"]["bm25_rank"], 100)
        self.assertEqual(rows["dense-100"]["dense_rank"], 100)
        self.assertNotIn("lex-101", rows)
        self.assertNotIn("dense-101", rows)

    def test_exact_ties_use_ascending_chunk_id(self):
        rows = fuse(["z", "a"], ["a", "z"], self.config)
        self.assertEqual([r["chunk_id"] for r in rows], ["a", "z"])
        self.assertEqual(rows[0]["score"], rows[1]["score"])

    def test_absent_list_and_duplicate_detection(self):
        self.assertEqual(fuse([], [], self.config), [])
        self.assertEqual(fuse([], ["z"], self.config)[0]["dense_rank"], 1)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            fuse(["z", "z"], [], self.config)


if __name__ == "__main__":
    unittest.main()
