"""Reproduce Stage 4B evaluation and compare cached cosine scores locally."""

import argparse
from hashlib import file_digest
import json
import math
from pathlib import Path
import sqlite3

from .dense_openai import METADATA
from .embedding_preflight import CHUNKS, CONFIG, PAIRS, read_frozen
from .evaluate_bm25 import evaluate


def hashes(paths: list[Path]) -> dict:
    """Record SHA-256 for local run artifacts."""
    out = {}
    for path in paths:
        with path.open("rb") as src:
            out[path.as_posix()] = file_digest(src, "sha256").hexdigest()
    return out


def transitions(before: dict, after: dict, cutoff: int) -> dict:
    """Count paired success transitions at one ranking cutoff."""
    field = f"hit_at_{cutoff}"
    return {
        "hit_to_miss": [key for key in before if before[key][field] and not after[key][field]],
        "miss_to_hit": [key for key in before if not before[key][field] and after[key][field]],
    }


def main() -> None:
    """Verify cloud rankings without credentials or network and write comparison JSON."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work", "results", "bm25", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    metadata = {
        row["chunk_id"]: {key: row[key] for key in METADATA}
        for line in read_frozen(CHUNKS, config["chunks_sha256"]).splitlines()
        if (row := json.loads(line))
    }
    pairs = json.loads(read_frozen(PAIRS, config["pairs_sha256"]))["pairs"]
    rankings_path = args.results / "rankings.jsonl"
    metrics_path = args.results / "metrics.json"
    bm25_path = args.bm25 / "rankings.jsonl"
    bm25_metrics_path = args.bm25 / "metrics.json"
    cache = args.work / "embeddings.sqlite3"
    published = [json.loads(line) for line in rankings_path.read_text(encoding="utf-8").splitlines()]
    saved = {(row["pair_id"], row["formulation"]): row["ranking"] for row in published}
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    bm25 = [json.loads(line) for line in bm25_path.read_text(encoding="utf-8").splitlines()]
    baseline = json.loads(bm25_metrics_path.read_text(encoding="utf-8"))
    if any(metrics[key] != baseline[key] for key in ("chunks_sha256", "pairs_sha256")):
        raise ValueError("BM25 and dense runs have different frozen inputs")
    scoring_input = {"chunks": metadata, "chunks_sha256": config["chunks_sha256"]}
    replayed, replay_metrics = evaluate(
        scoring_input, pairs, retrieve=lambda pair, form, text: saved[pair, form], retrieval_metadata={},
    )
    if (published != replayed or metrics["aggregates"] != replay_metrics["aggregates"]
        or metrics["paired_differences"] != replay_metrics["paired_differences"]):
        raise ValueError("Saved metric replay disagrees with evaluation")
    uri = cache.resolve().as_uri() + "?mode=ro"
    db = sqlite3.connect(uri, uri=True)
    try:
        vectors = {
            (kind, key): json.loads(vector)
            for kind, key, vector in db.execute("SELECT kind,id,vector FROM embeddings")
        }
    finally:
        db.close()
    norms = {key: math.hypot(*vector) for key, vector in vectors.items()}
    largest_error = 0.0
    top_ten_differences = []
    local = {}
    for (pair, form), ranking in saved.items():
        q = ("queries", f"{pair}:{form}")
        scores = {}
        for row in ranking:
            d = ("documents", row["chunk_id"])
            score = math.sumprod(vectors[q], vectors[d]) / (norms[q] * norms[d])
            largest_error = max(largest_error, abs(row["score"] - score))
            scores[row["chunk_id"]] = score
        ordered = sorted(scores, key=lambda key: (-scores[key], key))
        if ordered[:10] != [row["chunk_id"] for row in ranking[:10]]:
            top_ten_differences.append(f"{pair}:{form}")
        local[pair, form] = [
            {"rank": rank, "chunk_id": key, "score": scores[key], **metadata[key]}
            for rank, key in enumerate(ordered, 1)
        ]
    if largest_error > 1e-5:
        raise ValueError("Qdrant scores differ materially from locally cached cosine scores")
    _, local_metrics = evaluate(
        scoring_input, pairs, retrieve=lambda pair, form, text: local[pair, form], retrieval_metadata={},
    )
    comparison = {}
    for cutoff in (5, 10):
        by_form = []
        for form in ("formal", "everyday"):
            by_form.append(transitions(
                {q["pair_id"]: q["metrics"] for q in bm25 if q["formulation"] == form},
                {q["pair_id"]: q["metrics"] for q in published if q["formulation"] == form},
                cutoff,
            ))
        comparison[f"at_{cutoff}"] = {
            "bm25_to_dense_formal": by_form[0], "bm25_to_dense_everyday": by_form[1],
            "dense_formal_to_everyday": transitions(
                {q["pair_id"]: q["metrics"] for q in published if q["formulation"] == "formal"},
                {q["pair_id"]: q["metrics"] for q in published if q["formulation"] == "everyday"},
                cutoff,
            ),
        }
    result = {
        "query_count": len(published), "cached_vectors": len(vectors),
        "min_vector_norm": min(norms.values()), "max_vector_norm": max(norms.values()),
        "max_cloud_vs_local_score_error": largest_error,
        "top_10_order_differences": top_ten_differences,
        "local_metric_match": local_metrics["aggregates"] == metrics["aggregates"],
        "metrics_replayed_identically": True,
        "transitions": comparison,
        "sha256": hashes([CONFIG, cache, rankings_path, metrics_path, bm25_path, bm25_metrics_path]),
    }
    with args.output.open("x", encoding="utf-8") as out:
        out.write(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
