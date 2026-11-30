# Stage 7 Batch 06 held-out source shortlist

**20 provisions** are ready for independent review, with **4 Federal, 4 Khyber Pakhtunkhwa, 6 Punjab and 6 Sindh**. The final ten-source target is 2 Federal, 2 KP, 3 Punjab and 3 Sindh. The shortlist includes 16 Acts and four Ordinances. Five sources exceed 40 PDF pages. Source lengths range from 2 to 108 pages.

| ID | Jurisdiction | Instrument | Provision and PDF page(s) | Information need | Chunks needed |
| --- | --- | --- | --- | --- | --- |
| B06-01 | Federal | Legal Tender (Inscribed Notes) Ordinance, 1977 | s. 3, 2 | Loss of tender status, exemption and advance exchange | 2 |
| B06-02 | Federal | System of Sardari (Abolition) Act, 1976 | ss. 3-4, 1-2 | Restrictions and government allowance saving | 2 |
| B06-03 | Federal | Securities and Exchange Commission of Pakistan Act, 1997 | s. 32(1)-(4), 29 | Examination, correction and recording a refusal | 1 |
| B06-04 | Federal | Banking Companies Ordinance, 1962 | s. 31(9)-(14), 36-37 | Competing claims, discharge and nonresident procedure | 3 |
| B06-05 | KP | Khyber Pakhtunkhwa Animals Feed Stuff and Compound Feed Act, 2024 | ss. 6-7, 6 | Suspension and cancellation safeguards | 1 |
| B06-06 | KP | Khyber Pakhtunkhwa Senior Citizens Act, 2014 | s. 9, 6-7 | Card eligibility and statutory privileges | 3 |
| B06-07 | KP | Khyber Pakhtunkhwa Control of Advertisements relating to Medicines Act, 1946 | s. 3(i), 2-3 | Publication restriction and professional distribution exception | 2 |
| B06-08 | KP | Khyber Pakhtunkhwa Wildlife and Biodiversity (Protection, Preservation, Conservation and Management) Act, 2015 | s. 52, 26 | Evidence-taking powers and limits | 2 |
| B06-09 | Punjab | Punjab Safe Medical Supplies Authority Act 2018 | s. 5, 5 | Disqualification and conflict disclosure | 1 |
| B06-10 | Punjab | Punjab Tobacco Vend Act, 1958 | s. 3, 4 | Dealer licence requirement and grower condition | 1 |
| B06-11 | Punjab | Punjab Minor Mineral (Cancellation of Leases) Act, 1977 | s. 4, 3-4 | Compensable works, review deadline and finality | 2 |
| B06-12 | Punjab | Punjab Hepatitis Act 2018 | s. 17, 6 | Responsibility and time limit after admission | 1 |
| B06-13 | Punjab | Punjab Lands Improvement Tax Act, 1975 | ss. 3-5, 3 | Scheduled areas, tax liability and arrears recovery | 1 |
| B06-14 | Punjab | Sikh Gurdwaras Act, 1925 | ss. 142-143, 54 | Standing, relief, advance notice and appeal | 2 |
| B06-15 | Sindh | Karachi Port Security Force Ordinance, 2002 | s. 16, 10 | Good-faith immunity and derivative instruments | 1 |
| B06-16 | Sindh | Karachi Electric Supply Corporation (Removal from Service) Ordinance, 1999 | s. 2, 2 | Retirement, notice and show-cause period | 1 |
| B06-17 | Sindh | Degree Awarding Status to Dawood College of Engineering and Technology, Karachi Act, 2010 | s. 33, 25 | Appeal forum by originating decision maker | 1 |
| B06-18 | Sindh | Karachi Rent Restriction Act, 1953 | s. 6, 7 | Deduction, cost ceiling and prior permission | 1 |
| B06-19 | Sindh | Dekkhan Agriculturists’ Relief Act, 1879 | s. 22, 15 | Protected property, mortgage exception and limited possession | 1 |
| B06-20 | Sindh | Forest Act, 1927 | s. 28, 14 | Assignment, cancellation and applicable management rules | 2 |

