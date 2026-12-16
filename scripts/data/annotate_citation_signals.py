#!/usr/bin/env python3
"""Annotate citation-based prioritization signals in the screening JSONL.

These are candidate relevance signals, not inclusion decisions. Matches use
OpenAlex-independent Crossref reference strings already stored in the dataset.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA = ROOT / "search-results/screening-dataset.jsonl"
DEFAULT_README = ROOT / "search-results/screening-dataset-README.md"

ODGERS_TARGETS = [
    {"id": "odgers-2020-annual-review", "label": "Odgers, Schueller, and Ito (2020), Screen time, social media use, and adolescent development", "doi": "10.1146/annurev-devpsych-121318-084815", "title": "screen time social media use and adolescent development", "author": "odgers"},
    {"id": "odgers-jensen-2020", "label": "Odgers and Jensen (2020), Adolescent mental health in the digital age", "doi": "10.1111/jcpp.13190", "title": "annual research review adolescent mental health in the digital age", "author": "odgers"},
    {"id": "george-odgers-2015", "label": "George and Odgers (2015), Seven fears and the science of how mobile technologies may be influencing adolescents", "doi": "10.1177/1745691615596788", "title": "seven fears and the science of how mobile technologies may be influencing adolescents in the digital age", "author": "odgers"},
    {"id": "odgers-nature-2024", "label": "Odgers (2024), The great rewiring: Is social media really behind an epidemic of teenage mental illness?", "doi": "10.1038/d41586-024-00902-2", "title": "the great rewiring is social media really behind an epidemic of teenage mental illness", "author": "odgers"},
    {"id": "lind-schueller-odgers-2026", "label": "Lind, Schueller, and Odgers (2026), We don’t know how social media bans will affect youth but we’re doing it anyway!", "doi": "10.3389/fdpys.2026.1805989", "title": "we dont know how social media bans will affect youth but were doing it anyway", "author": "odgers"},
]
TWENGE_HAIDT_TARGET = {
    "id": "twenge-haidt-2022-specification-curve",
    "label": "Twenge, Haidt, Lozano, and Cummins (2022), Specification curve analysis shows that social media use is linked to poor mental health, especially among girls",
    "doi": "10.1016/j.actpsy.2022.103512",
    "title": "specification curve analysis shows that social media use is linked to poor mental health especially among girls",
    "author": "twenge",
}
FERGUSON_DEBATE_TARGETS = [
    {"id": "ferguson-2025-social-media-experiments-review", "label": "Ferguson (2025; published online 2024), Do Social Media Experiments Prove a Link With Mental Health? A Methodological and Meta-Analytic Review", "doi": "10.1037/ppm0000541", "title": "do social media experiments prove a link with mental health a methodological and meta analytic review", "author": "ferguson"},
    {"id": "rausch-haidt-2025-ferguson-commentary", "label": "Rausch and Haidt (2025), Why Ferguson's Meta-Analysis Should Not Be Used to Inform Debates on Social Media's Impact on Adolescent Depression and Anxiety (SSRN commentary)", "doi": "10.2139/ssrn.5224958", "title": "why fergusons meta analysis should not be used to inform debates on social medias impact on adolescent depression and anxiety", "author": "rausch"},
]


def norm(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value).casefold()).strip()


def target_matches(reference: dict[str, Any], target: dict[str, str]) -> str | None:
    raw = " ".join(str(value) for value in reference.values())
    normalized = norm(raw)
    if norm(target["doi"]) in normalized:
        return "doi"
    if norm(target["title"]) in normalized and target["author"] in normalized:
        return "title_and_author"
    return None


def signal(matches: list[dict[str, str]], crossref: dict[str, Any] | None) -> dict[str, Any]:
    if matches:
        status = "matched_reference"
    elif crossref is None:
        status = "not_assessed_no_crossref_record"
    elif not crossref.get("reference_list_available"):
        status = "not_assessed_no_deposited_reference_list"
    else:
        status = "no_match_in_deposited_references"
    return {
        "status": status,
        "matched_targets": matches,
        "source": "Crossref deposited reference list",
        "interpretation": "Prioritization signal only; not an inclusion decision or evidence of endorsement.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    args = parser.parse_args()

    records = [json.loads(line) for line in args.data.read_text(encoding="utf-8").split("\n") if line.strip()]
    odgers_count = twenge_count = both_count = ferguson_count = assessed = 0
    for record in records:
        crossref = record.get("sources", {}).get("crossref")
        refs = crossref.get("reference_list", []) if crossref else []
        odgers_matches: dict[str, dict[str, str]] = {}
        twenge_matches: dict[str, dict[str, str]] = {}
        ferguson_matches: dict[str, dict[str, str]] = {}
        for ref in refs:
            for target in ODGERS_TARGETS:
                method = target_matches(ref, target)
                if method:
                    odgers_matches[target["id"]] = {"target_id": target["id"], "label": target["label"], "matched_by": method}
            method = target_matches(ref, TWENGE_HAIDT_TARGET)
            if method:
                twenge_matches[TWENGE_HAIDT_TARGET["id"]] = {"target_id": TWENGE_HAIDT_TARGET["id"], "label": TWENGE_HAIDT_TARGET["label"], "matched_by": method}
            for target in FERGUSON_DEBATE_TARGETS:
                method = target_matches(ref, target)
                if method:
                    ferguson_matches[target["id"]] = {"target_id": target["id"], "label": target["label"], "matched_by": method}
        if crossref and crossref.get("reference_list_available"):
            assessed += 1
        has_odgers = bool(odgers_matches)
        has_twenge = bool(twenge_matches)
        odgers_count += has_odgers
        twenge_count += has_twenge
        both_count += has_odgers and has_twenge
        ferguson_count += bool(ferguson_matches)
        automated_signals = dict(record.get("automated_relevance_signals", {}))
        automated_signals["cites_project_tracked_odgers_work"] = signal(list(odgers_matches.values()), crossref)
        automated_signals["cites_twenge_haidt_2022"] = signal(list(twenge_matches.values()), crossref)
        automated_signals["cites_ferguson_haidt_debate_work"] = signal(list(ferguson_matches.values()), crossref)
        automated_signals["matching_basis"] = "Exact DOI, or normalized target title plus author surname in Crossref-deposited reference metadata."
        record["automated_relevance_signals"] = automated_signals

    args.data.write_text("".join(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n" for record in records), encoding="utf-8")
    if args.readme.exists():
        readme = args.readme.read_text(encoding="utf-8")
        section = (
            "## Citation-based prioritization signals\n\n"
            f"In this build, {odgers_count} of {assessed} records with deposited Crossref reference lists cite at least one of the five project-tracked Odgers-related works; {twenge_count} cite the 2022 Twenge–Haidt specification-curve paper; {both_count} cite both groups; {ferguson_count} cite Ferguson’s meta-analytic review or the Rausch–Haidt response to it. "
            "The Odgers target set is explicitly listed in `scripts/data/annotate_citation_signals.py` and comprises the two 2020 reviews, George and Odgers (2015), Odgers’s 2024 Nature commentary, and Lind, Schueller, and Odgers (2026). The Ferguson–Haidt debate set comprises Ferguson’s 2025 meta-analytic review (published online in 2024) and the 2025 Rausch–Haidt SSRN commentary responding to it. These counts are dataset-specific and not exhaustive citation counts."
            "\n\nEach record stores match status and target details under `automated_relevance_signals`. Citation is only a prioritization signal: it does not establish relevance, agreement, or endorsement. `no_match_in_deposited_references` is not a definitive negative because deposited reference lists are incomplete; records without usable references are explicitly marked unassessed.\n\n"
        )
        marker = "## Crossref reference data"
        if "## Citation-based prioritization signals" in readme:
            start = readme.index("## Citation-based prioritization signals")
            end = readme.find("\n## ", start + 4)
            readme = readme[:start] + (readme[end + 1:] if end >= 0 else "")
        if marker in readme:
            readme = readme.replace(marker, section + marker)
        args.readme.write_text(readme, encoding="utf-8")
    print(f"Reference lists assessed: {assessed}")
    print(f"Citing project-tracked Odgers-related work: {odgers_count}")
    print(f"Citing Twenge-Haidt 2022: {twenge_count}")
    print(f"Citing both: {both_count}")
    print(f"Citing either Odgers or Twenge-Haidt: {odgers_count + twenge_count - both_count}")
    print(f"Citing Ferguson review or Rausch-Haidt response: {ferguson_count}")


if __name__ == "__main__":
    main()
