"""Replay the reviewed Batch 04 selections against frozen Stage 5 evidence."""

import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from hashlib import sha256
import json
from pathlib import Path
import re

import pymupdf

from .audit_stage5 import records
from .pdf_loader import clean_text
from .stage7_batch01 import HASHES, digest, normalized, title_words
from .stage7_batch02 import JURISDICTIONS, PROTOTYPE, excerpt_and_chunks
from .stage7_batch03 import DEVELOPMENT, provision_key

SEED = 440731
PRIOR = [Path(f"evaluation/stage7-batch{n:02}-candidates.json") for n in range(1, 4)]
# Reviewed boundaries are page|inclusive start|exclusive end. Empty ends mean
# page end. A literal physical page header is skipped only on continuations.
SPECS = """
FS4|Inspection Agencies (Registration and Regulation) Ordinance, 1981|Ordinance|Pre-shipment inspection|Registration bar|single clause|2|It extends to the whole of Pakistan|s. 5|3|Prohibition of inspection by an unregistered firm|Section 2(e) defines inspection. Section 3 identifies the Authority.|Captures both prohibited activities and the express inclusion of foreign companies.|Section 1(3) refers to Gazette commencement. The operative short-title line is truncated, so the edition's full heading and ordinance number establish identity.
FS10|National Institute of Oceanography Act, 2007|Act|Research ownership|Vesting of research rights|qualified|3|It extends to the whole of Pakistan|s. 21|11|Discoveries and inventions to vest|Applicable rules govern allocation between the Institute and researchers.|Covers inventions, discoveries and listed improvements made in employment.|Compare the wording of the printed Act and applicable rules.
FL3|Limitation Act, 1908|Act|Civil procedure|Excluding time spent in a proceeding before another forum|multiple clauses|3|It extends to the whole of Pakistan|s. 14|8|Exclusion of time of proceeding Bona fide|Section 2 definitions and the applicable limitation period supply context.|Includes different tests for suits and applications and all three explanations.|Check the apparent punctuation after from and the relevance of special limitation laws.
FL9|Pakistan Merchant Shipping Ordinance, 2001|Ordinance|Maritime registration|Replacement and provisional certificates|cross-page multiple clauses|29|It extends to the whole of Pakistan|s. 26|40;41|Provision for loss of certificate|Sections 1, 2 and 21 address application, definitions and port of registry.|Preserves both port triggers, responsibility for declarations and return of the provisional certificate.|Compare the apparent errors in the officer descriptions against the rendered text.
KS3|Khyber Pakhtunkhwa Registration of Brick Kilns Act, 2024|Act|Industrial registration|Certificate duration and renewal|qualified|2|It shall extend to the whole of the Province of Khyber Pakhtunkhwa|s. 6|4|Term of registration certificate and its renewal|Prescribed fees and application manner are outside the excerpt.|Includes the one-year term and both renewal conditions.|Check any implementing rules and notified fees separately.
KS9|Khyber Pakhtunkhwa Delimitation of Local Councils Act, 2015|Act|Electoral geography|Village and neighbourhood boundary units and waiver|multiple clauses|2|It extends to the whole of the Province of the Khyber Pakhtunkhwa except|s. 10|5|Delimitation of village council and neighbourhood council|Section 2 defines the Commission and statutory terms. Section 1 limits territorial application.|Preserves census and settlement units, population limits and case-specific waiver.|Confirm commencement and later election legislation independently.
KL1|Shaheed Benazir Bhutto University, Sheringal Regulation, 2009|Regulation|Higher education access|Non-discrimination, fee increases and financial aid|cross-page multiple clauses|5|the Governor of the 2[Khyber Pakhtunkhwa], with the approval of the President, is pleased to make the following Regulation|s. 5|8;9|University open to all|Section 4 specifies the institution's jurisdiction. Chancellor and Senate are defined institutional actors.|Preserves the admission qualification, fee exception and resource-limited aid duty.|Historically promulgated under the tribal-area regulation power. Check the current charter independently.
KL3|Khyber Pakhtunkhwa Sales Tax on Services Act, 2022|Act|Business tax succession|Allocation of tax on business transfer|multiple clauses|5|It shall extend to the whole of Province of Khyber Pakhtunkhwa|s. 23|25|Sale or transfer of ownership of a business|Section 2 and applicable schedules determine registered persons and taxable services.|Retains both transferee registration scenarios, priority charge and the buyer-registration proviso.|Check service-specific effective dates and revisions independently.
PS4|Government Sadiq College Women University Bahawalpur Act 2012|Act|University oversight|Inquiry, directions and setting aside decisions|multiple clauses|6|The jurisdiction of the University shall be restricted to the Province of the Punjab|s. 9|6|Inspection and inquiry|Section 8 identifies the Chancellor and section 19 the Syndicate.|Captures the progression from inquiry and consultation to directions and distinct set-aside grounds.|The printed title year differs from the 2013 enactment number.
PS6|Punjab Pre-emption Act 1991|Act|Property pre-emption|Demand sequence, time and postal exception|multiple clauses|3|It extends to the whole of the Punjab|s. 13|5|Demand of pre-emption|Sections 2, 14 and 30 cover definitions, agent or guardian demands and suit limitation.|Retains all three demands, the explanations, witness conditions and alternative when postal facilities are absent.|Check apparent spellings and applicability to the property concerned.
PS9|Punjab (Multan) Timber Market Act, 1973|Act|Market administration|Allotment functions and building conditions|multiple clauses|3|This Act was passed by the Punjab Assembly|s. 4|3|Allotments|Section 2 defines the market. Rules may specify the structures and deadline.|Covers allotment, pricing, recovery and structures as distinct powers.|Multan-specific scheme. Check institutional succession separately.
PS10|Notaries Ordinance 1961|Ordinance|Notarial practice|Certificate requirement and clerk exception|qualified|3|It extends to the whole of 4[the Punjab]|s. 9|5|Bar of practice without certificate|Section 5 governs issuance of the certificate of practice.|Preserves the narrowly phrased exception for presentation by a clerk.|Punjab-adapted edition includes an omitted subsection marker.
PL3|Punjab Irrigation, Drainage and Rivers Act 2023|Act|Water service standards|Quality duty, seasonal report and public inspection|multiple clauses|7|This Act extends to whole of the Punjab|s. 32|20|Minimum standards of irrigation and drainage services|Section 2 defines the actors. The rules fix the standards.|Retains the six-week reporting deadline and conditional public access.|Check applicable service standards in the relevant rules.
PL5|Ravi Urban Development Authority Act 2020|Act|Public procurement|Joint venture, outsourcing and procurement powers|multiple clauses|3|Be it enacted by Provincial Assembly of the Punjab|s. 33|16|Joint ventures and outsourcing|Section 1(2) and First Schedule bear on area. The section names the procurement and partnership Acts.|Includes delegation to sign agreements and the separate procurement rule-making power.|Compare the substituted provision with the superseded footnote and verify notification-defined area.
SL5|Code of Criminal Procedure, 1898|Act|Administrative orders|Duration and Gazette exception|qualified|78|SINDH AMENDMENT-SINHD ACT NO.VI OF 2018|s. 144(6)|78|No order under this section shall remain|Section 144(1) identifies the class of orders. The locally printed section 144(6) sets the time rule.|Uses the identifiable Sindh substitution and keeps both limits and the emergency exception.|Check the rendered amendment note, bracketed text and any later version. The compilation contains several jurisdictions.
SX2|Land Control (Karachi Division) Act, 1952|Act|Land control|Application, decision and cancellation of permission|multiple clauses|3|It extends to the 1[Karachi Division]|s. 6|5|Application for permission to build|Sections 2, 3 and 5 identify the officer, controlled area and permission required.|Preserves written decision, conditions and cancellation grounds. Distinct from a completion report after building.|Historical Karachi-only text. Check designation and current applicability independently.
SX3|Sind Textile Board Ordinance, 1949|Ordinance|Public enterprise winding up|Dissolution routes, timing and interim duties|multiple clauses|2|It extends to 1[* * *] Sind and the 2[Karachi Division]|s. 14|5|Winding up of the Board|Section 2 identifies the Director and Government.|Preserves both dissolution routes and their different three-month triggers.|Historical territorial extent and institutional status require independent review.
SX5|Karachi Electricity Control Act, 1952|Act|Electricity administration|Continuing effect of earlier orders|qualified|2|It extends to the 1[Karachi Division]|s. 5|3|Continuance of existing orders|Earlier orders derive from the Sind Electricity Control Act, 1947.|Includes immediately prior effect and consistency conditions for continuation.|The printed transitional rule is historical. Check applicability to the order and edition separately.
SX7|Insolvency (Karachi Division) Act, 1909|Act|Insolvency|Debtor petition eligibility and repeat-petition leave|multiple clauses|8|An Act to amend the law of Insolvency in 3[the Karachi Division|s. 14|13|Conditions on which debtor may petition|Sections 2 and 3 define terms and the forum. Subsection (2) refers to the Provincial Insolvency Act, 1920.|Includes all alternate eligibility grounds and both bases for granting leave.|Verify historical thresholds, name and applicable insolvency regime.
SX11|Karachi Hotels and Lodging Houses (Control) Act, 1950|Act|Hospitality regulation|Guest eviction protection, exceptions and process|multiple clauses|3|It extends to the 2[Karachi Division]|s. 11|6|Conditions applicable to eviction of guests|Sections 2 and 6 identify the fair rate. Section 12 requires an enquiry.|Keeps grounds, notice cap and opportunity to show cause. Concerns hotel guests and Controller orders.|Historical local scope. Check commencement and any superseding rules.
""".strip()

