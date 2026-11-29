# Stage 5 · Local full-corpus preparation

Before starting the full run, `test_stage5_reproduces_frozen_configuration_c` executed without a skip and passed in 3.498 seconds. It matched all 168 chunk records from the four development statutes, including text, identifiers, offsets and provenance. The full test suite also passed all 31 tests.

## Corpus and exports

The 2,270 current PDF paths matched the Stage 2 checksum inventory. Stage 5 verified the selected canonical files against that inventory. The 49 alternate paths were separately rehashed and matched their respective canonical files. The run used the existing canonicalization and eligibility rules, with Configuration C passed explicitly as 2,000 characters and 200 overlap.

| Corpus measure | Count |
|---|---:|
| Canonical candidates | 2,221 |
| Eligible documents | 2,208 |
| Excluded documents | 13 |
| Recorded pages, including excluded documents | 34,733 |
| Pages with extracted text | 34,175 |
| Chunks | 57,936 |
| Chunks spanning adjacent pages | 1,040 |

The eligible sources were 969 Federal, 564 Khyber Pakhtunkhwa, 636 Punjab and 39 Sindh. The pipeline retained 15 mixed text and image PDFs and 386 text PDFs with gaps. It excluded eight entirely image-only PDFs, three files the parser identified as non-PDF despite their extension, and two repeal notices containing no substantive statutory text. It retained substantive repealed material and carried forward the documented historical repeal flag for the Industrial Relations Act, 2008.

The page export records 162 image-bearing pages without extractable text and 396 other pages without text. These pages interrupt contiguous text runs. MuPDF emitted format diagnostics during extraction. The audit establishes consistency between the extracted pages and chunks. Page-level fidelity to the rendered originals and legal validity were not reviewed across the full corpus.

The first PowerShell invocation reported a nonzero wrapper status despite logging dataset publication. A direct rerun recognized the completed dataset and exited successfully. The checkpoint replay and export audit independently verified completeness.

[Corpus manifest](../data/processed/stage5-c-v1/corpus_manifest.jsonl) · [Page export](../data/processed/stage5-c-v1/pages.jsonl) · [Chunk export](../data/processed/stage5-c-v1/chunks.jsonl) · [Exclusions](../data/processed/stage5-c-v1/excluded_documents.csv) · [Processing configuration](../data/processed/stage5-c-v1/processing_config.json)

## Local token counts

| Measure | Observed value |
|---|---:|
| Chunk characters | 84,204,496 |
| Document input tokens | **20,400,991** |
| Largest single chunk | 1,721 tokens |
| Largest sequential 64-chunk batch | 82,113 tokens |

Counts use `tiktoken 0.12.0` and `cl100k_base` on exact exported text, including overlap. They are local counts for corpus documents. Token counting generated no embeddings and incurred no API charges. [Per-chunk token counts](../data/processed/stage5-c-v1-audit/chunk-token-counts.jsonl) · [Token summary](../data/processed/stage5-c-v1-audit/token-summary.json)

## Reproducibility

- The full-corpus method ID matches frozen Configuration C. The four development statutes again reproduced all 168 full chunk records in the full export.
- The audit checked all 57,936 unique IDs, offsets, text slices, size and overlap limits, coverage of extracted non-whitespace text, and page provenance. It also checked the manifest counts and exclusions.
- Re-exporting the SQLite checkpoint reproduced all five published corpus files byte-for-byte. This validates checkpoint export reproducibility. The fresh PDF extraction regression covers the four development statutes.
- The Stage 4 inputs and hybrid outputs still match the recorded hashes. The Stage 5 chunk export SHA-256 is `1eb2b38efd2e25839ab969c199792c673c5fc6ef87bef90f8cd4a6d43d9cfc2c`. [Reproducibility audit](../data/processed/stage5-c-v1-audit/audit.json)

From the project root, use a new output version for a fresh extraction and a new audit output path. The Stage 5 source list was derived from the canonical checksum inventory, preserving the four verified development records and the documented 2008 repeal reference.

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.stage5 --corpus 'D:\Uplaw-Data' --sample data\processed\stage5-sources-v1.json --inventory data\processed\candidate-inventory-v1\checksums.jsonl --output data\processed\stage5-c-v1
.\.venv\Scripts\python.exe -m src.legal_retrieval.audit_stage5 --dataset data\processed\stage5-c-v1 --output data\processed\stage5-c-v1-audit-replay
```

Stage 5 is complete. The corpus files, checkpoint and audit outputs remain local. Qdrant was untouched. Full-corpus indexing awaits approval.
