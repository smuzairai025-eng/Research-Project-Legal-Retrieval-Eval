# Stage 4C · Hybrid retrieval prototype

29 November 2026

Fixed reciprocal rank fusion (RRF) retained **all eight BM25 formal top-ten hits** and reached **seven everyday top-ten hits**, compared with three for BM25 and five for dense retrieval. It also raised formal Hit@5 from 50% to 70% versus both components. Two tradeoffs remain. BM25 has the best formal MRR@10, and dense retrieves the everyday DEV-07 evidence at rank 4 while hybrid ranks it 50th.

## Configuration and evaluation

For each query, merge the union of the top 100 BM25 matches and top 100 exact offline cosine matches. A chunk earns `1 / (60 + rank)` for each list in which it appears. Ranks start at one, the two contributions have equal weight, and absence contributes zero. Fusion uses exact rational scores for ordering and breaks ties by ascending chunk ID. Rankings store each component rank and the fused score. The parameters were fixed before inspecting the results.

This run reused the 890 frozen Configuration C chunks, the existing BM25 index, 910 cached OpenAI vectors, and both formulations of all ten development pairs. The chunk and pair hashes matched Stage 4A and 4B. Both component scores and all prior artifacts were preserved. The experiment made no embedding or Qdrant requests. [Configuration](../configs/stage-4c-rrf-v1.json) · [Offline implementation](../src/legal_retrieval/hybrid_rrf.py)

## Aggregate results and paired reformulation differences

The change column is everyday minus formal within each method. Hit and reciprocal rank include DEV-04 as a single-chunk miss. Candidate Recall uses the nine covered pairs and the known provisional labels. All labels remain pending human verification.

| Metric | BM25 formal | BM25 everyday | Change | Dense formal | Dense everyday | Change | Hybrid formal | Hybrid everyday | Change |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Hit@5, all ten | 50.0% | 20.0% | −30.0 pp | 50.0% | 40.0% | −10.0 pp | 70.0% | 40.0% | −30.0 pp |
| Hit@10, all ten | 80.0% | 30.0% | −50.0 pp | 70.0% | 50.0% | −20.0 pp | 80.0% | 70.0% | −10.0 pp |
| MRR@10, all ten | 0.4435 | 0.1375 | −0.3060 | 0.1828 | 0.2100 | +0.0272 | 0.3426 | 0.2733 | −0.0693 |
| Candidate Recall@5, nine covered | 55.6% | 22.2% | −33.3 pp | 55.6% | 44.4% | −11.1 pp | 77.8% | 44.4% | −33.3 pp |
| Candidate Recall@10, nine covered | 88.9% | 33.3% | −55.6 pp | 77.8% | 55.6% | −22.2 pp | 88.9% | 77.8% | −11.1 pp |
| MRR@10, nine covered | 0.4927 | 0.1528 | −0.3399 | 0.2031 | 0.2333 | +0.0302 | 0.3807 | 0.3037 | −0.0770 |

Single-chunk evidence coverage was **9/10 pairs** for all methods. The metrics artifact contains per-pair metric differences and hybrid-minus-baseline differences. [Rankings](../results/hybrid-rrf-c-v1/rankings.jsonl) · [Metrics and paired comparisons](../results/hybrid-rrf-c-v1/metrics.json)

## Per-pair evidence ranks

Ranks are for the first sufficient candidate. The last column is everyday minus formal rank for hybrid, where a positive value means a lower placement. The hybrid ranks are within the fused union, which contained 122–160 candidates per query.

| Pair | BM25 formal | BM25 everyday | Dense formal | Dense everyday | Hybrid formal | Hybrid everyday | Hybrid rank change |
|---|---:|---:|---:|---:|---:|---:|---:|
| DEV-01 | 37 | 209 | 33 | 23 | 25 | 62 | +37 |
| DEV-02 | 6 | 32 | 9 | 10 | 5 | 9 | +4 |
| DEV-03 | 2 | 27 | 4 | 4 | 2 | 9 | +7 |
| DEV-04 | — | — | — | — | — | — | — |
| DEV-05 | 1 | 4 | 3 | 17 | 2 | 5 | +3 |
| DEV-06 | 1 | 1 | 3 | 2 | 1 | 1 | 0 |
| DEV-07 | 8 | 159 | 5 | 4 | 3 | 50 | +47 |
| DEV-08 | 7 | 12 | 16 | 13 | 7 | 9 | +2 |
| DEV-09 | 2 | 14 | 2 | 1 | 2 | 5 | +3 |
| DEV-10 | 1 | 8 | 10 | 13 | 4 | 1 | −3 |

