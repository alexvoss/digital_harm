#!/usr/bin/env python3
"""Build expandable year pages for auto-coded PubMed review records."""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "search-results/pubmed/run-2026-12-15-verified/youth_digital_mental_health.json"
AUDIT = ROOT / "search-results/pubmed/run-2026-12-15-verified/review-type-auto-coding.csv"
DECISIONS = ROOT / "search-results/manual-screening-decisions.csv"
OUTPUT = ROOT / "docs/search"
YEARS = (2025, 2026)

KEEP_CASE = {
    "AI", "ADHD", "COVID", "COVID-19", "LGBTQ", "LGBTQ+", "TikTok",
    "YouTube", "Instagram", "Facebook", "Snapchat", "WhatsApp", "Haidt",
    "iPhone", "iPad", "eHealth", "mHealth", "telehealth", "ChatGPT",
    "Africa", "African", "Asia", "Asian", "Australia", "Australian", "Canada",
    "Canadian", "China", "Chinese", "Europe", "European", "Finland", "Finnish", "India", "Indian",
    "United", "States", "Kingdom", "America", "American", "Britain", "British",
    "Sub-Saharan", "Middle", "Eastern", "Western", "Pacific", "Latin", "America",
}
JOURNAL_LOWERCASE = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "of", "on", "or", "the", "to", "with"}


def initials(given_names: str) -> str:
    output = []
    for name in given_names.split():
        parts = name.split("-")
        output.append("-".join(f"{part[0].upper()}." for part in parts if part))
    return " ".join(output)


def apa_author(name: str) -> str:
    if "," not in name:
        return name.strip()
    family, given = name.split(",", 1)
    return f"{family.strip()}, {initials(given.strip())}"


def author_list(authors: list[str]) -> str:
    formatted = [apa_author(author) for author in authors]
    if len(formatted) > 20:
        formatted = [*formatted[:19], "…", formatted[-1]]
    if len(formatted) < 2:
        return formatted[0] if formatted else ""
    return ", ".join(formatted[:-1]) + ", & " + formatted[-1]


def sentence_case(title: str) -> str:
    """Approximate APA sentence case while retaining known names/acronyms."""
    parts = re.split(r"(\s+)", title.strip())
    first_word = True
    capitalize_next = True
    for index, part in enumerate(parts):
        if not part or part.isspace():
            continue
        match = re.match(r"([^\w]*)([\w’'-]+)(.*)", part)
        if not match:
            continue
        prefix, word, suffix = match.groups()
        if word in KEEP_CASE:
            fixed = word
        elif any(char.isdigit() for char in word) or (word.isupper() and len(word) > 1):
            fixed = word
        elif re.search(r"[a-z][A-Z]", word):
            fixed = word
        else:
            fixed = word.lower()
        if first_word or capitalize_next:
            fixed = fixed[:1].upper() + fixed[1:]
        parts[index] = prefix + fixed + suffix
        first_word = False
        capitalize_next = bool(re.search(r"[:.!?][\])’\"']*$", suffix))
    return "".join(parts)


def markdown_escape(text: str) -> str:
    return re.sub(r"([\\`*_{}\[\]])", r"\\\1", text)


def journal_title_case(journal: str) -> str:
    words = re.split(r"(\s+)", journal.strip())
    word_number = 0
    capitalize_after_colon = True
    for index, part in enumerate(words):
        if not part or part.isspace():
            continue
        match = re.match(r"([^\w]*)([\w’'-]+)(.*)", part)
        if not match:
            continue
        prefix, word, suffix = match.groups()
        if word.isupper() or re.search(r"[a-z][A-Z]", word):
            fixed = word
        elif word.lower() in JOURNAL_LOWERCASE and word_number and not capitalize_after_colon:
            fixed = word.lower()
        else:
            fixed = word[:1].upper() + word[1:].lower()
        words[index] = prefix + fixed + suffix
        word_number += 1
        capitalize_after_colon = ":" in suffix
    return "".join(words)


