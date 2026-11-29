"""Replay the reviewed Batch 01 shortlist from the frozen Stage 5 corpus."""

import argparse
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re

import pymupdf

from .audit_stage5 import records
from .pdf_loader import clean_text
from .text_splitter import PAGE_SEPARATOR

SEED = 20261129
LIMITS = {"Federal": 16, "Punjab": 11, "Sindh": 21}
HASHES = {
    "corpus_manifest.jsonl": "7db60cb193a566874908a6830059045273b224a11bd079203d0fff8904905ab7",
    "pages.jsonl": "bae6754ed14f248b3085badd513f602a69c9da09caac171a7de661ad977fe39c",
    "chunks.jsonl": "1eb2b38efd2e25839ab969c199792c673c5fc6ef87bef90f8cd4a6d43d9cfc2c",
}

# Reviewed decisions in seeded order. Each row fixes the instrument title, scope
# anchor, physical PDF page and half-open excerpt boundaries.
SELECTIONS = [
    ("Federal", 3, "Associated Press of Pakistan Corporation Ordinance, 2002", "Ordinance", "Public media", "qualified", "location and approval", 3, "President of the Islamic Republic of Pakistan is pleased to make and promulgate", 4, "§4", "4. Headquarters of the Corporation.", "5. Functions of the Corporation.", "Headquarters and discretionary bureau siting with federal approval."),
    ("Federal", 7, "Pakistan Armed Forces Nursing Service Act, 1952", "Act", "Public-sector nursing", "qualified", "eligibility exception", 2, "wherever they may be", 3, "§6(1) and proviso", "6. Eligibility for appointment.", "(2) Every person so appointed", "The complete eligibility subrule includes the written-consent exception."),
    ("Federal", 8, "Companies (Appointment of Trustees) Act, 1972", "Act", "Corporate administration", "single clause", "resignation procedure", 2, "It extends to the whole of Pakistan.", 2, "§4(3)", "(3) The trustee may, by writing", "1For Statement", "A complete written resignation mechanism with an identified recipient."),
    ("Federal", 9, "Microfinance Institutions Ordinance, 2001", "Ordinance", "Financial regulation", "qualified", "restricted designation", 3, "It extends to the whole of Pakistan", 5, "§5(1)", "5. Name.", "(2) Any person or company", "Identifies the licensing condition and protected business designations."),
    ("Federal", 10, "Offences in Respect of Banks (Special Courts) Ordinance, 1984", "Ordinance", "Court allocation", "multiple clauses", "forum and designation power", 2, "It extends to the whole of Pakistan and also applies", 4, "§4(1)–(2)", "4. Scheduled offence to be tried by Special Court.", "(3) All cases", "Pairs the exclusive forum with the power to add scheduled offences."),
    ("Federal", 13, "Islamabad University of Health Sciences and Emerging Technologies, Islamabad Act, 2024", "Act", "Higher education", "qualified", "admission eligibility and equal treatment", 3, "It shall extend to the Islamabad Capital Territory.", 7, "§6", "6. University open to all classes, creeds, etc.", "7. Teaching and examinations", "Includes academic qualification and the protected grounds in one section."),
    ("Federal", 15, "National Book Foundation Act, 1972", "Act", "Publishing and literacy", "multiple clauses", "audit frequency and oversight", 2, "It extends to the whole of Pakistan.", 4, "§7", "7. Audit.", "8. Power to make rules.", "Identifies both the annual auditor and the board review obligation."),
    ("Federal", 16, "Inter-Boards Coordination Commission Act, 2023", "Act", "Credential recognition", "single clause", "defined term", 3, "wherever they may be operating in the territorial jurisdiction of Pakistan", 3, "§2(b)", "(b) “attestation”", "(c) “BISE”", "The definition identifies both the attesting body and qualifying issuers."),
    ("Punjab", 3, "Punjab Daanish Schools and Centers of Excellence Authority Act 2010", "Act", "School governance", "single clause", "remuneration rule", 3, "It extends to the whole of the Punjab.", 7, "§10", "10. Members to act pro bono.", "11. Financial management.", "A standalone governing-body service rule distinct from admissions."),
    ("Punjab", 4, "Punjab Land Records Authority Act 2017", "Act", "Land records", "qualified", "rebuttable presumption", 3, "Be it enacted by the Provincial Assembly of the Punjab", 7, "§16", "16. Presumption in favour of land records.", "17. Arazi Record Centres.", "Includes the presumption and both ways it ceases to apply."),
    ("Punjab", 5, "Punjab Graveyards (Preservation and Maintenance) Act, 1958", "Act", "Graveyard land administration", "qualified", "appeal deadline and forum", 3, "Miani Sahib Graveyard, Lahore", 5, "§11", "11. Appeal.", "12. Final notification", "Includes covered orders, forum, one-month deadline and finality."),
    ("Punjab", 8, "Punjab Safe Cities Authority Act 2016", "Act", "Public authority finance", "single clause", "budget responsibility and approval", 3, "Be it enacted by Provincial Assembly of the Punjab", 7, "§12", "12. Budget.", "13. Audit.", "Specifies who prepares and approves the annual budget and what it contains."),
    ("Punjab", 10, "Defence Housing Authority Rawalpindi Act 2013", "Act", "Housing governance", "single clause", "committee formation power", 2, "“Government” means Government of the Punjab", 6, "§14", "14. Committees.", "15. Authority Fund.", "Identifies who may form committees and assign functions."),
    ("Punjab", 11, "Punjab Historical Mosques and Shrines Fund Cess Ordinance, 1960", "Ordinance", "Heritage funding", "multiple clauses", "enumerated funding sources", 3, "It extends to the whole of the province", 4, "§5(2)", "(2) The Fund shall consist of", "(3) The Fund shall be under", "Lists all three funding sources and the deduction qualifier."),
    ("Sindh", 5, "Sindh Child Protection Authority Act, 2011", "Act", "Child protection governance", "multiple clauses", "vacancy procedure and continuity", 6, "“Government” means the Government of Sindh", 8, "§6(1)–(2)", "6. Casual Vacancy.", "7. Removal of a Member.", "Combines replacement mechanics with continuity of existing acts."),
    ("Sindh", 6, "Sind Rented Premises Ordinance, 1979", "Ordinance", "Residential tenancy", "multiple clauses", "payment procedure, deadline and proof", 3, "the Governor of Sind is pleased to make and promulgate", 6, "§10(1)–(4) and proviso", "10. Payment of rent.", "11. Discontinuance amenities", "Preserves default timing, receipt, alternate payment routes, proof and transitional proviso."),
    ("Sindh", 13, "Sindh Child Marriages Restraint Act, 2013", "Act", "Family law", "multiple clauses", "linked definitions and age threshold", 1, "published as an Act of the Legislature of Sindh", 1, "§2(a)–(b)", "(a) \"child” means", "(c) “Code”", "The two definitions work together without relying on a penalty provision."),
    ("Sindh", 18, "Sindh Prohibition of Preparation, Manufacturing, Storage, Sale and Use of Gutka and Manpuri Act, 2019", "Act", "Public health regulation", "single clause", "scope of prohibition", 5, "It shall extend to the whole of the Province of Sindh", 7, "§6", "6. Prohibition on owning, operating premises", "7. Prohibition of acquisition", "A self-contained premises prohibition. Neighboring provisions contain extraction defects and were not used."),
    ("Sindh", 19, "Sindh Consumer Protection Rules 2017", "Rules", "Consumer administration", "single clause", "public access duty", 23, "the Government of Sindh are pleases to make the following rules", 34, "Rule 25", "25. PUBLIC DISCLOSURE.", "(DR. SAEED AHMED", "Subordinate rule on access to final orders, with the provincial rule-making notice on a separate page."),
    ("Sindh", 21, "Sindh Right of Children to Free and Compulsory Education Act, 2013", "Act", "Compulsory education", "qualified", "duty and reasonable excuses", 3, "It extends to the whole Province of Sindh.", 7, "§8(1)–(2)", "8. Child to attend school in the neighborhood.", "9. Provision for free", "The attendance duty and both stated reasonable-excuse categories remain together."),
]

