# Stage 7 · Batch 02 held-out source shortlist

**20 candidates** from the frozen Stage 5 corpus are ready for independent review. The shortlist contains **4 Federal, 4 Khyber Pakhtunkhwa, 6 Punjab, and 6 Sindh** candidates. The final ten-source target is 2 Federal, 2 KP, 3 Punjab and 3 Sindh. Seven candidates come from PDFs longer than 40 pages, spanning 41–122 pages.

## Selection and reproducibility

- The replay verifies the frozen Stage 5 manifest, page and chunk hashes. It excludes 37 distinct source IDs from the entire Stage 4 prototype manifest and the Batch 01 shortlist, including the four Stage 4 development statutes. It also checks prior PDF checksums, normalized Batch 01 titles and passages, and screens parent acts, amendments and compilations for duplicates. Batch 01 remains unchanged.
- The review queues use manifest jurisdiction as a starting stratum and split the eligible documents by PDF length into 2–40 and 41 or more pages. Sort each queue by SHA-256 of the UTF-8 string `20261130:<document_id>`, then by document ID. Review the first 4/5 Federal, 9/2 KP, 5/7 Punjab, and 15/4 Sindh documents in the short/long queues. The JSON records each of the 31 rejected queue entries and its reason.
- Final screening favored less-represented topics such as insurance, electoral administration, forestry, mineral development, co-operative registration and municipal records. It selected both Acts and Ordinances and two Sindh rule provisions. Official enacting text, territorial clauses, or Gazette rule-making notices establish jurisdiction and instrument type. The replay verifies the printed anchor, the local original PDF SHA-256, and extraction equality for the scope and supporting pages.
- Excerpts preserve the wording and punctuation of the frozen native extraction, with whitespace collapsed. The JSON identifies the physical PDF page, exact cleaned-page character span, and every overlapping frozen chunk, separating full from partial coverage. **B02-11** needs two adjacent chunks for the entire committee-composition provision. The other 19 excerpts fit in at least one chunk. A complete excerpt may still rely on statutory terminology defined elsewhere.

## Shortlist

| ID | Jurisdiction | Instrument | Provision · PDF page | Information need |
|---|---|---|---|---|
| B02-01 | Federal | Pakistan Council of Research in Water Resources Act, 2007 | §4(c) · 4 | Water-quality programme function |
| B02-02 | Federal | Price Control and Prevention of Profiteering and Hoarding Act, 1977 | §6(1)–(2) · 4 | Price-ceiling authority, variation and sale restriction |
| B02-03 | Federal | Insurance Ordinance, 2000 | §2(lxiii) · 13 | Non-life insurance surveyor definition |
| B02-04 | Federal | Elections Act, 2017 | §43 · 31 | Death reporting trigger, frequency and correction duty |
| B02-05 | KP | Salinity Control and Reclamation of Land Act, 1988 | §7 · 4 | Compensation eligibility and valuation |
| B02-06 | KP | Khyber Pakhtunkhwa Injured Persons and Emergency (Medical Aid) Act, 2014 | §5 · 3 | Statutory consent rule and proviso |
| B02-07 | KP | Khyber Pakhtunkhwa Enforcement of Women's Property Rights Act, 2019 | §9 · 5 | Discretionary compensation and market-rent measure |
| B02-08 | KP | Forest Ordinance, 2002 | §21 · 22 | Publication duty, language and timing |
| B02-09 | Punjab | Punjab Mineral Development Corporation Act, 1975 | §1(4) · 3 | Resource exclusions |
| B02-10 | Punjab | Punjab Sound Systems (Regulation) Act 2015 | §9(1)–(2) · 5 | Compounding conditions and disqualification |
| B02-11 | Punjab | Punjab Council of the Arts Act, 1975 | §5(a)–(f) · 4 | Committee roles and nomination |
| B02-12 | Punjab | Co-operative Societies Act, 1925 | §11 · 10 | Registration certificate and cancellation exception |
| B02-13 | Punjab | Punjab Local Government Act 2025 | §159 · 63 | Public infrastructure maps |
| B02-14 | Punjab | Punjab Tenancy Act, 1887 | §10 · 11 | Joint ownership limitation and custom exception |
| B02-15 | Sindh | Sindh Building Control Ordinance, 1979 | §7-E(1) · 12 | Completion reporting and deadline |
| B02-16 | Sindh | Sindh Enquiries and Anti-Corruption Rules, 1993 | Rule 3(2) · 13 | Three committee tiers |
| B02-17 | Sindh | Sindh Control of Narcotic Substances Act, 2024 | §38 · 22 | When a description error leaves a notice or order valid |
| B02-18 | Sindh | Domestic Violence (Prevention and Protection) Rules 2016 | Rule 39(1)–(3) · 34 | Shelter request, report exception and confidentiality |
| B02-19 | Sindh | Sindh Witness Protection Act, 2013 | §17(1)–(2) · 12 | Appeal forum and two time triggers |
| B02-20 | Sindh | Registration Act, 1908, Sindh-adapted text | §79 · 37 | Fee publication channels and languages |

The independent reviewer should compare every excerpt with the rendered Drive PDF, especially OCR elsewhere in B02-15’s compilation and the rule-making notice for B02-18. The scope anchors establish jurisdiction for the printed edition. Current legal force, external amendments, and corpus-wide representativeness are outside this discovery step.

[Structured shortlist and exclusions](../evaluation/stage7-batch02-candidates.json) · [Selection and replay code](../src/legal_retrieval/stage7_batch02.py)

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.stage7_batch02 --dataset data\processed\stage5-c-v1 --corpus 'D:\Uplaw-Data' --output data\processed\stage7-batch02-replay.json
```

No questions, paraphrases, or retrieval scores were generated. No APIs were called, and Stage 6 indexing remains paused.