def citation(record: dict) -> str:
    authors = author_list(record.get("authors") or []) or sentence_case(record["title"])
    year = record.get("year", "n.d.")
    title = markdown_escape(sentence_case(record.get("title", ""))).rstrip(".")
    journal = journal_title_case(record.get("journal", "").strip().rstrip("."))
    volume = record.get("volume", "").strip()
    issue = record.get("issue", "").strip()
    pages = record.get("pages", "").strip()
    pages = re.sub(r"(?<=\d)-(?=\d)", "–", pages)

    reference = f"{authors} ({year}). {title}."
    if journal:
        reference += f" *{markdown_escape(journal)}*"
        if volume:
            reference += f", *{volume}*"
            if issue:
                reference += f"({issue})"
        if pages:
            reference += f", {pages}"
        reference += "."
    doi = record.get("doi", "").strip()
    if doi:
        reference += f" https://doi.org/{doi.removeprefix('https://doi.org/')}"
    return reference


def openalex_url(record: dict) -> str:
    doi = record.get("doi", "").strip().removeprefix("https://doi.org/")
    if doi:
        return f"https://api.openalex.org/works/doi:{quote(doi, safe='.-_/') }"
    pmid = quote(str(record.get("pmid", "")), safe="")
    return f"https://api.openalex.org/works?filter=ids.pmid%3A{pmid}"


def list_item(audit: dict, record: dict, manual: dict | None = None) -> str:
    signals = audit.get("all_detected_review_signals", "").strip()
    signals_text = markdown_escape(signals) if signals else "none beyond the PubMed review label"
    primary = markdown_escape(audit.get("primary_review_type", "Unspecified"))
    basis = markdown_escape(audit.get("classification_basis", "unspecified"))
    meta = "yes" if audit.get("meta_analysis_signal", "").lower() == "true" else "no"
    item = (
        f"    - {citation(record)} · [PubMed](https://pubmed.ncbi.nlm.nih.gov/{record['pmid']}/) · "
        f"[OpenAlex data](<{openalex_url(record)}>) · **Coding:** `{primary}` (basis: `{basis}`); "
        f"signals: {signals_text}; meta-analysis: `{meta}`."
    )
    if manual and manual.get("decision"):
        item += f" **Manual screen:** `{markdown_escape(manual['decision'])}` — {markdown_escape(manual.get('reason', ''))}"
    return item


def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    records = {str(record["pmid"]): record for record in data["records"]}
    with AUDIT.open(encoding="utf-8", newline="") as handle:
        audit_rows = list(csv.DictReader(handle))
    with DECISIONS.open(encoding="utf-8", newline="") as handle:
        manual_decisions = {row["pmid"]: row for row in csv.DictReader(handle)}

    by_year: dict[int, list[tuple[dict, dict]]] = defaultdict(list)
    for coding in audit_rows:
        year = int(coding["year"])
        if year in YEARS and coding.get("included_in_chart", "True").lower() == "true":
            record = records.get(coding["pmid"])
            if record:
                by_year[year].append((coding, record))

    sections = [
        "# Recent PubMed review records",
        "",
        "These two lists contain the review records plotted for 2025 and 2026, sorted by first author. "
        "Each entry shows its APA-style citation, PubMed and OpenAlex links, and the exploratory auto-coding "
        "so the year-level coding can be scanned together. OpenAlex links query by DOI when available and "
        "otherwise by PMID; an empty result means OpenAlex may not have indexed the work. Coding has not "
        "been manually validated.",
        "",
        "[Return to outputs-over-time](outputs-over-time.md).",
        "",
    ]
    for year in YEARS:
        entries = sorted(
            by_year[year],
            key=lambda pair: (
                (pair[1].get("authors") or [pair[1].get("title", "")])[0].casefold(),
                pair[1].get("title", "").casefold(),
            ),
        )
        sections.append(f'??? info "{year} publications ({len(entries)})"')
        sections.append("")
        sections.extend(
            list_item(coding, record, manual_decisions.get(str(coding["pmid"])))
            for coding, record in entries
        )
        sections.append("")
    out_path = OUTPUT / "review-records-by-year.md"
    out_path.write_text("\n".join(sections).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {out_path} with {sum(len(rows) for rows in by_year.values())} records in two year-level detail boxes")


if __name__ == "__main__":
    main()
