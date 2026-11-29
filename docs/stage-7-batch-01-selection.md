# Stage 7 · Batch 01 candidate provision shortlist

This shortlist contains **20 provisions from 20 instruments or instrument files**, including **8 Federal, 6 Punjab, and 6 Sindh**. It is an input for the independent review and final selection of ten sources. Each excerpt fits in at least one frozen Stage 5 chunk. The recorded chunk IDs indicate passage containment and remain provisional evidence candidates.

## Reproducible selection

1. Verify the Stage 5 manifest, page and chunk hashes. Use eligible canonical documents of 2–40 PDF pages to keep the initial review manageable. Allow documents with gaps or image-only pages when both the supporting page and the scope evidence are usable.
2. Form three review queues using the manifest jurisdiction as a starting stratum. Sort within each by the hexadecimal SHA-256 of the UTF-8 string `20261129:<document_id>`, then by document ID. Review prefixes of 16 Federal, 11 Punjab, and 21 Sindh records. The seed fixes the queue order. The final choices within each queue came from recorded human-readable screening decisions for subject, instrument type, provision structure, scope and evidence quality. This is a purposive shortlist from seeded queues.
3. Confirm the instrument title in the PDF text and match a printed extent, applicability, enacting authority, or official rule-making notice to the assigned jurisdiction. Federal includes a federal instrument limited to Islamabad Capital Territory. The Punjab Rawalpindi instrument identifies the Punjab government and limits its territorial application to a specified area. A provincial library cover alone is insufficient.
4. Verify each original local PDF checksum and re-extract the identity, scope and provision pages against frozen text. Preserve the wording and punctuation in the supporting excerpt with whitespace collapsed. Map the excerpt to the actual chunk offsets. All 28 screened records outside the shortlist have a reason recorded in the JSON.

The 2–40-page window and preference for complete evidence may underrepresent long instruments and hard cross-page provisions. The sample is for candidate discovery. It does not establish corpus-wide coverage or current legal force.

## Shortlist

| ID | Jurisdiction | Instrument as printed | Provision · PDF page | Information need |
|---|---|---|---|---|
| B01-01 | Federal | Associated Press of Pakistan Corporation Ordinance, 2002 | §4 · 4 | Headquarters and approval |
| B01-02 | Federal | Pakistan Armed Forces Nursing Service Act, 1952 | §6(1) and proviso · 3 | Eligibility exception |
| B01-03 | Federal | Companies (Appointment of Trustees) Act, 1972 | §4(3) · 2 | Written resignation |
| B01-04 | Federal | Microfinance Institutions Ordinance, 2001 | §5(1) · 5 | Restricted designation |
| B01-05 | Federal | Offences in Respect of Banks (Special Courts) Ordinance, 1984 | §4(1)–(2) · 4 | Forum and designation power |
| B01-06 | Federal | Islamabad University of Health Sciences and Emerging Technologies, Islamabad Act, 2024 | §6 · 7 | Admissions and equal treatment |
| B01-07 | Federal | National Book Foundation Act, 1972 | §7 · 4 | Audit and oversight |
| B01-08 | Federal | Inter-Boards Coordination Commission Act, 2023 | §2(b) · 3 | Attestation definition |
| B01-09 | Punjab | Punjab Daanish Schools and Centers of Excellence Authority Act 2010 | §10 · 7 | Governing-body remuneration |
| B01-10 | Punjab | Punjab Land Records Authority Act 2017 | §16 · 7 | Rebuttable presumption |
| B01-11 | Punjab | Punjab Graveyards (Preservation and Maintenance) Act, 1958 | §11 · 5 | Appeal deadline and forum |
| B01-12 | Punjab | Punjab Safe Cities Authority Act 2016 | §12 · 7 | Budget preparation and approval |
| B01-13 | Punjab | Defence Housing Authority Rawalpindi Act 2013 | §14 · 6 | Committee formation |
| B01-14 | Punjab | Punjab Historical Mosques and Shrines Fund Cess Ordinance, 1960 | §5(2) · 4 | Enumerated fund sources |
| B01-15 | Sindh | Sindh Child Protection Authority Act, 2011 | §6(1)–(2) · 8 | Vacancy and continuity |
| B01-16 | Sindh | Sind Rented Premises Ordinance, 1979 | §10(1)–(4) and proviso · 6 | Timing, payment and proof |
| B01-17 | Sindh | Sindh Child Marriages Restraint Act, 2013 | §2(a)–(b) · 1 | Linked definitions and age threshold |
| B01-18 | Sindh | Sindh Prohibition of Preparation, Manufacturing, Storage, Sale and Use of Gutka and Manpuri Act, 2019 | §6 · 7 | Scope of prohibition |
| B01-19 | Sindh | Sindh Consumer Protection Rules 2017 | Rule 25 · 34 | Public access to final orders |
| B01-20 | Sindh | Sindh Right of Children to Free and Compulsory Education Act, 2013 | §8(1)–(2) · 7 | Attendance duty and reasonable excuses |

The screening excluded regional or historically adapted texts with uncertain scope, federal texts filed in a Sindh compilation, repeal-focused texts, and near-duplicates such as the two WAPDA acquisition ordinances. It rejected the Civil Courts compilation because its extracted extent line combined several jurisdictions. For B01-18 the selected section is coherent, but surrounding pages show extraction defects. Compare the section against the rendered Drive PDF during independent review. Verify editorial marks, scope, and edition for every final selection.

[Structured shortlist and rejection log](../evaluation/stage7-batch01-candidates.json)

## Replay

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.stage7_batch01 --dataset data\processed\stage5-c-v1 --corpus 'D:\Uplaw-Data' --output data\processed\stage7-batch01-replay.json
```

Discovery used no questions, paraphrases, retrieval rankings, or API calls. Stage 6 indexing remains paused.
