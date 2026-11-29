"""Run the approved OpenAI and Qdrant dense retrieval prototype."""

import argparse
from collections import deque
from decimal import Decimal
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
import time
from urllib.parse import urlsplit
from uuid import NAMESPACE_URL, uuid5

import requests
import tiktoken

from .embedding_preflight import CHUNKS, CONFIG, PAIRS, read_frozen
from .evaluate_bm25 import FORMULATIONS, evaluate

OPENAI_ENDPOINT = "https://api.openai.com/v1/embeddings"
METADATA = ("document_id", "source", "jurisdiction", "page_start", "page_end")
TRANSIENT = {408, 429, 500, 502, 503, 504}


def local_settings() -> dict:
    """Read named local settings without printing their values."""
    dotenv = Path(".env")
    settings = {}
    if dotenv.is_file():
        for line in dotenv.read_text(encoding="utf-8-sig").splitlines():
            match = re.fullmatch(r"\s*(?:export\s+)?([A-Z_][A-Z0-9_]*)\s*=\s*(.*?)\s*", line)
            if match:
                settings[match[1]] = match[2].strip("'\"")
    settings.update(os.environ)
    return settings


def http(session, method: str, url: str, headers: dict, payload: dict | None = None):
    """Use bounded timeouts and keep authorization on the original endpoint."""
    return session.request(
        method, url, headers=headers, json=payload, timeout=(15, 75), allow_redirects=False,
    )


def validate_response(body: dict, config: dict, expected: int) -> tuple[list[list[float]], int]:
    """Restore input ordering from indexes and reject invalid response vectors."""
    entries = body["data"]
    if body["model"] != config["model"] or len(entries) != expected:
        raise ValueError("Unexpected embedding model or vector count")
    indexes = [entry["index"] for entry in entries]
    if any(type(index) is not int for index in indexes) or sorted(indexes) != list(range(expected)):
        raise ValueError("Embedding response indexes must form a permutation of the request")
    vectors = [entry["embedding"] for entry in sorted(entries, key=lambda entry: entry["index"])]
    for vector in vectors:
        if len(vector) != config["dimensions"] or any(
            type(value) not in (float, int) or not math.isfinite(value) for value in vector
        ):
            raise ValueError("Unexpected embedding dimensionality or nonfinite value")
        if not math.isclose(math.hypot(*vector), 1.0, rel_tol=1e-3):
            raise ValueError("Expected a nonzero unit-norm OpenAI embedding")
    tokens = body["usage"]["total_tokens"]
    if type(tokens) is not int or tokens <= 0:
        raise ValueError("Embedding response is missing valid token usage")
    return vectors, tokens


class RateLimiter:
    """Pace a single worker and adapt to actual embedding response headers."""

    def __init__(self, config: dict):
        self.tpm = config["start_tokens_per_minute"]
        self.rpm = config["start_requests_per_minute"]
        self.target_tpm = config["target_tokens_per_minute"]
        self.events = deque()
        self.observed = {}

    def update(self, headers) -> None:
        """Keep reported request limits and allow headroom below token limits."""
        for name, field in (("requests", "rpm"), ("tokens", "tpm")):
            value = headers.get("x-ratelimit-limit-" + name, "")
            if value.isdecimal() and int(value) > 0:
                limit = int(value)
                self.observed[field] = limit
                if field == "tpm":
                    self.tpm = min(self.target_tpm, max(1, int(limit * 0.8)))
                else:
                    self.rpm = min(self.rpm, limit)

    def wait(self, tokens: int) -> None:
        """Reserve capacity in a rolling minute before dispatch."""
        if tokens > self.tpm:
            raise ValueError("One pending batch exceeds the active token-minute budget")
        while True:
            now = time.monotonic()
            while self.events and now - self.events[0][0] >= 60:
                self.events.popleft()
            if len(self.events) < self.rpm and sum(n for _, n in self.events) + tokens <= self.tpm:
                self.events.append((now, tokens))
                return
            time.sleep(max(0.01, 60 - (now - self.events[0][0])))