REJECTIONS = {
    "Federal": {
        1: "Historical cooperative text needs separate territorial/adaptation review.",
        2: "Repeal-only subject adds no substantive rule for this batch.",
        4: "West Pakistan regional instrument, not supported as Federal.",
        5: "West Pakistan regional instrument, not supported as Federal.",
        6: "Repeal and savings instrument deprioritized in favor of standalone substantive rules.",
        11: "Historical former-FATA extension needs territorial-transition review.",
        12: "Historical animal-disease statute deprioritized where territorial adaptation is unclear.",
        14: "Historical electoral text requires repeal/version review before use.",
    },
    "Punjab": {
        1: "Historical memorial cess overlaps the heritage funding selection.",
        2: "A second education-governance statute would displace a distinct subject.",
        6: "Historical finance provisions contain dates and amendments that would need further review.",
        7: "Near-duplicate WAPDA property acquisition instruments at ranks 7 and 9.",
        9: "Near-duplicate WAPDA property acquisition instruments at ranks 7 and 9.",
    },
    "Sindh": {
        1: "General Clauses Act is a general instrument; Sindh library cover does not establish Sindh scope.",
        2: "Base Partnership Act plus Sindh amendment needs provision-specific scope disambiguation.",
        3: "Juvenile Justice System Act library cover does not establish Sindh legislative scope.",
        4: "Paired Act and rules deprioritized to avoid overlapping family-protection subjects.",
        7: "Amended Act and rules packet, deprioritized for a clearer subordinate-law example.",
        8: "Federal anti-rape compilation in a Sindh folder.",
        9: "General Illegal Dispossession Act; Sindh cover does not establish provincial scope.",
        10: "West Pakistan rules require separate territorial adaptation review.",
        11: "Federal torture statute in a Sindh compilation.",
        12: "Federal mutual legal assistance statute in a Sindh compilation.",
        14: "Companion rules overlap the selected child marriages Act and contain template filler.",
        15: "Extent line combines four jurisdiction names, so scope is ambiguous in this extraction.",
        16: "Another public-health enforcement instrument would overlap the selected provincial example.",
        17: "Overlapping prosecution-service compilations, including the related copy at rank 24.",
        20: "Witness-protection subject deprioritized in favor of a wider mix of civil and administrative needs.",
    },
}


