#!/usr/bin/env python3
"""Run a batch of PubMed searches and de-duplicate results within PubMed.

Uses only Python's standard library and NCBI E-utilities. API responses are
saved alongside normalized JSON and RIS exports for a reproducible search log.
"""

from __future__ import annotations

import argparse
import csv
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL_NAME = "digital_harm_litsearch"
USER_AGENT = "digital-harm-literature-search/0.1 (PubMed E-utilities)"
MIN_REQUEST_INTERVAL = 0.36  # <= 3 requests/second without an API key


class PubMedClient:
    def __init__(self, email: str, api_key: str | None = None) -> None:
        self.email = email
        self.api_key = api_key
        self.last_request = 0.0

    def request(self, endpoint: str, params: dict[str, Any]) -> bytes:
        request_params = {
            **params,
            "tool": TOOL_NAME,
            "email": self.email,
        }
        if self.api_key:
            request_params["api_key"] = self.api_key
        url = BASE_URL + endpoint + "?" + urllib.parse.urlencode(request_params)
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

        for attempt in range(4):
            wait_for = MIN_REQUEST_INTERVAL - (time.monotonic() - self.last_request)
            if wait_for > 0:
                time.sleep(wait_for)
            try:
                with urllib.request.urlopen(request, timeout=90) as response:
                    body = response.read()
                    self.last_request = time.monotonic()
                    return body
            except urllib.error.HTTPError as error:
                self.last_request = time.monotonic()
                if error.code not in (429, 500, 502, 503, 504) or attempt == 3:
                    raise
                time.sleep(2**attempt)
            except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError):
                self.last_request = time.monotonic()
                if attempt == 3:
                    raise
                time.sleep(2**attempt)
        raise RuntimeError("PubMed request failed after retries")


def compile_term(term: dict[str, Any], query_id: str, concept_name: str) -> str:
    value = term.get("term")
    field = str(term.get("field", "")).lower()
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{query_id}/{concept_name}: every term needs a non-empty term")
    value = value.strip()
    if any(char in value for char in '"[]\n\r'):
        raise ValueError(
            f"{query_id}/{concept_name}: write the search term without quotes or field tags"
        )
    if field not in {"mesh", "tiab"}:
        raise ValueError(f"{query_id}/{concept_name}: field must be 'mesh' or 'tiab'")
    if field == "tiab" and " " in value and term.get("phrase") is not True:
        raise ValueError(
            f"{query_id}/{concept_name}: multi-word terms must set phrase: true"
        )
    escaped = f'"{value}"' if field == "mesh" or term.get("phrase") is True else value
    field_tag = "mh" if field == "mesh" else "tiab"
    return f"{escaped}[{field_tag}]"


def read_queries(path: Path) -> list[dict[str, Any]]:
    try:
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML in {path}: {error}") from error
    if not isinstance(config, dict) or not isinstance(config.get("queries"), list):
        raise ValueError("Query YAML must contain a top-level 'queries' list")

    queries: list[dict[str, Any]] = []
    used_ids: set[str] = set()
    for index, item in enumerate(config["queries"], start=1):
        if not isinstance(item, dict):
            raise ValueError(f"queries[{index}] must be a mapping")
        query_id = item.get("id")
        if not isinstance(query_id, str) or not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9._-]*", query_id
        ):
            raise ValueError(f"queries[{index}] needs a simple string 'id'")
        if query_id in used_ids:
            raise ValueError(f"Duplicate query id: {query_id}")
        used_ids.add(query_id)
        combine = str(item.get("combine", "AND")).upper()
        if combine not in {"AND", "OR"}:
            raise ValueError(f"{query_id}: combine must be AND or OR")
        concepts = item.get("concepts")
        if not isinstance(concepts, list) or not concepts:
            raise ValueError(f"{query_id}: add at least one concept block")

        blocks = []
        for concept in concepts:
            if not isinstance(concept, dict) or not isinstance(concept.get("name"), str):
                raise ValueError(f"{query_id}: each concept needs a name")
            concept_name = concept["name"]
            operator = str(concept.get("combine", "OR")).upper()
            if operator not in {"AND", "OR"}:
                raise ValueError(f"{query_id}/{concept_name}: combine must be AND or OR")
            terms = concept.get("terms")
            if not isinstance(terms, list) or not terms:
                raise ValueError(f"{query_id}/{concept_name}: add at least one term")
            compiled_terms = [compile_term(term, query_id, concept_name) for term in terms]
            joined_terms = f" {operator} ".join(compiled_terms)
            blocks.append(f"({joined_terms})")

        query = f" {combine} ".join(blocks)
        exclusions = item.get("exclude", [])
        if exclusions:
            compiled_exclusions = [
                compile_term(term, query_id, "exclude") for term in exclusions
            ]
            query = f"({query}) NOT ({' OR '.join(compiled_exclusions)})"
        date_from = item.get("date_from")
        if date_from is not None:
            date_from = str(date_from)
            if not re.fullmatch(r"\d{4}", date_from):
                raise ValueError(f"{query_id}: date_from must be a four-digit year")
            query = f"({query}) AND ({date_from}:3000[dp])"
        queries.append(
            {
                "query_id": query_id,
                "description": str(item.get("description", "")),
                "combine": combine,
                "concepts": concepts,
                "query": query,
            }
        )
    if not queries:
        raise ValueError("Query YAML contains no searches")
    return queries


