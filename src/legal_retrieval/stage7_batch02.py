"""Replay held-out Batch 02 source discovery without running retrieval."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

import pymupdf

from .pdf_loader import clean_text
from .stage7_batch01 import HASHES, digest, normalized, title_words
from .audit_stage5 import records
from .text_splitter import PAGE_SEPARATOR

SEED = 20261130
JURISDICTIONS = {"F": "Federal", "K": "Khyber Pakhtunkhwa", "P": "Punjab", "S": "Sindh"}
PREFIXES = {"FS": 4, "FL": 5, "KS": 9, "KL": 2, "PS": 5, "PL": 7, "SS": 15, "SL": 4}
BATCH01 = Path("evaluation/stage7-batch01-candidates.json")
PROTOTYPE = Path("data/processed/prototype-c-v1/corpus_manifest.jsonl")

# Queue key, printed title, type, topic, information need, structure, scope page
# and anchor, evidence page and identifier, verbatim boundaries, review rationale.
SELECTIONS = [
    ("FS3", "Pakistan Council of Research in Water Resources Act, 2007", "Act", "Water research", "public programme function", "single clause", 3, "It extends to the whole of Pakistan", 4, "§4(c)", "(c) initiate national water quality", "(d) conduct and coordinate", "A complete enumerated function covering monitoring and safe-water technology."),
    ("FS4", "Price Control and Prevention of Profiteering and Hoarding Act, 1977", "Act", "Price regulation", "setting and applying price ceilings", "qualified", 2, "It extends to the whole of Pakistan", 4, "§6(1)–(2)", "6. Fixation of prices.", "1[(2A)", "Retains the Controller-General’s authority, governing orders, price variation and sale restriction. Scope is the printed extent clause."),
    ("FL4", "Insurance Ordinance, 2000", "Ordinance", "Insurance", "defined role and purpose", "single clause", 7, "It extends to the whole of Pakistan", 13, "§2(lxiii)", "(lxiii) “surveyor”", "(lxiv)", "A complete role definition confined to non-life insurance, including the extent of the opinion."),
    ("FL5", "Elections Act, 2017", "Act", "Electoral administration", "trigger, reporting interval and correction duty", "qualified", 12, "It extends to the whole of Pakistan", 31, "§43", "43. Information regarding deaths.", "44. Sharing of information", "An administrative reporting provision with its trigger, quarterly interval, recipient, and follow-on duty."),
    ("KS1", "Salinity Control and Reclamation of Land Act, 1988", "Act", "Land drainage", "compensation eligibility and valuation", "qualified", 2, "Province of the Khyber Pakhtunkhwa", 4, "§7", "7. If any damage", "8. If any person", "Preserves the notification-date condition, covered damage, valuation and decision maker."),
    ("KS6", "Khyber Pakhtunkhwa Injured Persons and Emergency (Medical Aid) Act, 2014", "Act", "Emergency-care administration", "consent rule and proviso", "qualified", 2, "It extends to the whole of the Province of the Khyber Pakhtunkhwa", 3, "§5", "5. Consent of relatives", "6. Shifting of an injured", "Retains both the emergency-treatment rule and the proviso for relatives who are present."),
    ("KS9", "Khyber Pakhtunkhwa Enforcement of Women's Property Rights Act, 2019", "Act", "Property-rights remedies", "discretionary compensation and measure", "qualified", 2, "It shall extend to the whole of the Province of the Khyber Pakhtunkhwa", 5, "§9", "9. Loss of rent.", "10. Execution of orders.", "Provides the trigger, responsible party, market-rent measure and duration."),
    ("KL2", "Forest Ordinance, 2002", "Ordinance", "Forestry", "publication and language duty", "qualified", 7, "Province of the Khyber Pakhtunkhwa", 22, "§21", "21. Publication of translation", "22. Power to revise", "Retains who publishes, the language, locality and timing relative to the reserved-forest notification."),
    ("PS3", "Punjab Mineral Development Corporation Act, 1975", "Act", "Mineral development", "application and exclusions", "qualified", 3, "It extends to the whole of the Province of the Punjab", 3, "§1(4)", "(4) It shall apply to all minerals", "CHAPTER I", "The application clause states all three resource exclusions together."),
    ("PS4", "Punjab Sound Systems (Regulation) Act 2015", "Act", "Noise regulation", "compounding conditions and disqualification", "multiple clauses", 3, "It shall extend to the whole of the Punjab", 5, "§9(1)–(2)", "9. Compounding of offence.", "10. Confiscation.", "Keeps both the authorized compounding mechanism and the bar after specified prior outcomes."),
    ("PS5", "Punjab Council of the Arts Act, 1975", "Act", "Cultural governance", "committee composition and nomination", "multiple clauses", 3, "It extends to the whole of the Punjab", 4, "§5(a)–(f)", "5. Executive Committee.", "6. Quorum.", "A complete list of roles and nomination conditions. Two frozen chunks are needed to cover it."),
    ("PL1", "Co-operative Societies Act, 1925", "Act", "Co-operative registration", "evidentiary effect and exception", "qualified", 5, "This Act shall extend to whole of the Punjab", 10, "§11", "11. Evidence of registration.", "12. Annual general meeting.", "The Punjab-adapted text gives the signed certificate’s effect and the cancellation exception."),
    ("PL3", "Punjab Local Government Act 2025", "Act", "Municipal infrastructure", "public records duty", "single clause", 8, "It is hereby enacted by Provincial Assembly of the Punjab", 63, "§159", "159. Local government to maintain", "PART 10", "A complete records duty covering infrastructure for services provided under the Act or other law."),
    ("PL7", "Punjab Tenancy Act, 1887", "Act", "Agricultural tenure", "joint ownership limitation and custom exception", "qualified", 7, "It extends to the whole of the Punjab", 11, "§10", "10. Right of occupancy not to be acquired by joint owner", "11. Continuance of existing", "Preserves the custom exception and the joint-ownership limitation; distinct from urban rent procedure in Batch 01."),
    ("SS2", "Sindh Building Control Ordinance, 1979", "Ordinance", "Building regulation", "completion reporting and deadline", "single clause", 4, "The following Ordinance by the governor of Sindh", 12, "§7-E(1)", "7-E. Completion of buildings, etc.", "(2) The Authority shall cause", "A complete reporting duty and deadline. OCR defects elsewhere in this compilation warrant checking the rendered original."),
    ("SS3", "Sindh Enquiries and Anti-Corruption Rules, 1993", "Rules", "Public integrity administration", "enumeration of committee tiers", "multiple clauses", 12, "the Government of Sindh are pleased to make the following rules", 13, "Rule 3(2)", "(2) There shall be the following Committees", "(3) (a) The Chairman", "All three named tiers and abbreviations are included; the Gazette rule-making notice establishes the instrument."),
    ("SS6", "Sindh Control of Narcotic Substances Act, 2024", "Act", "Administrative validity", "effect of a description error", "qualified", 1, "It shall extend to the whole of the Province of Sindh", 22, "§38", "38. No notice issued, or order passed", "39. Government may", "A complete procedural rule on when identification preserves the validity of an order or notice."),
    ("SS10", "Domestic Violence (Prevention and Protection) Rules 2016", "Rules", "Protective services", "shelter request, exception and confidentiality", "multiple clauses", 19, "the Government of Sindh is pleased to make the following", 34, "Rule 39(1)–(3)", "39. Shelter to the aggrieved person.", "40. Medical Facility", "Includes the request route, incident-report proviso and confidentiality clause. The adjacent medical-facility rule is outside the excerpt."),
    ("SS15", "Sindh Witness Protection Act, 2013", "Act", "Witness-protection review", "appeal forum and two time triggers", "multiple clauses", 4, "published as an Act of the Legislature of Sindh", 12, "§17(1)–(2)", "17. Appeal.", "18. Termination of protection", "Keeps the filing deadline and the separately qualified court decision period."),
    ("SL4", "Registration Act, 1908", "Act", "Document registration", "publication channels and languages", "multiple clauses", 7, "It extends to the whole of 1[Sindh] except", 37, "§79", "79. Publication of fees:", "80. Fees payable", "Uses the Sindh-adapted text and preserves Gazette publication and the two-language office display."),
]

REASONS = {
    "FS1": "Security coordination deprioritized for underrepresented civilian subjects.",
    "FS2": "Corporate-governance subject overlaps earlier public authority material.",
    "FL1": "Historical cantonments instrument with repeal/version concerns.",
    "FL2": "Omnibus amendments require cross-instrument and version resolution.",
    "FL3": "Historical electricity statute needs separate adaptation and version review.",
    "KS2": "Historical registration instrument lacks a verified KP territorial anchor in this screen.",
    "KS3": "West Pakistan land instrument requires separate KP adaptation review.",
    "KS4": "Historical penal topic deprioritized for new provincial subjects.",
    "KS5": "West Pakistan ordinance needs territorial adaptation review and overlaps drug regulation.",
    "KS7": "PDF body gives a different amendment identity from its filename; narrow amendment deferred.",
    "KS8": "Government appointments overlap earlier institutional-governance coverage.",
    "KL1": "Same West Pakistan adaptation and repeal instrument as PL2; uncertain province-specific scope.",
    "PS1": "Operative extent still says West Pakistan; Punjab classification needs adaptation review.",
    "PS2": "Omnibus finance amendments and time-limited relaxations require separate version review.",
    "PL2": "Same West Pakistan adaptation and repeal instrument as KL1; no uniquely Punjab classification.",
    "PL4": "Land revenue and record administration are close to Batch 01 land-record coverage.",
    "PL5": "General Stamp Act adaptation duplicates a competing base-instrument family at SL1.",
    "PL6": "General Transfer of Property Act requires province-specific version review.",
    "SS1": "Companion rules overlap the Batch 01 child-marriages instrument and the compilation has template filler.",
    "SS4": "West Pakistan rules have no verified Sindh-specific applicability in this screen.",
    "SS5": "Federal migrant-smuggling Act and rules inside a Sindh compilation.",
    "SS7": "Mixed base Partnership Act and provincial amendment require separate applicability review.",
    "SS8": "General juvenile-justice instrument; the Sindh library cover is insufficient.",
    "SS9": "Federal torture statute in a Sindh compilation.",
    "SS11": "Federal workplace-harassment base text in a Sindh compilation.",
    "SS12": "General family-law ordinance; provincial application unresolved.",
    "SS13": "General Clauses Act; provincial library compilation does not establish Sindh scope.",
    "SS14": "Federal Act overlaps the subject and instrument family visible in the corpus.",
    "SL1": "Stamp Act compilation has conflicting amendment metadata and overlaps the PL5 base instrument.",
    "SL2": "Federal evidence order and amendments in a Sindh compilation.",
    "SL3": "Federal narcotics compilation overlaps the selected provincial narcotics subject.",
}


def sample_queues(manifest: list[dict], excluded: set[str]) -> dict:
    """Return fixed seeded prefixes of eligible novel document candidates."""
    queue = {}
    for prefix, length in PREFIXES.items():
        jurisdiction = JURISDICTIONS[prefix[0]]
        eligible = [row for row in manifest if row["jurisdiction"] == jurisdiction
                    and row["document_id"] not in excluded and row["error"] is None
                    and (2 <= row["pages"] <= 40 if prefix[1] == "S" else row["pages"] > 40)]
        eligible.sort(key=lambda row: (sha256(f"{SEED}:{row['document_id']}".encode()).hexdigest(),
                                       row["document_id"]))
        queue.update({f"{prefix}{rank}": row for rank, row in enumerate(eligible[:length], 1)})
    return queue


def excerpt_and_chunks(raw: str, begin: str, end: str, page: int, pages: dict, chunks: list) -> tuple:
    """Locate the exact excerpt and map all its non-whitespace characters to chunks."""
    plain = normalized(raw)
    if plain.count(begin) != 1 or end not in plain.split(begin)[1]:
        raise ValueError(f"Non-unique or incomplete evidence boundary: {begin}")
    start = plain.index(begin)
    passage = plain[start:plain.index(end, start + len(begin))].strip()
    words = list(re.finditer(r"\S+", raw))
    first = plain[:start].count(" ")
    a, b = words[first].start(), words[first + len(passage.split()) - 1].end()
    if normalized(raw[a:b]) != passage:
        raise ValueError(f"Invalid excerpt offset: {begin}")
    evidence = []
    for chunk in chunks:
        if chunk["page_start"] <= page <= chunk["page_end"]:
            offset = sum(len(pages[n]["cleaned_text"]) + len(PAGE_SEPARATOR)
                         for n in range(chunk["run_page_start"], page))
            lo, hi = max(a, chunk["start_offset"] - offset), min(b, chunk["end_offset"] - offset)
            if lo < hi and raw[lo:hi].strip():
                evidence.append({"chunk_id": chunk["chunk_id"], "coverage": "full" if (lo, hi) == (a, b) else "partial",
                                 "pdf_page_cleaned_char_span": [lo, hi]})
    cursor = a
    for lo, hi in sorted(item["pdf_page_cleaned_char_span"] for item in evidence):
        if lo > cursor and raw[cursor:lo].strip():
            raise ValueError(f"Uncovered excerpt text: {begin}")
        cursor = max(cursor, hi)
    if cursor < b and raw[cursor:b].strip():
        raise ValueError(f"Uncovered excerpt tail: {begin}")
    return passage, [a, b], evidence


def discover(dataset: Path, corpus: Path) -> dict:
    """Validate reviewed provisions, legislative scope and frozen evidence."""
    for name, expected in HASHES.items():
        if digest(dataset / name) != expected:
            raise ValueError(f"Frozen corpus hash mismatch: {name}")
    previous = json.loads(BATCH01.read_text(encoding="utf-8"))["candidates"]
    prototype = list(records(PROTOTYPE))
    prior_ids = {row["document_id"] for row in previous + prototype}
    prior_hashes = ({row["sha256"] for row in prototype} | {row["pdf_sha256"] for row in previous})
    prior_titles = {title_words(row["instrument"]) for row in previous}
    prior_passages = {title_words(row["supporting_passage"]) for row in previous}
    queue = sample_queues(list(records(dataset / "corpus_manifest.jsonl")), prior_ids)
    chosen = {spec[0] for spec in SELECTIONS}
    if set(queue) != chosen | REASONS.keys() or chosen & REASONS.keys():
        raise ValueError("Every review-queue entry needs exactly one disposition")
    ids = {queue[key]["document_id"] for key in chosen}
    pages, chunks = defaultdict(dict), defaultdict(list)
    for page in records(dataset / "pages.jsonl"):
        if page["document_id"] in ids:
            pages[page["document_id"]][page["page_number"]] = page
    for chunk in records(dataset / "chunks.jsonl"):
        if chunk["document_id"] in ids:
            chunks[chunk["document_id"]].append(chunk)
    result = []
    for key, title, kind, subject, need, structure, scope_page, scope, n, label, begin, end, reason in SELECTIONS:
        row = queue[key]
        did = row["document_id"]
        path = corpus / row["source"]
        if row["sha256"] in prior_hashes or title_words(title) in prior_titles or digest(path) != row["sha256"]:
            raise ValueError(f"Prior or altered source: {title}")
        with pymupdf.open(path) as pdf:
            for page_number in sorted({scope_page, n}):
                page = pages[did][page_number]
                if page["status"] != "text" or clean_text(pdf[page_number-1].get_text("text")) != page["cleaned_text"]:
                    raise ValueError(f"Frozen text differs from original: {title}, page {page_number}")
        scope_text = normalized(pages[did][scope_page]["cleaned_text"])
        if title_words(title) not in title_words(scope_text) or scope not in scope_text:
            raise ValueError(f"Missing instrument or scope evidence: {title}")
        passage, span, evidence = excerpt_and_chunks(
            pages[did][n]["cleaned_text"], begin, end, n, pages[did], chunks[did],
        )
        fingerprint = title_words(passage)
        if fingerprint in prior_passages:
            raise ValueError(f"Duplicate evidence: {title}")
        prior_passages.add(fingerprint)
        full = any(item["coverage"] == "full" for item in evidence)
        result.append({
            "candidate_id": f"B02-{len(result)+1:02}", "queue_position": key,
            "jurisdiction": JURISDICTIONS[key[0]], "instrument": title, "instrument_type": kind,
            "source_pdf": row["source"], "pdf_sha256": row["sha256"], "document_id": did,
            "instrument_pdf_pages": row["pages"], "scope_pdf_page": scope_page, "scope_basis": scope,
            "subject": subject, "structure": structure, "information_need_type": need, "provision": label,
            "pdf_page": n, "supporting_passage": passage, "pdf_page_cleaned_char_span": span,
            "possible_evidence_chunks": evidence, "single_chunk_contains_full_excerpt": full,
            "selection_reason": reason, "independent_review": "pending; compare with rendered Drive PDF",
        })
    if len(ids) != 20 or Counter(r["jurisdiction"] for r in result) != {
        "Federal": 4, "Khyber Pakhtunkhwa": 4, "Punjab": 6, "Sindh": 6,
    }:
        raise ValueError("Unexpected shortlist composition")
    return {
        "batch": "02", "split": "held_out_test_candidate_sources", "seed": SEED,
        "frozen_sha256": HASHES, "reviewed_prefix_sizes": PREFIXES, "prior_document_ids_excluded": len(prior_ids),
        "exclusion_inputs_sha256": {str(BATCH01.as_posix()): digest(BATCH01), str(PROTOTYPE.as_posix()): digest(PROTOTYPE)},
        "candidates": result, "rejected": [
            {"queue_position": key, "source_pdf": row["source"], "document_id": row["document_id"], "reason": REASONS[key]}
            for key, row in queue.items() if key in REASONS
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dataset", "corpus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    result = discover(args.dataset, args.corpus)
    with args.output.open("x", encoding="utf-8") as output:
        output.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
