#!/usr/bin/env python3
"""Analyze citations within PubMed-labeled review records and annotate triage signals."""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA = ROOT / "search-results/screening-dataset.jsonl"
DEFAULT_FREQUENCIES = ROOT / "search-results/review-reference-frequencies.csv"
DEFAULT_TRIAGE = ROOT / "search-results/review-triage.csv"
DEFAULT_PAGE = ROOT / "docs/search/review-citation-signals.md"
DEFAULT_README = ROOT / "search-results/screening-dataset-README.md"

# These papers were selected from the most frequently cited topical works in the
# review set, plus specific works already identified as central to this project.
# PRISMA and scoping-review methods papers are deliberately omitted as rule-in anchors.
ANCHORS = [
    {"id": "odgers-jensen-2020", "label": "Odgers & Jensen (2020), Adolescent mental health in the digital age", "doi": "10.1111/jcpp.13190", "title": "annual research review adolescent mental health in the digital age facts fears and future directions", "author": "odgers"},
    {"id": "odgers-schueller-ito-2020", "label": "Odgers, Schueller, & Ito (2020), Screen time, social media use, and adolescent development", "doi": "10.1146/annurev-devpsych-121318-084815", "title": "screen time social media use and adolescent development", "author": "odgers"},
    {"id": "george-odgers-2015", "label": "George & Odgers (2015), Seven fears and the science of how mobile technologies may be influencing adolescents", "doi": "10.1177/1745691615596788", "title": "seven fears and the science of how mobile technologies may be influencing adolescents in the digital age", "author": "odgers"},
    {"id": "odgers-nature-2024", "label": "Odgers (2024), The great rewiring: Is social media really behind an epidemic of teenage mental illness?", "doi": "10.1038/d41586-024-00902-2", "title": "the great rewiring is social media really behind an epidemic of teenage mental illness", "author": "odgers"},
    {"id": "lind-schueller-odgers-2026", "label": "Lind, Schueller, & Odgers (2026), We don’t know how social media bans will affect youth but we’re doing it anyway!", "doi": "10.3389/fdpys.2026.1805989", "title": "we dont know how social media bans will affect youth but were doing it anyway", "author": "odgers"},
    {"id": "twenge-haidt-2022", "label": "Twenge, Haidt, Lozano, & Cummins (2022), Specification curve analysis shows that social media use is linked to poor mental health, especially among girls", "doi": "10.1016/j.actpsy.2022.103512", "title": "specification curve analysis shows that social media use is linked to poor mental health especially among girls", "author": "twenge"},
    {"id": "anxious-generation-2024", "label": "Haidt (2024), The Anxious Generation", "doi": "", "title": "the anxious generation how the great rewiring of childhood is causing an epidemic of mental illness", "author": "haidt"},
    {"id": "ferguson-2025-review", "label": "Ferguson (2025; online 2024), Do Social Media Experiments Prove a Link With Mental Health?", "doi": "10.1037/ppm0000541", "title": "do social media experiments prove a link with mental health a methodological and meta analytic review", "author": "ferguson"},
    {"id": "rausch-haidt-2025-response", "label": "Rausch & Haidt (2025), Commentary responding to Ferguson’s meta-analysis", "doi": "10.2139/ssrn.5224958", "title": "why fergusons meta analysis should not be used to inform debates on social medias impact on adolescent depression and anxiety", "author": "rausch"},
    {"id": "keles-2019-review", "label": "Keles, McCrae, & Grealish (2019), Social media and adolescent depression, anxiety, and psychological distress: A systematic review", "doi": "10.1080/02673843.2019.1590851", "title": "a systematic review the influence of social media on depression anxiety and psychological distress in adolescents", "author": "keles"},
    {"id": "valkenburg-2022-umbrella-review", "label": "Valkenburg, Meier, & Beyens (2022), Social media use and adolescent mental health: An umbrella review", "doi": "10.1016/j.copsyc.2021.08.017", "title": "social media use and its impact on adolescent mental health an umbrella review of the evidence", "author": "valkenburg"},
    {"id": "stiglic-2019-review", "label": "Stiglic & Viner (2019), Screen time and health in children and adolescents: A systematic review of reviews", "doi": "10.1136/bmjopen-2018-023191", "title": "effects of screentime on the health and well being of children and adolescents a systematic review of reviews", "author": "stiglic"},
    {"id": "orben-przybylski-2019", "label": "Orben & Przybylski (2019), The association between adolescent well-being and digital technology use", "doi": "10.1038/s41562-018-0506-1", "title": "the association between adolescent well being and digital technology use", "author": "orben"},
    {"id": "orben-2020-review", "label": "Orben (2020), Teenagers, screens and social media: A narrative review of reviews and key studies", "doi": "10.1007/s00127-019-01825-4", "title": "teenagers screens and social media a narrative review of reviews and key studies", "author": "orben"},
    {"id": "hollis-2017-digital-health-review", "label": "Hollis et al. (2017), Digital health interventions for children and young people with mental health problems: A systematic and meta-review", "doi": "10.1111/jcpp.12663", "title": "annual research review digital health interventions for children and young people with mental health problems a systematic and meta review", "author": "hollis"},
    {"id": "chassiakos-2016-aap-report", "label": "Chassiakos et al. (2016), Children and adolescents and digital media", "doi": "10.1542/peds.2016-2593", "title": "children and adolescents and digital media", "author": "chassiakos"},
    {"id": "okeeffe-2011-aap-report", "label": "O’Keeffe & Clarke-Pearson (2011), The impact of social media on children, adolescents, and families", "doi": "10.1542/peds.2011-0054", "title": "the impact of social media on children adolescents and families", "author": "okeeffe"},
    {"id": "twenge-2018-depression", "label": "Twenge et al. (2018), Increases in depressive symptoms and suicide-related outcomes among adolescents after 2010", "doi": "10.1177/2167702617723376", "title": "increases in depressive symptoms suicide related outcomes and suicide rates among u s adolescents after 2010 and links to increased new media screen time", "author": "twenge"},
    {"id": "twenge-2018-screen-time", "label": "Twenge et al. (2018), Screen time and psychological well-being among children and adolescents", "doi": "10.1037/emo0000403", "title": "decreases in psychological well being among american adolescents after 2012 and links to screen time during the rise of smartphone technology", "author": "twenge"},
    {"id": "ivie-2020-meta-analysis", "label": "Ivie et al. (2020), Adolescent social media use and depressive symptoms: A meta-analysis", "doi": "10.1016/j.jad.2020.06.014", "title": "a meta analysis of the association between adolescent social media use and depressive symptoms", "author": "ivie"},
    {"id": "marchant-2017-review", "label": "Marchant et al. (2017), Internet use, self-harm, and suicidal behaviour in young people: A systematic review", "doi": "10.1371/journal.pone.0181722", "title": "a systematic review of the relationship between internet use self harm and suicidal behaviour in young people", "author": "marchant"},
    {"id": "john-2018-review", "label": "John et al. (2018), Self-harm, suicidal behaviours, and cyberbullying in children and young people: A systematic review", "doi": "10.2196/jmir.9044", "title": "self harm suicidal behaviours and cyberbullying in children and young people systematic review", "author": "john"},
    {"id": "alonzo-2021-review", "label": "Alonzo et al. (2021), Social media use, sleep, and mental health in youth: A systematic review", "doi": "10.1016/j.smrv.2020.101414", "title": "interplay between social media use sleep quality and mental health in youth a systematic review", "author": "alonzo"},
    {"id": "nesi-2015", "label": "Nesi, Choukas-Bradley, & Prinstein (2015), Social media, social comparison, and depressive symptoms", "doi": "10.1007/s10802-015-0020-0", "title": "using social media for social comparison and feedback seeking gender and popularity moderate associations with depressive symptoms", "author": "nesi"},
    {"id": "carter-2016-review", "label": "Carter et al. (2016), Screen-based media device access/use and sleep outcomes: A systematic review and meta-analysis", "doi": "10.1001/jamapediatrics.2016.2341", "title": "association between portable screen based media device access or use and sleep outcomes", "author": "carter"},
    {"id": "kelly-2018-cohort", "label": "Kelly et al. (2018), Social media use and adolescent mental health: Findings from the UK Millennium Cohort Study", "doi": "10.1016/j.eclinm.2018.12.005", "title": "social media use and adolescent mental health findings from the uk millennium cohort study", "author": "kelly"},
    {"id": "riehm-2019-cohort", "label": "Riehm et al. (2019), Social media use and internalizing and externalizing problems among U.S. youth", "doi": "10.1001/jamapsychiatry.2019.2325", "title": "associations between time spent using social media and internalizing and externalizing problems among u s youth", "author": "riehm"},
    {"id": "woods-scott-2016", "label": "Woods & Scott (2016), Social media use in adolescence and sleep, anxiety, depression, and self-esteem", "doi": "10.1016/j.jadohealth.2015.10.096", "title": "social media use in adolescence is associated with poor sleep quality anxiety depression and low self esteem", "author": "woods"},
]

DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\]})>,;\"']+", re.I)
YOUTH_RE = re.compile(r"\bchild\b|\bchildren\b|\bchildhood\b|\badolescen\w*|\bteen\w*|\byouth\b|\byoung people\b|\byoung person\b|\bpediatric\w*|\bpaediatric\w*|\bjuvenile\w*", re.I)
PERINATAL_RE = re.compile(r"\bchildbirth\b|\bchild\s+birth\b|\bchildbearing\b|\bchild\s+bearing\b|\bpregnan\w*|\bperinatal\b|\bpostpartum\b|\bintrapartum\b|\bmaternal\b|\bobstetric\w*|\bneonat\w*", re.I)
CHILDCARE_RE = re.compile(r"\bchildcare\b|\bchild\s+care\b", re.I)


def norm(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value).casefold()).strip()


def normalized_doi(value: Any) -> str:
    value = re.sub(r"^https?://(dx\.)?doi\.org/", "", str(value).strip(), flags=re.I)
    return value.rstrip(" .,;:)").casefold()


def reference_dois(ref: dict[str, Any]) -> set[str]:
    found: set[str] = set()
    for key, value in ref.items():
        if key.casefold() == "doi" and value:
            found.add(normalized_doi(value))
        for match in DOI_RE.findall(str(value)):
            found.add(normalized_doi(match))
    return {doi for doi in found if doi.startswith("10.")}


