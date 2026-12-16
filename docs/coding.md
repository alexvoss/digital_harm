# Coding frame

## Quality

What does strike me is that at least some papers rely on citations of a single study to support a point. For example, in "The great rewiring, unplugged", Odgers cites a single study and the claim she makes in her piece does not appear in the abstract of that paper. 

Following this, she cites 4 meta-analyses. A meta-analysis is a statistical technique for pulling together the evidence from multiple studies. This may work well in cases where the underlying statistical methods used in the source studies are unproblematic but I doubt this is what we are dealing with here. There may well be reasons why a meta-analysis approach may not work in this case. 

This does remind me of the unique adequacy requirement of ethnomethodology. 

## Purpose

This coding frame helps identify what each reference contributes to the discussion paper, **“AI, digital media, child welfare, and the vexed problem of causation.”** The paper argues that debate about causation and correlation can become too narrow: population-level causal inference matters, but it is only one kind of evidence relevant to children’s welfare and policy.

The frame therefore codes references on two separate axes:

1. **Publication type:** what kind of source it is, so database coverage can be interpreted appropriately.
2. **Priority:** how directly the source contributes to the paper’s argument.
3. **Evidence role:** what kind of claim, evidence, or policy reasoning the source contributes.

These axes should not be collapsed. A paper can be central to the argument while offering qualitative or rights-based evidence; a rigorous causal study can be useful but peripheral to the paper’s main question.

## Publication type

Assign one hierarchical `publication/...` tag to each reference, based on the existing `reference.type` field and the source itself where needed. This is a genre/source classification, not a judgment of quality or peer-review status.

| Tag | Use for |
|---|---|
| `publication/scholarly/journal-article` | Journal articles whose subtype is not specified |
| `publication/scholarly/review` | Systematic or other literature reviews |
| `publication/scholarly/book` | Scholarly or other books |
| `publication/scholarly/book-chapter` | Chapters in edited or authored books |
| `publication/scholarly/conference-paper` | Conference papers |
| `publication/scholarly/working-paper` | Working papers and preprints |
| `publication/report` | Research, institutional, or technical reports |
| `publication/policy-document` | Policy papers, briefs, recommendations, and guidance |
| `publication/guide` | Practical guides for parents, educators, or young people |
| `publication/news` | Newspaper and other news reporting |
| `publication/blog` | Blog posts |
| `publication/web-resource` | Web pages and web articles that do not fit the categories above |
| `publication/audio-video` | Podcasts, videos, and recorded hearings |
| `publication/editorial-commentary` | Editorials, opinion pieces, and similar commentary |
| `publication/news-or-book-review` | Records whose metadata combines news and book review without resolving which applies |
| `publication/unclear` | Missing or ambiguous source-type metadata; verify manually |

The existing spreadsheet metadata is a starting point and may be inconsistent. Normalize obvious variants (for example, “Journal article ” and “Journal Article”) but do not infer that a journal article is peer reviewed unless that has been checked. This axis helps distinguish sources a PubMed search can plausibly retrieve from books, journalism, blogs, and other gray literature; it does not by itself determine which database or search method is appropriate.

## Methodology and study-design tags

Methodology tags describe the design used in a publication, separately from its publication type and its role in the paper's argument. Start with this tag for a report of randomized evidence:

| Tag | Use when |
|---|---|
| `methodology/design/rct` | The publication reports results from a study in which participants, groups, or clusters were randomly allocated to intervention conditions. Record details such as cluster, crossover, factorial, or pragmatic design in the coding note. |

Do not apply this tag just because an abstract mentions an RCT, a trial, or an intervention. Confirm that the publication itself reports randomized allocation; a protocol may describe a planned RCT but does not report its results. Conversely, do not assume a publication is not an RCT just because its abstract omits the label. CONSORT recommends identifying randomized trials in the title and reporting key design details in the abstract, but reporting is not perfectly complete in practice.[^rct-reporting]

For screening, search title and abstract text for terms such as *randomized*, *randomised*, *random allocation*, and *cluster randomized*, and use PubMed's publication-type metadata as an additional signal where available. Treat these as candidate-finding signals, not confirmed codes. Verify promising candidates in the abstract or full text, especially how allocation occurred. The tag records a design; it does not imply that the trial is well conducted, applicable to children, or sufficient to establish the effect of everyday media exposure. An RCT of an intervention to reduce screen time, for example, is evidence about that intervention and its measured outcomes, not automatically a direct test of all ordinary-use effects.

