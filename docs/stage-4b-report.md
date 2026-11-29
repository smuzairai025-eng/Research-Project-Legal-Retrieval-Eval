# Stage 4B OpenAI dense retrieval prototype

29 November 2026

Dense cosine retrieval improved everyday-query Hit@10 from **3/10 to 5/10** compared with BM25. Formal-query Hit@10 fell from **8/10 to 7/10**, and formal MRR@10 fell from **0.4435 to 0.1828**. These are descriptive results from ten development pairs with provisional labels. The results support different strengths for the two retrieval methods on this sample.

## Dataset and execution

Stage 4B used the same **890 Configuration C chunks**, **20 question formulations**, and provisional relevance labels as Stage 4A. Both data hashes were verified. DEV-04 remained an all-pair single-chunk miss and its two partial chunks were tracked separately. Candidate Recall is averaged over the nine covered pairs. Earlier artifacts remain as published.

OpenAI `text-embedding-3-small` produced 1,536-dimensional vectors. The run used synchronous requests of up to 64 unchanged texts, one at a time. It validated response indexes, vector count, dimension, finite values, norm, and usage before checkpointing each batch. A local spend reservation was persisted before each embedding attempt, with bounded retries for transient failures and adaptive limits. The cache stores the response vectors and token ledger by frozen chunk ID or query pair and formulation.

The user approved US$0.10 and the dedicated collection. The run started at 30,000 TPM and 8 RPM. Authenticated embedding responses reported **1,000,000 TPM and 5,000 RPM**. The runner used an 800,000 TPM ceiling and retained the conservative 8 RPM gate. Daily project limits were not independently established. [OpenAI preflight](stage-4b-openai-preflight.md) · [Run configuration](../configs/stage-4b-openai-v1.json)

Qdrant verified **890 points** in `pklr_openai_small_c_v1_stage4b`. UUID point IDs were derived deterministically from original chunk IDs, and the original IDs and source metadata were verified in every result. All 20 queries used exact cosine search. Ranking ties use ascending chunk ID.

## Results

| Metric | BM25 formal | BM25 everyday | Dense formal | Dense everyday | Dense everyday − formal |
|---|---:|---:|---:|---:|---:|
| Hit@5, all 10 | 50.0% | 20.0% | 50.0% | 40.0% | −10.0 pp |
| Hit@10, all 10 | 80.0% | 30.0% | 70.0% | 50.0% | −20.0 pp |
| MRR@10, all 10 | 0.4435 | 0.1375 | 0.1828 | 0.2100 | +0.0272 |
| Candidate Recall@5, 9 covered | 55.6% | 22.2% | 55.6% | 44.4% | −11.1 pp |
| Candidate Recall@10, 9 covered | 88.9% | 33.3% | 77.8% | 55.6% | −22.2 pp |
| MRR@10, 9 covered | 0.4927 | 0.1528 | 0.2031 | 0.2333 | +0.0302 |

Dense narrowed the Hit@10 reformulation gap from 50 to 20 percentage points. On the formal side, dense gave up one top-ten hit and moved several BM25 rank-one results down. On the everyday side, dense gained four top-ten hits and lost two. The positive dense MRR difference reflects earlier ranks for several everyday hits despite a lower number of everyday hits.

| Comparison | Cutoff | Hit → miss | Miss → hit |
|---|---:|---|---|
| Dense formal → everyday | 5 | DEV-05 | — |
| Dense formal → everyday | 10 | DEV-05, DEV-10 | — |
| BM25 → dense, formal | 5 | DEV-10 | DEV-07 |
| BM25 → dense, formal | 10 | DEV-08 | — |
| BM25 → dense, everyday | 5 | DEV-05 | DEV-03, DEV-07, DEV-09 |
| BM25 → dense, everyday | 10 | DEV-05, DEV-10 | DEV-02, DEV-03, DEV-07, DEV-09 |