def reference_title(ref: dict[str, Any]) -> str:
    for key in ("article-title", "volume-title", "series-title", "title"):
        for ref_key, value in ref.items():
            if ref_key.casefold() == key and value:
                return str(value)
    raw = ref.get("unstructured", "")
    return str(raw)[:220] if raw else ""


def reference_author(ref: dict[str, Any]) -> str:
    for key, value in ref.items():
        if key.casefold() in ("author", "authors") and value:
            return str(value)
    return ""


def reference_year(ref: dict[str, Any]) -> str:
    for key, value in ref.items():
        if key.casefold() == "year" and value:
            return str(value)
    return ""


def reference_key(ref: dict[str, Any]) -> str:
    dois = sorted(reference_dois(ref))
    if dois:
        return "doi:" + dois[0]
    title, author, year = norm(reference_title(ref)), norm(reference_author(ref)), reference_year(ref)
    if title:
        return f"bib:{author}|{year}|{title}"
    return "raw:" + norm(ref.get("unstructured", json.dumps(ref, sort_keys=True)))


def match_anchor(ref: dict[str, Any], anchor: dict[str, str]) -> str | None:
    dois = reference_dois(ref)
    if anchor.get("doi") and normalized_doi(anchor["doi"]) in dois:
        return "doi"
    title = norm(reference_title(ref))
    blob = norm(" ".join(str(v) for v in ref.values()))
    target_title = norm(anchor.get("title", ""))
    if target_title and (target_title in title or target_title in blob) and anchor.get("author", "") in blob:
        return "title_and_author"
    return None


def is_review(record: dict[str, Any]) -> bool:
    return any("review" in str(value).casefold() for value in record.get("sources", {}).get("pubmed", {}).get("publication_types", []))


