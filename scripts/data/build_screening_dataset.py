#!/usr/bin/env python3
"""Build the persistent, source-enriched screening dataset from PubMed results.

The JSONL output is one record per PubMed result. Provider data lives under
`sources.<provider>`; reviewer decisions and annotations live under `screening`.
Existing screening annotations are retained when this script is rerun.
"""
from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "search-results/pubmed/run-2026-12-15-verified/pubmed-deduplicated.json"
DEFAULT_OUTPUT = ROOT / "search-results/screening-dataset.jsonl"
DEFAULT_DECISIONS = ROOT / "search-results/manual-screening-decisions.csv"
DEFAULT_README = ROOT / "search-results/screening-dataset-README.md"
OPENALEX_FIELDS = (
    "id,doi,ids,display_name,publication_year,type,cited_by_count,"
    "referenced_works,updated_date"
)
USER_AGENT = "digital-harm-literature-review/1.0 (mailto:alex@corealization.com)"


def doi_key(value: str | None) -> str | None:
    if not value:
        return None
    value = value.strip().lower()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if value.startswith(prefix):
            value = value[len(prefix):]
    return value.rstrip("/") or None


def pmid_key(value: str | None) -> str | None:
    if not value:
        return None
    return value.rstrip("/").split("/")[-1]


def read_jsonl(path: Path) -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    record = json.loads(line)
                    records[record["record_id"]] = record
    return records


def read_decisions(path: Path) -> dict[str, dict[str, str]]:
    decisions: dict[str, dict[str, str]] = {}
    if not path.exists():
        return decisions
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            decision = {k: v for k, v in row.items() if v}
            for key in (pmid_key(row.get("pmid")), doi_key(row.get("doi"))):
                if key:
                    decisions[key] = decision
    return decisions


def fetch_openalex_batches(rows: list[dict[str, Any]], batch_size: int = 100) -> dict[str, dict[str, Any]]:
    """Fetch OpenAlex work records by PubMed IDs in OR batches."""
    by_pmid: dict[str, dict[str, Any]] = {}
    ids = [pmid_key(row.get("pmid")) for row in rows if row.get("pmid")]
    ids = list(dict.fromkeys(value for value in ids if value))
    for start in range(0, len(ids), batch_size):
        batch = ids[start:start + batch_size]
        values = "|".join("https://pubmed.ncbi.nlm.nih.gov/" + value for value in batch)
        filters = "ids.pmid:" + values
        params = urllib.parse.urlencode({"filter": filters, "select": OPENALEX_FIELDS, "per-page": "100"})
        url = "https://api.openalex.org/works?" + params
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=60) as response:
                    payload = json.load(response)
                break
            except (urllib.error.URLError, TimeoutError) as exc:
                if attempt == 3:
                    raise RuntimeError(f"OpenAlex batch beginning at PMID {batch[0]} failed: {exc}") from exc
                time.sleep(2 ** attempt)
        for work in payload.get("results", []):
            pmid = pmid_key(work.get("ids", {}).get("pmid"))
            if pmid:
                by_pmid[pmid] = work
        time.sleep(0.15)
    return by_pmid


def fetch_by_doi(doi: str) -> dict[str, Any] | None:
    """One-record DOI fallback for PubMed records OpenAlex did not match by PMID."""
    if not doi:
        return None
    encoded = urllib.parse.quote(doi_key(doi) or "", safe="./:-")
    url = f"https://api.openalex.org/works/doi:{encoded}?select={urllib.parse.quote(OPENALEX_FIELDS, safe=',')}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise


def screening_record(pubmed: dict[str, Any], prior: dict[str, Any] | None,
                     decisions: dict[str, dict[str, str]]) -> dict[str, Any]:
    prior = prior or {}
    pmid = pmid_key(pubmed.get("pmid"))
    doi = doi_key(pubmed.get("doi"))
    record_id = f"pmid:{pmid}" if pmid else f"doi:{doi}"
    sources = dict(prior.get("sources", {}))
    sources["pubmed"] = dict(pubmed)
    screening = dict(prior.get("screening", {}))
    decision = decisions.get(pmid or "") or decisions.get(doi or "")
    if decision:
        screening.setdefault("manual_decision", decision.get("decision"))
        screening.setdefault("manual_reason", decision.get("reason"))
        screening.setdefault("decision_basis", decision.get("decision_basis"))
    screening.setdefault("tags", [])
    return {
        "schema_version": 1,
        "record_id": record_id,
        "identifiers": {"pmid": pmid, "doi": doi},
        "bibliographic": {
            "title": pubmed.get("title"),
            "authors": pubmed.get("authors", []),
            "year": pubmed.get("year"),
            "journal": pubmed.get("journal"),
            "publication_types": pubmed.get("publication_types", []),
            "abstract": pubmed.get("abstract"),
        },
        "screening": screening,
        "sources": sources,
    }


