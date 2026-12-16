#!/usr/bin/env python3
"""Add Crossref reference metadata to the persistent screening JSONL dataset.

Crossref reference lists are publisher-deposited and incomplete. Exact matches
are therefore candidate citation signals, not proof that unmatched records do
not cite the book.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA = ROOT / "search-results/screening-dataset.jsonl"
DEFAULT_README = ROOT / "search-results/screening-dataset-README.md"
USER_AGENT = "digital-harm-literature-review/1.0 (mailto:alex@corealization.com)"


def fetch(doi: str) -> tuple[str, dict[str, Any] | None, str | None]:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="./:-")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                return doi, json.load(response)["message"], None
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return doi, None, "not_found"
            if exc.code == 429 or 500 <= exc.code < 600:
                delay = min(30, 2 ** attempt)
                time.sleep(delay)
                continue
            return doi, None, f"http_{exc.code}"
        except (urllib.error.URLError, TimeoutError) as exc:
            if attempt == 4:
                return doi, None, f"request_error: {exc}"
            time.sleep(min(30, 2 ** attempt))
    return doi, None, "retries_exhausted"


def citation_candidates(references: list[dict[str, Any]]) -> list[dict[str, Any]]:
    matches = []
    for ref in references:
        searchable = " ".join(str(value) for value in ref.values()).casefold()
        if "anxious generation" in searchable and "haidt" in searchable:
            matches.append(ref)
    return matches


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()

    records = [json.loads(line) for line in args.data.read_text(encoding="utf-8").split("\n") if line.strip()]
    reviews = [r for r in records if any("review" in str(label).casefold() for label in r.get("sources", {}).get("pubmed", {}).get("publication_types", []))]
    doi_records: dict[str, list[dict[str, Any]]] = {}
    for record in reviews:
        doi = record.get("identifiers", {}).get("doi")
        if doi:
            doi_records.setdefault(doi, []).append(record)
    retrieved = datetime.now(timezone.utc).isoformat()

    results: dict[str, tuple[dict[str, Any] | None, str | None]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(fetch, doi) for doi in doi_records]
        for future in concurrent.futures.as_completed(futures):
            doi, message, error = future.result()
            results[doi] = (message, error)

    for doi, matching_records in doi_records.items():
        message, error = results[doi]
        if message is None:
            data = {
                "doi": doi,
                "api_url": "https://api.crossref.org/works/" + doi,
                "retrieved_at_utc": retrieved,
                "match_status": error or "not_found",
                "anxious_generation_citation_status": "unknown",
            }
        else:
            refs = message.get("reference", []) or []
            matches = citation_candidates(refs)
            if matches:
                citation_status = "candidate_match"
            elif refs:
                citation_status = "no_match_in_deposited_references"
            else:
                citation_status = "no_reference_list_deposited"
            data = {
                "doi": message.get("DOI", doi),
                "api_url": "https://api.crossref.org/works/" + doi,
                "retrieved_at_utc": retrieved,
                "match_status": "matched",
                "is_referenced_by_count": message.get("is-referenced-by-count"),
                "references_count": message.get("references-count"),
                "reference_list_available": bool(refs),
                "reference_list": refs,
                "anxious_generation_reference_matches": matches,
                "anxious_generation_citation_status": citation_status,
                "matching_rule": "reference metadata contains both 'anxious generation' and 'haidt' (case-insensitive)",
            }
        for record in matching_records:
            record.setdefault("sources", {})["crossref"] = data

    args.data.write_text("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in records), encoding="utf-8")
    matched = sum(r.get("sources", {}).get("crossref", {}).get("match_status") == "matched" for r in reviews if r.get("identifiers", {}).get("doi"))
    with_refs = sum(bool(r.get("sources", {}).get("crossref", {}).get("reference_list_available")) for r in reviews)
    cite_matches = [r for r in reviews if r.get("sources", {}).get("crossref", {}).get("anxious_generation_citation_status") == "candidate_match"]
    errors = sum(r.get("sources", {}).get("crossref", {}).get("match_status") not in ("matched", "not_found") for r in reviews if r.get("identifiers", {}).get("doi"))
    print(f"Review-labeled PubMed records: {len(reviews)}")
    print(f"DOI-bearing review records: {len(doi_records)}")
    print(f"Crossref records retrieved: {matched}")
    print(f"Records with deposited references: {with_refs}")
    print(f"Candidate citations to The Anxious Generation: {len(cite_matches)}")
    print(f"Crossref lookup errors: {errors}")
    for record in cite_matches:
        print(json.dumps({"record_id": record["record_id"], "title": record.get("bibliographic", {}).get("title"), "doi": record["identifiers"].get("doi"), "matches": record["sources"]["crossref"].get("anxious_generation_reference_matches")}, ensure_ascii=False))

    if args.readme.exists():
        readme = args.readme.read_text(encoding="utf-8")
        marker = "## Citation of *The Anxious Generation*"
        insert = "## Crossref reference data\n\nFor DOI-bearing review-labeled records, `sources.crossref` stores the publisher-deposited reference list, Crossref citation count for the citing work, retrieval timestamp, and any candidate matches to the book. Candidate matching requires both the phrase `Anxious Generation` and `Haidt` in a deposited reference string. Crossref reference metadata is incomplete; `no_reference_list_deposited` and `no_match_in_deposited_references` are different states, and neither should be treated as a definitive negative.\n\n"
        if "## Crossref reference data" not in readme and marker in readme:
            readme = readme.replace(marker, insert + marker)
        args.readme.write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    main()
