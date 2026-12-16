#!/usr/bin/env python3
"""Rebuild normalized PubMed outputs locally from saved E-utilities XML."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

from pubmed_search import fetch_records, read_queries, write_ris


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Rebuild JSON and RIS output from existing PubMed raw responses; makes no network requests."
    )
    parser.add_argument("--run-dir", type=Path, required=True)
    parser.add_argument("--queries", type=Path, required=True)
    parser.add_argument("--query-id", required=True)
    args = parser.parse_args()

    query_map = {query["query_id"]: query for query in read_queries(args.queries)}
    if args.query_id not in query_map:
        parser.error(f"No query id {args.query_id!r} in {args.queries}")
    query = query_map[args.query_id]
    raw_dir = args.run_dir / "raw" / args.query_id
    base_path = raw_dir / "esearch.json"
    if not base_path.exists():
        parser.error(f"No saved base ESearch response at {base_path}")
    base = json.loads(base_path.read_text(encoding="utf-8"))["esearchresult"]
    expected = int(base["count"])

    records_by_pmid: dict[str, dict] = {}
    partition_summaries = []
    partitions_dir = raw_dir / "partitions"
    for partition_dir in sorted(path for path in partitions_dir.iterdir() if path.is_dir()):
        search_path = partition_dir / "esearch.json"
        if not search_path.exists():
            raise SystemExit(f"Missing saved partition search response: {search_path}")
        search = json.loads(search_path.read_text(encoding="utf-8"))["esearchresult"]
        partition_summaries.append(
            {
                "partition": partition_dir.name,
                "count": int(search["count"]),
                "query": search.get("querytranslation", ""),
            }
        )
        xml_files = sorted(partition_dir.glob("efetch-*.xml"))
        if len(xml_files) != (int(search["count"]) + 99) // 100:
            raise SystemExit(
                f"Incomplete local EFetch batches for {partition_dir.name}: "
                f"found {len(xml_files)} files for {search['count']} results"
            )
        for xml_path in xml_files:
            try:
                batch = fetch_records(xml_path.read_bytes())
            except ET.ParseError as error:
                raise SystemExit(f"Invalid saved XML {xml_path}: {error}") from error
            for record in batch:
                records_by_pmid.setdefault(str(record["pmid"]), record)

    if len(records_by_pmid) != expected:
        raise SystemExit(
            f"Local rebuild found {len(records_by_pmid)} unique PMIDs, but the saved base search reports {expected}"
        )

    records = sorted(records_by_pmid.values(), key=lambda item: int(item["pmid"]))
    query_metadata = {
        "source": "PubMed",
        "query_id": args.query_id,
        "query": query["query"],
        "description": query.get("description", ""),
        "concepts": query["concepts"],
        "query_translation": base.get("querytranslation", ""),
        "reconstructed_at_utc": datetime.now(timezone.utc).isoformat(),
        "reconstruction_note": "Normalized locally from saved raw E-utilities responses; no new search request was made.",
        "total_results": expected,
        "records_retrieved": len(records),
        "retrieval_limited": False,
        "partitioned_to_respect_pubmed_10000_record_limit": True,
        "partition_counts_sum": sum(partition["count"] for partition in partition_summaries),
        "partitions": partition_summaries,
        "records": records,
    }
    (args.run_dir / f"{args.query_id}.json").write_text(
        json.dumps(query_metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    deduplicated = [{**record, "found_in_queries": [args.query_id]} for record in records]
    run_metadata = {
        "source": "PubMed",
        "run_at_utc": datetime.fromtimestamp(base_path.stat().st_mtime, timezone.utc).isoformat(),
        "query_file": str(args.queries),
        "query_count": 1,
        "unique_records": len(deduplicated),
        "records_in_multiple_queries": 0,
        "deduplication_key": "PMID",
        "reconstructed_locally": True,
        "queries": [
            {key: value for key, value in query_metadata.items() if key != "records"}
        ],
    }
    (args.run_dir / "run.json").write_text(
        json.dumps(run_metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.run_dir / "pubmed-deduplicated.json").write_text(
        json.dumps(deduplicated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    write_ris(deduplicated, args.run_dir / "pubmed-deduplicated.ris")
    with (args.run_dir / "cross-query-overlap.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["pmid", "doi", "title", "query_ids"])

    print(f"Rebuilt {len(records)} unique PubMed records from saved XML; no API requests made")
    print(f"PubMed base count: {expected}; partition count sum: {query_metadata['partition_counts_sum']}")
    print(f"Output: {args.run_dir}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1)