BOUNDARIES = {
    "FS4": [("5. Prohibition", "6. Registration")],
    "FS10": [("21. Discoveries", "22. Declaration")],
    "FL3": [("14. Exclusion", "15. Exclusion")],
    "FL9": [("26. Provision", ""), ("(a) is outside Pakistan", "27. Endorsement")],
    "KS3": [("6. Term of registration", "CHAPTER-II")],
    "KS9": [("10. Delimitation", "11. Principles")],
    "KL1": [("5. University open", ""), ("qualified for admission", "6. Powers")],
    "KL3": [("23. Sale or transfer", "24. Estate")],
    "PS4": [("9. Inspection and inquiry.", "")],
    "PS6": [("13. Demand of pre-emption.", "14. Demand")],
    "PS9": [("4. Allotments.", "5. Occupation")],
    "PS10": [("9. Bar of practice", "10. Removal")],
    "PL3": [("32. Minimum standards", "33. Independent")],
    "PL5": [("1[33. Joint ventures", "34. Ravi")],
    "SL5": [("(6) No order under this section", "(7) 8[Omitted]")],
    "SX2": [("6. Application for permission", "7. Power of removal")],
    "SX3": [("14. Winding up", "1Subs. by A. O.")],
    "SX5": [("5. Continuance", "6. Penalty")],
    "SX7": [("1[14. Conditions", "15. Proceedings")],
    "SX11": [("11. Conditions applicable", "12. Procedure")],
}

