"""Replay the reviewed Batch 07 selections against frozen Stage 5 evidence."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

import pymupdf

from .audit_stage5 import records
from .pdf_loader import clean_text
from .stage7_batch01 import HASHES, digest, normalized, title_words
from .stage7_batch02 import JURISDICTIONS, PROTOTYPE
from .stage7_batch03 import DEVELOPMENT, provision_key
from .stage7_batch04 import passage_coverage, similar_evidence


from .stage7_batch05 import minimum_cover

SEED = 770427
PRIOR = [Path(f"evaluation/stage7-batch{n:02}-candidates.json") for n in range(1, 7)]
# Geographic text search leads. Short prefixes resolve uniquely in the frozen manifest.
TERRITORIAL_LEADS = ("846e712a", "cf8fb128", "62048135", "01bcc8d4", "ed3dde57",
                     "a6b6f470", "70a72860", "32a1609f", "c98f6cdb")

SPECS = """
FS6|Stock Exchanges (Corporatisation, Demutualization and Integration) Act, 2012|Act|3|It extends to the whole of Pakistan|s. 22|17|Exchange assets|Sale approval and restricted asset use|qualified|Section 2 supplies the defined actors and corporatisation context.|Keeps the restriction tied to the date of corporatisation and the general business-use duty.|Verify the printed title spelling and applicable amendments.
FS7|Ex-employees of the Former Government of East Pakistan (Appointment to Federal Posts) Ordinance, 1983|Ordinance|2|It extends to the whole of Pakistan|ss. 3-5|2;3|Historical federal service|Appointment, seniority, and pension credit|cross-page multiple clauses|Section 2 defines the covered former employees. The section 3 explanation refers to the Civil Servants Act.|Includes approval, grade equivalence and the narrower qualifying-service pension rule.|Verify the historical cohort and deemed commencement against the printed edition.
FL1|Qanun-e-Shahadat Order, 1984|Order|10|It extends to the whole of Pakistan and applies to all judicial proceedings|arts. 123-124|54|Evidence law|Burden of proof for life or death|multiple clauses|Article 1 limits procedural application, including the arbitrator exception.|Includes both burden rules and the condition about persons who would naturally hear from the person.|Verify the order identity and the cited edition.
FL8|Regulation of Generation, Transmission and Distribution of Electric Power Act, 1997|Act|5|It extends to the whole of Pakistan|s. 39|42|Electric power remedies|Complaint standing and procedural safeguards|multiple clauses|Sections 35A and 38 identify other complaint routes. Section 2 defines Authority and licensee.|Keeps the written complaint and show-cause hearing requirement together.|Check the specialized complaint route separately where applicable.
KS2|Khyber Pakhtunkhwa Apprenticeship Act, 2022|Act|2|It shall extend to the Province of Khyber Pakhtunkhwa|s. 4|3;4|Apprenticeship|Termination, grievance and resulting employer or apprentice liability|cross-page multiple clauses|Section 2 defines stipend and section 9(2) governs the training-cost reference.|Preserves the two financial outcomes and the prescribed termination mechanism.|Confirm the applicable rules and exact cross-page continuation.
KS7|Khyber Pakhtunkhwa Supervision of Curricula, Textbooks and Maintenance of Standards of Education Act, 2011|Act|2|shall extend to the whole of the Province of the Khyber Pakhtunkhwa|s. 5|3|Education enforcement|Written complaint prerequisite|single clause|Sections 3 and 4 specify the authority and offence context.|Identifies the condition for a court to take cognizance.|Verify whether the adjacent reference to an offence affects the specific facts under review.
KS10|Khyber Pakhtunkhwa Faculty of Paramedical and Allied Health Sciences Act, 2016|Act|2|shall extend to the whole of the Province of the Khyber Pakhtunkhwa|s. 4(s)|5|Allied health credentials|Practice certificate, qualifying status and supervision|qualified|Section 2 defines the Faculty. General government policy and practitioner authorization supply context.|Keeps the alternative qualification routes and the supervision condition.|Verify the printed parent section and the named regulator in the applicable edition.
KL9|Khyber Pakhtunkhwa Water Act, 2020|Act|5|It extends to whole of the Province of the Khyber Pakhtunkhwa|s. 48|35|Water and conservation|Required conservation considerations and public access|multiple clauses|Section 1(3) provides for area- and provision-specific commencement.|Retains the proposal-stage considerations and the separate continuing conservation duties.|Do not infer commencement in a particular area without the applicable notice.
PS1|Punjab Government Employees Welfare Fund Ordinance, 1969|Ordinance|3|Provincial Government of the Punjab|s. 6|5;6|Public employee welfare liability|Contribution, fallback remittance and recovery with interest|cross-page multiple clauses|Sections 1 and 2 delimit covered servants. Rules prescribe the contribution and recipient officer.|Preserves the retired-servant exception, pay-deduction qualification and arrears consequences.|Punjab-adapted edition. Verify prescribed contributions and amendment markers.
PS3|Punjab Fertilizers Control Act 2025|Act|3|It extends to whole of the Punjab|s. 19|8|Fertilizer transactions|Receipt entitlement and mandatory fields|single clause|Section 2 supplies actor definitions.|Includes all seller classes, both receipt formats and purchaser address.|Verify the applicable version and any separate prescribed record rules.
PS4|Punjab Board of Technical Education Ordinance, 1962|Ordinance|3|Provincial Government of the Punjab|ss. 24-25|10|Education conflicts of interest|Monetary restrictions, exceptions and membership disqualification|multiple clauses|Section 2 defines Board and Committee.|Preserves both payment exceptions and the distinct financial-interest bar.|Punjab adaptation and historical monetary terms require independent review.
PS8|Punjab Jinnah Abadis for Non-proprietors in Rural Areas Act 1986|Act|3|It shall apply to all rural areas in the Punjab except such rural areas|s. 6|4|Rural housing remedies|Hearing and opportunity to rectify before resumption|multiple clauses|Sections 2-5 cover eligibility and rights. Sections 7 and 9 govern later re-entry and appeals.|Distinguishes wrong information from breach and keeps the limited rectification proviso.|Check notified territorial exclusions and the conditions of allotment.
PS9|Punjab Firewood and Charcoal (Restriction) Act, 1964|Act|3|It extends to the whole of the province of 4[the Punjab]|s. 3|3;4|Fuel use restrictions|Prohibition, categorical exceptions and notified permission|cross-page multiple clauses|Sections 1 and 2 and relevant notifications determine operative places and scope.|Keeps domestic and personal-use exceptions and conditional permission.|Verify area-specific commencement and permissions independently.
PL2|Punjab Mines and Minerals Act 2025|Act|5|It extends to whole of the Punjab|s. 57|51|Mineral financing|Security interests, notice and enforcement restrictions|multiple clauses|Sections 2, 52 and 58 provide defined terms and transfer/control context.|Includes both notice timelines, substantive limitations and later consent.|Verify Gazette commencement and any applicable mineral agreement.
ST1|Quaid-i-Azam’s Mazar (Protection and Maintenance) Ordinance, 1971|Ordinance|2|means the Quaid-i-Azam’s Mazar at Karachi and the plots of land and structures appurtenant thereto|s. 6|3|Protected-site access|Geographic boundary of meeting and activity restriction|qualified|Section 2(b) supplies the defined Mazar boundary.|Preserves the site-specific boundary and distance qualification.|Federal enactment with Karachi-site scope. Confirm the operative site definition independently.
ST2|Transfer of Evacuee Land (Katchi Abadi) Act, 1972|Act|2|The Act came into force in the Province of Sind on 20-1-1973|s. 5|3|Occupant property rights|Eligibility, lot limit, price and payment options|multiple clauses|Sections 2 and 4(2) supply the appointed date, defined land and described exclusion.|Keeps the shop exception, payment alternatives and compensation pool definitions.|Shared federal extent. The printed Gazette citation records Sind commencement and requires independent checking.
ST3|Tramways Act, 1886|Act|4|This Act has been extended to the town of Karachi and its suburbs|s. 12|12|Public transport safety|Pre-opening inspection and certification|single clause|Section 3 defines tramway and the Gazette extension supplies geographical context.|Extends the opening restriction to portions, additions and extensions.|Historic extension is cited in the printed footnote. Check the separate Karachi tramway enactment and applicable version.
ST6|Banks (Transfer of Assets and Liabilities) Act, 1974|Act|5|Eastern Mercantile Bank Limited located at Karachi, Lahore, Gujranwala, Islamabad, Hyderabad|s. 6|3|Transferred bank liabilities|Authority to except liabilities from statutory vesting|qualified|Sections 2 and 4 and the Schedule identify covered branches and transfer mechanism.|Records the exception power for specified branch undertakings, including listed Sindh branches.|Federal enactment with shared scheduled application. Do not generalize to other branches.
ST8|Land Improvement Loans Act, 1883|Act|2|has been extended to the District of Khairpur|s. 5|4|Land improvement loan procedure|Notice, objections and court referral exception|multiple clauses|Section 1 and the cited Gazette establish territorial commencement. Section 4 identifies loans under the Act.|Preserves the discretionary notice, written decision on objections and mandatory postponement where a court must decide.|Check the cited Khairpur extension and the apparent footnote marker in subsection (1).
ST9|Reformatory Schools Act, 1897|Act|3|extend in the first instance to Sind and the Karachi Division and East Pakistan|s. 13|7|Historical juvenile custody|Age inquiry and outer age limit for detention|multiple clauses|Definitions and other eligibility rules appear elsewhere. The excerpt addresses the post-placement procedure.|Includes the understated-age trigger, reporting obligation and detention limit.|Historical shared extent in an adapted compilation. Verify the Sindh-applicable version and later juvenile law before final selection.
""".strip()

BOUNDARIES = {
    "FS6": [("22. Prohibition on sale", "")],
    "FS7": [("3. Appointment. An employee", ""), ("Explanation.___ In this section", "")],
    "FL1": [("123. Burden of proving death", "125. Burden of proof")],
    "FL8": [("39. Complaints.", "________")],
    "KS2": [("4. Termination of apprenticeship", ""), ("apprenticeship contract shall stand", "5. Apprenticeship")],
    "KS7": [("5. Jurisdiction to try offences.", "")],
    "KS10": [("(s) issue No Objection", "(t) prescribe")],
    "KL9": [("48. Environmental and recreational duties.", "CHAPTER XI")],
    "PS1": [("6. Payment of contributions.", "1Sub-section (4)"), ("(2) Where the contribution", "7. Powers")],
    "PS3": [("19. Issuance of receipt.", "")],
    "PS4": [("24. Members prohibited", "26. Validation")],
    "PS8": [("6. Cancellation of allotment.", "7. Re-entry")],
    "PS9": [("3. Restrictions on burning", "1For statement"), ("(ii) any brick-kiln", "4. Penalty")],
    "PL2": [("57. Security interests", "58. Change of control")],
    "ST1": [("6. Meetings, etc.", "7. Entry")],
    "ST2": [("5. Conferment of proprietary", "6. Resumption")],
    "ST3": [("12. Inspection of tramway", "13. Agreement")],
    "ST6": [("6. Excepted liabilities.", "7. Delivery")],
    "ST8": [("5. (1) When an application for a loan", "6. (1) Every loan")],
    "ST9": [("13. (1) If at any time", "14. The")],
}
IDENTITY_PAGES = {"ST6": 2}
IDENTITY_ANCHORS = {"FL1": "THE QANUN-E-SHAHADAT, 1984 PRESIDENT?S ORDER No. X OF 1984"}
DEPENDENT = set(BOUNDARIES) - {"FS6", "FL1", "KS7", "PS3", "PS4", "ST9"}

REASONS = {
    "FS1 FS3 FS4 FS5 FL6 KS4 KS5 KS8 KS9": "Deprioritized security, transport or enforcement material after comparing earlier needs.",
    "FS2 FS8 FL2 FL3 FL10 PL5 PL8": "General infrastructure, property or municipal needs already represented, or legacy territorial issues.",
    "FS9 FS10": "Historical inheritance editions required separate applicability review.",
    "FL4 FL7": "Financial regulation already represented by more distinct needs.",
    "FL5": "Alternate Code of Criminal Procedure edition overlaps an earlier source family.",
    "FL9": "Substantially defective extraction in the Gazette cover.",
    "KS1 KL2 KL7 KL10 PL1": "Historical adaptation or institutional scope needed separate review.",
    "KS3 KS6 KL4 KL6 KL8 PL9": "Finance or tax material overlapped prior topics or required version resolution.",
    "KL1 KL3 KL5 PL4 PL6 PL7 PL10 SX1": "Overlap with earlier source family or subject.",
    "PS2 PS5 PS7 PS10": "Deprioritized in comparison with less represented needs.",
    "PS6": "Historical repeal and transfer instrument requiring separate scope review.",
    "PL3": "General scope and provincial substitutions require separate review.",
    "SS1 SS3 SS4 SS5 SS6 SS7 SS8 SS10 SS11 SS12 SL1 SL2 SL3 SL4 SL5 SL6 SL7 SL8": "Federal, shared, or mixed compilation without suitable novel Sindh operative scope.",
    "SS2 SS9": "Companion instrument or alternative copy of an earlier source.",
    "ST4": "The printed statute excludes civil jails in Sind and Karachi from its operation.",
    "ST5": "Parallel version with less explicit Sind scope in the body.",
    "ST7": "KP-adapted edition with a Sindh footnote. The footnote alone does not resolve the relevant version.",
}

def queues(manifest: list[dict], ids: set[str], hashes: set[str]) -> dict[str, dict]:
    """Order eligible source rows by seed, folder and document length."""
    eligible = sorted(
        (r for r in manifest if r["error"] is None and r["pages"]
         and r["document_id"] not in ids and r["sha256"] not in hashes),
        key=lambda r: (sha256(f"{SEED}:{r['document_id']}".encode()).hexdigest(), r["document_id"]),
    )
    result = {}
    for code, jurisdiction in JURISDICTIONS.items():
        for label, long in (("S", False), ("L", True)):
            pool = [r for r in eligible if r["jurisdiction"] == jurisdiction and (r["pages"] > 40) == long]
            result.update({f"{code}{label}{i}": r
                           for i, r in enumerate(pool[:30 if code == "S" else 10], 1)})
    queued = {row["document_id"] for row in result.values()}
    names = [r for r in eligible if r["document_id"] not in queued
             and re.search(r"\b(?:sindh?|karachi)\b", Path(r["source"]).name, re.I)]
    result.update({f"SX{i}": r for i, r in enumerate(names[:18], 1)})
    for i, prefix in enumerate(TERRITORIAL_LEADS, 1):
        matches = [r for r in eligible if r["document_id"].startswith(prefix)]
        if len(matches) != 1 or any(matches[0]["document_id"] == r["document_id"] for r in result.values()):
            raise ValueError(f"Ambiguous territorial lead: {prefix}")
        result[f"ST{i}"] = matches[0]
    return result


def discover(dataset: Path, corpus: Path) -> dict:
    """Verify originals, novelty and exact frozen evidence for the reviewed queue."""
    for name, expected in HASHES.items():
        if digest(dataset / name) != expected:
            raise ValueError(f"Frozen corpus hash mismatch: {name}")
    prior = [r for path in PRIOR for r in json.loads(path.read_text(encoding="utf-8"))["candidates"]]
    prototype = list(records(PROTOTYPE))
    development = json.loads(DEVELOPMENT.read_text(encoding="utf-8"))["pairs"]
    ids = {r["document_id"] for r in prior + prototype + development}
    hashes = {r["pdf_sha256"] for r in prior} | {r["sha256"] for r in prototype}
    titles = {title_words(r["instrument"]) for r in prior}
    provisions = {provision_key(r) for r in prior}
    passages = [title_words(r["supporting_passage"]) for r in prior]
    manifest = list(records(dataset / "corpus_manifest.jsonl"))
    review = queues(manifest, ids, hashes)
    reasons = {key: reason for group, reason in REASONS.items() for key in group.split()}
    if set(review) != set(BOUNDARIES) | set(reasons) or set(BOUNDARIES) & set(reasons):
        raise ValueError(f"Unresolved review dispositions: {set(review) ^ (set(BOUNDARIES) | set(reasons))}")
    selected = {review[k]["document_id"] for k in BOUNDARIES}
    pages, chunks = defaultdict(dict), defaultdict(list)
    for page in records(dataset / "pages.jsonl"):
        if page["document_id"] in selected:
            pages[page["document_id"]][page["page_number"]] = page
    for chunk in records(dataset / "chunks.jsonl"):
        if chunk["document_id"] in selected:
            chunks[chunk["document_id"]].append(chunk)

    candidates = []
    for spec in SPECS.splitlines():
        key, title, kind, scope_page, scope, label, nums, topic, need, structure, deps, reason, uncertainty = spec.split("|")
        scope_page = int(scope_page)
        numbers = list(map(int, nums.split(";")))
        row = review[key]
        did = row["document_id"]
        source = corpus / row["source"]
        title_key = title_words(title)
        provision = provision_key({"instrument": title, "provision": label})
        if title_key in titles or provision in provisions or row["sha256"] in hashes:
            raise ValueError(f"Duplicate instrument or provision: {key}")
        if digest(source) != row["sha256"]:
            raise ValueError(f"Original PDF checksum differs: {key}")
        identity_page = IDENTITY_PAGES.get(key, scope_page)
        with pymupdf.open(source) as pdf:
            for n in sorted(set(numbers) | {scope_page, identity_page}):
                page = pages[did][n]
                if page["status"] != "text" or clean_text(pdf[n - 1].get_text("text")) != page["cleaned_text"]:
                    raise ValueError(f"Frozen page differs from original: {key}, page {n}")
        identity = IDENTITY_ANCHORS.get(key, title)
        if title_words(identity) not in title_words(pages[did][identity_page]["cleaned_text"]):
            raise ValueError(f"Printed title missing: {key}")
        if scope not in normalized(pages[did][scope_page]["cleaned_text"]):
            raise ValueError(f"Printed territorial evidence missing: {key}")
        passage, spans, matched = passage_coverage(numbers, BOUNDARIES[key], pages[did], chunks[did])
        if similar_evidence(passage, passages):
            raise ValueError(f"Duplicate or closely similar excerpt: {key}")
        titles.add(title_key)
        provisions.add(provision)
        hashes.add(row["sha256"])
        passages.append(title_words(passage))
        minimal = minimum_cover(spans, matched, pages[did])
        candidates.append({
            "candidate_id": f"B07-{len(candidates) + 1:02}", "queue_position": key,
            "jurisdiction": JURISDICTIONS[key[0]], "instrument": title, "instrument_type": kind,
            "printed_identity_anchor": identity, "identity_pdf_page": identity_page,
            "scope_basis": scope, "scope_pdf_page": scope_page, "subject": topic,
            "information_need_type": need, "source_pdf": row["source"], "pdf_sha256": row["sha256"],
            "document_id": did, "instrument_pdf_pages": row["pages"], "provision": label,
            "pdf_page": numbers[0], "pdf_pages": numbers, "supporting_passage": passage,
            "structure": structure, "page_cleaned_char_spans": spans, "possible_evidence_chunks": matched,
            "single_chunk_contains_full_excerpt": any(chunk["coverage"] == "full" for chunk in matched),
            "minimum_evidence_chunk_ids": minimal, "collective_excerpt_coverage_complete": True,
            "interpretation_requires_external_text": key in DEPENDENT,
            "cross_reference_dependencies": deps, "selection_reason": reason,
            "uncertainties": uncertainty, "independent_review": "Pending",
        })
    counts = Counter(r["jurisdiction"] for r in candidates)
    if counts != dict(zip(JURISDICTIONS.values(), (4, 4, 6, 6), strict=True)):
        raise ValueError(f"Unexpected shortlist composition: {counts}")
    return {
        "batch": "07", "split": "held_out_test_candidate_sources", "seed": SEED,
        "jurisdiction_counts": dict(counts), "frozen_sha256": HASHES,
        "prior_document_ids_excluded": len(ids),
        "prior_source_exclusions": [
            {"document_id": r["document_id"], "pdf_sha256": r["sha256"]}
            for r in sorted(manifest, key=lambda row: row["document_id"]) if r["document_id"] in ids
        ],
        "exclusion_inputs_sha256": {path.as_posix(): digest(path) for path in [*PRIOR, DEVELOPMENT, PROTOTYPE]},
        "candidates": candidates,
        "rejected": [
            {"queue_position": k, "document_id": r["document_id"], "source_pdf": r["source"],
             "pdf_sha256": r["sha256"], "reason": reasons[k]}
            for k, r in review.items() if k in reasons
        ],
    }


def main() -> None:
    """Replay the selection and write a new Batch 07 audit without overwriting a prior file."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dataset", "corpus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    result = discover(args.dataset, args.corpus)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