DEV-04’s two partial passages ranked **3 and 6** for formal hybrid retrieval and **5 and 8** for everyday hybrid retrieval. Both partial passages are inside the top ten for both formulations. Neither chunk alone contains all six board roles, so the pair remains a single-chunk miss.

## Paired hit transitions

Entries show pair IDs that changed at each cutoff. All other pairs kept their hit or miss status.

| Comparison | Cutoff | Hit → miss | Miss → hit |
|---|---:|---|---|
| BM25 formal → everyday | 5 | DEV-03, DEV-09, DEV-10 | — |
| Dense formal → everyday | 5 | DEV-05 | — |
| Hybrid formal → everyday | 5 | DEV-02, DEV-03, DEV-07 | — |
| BM25 → hybrid, formal | 5 | — | DEV-02, DEV-07 |
| Dense → hybrid, formal | 5 | — | DEV-02, DEV-10 |
| BM25 → hybrid, everyday | 5 | — | DEV-09, DEV-10 |
| Dense → hybrid, everyday | 5 | DEV-03, DEV-07 | DEV-05, DEV-10 |
| BM25 formal → everyday | 10 | DEV-02, DEV-03, DEV-07, DEV-08, DEV-09 | — |
| Dense formal → everyday | 10 | DEV-05, DEV-10 | — |
| Hybrid formal → everyday | 10 | DEV-07 | — |
| BM25 → hybrid, formal | 10 | — | — |
| Dense → hybrid, formal | 10 | — | DEV-08 |
| BM25 → hybrid, everyday | 10 | — | DEV-02, DEV-03, DEV-08, DEV-09 |
| Dense → hybrid, everyday | 10 | DEV-07 | DEV-05, DEV-08, DEV-10 |

### What fusion preserved and recovered

Hybrid preserved all formal BM25 hits at both cutoffs. It advanced DEV-02 and DEV-07 into the top five but pushed formal DEV-05 from rank 1 to 2 and DEV-10 from rank 1 to 4. That helps explain why formal MRR@10 remained 0.1008 below BM25 despite the top-five gain.

Hybrid preserved four of dense retrieval’s five everyday top-ten hits and won three where dense missed. DEV-08 illustrates a joint gain. Its component ranks of 12 and 13 combine to reach hybrid rank 9. DEV-07 illustrates a depth tradeoff. BM25 rank 159 is outside the fusion window, leaving only the contribution from dense rank 4. It falls to rank 50. Everyday DEV-03 also fell from dense rank 4 to hybrid rank 9 while retaining top-ten coverage. The everyday top-five count therefore stayed at four despite an overall top-ten gain.

DEV-01 remained below rank ten in all methods. For the everyday question, its dense rank 23 is the only contribution because BM25 rank 209 is outside the candidate window. Hybrid ranks it 62nd. The ten-pair set is descriptive, and possible additional relevant passages have not been exhaustively adjudicated.

## Offline reproduction

The BM25 top-100 prefixes replayed exactly. All offline cosine top-100 lists matched Qdrant's saved order, with a maximum absolute score difference of 2.01 × 10⁻⁷ across all cached cosine comparisons. The audit stores the input and output hashes and the candidate-set sizes. A clean second run with a different Python hash seed reproduced all four output artifacts byte-for-byte. All **30 tests passed**. [Audit](../results/hybrid-rrf-c-v1/audit.json) · [Saved configuration](../results/hybrid-rrf-c-v1/configuration.json)

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.hybrid_rrf --output results\hybrid-rrf-c-v1-replay
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Stage 4C is complete. Full-corpus processing awaits approval.
