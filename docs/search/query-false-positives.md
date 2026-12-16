# Query false positives: initial audit

## Confirmed irrelevant record

The record for [Laine et al. (2025), “Quality of counselling in intrapartum recovery in Finland”](https://pubmed.ncbi.nlm.nih.gov/40651224/) is flagged **exclude** in the [manual screening decisions file](../../search-results/manual-screening-decisions.csv). It matched the broad PubMed query through three incidental abstract terms:

- The population wildcard `child*` matched *childbirth*.
- The technology block matched *social media* in the sentence explaining that the survey was distributed through social media.
- The outcome block matched mothers’ reported *well-being* after childbirth.

The paper studies postpartum counselling among adult mothers; it does not study children's digital-media exposure or its effects. This illustrates how the query's broad AND-of-concept-blocks structure can combine unrelated mentions. The PubMed record also carries the publication types “Journal Article” and “Review,” although its title and methods describe a cross-sectional survey. That metadata label is why it was incorrectly coded as an unspecified review in the exploratory chart. The manual exclusion is recorded separately; the original PubMed search export is retained for auditability.

## Other candidates found by title/abstract scan

I scanned all **10,765** records and queued **2,193 unique candidates** for closer manual screening. The candidate CSV contains each title, abstract, PubMed link, trigger, and a review-status field. Its rules flag possible problems; they do not automatically exclude records.

The main candidate patterns are:

- **“Social network” may mean offline interpersonal or organizational ties.** There are 1,575 records with that phrase but no explicit digital-platform marker in the title or abstract. In records I read, examples include [young Barbadians describing social networks as facilitators or barriers to help-seeking](https://pubmed.ncbi.nlm.nih.gov/42553214/), [social networks buffering posttraumatic stress in Black youth](https://pubmed.ncbi.nlm.nih.gov/42615384/), [adolescents' offline friendship and co-rumination networks](https://pubmed.ncbi.nlm.nih.gov/42932159/), and [network analysis of youth-service organizations](https://pubmed.ncbi.nlm.nih.gov/43051638/). These titles and abstracts describe interpersonal or organizational networks, not digital-media exposure.
- **Social media may only be the recruitment channel.** There are 618 candidates whose title/abstract mentions social media in a survey or recruitment context, without an explicit media-use measure in the text. Examples include a perinatal help-seeking survey recruited through social-media advertisements ([PMID 26433622](https://pubmed.ncbi.nlm.nih.gov/26433622/)), a survey of women's help-seeking intentions ([PMID 28395200](https://pubmed.ncbi.nlm.nih.gov/28395200/)), and a survey on public knowledge of postpartum depression ([PMID 31276960](https://pubmed.ncbi.nlm.nih.gov/31276960/)). These need checking against the full abstract and, if uncertain, the full text.
- **The population wildcard may match childbirth-related language.** Thirty-six candidates also contain childbirth/perinatal terms without an explicit child or youth population term. This trigger overlaps with the other groups.

The candidate groups overlap, and some flagged records may prove relevant after closer inspection or full-text review. In particular, the lack of a digital term in an abstract is a reason to inspect a record, not proof that the full text lacks a digital-media exposure. These findings support reviewing the broad `social network*` term and distinguishing media use from media used only to recruit participants.

Files for systematic follow-up:

- [Candidate records with abstracts](../../search-results/pubmed/run-2026-12-15-verified/query-false-positive-candidates.csv)
- [Candidate-finder script](../../scripts/analysis/find_query_false_positive_candidates.py)
- [PubMed query structure](../../scripts/pubmed_queries.yaml)