[^rct-reporting]: Hopewell, S., Clarke, M., Moher, D., Wager, E., Middleton, P., Altman, D. G., & Schulz, K. F. (2008). CONSORT for reporting randomized controlled trials in journal and conference abstracts: Explanation and elaboration. *PLoS Medicine, 5*(1), e20. https://doi.org/10.1371/journal.pmed.0050020

### Review and synthesis types

PubMed's `Review` publication type is broad. Assign more specific tags from the title and abstract where the review's stated purpose and methods support them; use the full text when the abstract is ambiguous. Review forms overlap, so assign more than one tag when warranted. Do not infer a narrative review merely because systematic methods are not mentioned, and do not treat meta-analysis as a synonym for systematic review: it is a statistical synthesis method that may be used within different review forms.[^review-typology][^swim]

| Tag | Use when the publication… |
|---|---|
| `methodology/review/systematic` | Describes a systematic search and explicit eligibility and selection methods to answer a focused question. |
| `methodology/review/scoping` | Maps the extent, range, or characteristics of a body of evidence, concepts, or methods, often to clarify a broad field or identify gaps. |
| `methodology/review/rapid` | Explicitly presents itself as a rapid review or documents expedited systematic-review methods. |
| `methodology/review/umbrella` | Synthesizes existing reviews or meta-analyses rather than primarily synthesizing individual primary studies. |
| `methodology/review/realist` | Uses realist review or synthesis methods to develop or refine explanations of what works, for whom, how, and in what contexts. |
| `methodology/review/qualitative-synthesis` | Synthesizes qualitative studies or qualitative findings, for example using thematic synthesis or meta-ethnography. |
| `methodology/review/mapping` | Systematically maps or categorizes a research field, typically to describe its distribution and gaps. |
| `methodology/review/narrative` | Explicitly uses a narrative or traditional review approach, or clearly synthesizes literature interpretively without claiming a systematic review. Confirm from the text rather than inferring from missing detail. |
| `methodology/review/critical` | Explicitly conducts a critical review that evaluates or reinterprets concepts, assumptions, or the state of a field. |
| `methodology/review/integrative` | Explicitly integrates evidence from different research designs or theoretical sources using an integrative review method. |
| `methodology/review/unspecified` | PubMed labels the record as a review, but the title and abstract do not establish a more specific form. |
| `methodology/synthesis/meta-analysis` | Statistically combines results or effect estimates across studies. This may co-occur with `methodology/review/systematic` or another review-form tag. |

For a first-pass classification, use PubMed publication types to identify the review pool, then search title and abstract language for the forms above. Treat phrase matches as candidates rather than definitive codes: an abstract may mention a systematic review as background instead of describing the article itself. Record whether a tag is explicit in the source or inferred from described methods, and retain `unspecified` where the available text is insufficient. Grant and Booth's typology is a useful reminder that review labels overlap and are not used consistently across fields.[^review-typology]

[^review-typology]: Grant, M. J., & Booth, A. (2009). A typology of reviews: An analysis of 14 review types and associated methodologies. *Health Information & Libraries Journal, 26*(2), 91–108. https://doi.org/10.1111/j.1471-1842.2009.00848.x
[^swim]: Campbell, M., McKenzie, J. E., Sowden, A., Katikireddi, S. V., Brennan, S. E., Ellis, S., Hartmann-Boyce, J., Ryan, R., Shepperd, S., Thomas, J., Welch, V., & Thomson, H. (2020). Synthesis without meta-analysis (SWiM) in systematic reviews: Reporting guideline. *BMJ, 368*, l6890. https://doi.org/10.1136/bmj.l6890

## Axis 1: reading priority

Assign one priority tag to each reference.

| Tag | Use when the source… |
|---|---|
| `priority/core` | Directly addresses the paper’s framing: limits or uses of causal inference, the evidence needed for decisions under uncertainty, or how evidence should justify action for children. Read early and engage with its argument. |
| `priority/supporting` | Provides important empirical or conceptual support for a substantive part of the argument, such as cross-national trends, digital-media effects, alternative explanations, specific harms or benefits, or intervention outcomes. |
| `priority/context` | Helps explain background, a mechanism, a population, or a policy setting but does not bear directly on the paper’s central argument. Consult as needed. |

