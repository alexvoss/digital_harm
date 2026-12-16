# Literature search scripts

## Layout

- PubMed search and query files remain at the scripts root because the search
  process page links to them.
- data/ builds and enriches the persistent screening dataset.
- analysis/ contains citation, review-type, and false-positive analyses.
- site/ contains utilities that update tags and publication-type metadata on
  Markdown pages.

No script directly imports or processes the original spreadsheet. The page
coding utility uses the reference.type value already stored in each Markdown
page; it originated in the seed spreadsheet and is not read from that file.

## PubMed batch search prototype

`pubmed_search.py` reads structured YAML, compiles each search from named
concept blocks, preserves the individual query results and raw NCBI responses,
then combines that source's results into a PMID-deduplicated file. This makes it
possible to finish and deduplicate one source before combining it with exports
from another database.

The search tool requires Python 3.10 or later and PyYAML. The review-type chart
script also requires Matplotlib. It does not require an API
key for ordinary use. NCBI asks clients to identify a contact email and limits
keyless use to three requests per second. Requests are serialized and delayed to
stay within that limit. A key can be supplied as `NCBI_API_KEY` for higher
permitted rates. See [NCBI's E-utilities usage guidance](https://eutilities.github.io/site/API_Key/usageandkey/).

Install the one dependency with:

```sh
python3 -m pip install -r scripts/requirements.txt
```

### 1. Define searches

Edit `pubmed_queries.yaml`. Each search has a stable `id`, a description, a
top-level Boolean operator, and named `concepts`. Terms inside a concept are
combined with that concept's operator (usually `OR`); concept blocks are then
combined with the search's operator (usually `AND`). Terms use `field: mesh` or
`field: tiab` for PubMed's MeSH and title/abstract fields. Set `phrase: true` for
multi-word terms. The script builds the PubMed syntax from this structure.

The supplied draft has population, technology/exposure, and outcome blocks for
the broad mental-health search, and separate population, device, school-setting,
and policy/restriction blocks for the school-policy search. These are starting
drafts, not a validated final search strategy.

Before finalizing the terms, compare retrieval against known relevant papers
from the seed list, inspect PubMed's query translation, and refine missing or
overly broad blocks. Do not add causal-method terms as a required block in the
main query: that could miss studies that bear on causation without describing
themselves with causal terminology.

### 2. Run the batch

From the project root, set the contact email required by NCBI and run:

```sh
export NCBI_EMAIL="your.email@example.org"
python3 scripts/pubmed_search.py \
  --queries scripts/pubmed_queries.yaml \
  --out search-results/pubmed/run-2026-12-15
```

To run only one named search, add `--query-id youth_digital_mental_health`.
Use `--limit 20` for a retrieval pilot; a limited run checks query behavior and
known-item retrieval, not final screening counts.

The output directory must not already exist. You can pass `--email` instead of
setting `NCBI_EMAIL`. For a small trial run, add `--limit 20`; the run log will
mark the results as limited. Remove that option to retrieve all matching
records. An optional `NCBI_API_KEY` environment variable is supported. PubMed
limits retrieval from one history set to 10,000 records; larger searches are
partitioned internally into five-year PubMed entry-date windows, without
adding date limits to the actual search. The script verifies that the combined
unique PMID count matches the unpartitioned ESearch count. It parses both
journal and PubMed Bookshelf records.

### 3. Review the output

- `run.json`: run date, total results per query, compiled and translated query,
  retrieval counts, and the within-source de-duplication method.
- `<query_id>.json`: records returned for that query, including the structured
  concept blocks and PubMed's query translation.
- `raw/<query_id>/`: original ESearch JSON and EFetch XML batches.
- `pubmed-deduplicated.json`: one record per PMID, with all matching query IDs.
- `pubmed-deduplicated.ris`: the same de-duplicated records in RIS for import
  into reference managers or other review tools.
- `cross-query-overlap.csv`: records found by more than one query in this
  PubMed run. These are expected query overlaps, not distinct papers to remove.

PubMed records are de-duplicated within this source by PMID. Cross-source
deduplication should happen later, using DOI or another stable identifier first
and a human-reviewed title/author/year match for records without matching IDs.
Keep this source's raw result files and run log as part of the search audit
trail. The script retrieves citation metadata and abstracts; it does not fetch
full text.

If saved raw E-utilities responses need reparsing after a parser correction,
`rebuild_pubmed_run.py` reconstructs the JSON and RIS outputs locally without
making API requests:

```sh
python3 scripts/rebuild_pubmed_run.py \
  --run-dir search-results/pubmed/run-2026-12-15-verified \
  --queries scripts/pubmed_queries.yaml \
  --query-id youth_digital_mental_health
```

## First-pass publication-type coding

`code_publication_types.py` assigns one hierarchical `publication/...` tag to
each Markdown reference page in `docs/reading/` or `docs/inbox/`. It normalizes
the existing `reference.type` metadata and uses obvious venue information when
that field is blank. The tag mappings and their limits are documented in
[`docs/coding.md`](../docs/coding.md). It does not infer peer-review status,
study quality, priority, or evidence role. Run it from the project root with:

```sh
python3 scripts/site/code_publication_types.py docs/reading
python3 scripts/site/code_publication_types.py docs/inbox \
  --report search-results/publication-type-coding-inbox.csv
```

Each run writes a CSV audit of the source type and assigned category. Manually
review `publication/unclear` and mixed-type cases before treating the labels as
final.

## Exploratory review-type trend chart

`analyze_review_types_over_time.py` selects records with PubMed review-related
publication types, assigns one provisional primary review type from metadata
and title/abstract phrases, and writes a record-level audit CSV, yearly counts,
and PNG/SVG stacked bar charts. Each record appears in one primary category in
the chart; meta-analysis is retained as a separate overlapping flag in the
CSV. The classification is automated and unvalidated, so inspect the audit
file before using the counts as results.

Run from the project root:

```sh
python3 scripts/analysis/analyze_review_types_over_time.py
```

The default input is the complete PubMed export in
`search-results/pubmed/run-2026-12-15-verified/`. Options allow alternate input
and output paths; see `--help`.
