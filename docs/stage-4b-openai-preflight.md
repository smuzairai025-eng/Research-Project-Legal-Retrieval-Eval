# Stage 4B OpenAI preflight

29 November 2026

The active configuration is **OpenAI `text-embedding-3-small`**, 1,536 dimensions, cosine similarity, and synchronous multi-input requests starting at 64 texts. The configured target is 800,000 tokens per minute and maximum concurrency is five. A verified project limit below the target will take precedence. OpenAI documents unit-length embeddings. The run will validate response indexes, dimensionality, finite values and vector norms. Inputs exceeding limits will fail validation before an embedding request. [Active configuration](../configs/stage-4b-openai-v1.json) · [OpenAI embeddings guide](https://developers.openai.com/api/docs/guides/embeddings)

## Frozen inputs and limits

The frozen chunk SHA-256 matches Stage 4A, `e5cbaa3bd1d8db0d38f136c9322e883a5aecd9963f926243daaf6bdff93bdbab`. The same 20 question formulations and provisional labels have SHA-256 `0f8104358c85003e4c5fb911649408d6b7ba1f602de57880e3bd9786f78b36f6`. DEV-04 remains a single-chunk coverage failure with separate partial evidence. Stage 4A and earlier runs are preserved.

| Inputs | Count | Local tokens | Largest input | Largest initial request |
|---|---:|---:|---:|---:|
| Documents | 890 | 300,108 | 719 | 25,064 |
| Queries | 20 | 594 | 50 | 594 |
| **Total** | **910** | **300,702** | | |

Counts use `tiktoken==0.12.0` and `cl100k_base` over the unchanged input strings. All inputs are below the documented 8,192-token per-input limit, and all initial requests are below 300,000 tokens and 2,048 inputs. Fourteen document requests and one query request are expected before adaptation or retries. [Measured token counts](../configs/stage-4b-openai-token-counts-v1.json) · [Embeddings request limits](https://developers.openai.com/api/reference/resources/embeddings/methods/create)

## Cost

The published synchronous rate is **US$0.02 per million input tokens**. The prototype estimate is **US$0.006014** before retries, based on the exact local count. Actual billed usage will come from OpenAI response usage and any available usage or billing records after approval.

The full-corpus document estimate is **15,856,855 tokens and US$0.317** before retries. It scales Stage 3's estimated Configuration C total of 67.77 million chunk characters by the measured prototype document token-to-character ratio. The estimate excludes future questions, repeated indexing and infrastructure charges. It is an extrapolation from sampled extraction and chunking. [OpenAI pricing](https://developers.openai.com/api/docs/models/text-embedding-3-small)

## Authenticated read-only verification

| Check | Result |
|---|---|
| OpenAI credential and model visibility | Authenticated `GET /v1/models/text-embedding-3-small` returned HTTP 200 and the exact model ID. |
| Actual project rate limits | Model metadata returned no rate-limit headers. The approved run verified 5,000 RPM and 1,000,000 TPM from embedding response headers. No daily limit was independently established. |
| Qdrant credential and collection name | Authenticated collection list returned HTTP 200. `pklr_openai_small_c_v1_stage4b` was absent from the list visible to the configured key. The creation step must still guard against an existing collection. |
| Qdrant cluster capacity | Authenticated `/sys_metrics` returned HTTP 200. The reported disk capacity was 3.86 GiB with about 52 KiB used. Reported memory limit was 1.14 GiB with 19.14 MiB container working set. The raw dataset vectors are 5.21 MiB for one copy, plus IDs, metadata and storage overhead. The measured headroom is sufficient for the prototype at preflight. |

The credentials remained local. Preflight sent no embedding inputs, created no collection, and incurred no embedding charges. The approved execution subsequently returned authenticated rate-limit headers of 5,000 RPM and 1,000,000 TPM. Daily project limits were not independently established. [Final run report](stage-4b-report.md) · [OpenAI rate-limit guide](https://developers.openai.com/api/docs/guides/rate-limits) · [Project rate-limit API](https://developers.openai.com/api/reference/go/resources/admin/subresources/organization/subresources/projects/subresources/rate_limits) · [Qdrant cluster metrics](https://qdrant.tech/documentation/cloud/cluster-metrics-reference/)

## Approval and execution limits

The user confirmed approval for **US$0.10** in prototype OpenAI embedding charges, including retries, and creation of **`pklr_openai_small_c_v1_stage4b`** on the configured cluster. The configured project key has no admin key or project ID for the administrative limits endpoint. The user approved proceeding under conservative adaptive limits if exact project quotas are unavailable. Start at 30,000 TPM and 8 RPM with one synchronous request at a time. Use runtime limit headers to adapt, cap throughput at the requested 800,000 TPM, and back off on transient throttling.

## Reproduce the local count

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-stage4b-preflight.txt
.\.venv\Scripts\python.exe -m src.legal_retrieval.embedding_preflight
```

The first tokenizer initialization may fetch the public encoding file. Token counting happens locally, and sends no research text to OpenAI. [Historical Gemini preflight](stage-4b-gemini-preflight.md)