def next_batch(items: list, batch_size: int, token_cap: int) -> list:
    """Choose an ordered prefix that fits both effective request limits."""
    batch = []
    tokens = 0
    for item in items[:batch_size]:
        if tokens + item[2] > token_cap:
            break
        batch.append(item)
        tokens += item[2]
    if not batch:
        raise ValueError("An input would exceed the current token budget")
    return batch


def reserve_attempt(db, kind: str, expected: int, budget_tokens: int) -> int:
    """Persist a spend reservation before a request can reach the provider."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        used, = db.execute("SELECT COALESCE(SUM(COALESCE(actual, reserved)),0) FROM requests").fetchone()
        if used + expected > budget_tokens:
            raise ValueError("Approved embedding spending limit would be exceeded")
        return db.execute(
            "INSERT INTO requests(kind,reserved,status) VALUES(?,?,'in_flight')", (kind, expected),
        ).lastrowid


def complete_embeddings(db, session, headers, limiter, config: dict, kind: str, inputs: list):
    """Embed only uncached input IDs and checkpoint each validated batch."""
    cached = dict(db.execute("SELECT id, vector FROM embeddings WHERE kind=?", (kind,)))
    pending = [item for item in inputs if item[0] not in cached]
    size = config["initial_batch_size"]
    price = Decimal(str(config["usd_per_million_tokens"]))
    budget = int(Decimal(str(config["approved_maximum_spend_usd"])) * 1_000_000 / price)
    attempts = 0
    while pending:
        batch = next_batch(pending, size, min(limiter.tpm, config["max_tokens_per_request"]))
        count = sum(item[2] for item in batch)
        limiter.wait(count)
        request_id = reserve_attempt(db, kind, count + 8 * len(batch), budget)
        try:
            response = http(session, "POST", OPENAI_ENDPOINT, headers, {
                "model": config["model"], "dimensions": config["dimensions"],
                "encoding_format": "float", "input": [item[1] for item in batch],
            })
        except requests.RequestException:
            response = None
        status = response.status_code if response is not None else 0
        if response is not None:
            limiter.update(response.headers)
        if status == 200:
            body = response.json()
            actual = body.get("usage", {}).get("total_tokens")
            if type(actual) is int and actual > 0:
                with db:
                    db.execute("UPDATE requests SET actual=?,status='response' WHERE id=?", (actual, request_id))
            vectors, actual = validate_response(body, config, len(batch))
            with db:
                db.executemany("INSERT INTO embeddings VALUES(?,?,?)", [
                    (kind, item[0], json.dumps(vector, separators=(",", ":")))
                    for item, vector in zip(batch, vectors, strict=True)
                ])
                db.execute("UPDATE requests SET status='ok' WHERE id=?", (request_id,))
            pending = pending[len(batch):]
            attempts = 0
            print(f"{kind}: {len(inputs) - len(pending)}/{len(inputs)} cached", flush=True)
            continue
        with db:
            db.execute("UPDATE requests SET status=? WHERE id=?", (f"http_{status}", request_id))
        attempts += 1
        if status == 429 and response.json().get("error", {}).get("code") == "insufficient_quota":
            raise RuntimeError("OpenAI reports insufficient paid quota")
        if (status and status not in TRANSIENT) or attempts >= config["max_attempts_per_batch"]:
            raise RuntimeError(f"Embedding request stopped after HTTP {status} and {attempts} attempt(s)")
        if status == 429:
            size = max(1, size // 2)
            limiter.tpm = max(max(item[2] for item in batch), limiter.tpm // 2)
        delay = 2 ** attempts
        if response is not None and response.headers.get("Retry-After", "").isdecimal():
            delay = max(delay, int(response.headers["Retry-After"]))
        if delay > 120:
            raise RuntimeError("Server requested an extended wait. Resume the checkpoint later.")
        time.sleep(delay)
    return {key: json.loads(value) for key, value in db.execute(
        "SELECT id, vector FROM embeddings WHERE kind=?", (kind,),
    )}


def qdrant_result(session, method, url, headers, payload=None, *, absent_ok=False):
    """Perform a bounded Qdrant operation without exposing the endpoint or key."""
    for attempt in range(3):
        try:
            response = http(session, method, url, headers, payload)
        except requests.RequestException:
            response = None
        status = response.status_code if response is not None else 0
        if absent_ok and status == 404:
            return None
        if 200 <= status < 300:
            return response.json()["result"]
        if (status and status not in TRANSIENT) or attempt == 2:
            raise RuntimeError(f"Qdrant {method} failed with HTTP {status}")
        time.sleep(2 ** attempt)


def qdrant_id(chunk_id: str) -> str:
    """Map a frozen SHA-256 chunk ID to a stable Qdrant UUID."""
    return str(uuid5(NAMESPACE_URL, "pklr:stage4b:" + chunk_id))


def run(work: Path, output: Path, chunks_path: Path = CHUNKS, pairs_path: Path = PAIRS) -> None:
    """Validate inputs, embed and index the prototype, then publish evaluation."""
    if output.exists():
        raise FileExistsError(output)
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    if not config["collection_creation_approved"] or config["approved_maximum_spend_usd"] > 0.10:
        raise ValueError("Stage 4B approvals are missing or exceed the authorized cap")
    chunks = [json.loads(line) for line in read_frozen(chunks_path, config["chunks_sha256"]).splitlines()]
    pairs = json.loads(read_frozen(pairs_path, config["pairs_sha256"]))["pairs"]
    settings = local_settings()
    url = urlsplit(settings["QDRANT_URL"])
    if (url.scheme != "https" or not (url.hostname or "").endswith(".cloud.qdrant.io")
        or url.username or url.password or url.path not in ("", "/") or url.query or url.fragment):
        raise ValueError("Expected the HTTPS root of the approved Qdrant Cloud cluster")
    qheaders = {"api-key": settings["QDRANT_API_KEY"]}
    oheaders = {"Authorization": "Bearer " + settings["OPENAI_API_KEY"]}
    for setting, header in (("OPENAI_PROJECT_ID", "OpenAI-Project"), ("OPENAI_ORG_ID", "OpenAI-Organization")):
        if settings.get(setting):
            oheaders[header] = settings[setting]
    endpoint = url.geturl().rstrip("/") + "/collections/" + config["collection"]
    collection_metadata = {
        "pklr_chunks_sha256": config["chunks_sha256"], "pklr_model": config["model"],
        "pklr_prototype": config["collection"],
    }
    manifest = sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    work.mkdir(parents=True, exist_ok=True)
    encoding = tiktoken.get_encoding(config["encoding"])
    document_inputs = [(chunk["chunk_id"], chunk["text"]) for chunk in chunks]
    query_inputs = [
        (f"{p['pair_id']}:{f}", p[f"{f}_question"]) for p in pairs for f in FORMULATIONS
    ]
    batches = {
        group: [(key, text, len(encoding.encode_ordinary(text))) for key, text in source]
        for group, source in (("documents", document_inputs), ("queries", query_inputs))
    }
    if len(chunks) != 890 or len(query_inputs) != 20 or any(
        not 1 <= entry[2] <= config["max_tokens_per_input"] for batch in batches.values() for entry in batch
    ):
        raise ValueError("Expected the frozen counts and valid OpenAI input lengths")

    db = sqlite3.connect(work / "embeddings.sqlite3")
    session = requests.Session()
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS config (id INTEGER PRIMARY KEY, manifest TEXT)")
            db.execute("INSERT OR IGNORE INTO config VALUES(1,?)", (manifest,))
            if db.execute("SELECT manifest FROM config WHERE id=1").fetchone()[0] != manifest:
                raise ValueError("Checkpoint belongs to a different configuration")
            db.execute("CREATE TABLE IF NOT EXISTS requests (id INTEGER PRIMARY KEY,kind TEXT,reserved INTEGER,actual INTEGER,status TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS embeddings (kind TEXT,id TEXT,vector TEXT,PRIMARY KEY(kind,id))")
        existing = qdrant_result(session, "GET", endpoint, qheaders, absent_ok=True)
        if existing is None:
            qdrant_result(session, "PUT", endpoint, qheaders, {
                "vectors": {"size": config["dimensions"], "distance": "Cosine"},
                "metadata": collection_metadata,
            })
            existing = qdrant_result(session, "GET", endpoint, qheaders)
        qconfig = existing["config"]
        vectors_config = qconfig["params"]["vectors"]
        if (qconfig.get("metadata") != collection_metadata
            or vectors_config["size"] != config["dimensions"] or vectors_config["distance"] != "Cosine"):
            raise ValueError("Collection ownership or vector settings did not match the approved prototype")
        print("Dedicated cosine collection verified.", flush=True)

        limiter = RateLimiter(config)
        documents, queries = (
            complete_embeddings(db, session, oheaders, limiter, config, name, inputs)
            for name, inputs in batches.items()
        )
        metadata = {chunk["chunk_id"]: {key: chunk[key] for key in METADATA} for chunk in chunks}
        for offset in range(0, len(chunks), 64):
            points = []
            for chunk in chunks[offset:offset + 64]:
                key = chunk["chunk_id"]
                points.append({"id": qdrant_id(key), "vector": documents[key],
                               "payload": {"chunk_id": key, **metadata[key]}})
            qdrant_result(session, "PUT", endpoint + "/points?wait=true", qheaders, {"points": points})
        exact_count = qdrant_result(session, "POST", endpoint + "/points/count", qheaders, {"exact": True})["count"]
        if exact_count != len(chunks):
            raise ValueError("Cloud point count differs from the frozen corpus")

        def retrieve(pair_id, formulation, _query):
            query = queries[f"{pair_id}:{formulation}"]
            points = qdrant_result(session, "POST", endpoint + "/points/query", qheaders, {
                "query": query, "limit": len(chunks), "params": {"exact": True},
                "with_payload": True, "with_vector": False,
            })["points"]
            if {point["payload"]["chunk_id"] for point in points} != metadata.keys() or len(points) != len(chunks):
                raise ValueError("Exact search returned a different set of points")
            ranked = sorted(points, key=lambda point: (-point["score"], point["payload"]["chunk_id"]))
            result = []
            for rank, point in enumerate(ranked, 1):
                key = point["payload"]["chunk_id"]
                if point["id"] != qdrant_id(key) or point["payload"] != {"chunk_id": key, **metadata[key]}:
                    raise ValueError("Qdrant payload or point ID differs from the frozen source")
                result.append({"rank": rank, "chunk_id": key, "score": point["score"], **metadata[key]})
            return result

        rankings, summary = evaluate(
            {"chunks": metadata, "chunks_sha256": config["chunks_sha256"]}, pairs, retrieve=retrieve,
            retrieval_metadata={"model": config["model"], "dimensions": config["dimensions"],
                                "similarity": config["similarity"], "collection": config["collection"],
                                "exact_search": True, "pairs_sha256": config["pairs_sha256"]},
        )
        usage = {kind: {"attempts": attempts, "reported_tokens": reported, "uncertain_reserved_tokens": uncertain}
                 for kind, attempts, reported, uncertain in db.execute(
                     "SELECT kind, COUNT(*), SUM(COALESCE(actual,0)), "
                     "SUM(CASE WHEN actual IS NULL THEN reserved ELSE 0 END) FROM requests GROUP BY kind")}
        summary["usage"] = usage
        summary["runtime_rate_limit_headers"] = limiter.observed
        summary["qdrant_exact_point_count"] = exact_count
        summary["estimated_expenditure_usd"] = sum(row["reported_tokens"] for row in usage.values()) * config["usd_per_million_tokens"] / 1_000_000
        with TemporaryDirectory(prefix=".dense-", dir=output.parent) as temporary:
            stage = Path(temporary) / output.name
            stage.mkdir()
            with (stage / "rankings.jsonl").open("x", encoding="utf-8") as out:
                for row in rankings:
                    out.write(json.dumps(row, ensure_ascii=False) + "\n")
            (stage / "metrics.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
            stage.rename(output)
    finally:
        db.close()
        session.close()


def main() -> None:
    """Execute against the dedicated prototype and versioned local paths."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--chunks", type=Path, default=CHUNKS)
    parser.add_argument("--pairs", type=Path, default=PAIRS)
    args = parser.parse_args()
    run(args.work, args.output, args.chunks, args.pairs)


if __name__ == "__main__":
    main()
