# Stage 7 ? Batch 04 held-out source shortlist

**20 candidate provisions** are ready for independent review. The shortlist has **4 Federal, 4 Khyber Pakhtunkhwa, 6 Punjab and 6 Sindh** candidates. The final ten target is 2 Federal, 2 KP, 3 Punjab and 3 Sindh.

The shortlist contains 15 Acts, 4 Ordinances and 1 Regulation. Eight source PDFs exceed 40 pages. The source PDFs span 4?326 pages. Coverage is for the complete selected excerpt in frozen Stage 5 chunks. Thirteen excerpts have single-chunk coverage. Seven require two chunks and neither partial chunk by itself covers the full passage.

| ID | Jurisdiction | Instrument | Provision ? PDF page(s) | Information need | Chunks needed |
| --- | --- | --- | --- | --- | --- |
| B04-01 | Federal | Inspection Agencies (Registration and Regulation) Ordinance, 1981 | s. 5 ? 3 | Registration bar | 1 |
| B04-02 | Federal | National Institute of Oceanography Act, 2007 | s. 21 ? 11 | Vesting of research rights | 1 |
| B04-03 | Federal | Limitation Act, 1908 | s. 14 ? 8 | Excluding time spent in a proceeding before another forum | 2 required |
| B04-04 | Federal | Pakistan Merchant Shipping Ordinance, 2001 | s. 26 ? 40?41 | Replacement and provisional certificates | 2 required |
| B04-05 | KP | Khyber Pakhtunkhwa Registration of Brick Kilns Act, 2024 | s. 6 ? 4 | Certificate duration and renewal | 1 |
| B04-06 | KP | Khyber Pakhtunkhwa Delimitation of Local Councils Act, 2015 | s. 10 ? 5 | Village and neighbourhood boundary units and waiver | 1 |
| B04-07 | KP | Shaheed Benazir Bhutto University, Sheringal Regulation, 2009 | s. 5 ? 8?9 | Non-discrimination, fee increases and financial aid | 2 required |
| B04-08 | KP | Khyber Pakhtunkhwa Sales Tax on Services Act, 2022 | s. 23 ? 25 | Allocation of tax on business transfer | 1 |
| B04-09 | Punjab | Government Sadiq College Women University Bahawalpur Act 2012 | s. 9 ? 6 | Inquiry, directions and setting aside decisions | 2 required |
| B04-10 | Punjab | Punjab Pre-emption Act 1991 | s. 13 ? 5 | Demand sequence, time and postal exception | 2 required |
| B04-11 | Punjab | Punjab (Multan) Timber Market Act, 1973 | s. 4 ? 3 | Allotment functions and building conditions | 1 |
| B04-12 | Punjab | Notaries Ordinance 1961 | s. 9 ? 5 | Certificate requirement and clerk exception | 1 |
| B04-13 | Punjab | Punjab Irrigation, Drainage and Rivers Act 2023 | s. 32 ? 20 | Quality duty, seasonal report and public inspection | 1 |
| B04-14 | Punjab | Ravi Urban Development Authority Act 2020 | s. 33 ? 16 | Joint venture, outsourcing and procurement powers | 1 |
| B04-15 | Sindh | Code of Criminal Procedure, 1898 | s. 144(6) ? 78 | Duration and Gazette exception | 1 |
| B04-16 | Sindh | Land Control (Karachi Division) Act, 1952 | s. 6 ? 5 | Application, decision and cancellation of permission | 1 |
| B04-17 | Sindh | Sind Textile Board Ordinance, 1949 | s. 14 ? 5 | Dissolution routes, timing and interim duties | 2 required |
| B04-18 | Sindh | Karachi Electricity Control Act, 1952 | s. 5 ? 3 | Continuing effect of earlier orders | 1 |
| B04-19 | Sindh | Insolvency (Karachi Division) Act, 1909 | s. 14 ? 13 | Debtor petition eligibility and repeat-petition leave | 1 |
| B04-20 | Sindh | Karachi Hotels and Lodging Houses (Control) Act, 1950 | s. 11 ? 6 | Guest eviction protection, exceptions and process | 2 required |