def element_text(element: ET.Element | None) -> str:
    if element is None:
        return ""
    return "".join(element.itertext()).strip()


def parse_record(article: ET.Element) -> dict[str, Any]:
    pmid = element_text(article.find(".//MedlineCitation/PMID")) or element_text(
        article.find(".//BookDocument/PMID")
    )
    citation = article.find(".//MedlineCitation/Article")
    if citation is None:
        book = article.find(".//BookDocument")
        if book is None:
            return {"pmid": pmid}
        book_meta = book.find("Book")
        title = element_text(book_meta.find("BookTitle")) if book_meta is not None else ""
        authors: list[str] = []
        if book_meta is not None:
            for author in book_meta.findall(".//AuthorList/Author"):
                last = element_text(author.find("LastName"))
                fore = element_text(author.find("ForeName")) or element_text(author.find("Initials"))
                if last or fore:
                    authors.append(", ".join(part for part in (last, fore) if part))
        pub_date = book_meta.find("PubDate") if book_meta is not None else None
        date_parts = [element_text(child) for child in list(pub_date)] if pub_date is not None else []
        pub_date_text = " ".join(part for part in date_parts if part)
        year_match = re.search(r"\b(?:18|19|20|21)\d{2}\b", pub_date_text)
        abstract_parts = [
            element_text(part)
            for part in book.findall("Abstract/AbstractText")
            if element_text(part)
        ]
        publisher = element_text(book_meta.find("Publisher/PublisherName")) if book_meta is not None else ""
        publication_types = [element_text(node) for node in book.findall("PublicationType") if element_text(node)]
        return {
            "pmid": pmid,
            "doi": "",
            "title": title,
            "authors": authors,
            "journal": publisher,
            "year": year_match.group(0) if year_match else "",
            "publication_date": pub_date_text,
            "volume": "",
            "issue": "",
            "pages": "",
            "abstract": "\n".join(abstract_parts),
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
            "record_type": "book",
            "publication_types": publication_types,
        }

    title = element_text(citation.find("ArticleTitle"))
    authors: list[str] = []
    for author in citation.findall("AuthorList/Author"):
        collective = element_text(author.find("CollectiveName"))
        if collective:
            authors.append(collective)
            continue
        last = element_text(author.find("LastName"))
        fore = element_text(author.find("ForeName")) or element_text(author.find("Initials"))
        if last or fore:
            authors.append(", ".join(part for part in (last, fore) if part))

    abstract_parts = []
    for part in citation.findall("Abstract/AbstractText"):
        label = part.attrib.get("Label", "").strip()
        text = element_text(part)
        if text:
            abstract_parts.append(f"{label}: {text}" if label else text)

    journal = citation.find("Journal")
    journal_title = element_text(journal.find("Title")) if journal is not None else ""
    issue = journal.find("JournalIssue") if journal is not None else None
    pub_date = issue.find("PubDate") if issue is not None else None
    date_parts = []
    if pub_date is not None:
        date_parts = [element_text(child) for child in list(pub_date) if element_text(child)]
    pub_date_text = " ".join(date_parts)
    year_match = re.search(r"\b(?:18|19|20|21)\d{2}\b", pub_date_text)

    doi = ""
    for article_id in article.findall(".//PubmedData/ArticleIdList/ArticleId"):
        if article_id.attrib.get("IdType", "").lower() == "doi":
            doi = element_text(article_id)
            break
    if not doi:
        for identifier in article.findall(".//ELocationID"):
            if identifier.attrib.get("EIdType", "").lower() == "doi":
                doi = element_text(identifier)
                break

    volume = element_text(issue.find("Volume")) if issue is not None else ""
    number = element_text(issue.find("Issue")) if issue is not None else ""
    pages = element_text(citation.find("Pagination/MedlinePgn"))
    return {
        "pmid": pmid,
        "doi": doi,
        "title": title,
        "authors": authors,
        "journal": journal_title,
        "year": year_match.group(0) if year_match else "",
        "publication_date": pub_date_text,
        "volume": volume,
        "issue": number,
        "pages": pages,
        "abstract": "\n".join(abstract_parts),
        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
        "record_type": "journal_article",
        "publication_types": [
            element_text(node)
            for node in citation.findall("PublicationTypeList/PublicationType")
            if element_text(node)
        ],
    }


