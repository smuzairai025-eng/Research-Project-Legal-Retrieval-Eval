"""Fuse frozen BM25 and cached exact cosine rankings without network access."""

import argparse
from collections import defaultdict
from contextlib import closing
from fractions import Fraction
import json
from math import hypot, sumprod
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from .audit_dense import hashes, transitions
from .bm25 import search
from .embedding_preflight import CHUNKS, CONFIG, PAIRS, read_frozen
from .evaluate_bm25 import FORMULATIONS, METRICS, evaluate

RRF_CONFIG = Path("configs/stage-4c-rrf-v1.json")
BM25_INDEX = Path("indexes/bm25-c-v1/index.json")
CACHE = Path("indexes/dense-openai-c-v1/embeddings.sqlite3")
BASELINES = {"bm25": Path("results/bm25-c-v1"), "dense": Path("results/dense-openai-c-v1-published")}


def fuse(bm25: list[str], dense: list[str], config: dict) -> list[dict]:
    """Rank the union using exact rational RRF scores and one-based ranks."""
    contributions = defaultdict(dict)
    for method, candidates in (("bm25", bm25), ("dense", dense)):
        candidates = candidates[:config[f"{method}_depth"]]
        if len(set(candidates)) != len(candidates):
            raise ValueError(f"Duplicate chunk ID in {method} candidates")
        for rank, chunk_id in enumerate(candidates, 1):
            contributions[chunk_id][method] = rank
    scores = {
        chunk_id: sum(Fraction(config[f"{method}_weight"], config["rrf_constant"] + rank)
                      for method, rank in ranks.items())
        for chunk_id, ranks in contributions.items()
    }
    return [
        {"rank": rank, "chunk_id": key, "score": float(scores[key]),
         "bm25_rank": contributions[key].get("bm25"), "dense_rank": contributions[key].get("dense")}
        for rank, key in enumerate(sorted(scores, key=lambda key: (-scores[key], key)), 1)
    ]


def read_json(path: Path) -> dict:
    """Read a UTF-8 JSON artifact."""
    return json.loads(path.read_text(encoding="utf-8"))