def parse_year(record: dict[str, Any]) -> int | None:
    value = record.get("bibliographic", {}).get("year")
    return int(value) if str(value or "").isdigit() else None


def record_context(record: dict[str, Any]) -> str:
    b = record.get("bibliographic", {})
    return f"{b.get('title', '')} {b.get('abstract', '')}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--frequencies", type=Path, default=DEFAULT_FREQUENCIES)
    parser.add_argument("--triage", type=Path, default=DEFAULT_TRIAGE)
    parser.add_argument("--page", type=Path, default=DEFAULT_PAGE)
    parser.add_argument("--readme", type=Path, default=DEFAULT_README)
    args = parser.parse_args()

    records = [json.loads(line) for line in args.data.read_text(encoding="utf-8").split("\n") if line.strip()]
    review_records = [r for r in records if is_review(r)]
    with_refs = [r for r in review_records if r.get("sources", {}).get("crossref", {}).get("reference_list_available")]
    reference_citers: dict[str, set[str]] = defaultdict(set)
    reference_meta: dict[str, dict[str, str]] = defaultdict(dict)
    anchor_citers: dict[str, set[str]] = defaultdict(set)
    per_record_matches: dict[str, list[dict[str, str]]] = {}
    per_record_flags: dict[str, list[str]] = {}
    triage_rows: list[dict[str, Any]] = []
    year_counts = defaultdict(int)
    pre_2008_total = sum(1 for r in records if (parse_year(r) is not None and parse_year(r) < 2008))
    pre_2008_reviews = sum(1 for r in review_records if (parse_year(r) is not None and parse_year(r) < 2008))

    for record in records:
        rid = record["record_id"]
        year = parse_year(record)
        review = is_review(record)
        crossref = record.get("sources", {}).get("crossref")
        refs = crossref.get("reference_list", []) if crossref else []
        matches: dict[str, dict[str, str]] = {}
        if review:
            for ref in refs:
                key = reference_key(ref)
                reference_citers[key].add(rid)
                meta = reference_meta[key]
                for field, value in (("doi", next(iter(sorted(reference_dois(ref))), "")), ("title", reference_title(ref)), ("author", reference_author(ref)), ("year", reference_year(ref))):
                    if value and not meta.get(field):
                        meta[field] = value
                for anchor in ANCHORS:
                    method = match_anchor(ref, anchor)
                    if method:
                        matches[anchor["id"]] = {"target_id": anchor["id"], "label": anchor["label"], "matched_by": method}
                        anchor_citers[anchor["id"]].add(rid)
            # The book has no canonical OpenAlex work record; use Crossref's raw reference match.
            if crossref and crossref.get("anxious_generation_reference_matches"):
                matches["anxious-generation-2024"] = {"target_id": "anxious-generation-2024", "label": "Haidt (2024), The Anxious Generation", "matched_by": "title_and_author"}
                anchor_citers["anxious-generation-2024"].add(rid)
        per_record_matches[rid] = list(matches.values())
        text = record_context(record)
        flags = []
        if PERINATAL_RE.search(text) and not YOUTH_RE.search(text):
            flags.append("perinatal_or_childbirth_terms_without_explicit_child_or_youth_population")
        if CHILDCARE_RE.search(text) and not YOUTH_RE.search(text):
            flags.append("childcare_term_without_explicit_child_or_youth_population")
        per_record_flags[rid] = flags

        manual = record.get("screening", {}).get("manual_decision")
        if manual:
            recommendation = "manual_decision_recorded"
        elif review and year is not None and year < 2008:
            recommendation = "exclude_by_pre_2008_cutoff"
        elif review and matches:
            recommendation = "rule_in_likely_on_topic_by_citation"
        elif review and flags:
            recommendation = "manual_check_possible_population_false_positive"
        elif review and (not crossref or not crossref.get("reference_list_available")):
            recommendation = "manual_screen_reference_data_unavailable"
        elif review:
            recommendation = "manual_screen_no_anchor_match"
        else:
            recommendation = "not_a_pubmed_review_label"
        if review:
            year_counts["pre_2008" if year is not None and year < 2008 else "2008_plus" if year is not None else "unknown"] += 1
        record["automated_screening"] = {
            "rule_version": "review-citation-triage-1.0",
            "publication_year": year,
            "date_gate": "exclude_by_pre_2008_cutoff" if review and year is not None and year < 2008 else "passes_or_unavailable" if review else "not_applied_nonreview",
            "citation_anchor_status": "matched" if matches else "no_match_in_deposited_references" if review and crossref and crossref.get("reference_list_available") else "not_assessed",
            "citation_anchor_matches": list(matches.values()),
            "false_positive_context_flags": flags,
            "recommendation": recommendation,
            "interpretation": "Automated triage only. Citation is a topic signal, not endorsement or a final inclusion decision; flags identify candidates for scope checking.",
        }
        triage_rows.append({
            "record_id": rid,
            "pmid": record.get("identifiers", {}).get("pmid"),
            "doi": record.get("identifiers", {}).get("doi"),
            "year": year,
            "title": record.get("bibliographic", {}).get("title"),
            "is_pubmed_review_label": review,
            "crossref_reference_list_available": bool(crossref and crossref.get("reference_list_available")),
            "citation_anchor_status": record["automated_screening"]["citation_anchor_status"],
            "citation_anchor_matches": "; ".join(m["target_id"] for m in matches.values()),
            "false_positive_context_flags": "; ".join(flags),
            "manual_decision": manual or "",
            "automated_recommendation": recommendation,
        })

    review_ids_with_refs = {r["record_id"] for r in with_refs}
    citation_union = set().union(*(set(anchor_citers[k]) for k in anchor_citers)) if anchor_citers else set()
    core_relevant = len(citation_union & review_ids_with_refs)
    anchor_counts = {k: len(v) for k, v in anchor_citers.items()}
    all_ref_entries = sum(len(r.get("sources", {}).get("crossref", {}).get("reference_list", [])) for r in with_refs)
    perinatal_candidates = sum("perinatal_or_childbirth_terms_without_explicit_child_or_youth_population" in p for p in per_record_flags.values())
    childcare_candidates = sum("childcare_term_without_explicit_child_or_youth_population" in p for p in per_record_flags.values())
    review_perinatal = sum("perinatal_or_childbirth_terms_without_explicit_child_or_youth_population" in per_record_flags[r["record_id"]] for r in review_records)
    review_childcare = sum("childcare_term_without_explicit_child_or_youth_population" in per_record_flags[r["record_id"]] for r in review_records)
    perinatal_review_ids = {r["record_id"] for r in review_records if "perinatal_or_childbirth_terms_without_explicit_child_or_youth_population" in per_record_flags[r["record_id"]]}
    childcare_review_ids = {r["record_id"] for r in review_records if "childcare_term_without_explicit_child_or_youth_population" in per_record_flags[r["record_id"]]}
    exact_childbirth_total = sum(bool(re.search(r"\bchildbirth\b|\bchild\s+birth\b", record_context(r), re.I)) and not YOUTH_RE.search(record_context(r)) for r in records)
    exact_childbirth_reviews = sum(bool(re.search(r"\bchildbirth\b|\bchild\s+birth\b", record_context(r), re.I)) and not YOUTH_RE.search(record_context(r)) for r in review_records)

    # Recurrent reference-frequency file: one row per DOI/title-normalized work cited by >=2 reviews.
    args.frequencies.parent.mkdir(parents=True, exist_ok=True)
    with args.frequencies.open("w", encoding="utf-8-sig", newline="") as stream:
        fields = ["reference_key", "doi", "title_or_reference_string", "author", "year", "n_review_records_citing", "percent_of_997_reference_lists", "citing_review_records"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for key, citer_set in sorted(reference_citers.items(), key=lambda pair: (-len(pair[1]), pair[0])):
            if len(citer_set) < 2:
                continue
            meta = reference_meta[key]
            writer.writerow({
                "reference_key": key,
                "doi": meta.get("doi", ""),
                "title_or_reference_string": meta.get("title", ""),
                "author": meta.get("author", ""),
                "year": meta.get("year", ""),
                "n_review_records_citing": len(citer_set),
                "percent_of_997_reference_lists": round(100 * len(citer_set) / max(1, len(with_refs)), 2),
                "citing_review_records": ";".join(sorted(citer_set)),
            })

    args.triage.parent.mkdir(parents=True, exist_ok=True)
    with args.triage.open("w", encoding="utf-8-sig", newline="") as stream:
        fields = list(triage_rows[0]) if triage_rows else []
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(triage_rows)

    with args.data.open("w", encoding="utf-8") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")

    title_by_id = {a["id"]: a["label"] for a in ANCHORS}
    title_by_id["anxious-generation-2024"] = "Haidt (2024), The Anxious Generation"
    freq_rows = sorted(reference_citers.items(), key=lambda pair: (-len(pair[1]), pair[0]))
    top_rows = []
    for key, citer_set in freq_rows:
        meta = reference_meta[key]
        if len(citer_set) >= 10 and meta.get("title"):
            top_rows.append((len(citer_set), meta.get("author", ""), meta.get("year", ""), meta.get("title", ""), meta.get("doi", "")))
        if len(top_rows) >= 18:
            break
    anchor_rows = sorted(((count, title_by_id.get(anchor_id, anchor_id)) for anchor_id, count in anchor_counts.items()), reverse=True)
    page = [
        "# Citation patterns as a screening aid\n",
        "\nThis analysis uses Crossref-deposited reference lists for records in the verified PubMed search export. A citation can be a strong **topic** signal, but it does not imply agreement with the cited work or guarantee that the citing review is in scope.\n",
        "\n## Dataset and coverage\n",
        f"\nThe export contains **{len(records):,} PubMed records**. PubMed marks **{len(review_records):,}** of them with at least one publication-type label containing `review`; **{pre_2008_reviews:,}** of those are from before 2008. Crossref returned deposited reference lists for **{len(with_refs):,}** review-labeled records, containing **{all_ref_entries:,}** reference entries. The records with references cite **{len(reference_citers):,}** distinct DOI- or bibliography-keyed works.\n",
        f"\nAmong those {len(with_refs):,} reference lists, **{core_relevant:,} ({100*core_relevant/max(1,len(with_refs)):.1f}%)** cite at least one of the selected topic-specific anchor works below. This is a measurable rule-in candidate, not an estimated sensitivity or precision: there is no manually coded gold standard yet.\n",
        "\n## Most frequent cited works\n",
        "\nCounts are distinct review records with the work in their deposited reference list. General review-methods papers appear frequently but are not topical rule-in anchors.\n",
        "\n| Reviews citing | Work | DOI |\n|---:|---|---|\n",
    ]
    for count, author, year, title, doi in top_rows:
        citation = " ".join(x for x in (author, year) if x)
        page.append(f"| {count} | {citation}. {title} | {doi} |\n")
    page.extend([
        "\n## Candidate rule-in anchors\n",
        "\nThese recurring works directly concern children’s/adolescents’ digital-media use, youth mental health, or closely related outcomes. A review citing any one of these can be labeled **likely on topic** for triage. Citation is not endorsement and the resulting label must remain distinguishable from human inclusion decisions.\n",
        "\n| Reviews citing | Anchor work |\n|---:|---|\n",
    ])
    for count, label in anchor_rows:
        page.append(f"| {count} | {label} |\n")
    page.extend([
        "\nPRISMA 2020, PRISMA-ScR, Arksey and O’Malley’s scoping-review framework, and similar methods papers are among the most frequent citations overall. They indicate review methodology, not digital-media relevance, so the rule-in set excludes them.\n",
        "\n## False-positive and date checks\n",
        f"\nA cutoff excluding records published before 2008 would remove **{pre_2008_total:,} of {len(records):,} total records** and **{pre_2008_reviews:,} of {len(review_records):,} review-labeled records**. That is a relatively small reduction in the review subset.\n",
        f"\nA title/abstract context scan found **{perinatal_candidates:,}** records with childbirth/perinatal terms but no explicit child/youth population term (**{review_perinatal:,}** review-labeled), and **{childcare_candidates:,}** with childcare terms but no such population term (**{review_childcare:,}** review-labeled). Literal `childbirth`/`child birth` without an explicit youth term occurs in **{exact_childbirth_total:,}** records (**{exact_childbirth_reviews:,}** review-labeled). These are population-check flags, not automatic exclusions: some are digital-health interventions for adults, and the project’s boundary should be applied explicitly.\n",
        "\n## Recommended first-pass labels\n",
        "\n1. Mark reviews citing a topic-specific anchor as `likely_on_topic_citation` and move them to the screened-in queue for verification/coding.\n2. Apply the agreed 2008 lower bound as `exclude_pre_2008`, preserving the reason in the dataset.\n3. Mark childbirth/perinatal/childcare lexical cases without explicit youth terms as `check_population_scope`; do not exclude them solely on the token.\n4. Send all remaining reviews to the abstract-screening queue. A missing reference list or citation match is not a negative relevance signal.\n",
        "\n## Reusable files\n",
        "\n- Master dataset: [`screening-dataset.jsonl`](../../search-results/screening-dataset.jsonl)\n- Recurrent reference frequencies: [`review-reference-frequencies.csv`](../../search-results/review-reference-frequencies.csv)\n- Record-level triage export: [`review-triage.csv`](../../search-results/review-triage.csv)\n- Reproducible analysis and annotation: [`analyze_review_citations.py`](../../scripts/analysis/analyze_review_citations.py)\n",
        "\nCrossref reference lists are publisher-deposited metadata and may be incomplete; a missing citation is not proof of noncitation.[^crossref]\n",
        "\n[^crossref]: Crossref. (n.d.). *REST API: Metadata retrieval and reference matching*. https://www.crossref.org/documentation/retrieve-metadata/\n",
    ])
    args.page.parent.mkdir(parents=True, exist_ok=True)
    args.page.write_text("".join(page), encoding="utf-8")

    if args.readme.exists():
        readme = args.readme.read_text(encoding="utf-8")
        addendum = "\n## Review citation analysis\n\n`automated_screening` stores the citation-anchor matches, publication-date gate, childbirth/perinatal/childcare context flags, and a triage recommendation. The analysis script preserves source metadata and manual screening decisions. See [`docs/search/review-citation-signals.md`](../docs/search/review-citation-signals.md), [`review-reference-frequencies.csv`](review-reference-frequencies.csv), and [`review-triage.csv`](review-triage.csv).\n"
        if "## Review citation analysis" not in readme:
            readme += addendum
        args.readme.write_text(readme, encoding="utf-8")

    search_index = ROOT / "docs/search/index.md"
    if search_index.exists():
        index = search_index.read_text(encoding="utf-8")
        link = "\nA [citation-pattern analysis](review-citation-signals.md) tests recurring references as an automated relevance signal and records title/abstract flags for possible population false positives.\n"
        if "review-citation-signals.md" not in index:
            search_index.write_text(index + link, encoding="utf-8")

    print(f"PubMed records: {len(records)}; review-labeled: {len(review_records)}")
    print(f"Review reference lists: {len(with_refs)}; entries: {all_ref_entries}; distinct cited works: {len(reference_citers)}")
    print(f"Rule-in by topic-anchor citation: {core_relevant}/{len(with_refs)} ({100*core_relevant/max(1,len(with_refs)):.1f}%)")
    print(f"Pre-2008 total/reviews: {pre_2008_total}/{pre_2008_reviews}")
    print(f"Perinatal no-youth flags total/reviews: {perinatal_candidates}/{review_perinatal}")
    print(f"Childcare no-youth flags total/reviews: {childcare_candidates}/{review_childcare}")
    print(f"Childbirth no-youth flags total/reviews: {exact_childbirth_total}/{exact_childbirth_reviews}")
    print(f"Wrote {args.frequencies}, {args.triage}, and {args.page}")
    print("Top topic anchors:")
    for count, label in anchor_rows[:15]:
        print(f"{count}\t{label}")


if __name__ == "__main__":
    main()
