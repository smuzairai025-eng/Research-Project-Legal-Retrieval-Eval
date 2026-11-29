"""Offline tests for the Stage 4B request and checkpoint safeguards."""

import sqlite3
import unittest
from unittest.mock import patch

from src.legal_retrieval.dense_openai import (
    RateLimiter, complete_embeddings, next_batch, qdrant_id, reserve_attempt, validate_response,
)


class DensePrototypeTests(unittest.TestCase):
    """Verify embedding, batching and budget checks without cloud credentials."""

    config = {"model": "text-embedding-3-small", "dimensions": 2}

    def test_response_indexes_restore_input_order(self):
        result = {"model": self.config["model"], "usage": {"total_tokens": 13}, "data": [
            {"index": 1, "embedding": [0.0, 1.0]}, {"index": 0, "embedding": [1.0, 0.0]},
        ]}
        self.assertEqual(validate_response(result, self.config, 2), ([[1.0, 0.0], [0.0, 1.0]], 13))
        result["data"][1]["index"] = 1
        with self.assertRaisesRegex(ValueError, "permutation"):
            validate_response(result, self.config, 2)

    def test_vectors_reject_bad_dimensions_zero_norm_and_nonfinite_values(self):
        for vector in ([1], [0, 0], [float("nan"), 0], [float("inf"), 0]):
            with self.subTest(vector=vector), self.assertRaises(ValueError):
                validate_response({"model": self.config["model"], "usage": {"total_tokens": 1},
                                   "data": [{"index": 0, "embedding": vector}]}, self.config, 1)

    def test_batches_fit_token_budget_without_truncating(self):
        items = [("one", "first text", 4), ("two", "second text", 7)]
        self.assertEqual(next_batch(items, 64, 10), items[:1])
        self.assertEqual(next_batch(items, 64, 11), items)
        with self.assertRaises(ValueError):
            next_batch(items, 64, 3)

    def test_rate_limit_headers_constrain_requests_and_tokens(self):
        limiter = RateLimiter({
            "start_tokens_per_minute": 30_000, "start_requests_per_minute": 8,
            "target_tokens_per_minute": 800_000,
        })
        limiter.update({"x-ratelimit-limit-tokens": "1000000", "x-ratelimit-limit-requests": "5000"})
        self.assertEqual((limiter.tpm, limiter.rpm), (800_000, 8))
        limiter.update({"x-ratelimit-limit-tokens": "10000", "x-ratelimit-limit-requests": "3"})
        self.assertEqual((limiter.tpm, limiter.rpm), (8_000, 3))

    def test_spend_reservations_survive_uncertain_requests(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE requests(id INTEGER PRIMARY KEY,kind TEXT,reserved INTEGER,actual INTEGER,status TEXT)")
            request_id = reserve_attempt(db, "documents", 80, 100)
            with self.assertRaisesRegex(ValueError, "spending limit"):
                reserve_attempt(db, "documents", 21, 100)
            with db:
                db.execute("UPDATE requests SET actual=60 WHERE id=?", (request_id,))
            self.assertIsInstance(reserve_attempt(db, "queries", 40, 100), int)

    def test_chunk_to_point_mapping_is_deterministic(self):
        self.assertEqual(qdrant_id("first"), qdrant_id("first"))
        self.assertNotEqual(qdrant_id("first"), qdrant_id("second"))

    def test_completed_checkpoint_needs_no_provider_request(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE embeddings(kind TEXT,id TEXT,vector TEXT,PRIMARY KEY(kind,id))")
            db.execute("INSERT INTO embeddings VALUES('queries','q','[1,0]')")
            config = {"initial_batch_size": 64, "usd_per_million_tokens": 0.02,
                      "approved_maximum_spend_usd": 0.10}
            with patch("src.legal_retrieval.dense_openai.http") as request:
                cached = complete_embeddings(db, None, {}, None, config, "queries", [("q", "text", 1)])
            request.assert_not_called()
            self.assertEqual(cached, {"q": [1, 0]})


if __name__ == "__main__":
    unittest.main()
