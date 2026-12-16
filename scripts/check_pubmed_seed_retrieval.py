#!/usr/bin/env python3
"""Check which inbox records are retrieved by one PubMed query.

Each inbox page is resolved by an existing PubMed URL or by DOI. The script
then intersects the resulting PMID set with the compiled PubMed query.
This checks identifier membership without fetching or scanning the full result
set. Inbox items outside a query's scope are reported but are not automatically
treated as search failures.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml

from pubmed_search import PubMedClient, read_queries


def frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) != 3 or parts[0].strip():
        return {}, text
    data = yaml.safe_load(parts[1]) or {}
    return data if isinstance(data, dict) else {}, parts[2]


def page_doi(link: str) -> str | None:
    match = re.search(r"(?:doi\.org/|doi:)(10\.\d{4,9}/[^\s?#]+)", link, re.I)
    if not match:
        return None
    return unquote(match.group(1)).rstrip(".,;)").lower()


def direct_pmid(link: str, body: str) -> str | None:
    for value in (link, body):
        match = re.search(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)", value, re.I)
        if match:
            return match.group(1)
    return None


def esearch(client: PubMedClient, term: str, retmax: int = 100) -> dict[str, Any]:
    response = client.request(
        "esearch.fcgi",
        {"db": "pubmed", "term": term, "retmax": retmax, "retmode": "json"},
    )
    return json.loads(response)["esearchresult"]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Intersect inbox PMID/DOI records with a compiled PubMed query."
    )
    parser.add_argument("--queries", type=Path, required=True, help="Structured PubMed query YAML")
    parser.add_argument("--query-id", required=True, help="Query id from the YAML file")
    parser.add_argument("--inbox", type=Path, default=Path("docs/inbox"))
    parser.add_argument("--email", default=os.environ.get("NCBI_EMAIL"))
    parser.add_argument(
        "--resolved-from",
        type=Path,
        help="Reuse PMID resolutions from an earlier report instead of repeating DOI/title lookups",
    )
    parser.add_argument("--out", type=Path, required=True, help="JSON report output path")
    args = parser.parse_args()
    if not args.email:
        parser.error("provide --email or set NCBI_EMAIL")

    try:
        queries = {query["query_id"]: query for query in read_queries(args.queries)}
        if args.query_id not in queries:
            raise ValueError(f"No query with id {args.query_id!r}")
        query = queries[args.query_id]
        client = PubMedClient(args.email, os.environ.get("NCBI_API_KEY"))

        pages: list[dict[str, Any]] = []
        doi_to_pages: dict[str, list[dict[str, Any]]] = {}
        title_to_pages: dict[str, list[dict[str, Any]]] = {}
        for path in sorted(args.inbox.glob("*.md")):
            if path.name == "index.md":
                continue
            data, body = frontmatter(path)
            reference = data.get("reference", {})
            if not isinstance(reference, dict):
                continue
            title = str(reference.get("title", data.get("title", "")))
            link = str(reference.get("link", ""))
            doi = page_doi(link)
            pmid = direct_pmid(link, body)
            item = {
                "file": path.name,
                "title": title,
                "link": link,
                "doi": doi,
                "pmid": pmid,
                "resolution": "existing PubMed link" if pmid else "DOI lookup" if doi else "no PMID/DOI",
            }
            pages.append(item)
            if doi and not pmid:
                doi_to_pages.setdefault(doi, []).append(item)
            elif not pmid and title:
                item["resolution"] = "exact-title lookup"
                title_to_pages.setdefault(title.strip(), []).append(item)

        if args.resolved_from:
            previous = json.loads(args.resolved_from.read_text(encoding="utf-8"))
            previous_by_file = {item["file"]: item for item in previous.get("records", [])}
            for item in pages:
                prior = previous_by_file.get(item["file"])
                if prior:
                    for key in ("pmid", "resolution", "pmid_candidates", "doi_query_translation", "title_query_translation"):
                        if key in prior:
                            item[key] = prior[key]
        else:
            for doi, items in doi_to_pages.items():
                result = esearch(client, f'"{doi}"', retmax=100)
                pmids = result.get("idlist", [])
                exact_term = result.get("querytranslation", "")
                for item in items:
                    item["pmid_candidates"] = pmids
                    item["doi_query_translation"] = exact_term
                    if len(pmids) == 1:
                        item["pmid"] = pmids[0]
                        item["resolution"] = "DOI lookup"
                    elif len(pmids) > 1:
                        item["resolution"] = "multiple PMID candidates; review"
                    else:
                        item["resolution"] = "no PubMed record found by DOI"

            for title, items in title_to_pages.items():
                result = esearch(client, f'"{title}"[Title]', retmax=100)
                pmids = result.get("idlist", [])
                for item in items:
                    item["pmid_candidates"] = pmids
                    item["title_query_translation"] = result.get("querytranslation", "")
                    if len(pmids) == 1:
                        item["pmid"] = pmids[0]
                        item["resolution"] = "exact-title lookup"
                    elif len(pmids) > 1:
                        item["resolution"] = "multiple title candidates; review"
                    else:
                        item["resolution"] = "no PubMed record found by DOI/title"

        pmid_to_pages: dict[str, list[dict[str, Any]]] = {}
        for item in pages:
            if item.get("pmid"):
                pmid_to_pages.setdefault(str(item["pmid"]), []).append(item)

        all_pmids = sorted(pmid_to_pages, key=int)
        matched_pmids: set[str] = set()
        translated_query = ""
        if all_pmids:
            pmid_block = " OR ".join(f"{pmid}[pmid]" for pmid in all_pmids)
            result = esearch(client, f"({query['query']}) AND ({pmid_block})", retmax=10000)
            matched_pmids = set(result.get("idlist", []))
            translated_query = result.get("querytranslation", "")

        for item in pages:
            pmid = str(item["pmid"]) if item.get("pmid") else None
            item["retrieved_by_query"] = (pmid in matched_pmids) if pmid else None

        report = {
            "source": "PubMed",
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "query_id": query["query_id"],
            "query": query["query"],
            "reference_pages": len(pages),
            "pages_with_pubmed_ids": len(all_pmids),
            "unique_pmids_retrieved_by_query": len(matched_pmids),
            "intersection_query_translation": translated_query,
            "interpretation": (
                "A hit shows query membership for an inbox PMID. A miss is a candidate search gap only if the record is within this query's scope."
            ),
            "records": pages,
        }
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, KeyError, yaml.YAMLError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Checked {len(pages)} reference pages")
    print(f"Resolved {len(all_pmids)} unique PubMed PMIDs")
    print(f"Query returned {len(matched_pmids)} of those PMIDs")
    print(f"Saved report to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
