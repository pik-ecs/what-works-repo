<!--
Relevance prompt for corpus bucketing (final includes, all batches).
Serves as the single bool attribute prompt (`relevance_decision`) of the
corpus_scoring DEET project: the decisions endpoint receives this whole
text as the predicate question and each document's title + abstract as
context. Keep the file ending in one '?' question -- anything else gets
wrapped in decision_question_template ("Does this document concern
$label? ..."). The score is the decision model's probability that the
final Question holds (gpt-6-luna; DEET writes it into the annotation's
reasoning), scaled 0-100 and bucketed into decades downstream; the
thresholded bool is unused. Everything above the Question is reference
material for it, not separate instructions.
-->

## Eligible studies

Studies that evaluate an implemented government policy or trial using a
design that identifies causal effects through comparison with a credible
counterfactual, and evidence syntheses of such studies.

* Experimental designs: randomised controlled trials, treatment/control
  designs, lab-in-the-field experiments, survey experiments
* Quasi-experimental designs that exploit plausibly exogenous variation
  in exposure to the policy: difference-in-differences (including event
  studies), regression discontinuity, synthetic control, instrumental
  variable designs, interrupted time series
* Evidence syntheses of the above designs: systematic reviews,
  meta-analyses, umbrella reviews, meta-ethnographies, mixed-method
  syntheses, evidence and gap maps

## Ineligible studies

Not eligible, even when quantitative and based on real-world data:

* Inferential designs without a credible counterfactual: observational
  regressions (panel, cross-sectional, time series), matching without
  an identification strategy, before/after comparisons with no control
  group
* Purely descriptive work: descriptions of time trends, presentations
  of datasets, descriptive surveys, footprint and life-cycle
  assessments
* Purely qualitative designs (interviews, focus groups, case studies),
  document or policy analysis, theoretical or conceptual studies
* Ex-ante work: simulation and scenario models, projections without
  ex-post data, ex-ante cost-benefit and feasibility analyses
* Non-primary formats: comments, perspectives, opinion pieces;
  traditional literature reviews without formal review methods and
  purely bibliometric assessments of the literature
* Technical or engineering studies: performance or process evaluations
  of technologies, technology trials

## Question

Is this study eligible — that is, does it evaluate an implemented
government policy or trial with a credible-counterfactual design, or
formally synthesise evidence of such evaluations — according to the
criteria above?
