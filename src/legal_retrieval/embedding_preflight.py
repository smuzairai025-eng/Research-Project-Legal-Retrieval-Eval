"""Count frozen OpenAI prototype inputs locally without calling the API."""

from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path

import tiktoken

CONFIG = Path("configs/stage-4b-openai-v1.json")
CHUNKS = Path("data/processed/prototype-c-v1/chunks.jsonl")
PAIRS = Path("evaluation/development-pairs-c-v1.json")


def read_frozen(path: Path, expected_hash: str) -> str:
    """Decode only bytes that match the published dataset checksum."""
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected_hash:
        raise ValueError(f"Frozen input checksum mismatch: {path}")
    return data.decode("utf-8")


def summarize_inputs(inputs: list[str], config: dict) -> dict:
    """Count plain-text tokens and check initial batch limits."""
    encoding = tiktoken.get_encoding(config["encoding"])
    counts = [len(encoding.encode_ordinary(text)) for text in inputs]
    if not counts or min(counts) < 1 or max(counts) > config["max_tokens_per_input"]:
        raise ValueError("An embedding input is empty or exceeds the per-input token limit")
    batch_size = config["initial_batch_size"]
    if not 1 <= batch_size <= config["max_inputs_per_request"]:
        raise ValueError("Initial batch size exceeds the input array limit")
    batches = [sum(counts[start:start + batch_size]) for start in range(0, len(counts), batch_size)]
    if max(batches) > config["max_tokens_per_request"]:
        raise ValueError("An initial batch exceeds the aggregate request token limit")
    return {
        "inputs": len(inputs), "characters": sum(map(len, inputs)), "tokens": sum(counts),
        "min_tokens_per_input": min(counts), "max_tokens_per_input": max(counts),
        "sequential_batch_token_counts": batches,
    }


def main() -> None:
    """Print token counts, pricing inputs, and corpus extrapolation as JSON."""
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    chunks = [json.loads(line) for line in read_frozen(CHUNKS, config["chunks_sha256"]).splitlines()]
    pairs = json.loads(read_frozen(PAIRS, config["pairs_sha256"]))["pairs"]
    if len(chunks) != 890 or len(pairs) != 10:
        raise ValueError("Expected 890 chunks and ten development pairs")
    documents = summarize_inputs([chunk["text"] for chunk in chunks], config)
    queries = summarize_inputs(
        [pair[f"{formulation}_question"] for pair in pairs for formulation in ("formal", "everyday")],
        config,
    )
    benchmark = json.loads(Path("data/processed/stage3-validation/benchmark.json").read_text(encoding="utf-8"))
    sensitivity = json.loads(Path("data/processed/stage3a-v2/summary.json").read_text(encoding="utf-8"))
    a_characters = benchmark["audit_chunk_characters"] + sum(
        stratum["population_outside_audit"]
        * sum(row["chunk_characters"] for row in stratum["observations"]) / len(stratum["observations"])
        for stratum in benchmark["strata"].values()
    )
    c_characters = a_characters * sensitivity["C"]["chunk_characters"] / sensitivity["A"]["chunk_characters"]
    full_tokens = c_characters * documents["tokens"] / documents["characters"]
    price = config["usd_per_million_tokens"] / 1_000_000
    print(json.dumps({
        "tiktoken": version("tiktoken"), "encoding": config["encoding"],
        "chunks_sha256": config["chunks_sha256"], "pairs_sha256": config["pairs_sha256"],
        "documents": documents, "queries": queries,
        "prototype_total_tokens": documents["tokens"] + queries["tokens"],
        "prototype_estimated_usd": (documents["tokens"] + queries["tokens"]) * price,
        "full_corpus_c_estimated_chunk_characters": c_characters,
        "full_corpus_c_estimated_document_tokens": round(full_tokens),
        "full_corpus_c_estimated_usd": full_tokens * price,
    }, indent=2))


if __name__ == "__main__":
    main()
