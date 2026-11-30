"""Replay the reviewed Batch 03 source shortlist against the frozen corpus."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

import pymupdf

from .audit_stage5 import records
from .pdf_loader import clean_text
from .stage7_batch01 import HASHES, digest, normalized, title_words
from .stage7_batch02 import JURISDICTIONS, PROTOTYPE, excerpt_and_chunks

SEED = 20261203
PREFIXES = {"FS": 6, "FL": 1, "KS": 6, "KL": 1, "PS": 9, "PL": 2, "SS": 14, "SL": 11}
PRIOR = [Path(f"evaluation/stage7-batch{n:02}-candidates.json") for n in (1, 2)]
DEVELOPMENT = Path("evaluation/development-pairs-c-v1.json")
# Supplemental geographic leads. Their filenames locate frozen rows only.
SUPPLEMENT = {
    "SX1": "Sindh Incumbered Estates Act, 1896.pdf",
    "SX2": "Sindh Revenue Jurisdiction Act, 1876.pdf",
    "SX3": "Insolvancy (Karachi Division) Act,1909.pdf",
    "SX4": "Sind Textile Board Ordinance, 1949.pdf",
}

# Queue position, instrument, kind, subject, information need, structure,
# identity page and anchor, scope page and anchor, evidence page and identifier,
# start and exclusive end anchors (empty means page end), review reason.
SELECTED = [
    ("FS3", "National Agri-trade and Food Safety Authority Act, 2026", "Act", "Food regulation", "disclosure exceptions and consequence", "multiple clauses", 4, "National Agri-trade and Food Safety Authority Act, 2026", 4, "whole of Pakistan", 23, "s. 42", "42. Confidentiality of data.", "43. Removal", "All three exceptions, the overriding access statute and the consequence are included."),
    ("FS4", "Legal Aid and Justice Authority Act, 2020", "Act", "Legal aid", "revocation trigger and recovery", "qualified", 3, "Legal Aid and Justice Authority Act, 2020", 3, "whole of Pakistan", 7, "s. 10", "10. Revocation of legal aid.", "11. Panel", "Includes false particulars, the eligibility finding and both discretionary remedies."),
    ("FS6", "Sale of Goods Act, 1930", "Act", "Commercial sale", "implied condition and dual requirement", "qualified", 5, "Sale of Goods Act, 1930", 5, "whole of Pakistan", 8, "s. 15", "15. Sale by description.", "16. Implied conditions", "Retains the rule for a sale by sample as well as description."),
    ("FL1", "Customs Act, 1969", "Act", "Customs", "refund deadline and trigger", "qualified", 23, "CUSTOMS ACT,1969", 23, "whole of Pakistan", 68, "s. 33(1)", "33. Refund to be claimed within", "", "Retains the covered overpayment grounds, payment-date trigger and edition markers. Check the published edition and adjacent refund provisions."),
    ("KS2", "Khyber Pakhtunkhwa Maternity Benefits Act, 2013", "Act", "Maternity benefits", "payment recipients, timing and nonrecovery", "multiple clauses", 2, "Khyber Pakhtunkhwa Maternity Benefits Act, 2013", 2, "whole of the province of the Khyber Pakhtunkhwa", 6, "s. 6(1)-(2)", "6. Payment of maternity benefit", "7. No notice", "Includes the alternate recipients, death before or after delivery, and the nonrecovery proviso. Sections 4 and 5 remain cross-references."),
    ("KS4", "Khyber Pakhtunkhwa Regulation of Lady Health Workers Program and Employees (Regularization and Standardization) Act, 2014", "Act", "Primary healthcare administration", "program status, purpose and duration", "multiple clauses", 2, "Khyber Pakhtunkhwa Regulation of Lady Health Workers Program and Employees (Regularization and Standardization) Act, 2014", 2, "It shall apply to all persons employed or to be employed in Lady Health Workers Program, in the Province of the Khyber Pakhtunkhwa.", 3, "s. 3(1)-(3)", "3. Status of Program.", "", "All three clauses fit on one page. Provincial scope is evidenced by the provincial enactment and program purpose."),
    ("KS6", "Khyber Pakhtunkhwa Service Tribunals Act, 1974", "Act", "Civil service adjudication", "establishment and exclusive subject jurisdiction", "multiple clauses", 3, "THE KHYBER PAKHTUNKHWA SERVICE TRIBUNALS ACT 1974", 3, "[Khyber Pakhtunkhwa Province]", 3, "s. 3(1)-(2)", "3. (1) The Governor may", "(3) A Tribunal", "Preserves establishment, allocation among tribunals and exclusive jurisdiction. Check the interposed marginal heading in the original."),
    ("KL1", "Khyber Pakhtunkhwa Mines Safety Inspection and Regulation Act, 2019", "Act", "Mine worker welfare", "facility threshold and responsible party", "qualified", 6, "KHYBER PAKHTUNKHWA MINES SAFETY INSPECTION AND REGULATION ACT, 2019", 6, "whole of the Province of Khyber Pakhtunkhwa", 21, "s. 24", "24. Canteens.", "", "Includes the employment threshold and prescribed standard. The printed short-title year is 2019 and the enactment number is V of 2020."),
    ("PS2", "Punjab Agricultural Development and Supplies Corporation Act, 1973", "Act", "Public agricultural finance", "annual reporting and publication", "qualified", 3, "Punjab Agricultural Development and Supplies Corporation Act, 1973", 3, "whole of the Province of the Punjab", 10, "s. 24", "24. Report to be furnished", "CHAPTER V", "Preserves timing, all reporting components and publication in the official Gazette."),
    ("PS4", "Provincial Employees' Social Security Ordinance, 1965", "Ordinance", "Social insurance", "benefit entitlement and rate-setting", "qualified", 5, "Social Security Ordinance", 5, "whole of 5[the Punjab]", 17, "s. 41(1)", "41. Disablement gratuity.", "1Substituted by", "Preserves minor disablement, regulations and the rate-setting consultation. Territorial extent and notified application are distinct."),
    ("PS5", "Punjab Specialized Medical Institutions Act 2025", "Act", "Medical teaching institutions", "designation and funding condition", "qualified", 2, "Punjab Specialized Medical Institutions Act 2025", 2, "whole of Punjab", 3, "s. 3(1)", "3. Specialized Medical Institution.", "(2) A Specialized Medical", "Includes the covered institution classes, funding condition and Gazette mechanism."),
    ("PS7", "Punjab Commission for Regularization of Irregular Housing Schemes Act 2021", "Act", "Housing administration", "applicant eligibility and cutoff", "multiple clauses", 2, "Punjab Commission for Regularization of Irregular Housing Schemes Act 2021", 2, "whole of the Punjab", 7, "s. 8(1)-(2)", "2[8. Submission of applications.", "3[9. Regularization", "Preserves the two additional applicant classes and cutoff. A superseded version follows in an editorial footnote and is excluded."),
    ("PS9", "Punjab Horse-Race Betting Tax Act, 1958", "Act", "Tax administration", "collector remuneration and discretion", "single clause", 3, "Horse-Race Betting Tax Act, 1958", 3, "6[the Punjab] except the Tribal Areas", 4, "s. 4-B", "6[4-B Payment to manager", "1Substituted by", "Retains the payment alternatives, covered taxes and discretion over terms."),
    ("PL2", "Town Improvement Act, 1922", "Act", "Displacement and rehousing", "scheme trigger and permitted accommodation", "qualified", 5, "Town Improvement Act, 1922", 5, "It extends to the whole of the 6[Province of the Punjab], except the Special Areas", 12, "s. 26", "26. Rehousing Scheme.", "27. Rehousing", "Retains actual and prospective displacement and both forms of accommodation. Application may depend on notification under section 1(3). Distinct from regularizing an existing development."),
    ("SS6", "Partnership Act, 1932", "Act", "Business registration review", "appeal authority, timeline and hearing exception", "multiple clauses", 29, "PARTNERSHIP ACT, 1932", 29, "New Section added by Sindh Act No. XXXI of 2023", 29, "s. 75(1)-(4)", "15[“75. Appellate Authority.", "15 New Section", "The express Sindh insertion establishes the scope of this section in the mixed compilation. Compare the inserted text and Gazette attribution."),
    ("SS13", "Sindh Civil Courts Ordinance, 1962", "Ordinance", "Civil jurisdiction", "transition of pending proceedings", "qualified", 1, "Sindh Civil Courts Ordinance, 1962", 7, "New Section 7-A Inserted by Sindh Civil Courts", 7, "s. 7-A", "9[7-A. Transfer", "8. Civil Judges.", "Selects the express Sindh insertion only. Check the transition date and amendment context on the rendered original."),
    ("SL6", "Stamp Act, 1899", "Act", "Stamp duty", "definition of duly stamped electronic or paper instruments", "qualified", 7, "THE STAMP ACT, 1899", 7, "Word subs by Sindh Act No. XXVI of 2023 S. 3", 8, "s. 2(11)", "5[(11) “Duly stamped”", "6[11-A", "The locally substituted definition and printed amendment notes establish edition-specific scope. The extent line concatenates old and substituted words."),
    ("SL7", "Sindh Arms Rules, 2018", "Rules", "Delegated authority", "orders to remove implementation difficulties", "qualified", 26, "The Sindh Arms Rules, 2018", 26, "the Government of Sindh is pleased to make the following Rules", 41, "r. 32", "32. REMOVAL OF DIFFICULTIES-", "(QAZI SHAHID PERVEZ)", "Preserves the rulemaking consistency limit. Check the apparent grammatical error against the rendered notification."),
    ("SX1", "Sindh Incumbered Estates Act, 1896", "Act", "Estate administration", "legal effect of payment receipt", "single clause", 4, "THE SINDH INCUMBERED ESTATES ACT, 1896", 4, "relief of jagirdars and zamindars in Sindh", 12, "s. 26", "26. Manager’s receipt", "27. Termination", "The historical Sindh-specific enactment provides a full two-part discharge rule. Check its current applicability separately."),
    ("SX2", "Sindh Revenue Jurisdiction Act, 1876", "Act", "Revenue litigation", "appeal exhaustion prerequisite", "qualified", 2, "THE SINDH REVENUE JURISDICTION ACT, 1876", 2, "It extends to 10* * * Sindh and the 11[Karachi Division], but not so as to affect any of the provisions of Act XXIII of 1871", 6, "s. 11", "11. Suits not to be entertained", "12. Power of Government", "Retains the government-party, revenue-officer and time-limit qualifiers. Scope uses the historical wording in the printed edition."),
]

REJECTIONS = {
    "FS1": "Repeal instrument, with no suitable substantive provision.",
    "FS2": "Agricultural land finance overlaps earlier land-heavy selections.",
    "FS5": "Co-operative subject overlaps Batch 02.",
    "KS1": "West Pakistan scope needs separate provincial adaptation review.",
    "KS3": "Omnibus finance amendments require version resolution.",
    "KS5": "Child protection overlaps earlier child-protection subjects.",
    "PS1": "One-page instrument provided lower evidence diversity.",
    "PS3": "Omnibus or overlapping subject. A standalone provision offered cleaner scope and evidence.",
    "PS6": "Omnibus or overlapping subject. A standalone provision offered cleaner scope and evidence.",
    "PS8": "Omnibus or overlapping subject. A standalone provision offered cleaner scope and evidence.",
    "PL1": "Avoided overlapping factory and worker regulation after choosing mine welfare.",
    "SS1": "General family law with unresolved province-specific scope.",
    "SS2": "Prosecution service overlaps a Stage 4 instrument family.",
    "SS3": "Companion rules overlap the Batch 01 child marriage family.",
    "SS4": "Federal mutual legal assistance Act in Sindh folder.",
    "SS5": "Federal custodial torture Act in Sindh folder.",
    "SS7": "Federal juvenile justice Act in Sindh folder.",
    "SS8": "Federal anti-rape instrument in Sindh folder.",
    "SS9": "Federal migrant smuggling compilation previously screened.",
    "SS10": "Federal illegal dispossession instrument in Sindh folder.",
    "SS11": "West Pakistan rules with unresolved province-specific application.",
    "SS12": "General Clauses Act compilation does not establish Sindh scope.",
    "SS14": "Federal base harassment legislation in a Sindh compilation.",
    "SL1": "Federal penal code compilation.",
    "SL2": "Multi-jurisdiction criminal procedure compilation.",
    "SL3": "Federal evidence order compilation.",
    "SL4": "Federal electronic crimes compilation, same family as SL9.",
    "SL5": "Federal anti-terrorism compilation.",
    "SL8": "Federal narcotics compilation, related subject already represented in Batch 02.",
    "SL9": "Federal electronic crimes compilation, same family as SL4.",
    "SL10": "Federal anti-money-laundering instrument.",
    "SL11": "Federal trafficking instrument.",
    "SX3": "Historical geographic remit offered less diversity alongside the two selected historical statutes.",
    "SX4": "Historical governance instrument with industrial board applicability requiring separate review.",
}


def regional_queues(manifest: list[dict], excluded: set[str]) -> dict[str, dict]:
    """Order eligible rows within folder-label and length strata by seeded digest."""
    eligible = [row for row in manifest if row["document_id"] not in excluded
                and row["error"] is None and row["pages"] > 0]
    eligible.sort(key=lambda row: (sha256(f"{SEED}:{row['document_id']}".encode()).hexdigest(),
                                   row["document_id"]))
    queue = {}
    for prefix, limit in PREFIXES.items():
        stratum = [row for row in eligible if row["jurisdiction"] == JURISDICTIONS[prefix[0]]
                   and (row["pages"] <= 40) == (prefix[1] == "S")]
        queue.update({f"{prefix}{i}": row for i, row in enumerate(stratum[:limit], 1)})
    queued_ids = {row["document_id"] for row in queue.values()}
    for key, basename in SUPPLEMENT.items():
        matches = [row for row in eligible if Path(row["source"]).name == basename
                   and row["document_id"] not in queued_ids]
        if len(matches) != 1:
            raise ValueError(f"Expected one supplemental source for {key}")
        queue[key] = matches[0]
        queued_ids.add(matches[0]["document_id"])
    return queue


def provision_key(row: dict) -> tuple[str, str]:
    """Identify the base provision across label styles and subsection selections."""
    title = title_words(row["instrument"])
    label = row["provision"].split("(", 1)[0]
    number = "".join(char for char in label if char.isalnum()).lower()
    return title, number.removeprefix("section").removeprefix("rule").removeprefix("s").removeprefix("r")


def discover(dataset: Path, corpus: Path) -> dict:
    """Validate source identity, scope, and exact evidence coverage for the reviewed rows."""
    for name, expected in HASHES.items():
        if digest(dataset / name) != expected:
            raise ValueError(f"Frozen corpus hash mismatch: {name}")
    prior = [row for path in PRIOR for row in json.loads(path.read_text(encoding="utf-8"))["candidates"]]
    prototype = list(records(PROTOTYPE))
    development = json.loads(DEVELOPMENT.read_text(encoding="utf-8"))["pairs"]
    prior_ids = {row["document_id"] for row in prior + prototype + development}
    prior_hashes = {row["pdf_sha256"] for row in prior} | {row["sha256"] for row in prototype}
    prior_titles = {title_words(row["instrument"]) for row in prior}
    prior_passages = {title_words(row["supporting_passage"]) for row in prior}
    prior_provisions = {provision_key(row) for row in prior}
    queue = regional_queues(list(records(dataset / "corpus_manifest.jsonl")), prior_ids)
    chosen = {spec[0] for spec in SELECTED}
    if set(queue) != chosen | REJECTIONS.keys() or chosen & REJECTIONS.keys():
        raise ValueError("Every reviewed row needs one disposition")
    ids = {queue[key]["document_id"] for key in chosen}
    pages, chunks = defaultdict(dict), defaultdict(list)
    for page in records(dataset / "pages.jsonl"):
        if page["document_id"] in ids:
            pages[page["document_id"]][page["page_number"]] = page
    for chunk in records(dataset / "chunks.jsonl"):
        if chunk["document_id"] in ids:
            chunks[chunk["document_id"]].append(chunk)
    result = []
    for key, title, kind, subject, need, structure, identity_page, identity, scope_page, scope, n, label, begin, end, reason in SELECTED:
        row = queue[key]
        did = row["document_id"]
        path = corpus / row["source"]
        if row["sha256"] in prior_hashes or title_words(title) in prior_titles or digest(path) != row["sha256"]:
            raise ValueError(f"Prior or altered source: {title}")
        with pymupdf.open(path) as pdf:
            for page_number in {identity_page, scope_page, n}:
                page = pages[did][page_number]
                if page["status"] != "text" or clean_text(pdf[page_number - 1].get_text("text")) != page["cleaned_text"]:
                    raise ValueError(f"PDF text differs from frozen extraction: {title}, page {page_number}")
        if title_words(identity) not in title_words(pages[did][identity_page]["cleaned_text"]):
            raise ValueError(f"Missing printed identity: {key} {title}")
        if scope.casefold() not in normalized(pages[did][scope_page]["cleaned_text"]).casefold():
            raise ValueError(f"Missing printed jurisdiction evidence: {key} {title}")
        raw = pages[did][n]["cleaned_text"]
        if not end:
            # A synthetic delimiter after the page leaves all evidence offsets unchanged.
            end = "<<<END_OF_EVIDENCE_PAGE>>>"
            raw = f"{raw}\n{end}"
        passage, span, evidence = excerpt_and_chunks(raw, begin, end, n, pages[did], chunks[did])
        fingerprint = title_words(passage)
        provision = provision_key({"instrument": title, "provision": label})
        if fingerprint in prior_passages or provision in prior_provisions:
            raise ValueError(f"Duplicate evidence: {title}")
        prior_passages.add(fingerprint)
        prior_provisions.add(provision)
        prior_titles.add(title_words(title))
        prior_hashes.add(row["sha256"])
        result.append({
            "candidate_id": f"B03-{len(result) + 1:02}", "queue_position": key,
            "jurisdiction": JURISDICTIONS[key[0]], "instrument": title, "instrument_type": kind,
            "source_pdf": row["source"], "document_id": did, "pdf_sha256": row["sha256"],
            "instrument_pdf_pages": row["pages"], "identity_pdf_page": identity_page,
            "printed_identity_anchor": identity, "scope_pdf_page": scope_page, "scope_basis": scope,
            "subject": subject, "structure": structure, "information_need_type": need,
            "provision": label, "pdf_page": n, "supporting_passage": passage,
            "pdf_page_cleaned_char_span": span, "possible_evidence_chunks": evidence,
            "single_chunk_contains_full_excerpt": any(item["coverage"] == "full" for item in evidence),
            "selection_reason": reason, "independent_review": "Pending rendered original review and legal applicability review.",
        })
    composition = Counter(row["jurisdiction"] for row in result)
    return {
        "batch": "03", "split": "held_out_test_candidate_sources", "seed": SEED,
        "jurisdiction_counts": dict(composition), "frozen_sha256": HASHES, "reviewed_prefix_sizes": PREFIXES,
        "supplemental_scope_leads": SUPPLEMENT, "prior_document_ids_excluded": len(prior_ids),
        "exclusion_inputs_sha256": {path.as_posix(): digest(path) for path in [*PRIOR, DEVELOPMENT, PROTOTYPE]},
        "candidates": result, "rejected": [
            {"queue_position": key, "source_pdf": row["source"], "document_id": row["document_id"],
             "pdf_sha256": row["sha256"], "reason": REJECTIONS[key]}
            for key, row in queue.items() if key in REJECTIONS
        ],
    }


def main() -> None:
    """Write a new audit artifact without overwriting an earlier replay."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dataset", "corpus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    result = discover(args.dataset, args.corpus)
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        output.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