def fetch_records(xml_bytes: bytes) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_bytes)
    records = []
    for article in root.findall("PubmedArticle") + root.findall("PubmedBookArticle"):
        record = parse_record(article)
        if record.get("pmid"):
            records.append(record)
    return records


def esearch_history(client: PubMedClient, term: str, raw_path: Path) -> dict[str, Any]:
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    response = client.request(
        "esearch.fcgi",
        {"db": "pubmed", "term": term, "usehistory": "y", "retmax": 0, "retmode": "json"},
    )
    raw_path.write_bytes(response)
    return json.loads(response)["esearchresult"]


def fetch_history_records(
    client: PubMedClient,
    result: dict[str, Any],
    raw_dir: Path,
    batch_size: int,
    file_prefix: str = "efetch-",
) -> list[dict[str, Any]]:
    count = int(result["count"])
    webenv = result.get("webenv")
    query_key = result.get("querykey")
    if count and (not webenv or not query_key):
        raise RuntimeError("PubMed did not return history identifiers for a partition")
    records: list[dict[str, Any]] = []
    for start in range(0, count, batch_size):
        size = min(batch_size, count - start)
        xml_bytes = client.request(
            "efetch.fcgi",
            {
                "db": "pubmed",
                "query_key": query_key,
                "WebEnv": webenv,
                "retstart": start,
                "retmax": size,
                "retmode": "xml",
            },
        )
        (raw_dir / f"{file_prefix}{start:07d}.xml").write_bytes(xml_bytes)
        records.extend(fetch_records(xml_bytes))
    return records


