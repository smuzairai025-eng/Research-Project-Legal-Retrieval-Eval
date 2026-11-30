# Stage 7 Batch 07 held-out source shortlist

**20 provisions** are ready for independent review, with **4 Federal, 4 Khyber Pakhtunkhwa, 6 Punjab and 6 Sindh**. The final ten-source target is 2 Federal, 2 KP, 3 Punjab and 3 Sindh. The shortlist includes 15 Acts, four Ordinances and one Order. Four PDFs exceed 40 pages. Source lengths range from 3 to 101 pages.

| ID | Jurisdiction | Instrument | Provision and PDF page(s) | Information need | Chunks needed |
| --- | --- | --- | --- | --- | --- |
| B07-01 | Federal | Stock Exchanges (Corporatisation, Demutualization and Integration) Act, 2012 | s. 22, 17 | Sale approval and restricted asset use | 1 |
| B07-02 | Federal | Ex-employees of the Former Government of East Pakistan (Appointment to Federal Posts) Ordinance, 1983 | ss. 3-5, 2-3 | Appointment, seniority, and pension credit | 2 |
| B07-03 | Federal | Qanun-e-Shahadat Order, 1984 | arts. 123-124, 54 | Burden of proof for life or death | 1 |
| B07-04 | Federal | Regulation of Generation, Transmission and Distribution of Electric Power Act, 1997 | s. 39, 42 | Complaint standing and procedural safeguards | 1 |
| B07-05 | KP | Khyber Pakhtunkhwa Apprenticeship Act, 2022 | s. 4, 3-4 | Termination, grievance and resulting employer or apprentice liability | 2 |
| B07-06 | KP | Khyber Pakhtunkhwa Supervision of Curricula, Textbooks and Maintenance of Standards of Education Act, 2011 | s. 5, 3 | Written complaint prerequisite | 1 |
| B07-07 | KP | Khyber Pakhtunkhwa Faculty of Paramedical and Allied Health Sciences Act, 2016 | s. 4(s), 5 | Practice certificate, qualifying status and supervision | 1 |
| B07-08 | KP | Khyber Pakhtunkhwa Water Act, 2020 | s. 48, 35 | Required conservation considerations and public access | 1 |
| B07-09 | Punjab | Punjab Government Employees Welfare Fund Ordinance, 1969 | s. 6, 5-6 | Contribution, fallback remittance and recovery with interest | 2 |
| B07-10 | Punjab | Punjab Fertilizers Control Act 2025 | s. 19, 8 | Receipt entitlement and mandatory fields | 1 |
| B07-11 | Punjab | Punjab Board of Technical Education Ordinance, 1962 | ss. 24-25, 10 | Monetary restrictions, exceptions and membership disqualification | 1 |
| B07-12 | Punjab | Punjab Jinnah Abadis for Non-proprietors in Rural Areas Act 1986 | s. 6, 4 | Hearing and opportunity to rectify before resumption | 1 |
| B07-13 | Punjab | Punjab Firewood and Charcoal (Restriction) Act, 1964 | s. 3, 3-4 | Prohibition, categorical exceptions and notified permission | 2 |
| B07-14 | Punjab | Punjab Mines and Minerals Act 2025 | s. 57, 51 | Security interests, notice and enforcement restrictions | 2 |
| B07-15 | Sindh | Quaid-i-Azam’s Mazar (Protection and Maintenance) Ordinance, 1971 | s. 6, 3 | Geographic boundary of meeting and activity restriction | 1 |
| B07-16 | Sindh | Transfer of Evacuee Land (Katchi Abadi) Act, 1972 | s. 5, 3 | Eligibility, lot limit, price and payment options | 2 |
| B07-17 | Sindh | Tramways Act, 1886 | s. 12, 12 | Pre-opening inspection and certification | 1 |
| B07-18 | Sindh | Banks (Transfer of Assets and Liabilities) Act, 1974 | s. 6, 3 | Authority to except liabilities from statutory vesting | 1 |
| B07-19 | Sindh | Land Improvement Loans Act, 1883 | s. 5, 4 | Notice, objections and court referral exception | 1 |
| B07-20 | Sindh | Reformatory Schools Act, 1897 | s. 13, 7 | Age inquiry and outer age limit for detention | 1 |

