# Stage 7 Batch 05 held-out source shortlist

**20 provisions** are ready for independent review, with **4 Federal, 4 Khyber Pakhtunkhwa, 6 Punjab and 6 Sindh**. The final ten-source target is 2 Federal, 2 KP, 3 Punjab and 3 Sindh. The shortlist contains 16 Acts, three Ordinances and one Regulation. Seven sources exceed 40 PDF pages. Source lengths range from 3 to 186 pages.

| ID | Jurisdiction | Instrument | Provision and PDF page | Information need | Chunks needed |
| --- | --- | --- | --- | --- | --- |
| B05-01 | Federal | Powers-of-Attorney Act, 1882 | s. 2, 2 | Effect of execution in attorney's own name | 1 |
| B05-02 | Federal | Pakistan Telecommunication (Re-organization) Act, 1996 | s. 33B, 27 | Permitted uses and administration of access fund | 1 |
| B05-03 | Federal | Trade Marks Ordinance, 2001 | s. 82, 56 | Collective mark definition and special regime | 1 |
| B05-04 | Federal | Pakistan Civil Aviation Act, 2023 | s. 91, 58-59 | Committee responsibilities, membership and meeting frequency | 2 |
| B05-05 | KP | Khyber Pakhtunkhwa Climate Action Board Act, 2025 | s. 1(3), 2 | Scope of programs, projects and activities | 1 |
| B05-06 | KP | Khyber Pakhtunkhwa Journalists Welfare Endowment Fund Act, 2014 | s. 8, 6 | Who may be compensated and where amounts are determined | 1 |
| B05-07 | KP | Dir (Advisory Council) Regulation, 1960 | s. 3, 2 | Appointment and chairmanship of chief adviser | 1 |
| B05-08 | KP | Khyber Pakhtunkhwa Police Act, 2017 | s. 38, 32 | When and before whom an oath is made | 1 |
| B05-09 | Punjab | Punjab Zakat and Ushr Act 2018 | s. 9, 10 | Disbursement channels and transfers across fund levels | 2 |
| B05-10 | Punjab | Walled City of Lahore Act 2012 | s. 27, 14 | Discretionary grant or loan | 1 |
| B05-11 | Punjab | Punjab Court Fees (Abolition) Ordinance, 1983 | s. 2, 3 | Exemption categories, threshold and procedural reach | 1 |
| B05-12 | Punjab | Punjab Agricultural Research Board Act 1997 | s. 3, 3 | Scope of research and declaration of additional subjects | 1 |
| B05-13 | Punjab | University of Layyah Act 2022 | s. 48, 25 | Internal rules, annulment, appeal and residual authority | 1 |
| B05-14 | Punjab | Punjab Labour Code 2026 | s. 16, 26 | Direct engagement and assistance | 1 |
| B05-15 | Sindh | Karachi Port Trust Act, 1886 | s. 3, 8 | Boundary designation and private-rights qualification | 1 |
| B05-16 | Sindh | Karachi Essential Articles (Price Control and Anti-Hoarding) Act, 1953 | s. 9, 5 | Trader record duties and registered storage restriction | 1 |
| B05-17 | Sindh | Charitable Funds (Regulation of Collections) Act, 1953 | s. 5, 4 | Written authorization, discretion and collector certificate | 2 |
| B05-18 | Sindh | Vagrancy (Karachi Division) Act, 1950 | s. 5, 4 | Inquiry, adjournment and release or declaration | 1 |
| B05-19 | Sindh | Cotton Act, 1957 | s. 6, 3 | Purposes, compensation and arbitration fallback | 1 |
| B05-20 | Sindh | Public Order (Meetings) Ordinance, 1958 | s. 2(a)-(c), 2 | Meeting, public meeting and public place definitions | 1 |

## Selection and exclusions