| Pair | BM25 formal | BM25 everyday | Dense formal | Dense everyday |
|---|---:|---:|---:|---:|
| DEV-01 | 37 | 209 | 33 | 23 |
| DEV-02 | 6 | 32 | 9 | 10 |
| DEV-03 | 2 | 27 | 4 | 4 |
| DEV-04 | — | — | — | — |
| DEV-05 | 1 | 4 | 3 | 17 |
| DEV-06 | 1 | 1 | 3 | 2 |
| DEV-07 | 8 | 159 | 5 | 4 |
| DEV-08 | 7 | 12 | 16 | 13 |
| DEV-09 | 2 | 14 | 2 | 1 |
| DEV-10 | 1 | 8 | 10 | 13 |

These are first sufficient-candidate ranks. DEV-04 has no sufficient candidate. Its partial chunks ranked 3 and 4 for the formal formulation and 3 and 7 for the everyday formulation. [Dense rankings](../results/dense-openai-c-v1-published/rankings.jsonl) · [Dense metrics and paired deltas](../results/dense-openai-c-v1-published/metrics.json) · [Stage 4A baseline](stage-4a-report.md)

## Failure cases

- **DEV-01:** Everyday rank improved from 209 to 23 but still missed the top ten. Dense ranked a contents chunk from the correct Payment of Wages Act first. The actual maximum wage-period provision remained below the cutoff.
- **DEV-03:** Everyday rank improved from 27 to 4. The formal formulation declined from 2 to 4. A provision from the federal Payment of Wages Act ranked first for the formal query, and a different KP statute ranked first for the everyday query. Both are plausible topical competitors to the cited provision.
- **DEV-07:** Everyday rank improved from 159 to 4. Another page of the correct Act ranked first for both formulations. The service-certificate provision reached the top five in each.
- **DEV-05 and DEV-10:** Both everyday formulations lost their BM25 top-ten hits. DEV-10 ranked another chunk from the correct page first. That page match does not establish independent support for both formulations.

The provisional labels cover identified evidence in the cited provisions. Alternate candidates have not been exhaustively adjudicated. The four source statutes and ten development pairs limit generalization.

## Usage, expenditure and verification

| Inputs | Vectors | Successful requests | OpenAI-reported tokens |
|---|---:|---:|---:|
| Documents | 890 | 14 | 300,108 |
| Queries | 20 | 1 | 594 |
| **Total** | **910** | **15** | **300,702** |

No embedding retries or uncertain embedding charges were recorded. The provider-reported token count matches the local count. At the published US$0.02 per million input tokens, the estimated expenditure is **US$0.00601404** against the approved **US$0.10** cap. This estimate uses actual usage returned by the API. A separately posted invoice amount was unavailable. [OpenAI pricing](https://developers.openai.com/api/docs/models/text-embedding-3-small)

All **26 automated tests passed**. Offline replay reproduced the published scores and paired metrics. Recomputed local cosine scores matched Qdrant within a maximum absolute difference of **2.01 × 10⁻⁷**, with identical top-ten order for all 20 queries and identical aggregate metrics. Cached vector norms ranged from 0.999386 to 1.000578. Stage 4A rankings and metrics reproduced byte-for-byte. [Audit and artifact hashes](../results/dense-openai-c-v1-published/audit.json) · [Embedding cache and request ledger](../indexes/dense-openai-c-v1/embeddings.sqlite3)

### Reproduce the evaluation offline

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.audit_dense --work indexes\dense-openai-c-v1 --results results\dense-openai-c-v1-published --bm25 results\bm25-c-v1 --output results\dense-openai-c-v1-published\audit-replay.json
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The cloud runner is `src.legal_retrieval.dense_openai`. Its default input paths are the frozen exports. The network-enabled Windows process required readable byte-for-byte copies of the inputs in the ignored virtual environment. The published rankings and metrics are hash-verified copies of the original cloud-run files, made available for the offline audit. Replay from the cache requires no new embedding request.

Stage 4B is complete. Stage 4C remains pending approval. [Historical Gemini preflight](stage-4b-gemini-preflight.md)
