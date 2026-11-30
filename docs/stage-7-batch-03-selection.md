# Stage 7 · Batch 03 held-out source shortlist

The shortlist contains **20 candidates** for independent review, with **4 Federal, 4 Khyber Pakhtunkhwa, 6 Punjab and 6 Sindh**. The target for the final ten is 2 Federal, 2 KP, 3 Punjab and 3 Sindh. Five candidates come from PDFs longer than 40 pages, ranging from 42 to 279 pages. The shortlist includes Acts, Ordinances and Rules.

## Candidate provisions

| ID | Jurisdiction | Instrument | Provision · PDF page | Information need |
| --- | --- | --- | --- | --- |
| B03-01 | Federal | National Agri-trade and Food Safety Authority Act, 2026 | s. 42 · 23 | Disclosure exceptions and consequence |
| B03-02 | Federal | Legal Aid and Justice Authority Act, 2020 | s. 10 · 7 | Revocation trigger and recovery |
| B03-03 | Federal | Sale of Goods Act, 1930 | s. 15 · 8 | Sale by description and by sample |
| B03-04 | Federal | Customs Act, 1969 | s. 33(1) · 68 | Refund claim deadline and trigger |
| B03-05 | KP | Khyber Pakhtunkhwa Maternity Benefits Act, 2013 | s. 6(1)–(2) · 6 | Payment after death, recipients and nonrecovery |
| B03-06 | KP | Khyber Pakhtunkhwa Regulation of Lady Health Workers Program and Employees (Regularization and Standardization) Act, 2014 | s. 3(1)–(3) · 3 | Program status, purpose and duration |
| B03-07 | KP | Khyber Pakhtunkhwa Service Tribunals Act, 1974 | s. 3(1)–(2) · 3 | Tribunal establishment and exclusive subject jurisdiction |
| B03-08 | KP | Khyber Pakhtunkhwa Mines Safety Inspection and Regulation Act, 2019 | s. 24 · 21 | Canteen threshold, standard and duty |
| B03-09 | Punjab | Punjab Agricultural Development and Supplies Corporation Act, 1973 | s. 24 · 10 | Annual reporting and Gazette publication |
| B03-10 | Punjab | Provincial Employees’ Social Security Ordinance, 1965 | s. 41(1) · 17 | Disablement gratuity and rate-setting |
| B03-11 | Punjab | Punjab Specialized Medical Institutions Act 2025 | s. 3(1) · 3 | Designation and public-funding condition |
| B03-12 | Punjab | Punjab Commission for Regularization of Irregular Housing Schemes Act 2021 | s. 8(1)–(2) · 7 | Applicant eligibility and cutoff |
| B03-13 | Punjab | Punjab Horse-Race Betting Tax Act, 1958 | s. 4-B · 4 | Collector remuneration |
| B03-14 | Punjab | Town Improvement Act, 1922 | s. 26 · 12 | Displacement and discretionary rehousing |
| B03-15 | Sindh | Partnership Act, 1932, Sindh insertion | s. 75(1)–(4) · 29 | Appeal authority, decision timeline and hearing exception |
| B03-16 | Sindh | Sindh Civil Courts Ordinance, 1962 | s. 7-A · 7 | Transfer of pending cases |
| B03-17 | Sindh | Stamp Act, 1899, Sindh-adapted text | s. 2(11) · 8 | Meaning of duly stamped |
| B03-18 | Sindh | Sindh Arms Rules, 2018 | r. 32 · 41 | Limit on implementation orders |
| B03-19 | Sindh | Sindh Incumbered Estates Act, 1896 | s. 26 · 12 | Discharge by statutory manager’s receipt |
| B03-20 | Sindh | Sindh Revenue Jurisdiction Act, 1876 | s. 11 · 6 | Exhaustion of available appeals before suit |

## Selection and reproducibility

- The replay verifies the manifest, pages and chunks against their frozen Stage 5 SHA-256 values. It pre-excludes 57 distinct source IDs, covering the entire Stage 4 prototype manifest, the recorded Stage 4 development evidence sources and every candidate in the two earlier shortlists. The JSON hashes these exclusion inputs. The file also records the previous-PDF checksum, normalized title/provision and passage screens through the replay code. The repository's Stage 4 pair file records ten pairs. The additional drafted pairs described in the request were unavailable as a separate comparison file, so the whole Batch 01 and Batch 02 shortlists were excluded as a broader source filter.
- Within each folder-label stratum, eligible rows have no extraction error and at least one page. Short PDFs have 1–40 pages and long PDFs have at least 41 pages. The queue sorts by SHA-256 of the UTF-8 string `20261203:<document_id>`, then by document ID. The short/long prefixes are 6/1 Federal, 6/1 KP, 9/2 Punjab and 14/11 Sindh. A supplemental four-file geographic scope screen added historical leads across folders because many Sindh-folder residuals contained federal material. The filenames locate those leads in the frozen manifest. Printed extent, enacting text or Gazette attribution establishes the selected provision’s scope.
- Screening selected provisions purposively from these queues. The audit gives 34 reviewed rejections, chiefly federal or mixed material in provincial compilations, unresolved territorial adaptations, overlapping topics and instrument families, omnibus amendments and a repeal instrument. These 34 are separate from the 57 prior source IDs excluded before review. The screen distinguishes closely related subjects, including case transfer versus appeal procedure, and displacement versus regularization. It does not establish corpus-wide novelty against material outside the recorded exclusions.
- Each selected local PDF matched its original SHA-256. The replay confirmed the printed identity and scope anchors and reproduced the frozen cleaned text on the relevant pages. The JSON preserves the native extraction’s words and punctuation with whitespace collapsed and records half-open page character spans and each overlapping frozen chunk ID. Nineteen excerpts have full coverage in one chunk. **Both partial chunks for B03-01** are required to cover s. 42, including the opening condition, exceptions and consequence.
- The replay produced byte-identical JSON with SHA-256 `0c2d17e2a9fde855332214a53345848ab35e1a3e2e789e1c3f94010ed3f0f641`. All 36 tests passed, including the three Batch 03 tests and the Stage 5 frozen-configuration regression.

## Independent review priorities

- **B03-01 and B03-05:** Check the access-to-information qualification and complete two-chunk coverage for B03-01. Check the payment events and sections 4 and 5 cross-references for B03-05.
- **B03-04, B03-07, B03-08 and B03-10:** Compare the Customs refund edition markers and adjacent provisions, the tribunal page’s interposed marginal heading, the mines Act’s printed 2019 short title versus its 2020 enactment number, and the social security text’s territorial extent versus notification-based application.
- **B03-12 and B03-14:** Distinguish the substituted text from the superseded footnote in B03-12 and check the territorial exception and notice-dependent commencement in B03-14.
- **B03-15 through B03-20:** Check local amendment attribution and commencement context for B03-15 and B03-16. Check the merged extent wording and separately sourced electronic-stamp definition for B03-17, the apparent grammatical error in B03-18, and the historical territorial wording in B03-19 and B03-20. All selections describe the printed frozen edition. Current legal force awaits independent review.

The source selection generated no questions, paraphrases or retrieval rankings. Stage 6 indexing remains paused.

[Structured shortlist and exclusions](../evaluation/stage7-batch03-candidates.json) · [Replay code](../src/legal_retrieval/stage7_batch03.py)

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.stage7_batch03 --dataset data\processed\stage5-c-v1 --corpus 'D:\Uplaw-Data' --output data\processed\stage7-b03-check.json
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluation\stage7-batch03-candidates.json','data\processed\stage7-b03-check.json'
```