- The replay verifies the frozen Stage 5 manifest, pages and chunks against their recorded SHA-256 values. Before review, it filters extraction errors, empty documents and 97 prior source IDs and corresponding checksums. The exclusion inputs cover the Stage 4 prototype and development evidence sources plus every candidate in the first four batch shortlists. The repository's development evidence file contains ten explicit Stage 4 pair records. The earlier shortlists are excluded in full to cover the broader set of previously considered sources.
- Seed **550713** ranks eligible rows by SHA-256 of the UTF-8 string `550713:<document_id>`, with ascending ID for ties. The primary review includes the first ten per federal, KP and Punjab folder in each 1-40 and 41-or-more-page stratum, plus all remaining 12 short and eight long Sindh-folder rows. The supplemental screen includes seven seeded Sind, Sindh or Karachi filename leads and five recorded ID leads from a scan of extent and enacting language in the first twelve frozen pages. Printed scope establishes jurisdiction for the excerpts.
- Purposive screening followed queue creation. The JSON documents all 72 rejected review records, chiefly for general or federal compilations in provincial folders, overlapping instrument families, scope or edition uncertainty, and less distinct information needs. The replay checks PDF hashes, normalized instrument titles and provision identifiers, and rejects exact or highly similar excerpts using a normalized token sequence ratio of at least 0.80. The review favored underrepresented needs, including collective trade marks, telecommunications access, climate initiatives, press welfare, court fees and charitable collection. Remaining Rules leads had overlapping parent instruments or insufficient localized scope.

## Evidence and replay

- All 20 local original PDF hashes matched the manifest. The replay compared the selected pages and printed title and scope pages with frozen extraction. The excerpts preserve the original extraction wording and punctuation with whitespace normalized. Half-open page offsets and full or partial coverage appear alongside every overlapping chunk ID.
- Seventeen excerpts have full single-chunk coverage. **B05-04, B05-09 and B05-17** each require two chunks. B05-04 also crosses a physical page boundary. The recorded minimum covers every non-whitespace excerpt character, using the lexicographically earliest sorted ID set if several minimum sets exist. Collective excerpt coverage is complete for all 20 candidates. Interpretation dependencies are recorded separately from excerpt coverage.
- A fresh replay produced byte-identical JSON with SHA-256 `e0dfade699c7594a8c027ebbd2e92e95104d282c8c2d3c054bd5a535e17d892e`. All 43 local tests passed, including four pre-existing local Batch 04 tests. The suite included the frozen Configuration C regression and the Batch 05 tests for minimum cover, deterministic queueing and previous-source exclusion.

## Independent review priorities

- **B05-04 and B05-05:** Compare the aviation provision across both rendered pages and verify the apparent joined words. Check the climate explanation's unusual quote punctuation.
- **B05-07, B05-11 and B05-14:** Review the historical State of Dir scope, the court fee ordinance's deemed commencement and the Labour Code's separate Gazette commencement condition.
- **B05-09 and B05-17:** Verify both required chunks, including the substituted fund subsection in B05-09 and the complete collector certificate requirement in B05-17. The charitable instrument uses different singular and plural forms in its title line and short-title clause.
- **B05-15 through B05-20:** Verify printed Karachi scope and historical legal version. Check the port provision's apparent layout glyph and Gazette-defined boundaries, the essential articles provision's split words, and the Cotton Act's explicit section 6 exception to its wider territorial reach. These scope findings describe the frozen editions.

Stage 6 remains paused. Work stopped at source selection.

[Structured shortlist and exclusions](../evaluation/stage7-batch05-candidates.json) | [Replay code](../src/legal_retrieval/stage7_batch05.py)

```powershell
.\.venv\Scripts\python.exe -m src.legal_retrieval.stage7_batch05 --dataset data\processed\stage5-c-v1 --corpus 'D:\Uplaw-Data' --output data\processed\stage7-b05-check.json
Get-FileHash -Algorithm SHA256 -LiteralPath 'evaluation\stage7-batch05-candidates.json','data\processed\stage7-b05-check.json'
```
