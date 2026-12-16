# Outputs over time and *The Anxious Generation*

## Question

Has the distribution of publication and research-output types about young people, digital media, and well-being changed over time? In particular, did the mix of outputs or methods shift after Jonathan Haidt’s *The Anxious Generation* appeared, and does it differ between work that cites the book and work that does not?

This analysis can help us see whether the public debate and research agenda changed, and whether different kinds of evidence became more or less visible. A temporal change or citation association would not, by itself, establish that the book caused the change.

## Exploratory picture

This first-pass chart uses the current PubMed export and plots records from 2008 onward. The script assigns each review-labeled record one exclusive primary type using PubMed labels and title/abstract phrases; it preserves a separate meta-analysis flag because that method can overlap with review forms. The classification has not been manually validated. The 25 records dated before 2008 are omitted from the chart and yearly counts but remain in the record-level audit CSV, marked `included_in_chart=false`.

![Stacked bar chart of PubMed review-labeled records by year and auto-coded primary review type](../assets/review-types-by-year.png)

The [record-level audit CSV](../../search-results/pubmed/run-2026-12-15-verified/review-type-auto-coding.csv) shows the signals and basis for each assignment. The [yearly counts CSV](../../search-results/pubmed/run-2026-12-15-verified/review-type-counts-by-year.csv) contains the plotted values. The script is [analyze_review_types_over_time.py](../../scripts/analysis/analyze_review_types_over_time.py).

This is an unfiltered search-result chart, so a broad-query false positive can appear among the PubMed-labeled reviews. The [initial false-positive audit](query-false-positives.md) records one such paper as excluded and lists other candidate patterns for manual checking.

To inspect the recent increase more closely, open the two year-level detail boxes containing the full [2025 and 2026 review-record lists](review-records-by-year.md). Each citation is followed by PubMed and OpenAlex links and its current auto-coding, making the coding visible across the whole year at once. The separately added [Cantor et al. (2026) Research Letter](../inbox/cantor-etal-2026-prevalence-problematic-media-use-patterns-us-adolescents-young-adults.md) is in the inbox; it is not a review and therefore does not appear in these chart lists.

Under this provisional rule set, among the **1,088** records plotted from 2008 onward, **415** fall into “Other / unspecified review,” compared with **348** systematic reviews, **154** scoping reviews, and **93** narrative reviews. These are automatic assignments, not manually verified review types; the large unspecified group and the phrase-based matches should be checked before interpreting trends.

## Time periods

The publisher dates *The Anxious Generation* to **March 26, 2024**.[^book-date] Use publication date rather than database entry date, and treat 2024 as a transition year rather than assigning all of it to either the pre- or post-publication period.

For a first comparison, report:

- **Pre-publication baseline:** complete years through 2023.
- **Transition year:** 2024, with outputs before and after March 26 separated where publication dates permit.
- **Post-publication:** 2025 onward. Mark 2026 as a partial year because the current search export was retrieved on December 15, 2026.

Also plot annual counts across the full available period. This will show whether a sharp pre/post split hides a gradual trend or an earlier shift.

## Citation groups

Within the post-publication period, use two primary groups:

1. **Cites the book:** a verified reference-list citation to *The Anxious Generation*, including citation variants or editions that can be resolved confidently.
2. **No citation located:** no verified reference-list citation appears in the sources searched. Treat this as provisional, since citation databases and reference lists can be incomplete.

Do not assume that a textual mention without a formal citation is a common third group. For scholarly papers, it would be unusual enough to verify case by case: check for a citation-matching failure, an omitted or inaccessible reference list, or an output format that does not use formal references. Record verified mention-only cases as exceptions and describe them separately if they prove numerous enough to matter. This may be more relevant for reports, journalism, or commentary, whose citation conventions differ from research papers. A search of abstracts alone cannot establish that a work does not mention the book.

Pre-publication work is the baseline; it cannot ordinarily cite a book that had not yet appeared. A pre-publication citation should be checked for advance publication, a pre-release copy, or a mistaken match. A citation is evidence that an author refers to the book, not proof that the book changed the author's view or study design.

Use OpenAlex and other available citation metadata to find candidate references, then verify book matches against the cited title, author, and edition. Record the source, date, and matching rule. Citation coverage for books and non-journal outputs may be incomplete, so manually check a sample of citing and apparently non-citing records. Keep citations to Haidt’s earlier papers separate from citations to the book.

## What counts as an output type?

Do not treat PubMed's publication-type labels as mutually exclusive categories. A journal article can also be labeled a review, a randomized controlled trial, or a research-support type. For the analysis, code separate dimensions:

- **Publication form:** journal article, report, book or chapter, editorial/commentary, news item, protocol, and other source types.
- **Review form:** systematic, scoping, rapid, umbrella, realist, qualitative synthesis, mapping, narrative, critical, integrative, or unspecified review; use the [coding frame](../coding.md) and assign from the title/abstract when explicit, checking full text where necessary.
- **Study design or evidence approach:** randomized trial, nonrandomized intervention, observational design, qualitative or mixed-methods research, and other clearly identified approaches.
- **Evidence role:** for example, population trend, causal estimate, mechanism, lived experience, policy evaluation, or rights analysis.

An output can receive several tags across these dimensions. For each dimension, report both raw counts and the share of records in the relevant period or citation group. Avoid summing overlapping PubMed labels as though they represented separate documents.

## Analysis plan

1. Use the same topic and eligibility rules across periods. Document the search date, databases, query versions, and any changes to database coverage.
2. Deduplicate records within and across sources before calculating output counts.
3. Apply the same publication-form, review-form, and design coding rules to pre- and post-publication records. Preserve uncertain or unspecified labels instead of forcing a category.
4. Compare annual counts and within-year proportions. Include denominators, since the overall volume of indexed literature can change over time.
5. Within the post-publication period, compare verified book-citing works with works for which no citation was located. Account for citation lag by comparing equivalent follow-up windows where possible; recent publications have had less time to accumulate citations. Review any verified mention-only cases separately rather than assuming they form a substantial comparison group.
6. Inspect changes in the types of evidence and arguments, not only counts. A rise in commentaries, policy reports, or reviews may indicate a change in public or scholarly attention without showing a change in primary research methods.

## Limits on interpretation

The current 10,765-record search is a PubMed dataset, so it will not represent books, journalism, government reports, or all social-science and education outputs. The broader comparison requires consistent searches across the selected databases and grey-literature sources. Search indexing and terminology may also change over time. Finally, shifts after March 2024 could reflect other events—including policy debates, litigation, platform changes, and earlier trends—not the book alone.

[^book-date]: Penguin Random House. (n.d.). *The Anxious Generation* by Jonathan Haidt. Retrieved December 16, 2026, from https://www.penguinrandomhouse.com/books/729231/the-anxious-generation-by-jonathan-haidt/ (publisher lists March 26, 2024, as the publication date).

The project’s local page for the book is [Haidt’s *The Anxious Generation*](../reading/haidt-2024-the-anxious-generation-how-the-great-rewiring-of-childhood-is-causing-an.md).
