# Research decision log

## Stage 1 approved

- The study compares BM25, Gemini dense retrieval with Qdrant Cloud, and BM25–dense Reciprocal Rank Fusion on identical frozen chunks. The research question concerns paired formal and everyday prompts.
- The locked preprocessing configuration uses recursive character splitting with a 1,500-character size and 200-character overlap. Statutory section detection is optional metadata.
- The evaluation target is 20 development pairs and 80 held-out test pairs. Evidence verification and independent review are tracked separately.

## Stage 2 approved scope

- Use the 2,270 extracted PDFs as the candidate corpus. Compute SHA-256 for the candidate inventory and report exact duplicates. Extract and chunk only the prototype sample.
- Include development documents 586, 585, 581, and 1487. Verify their title and Act number on page 1. Sample across all four source folders.
- Preserve extractable text from mixed documents. A page with missing text or an extraction error ends a text run. Store original extracted and cleaned text together as separate fields in each page record.

## Stage 2 implementation decisions

- Use PyMuPDF 1.26.7 for local native-order text extraction and LangChain Text Splitters 1.0.0 for recursive splitting. Use standard-library `unittest` and SQLite for testing and checkpoints.
- Clean line endings and outer ASCII layout whitespace only. Retain hyphens, internal whitespace, punctuation, statutory identifiers, and apparent headers or footers.
- Keep the prior separator order. Capture offsets as the splitter merges fragments so repeated text retains its source position. The overlap setting is a target bounded by the separator structure. Chunk IDs include the document path-based ID, PDF checksum, method ID, and text span.
- Record duplicate checksums alongside distinct source paths. Review the research treatment of duplicated content and repeal notices before freezing the corpus.

## Stage 3 approved scope and findings

- Deduplicate by exact SHA-256, using the lexically first corpus-relative path as canonical and preserving alternate paths. Distinct hashes remain distinct candidates.
- Exclude confirmed repeal-only notices, image-only PDFs and unreadable PDFs. Retain substantive statutory text irrespective of repeal and record documented repeal evidence. Missing-text pages remain chunk boundaries.
- The single-chunk evidence audit found eight provisional matches and two pairs with split context. Candidate labels remain pending user review. The locked chunk size and overlap are unchanged.
- Use measured sample data to estimate corpus size, cost and storage. Record the token conversion and Qdrant overhead as planning assumptions.

See the [Stage 3 report](stage-3-report.md).

## Stage 3A chunking sensitivity

- Four isolated configurations were compared on the same ten development pairs and four KP statutes. A and B covered eight pairs. C and D covered nine. DEV-04 remained split, while C and D covered DEV-10 with the existing evidence criterion.
- C is recommended for approval. The locked 1,500/200 configuration remains in effect pending that decision. [Stage 3A report](stage-3a-report.md)

## Stage 4A approved decisions

- Configuration C is approved for the retrieval prototype. Use the versioned 2,000/200 chunk export as the shared BM25, dense and hybrid input. Preserve earlier exports and experiments.
- Keep DEV-04 as a single-chunk evidence coverage failure. Record both partial chunks separately. Candidate relevance labels await human verification.
- Record BM25 development scores as a descriptive baseline with fixed parameters. [Stage 4A report](stage-4a-report.md)

## Stage 4B provider revision

- Use OpenAI `text-embedding-3-small` at 1,536 dimensions and cosine similarity for the dense prototype. Start with synchronous batches of 64 texts and use the Configuration C frozen inputs and Stage 4A evaluation protocol.
- The Gemini preflight is historical. The user confirmed the OpenAI US$0.10 prototype spending cap and the dedicated Qdrant collection. Conservative adaptive limiting is approved when exact project quotas are unavailable. [Historical Gemini preflight](stage-4b-gemini-preflight.md) · [OpenAI preflight](stage-4b-openai-preflight.md)
- Stage 4B completed on the frozen Configuration C dataset using exact Qdrant cosine search. Authenticated OpenAI responses reported 5,000 RPM and 1,000,000 TPM. Preserve the separate BM25 and dense scoring artifacts. [Stage 4B report](stage-4b-report.md)

## Stage 4C fixed fusion

- Compare offline RRF with constant 60, depth 100 per component, equal weights, one-based ranks, and ascending chunk ID ties. Keep DEV-04 in all-pair metrics as a single-chunk miss.
- Hybrid preserved BM25’s eight formal top-ten hits and reached seven everyday top-ten hits. Keep the original component rankings and the fixed fusion settings. [Stage 4C report](stage-4c-report.md)

## Stage 5 preprocessing regression

- The Stage 5 command passes Configuration C explicitly as `chunk_size=2000` and `chunk_overlap=200` through the existing preprocessing pipeline. Its regression test extracts the four development statutes into a temporary output and checks all 168 chunk records against the frozen Configuration C export.
- Stage 5 locally prepared 2,208 eligible documents and 57,936 chunks. Freeze the versioned Stage 5 export and keep it separate from the Stage 4 prototype. Full-corpus indexing awaits approval. [Stage 5 report](stage-5-report.md)