def run(output: Path) -> None:
    """Rebuild component lists, fuse their prefixes, and evaluate all formulations."""
    if output.exists():
        raise FileExistsError(output)
    cfg = read_json(RRF_CONFIG)
    frozen = read_json(CONFIG)
    chunk_ids = {json.loads(line)["chunk_id"] for line in read_frozen(CHUNKS, frozen["chunks_sha256"]).splitlines()}
    pairs = json.loads(read_frozen(PAIRS, frozen["pairs_sha256"]))["pairs"]
    index = read_json(BM25_INDEX)
    if index["chunks_sha256"] != frozen["chunks_sha256"] or index["chunks"].keys() != chunk_ids:
        raise ValueError("BM25 index differs from the frozen chunk export")
    source_results = {}
    saved = {}
    expected = {(p["pair_id"], form): p[f"{form}_question"] for p in pairs for form in FORMULATIONS}
    for method, directory in BASELINES.items():
        metrics = read_json(directory / "metrics.json")
        if any(metrics[key] != frozen[key] for key in ("chunks_sha256", "pairs_sha256")):
            raise ValueError(f"{method} baseline has different frozen inputs")
        source_results[method] = metrics
        records = [json.loads(line) for line in (directory / "rankings.jsonl").read_text(encoding="utf-8").splitlines()]
        saved[method] = {(r["pair_id"], r["formulation"]): r for r in records}
        if len(records) != len(expected) or {key: r["query"] for key, r in saved[method].items()} != expected:
            raise ValueError(f"{method} baseline queries do not match frozen inputs")

    with closing(sqlite3.connect(CACHE.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        vectors = {(kind, key): json.loads(vec) for kind, key, vec in db.execute("SELECT kind,id,vector FROM embeddings")}
    documents = {key: vec for (kind, key), vec in vectors.items() if kind == "documents"}
    if documents.keys() != chunk_ids or len(vectors) != len(chunk_ids) + len(expected):
        raise ValueError("Embedding cache differs from the frozen dataset")
    norms = {key: hypot(*vec) for key, vec in documents.items()}
    maximum_error = 0.0
    prefix_differences = []
    candidate_counts = {}

    def retrieve(pair, form, query):
        nonlocal maximum_error
        key = (pair, form)
        lexical = search(index, query, cfg["bm25_depth"])
        if lexical != saved["bm25"][key]["ranking"][:cfg["bm25_depth"]]:
            raise ValueError("BM25 prefix does not replay exactly")
        q = vectors["queries", f"{pair}:{form}"]
        norm = hypot(*q)
        scores = {chunk_id: sumprod(q, vec) / (norm * norms[chunk_id]) for chunk_id, vec in documents.items()}
        cloud = saved["dense"][key]["ranking"]
        if len(cloud) != len(chunk_ids) or {row["chunk_id"] for row in cloud} != chunk_ids:
            raise ValueError("Saved dense ranking does not cover the frozen dataset")
        maximum_error = max(maximum_error, *(abs(scores[r["chunk_id"]] - r["score"]) for r in cloud))
        dense = sorted(scores, key=lambda chunk_id: (-scores[chunk_id], chunk_id))[:cfg["dense_depth"]]
        if dense != [r["chunk_id"] for r in cloud[:cfg["dense_depth"]]]:
            prefix_differences.append(f"{pair}:{form}")
        result = fuse([r["chunk_id"] for r in lexical], dense, cfg)
        candidate_counts[f"{pair}:{form}"] = {"bm25": len(lexical), "dense": len(dense), "union": len(result)}
        return [{**row, **{k: v for k, v in index["chunks"][row["chunk_id"]].items() if k != "token_count"}}
                for row in result]

    rankings, summary = evaluate(index, pairs, retrieve=retrieve, retrieval_metadata={
        "method": "rrf", "configuration": cfg, "pairs_sha256": frozen["pairs_sha256"],
    })
    if maximum_error > 1e-5:
        raise ValueError("Offline dense scores diverge from the saved Qdrant scores")
    artifacts = [RRF_CONFIG, CHUNKS, PAIRS, BM25_INDEX, CACHE, *(
        directory / name for directory in BASELINES.values() for name in ("metrics.json", "rankings.jsonl")
    )]
    comparison = {}
    for name, rows in {**{m: list(r.values()) for m, r in saved.items()}, "hybrid": rankings}.items():
        comparison[name] = {form: {r["pair_id"]: r["metrics"] for r in rows if r["formulation"] == form}
                            for form in FORMULATIONS}
    outcome = {}
    for cutoff in (5, 10):
        outcome[f"at_{cutoff}"] = {
            **{f"{method}_formal_to_everyday": transitions(forms["formal"], forms["everyday"], cutoff)
               for method, forms in comparison.items()},
            **{f"{method}_to_hybrid_{form}": transitions(comparison[method][form], comparison["hybrid"][form], cutoff)
               for method in BASELINES for form in FORMULATIONS},
        }
    summary["baseline_aggregates"] = {method: metrics["aggregates"] for method, metrics in source_results.items()}
    summary["per_pair_metrics"] = comparison
    summary["hit_transitions"] = outcome
    summary["hybrid_minus_baseline"] = {
        method: {scope: {form: {
            metric: summary["aggregates"][scope][form][metric] - baseline["aggregates"][scope][form][metric]
            for metric in METRICS
        } for form in FORMULATIONS} for scope in ("all_pairs", "covered_pairs")}
        for method, baseline in source_results.items()
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".rrf-", dir=output.parent) as temp:
        staged = Path(temp) / output.name
        staged.mkdir()
        with (staged / "rankings.jsonl").open("x", encoding="utf-8") as out:
            for row in rankings:
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
        for name, data in (("metrics", summary), ("configuration", cfg)):
            (staged / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        outputs = {Path(path).name: digest for path, digest in hashes(sorted(staged.iterdir())).items()}
        audit = {
            "inputs_sha256": hashes(artifacts), "outputs_sha256": outputs,
            "bm25_prefixes_exactly_replayed": len(expected),
            "dense_prefix_order_differences": prefix_differences,
            "maximum_dense_score_error": maximum_error, "candidate_counts": candidate_counts,
        }
        (staged / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
        staged.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output)
