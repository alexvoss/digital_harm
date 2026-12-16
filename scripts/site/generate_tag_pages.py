#!/usr/bin/env python3
"""Generate one Zensical tag listing page for each tag in reading and inbox."""
from __future__ import annotations

import json
import re
from pathlib import Path
import os
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
READING = ROOT / "docs" / "reading"
INBOX = ROOT / "docs" / "inbox"
TAGS_DIR = ROOT / "docs" / "tags"
INDEX = TAGS_DIR / "index.md"
SOURCES = (READING, INBOX)


def scalar(value: str) -> str:
    value = value.strip()
    if value.startswith('"'):
        return str(json.loads(value))
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    return value.split(" #", 1)[0].strip()


def tags_from_note(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return []
    parts = text.split("---", 2)
    if len(parts) != 3:
        return []
    match = re.search(r"(?m)^tags:\s*\n((?:[ \t]+-[^\n]*\n?)*)", parts[1])
    if not match:
        return []
    return [scalar(line.split("-", 1)[1]) for line in match.group(1).splitlines()]


def slug_path(tag: str) -> Path:
    segments = []
    for segment in tag.split("/"):
        slug = re.sub(r"[^a-z0-9_-]+", "-", segment.lower()).strip("-")
        if not slug:
            raise ValueError(f"Tag segment has no safe filename characters: {tag!r}")
        segments.append(slug)
    return Path(*segments).with_suffix(".md")


def main() -> None:
    tags = sorted({tag for folder in SOURCES for note in folder.glob("*.md") if note.name != "index.md" for tag in tags_from_note(note) if tag})
    if not tags:
        raise SystemExit("No tags found in docs/reading/*.md")
    TAGS_DIR.mkdir(parents=True, exist_ok=True)
    links = []
    for tag in tags:
        relative_page = slug_path(tag)
        page = TAGS_DIR / relative_page
        page.parent.mkdir(parents=True, exist_ok=True)
        page_relative_to_index = quote(relative_page.as_posix(), safe="/-_.")
        links.append(f"- [{tag}]({page_relative_to_index})")
        back_link = quote(os.path.relpath("index.md", start=relative_page.parent.as_posix()), safe="/-_.")
        description = {
            "todo": "References still awaiting detailed reading or coding.",
            "downloaded": "References whose PDF is saved in `docs/assets/papers/`.",
            "screening/include-first-round": (
                "References already screened as relevant and queued for the first round of manual review. "
                "Keep these in the inclusion set; automated filters must not exclude them."
            ),
        }.get(tag, f"References tagged `{tag}`.")
        page.write_text(
            f"# {tag}\n\n{description}\n\n[All tags]({back_link})\n\n"
            f"<!-- material/tags {{ include: [{json.dumps(tag, ensure_ascii=False)}] }} -->\n",
            encoding="utf-8",
        )
    INDEX.write_text(
        "# Tags\n\nBrowse references by tag. Each tag has its own index page. "
        "Run `python scripts/site/generate_tag_pages.py` after assigning a new tag to create its page.\n\n"
        + "\n".join(links)
        + "\n",
        encoding="utf-8",
    )
    print(f"Generated {len(tags)} tag pages in {TAGS_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
