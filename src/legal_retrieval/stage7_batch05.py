"""Replay the reviewed Batch 05 selections against frozen Stage 5 evidence."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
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


SEED = 550713
PRIOR = [Path(f"evaluation/stage7-batch{n:02}-candidates.json") for n in range(1, 5)]
# Additional territorial leads identified by scanning the first 12 frozen pages
# for extent and enacting language. Prefixes resolve against the frozen manifest.
TERRITORIAL_LEADS = ("a7fed554", "127543a2", "30bd0ca8", "d30ed527", "3725be5d")

# Queue position, printed title, type, scope page and exact scope anchor,
# provision, physical pages, topic, information need, structure, dependencies,
# selection reason, uncertainty. The reviewed page boundaries are below.
SPECS = """
FS4|Powers-of-Attorney Act, 1882|Act|2|It extends to the whole of Pakistan|s. 2|2|Agency|Effect of execution in attorney's own name|qualified|The instrument itself establishes the authority actually granted.|Preserves the sealing condition, legal effect and temporal applicability.|The national extent is a printed adaptation.
FL1|Pakistan Telecommunication (Re-organization) Act, 1996|Act|5|It extends to the whole of Pakistan|s. 33B|27|Telecommunications|Permitted uses and administration of access fund|multiple clauses|Section 33A establishes the fund. Prescribed criteria govern release.|Includes eligible geographic areas, management expenses and the release obligation.|Verify the amendment insertion and current implementing criteria.
FL2|Trade Marks Ordinance, 2001|Ordinance|8|It extends to the whole of Pakistan|s. 82|56|Trade marks|Collective mark definition and special regime|qualified|The First Schedule governs the special regime referenced in subsection (2).|Preserves the distinction between member and non-member goods or services and the schedule qualification.|Section 1 specifies notification-based commencement for most provisions.
FL4|Pakistan Civil Aviation Act, 2023|Act|9|It extends to the whole of Pakistan|s. 91|58;59|Civil aviation administration|Committee responsibilities, membership and meeting frequency|cross-page multiple clauses|Section 2 defines the aviation actors. The referenced airport statute informs the compliance function.|Includes all functions, members, meeting minimum and invited expertise.|Check the apparent joined words in the frozen reading and the separately cited airport legislation.
KS4|Khyber Pakhtunkhwa Climate Action Board Act, 2025|Act|2|It shall extend to the whole of the Province of Khyber Pakhtunkhwa|s. 1(3)|2|Climate governance|Scope of programs, projects and activities|qualified|The defined expressions are explained in the excerpt.|Preserves the application clause and its explanation together.|Check the unusual quote punctuation against the rendered page.
KS8|Khyber Pakhtunkhwa Journalists Welfare Endowment Fund Act, 2014|Act|2|It shall apply to the deserving journalists of the Province of the Khyber Pakhtunkhwa|s. 8|6|Journalist welfare|Who may be compensated and where amounts are determined|qualified|Section 2(e) defines deserving journalist. Prescribed rules govern the amount and extent.|Uses the complete substituted provision and retains the reference to prescribed amounts.|Verify amendment and implementing rules separately.
KS9|Dir (Advisory Council) Regulation, 1960|Regulation|2|It extends to the territories of the State of Dir described in the Schedule|s. 3|2|Historical local governance|Appointment and chairmanship of chief adviser|single clause|Section 2 identifies the Council. The Schedule describes the historical territorial scope.|Retains the Governor's concurrence and the resulting chairmanship.|Former State of Dir only. Printed historical institutional arrangements require independent review.
KL10|Khyber Pakhtunkhwa Police Act, 2017|Act|9|It extends to the whole of the Province of the Khyber Pakhtunkhwa|s. 38|32|Police appointments|When and before whom an oath is made|single clause|The First Schedule supplies the oath or affirmation form.|Includes the appointment trigger, both authorized recipients and the prescribed form reference.|Check the printed version and First Schedule together.
PS4|Punjab Zakat and Ushr Act 2018|Act|3|It extends to whole of the Punjab|s. 9|10|Welfare fund administration|Disbursement channels and transfers across fund levels|multiple clauses|Sections 7 and 8 and prescribed rules supply fund and utilization context.|Preserves the different duties, payment channels and return of surplus funds.|Contains a substituted subsection. Check the enacted text above the footnotes.
PS5|Walled City of Lahore Act 2012|Act|5|It shall extend to whole of the Walled City of Lahore|s. 27|14|Heritage conservation|Discretionary grant or loan|single clause|Section 2 defines heritage property and Authority. Prescribed terms govern assistance.|Keeps the purpose restriction and both forms of assistance.|Applies to the printed Walled City scope. Verify conservation financing rules.
PS9|Punjab Court Fees (Abolition) Ordinance, 1983|Ordinance|3|the Governor of the Punjab is pleased to make and promulgate the following Ordinance|s. 2|3|Court fees|Exemption categories, threshold and procedural reach|multiple clauses|The excerpt names the Court Fees Act as the overridden instrument.|Includes both case categories and the explanation on courts and stages.|Confirm current thresholds and the deemed commencement separately.
PS10|Punjab Agricultural Research Board Act 1997|Act|3|It extends to the whole of the Province of the Punjab|s. 3|3|Agricultural science|Scope of research and declaration of additional subjects|qualified|Section 2 identifies the Board.|Preserves the entire explanation and the power to declare additional subjects.|Check any declarations extending the listed subjects independently.
PL3|University of Layyah Act 2022|Act|3|Be it enacted by Provincial Assembly of the Punjab|s. 48|25|University rulemaking|Internal rules, annulment, appeal and residual authority|multiple clauses|Definitions and the Act's hierarchy of statutes and regulations govern consistency.|Keeps both provisos, final appeal and the distinct residual power.|Check the apparent wording of subsection (2) in the render.
PL5|Punjab Labour Code 2026|Act|14|It shall extend to whole of the Punjab|s. 16|26|Forced labour prohibition|Direct engagement and assistance|multiple clauses|Section 15 defines forced or compulsory labour. Section 2 defines the Code's application.|Preserves both prohibitions without adjoining penalties.|Section 1 requires Gazette notification for commencement. Verify the edition and date independently.
SX1|Karachi Port Trust Act, 1886|Act|7|Port” means the port of Karachi as defined for the purpose of this Act|s. 3|8|Port geography|Boundary designation and private-rights qualification|multiple clauses|Section 2 defines port and high-water mark. The notification determines actual boundaries.|Includes approaches, eligible works and the qualified shore extension.|Port-specific scope. Confirm Gazette limits and the apparent layout glyph.
SX3|Karachi Essential Articles (Price Control and Anti-Hoarding) Act, 1953|Act|2|It extends to the 2[Karachi Division]|s. 9|5|Supply records|Trader record duties and registered storage restriction|multiple clauses|Sections 2 and 11 govern essential articles and government transactions.|Covers records and storage registration rather than price fixing.|Check split OCR words, historical extent and applicable orders.
ST1|Charitable Funds (Regulation of Collections) Act, 1953|Act|2|It extends to the 2[Karachi Division]|s. 5|4|Charitable fundraising|Written authorization, discretion and collector certificate|multiple clauses|Sections 2, 3 and 17 govern the fund, direct gifts and exemptions.|Preserves the authorization sequence, refusal grounds, registration condition and valid-certificate requirement.|Printed heading uses Collections and the short-title clause uses Collection. Verify edition and territorial applicability.
ST2|Vagrancy (Karachi Division) Act, 1950|Act|1|It extends to the 2[Karachi Division]|s. 5|4|Historical summary inquiry|Inquiry, adjournment and release or declaration|multiple clauses|Sections 2 and 4 supply definitions and the referral to the magistrate.|Retains the per-remand limit, mandatory release and follow-up inquiry.|Historical terminology and scope are reproduced for verification. Current legal force requires review.
ST4|Cotton Act, 1957|Act|2|It extends to the 1[Karachi Division], and with the exception of section 6, to the rest of Pakistan|s. 6|3|Temporary cotton requisition|Purposes, compensation and arbitration fallback|multiple clauses|Section 2 defines pressing factory. The provision incorporates arbitration and land acquisition rules.|Section 6 has a narrower territorial reach and preserves the compensation decision sequence.|Federal authority with printed Karachi-only reach for this section. Check successor enactments and application.
ST5|Public Order (Meetings) Ordinance, 1958|Ordinance|2|It extends to the 1[Karachi Division]|s. 2(a)-(c)|2|Public assemblies|Meeting, public meeting and public place definitions|multiple clauses|The three definitions are included in the excerpt.|Retains access by sections of the public, paid access and all listed public-place categories.|Historical Karachi scope and legal force require independent review.
""".strip()

BOUNDARIES = {
    "FS4": [("2. Execution under", "3. Payment")],
    "FL1": [("33B. Administration", "________________________________________________________________")],
    "FL2": [("82. Collective marks.", "1Omitted")],
    "FL4": [("91. National Air", ""), ("(c) regularly review", "CHAPTER-XI")],
    "KS4": [("(3) It shall apply", "(4) It shall come into force")],
    "KS8": [("3[8. Extent of financial", "1 Substituted")],
    "KS9": [("3. As soon as", "Chief Advisor and Chairman of Council.")],
    "KL10": [("38. Oath or affirmation", "39. Certificate")],
    "PS4": [("9. Disbursements", "10. Accounts.")],
    "PS5": [("27. Grant or loan", "CHAPTER VI")],
    "PS9": [("2. Abolition of Court", "1This Ordinance")],
    "PS10": [("3. Functions and powers", "4. Composition")],
    "PL3": [("48. Rules.", "CHAPTER VI")],
    "PL5": [("16. Prohibition on forced", "17. Abolition")],
    "SX1": [("3. Power to define", "II. – OF THE BOARD")],
    "SX3": [("9. Power to require", "10. Power to enter")],
    "ST1": [("5. Sanctioning", "")],
    "ST2": [("5. Declaration", "6. Detention")],
    "ST4": [("6. Requisition", "7. Power to secure")],
    "ST5": [("(a) “meeting”", "(d) “public servant”")],
}

# External text is necessary to answer the information need in these cases.
DEPENDENT = {"KS8", "PS5", "PL3", "PL5", "SX1", "SX3", "ST1", "ST2", "ST4"}

REASONS = {
    "FS2 FS10 PS7": "Repeal or repealed institutional takeover offered no better substantive candidate.",
    "FS5 KS6 KS10 KL5 KL7 KL9 PL6 PS6": "Historical or cross-territorial adaptation requires further review.",
    "FS1 FS3 FS6 FS7 FS8 FS9 FL3 FL8": "Deprioritized after comparing distinct legal needs within the federal quota.",
    "FL5 FL9 PL9": "Close to prior industrial relations or worker-regulation families.",
    "FL6": "Repealed historical trade remedy instrument.",
    "FL7": "Property-development regulation overlaps earlier housing evidence.",
    "FL10": "Long tax compilation requires a separately scoped edition review.",
    "KS1 KS2 KS3 KS5 KS7 KL1 KL2 KL4": "Deprioritized inquiries, service and finance instruments in favor of distinct provincial subjects.",
    "KL3 KL6 KL8 PL2 PL10 SX5 SX6 SS5 SS8": "Prior instrument family or close companion provision.",
    "PS1 PL1 PL7 ST3": "General or multi-province scope does not support this proposed regional classification.",
    "PS2 PS3 PS8 PL4 PL8": "Overlapping institutional or tax subject, or a less distinct information need.",
    "SS1 SS2 SS3 SS4 SS6 SS7 SS9 SS10 SS11 SS12": "The general or federal compilation provides insufficient localized scope for a new provision.",
    "SL1 SL2 SL3 SL4 SL5 SL6 SL7 SL8": "Federal compilation, including parallel editions or prior overlapping subjects.",
    "SX2 SX4 SX7": "Karachi institutional location alone did not establish a clean local territorial information need.",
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


def minimum_cover(spans: list[dict], chunks: list[dict], pages: dict) -> list[str]:
    """Return the smallest set covering every non-whitespace excerpt character."""
    expected = {
        (item["pdf_page"], offset)
        for item in spans
        for offset in range(*item["span"])
        if not pages[item["pdf_page"]]["cleaned_text"][offset].isspace()
    }
    parts = {
        chunk["chunk_id"]: {
            (item["pdf_page"], offset)
            for item in chunk["page_spans"]
            for offset in range(*item["span"])
        }
        for chunk in chunks
    }
    for size in range(1, len(parts) + 1):
        for candidate in combinations(sorted(parts), size):
            if expected <= set.union(*(parts[key] for key in candidate)):
                return list(candidate)
    raise ValueError("Frozen chunks do not collectively cover the verified excerpt")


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
        identity_page = 1 if key == "KS9" else scope_page
        with pymupdf.open(source) as pdf:
            for n in sorted(set(numbers) | {scope_page, identity_page}):
                page = pages[did][n]
                if page["status"] != "text" or clean_text(pdf[n - 1].get_text("text")) != page["cleaned_text"]:
                    raise ValueError(f"Frozen page differs from original: {key}, page {n}")
        identity = title
        if title_key not in title_words(pages[did][identity_page]["cleaned_text"]):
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
            "candidate_id": f"B05-{len(candidates) + 1:02}", "queue_position": key,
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
        "batch": "05", "split": "held_out_test_candidate_sources", "seed": SEED,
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
    """Replay the selection and write a new audit without overwriting a prior file."""
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dataset", "corpus", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    result = discover(args.dataset, args.corpus)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