def digest(path: Path) -> str:
    """Return a file SHA-256 without loading it into memory."""
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def normalized(text: str) -> str:
    """Collapse whitespace without changing wording or punctuation."""
    return " ".join(text.split())


def title_words(text: str) -> str:
    """Normalize only case and separators for matching printed instrument titles."""
    return " ".join(re.findall(r"[a-z0-9]+", text.casefold().replace("&", " and ")))


def discover(dataset: Path, corpus: Path) -> dict:
    """Recreate the seeded review queue and verify recorded manual decisions."""
    for name, expected in HASHES.items():
        if digest(dataset / name) != expected:
            raise ValueError(f"Frozen input hash mismatch: {name}")
    manifest = list(records(dataset / "corpus_manifest.jsonl"))
    pool = {}
    for jurisdiction, limit in LIMITS.items():
        rows = [r for r in manifest if r["jurisdiction"] == jurisdiction and r["status"] in
                {"text", "text_with_gaps", "mixed_text_scanned"} and 2 <= r["pages"] <= 40]
        pool[jurisdiction] = sorted(rows, key=lambda r: (
            sha256(f"{SEED}:{r['document_id']}".encode()).hexdigest(), r["document_id"],
        ))[:limit]
    ids = {pool[j][i-1]["document_id"] for j, i, *_ in SELECTIONS}
    pages = defaultdict(dict)
    chunks = defaultdict(list)
    for row in records(dataset / "pages.jsonl"):
        if row["document_id"] in ids:
            pages[row["document_id"]][row["page_number"]] = row
    for row in records(dataset / "chunks.jsonl"):
        if row["document_id"] in ids:
            chunks[row["document_id"]].append(row)

    candidates = []
    for j, rank, title, kind, subject, structure, need, scope_page, scope, page, provision, begin, end, reason in SELECTIONS:
        row = pool[j][rank-1]
        did = row["document_id"]
        pdf_path = corpus / row["source"]
        if digest(pdf_path) != row["sha256"]:
            raise ValueError(f"Original PDF checksum mismatch: {title}")
        title_page = {("Punjab", 3): 3, ("Sindh", 19): 23, ("Sindh", 21): 3}.get((j, rank), 1)
        with pymupdf.open(pdf_path) as pdf:
            for n in sorted({title_page, scope_page, page}):
                frozen = pages[did][n]
                if frozen["status"] != "text" or clean_text(pdf[n-1].get_text("text")) != frozen["cleaned_text"]:
                    raise ValueError(f"PDF page does not match frozen extraction: {title}, page {n}")
        if title_words(title) not in title_words(pages[did][title_page]["cleaned_text"]):
            raise ValueError(f"Instrument title not found in PDF text: {title}")
        scope_text = normalized(pages[did][scope_page]["cleaned_text"])
        if scope not in scope_text:
            raise ValueError(f"Missing territorial or legislative anchor: {title}")
        page_text = normalized(pages[did][page]["cleaned_text"])
        if page_text.count(begin) != 1 or end not in page_text.split(begin)[1]:
            raise ValueError(f"Passage boundary mismatch: {title}, {provision}")
        start = page_text.index(begin)
        passage = page_text[start:page_text.index(end, start + len(begin))].strip()
        # Translate the normalized excerpt boundaries to the original page offsets.
        raw = pages[did][page]["cleaned_text"]
        words = list(re.finditer(r"\S+", raw))
        first = page_text[:start].count(" ")
        last = first + len(passage.split()) - 1
        raw_start, raw_end = words[first].start(), words[last].end()
        if normalized(raw[raw_start:raw_end]) != passage:
            raise ValueError(f"Excerpt offsets mismatch: {title}, {provision}")
        evidence = []
        for chunk in chunks[did]:
            if not chunk["page_start"] <= page <= chunk["page_end"]:
                continue
            offset = sum(len(pages[did][n]["cleaned_text"]) + len(PAGE_SEPARATOR)
                         for n in range(chunk["run_page_start"], page))
            a = max(chunk["start_offset"], offset + raw_start)
            b = min(chunk["end_offset"], offset + raw_end)
            if a < b and raw[a-offset:b-offset].strip():
                evidence.append({"chunk_id": chunk["chunk_id"], "coverage": "full"
                                 if a == offset + raw_start and b == offset + raw_end else "partial",
                                 "excerpt_span": [a-offset-raw_start, b-offset-raw_start]})
        if not evidence:
            raise ValueError(f"No candidate chunks overlap {title}, {provision}")
        cursor = 0
        for a, b in sorted(item["excerpt_span"] for item in evidence):
            if a > cursor and raw[raw_start+cursor:raw_start+a].strip():
                raise ValueError(f"Uncovered passage segment: {title}")
            cursor = max(cursor, b)
        if raw[raw_start+cursor:raw_end].strip():
            raise ValueError(f"Uncovered passage tail: {title}")
        candidates.append({
            "candidate_id": f"B01-{len(candidates)+1:02}", "jurisdiction": j, "sample_rank": rank,
            "instrument": title, "instrument_type": kind, "subject": subject, "structure": structure,
            "information_need_type": need, "source_pdf": row["source"], "pdf_sha256": row["sha256"],
            "document_id": did, "scope_pdf_page": scope_page, "scope_basis": scope,
            "provision": provision, "pdf_page": page, "supporting_passage": passage,
            "possible_evidence_chunks": evidence, "selection_reason": reason,
            "uncertainty": "Original Drive copy, editorial markers and in-force status await independent review."
                + (" No single frozen chunk contains the entire excerpt." if not any(
                    item["coverage"] == "full" for item in evidence) else ""),
        })
    rejected = [{
        "jurisdiction_pool": j, "sample_rank": rank, "source_pdf": row["source"],
        "document_id": row["document_id"], "reason": REJECTIONS[j][rank],
    } for j, rows in pool.items() for rank, row in enumerate(rows, 1) if row["document_id"] not in ids]
    if Counter(c["jurisdiction"] for c in candidates) != {"Federal": 8, "Punjab": 6, "Sindh": 6}:
        raise ValueError("Unexpected shortlist composition")
    return {"batch": "01", "seed": SEED, "input_sha256": HASHES, "reviewed_prefix_sizes": LIMITS,
            "candidates": candidates, "rejected": rejected}


def main() -> None:
    """Write a new shortlist without overwriting an earlier artifact."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dataset", "corpus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    result = discover(args.dataset, args.corpus)
    with args.output.open("x", encoding="utf-8") as output:
        output.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
