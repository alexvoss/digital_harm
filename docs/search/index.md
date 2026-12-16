# Search process

This page documents the literature search process. 

Before running database searches, agree a short set of review questions and record the scope. The questions should cover:

- What changes in youth mental health and well-being have been observed, where, and over what periods?
- What evidence connects digital media and particular platform features or practices with those outcomes?
- What causal explanations and alternative or interacting explanations have been proposed?
- What evidence bears on school phone restrictions, social-media age limits, and other interventions?
- How do children’s rights, participation, welfare, and precaution inform decisions when evidence is incomplete?



## Sources

Queries were generated iteratively for the following databases covering contributions from different disciplines. This topic spans health, psychology, education, computing, communication, social science, and children’s rights; no single database will cover it adequately.

- [x] [PubMed](https://pubmed.ncbi.nlm.nih.gov/about/) for biomedical, public-health, behavioral-science, and life-sciences literature. PubMed is freely searchable; access to full text varies.

- [ ] [APA PsycINFO](https://www.apa.org/pubs/databases/psycinfo/index.aspx) for psychology and behavioral and social sciences, including journal articles, books, chapters, and dissertations. It usually requires institutional or paid access.

- [ ] [ERIC](https://ies.ed.gov/use-work/education-research-database-eric) for education research and information, including journal and non-journal literature; it is freely searchable and includes some full text.

- [ ] [ACM Guide to the Computing Literature](https://dl.acm.org/) for computing and information technology research, including human-computer interaction and work on platform design, algorithms, and digital use. It is especially useful for mechanisms and design questions, but will not substitute for health and social-science databases.

- [ ] **Scopus and Web of Science**, if both are available through a collaborating institution, for broad multidisciplinary coverage and cited-reference searching. Similar reviews often use both. If access permits only one, use that one and supplement citation chasing with Google Scholar or OpenAlex; document the choice and search date.

## Concept definition

To bootstrap the concept definitions, we drew on an existing spreadsheet with publications included in the 2025 report XXX and additional references from our own prior work.

After an initial iterative phase, we identified the following concepts as relevant:

### 1. Clarify the review questions and boundaries

Define the population, technologies and exposures, outcomes, settings, publication types, date range, and languages to be included. Keep the scope broad enough to capture relevant evidence beyond individual-level statistical associations, including qualitative research, natural experiments, intervention evaluations, cross-national and trend studies, children’s accounts, policy analysis, and rights-based scholarship.

## Exclusion criteria

Only papers published in 2008 or later were included since there was no widespread use of social media or precursor technologies before this point. Many features of modern social media systems such as algorithmic feeds were not present in the early versions of the systems. 

Neither did children have smartphones. Apple's iPhone was released on June 29, 2007 and Android was released in 2008 with the formation of the Open Handset Alliance.

## Misc

The section also includes a proposed [analysis of output types over time and citations to *The Anxious Generation*](outputs-over-time.md).

An initial [query false-positive audit](query-false-positives.md) records a confirmed irrelevant hit and candidate patterns found in titles and abstracts.

This project began with an original spreadsheet of references, which served as a **seed set** for orienting the review and identifying papers, authors, and concepts. The publications now in `../inbox/` have since been reviewed for relevance and are tagged `screening/include-first-round`; retain them as an inclusion set for the first round of manual review. The spreadsheet is not a complete or systematic search of the literature, and a reference appearing there alone does not establish relevance or quality.

The literature review should now expand from that seed through a documented search process. The aim is to find and assess evidence relevant to the discussion paper’s framing: whether a focus on proving or disproving population-level causation obscures other useful evidence and reasoning about children’s digital media, welfare, rights, and policy.

### 2. Build a keyword-search list

Distil the spreadsheet and the papers already identified into a documented list of search concepts and synonyms. Develop searches by combining terms from concept groups rather than relying on one long phrase. Initial groups might include:

- **Population:** child*, adolescen*, teen*, youth, young people
- **Technology and exposure:** social media, smartphone*, mobile phone*, digital media, screen time, platform*, algorithm*, recommender system*, online interaction
- **Outcomes:** mental health, well-being, depression, anxiety, self-harm, suicide, sleep, attention, social connection, learning
- **Causation and design:** causal, effect*, longitudinal, within-person, experiment*, natural experiment, quasi-experiment, difference-in-differences, cross-national, trend*
- **Alternative and interacting factors:** sleep, social isolation, bullying, academic pressure, economic insecurity, family context, autonomy, independent activity, play
- **Policy and normative reasoning:** school phone polic*, phone ban*, age limit*, age assurance, children’s rights, best interests, precautionary principle, child welfare
- **Litigation and accountability:** social media litigation, youth mental health lawsuit*, platform liability, product design, product liability, negligence, consumer protection, failure to warn, public nuisance, discovery, internal documents, settlement, verdict, appeal

These are starting concepts, not a final search string. Build named concept blocks in the structured YAML query file in `../../scripts/`, usually OR-ing synonyms within a block and AND-ing the blocks needed for one question. Test each query against known relevant papers, record useful indexing terms, and refine it when it retrieves irrelevant results or misses known sources. This is an identifier-membership check, not a search through the first 20 records: resolve in-scope seed papers to PubMed IDs, then intersect the candidate query with a batch of IDs, for example `(candidate query) AND (12345678[pmid] OR 23456789[pmid])`. If an item has no PMID, search its DOI or title in PubMed first; only PubMed-indexed, in-scope records can test this query. Use only seeds that fit that particular query's scope; the inbox spans several strands and includes reports and other items that are not PubMed records. Keep distinct searches for different evidence questions where a single query becomes unwieldy.


### PubMed exclusion terms and rationale

Both searches in [scripts/pubmed_queries.yaml](../../scripts/pubmed_queries.yaml) use the same population concept: child and adolescent MeSH terms, plus child*, adolescen*, teen*, youth, young people, student*, and pupil*. Student/pupil terms improve retrieval of school research that does not state ages in the title or abstract; they may also retrieve university populations, which screening must check against the age and setting criteria. Both searches apply a title/abstract NOT block for perinatal and maternal-health topics and for physiological radiofrequency/electromagnetic-field research. These categories were judged outside the paper's scope during review of anchor-citing records. The EMF exclusion uses specific field, radiofrequency, and radiation phrases; it does not exclude general mentions of mobile phones, screens, or digital-media exposure.

We tested broader exclusions for telehealth, health apps, eHealth, and online interventions. Those terms were rejected because they can remove papers about young people's ordinary social-media or digital-media use when treatment options are mentioned secondarily; [Glover and Fritsch (2018)](https://pubmed.ncbi.nlm.nih.gov/29502744/) was retained for its review of social-media use and youth anxiety. Ed-tech is also retained: [Presta et al. (2024)](https://pubmed.ncbi.nlm.nih.gov/39584889/) reviews children's digital-device exposure and health, with e-learning discussed as a context. School technology therefore remains within scope.

Both PubMed query definitions now use a publication-date range beginning in 2008 (2008:3000[dp]), following the project’s chosen lower bound for this literature review. In the existing export, this cutoff would remove 250 of 10,765 records, including 24 of 1,102 PubMed review-labeled records. PubMed documents this date-range syntax in its [search help](https://pubmed.ncbi.nlm.nih.gov/help/). The exclusions operate on title/abstract fields and may still filter a relevant record that mentions an excluded topic in passing. Keep raw exports and review the effect of these terms before treating the query as final. The search was not rerun as part of this query-definition change.

**Supplementary sources, depending on access**

- A communication and media database, such as [Communication & Mass Media Complete](https://www.ebsco.com/products/research-databases/communication-mass-media-complete), for media use, social platforms, and communication research.
- A social-science or social-work database, such as Sociological Abstracts or Applied Social Sciences Index and Abstracts (ASSIA), for social context, family, inequality, welfare, and policy.
- [Google Scholar](https://scholar.google.com/) as a broad discovery and citation-chasing aid. Its coverage and ranking are less transparent, so log the date and use it to supplement, not replace, reproducible database searches.
- **Plain web search** (for example, Google or Bing) to find reports and other grey literature that may not be indexed in bibliographic databases: government and public-health publications, regulator and parliamentary reports, NGO and children’s-rights materials, technical reports, and evaluations published outside journals. Search targeted domains and agencies as well as broader phrases. Treat results as discovery leads: verify the source, date, authorship, methods, and document itself; distinguish evidence reports from advocacy or commentary; and record the exact query, engine, date, screening limits, and relevant URLs. Because rankings and results change, web searching is supplementary and should be reported transparently rather than presented as exhaustive.
- [OpenAlex](https://openalex.org/) as an open bibliographic and citation-discovery tool, particularly if subscription citation indexes are unavailable.
- Dissertations and grey literature, including [ProQuest Dissertations & Theses](https://about.proquest.com/en/products-services/pqdtglobal/) where available, relevant government and public-health agency sites, and children’s rights organizations. Search these separately and label publication type and source.
- **Legal materials:** search a legal research database available to the team (for example, Westlaw or LexisNexis) and official court-docket and government sources. Search legislation, complaints, court orders, verdicts, judgments, settlements, and appeals separately from empirical studies. Record jurisdiction, case name and number, document type, date, procedural status, and whether the item states an allegation, a court’s legal ruling, or a factual finding. Use news coverage as a discovery aid and cross-check procedural claims against court records where available.

Confirm which databases the project team or collaborating institution can access before finalizing the search plan. Prioritize the core set that is available, and record any substitutions or unavailable sources as limitations. Search each database using its own syntax and subject headings where available; adapt, rather than mechanically copy, the keyword strategy.

For every search, save the database or source, date, exact search string, filters, and number of records retrieved (or, for web searches, the number of results screened and the stopping rule). Export results where possible and maintain a master record with duplicates identified. Avoid applying narrow filters prematurely if they could exclude qualitative, policy, or interdisciplinary work.

### API access and managing duplicate records

Some of the planned sources support programmatic searching or metadata retrieval, which may help make searches repeatable and reduce manual record handling:

- **PubMed:** NCBI's open [E-utilities API](https://ncbi.nlm.nih.gov/home/develop/api/) supports searching and retrieving PubMed records. It has request limits, and some features of the web interface require separate API functions or may not be available in the same form.
- **ERIC:** ERIC provides a [search API](https://api.ies.ed.gov/eric/) for its education research records.
- **OpenAlex:** its [API](https://help.openalex.org/api/) provides scholarly metadata and citation links. It is useful for supplementary discovery and citation chasing, but should not be treated as a replacement for subject-specific database searches.
- **Scopus and Web of Science:** both offer APIs, but use depends on credentials and institutional entitlements. Scopus API access is through [Elsevier's developer portal](https://dev.elsevier.com/); Web of Science access and citation features depend on the [Clarivate API plan](https://developer.clarivate.com/apis/wos-starter).
- **EBSCO-hosted resources:** EBSCO offers [Search and Discovery APIs](https://developer.ebsco.com/), but access depends on institutional products, credentials, and configuration. This may matter if PsycINFO or communication/social-science databases are accessed through EBSCO.
- **Google Scholar:** Google does not provide an official public API for Scholar. Use its web interface for supplementary discovery and citation chasing, and document the queries and screening process rather than relying on third-party scrapers.
- **ACM Digital Library:** no general public search API suitable for this review was confirmed. Plan to search through its interface and export records where available.

PubMed and OpenAlex therefore offer a promising open starting point for structured searches and citation discovery. We should still preserve each query, run date, source, result count, and original export: an API result set is not automatically a complete or reproducible search unless those details are recorded.

The project can also use Git-managed Markdown pages as its canonical paper records, with PDFs stored separately. A small PubMed search prototype in `scripts/pubmed_search.py` runs multiple queries against one source, preserves query-level API responses and search metadata, and de-duplicates PubMed records by PMID before producing JSON and RIS outputs. Its setup and usage are documented in `scripts/README.md`. This source-by-source workflow leaves cross-source deduplication for a later stage, where DOI or another stable identifier can be used first and ambiguous title/author/year matches can be reviewed by a person.

Zotero remains an optional shared reference-management and de-duplication tool. It can import batch exports such as **RIS and BibTeX**, alongside other formats; Zotero recommends batch export for large database searches. Its **Duplicate Items** view identifies likely matches using titles, DOIs, ISBNs, publication years, and author/creator information, and lets the user merge records while retaining their collections and tags ([Zotero: Adding Items](https://www.zotero.org/support/adding_items_to_zotero); [Duplicate Detection](https://www.zotero.org/support/duplicate_detection)). Matching depends on metadata and needs human review. Zotero detects duplicates within a library, so records from all sources would need to be imported into the same library for cross-source deduplication. If we use it, keep source-specific exports and the search log as the audit trail, and decide explicitly whether Zotero or the Git-managed pages are the authoritative record.

### 4. Follow citations backward and forward

Use the seed spreadsheet and newly located papers to conduct citation searching:

- **Backward searching:** inspect the reference lists of relevant papers and reports to find earlier studies, measures, reviews, and theoretical sources.
- **Forward searching:** use citation indexes to find later work that cites key seed papers, including replications, critiques, reanalyses, and new methods.

Prioritize papers that are central to the competing causal claims, major reviews, influential datasets, studies using stronger or less common designs, and papers representing materially different explanations. Record which seed paper led to each added source and whether it came from backward or forward citation searching. Repeat citation searching on newly included high-relevance sources until it stops producing substantial new material.

### 5. Triage abstracts, screen, document, and code

De-duplicate each source's results first, then resolve cross-source duplicates. Preserve the inbox inclusion set as already screened in. Once a full source result set has been retrieved, an automated first-pass filter can analyze titles and abstracts against the project's stated relevance criteria to reduce the number needing immediate manual attention. Use the filter to assign transparent provisional categories such as **likely relevant**, **uncertain**, and **likely not relevant**, with a brief reason tied to the criteria; retain the original records and all decisions.

Do not let the filter exclude the reviewed inbox references. Before relying on automated exclusions for newly retrieved records, manually review a sample of records it proposes to exclude, including borderline cases across the search strands. Compare those decisions with the filter, revise the criteria or prompt where it misses relevant papers, and document the method and error checks. Until its performance is adequate for the review's needs, send uncertain records and the checked sample to manual review rather than treating the automated category as a final exclusion. Then assess potentially relevant full texts and record full-text exclusion reasons.

Apply the project’s [coding frame](../coding.md) to included sources, distinguishing the question asked, exposure and outcome measures, population, design, causal assumptions, findings, limitations, and relevance to policy or rights reasoning. Keep automated triage labels separate from the substantive coding tags: an abstract-level relevance estimate is not a judgment about a paper's quality or evidentiary contribution.

Keep the search log and screening decisions with the project so that the route from the spreadsheet seed to the final evidence set can be reviewed and updated.

### 6. Consider expert review if a suitable partner is available

An expert review could improve the search by identifying missing disciplines, databases, search terms, and important sources, and by challenging assumptions in the emerging evidence map. This stage depends on finding a collaborating partner with appropriate expertise. Ideally, the partner would have relevant subject or methodological expertise and be able to review the proposed scope and search strategy before searches are treated as complete.

If a collaborator is found, record their role, the materials they reviewed, and any changes made in response. If no suitable partner is available, proceed with the documented search and identify expert review as a limitation rather than implying that it occurred.

## Comparison with similar reviews

The proposed strategy broadly matches how recent reviews have searched this interdisciplinary field, while their methods also point to a few additions and refinements:

- An umbrella review of adolescent social-media and mental-health reviews searched **PubMed, PsycINFO, Web of Science, and Scopus**. This supports keeping all four disciplines and citation-index sources in the core search where access permits. It also used grouped population, technology, outcome, and review-type terms, and repeated its searches later to update the evidence base. [Review: Social media use and adolescent mental health—an umbrella review and power analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC13668480/)
- A scoping-review protocol on adolescent social media and well-being specified a wider health and social-science set: **CINAHL, MEDLINE, Embase, PsycINFO, Sociological Abstracts, Social Services Abstracts, ERIC, and review/intervention resources**. That breadth is a useful model if we want to find evidence about welfare, social context, and interventions, rather than only mental-health outcomes. [Protocol](https://pmc.ncbi.nlm.nih.gov/articles/PMC7045249/)
- A review of social-media-based mental-health interventions included **Embase, CENTRAL, IEEE Xplore, ACM Digital Library, ClinicalTrials.gov**, as well as health, psychology, and citation databases. This shows why ACM and computing sources matter for technology-mediated interventions, and why trial registers are useful when our question is specifically about interventions. [Scoping review of social-media-based interventions](https://pmc.ncbi.nlm.nih.gov/articles/PMC9530477/)
- The school-phone-ban scoping review by Campbell and colleagues searched **Web of Science, APA PsycINFO, A+ Education, ERIC, ProQuest Education, dissertations, and a social-science database**. The authors report consulting an academic librarian and snowballing reviews and included papers. This is a close model for the school-policy stream. [Campbell et al. (2024)](../inbox/campbell-2024-mobile-phone-bans-schools-scoping-review.md)
- The WHO Regional Office for Europe’s 2025 evidence review searched **PubMed, PsycNet, and Google Scholar**, using separate population, technology, and outcome term groups, and treated policy mapping as a related but distinct exercise. Its questions also cover pathways, moderators, risks, benefits, and proposed interventions. [WHO evidence review methodology](../inbox/who-europe-2025-digital-determinants-youth-mental-health-policy-brief.md)
- For the children’s-rights strand, the LSE Digital Futures for Children Centre maintains a curated, searchable [Global Research Database](https://www.digital-futures-for-children.net/our-work/research-database) covering children’s digital rights, mental health, education, safety, privacy, inequalities, and related themes. This is a useful discovery and coverage check, though it should complement rather than replace searches of bibliographic databases.

### What this comparison suggests for our plan

Keep the proposed core of **PubMed, PsycINFO, ERIC, ACM Digital Library, and Scopus and Web of Science where access permits**. If only one citation index is available, use it and state that limitation. The Schønning et al. protocol helped shape this plan: it treats the topic as interdisciplinary, searching across health, psychology, education, and social-science sources, and groups terms around population, social-media exposure, and mental health or well-being.[^schonning-protocol] Make the search explicitly multi-strand rather than forcing every question into one query:

1. **Digital media and youth outcomes:** population + technology/exposure + outcome terms; use PubMed, PsycINFO, and Scopus or Web of Science. Consider adding **Embase** if accessible, particularly for health and intervention studies.
2. **School phone policies and educational outcomes:** phone/device + school/classroom + policy/restriction + learning, attention, well-being, or bullying terms; use ERIC, PsycINFO, and Scopus or Web of Science, with A+ Education or equivalent and ProQuest education/dissertation sources if available.
3. **Rights, child welfare, policy, and lived experience:** search social-science and social-work indexes such as Sociological Abstracts and Social Services Abstracts, plus targeted policy and children’s-rights sources, including the LSE database above. Record policy-document searching separately from empirical-study searching.
4. **Interventions:** if intervention effectiveness is a review question, add **Cochrane CENTRAL** and relevant trial registers, and include Embase where available. This is a targeted expansion, not a requirement for every search strand.
5. **Litigation and platform accountability:** search legal databases and court or government records using the litigation terms above. Follow major proceedings through subsequent rulings and appeals, and keep this legal search log distinct from searches for empirical studies.

For each strand, record its own search string, sources, dates, and eligibility rules. Consider having an information specialist or librarian review the draft strategy; the school-phone review’s librarian consultation is a practical precedent. For a formal scoping or systematic review, use a protocol and an appropriate reporting guide, and keep the search history and screening counts so the process can be reproduced.

## Synthesizing non-RCT and heterogeneous evidence

Greenhalgh, Thorne, and Malterud distinguish review methods by the questions they serve, rather than treating systematic reviews as universally superior. A focused systematic review uses predetermined procedures to search, screen, appraise, and summarize a bounded body of evidence. Interpretive or narrative synthesis can clarify concepts, critique assumptions, and make sense of a more complex literature. They argue the forms can complement one another; “systematic” describes a method, not a guarantee of quality.[^greenhalgh-hierarchy]

Ogilvie and colleagues develop the “dry stone wall” approach for population-health interventions. Their formulation is especially relevant where randomized controlled trials are absent or impractical and studies differ in design, setting, outcome, and intervention. It keeps effect estimation in view while adding evidence about context and mechanisms (“explanation”). It asks reviewers to:

- assess each study for its contribution, credibility, limitations, and context;
- look for patterns across different types of evidence, including quantitative, qualitative, mixed-method, natural-experimental, and policy sources;
- consider the intervention’s function—what it changes or enables—rather than requiring identical intervention forms;
- use inference to the best explanation and cumulative theory testing, rather than relying only on binary hypothesis tests;
- retain divergent or unexpected findings as clues about context, mechanisms, and limits to generalisation.

This is a proposal for pragmatic pluralism, not a claim that evidence types have equal strength or that less controlled studies should be accepted uncritically. Quantitative causal estimates remain valuable; the proposal is to enlarge their interpretation through other credible evidence. [Ogilvie et al. (2020)](../inbox/ogilvie-2020-evidence-population-health-intervention-dry-stone-wall.md); [Greenhalgh (2025)](../inbox/greenhalgh-2025-systematic-reviews-non-rct-evidence-dry-stone-walls.md).

[^greenhalgh-hierarchy]: Greenhalgh, T., Thorne, S., & Malterud, K. (2018). Time to challenge the spurious hierarchy of systematic over narrative reviews? *European Journal of Clinical Investigation, 48*(6), e12931. https://doi.org/10.1111/eci.12931. [Open-access full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC6001568/).


## Search log template

### Initial PubMed pilot — 15 December 2026

The `youth_digital_mental_health` draft in `scripts/pubmed_queries.yaml` was run once through NCBI E-utilities. PubMed reported **10,399** matches; this pilot retrieved only the first **20** records. The translated query and raw API responses are saved locally under `search-results/pubmed/pilot-2026-12-15/` (`run.json` records the count and marks retrieval as limited). The sample includes plainly peripheral records, including research using smartphone imagery for oral-health diagnostics. This illustrates the need for a transparent first-pass triage after retrieval; it is not, by itself, a reason to narrow the search. The 20-record sample cannot establish whether known relevant papers elsewhere in the result set are retrieved, and it is not a complete search or a screening sample.

| Date | Database or source | Search string / citation seed | Filters | Results | Screening or follow-up notes |
|---|---|---|---|---:|---|
| 2026-12-15 | PubMed E-utilities | `youth_digital_mental_health` in `scripts/pubmed_queries.yaml`; exact compiled query and PubMed translation in the local `run.json` | No date or publication filters; pilot capped at 20 fetched records | 10,399 matched; 20 retrieved | Draft query; review precision and known-item retrieval before a full run |

### Known-item check against the inbox

The draft query was also intersected with PubMed identifiers resolved from the 42 Markdown reference pages in `../inbox/`. Of these pages, 24 had a unique PubMed PMID; 10 of those PMIDs matched `youth_digital_mental_health`. The identifier intersection is recorded in [`inbox-seed-check.json`](../../search-results/pubmed/pilot-2026-12-15/inbox-seed-check.json). This is a retrieval check, not a recall estimate: the inbox deliberately includes reports, policy papers, books, methods papers, and other strands outside this particular query.

The result identified a clear candidate gap: Orben and Przybylski's (2019) paper, *The association between adolescent well-being and digital technology use*, has a PMID but was not retrieved. The query included “digital media” and “social media” but not “digital technology,” which appears in the paper's title. We added `digital technolog*` to the exposure block and reran the inbox check; the paper is now retrieved, and the matched PMID count increased from 10 to 11 of 24. The updated check is in [`inbox-seed-check-updated.json`](../../search-results/pubmed/pilot-2026-12-15/inbox-seed-check-updated.json). Other misses need scope review before being treated as gaps; for example, some concern adult samples, general mental-health trends, developmental outcomes, or methods rather than youth digital-media mental-health associations.

For a provisional known-item recall estimate, I restricted the inbox PMIDs to the **12 scholarly journal articles or reviews judged in scope for this youth digital-media and mental-health/well-being query**. After adding `life satisfaction` to the outcome block and rerunning the check, the query retrieves all 12: **12/12 = 100% known-item recall**. This is a small, selected known-item test—not a reliable estimate of recall for all relevant PubMed literature. The other 12 of the 24 inbox PMIDs were excluded from this query-specific denominator because they are out of scope by population, exposure, outcome, or publication role. The added term recovers Orben et al. (2022), *Windows of developmental sensitivity to social media*, whose longitudinal study of people aged 10–21 examines social media use and life satisfaction. [The PubMed record](https://pubmed.ncbi.nlm.nih.gov/35347142/) and [open article](https://www.nature.com/articles/s41467-022-29296-3) document the study.

We also compared the current query against all 397 reference pages in `../reading/`. PubMed URL, DOI, and exact-title resolution produced 60 unique PubMed PMIDs; 5 matched the current query. A small number of pages duplicate the same paper. Many reading items either did not resolve to PubMed or are outside this query's scope, so the 5/60 figure is not a recall estimate. It shows that the query and this large, interdisciplinary reading collection answer different selection questions. The [current record-level output](../../search-results/pubmed/pilot-2026-12-15/reading-seed-check-life-satisfaction.json) reuses the earlier PMID resolutions; the [first report](../../search-results/pubmed/pilot-2026-12-15/reading-seed-check.json) documents the resolution process.

| Date | Database or source | Search string / citation seed | Filters | Results | Screening or follow-up notes |
|---|---|---|---|---:|---|
| 2026-12-15 | PubMed E-utilities | `youth_digital_mental_health` in `../../scripts/pubmed_queries.yaml`, including `digital technolog*` and `life satisfaction` | No publication-date limits in the search; API retrieval partitioned internally by PubMed entry date to respect its 10,000-record retrieval ceiling | 10,765 matched; 10,765 unique PMIDs retrieved; 10,597 have abstracts | Complete response set saved in [`run-2026-12-15-verified/`](../../search-results/pubmed/run-2026-12-15-verified/); includes 17 PubMed Bookshelf records; partition counts sum to PubMed's base count; ready for abstract screening |

For plain web searches, also record the search engine, targeted domains or organizations, how many result pages or results were screened, and why screening stopped. Save the document URL and access date for each included report.

## Current status

- **Seeds:** original references spreadsheet and the inbox papers tagged `screening/include-first-round` after relevance review.
- **Query prototype:** `scripts/pubmed_search.py` compiles named concept blocks from `scripts/pubmed_queries.yaml`, saves raw PubMed responses, and deduplicates within PubMed by PMID.
- **Pilot:** one 20-record PubMed sample returned 10,399 matches; it shows that an abstract-triage step will be useful, but is too small to establish recall.
- **Known-item check:** the current query matches 12 of 12 selected in-scope scholarly seeds in the inbox. This is 100% known-item recall on that small set, not a population recall estimate. Against the 60 resolved PMIDs in the full reading set, it matches 5; that set is not screened for this query's subject scope, so the ratio is not recall.
- **Next:** assess additional in-scope misses in the reading-set report and develop an auditable abstract-triage method for the complete PubMed result set.
- **Then:** run and log source-specific searches; deduplicate within each source before combining sources, and follow citations backward and forward.
- **Potential additional step:** expert review, dependent on locating an appropriate collaborating partner.

[^schonning-protocol]: Schønning, V., Aarø, L. E., & Skogen, J. C. (2020). Central themes, core concepts and knowledge gaps concerning social media use, and mental health and well-being among adolescents: A protocol of a scoping review of published literature. *BMJ Open, 10*(1), e031105. https://doi.org/10.1136/bmjopen-2019-031105. [PubMed record](https://pubmed.ncbi.nlm.nih.gov/31992603/).

A [citation-pattern analysis](review-citation-signals.md) tests recurring references as an automated relevance signal and records title/abstract flags for possible population false positives.