def write_readme(path: Path, total: int, review_count: int, matched: int) -> None:
    text = f"""# Screening dataset

Canonical working dataset: `screening-dataset.jsonl` (one JSON object per line).

Built from the verified PubMed export on 2026-12-15. It contains {total:,} PubMed records. OpenAlex enrichments were fetched for PubMed records with at least one publication-type label containing the word `review`: {matched:,} of {review_count:,} matched in this run. Other records are retained and can be enriched in later passes.

## Record structure

- `identifiers`: normalized PMID and DOI.
- `bibliographic`: convenient common fields for screening; the full unmodified PubMed record remains under `sources.pubmed`.
- `screening`: reviewer decisions, reasons, and tags. The build script preserves existing values here when refreshed and imports recorded manual decisions when fields are still blank.
- `sources.openalex`: OpenAlex work ID, citation count, API retrieval timestamp, work type, update date, and the list of OpenAlex IDs in its matched reference list (`referenced_works`). New providers should be added as sibling entries under `sources` so their provenance remains explicit.

## Refreshing

Run `python3 scripts/data/build_screening_dataset.py`. This refreshes OpenAlex data for PubMed-labeled reviews and rewrites the JSONL dataset while preserving screening annotations already stored in it. Do not edit `sources.*` by hand; add human judgments under `screening`.

## Citation of *The Anxious Generation*

The publisher ISBN (9780593655030) did not resolve to an OpenAlex work in the lookup performed for this build, and an exact-title search returned book reviews and other related works rather than a canonical 2024 book record. Therefore `cites_anxious_generation` is left `null` where it cannot be established. A missing OpenAlex citation match must not be interpreted as evidence that a paper does not cite the book. The stored `referenced_works` IDs can be checked against a later, verified book record or another source's reference strings.
"""
    path.write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--decisions", type=Path, default=DEFAULT_DECISIONS)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    args = parser.parse_args()

    pubmed_rows = json.loads(args.input.read_text(encoding="utf-8"))
    prior_records = read_jsonl(args.output)
    decisions = read_decisions(args.decisions)
    review_rows = [row for row in pubmed_rows if any("review" in value.lower() for value in row.get("publication_types", []))]
    openalex_by_pmid = fetch_openalex_batches(review_rows)

    # DOI fallback catches records whose PMID crosswalk is absent or malformed.
    for row in review_rows:
        pmid = pmid_key(row.get("pmid"))
        if pmid and pmid not in openalex_by_pmid and row.get("doi"):
            work = fetch_by_doi(row["doi"])
            if work:
                openalex_by_pmid[pmid] = work
            time.sleep(0.15)

    retrieved_at_utc = datetime.now(timezone.utc).isoformat()
    output_records: list[dict[str, Any]] = []
    for pubmed in pubmed_rows:
        record = screening_record(pubmed, prior_records.get(f"pmid:{pmid_key(pubmed.get('pmid'))}"), decisions)
        pmid = pmid_key(pubmed.get("pmid"))
        work = openalex_by_pmid.get(pmid or "")
        if work:
            record["sources"]["openalex"] = {
                "id": work.get("id"),
                "api_url": work.get("id"),
                "doi": work.get("doi"),
                "display_name": work.get("display_name"),
                "publication_year": work.get("publication_year"),
                "type": work.get("type"),
                "cited_by_count": work.get("cited_by_count"),
                "referenced_works": work.get("referenced_works", []),
                "updated_date": work.get("updated_date"),
                "retrieved_at_utc": retrieved_at_utc,
                "lookup_method": "PubMed ID" if work.get("ids", {}).get("pmid") else "DOI fallback",
                "cites_anxious_generation": None,
                "anxious_generation_match_status": "unresolved_book_record",
            }
        elif any("review" in value.lower() for value in pubmed.get("publication_types", [])):
            record["sources"]["openalex"] = {
                "lookup_method": "PubMed ID, then DOI fallback",
                "match_status": "not_found",
                "cites_anxious_generation": None,
                "anxious_generation_match_status": "unresolved_book_record",
            }
        output_records.append(record)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as stream:
        for record in output_records:
            stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    matched = sum("id" in record.get("sources", {}).get("openalex", {}) for record in output_records)
    args.readme.parent.mkdir(parents=True, exist_ok=True)
    write_readme(args.readme, len(pubmed_rows), len(review_rows), matched)
    print(f"Wrote {len(output_records):,} records to {args.output}")
    print(f"OpenAlex matched {matched:,}/{len(review_rows):,} PubMed-labeled reviews")
    print(f"Unmatched reviews: {len(review_rows) - matched:,}")
    print("Book-citation flag: unresolved; no canonical 2024 book record was found by ISBN/title lookup")


if __name__ == "__main__":
    main()
