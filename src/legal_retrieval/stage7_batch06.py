"""Replay the reviewed Batch 06 selections against frozen Stage 5 evidence."""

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

SEED = 660419
PRIOR = [Path(f"evaluation/stage7-batch{n:02}-candidates.json") for n in range(1, 6)]
TERRITORIAL_LEADS = ("765449c3", "c9f7ee1c", "30bd0ca8", "557076e7", "684b6fec")

# Reviewed source identity, statutory need, and dependencies for each queue entry.
SPECS = """
FS2|Legal Tender (Inscribed Notes) Ordinance, 1977|Ordinance|2|It extends to the whole of Pakistan|s. 3|2|Currency|Loss of tender status, exemption and advance exchange|multiple clauses|Section 2 defines notes. The Gazette notification supplies the applicable day.|Captures the government-directed exception and pre-cutoff exchange right.|The short-title clause is incomplete in extraction. Verify the full printed heading and the operative notification.
FS6|System of Sardari (Abolition) Act, 1976|Act|1|It extends to the whole of Pakistan|ss. 3-4|1;2|Customary authority|Restrictions and government allowance saving|cross-page multiple clauses|Section 2 defines Sardar. Section 3 refers to separately conferred lawful powers.|Includes all prohibitions and the distinct saving for individual service allowances.|Confirm the page break and statutory exceptions in the printed edition.
FL5|Securities and Exchange Commission of Pakistan Act, 1997|Act|6|It extends to the whole of Pakistan|s. 32(1)-(4)|29|Financial investigations|Examination, correction and recording a refusal|multiple clauses|Section 29(1) supplies the investigation context. Subsection (5) addresses offences outside the selected procedural need.|Preserves the correction opportunity and the procedure if the witness refuses to sign.|Compare apparent missing words or unusual print in subsection (2).
FL8|Banking Companies Ordinance, 1962|Ordinance|8|It extends to the whole of Pakistan|s. 31(9)-(14)|36;37|Unclaimed deposits|Competing claims, discharge and nonresident procedure|cross-page multiple clauses|Section 31(1) defines the transferred amounts. Subsections (15)-(17) govern later finality, appeal and adjudication.|Includes both claim routes, the bank deadline, genuineness finding and nonresident exception.|Check the 2024 amendment markers and apparent editorial wording in subsection (10).
KS3|Khyber Pakhtunkhwa Animals Feed Stuff and Compound Feed Act, 2024|Act|2|It shall extend to whole of the Province of Khyber Pakhtunkhwa|ss. 6-7|6|Feed regulation|Suspension and cancellation safeguards|multiple clauses|Section 2 defines the authorities. Section 8 gives appeal rights outside this excerpt.|Keeps hearing, reasons, remedial steps, representation, deadline and fresh application route.|Verify the apparent use of council and relevant prescribed procedure.
KS6|Khyber Pakhtunkhwa Senior Citizens Act, 2014|Act|2|shall extend to the whole of the Province of the Khyber Pakhtunkhwa|s. 9|6;7|Older-person welfare|Card eligibility and statutory privileges|cross-page multiple clauses|Section 2 defines senior citizen. Rules supply application criteria and process.|Preserves all six listed card privileges and the age condition.|Check card implementation and applicable welfare rules separately.
KS9|Khyber Pakhtunkhwa Control of Advertisements relating to Medicines Act, 1946|Act|2|It shall apply to the whole of the 4[Province of the Khyber Pakhtunkhwa]|s. 3(i)|2;3|Medicines advertising|Publication restriction and professional distribution exception|cross-page qualified|Section 2 defines public place. Rules specify additional covered conditions.|Keeps the exception that begins on the continuation page.|Check split words, the marginal heading, the adapted title and notified commencement.
KL5|Khyber Pakhtunkhwa Wildlife and Biodiversity (Protection, Preservation, Conservation and Management) Act, 2015|Act|5|It extends to the whole of the Province of the Khyber Pakhtunkhwa|s. 52|26|Wildlife procedure|Evidence-taking powers and limits|multiple clauses|The Code of Civil Procedure supplies context for the enumerated powers.|Preserves the four specific powers incorporated for the purpose of this Act.|Check the original punctuation and referenced civil procedure separately.
PS1|Punjab Safe Medical Supplies Authority Act 2018|Act|3|It extends to whole of the Punjab|s. 5|5|Public body eligibility|Disqualification and conflict disclosure|multiple clauses|Section 4 identifies the membership framework.|Keeps the four conditions and the written-disclosure qualification.|Check notification-based commencement and the printed list conjunction.
PS3|Punjab Tobacco Vend Act, 1958|Act|3|the whole of the Province of 7[the Punjab] except the Tribal Areas|s. 3|4|Retail licensing|Dealer licence requirement and grower condition|qualified|Section 2 defines dealer licence, manufactured tobacco and urban area.|Preserves the grower qualification and the restriction to manufactured tobacco in urban areas.|Verify the adapted Punjab title and territorial exception.
PS6|Punjab Minor Mineral (Cancellation of Leases) Act, 1977|Act|3|It shall extend to the Province of the Punjab|s. 4|3;4|Mining lease compensation|Compensable works, review deadline and finality|cross-page multiple clauses|Section 3 identifies the qualifying cancellations. Section 2 defines the Director and lease.|Keeps the necessary-works limit, review timing, hearing and statutory finality language.|Historical cancellation scheme. Confirm the page-break text and relevant notification.
PS10|Punjab Hepatitis Act 2018|Act|3|It extends to whole of the Punjab|s. 17|6|Custodial health|Responsibility and time limit after admission|single clause|The excerpt supplies the duty and time trigger.|Preserves the seven-day outer limit and the named responsible officer.|Check the exact printed grammar and applicable edition.
PL4|Punjab Lands Improvement Tax Act, 1975|Act|3|This Act was passed by the Punjab Assembly|ss. 3-5|3|Land taxation|Scheduled areas, tax liability and arrears recovery|multiple clauses|The Schedule and any section 6 notifications identify affected areas.|Keeps rate, term, territorial schedule and recoverability together.|Historical rate and term do not establish current liabilities.
PL9|Sikh Gurdwaras Act, 1925|Act|7|It extends to the Punjab|ss. 142-143|54|Religious trust remedies|Standing, relief, advance notice and appeal|multiple clauses|Section 2 and Part III define the institutions and their status.|Includes the two-month notice condition alongside the relief and ninety-day appeal.|Check the substituted edition and territorial applicability.
SX1|Karachi Port Security Force Ordinance, 2002|Ordinance|3|It extends to the Ports limits of Karachi Port as defined under the First Schedule of this Ordinance|s. 16|10|Port statutory protection|Good-faith immunity and derivative instruments|qualified|The First Schedule determines the port limits. Applicable rules and regulations may supply the authority for the act.|Preserves the statutory good-faith qualification and covered forms of proceeding.|Port-only territorial reach. Verify the statutory version and avoid extending it to Sindh generally.
SX2|Karachi Electric Supply Corporation (Removal from Service) Ordinance, 1999|Ordinance|2|terms and conditions of service of any person employed by, or serving under, the Karachi Electric Supply Corporation|s. 2|2|Utility employment|Retirement, notice and show-cause period|multiple clauses|The individual terms of service determine ordinary retirement benefits mentioned in the excerpt.|Keeps distinct retirement and removal procedures and the additional pay rule.|Institution-limited federal instrument classified locally by operative reach. Verify its historic applicability.
SX4|Degree Awarding Status to Dawood College of Engineering and Technology, Karachi Act, 2010|Act|5|The Dawood College of Engineering and Technology, Karachi is hereby reconstituted and setup as a degree awarding institution|s. 33|25|College internal remedies|Appeal forum by originating decision maker|qualified|Sections 13, 17-21 and 34 help identify institutional actors and service context.|Preserves the two appeal forums for adverse service orders.|Institution-specific federal enactment for the Karachi college. Verify successor charter and rendered wording.
SX5|Karachi Rent Restriction Act, 1953|Act|3|It extends to the 2[Karachi Division]|s. 6|7|Tenant repair remedy|Deduction, cost ceiling and prior permission|qualified|Section 2(2)(c) defines the construction-cost denominator.|Covers repair deduction rather than eviction or rent evidence, and keeps both conditions.|The frozen rendering says riot where context suggests a transcription problem. Verify against the original.
ST2|Dekkhan Agriculturists’ Relief Act, 1879|Act|6|West Pakistan to any part or parts of Sindh|s. 22|15|Agricultural debt enforcement|Protected property, mortgage exception and limited possession|multiple clauses|Sections 2, 23, 29 and 31 qualify the protection and collection procedure.|Preserves the surviving-security exception, crop classification and limited possession process.|Section 1 describes notification-dependent extension and the footnote records a Sindh amendment. Verify the applicable extension for section 22 before final selection.
ST3|Forest Act, 1927|Act|6|It extends to Sind, the Punjab and the North-West Frontier Province|s. 28|14|Community forest rights|Assignment, cancellation and applicable management rules|multiple clauses|Reserved forest status and village-forest rules are determined outside the excerpt.|Preserves assignment, cancellation and the consistency exception for reserved-forest provisions.|The printed extent expressly includes Sindh alongside other territories. Verify the applicable provincial edition.
""".strip()