## Selection and exclusions

- The replay checked the recorded SHA-256 for the Stage 5 manifest, page export and chunk export. It excluded 77 prior source IDs covering the complete Stage 4 prototype, the repository's development evidence sources and every candidate in Batches 01?03. The replay also excludes prior PDF hashes, checks normalized instrument titles and base provision identifiers, and rejects selected excerpts with normalized token-sequence similarity of 0.80 or higher. The repository development file records ten Stage 4 pairs. The conservative source exclusions also cover the entire Batch 01 shortlist.
- Seed **440731** orders eligible rows by SHA-256 of the UTF-8 string `440731:<document_id>` and then by document ID. The initial strata use manifest jurisdiction and PDF length of up to 40 pages or above 40 pages. Each federal, KP and Punjab stratum contributes its first ten eligible review entries. The remaining 12 short and 9 long Sindh-folder entries were screened. The supplemental screen adds twelve eligible unqueued filename leads containing Sind, Sindh or Karachi, in seeded order. Filenames locate leads. Printed operative text, extent or promulgating authority determines the selected jurisdiction.
- All 93 screened records have recorded dispositions. The 73 rejected queue entries include federal or general compilations in the Sindh folder, historical scope and amendment ambiguities, overlapping instrument families and less distinct information needs. The shortlisted records were selected purposively after review of the seeded queues. The historical Karachi instruments are classified by their printed territorial scope, which does not imply modern province-wide application.
- This batch covers research ownership, maritime registration, electoral geography, higher education access, pre-emption, procurement, electricity administration and insolvency. The KP university regulation supplies a verified different instrument type. Remaining Rules leads were companion, overlapping or lacked sufficient province-specific support.

## Evidence and verification

- The replay verified all 20 original PDF checksums and matched the selected original pages' re-extracted cleaned text to the frozen records. Quoted evidence preserves the extracted wording and punctuation with whitespace normalized. The two page-spanning provisions retain separate physical-page spans and omit the continuation header where present. Offsets refer to the frozen cleaned page text and are half-open.
- Each chunk is marked full only if it covers every evidence span. The seven two-chunk candidates are **B04-03, B04-04, B04-07, B04-09, B04-10, B04-17 and B04-20**. The excerpt coverage judgment is separate from legal sufficiency where interpretation depends on a cited definition, cross-reference or applicable edition.
- The second replay produced byte-identical JSON with SHA-256 `4646d87543a290231f12b28045a2694b42e8abde5b4c50041eeb21b362b0d767`. All 40 tests passed, including the Stage 5 frozen-configuration regression and four focused Batch 04 tests.

## Independent review priorities

- Compare the truncated operative title line in **B04-01** with the printed heading and Gazette commencement provision. For **B04-03** and **B04-04**, verify apparent extraction or transcription errors, including the shipping officer descriptions across PDF pages 40?41.
- Confirm the institution's applicable charter for **B04-07**, the date and enactment designation of **B04-09**, the statutory demand spellings in **B04-10**, and the substituted section versus the superseded footnote in **B04-14**.
- Check the locally attributed Sindh amendment, duration wording and later editions for **B04-15**. Confirm the historical territorial scope, operation and legal-version dependencies for **B04-16 through B04-20** against the selected originals. Current legal force remains for independent review.

No questions, paraphrases or retrieval rankings were generated. Stage 6 indexing remains paused.

[Structured shortlist and rejection audit](../evaluation/stage7-batch04-candidates.json) ? [Replay code](../src/legal_retrieval/stage7_batch04.py)

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.stage7_batch04 --dataset data\processed\stage5-c-v1 --corpus 'D:\Uplaw-Data' --output data\processed\stage7-b04-check.json
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluation\stage7-batch04-candidates.json','data\processed\stage7-b04-check.json'
```