def search_one(
    client: PubMedClient,
    query: dict[str, str],
    output_dir: Path,
    batch_size: int,
    limit: int | None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    query_id = query["query_id"]
    raw_dir = output_dir / "raw" / query_id
    raw_dir.mkdir(parents=True, exist_ok=True)

    result = esearch_history(client, query["query"], raw_dir / "esearch.json")
    total_count = int(result["count"])
    requested_count = min(total_count, limit) if limit is not None else total_count

    records: list[dict[str, Any]] = []
    partitions: list[dict[str, Any]] = []
    if requested_count <= 10000:
        records = fetch_history_records(
            client, {**result, "count": requested_count}, raw_dir, batch_size
        )
    else:
        # PubMed E-utilities do not allow retrieval beyond the first 10,000
        # records from one history set. Partition by disjoint PubMed entry-date
        # windows, which cover ahead-of-print records regardless of their issue
        # publication year, then verify the PMID union against the full count.
        year = 1800
        end_year = datetime.now(timezone.utc).year
        while year <= end_year:
            last_year = min(year + 4, end_year)
            label = f"{year}-{last_year}"
            partition_dir = raw_dir / "partitions" / label
            term = f'({query["query"]}) AND ({year}:{last_year}[edat])'
            part_result = esearch_history(client, term, partition_dir / "esearch.json")
            part_count = int(part_result["count"])
            partitions.append({"date_range": label, "count": part_count, "query": term})
            if part_count:
                records.extend(
                    fetch_history_records(
                        client,
                        part_result,
                        partition_dir,
                        batch_size,
                    )
                )
            year = last_year + 1

        unique_count = len({record["pmid"] for record in records})
        if unique_count < total_count:
            # Collect records with missing or out-of-range publication dates.
            label = "outside-date-ranges"
            partition_dir = raw_dir / "partitions" / label
            term = f'({query["query"]}) NOT (1800:{end_year}[edat])'
            part_result = esearch_history(client, term, partition_dir / "esearch.json")
            part_count = int(part_result["count"])
            partitions.append({"date_range": label, "count": part_count, "query": term})
            if part_count:
                records.extend(
                    fetch_history_records(client, part_result, partition_dir, batch_size)
                )

        unique_count = len({record["pmid"] for record in records})
        if unique_count != total_count:
            raise RuntimeError(
                f"Partition retrieval returned {unique_count} unique PMIDs; PubMed's unfiltered count was {total_count}"
            )

    metadata = {
        "source": "PubMed",
        "query_id": query_id,
        "query": query["query"],
        "description": query.get("description", ""),
        "concepts": query["concepts"],
        "query_translation": result.get("querytranslation", ""),
        "searched_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_results": total_count,
        "records_retrieved": len(records),
        "retrieval_limited": len(records) < total_count,
        "partitioned_to_respect_pubmed_10000_record_limit": bool(partitions),
        "partitions": partitions,
        "records": records,
    }
    (output_dir / f"{query_id}.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return metadata, records


def ris_value(value: str) -> str:
    return " ".join(value.replace("\r", " ").replace("\n", " ").split())


def write_ris(records: list[dict[str, Any]], path: Path) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for record in records:
            file.write("TY  - BOOK\n" if record.get("record_type") == "book" else "TY  - JOUR\n")
            for author in record.get("authors", []):
                file.write(f"AU  - {ris_value(author)}\n")
            fields = [
                ("TI", record.get("title", "")),
                ("JO", record.get("journal", "")),
                ("PY", record.get("year", "")),
                ("VL", record.get("volume", "")),
                ("IS", record.get("issue", "")),
                ("SP", record.get("pages", "")),
                ("DO", record.get("doi", "")),
                ("AN", record.get("pmid", "")),
                ("AB", record.get("abstract", "")),
                ("UR", record.get("url", "")),
            ]
            for tag, value in fields:
                if value:
                    file.write(f"{tag}  - {ris_value(str(value))}\n")
            file.write("ER  - \n\n")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile YAML-structured PubMed searches and deduplicate records by PMID."
    )
    parser.add_argument("--queries", type=Path, required=True, help="YAML file with named concept blocks")
    parser.add_argument("--query-id", help="Run only the search with this YAML query id")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for this PubMed run")
    parser.add_argument(
        "--email",
        default=os.environ.get("NCBI_EMAIL"),
        help="Contact email required by NCBI (or set NCBI_EMAIL)",
    )
    parser.add_argument(
        "--batch-size", type=int, default=200, help="Records per EFetch request (default: 200)"
    )
    parser.add_argument(
        "--limit", type=int, help="Optional maximum records retrieved per query; default retrieves all"
    )
    args = parser.parse_args()

    if not args.email:
        parser.error("provide --email or set NCBI_EMAIL; NCBI requests must identify a contact")
    if args.batch_size < 1 or args.batch_size > 500:
        parser.error("--batch-size must be between 1 and 500")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be a positive integer")

    try:
        queries = read_queries(args.queries)
        if args.query_id:
            queries = [query for query in queries if query["query_id"] == args.query_id]
            if not queries:
                raise ValueError(f"No query with id {args.query_id!r} in {args.queries}")
        args.out.mkdir(parents=True, exist_ok=False)
        client = PubMedClient(args.email, os.environ.get("NCBI_API_KEY"))
        all_records: dict[str, dict[str, Any]] = {}
        query_summaries = []
        for query in queries:
            print(f"Searching PubMed: {query['query_id']}", file=sys.stderr)
            metadata, records = search_one(
                client, query, args.out, args.batch_size, args.limit
            )
            query_summaries.append(
                {key: value for key, value in metadata.items() if key != "records"}
            )
            for record in records:
                pmid = record["pmid"]
                if pmid not in all_records:
                    all_records[pmid] = {**record, "found_in_queries": []}
                elif not all_records[pmid].get("doi") and record.get("doi"):
                    all_records[pmid]["doi"] = record["doi"]
                all_records[pmid]["found_in_queries"].append(query["query_id"])

        deduplicated = sorted(all_records.values(), key=lambda item: int(item["pmid"]))
        duplicate_candidates = [
            item for item in deduplicated if len(item["found_in_queries"]) > 1
        ]
        run_metadata = {
            "source": "PubMed",
            "run_at_utc": datetime.now(timezone.utc).isoformat(),
            "query_file": str(args.queries),
            "query_count": len(queries),
            "unique_records": len(deduplicated),
            "records_in_multiple_queries": len(duplicate_candidates),
            "deduplication_key": "PMID",
            "queries": query_summaries,
        }
        (args.out / "run.json").write_text(
            json.dumps(run_metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (args.out / "pubmed-deduplicated.json").write_text(
            json.dumps(deduplicated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        write_ris(deduplicated, args.out / "pubmed-deduplicated.ris")
        with (args.out / "cross-query-overlap.csv").open(
            "w", encoding="utf-8", newline=""
        ) as file:
            writer = csv.writer(file)
            writer.writerow(["pmid", "doi", "title", "query_ids"])
            for item in duplicate_candidates:
                writer.writerow(
                    [item["pmid"], item.get("doi", ""), item.get("title", ""), ";".join(item["found_in_queries"])]
                )
    except (OSError, ValueError, KeyError, ET.ParseError, urllib.error.URLError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Saved {len(deduplicated)} unique PubMed records to {args.out}")
    print(f"Records found by multiple queries: {len(duplicate_candidates)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