REJECTION_GROUPS = {
    "FS1 FS3 FS5 PS8": "Administrative or institutional coverage already represented by a more distinct provision.",
    "FS2 FS6 FS9 FL2 FL10 PS1 PS7 KS8": "Validation, rescission or historical repeal/version concerns made a standalone provision less suitable.",
    "FS7 FL1 FL5 FL6 SS8 SS11 SS12 SL8 SL9 SX6": "Deprioritized military, policing or criminal subjects in favor of underrepresented administrative and civil information needs.",
    "FS8 SX1": "Instrument subject too close to earlier food or price regulation selections.",
    "FL4 SL3": "Parallel versions of the general evidence instrument. Screened out together.",
    "FL7 KS2 KS5 KL2 KL5 KL9 PL6": "General or historical land, municipal or omnibus text with separate adaptation or scope questions.",
    "FL8": "General electricity text deprioritized in favor of the specific Karachi transitional provision.",
    "KS1 KS4 KS10": "Historic or cross-territory scope requires separate applicability review.",
    "KS6 KS7 PS2": "Omnibus finance amendments require separate instrument/version resolution.",
    "KL4": "University coverage represented by the scoped regulation and a distinct oversight provision.",
    "KL6 PL4 PL8": "Worker/mining regulation overlaps earlier source families or subject screening.",
    "KL7 PL7": "Local government family or information needs overlap previous shortlists.",
    "KL8": "Historical commission applicability and institutional succession warrant separate review.",
    "KL10 PL9 SX10 SS4 SS6 SX4": "Overlaps an earlier source family, companion instrument or substantially similar subject.",
    "PS3 PS5": "Deprioritized employment removal and gambling subjects after comparison with earlier batches.",
    "PL1": "Local adaptation and historical institutional context require separate review.",
    "PL2": "Avoided two provincial sales tax instruments in this batch.",
    "PL10": "Printed general extent and Punjab-specific substitutions require provision-level adaptation review.",
    "SS1 SS2 SS3 SS5": "General or multi-jurisdiction compilation without sufficient localized scope for a new selection.",
    "SS7 SS9 SS10 SL1 SL2 SL4 SL6 SL7": "Federal base or companion text in the Sindh source folder.",
    "SX8 SX9 SX12": "Karachi name or institutional location alone does not establish a verified Sindh territorial provision.",
}