Priority is about **relevance to this paper**, not general importance, publication prestige, or citation count. Revise a priority tag if reading the full source changes the initial assessment.

## Axis 2: evidence role

Assign one or more evidence-role tags. Multiple tags are appropriate when a source serves more than one role.

| Tag | Use when the source contributes… |
|---|---|
| `evidence/causal/population` | An estimate or test of whether digital-media exposure affects population-level outcomes, or a direct analysis of causal attribution at that scale. |
| `evidence/descriptive/trends` | Prevalence, repeated surveys, cohort comparisons, or cross-national patterns that describe change but do not by themselves identify its cause. |
| `evidence/alternative-factors` | Evidence about offline or interacting contributors, such as family hardship, school stress, discrimination, violence, or inequality. |
| `evidence/mechanism` | A proposed or tested pathway explaining how an exposure might produce an outcome, for whom, and under what conditions. |
| `evidence/experiential` | Children’s, parents’, teachers’, or practitioners’ accounts of online and offline experiences, meanings, or perceived effects. |
| `evidence/local-setting` | Evidence about a bounded context, such as classroom attention, school climate, or a particular platform interaction. |
| `evidence/intervention` | An evaluation or analysis of a specific response, including school phone restrictions, platform design changes, age limits, or educational programs. |
| `evidence/rights` | A legal or normative analysis of children’s rights, participation, privacy, protection, access, or evolving capacities. |
| `evidence/precaution` | Reasoning about proportionate action when plausible harms exist but evidence is incomplete, including burdens of proof, reversibility, monitoring, and review. |

These tags describe a source’s **role in the argument**, not its methodological quality or whether its conclusions are accepted. Record study design and limitations in the reference note as well; do not treat a single design label as a quality verdict.

## Applying the frame

For each reference:

1. **Code publication type.** Use `reference.type` as an initial clue; confirm ambiguous or missing cases from the source.
2. **Code study design where established.** Apply `methodology/design/rct` only after confirming random allocation; record other designs in the coding note until their tags are defined.
3. **Screen for relevance.** Ask which claim or decision in the briefing the source could help assess. Do not use citation count as a proxy for relevance.
4. **Assign priority.** Use `core`, `supporting`, or `context` based on the source’s contribution to this discussion paper.
5. **Assign evidence-role tags.** Tag what the source can inform. A classroom study, for example, may be `evidence/local-setting` and `evidence/experiential` without informing population-level mental-health trends.
6. **Record the basis.** Note population, setting, exposure or intervention, outcome, study design, and the source’s main finding or argument where available.
7. **Separate finding from inference.** State whether the source describes an association, tests a causal effect, proposes a mechanism, reports experience, or argues for a policy. Make limits on generalization explicit.
8. **Connect evidence to action.** For intervention and policy sources, record the outcome measured, who may benefit or be burdened, likely side effects, rights implications, and whether monitoring or revision is discussed.

## Reading order

A practical first pass is:

1. Read `priority/core` sources to establish the competing claims and the standards of evidence being used.
2. Read `priority/supporting` sources on population trends, digital-media effects, alternative factors, specific harms and benefits, and policy evaluations.
3. Read `priority/context` sources to fill gaps in mechanisms, settings, and background.
4. Revisit the coding after the first pass. Promote or demote sources as their actual contribution becomes clearer.

## Relationship to workflow tags

Keep workflow tags separate from this coding frame. `screening/include-first-round` marks the references in `inbox/` that have already been reviewed for relevance and must be included in the first round of manual review. They are not candidates for automatic exclusion. `todo` indicates that detailed reading or coding remains; `downloaded` indicates that a local PDF is available. These workflow tags do not indicate evidence role or quality. Bibliometric indicators such as citation counts may help locate influential work, but they do not determine priority or substitute for reading and appraisal.

Any automated filter used later should apply only to newly retrieved records. It may rank or flag them for review, but should preserve the reviewed inbox set as a protected inclusion set. Use the known-relevant inbox papers to check whether each search query retrieves the records it should; a missed seed paper is a prompt to inspect and revise the query, not a reason to remove that paper from the review.