## Selection and exclusions

- The replay verifies the frozen manifest, cleaned pages and chunk export against their recorded Stage 5 SHA-256 hashes. It filters unreadable and empty documents and excludes 137 recorded prior source IDs and their checksums. The exclusion covers the entire Stage 4 prototype, recorded development sources and every candidate in Batches 01-06. It checks original hashes, normalized instrument names and provision references, and normalized passage similarity at a threshold of 0.80.
- Fixed seed **770427** orders eligible documents by SHA-256 of the UTF-8 string `770427:<document_id>`, followed by document ID. Initial folder-label queues separate 1-40-page documents from longer ones. Review covers ten entries per stratum for Federal, KP and Punjab, all 12 remaining short and eight long Sindh-folder entries, one seeded filename lead and nine documented leads from searching frozen pages for historical or operative geographic language. Printed statutory scope determines final geographic classification.
- Final screening was purposive. Earlier selections included reporting, governance, permits and funding. Batch 07 emphasized distinct needs such as the burden of proof for life or death, evidentiary and hearing prerequisites, apprenticeship termination liability, local loan objections, and the statutory age limit for detention. Related topics were retained where the operative need differs, such as housing resumption in B07-12 and transfer to qualifying occupants in B07-16.
- The JSON records 70 rejected queue entries. Main reasons include general or federal compilations without local operative scope, overlap with earlier families, and historical adaptation or extraction concerns. The reviewed Rules and Regulations did not supply a suitable novel provision with verified scope. A prisons edition was expressly excluded because its printed civil-jail provision excludes Sind and Karachi.

## Evidence and replay

- All 20 original PDF checksums matched. The replay verifies printed title, scope and exact supporting spans against re-extracted and frozen cleaned pages. The JSON records one-based pages, half-open offsets, all intersecting chunk IDs, full or partial coverage and external interpretation dependencies.
- Fourteen excerpts fit in one chunk. Six require two chunks, including four excerpts spanning physical pages. The minimum covers every non-whitespace excerpt character. Ties use the lexicographically earliest sorted set of chunk IDs. Collective excerpt coverage is complete for all entries.
- A separate replay produced byte-identical JSON with SHA-256 `977ab21eab664d1bdadbdc2b0845fb61f980578c47fb321a5796acdfec365566`. All 49 local tests passed, including three focused Batch 07 tests, the executed Stage 5 Configuration C regression, and four pre-existing local Batch 04 tests.

## Independent review priorities

- **B07-02, B07-05, B07-09 and B07-13:** Compare the page break against each rendered source. Check the historical federal appointment cohort, prescribed apprenticeship terms, Punjab welfare fund amendment, and area-specific fuel restrictions.
- **B07-04, B07-08 and B07-14:** Check the applicable complaint route, local commencement of the Water Act, and the Mines Act's Gazette commencement and referenced agreement.
- **B07-15 through B07-20:** The Sindh labels reflect geographic applicability in the frozen sources. B07-15 is limited to the Karachi site. B07-16 and B07-17 rely on cited commencement or extension notices. B07-18 concerns specifically scheduled branches in Sindh and elsewhere. B07-19 relies on a cited Khairpur extension, and B07-20 uses a historical shared extent clause in an adapted edition. Verify the cited notices, editions and any later legislation before selecting sources. Current force remains unverified.

Work stopped at source selection. Stage 6 indexing remains paused.

[Structured shortlist and exclusions](../evaluation/stage7-batch07-candidates.json) | [Replay code](../src/legal_retrieval/stage7_batch07.py)

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.stage7_batch07 --dataset data\processed\stage5-c-v1 --corpus 'D:\Uplaw-Data' --output data\processed\stage7-b07-check.json
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluation\stage7-batch07-candidates.json','data\processed\stage7-b07-check.json'
```
