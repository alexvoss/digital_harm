#!/usr/bin/env python3
"""Auto-code PubMed review records and plot primary review type by year.

This is an exploratory, title/abstract-based classification. Each record gets
one mutually exclusive primary review type for the stacked chart. A separate
flag records meta-analysis language because meta-analysis can accompany more
than one review form. Detailed auto-coding decisions are written to CSV for
inspection and correction.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DEFAULT_INPUT = Path(
    "search-results/pubmed/run-2026-12-15-verified/youth_digital_mental_health.json"
)
DEFAULT_DETAIL = Path(
    "search-results/pubmed/run-2026-12-15-verified/review-type-auto-coding.csv"
)
DEFAULT_COUNTS = Path(
    "search-results/pubmed/run-2026-12-15-verified/review-type-counts-by-year.csv"
)
DEFAULT_CHART = Path("docs/assets/review-types-by-year.png")

REVIEW_PUBLICATION_TYPES = {
    "Review",
    "Systematic Review",
    "Scoping Review",
    "Meta-Analysis",
    "Network Meta-Analysis",
}

# These labels are exclusive for the chart. Specific review approaches take
# precedence over generic "systematic review" wording. Meta-analysis is used
# as a primary label only when no more specific review form is identified.
REVIEW_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Scoping review", re.compile(r"\bscoping review\b", re.I)),
    ("Umbrella review", re.compile(r"\b(?:umbrella review|overview of reviews)\b", re.I)),
    ("Rapid review", re.compile(r"\b(?:rapid review|rapid evidence review|rapid evidence assessment)\b", re.I)),
    ("Realist review", re.compile(r"\brealist (?:review|synthesis)\b", re.I)),
    (
        "Qualitative synthesis",
        re.compile(
            r"\b(?:qualitative (?:evidence )?synthesis|qualitative systematic review|"
            r"meta[- ]ethnograph\w*|meta[- ]synthesis|thematic synthesis)\b",
            re.I,
        ),
    ),
    ("Evidence mapping review", re.compile(r"\b(?:systematic map|evidence map|mapping review)\b", re.I)),
    ("Integrative review", re.compile(r"\bintegrative review\b", re.I)),
    ("Critical review", re.compile(r"\bcritical review\b", re.I)),
    ("Narrative review", re.compile(r"\bnarrative review\b", re.I)),
    ("Systematic review", re.compile(r"\bsystematic(?:ally)? review\b", re.I)),
    ("Meta-analysis (form unclear)", re.compile(r"\bnetwork meta[- ]analysis\b|\bmeta[- ]analysis\b", re.I)),
]

CHART_ORDER = [name for name, _ in REVIEW_PATTERNS] + ["Other / unspecified review"]
DEFAULT_START_YEAR = 2008
def review_pool_record(record: dict) -> bool:
    return bool(set(record.get("publication_types", [])) & REVIEW_PUBLICATION_TYPES)


def classify(record: dict) -> dict[str, str | bool]:
    title = record.get("title") or ""
    abstract = record.get("abstract") or ""
    publication_types = set(record.get("publication_types", []))
    text = f"{title}\n{abstract}"

    metadata_patterns = {
        "Systematic Review": "Systematic review",
        "Scoping Review": "Scoping review",
        "Meta-Analysis": "Meta-analysis (form unclear)",
        "Network Meta-Analysis": "Meta-analysis (form unclear)",
    }
    metadata_forms = {metadata_patterns[p] for p in publication_types if p in metadata_patterns}

    matches: list[tuple[str, str]] = []
    for category, pattern in REVIEW_PATTERNS:
        title_hit = bool(pattern.search(title))
        abstract_hit = bool(pattern.search(abstract))
        metadata_hit = category in metadata_forms
        if title_hit:
            matches.append((category, "title"))
        elif metadata_hit:
            matches.append((category, "PubMed publication type"))
        elif abstract_hit:
            matches.append((category, "abstract phrase"))

    # First matching type in REVIEW_PATTERNS is the chart's primary type.
    # The order favors named review approaches over generic/meta-analysis tags.
    if matches:
        primary_type, basis = matches[0]
    else:
        primary_type, basis = "Other / unspecified review", "broad PubMed review label only"

    meta_analysis = bool(
        {"Meta-Analysis", "Network Meta-Analysis"} & publication_types
        or re.search(r"\b(?:network )?meta[- ]analysis\b", text, re.I)
    )

    # Preserve every observed signal, including those not selected as the
    # primary chart category, to make overlaps visible in the audit file.
    all_signals = [name for name, pattern in REVIEW_PATTERNS if pattern.search(text)]
    for signal in sorted(metadata_forms):
        if signal not in all_signals:
            all_signals.append(signal)

    return {
        "primary_type": primary_type,
        "classification_basis": basis,
        "all_detected_signals": "; ".join(all_signals),
        "meta_analysis_flag": meta_analysis,
    }


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def make_chart(
    year_counts: dict[int, Counter[str]], output: Path, source_name: str, start_year: int
) -> Path:
    years = sorted(year_counts)
    if not years:
        raise ValueError("No review records with a usable publication year")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(15, 8.5), layout="constrained")
    bottoms = [0] * len(years)
    palette = plt.get_cmap("tab20").colors
    for index, category in enumerate(CHART_ORDER):
        values = [year_counts[year][category] for year in years]
        if not any(values):
            continue
        ax.bar(
            years,
            values,
            bottom=bottoms,
            width=0.78,
            label=category,
            color=palette[index % len(palette)],
            linewidth=0,
        )
        bottoms = [base + value for base, value in zip(bottoms, values)]

    # Mark 2024 as a transition year; the publication date is within that bar.
    if 2024 in years:
        publication_cut = 2023.5 + 85 / 366  # March 26 in leap year 2024.
        ax.axvline(publication_cut, color="#333333", linewidth=1.2, linestyle=(0, (4, 3)))
        ax.annotate(
            "Book published\nMarch 26, 2024",
            xy=(publication_cut, max(bottoms) * 0.92),
            xytext=(2011, max(bottoms) * 0.92),
            fontsize=9,
            arrowprops={"arrowstyle": "-", "color": "#555555", "lw": 0.8},
            ha="left",
        )

    ax.set_title("PubMed review records by year and auto-coded primary review type", loc="left", pad=36)
    ax.text(
        0,
        1.02,
        f"{source_name} · {start_year} onward · one primary type per record · 2024 transition year · auto-coding unvalidated",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=9,
        color="#555555",
    )
    ax.set_xlabel("Publication year in PubMed")
    ax.set_ylabel("Review-labeled records")
    ax.set_xlim(start_year - 0.8, max(years) + 0.8)
    ax.set_xticks([year for year in years if year % 2 == 0])
    ax.grid(axis="y", color="#d9d9d9", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    handles, labels = ax.get_legend_handles_labels()
    # The bars are stacked in CHART_ORDER from bottom to top, so list the
    # topmost segment first to match the visual order of the stack.
    ax.legend(
        handles[::-1],
        labels[::-1],
        title="Primary review type",
        loc="upper left",
        bbox_to_anchor=(1.01, 1),
        frameon=False,
        fontsize=9,
        title_fontsize=10,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, bbox_inches="tight")
    svg_output = output.with_suffix(".svg")
    fig.savefig(svg_output, bbox_inches="tight")
    plt.close(fig)
    return svg_output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--detail-csv", type=Path, default=DEFAULT_DETAIL)
    parser.add_argument("--counts-csv", type=Path, default=DEFAULT_COUNTS)
    parser.add_argument("--chart", type=Path, default=DEFAULT_CHART)
    parser.add_argument(
        "--start-year", type=int, default=DEFAULT_START_YEAR,
        help="Earliest year to include in the chart and yearly counts (default: 2008).",
    )
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8"))
    records = [record for record in data["records"] if review_pool_record(record)]
    detail_rows: list[dict[str, str | int | bool]] = []
    year_counts: dict[int, Counter[str]] = defaultdict(Counter)
    meta_by_year: Counter[int] = Counter()
    no_year = 0
    for record in records:
        classification = classify(record)
        year_text = str(record.get("year") or "")
        year_match = re.search(r"\b(18|19|20)\d{2}\b", year_text)
        if not year_match:
            no_year += 1
            continue
        year = int(year_match.group(0))
        primary_type = str(classification["primary_type"])
        include_in_chart = year >= args.start_year
        if include_in_chart:
            year_counts[year][primary_type] += 1
            if classification["meta_analysis_flag"]:
                meta_by_year[year] += 1
        detail_rows.append(
            {
                "pmid": record.get("pmid", ""),
                "year": year,
                "included_in_chart": include_in_chart,
                "publication_date": record.get("publication_date", ""),
                "title": record.get("title", ""),
                "publication_types": "; ".join(record.get("publication_types", [])),
                "primary_review_type": primary_type,
                "classification_basis": classification["classification_basis"],
                "all_detected_review_signals": classification["all_detected_signals"],
                "meta_analysis_signal": classification["meta_analysis_flag"],
                "abstract_available": bool(record.get("abstract")),
            }
        )

    detail_fields = [
        "pmid",
        "year",
        "included_in_chart",
        "publication_date",
        "title",
        "publication_types",
        "primary_review_type",
        "classification_basis",
        "all_detected_review_signals",
        "meta_analysis_signal",
        "abstract_available",
    ]
    write_csv(args.detail_csv, detail_fields, detail_rows)

    count_rows = []
    for year in sorted(year_counts):
        row: dict[str, int] = {"year": year}
        row.update({category: year_counts[year][category] for category in CHART_ORDER})
        row["total_review_records"] = sum(year_counts[year].values())
        row["meta_analysis_signal"] = meta_by_year[year]
        count_rows.append(row)
    count_fields = ["year", *CHART_ORDER, "total_review_records", "meta_analysis_signal"]
    write_csv(args.counts_csv, count_fields, count_rows)

    plotted_records = sum(sum(counts.values()) for counts in year_counts.values())
    source_name = f"PubMed search; {plotted_records:,} review-labeled records"
    svg_chart = make_chart(dict(year_counts), args.chart, source_name, args.start_year)

    print(f"Input records: {len(data['records']):,}")
    print(f"Review-labeled records: {len(records):,}")
    print(f"Records with year: {len(detail_rows):,}; without usable year: {no_year}")
    print(f"Excluded before {args.start_year}: {sum(row['year'] < args.start_year for row in detail_rows):,}")
    print(f"Chart year range: {min(year_counts)}–{max(year_counts)}")
    print(f"Records with meta-analysis signal: {sum(meta_by_year.values()):,}")
    print(f"Auto-coding audit: {args.detail_csv}")
    print(f"Yearly counts: {args.counts_csv}")
    print(f"Chart: {args.chart}")
    print(f"Vector chart: {svg_chart}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
