#!/usr/bin/env python3
"""Queue PubMed records whose title/abstract terms may be incidental matches."""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "search-results/pubmed/run-2026-12-15-verified/youth_digital_mental_health.json"
OUTPUT = ROOT / "search-results/pubmed/run-2026-12-15-verified/query-false-positive-candidates.csv"
DECISIONS = ROOT / "search-results/manual-screening-decisions.csv"

OFFLINE_NETWORK = re.compile(r"\bsocial networks?\b", re.I)
DIGITAL_NETWORK = re.compile(
    r"social media|social networking site|online social network|internet|facebook|instagram|twitter|"
    r"tiktok|snapchat|youtube|smartphone|mobile phone|cell phone|screen time|digital media|digital technolog",
    re.I,
)
TITLE_TECH = re.compile(
    r"social media|social network|smartphone|mobile phone|cell phone|screen|digital|internet|online|web-based",
    re.I,
)
RECRUITMENT = re.compile(r"recruit|advertis|survey|questionnaire|distributed|posted", re.I)
MEDIA_USE = re.compile(
    r"social media.{0,50}(?:use|usage|exposure|time|frequency|addict|problematic)|"
    r"(?:use|usage|exposure|time|frequency|addict|problematic).{0,50}social media|"
    r"screen time|smartphone use|mobile phone use|internet use|digital media use",
    re.I,
)
CHILDBIRTH = re.compile(r"\b(?:childbirth|childbearing|postpartum|perinatal|antenatal)\b", re.I)


def year_number(value: str) -> int | None:
    match = re.search(r"\b(?:19|20)\d{2}\b", value or "")
    return int(match.group()) if match else None


def candidate_reasons(record: dict) -> list[str]:
    title = record.get("title") or ""
    abstract = record.get("abstract") or ""
    text = f"{title}\n{abstract}"
    reasons: list[str] = []

    # The query includes social network* as a technology synonym. If the
    # record uses only the bare phrase, it may mean interpersonal networks.
    if OFFLINE_NETWORK.search(text) and not DIGITAL_NETWORK.search(text):
        reasons.append(
            "social network term without an explicit digital-platform marker; may describe offline ties"
        )

    # A social-media mention confined to recruitment or survey administration
    # can satisfy the exposure block without making media use the study topic.
    sentences = re.split(r"(?<=[.!?])\s+|\n+", abstract)
    media_sentences = [sentence for sentence in sentences if re.search(r"social media", sentence, re.I)]
    if (
        media_sentences
        and not TITLE_TECH.search(title)
        and not MEDIA_USE.search(text)
        and all(RECRUITMENT.search(sentence) for sentence in media_sentences)
    ):
        reasons.append(
            "social media appears in survey/recruitment context only; may not be a studied exposure"
        )

    # The child* population term also matches words such as childbirth.
    if CHILDBIRTH.search(title) or CHILDBIRTH.search(abstract):
        if not re.search(r"\b(?:children|child|adolescents?|teens?|youths?|young people)\b", text, re.I):
            if any("survey/recruitment context only" in reason for reason in reasons):
                reasons.append(
                    "population match may be the childbirth/perinatal word family rather than children or youth"
                )

    return reasons


def main() -> None:
    data = json.loads(INPUT.read_text(encoding="utf-8"))
    with DECISIONS.open(encoding="utf-8", newline="") as handle:
        decisions = {row["pmid"]: row for row in csv.DictReader(handle)}
    rows = []
    reason_counts: Counter[str] = Counter()
    for record in data["records"]:
        reasons = candidate_reasons(record)
        if not reasons:
            continue
        manual = decisions.get(str(record.get("pmid", "")), {})
        for reason in reasons:
            reason_counts[reason] += 1
        rows.append(
            {
                "pmid": record.get("pmid", ""),
                "doi": record.get("doi", ""),
                "year": record.get("year", ""),
                "title": record.get("title", ""),
                "pubmed_url": record.get("url", ""),
                "candidate_reasons": "; ".join(reasons),
                "review_status": (
                    f"manual decision: {manual['decision']}"
                    if manual.get("decision")
                    else "candidate for manual title/abstract check"
                ),
                "manual_decision_reason": manual.get("reason", ""),
                "abstract": record.get("abstract", ""),
            }
        )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print(f"PubMed records scanned: {len(data['records']):,}")
    print(f"Possible false-positive candidates queued: {len(rows):,}")
    for reason, count in reason_counts.most_common():
        print(f"{count:,}: {reason}")
    print(f"Candidate file: {OUTPUT}")


if __name__ == "__main__":
    main()