def queues(manifest: list[dict], prior_ids: set[str], prior_hashes: set[str]) -> dict[str, dict]:
    """Create stable length strata and supplemental geographic leads."""
    rows = sorted(
        (r for r in manifest if not r["error"] and r["pages"] and r["document_id"] not in prior_ids
         and r["sha256"] not in prior_hashes),
        key=lambda r: (sha256(f"{SEED}:{r['document_id']}".encode()).hexdigest(), r["document_id"]),
    )
    result = {}
    for key, jurisdiction in JURISDICTIONS.items():
        for label, long in (("S", False), ("L", True)):
            pool = [r for r in rows if r["jurisdiction"] == jurisdiction and (r["pages"] > 40) == long]
            result.update({f"{key}{label}{i}": r for i, r in enumerate(pool[:30 if key == "S" else 10], 1)})
    queued = {row["document_id"] for row in result.values()}
    extra = [r for r in rows if r["document_id"] not in queued
             and re.search(r"\b(?:sindh?|karachi)\b", Path(r["source"]).name, re.I)]
    result.update({f"SX{i}": r for i, r in enumerate(extra[:18], 1)})
    return result


def passage_coverage(numbers: list[int], boundaries: list, pages: dict, chunks: list) -> tuple:
    """Map exact page spans and mark a chunk full only if it contains every span."""
    spans, passages, overlaps = [], [], defaultdict(list)
    for number, (begin, end) in zip(numbers, boundaries, strict=True):
        raw = pages[number]["cleaned_text"]
        if not end:
            end = "<<<PAGE_BOUNDARY>>>"
            raw += f"\n{end}"
        passage, span, evidence = excerpt_and_chunks(raw, begin, end, number, pages, chunks)
        passages.append(passage)
        spans.append({"pdf_page": number, "span": span})
        for item in evidence:
            overlaps[item["chunk_id"]].append({
                "pdf_page": number, "span": item["pdf_page_cleaned_char_span"],
            })
    mapped = [{"chunk_id": key, "coverage": "full" if parts == spans else "partial",
               "page_spans": parts} for key, parts in overlaps.items()]
    return "\n\n".join(passages), spans, mapped


def similar_evidence(passage: str, prior: list[str]) -> bool:
    """Screen identical and highly similar normalized word sequences."""
    tokens = title_words(passage).split()
    for earlier in prior:
        other = earlier.split()
        if tokens == other or SequenceMatcher(None, tokens, other, autojunk=False).ratio() >= 0.80:
            return True
    return False


