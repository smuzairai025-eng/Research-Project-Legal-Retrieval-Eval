"""Audit a Stage 5 export and count embedding tokens locally."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
from importlib.metadata import version
from itertools import groupby
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

import tiktoken

from .audit_dense import hashes
from .corpus import stable_id
from .preprocess import export_dataset
from .text_splitter import PAGE_SEPARATOR

EXPORTS = ("corpus_manifest.jsonl", "pages.jsonl", "chunks.jsonl",
           "excluded_documents.csv", "processing_config.json")


def require(condition: bool, message: str) -> None:
    """Stop an audit on its first discrepancy."""
    if not condition:
        raise ValueError(message)


def records(path: Path):
    """Stream UTF-8 JSONL records."""
    with path.open(encoding="utf-8") as source:
        for line in source:
            yield json.loads(line)


def audit(dataset: Path, output: Path) -> None:
    """Check every span, compare development records, and replay the checkpoint export."""
    if output.exists():
        raise FileExistsError(output)
    config = json.loads((dataset / "processing_config.json").read_text(encoding="utf-8"))
    require((config["settings"]["chunk_size"], config["settings"]["chunk_overlap"]) == (2000, 200),
            "Expected Configuration C")
    manifest = list(records(dataset / "corpus_manifest.jsonl"))
    require(len(manifest) == len(config["sample"]), "Manifest length differs from the selected corpus")
    require(len({row["document_id"] for row in manifest}) == len(manifest), "Duplicate document ID")
    page_groups = iter(groupby(records(dataset / "pages.jsonl"), key=lambda row: row["document_id"]))
    chunk_groups = iter(groupby(records(dataset / "chunks.jsonl"), key=lambda row: row["document_id"]))
    next_pages = next(page_groups, (None, ()))
    next_chunks = next(chunk_groups, (None, ()))
    dev_ids = {row["document_id"] for row in manifest if "development_document" in row}
    baseline_path = Path("data/processed/prototype-c-v1/chunks.jsonl")
    expected = [row for row in records(baseline_path) if row["document_id"] in dev_ids]
    reproduced = []
    statuses = Counter()
    page_statuses = Counter()
    jurisdictions = Counter()
    seen_chunks = set()
    tokens = characters = max_tokens = max_batch = batch = 0
    cross_page = aliases = 0
    encoding = tiktoken.get_encoding("cl100k_base")
    with (dataset / "excluded_documents.csv").open(encoding="utf-8", newline="") as excl:
        exclusions = {r["document_id"]: r["status"] for r in csv.DictReader(excl)}

    with TemporaryDirectory(prefix=".stage5-audit-", dir=output.parent) as temp:
        published = Path(temp) / "audit"
        published.mkdir()
        with (published / "chunk-token-counts.jsonl").open("x", encoding="utf-8") as token_output:
            for reference, document in zip(config["sample"], manifest, strict=True):
                did = document["document_id"]
                require(all(document[key] == reference[key] for key in
                            ("document_id", "source", "sha256", "duplicate_source_paths")),
                        f"Manifest source identity mismatch: {did}")
                aliases += len(document["duplicate_source_paths"])
                statuses[document["status"]] += 1
                excluded = document["error"] is not None
                require((exclusions.get(did) == document["status"]) == excluded,
                        f"Exclusion mismatch: {did}")
                pages = []
                chunks = []
                if next_pages[0] == did:
                    pages = list(next_pages[1])
                    next_pages = next(page_groups, (None, ()))
                if next_chunks[0] == did:
                    chunks = list(next_chunks[1])
                    next_chunks = next(chunk_groups, (None, ()))
                require(len(pages) == document["pages"] and len(chunks) == document["chunks"],
                        f"Export counts differ from manifest: {did}")
                require([p["page_number"] for p in pages] == list(range(1, len(pages) + 1)),
                        f"Unexpected PDF page numbering: {did}")
                counts = Counter(p["status"] for p in pages)
                require(counts == document["page_status_counts"], f"Page statuses differ: {did}")
                page_statuses.update(counts)
                if not excluded:
                    jurisdictions[document["jurisdiction"]] += 1
                runs = {}
                for usable, group in groupby(pages, key=lambda page: not excluded and page["status"] == "text"):
                    if not usable:
                        continue
                    run = list(group)
                    offsets = []
                    cursor = 0
                    for page in run:
                        end = cursor + len(page["cleaned_text"])
                        offsets.append((page["page_number"], cursor, end))
                        cursor = end + len(PAGE_SEPARATOR)
                    runs[run[0]["page_number"]] = (PAGE_SEPARATOR.join(p["cleaned_text"] for p in run), offsets)
                covered = Counter()
                document_cross_page = 0
                for row in chunks:
                    key = row["chunk_id"]
                    require(key not in seen_chunks, f"Duplicate chunk ID: {key}")
                    seen_chunks.add(key)
                    run_start, start, end = (row[k] for k in ("run_page_start", "start_offset", "end_offset"))
                    text, spans = runs[run_start]
                    require(key == stable_id("chunk", did, document["sha256"] or "", config["method_id"],
                                             run_start, start, end), f"Chunk ID mismatch: {key}")
                    require(all(row[field] == document[field] for field in ("source", "jurisdiction")),
                            f"Source provenance mismatch: {key}")
                    require(0 <= start < end <= len(text) and end - start <= 2000
                            and text[start:end] == row["text"], f"Chunk span mismatch: {key}")
                    previous = covered[run_start]
                    require(end > previous and previous - start <= 200 and not text[previous:start].strip(),
                            f"Chunk overlap or coverage mismatch: {key}")
                    covered[run_start] = end
                    touched = [n for n, a, b in spans if start < b and end > a]
                    require(touched == list(range(row["page_start"], row["page_end"] + 1)),
                            f"PDF page provenance mismatch: {key}")
                    document_cross_page += int(len(touched) > 1)
                    characters += len(row["text"])
                    count = len(encoding.encode_ordinary(row["text"]))
                    require(0 < count <= 8192, f"Invalid embedding input length: {key}")
                    tokens += count
                    batch += count
                    max_tokens = max(max_tokens, count)
                    max_batch = max(max_batch, batch)
                    if len(seen_chunks) % 64 == 0:
                        batch = 0
                    token_output.write(json.dumps({"chunk_id": key, "tokens": count}) + "\n")
                require(all(not text[covered[run]:].strip() for run, (text, _) in runs.items()),
                        f"Uncovered text at end of page run: {did}")
                require(document_cross_page == document["cross_page_chunks"], f"Cross-page count differs: {did}")
                cross_page += document_cross_page
                if did in dev_ids:
                    reproduced.extend(chunks)
        require(next_pages[0] is None and next_chunks[0] is None, "Unmatched output records remain")
        expected_by_id = {row["chunk_id"]: row for row in expected}
        require(len(dev_ids) == 4 and len(reproduced) == 168
                and {row["chunk_id"]: row for row in reproduced} == expected_by_id,
                "The four development sources differ from the frozen prototype")
        summary = {
            "canonical_candidates": len(manifest), "duplicate_aliases": aliases,
            "eligible_documents": sum(jurisdictions.values()), "excluded_documents": len(exclusions),
            "documents_by_status": dict(sorted(statuses.items())),
            "eligible_by_jurisdiction": dict(sorted(jurisdictions.items())),
            "pages": sum(page_statuses.values()), "pages_by_status": dict(sorted(page_statuses.items())),
            "chunks": len(seen_chunks), "cross_page_chunks": cross_page, "chunk_characters": characters,
            "tiktoken": version("tiktoken"), "encoding": "cl100k_base", "tokens": tokens,
            "max_tokens_per_chunk": max_tokens,
            "max_tokens_in_sequential_batch_of_64": max_batch,
        }
        (published / "token-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        replay = Path(temp) / "replay"
        checkpoint = dataset.parent / ".checkpoints" / f"{dataset.name}.sqlite3"
        connection = sqlite3.connect(checkpoint.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            export_dataset(connection, config, replay)
        finally:
            connection.close()
        for name in EXPORTS:
            with (dataset / name).open("rb") as original, (replay / name).open("rb") as copied:
                require(file_digest(original, "sha256").digest() == file_digest(copied, "sha256").digest(),
                        f"Checkpoint replay differs: {name}")
        prototype_audit = json.loads(Path("results/hybrid-rrf-c-v1/audit.json").read_text(encoding="utf-8"))
        require(hashes([Path(name) for name in prototype_audit["inputs_sha256"]])
                == prototype_audit["inputs_sha256"], "A frozen prototype input changed")
        require({Path(name).name: value for name, value in hashes([
            Path("results/hybrid-rrf-c-v1") / name for name in prototype_audit["outputs_sha256"]
        ]).items()} == prototype_audit["outputs_sha256"], "A published hybrid output changed")
        verification = {
            "method_id": config["method_id"], "development_chunks_matched": len(reproduced),
            "chunks_checked": len(seen_chunks), "checkpoint_replay_byte_identical": list(EXPORTS),
            "stage4_inputs_and_hybrid_outputs_match_recorded_hashes": True,
            "export_sha256": hashes([dataset / name for name in EXPORTS]),
            "token_artifact_sha256": {Path(name).name: digest for name, digest in hashes(
                [published / "token-summary.json", published / "chunk-token-counts.jsonl"]
            ).items()},
        }
        (published / "audit.json").write_text(json.dumps(verification, indent=2) + "\n", encoding="utf-8")
        published.rename(output)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    audit(args.dataset, args.output)