## Selection and exclusions

- The replay verifies the frozen Stage 5 manifest, pages and chunks against their recorded SHA-256 values. It excludes extraction failures, empty documents and 117 prior source IDs and their PDF checksums. This covers the Stage 4 prototype and recorded development evidence sources and the complete Batch 01-05 shortlists. The repository development file records ten Stage 4 pairs. The broader source-level filter also excludes the entire Batch 01 shortlist. IDs, original checksums, normalized titles, provision references and token-sequence similarity are checked. Exact matches and normalized similarity ratios of at least 0.80 trigger the passage screen.
- The fixed seed **660419** ranks eligible rows by SHA-256 of the UTF-8 string `660419:<document_id>` and then document ID. Folder labels define initial queues only. The federal, KP and Punjab queues each contribute ten documents per 1-40 and over-40-page stratum. The review also includes the 12 remaining short and eight long Sindh-folder records, five geographic filename leads, and five recorded document leads from a search of frozen pages for operative extent and amendment attribution. Printed scope and instrument identity determine final classifications.
- Selection was purposive. Reviewing prior information needs favored procedural protections and remedies such as correction of an investigative statement, senior card benefits, suspension safeguards, mine-lease compensation review, trust remedies and tenant repair deductions. The 70 rejected records have individual dispositions in the JSON. Principal reasons were insufficiently localized scope, prior instrument families, redundant subjects, and uncertainty about compilation or legal version. Available Rules copies overlapped prior sources or lacked verified local scope for a distinct need. The shortlist contains no eligible Rules or Regulations selected from these queues.

## Evidence and replay

- All 20 original PDF checksums matched. The replay verified printed identity and territorial anchors and compared re-extracted cleaned text with the frozen pages. The JSON preserves the supporting wording with whitespace normalized and records one-based pages, half-open cleaned-page offsets and full or partial coverage for all overlapping chunks. It identifies external dependencies separately from excerpt coverage.
- Eleven excerpts fit in one chunk. Seven require two chunks, and **B06-04** and **B06-06** each require three. Five excerpts span two physical pages. Minimum sets cover every non-whitespace character of the selected excerpt. Ties use the lexicographically earliest sorted list of chunk IDs.
- A separate replay produced byte-identical JSON with SHA-256 `9f907f114e8b9dd5cb3374faadc354fa004660371033b252753173ee3785178e`. All 46 local tests passed, including the executed Stage 5 Configuration C regression, three new Batch 06 tests, and four pre-existing local Batch 04 tests.

## Independent review priorities

- **B06-01, B06-04 and B06-07:** Verify the currency heading and notice, the banking amendment and apparent editorial wording, and the medicine advertising proviso and split words at the page break.
- **B06-06, B06-09, B06-11 and B06-14:** Review implementation rules for senior cards, the printed conjunction and commencement for the medical supplies authority, the historical compensation scheme, and the Gurdwara notice and remedies in the applicable edition.
- **B06-15 through B06-18:** The port ordinance is limited to Karachi Port. The federal utility and college enactments are classified here by their operative application to the named Karachi entities. The rent text uses the historical Karachi Division extent, and its cost-limit word needs visual comparison. These classifications do not establish general provincial application.
- **B06-19 and B06-20:** The Dekkhan Act records a Sindh amendment and notification-dependent extension. Confirm that section 22 was extended to the relevant territory before final selection. The Forest Act expressly includes Sindh in a shared historical extent clause. Check the applicable provincial edition. Current legal force remains unverified.

Work stopped at source selection. Stage 6 indexing remains paused.

[Structured shortlist and exclusions](../evaluation/stage7-batch06-candidates.json) | [Replay code](../src/legal_retrieval/stage7_batch06.py)

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.stage7_batch06 --dataset data\processed\stage5-c-v1 --corpus 'D:\Uplaw-Data' --output data\processed\stage7-b06-check.json
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluation\stage7-batch06-candidates.json','data\processed\stage7-b06-check.json'
```