def discover(dataset: Path, corpus: Path) -> dict:
    """Validate the reviewed source queue, original PDFs and all frozen evidence."""
    for name, expected in HASHES.items():
        if digest(dataset / name) != expected:
            raise ValueError(f"Frozen corpus hash mismatch: {name}")
    prior = [row for path in PRIOR for row in json.loads(path.read_text(encoding="utf-8"))["candidates"]]
    prototype = list(records(PROTOTYPE))
    development = json.loads(DEVELOPMENT.read_text(encoding="utf-8"))["pairs"]
    ids = {row["document_id"] for row in prior + prototype + development}
    hashes = {r["pdf_sha256"] for r in prior} | {r["sha256"] for r in prototype}
    titles = {title_words(r["instrument"]) for r in prior}
    provisions = {provision_key(r) for r in prior}
    passages = [title_words(r["supporting_passage"]) for r in prior]
    queue = queues(list(records(dataset / "corpus_manifest.jsonl")), ids, hashes)
    rejection = {key: reason for group, reason in REJECTION_GROUPS.items() for key in group.split()}
    if set(queue) != set(BOUNDARIES) | set(rejection) or set(BOUNDARIES) & set(rejection):
        raise ValueError(f"Unresolved queue dispositions: {set(queue) ^ (set(BOUNDARIES) | set(rejection))}")
    selected_ids = {queue[key]["document_id"] for key in BOUNDARIES}
    pages, chunks = defaultdict(dict), defaultdict(list)
    for page in records(dataset / "pages.jsonl"):
        if page["document_id"] in selected_ids:
            pages[page["document_id"]][page["page_number"]] = page
    for chunk in records(dataset / "chunks.jsonl"):
        if chunk["document_id"] in selected_ids:
            chunks[chunk["document_id"]].append(chunk)

    candidates = []
    for spec in SPECS.splitlines():
        key, title, kind, subject, need, complexity, scope_n, scope, label, nums, anchor, dependency, rationale, uncertainty = spec.split("|")
        numbers = list(map(int, nums.split(";")))
        scope_n = int(scope_n)
        row = queue[key]
        did = row["document_id"]
        source = corpus / row["source"]
        identity_n = 1 if key in {"SL5", "PS4", "PS10", "SX2", "SX7", "SX11"} else scope_n
        identity = "Insolvency Karachi Division Act, 1909" if key == "SX7" else title
        provision = provision_key({"instrument": title, "provision": label})
        if title_words(title) in titles or provision in provisions or row["sha256"] in hashes:
            raise ValueError(f"Duplicate instrument or provision: {key}")
        if digest(source) != row["sha256"]:
            raise ValueError(f"PDF checksum mismatch: {key}")
        with pymupdf.open(source) as pdf:
            for n in set(numbers) | {scope_n, identity_n}:
                page = pages[did][n]
                if page["status"] != "text" or clean_text(pdf[n - 1].get_text("text")) != page["cleaned_text"]:
                    raise ValueError(f"Frozen page differs from original: {key}, page {n}")
        if title_words(identity) not in title_words(pages[did][identity_n]["cleaned_text"]):
            raise ValueError(f"Missing printed title: {key}")
        if scope not in normalized(pages[did][scope_n]["cleaned_text"]):
            raise ValueError(f"Missing printed scope: {key}")
        if anchor not in normalized(pages[did][numbers[0]]["cleaned_text"]):
            raise ValueError(f"Missing evidence identity: {key}")
        passage, spans, matched = passage_coverage(numbers, BOUNDARIES[key], pages[did], chunks[did])
        if similar_evidence(passage, passages):
            raise ValueError(f"Duplicate or closely similar passage: {key}")
        passages.append(title_words(passage))
        titles.add(title_words(title))
        provisions.add(provision)
        hashes.add(row["sha256"])
        full = any(chunk["coverage"] == "full" for chunk in matched)
        candidates.append({
            "candidate_id": f"B04-{len(candidates) + 1:02}", "queue_position": key,
            "jurisdiction": JURISDICTIONS[key[0]], "instrument": title, "instrument_type": kind,
            "printed_identity_anchor": identity, "identity_pdf_page": identity_n,
            "scope_basis": scope, "scope_pdf_page": scope_n, "subject": subject,
            "information_need_type": need, "source_pdf": row["source"], "pdf_sha256": row["sha256"],
            "document_id": did, "instrument_pdf_pages": row["pages"], "provision": label,
            "pdf_page": numbers[0], "pdf_pages": numbers, "supporting_passage": passage,
            "structure": complexity, "page_cleaned_char_spans": spans, "possible_evidence_chunks": matched,
            "single_chunk_contains_full_excerpt": full, "cross_reference_dependencies": dependency,
            "selection_reason": rationale, "uncertainties": uncertainty, "independent_review": "Pending",
        })
    counts = Counter(r["jurisdiction"] for r in candidates)
    if counts != dict(zip(JURISDICTIONS.values(), (4, 4, 6, 6), strict=True)):
        raise ValueError(f"Unexpected shortlist composition: {counts}")
    return {
        "batch": "04", "split": "held_out_test_candidate_sources", "seed": SEED,
        "jurisdiction_counts": dict(counts), "frozen_sha256": HASHES,
        "prior_document_ids_excluded": len(ids),
        "exclusion_inputs_sha256": {path.as_posix(): digest(path) for path in [*PRIOR, DEVELOPMENT, PROTOTYPE]},
        "candidates": candidates,
        "rejected": [
            {"queue_position": key, "document_id": row["document_id"], "source_pdf": row["source"],
             "pdf_sha256": row["sha256"], "reason": rejection[key]}
            for key, row in queue.items() if key in rejection
        ],
    }


def main() -> None:
    """Replay and save a new Batch 04 audit."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dataset", "corpus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    result = discover(args.dataset, args.corpus)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