BOUNDARIES = {
    "FS2": [("3. Certain bank notes", "1 Added")],
    "FS6": [("3. Abolition of system", "'For Statement"), ("(e) demand or receive", "5. Penalty")],
    "FL5": [("32. Power to call", "(5) Any person")],
    "FL8": [("2[(9) Any banking company", "1Ins. by"), ("1[(14) Notwithstanding", "(15) Any decision")],
    "KS3": [("6. Suspension of license", "8. Appellate")],
    "KS6": [("9. Privileges to senior", ""), ("(e) separate medical wards", "10. Fund")],
    "KS9": [("3. (i) No person", "Provisions. 1."), ("Provided that this provision", "(ii) No person")],
    "KL5": [("52. Powers of the Wildlife Officer", "")],
    "PS1": [("5. Disqualification of members", "6. Functions")],
    "PS3": [("3. Prohibition against", "4. Grant")],
    "PS6": [("4. Payment of compensation", "1This Act"), ("or propriety of any finding", "5. Repeal")],
    "PS10": [("17. Testing of prisoners", "18. Test")],
    "PL4": [("3. Application of the Act", "6. Power to modify")],
    "PL9": [("1[142. Right of interested", "144. Government")],
    "SX1": [("16. Indemnity.", "17. Power")],
    "SX2": [("2. Removal of certain", "_________")],
    "SX4": [("33. Appeal to the Syndicate", "34. Service")],
    "SX5": [("6. Repairs by tenant.", "7. Restriction")],
    "ST2": [("22. Immoveable property", "7[22A.")],
    "ST3": [("28. Formation of village-forests.", "1Subs. by")],
}

