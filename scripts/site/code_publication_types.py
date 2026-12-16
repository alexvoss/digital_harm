#!/usr/bin/env python3
"""Add one normalized publication-type tag to each Markdown reference page.

The existing spreadsheet's ``reference.type`` field is used as a first-pass
source classification. No peer-review status or methodological quality is
inferred. The script edits only the YAML ``tags`` list and writes an audit CSV.
"""

from __future__ import annotations

import argparse
import csv
import re
from collections import Counter
from pathlib import Path


def classify(raw: str, frontmatter: str = "") -> str:
    value = re.sub(r"\s+", " ", raw.strip().strip("\"'" )).casefold()
    if not value:
        link_match = re.search(r'^  link:\s*["\']?(.*?)["\']?\s*$', frontmatter, re.MULTILINE)
        link = link_match.group(1).casefold() if link_match else ""
        title_match = re.search(r'^  title:\s*["\']?(.*?)["\']?\s*$', frontmatter, re.MULTILINE)
        title = title_match.group(1).casefold() if title_match else ""
        if "scmp.com" in link:
            return "publication/news"
        if "arxiv.org" in link:
            return "publication/scholarly/working-paper"
        if "oecd.org" in link:
            return "publication/report"
        if "contemporary issues in early childhood" in frontmatter.casefold():
            return "publication/scholarly/journal-article"
        if "oecd publishing" in frontmatter.casefold():
            return "publication/report"
        return "publication/unclear"
    if "news article/book review" in value:
        return "publication/news-or-book-review"
    if "review" in value or "meta-analysis" in value or value == "literature review":
        return "publication/scholarly/review"
    if "perspective" in value:
        return "publication/editorial-commentary"
    if "methodological paper" in value:
        return "publication/scholarly/journal-article"
    if "journal article" in value or value == "academic paper":
        return "publication/scholarly/journal-article"
    if value == "book chapter" or value.endswith(" book chapter"):
        return "publication/scholarly/book-chapter"
    if value == "book":
        return "publication/scholarly/book"
    if "conference paper" in value:
        return "publication/scholarly/conference-paper"
    if "working paper" in value or "preprint" in value:
        return "publication/scholarly/working-paper"
    if "report" in value:
        return "publication/report"
    if value == "guide":
        return "publication/guide"
    if any(term in value for term in ("policy paper", "policy brief", "recommendation", "guidance")):
        return "publication/policy-document"
    if "news article" in value or value == "news":
        return "publication/news"
    if "blog" in value:
        return "publication/blog"
    if "podcast" in value or "video" in value or "hearing" in value:
        return "publication/audio-video"
    if "editorial" in value or "opinion" in value or "commentary" in value:
        return "publication/editorial-commentary"
    if any(term in value for term in ("web", "website", "online article")):
        return "publication/web-resource"
    return "publication/unclear"


def get_source_type(frontmatter: str) -> str:
    match = re.search(r"^  type:\s*(.*?)\s*$", frontmatter, re.MULTILINE)
    if not match:
        return ""
    return match.group(1).strip().strip("\"'")


def add_tag(text: str, tag: str) -> tuple[str, bool]:
    match = re.match(r"\A---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    if not match:
        raise ValueError("missing YAML front matter")
    frontmatter = match.group(1)
    tags_match = re.search(r"^tags:\s*(?:\r?\n|$)", frontmatter, re.MULTILINE)
    if not tags_match:
        raise ValueError("missing top-level tags list")
    tail = frontmatter[tags_match.end():]
    tag_lines = list(re.finditer(r"^  -\s*(publication/[^\s]+)\s*$", tail, re.MULTILINE))
    for existing in tag_lines:
        if existing.group(1) == tag and len(tag_lines) == 1:
            return text, False
    if tag_lines:
        start, end = tag_lines[0].start(), tag_lines[-1].end()
        tail = tail[:start] + f"  - {tag}" + tail[end:]
    else:
        tail = f"  - {tag}\n" + tail
    new_frontmatter = frontmatter[:tags_match.end()] + tail
    return text[:match.start(1)] + new_frontmatter + text[match.end(1):], True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path, nargs="?", default=Path("docs/reading"))
    parser.add_argument("--report", type=Path, default=Path("search-results/publication-type-coding.csv"))
    args = parser.parse_args()

    rows: list[dict[str, str]] = []
    counts: Counter[str] = Counter()
    for path in sorted(args.directory.glob("*.md")):
        if path.name == "index.md":
            continue
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\r?\n(.*?)\r?\n---", text, re.DOTALL)
        if not match:
            rows.append({"file": path.name, "source_type": "", "classification": "publication/unclear", "status": "missing front matter"})
            continue
        source_type = get_source_type(match.group(1))
        tag = classify(source_type, match.group(1))
        updated, changed = add_tag(text, tag)
        if changed:
            path.write_text(updated, encoding="utf-8")
        status = "tag added" if changed else "tag already present"
        rows.append({"file": path.name, "source_type": source_type, "classification": tag, "status": status})
        counts[tag] += 1

    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["file", "source_type", "classification", "status"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Classified {len(rows)} pages; added {sum(r['status'] == 'tag added' for r in rows)} tags")
    for tag, count in sorted(counts.items()):
        print(f"{count:4}  {tag}")
    print(f"Audit report: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