IDENTITY_ANCHORS = {"KS9": "Control of advertisement relating to medicines Act, 1946"}
DEPENDENT = {"FS2", "FS6", "FL5", "FL8", "KS3", "KS6", "KS9", "KL5", "PS1", "PS3", "PS6",
             "PL4", "PL9", "SX1", "SX2", "SX4", "SX5", "ST2", "ST3"}

REASONS = {
    "FS1 FS10": "Closely related drug or pharmacy regulatory territory. Selected more distinct needs.",
    "FS3 KL4 KL6 PS7 PS9 PL2": "University governance already appears in earlier batches. Retained a different local appeals need.",
    "FS4 FS5 PS5": "Deprioritized service or security administration in favor of civil protections.",
    "FS7": "Historical abatement is narrower and less useful for evidence diversity.",
    "FS8": "Estate and land interests were already represented by other selected sources.",
    "FS9": "Insolvency overlaps the earlier Karachi insolvency instrument.",
    "FL1 FL4": "Cantonment instruments need separate comparison of versions and applicability.",
    "FL2 KL10 PL10": "Related earlier statutory family or substantially similar subject.",
    "FL3 SL1 SL2 SL3 SL4 SL5 SL6 SL7 SL8 SS1 SS2 SS3 SS4 SS5 SS6 SS8 SS9 SS10 SS11": "General or federal text, duplicate compilation or less distinct subject for the proposed stratum.",
    "FL6 FL9": "Omnibus or compilation structure needs version and provision review.",
    "FL7": "Repealed trade remedy instrument.",
    "FL10": "Substantially defective cover extraction requires further verification.",
    "KS1 KS7 KL8 PL5": "Historical finance or overlapping tax regime.",
    "KS2 KS8 KL1 KL2 KL3 KL7 PL7 ST4 ST5": "Historical or cross-territorial material without a sufficiently localized new provision.",
    "KS4 PS4": "Sector takeover or cancellation provisions were less distinct than the selected remedies.",
    "KS5 SX3": "Co-operative family already represented in the prior shortlists.",
    "KS10": "Deprioritized narrow prohibition after comparing statutory needs.",
    "KL9 PL8": "Local government already covered in earlier batches.",
    "PS2": "Medical teaching institutions overlap an earlier subject.",
    "PS8": "No new scoped source need selected from this general instrument.",
    "PL1": "Overlaps prior labour and workplace regulation.",
    "PL3": "General extent and local substitutions require separate provision-level review.",
    "PL6": "Mining already represented by a distinct compensation and review provision.",
    "SS7 SS12": "Companion compilation to a Stage 4 or earlier shortlisted source.",
    "ST1": "Printed operative licensing scope depends on Gazette designation and overlaps historical horse-race regulation.",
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
        identity_page = {"SX4": 4, "KL5": 1, "KS9": 1}.get(key, scope_page)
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
            "candidate_id": f"B06-{len(candidates) + 1:02}", "queue_position": key,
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
        "batch": "06", "split": "held_out_test_candidate_sources", "seed": SEED,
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
    """Replay the selection and write a new Batch 06 audit without overwriting a prior file."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dataset", "corpus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    result = discover(args.dataset, args.corpus)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
