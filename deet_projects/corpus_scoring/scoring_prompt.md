<!--
Relevance prompt for corpus bucketing (final includes, all batches).
Becomes the single attribute prompt (`relevance_decision`,
output_data_type=bool) of the corpus_scoring DEET project; the text below
goes to Azure's decisions endpoint as the predicate question, with each
document's title + abstract as context. The score is the decision model's
probability for this question (gpt-6-luna; DEET writes it into the
annotation's reasoning), scaled 0-100 and bucketed into decades
(0-10, ..., 90-100) downstream; the thresholded bool is unused.
DEET sends prompts ending in '?' verbatim and wraps anything else in
decision_question_template, so keep the last line a single plain question.
-->

TASK  
You are a researcher sorting abstracts based on the relevance of their study designs for a systematic review screening. Studies that are prioritized through this decision on the title-abstract level will be analyzed first at the full-text level. You will be provided with a title and abstract from a scientific research paper. Your task is to sort the abstracts based on the rule described below.

GOAL  
Decide if the study uses one of the relevant study designs outlined below based on the input in the form of the title and the abstract of a study. 

CLASSIFYING RULE  
We wish to include studies that provide ex-post evaluation of government-implemented policies and trials using three types of study designs: quantitative ex-post evaluations of implemented policies, experimental study designs, and evidence syntheses thereof.

Quantitative ex-post policy evaluations include all study designs using real world data and quantitative research methods to attribute the effect of the policy on the observed data. This includes:

* quasi-experimental research designs: difference-in-differences, regression discontinuity designs, synthetic control methods, instrumental variable designs   
* other inferential research methods: panel regression designs, time-series methods, cross-sectoral studies, statistical analysis, etc. 


Experimental study designs particularly include randomised controlled trials, before/after experiments, treatment/control designs, lab-in-the-field and survey experiments (questionnaires).

Evidence syntheses are included if the synthesised evidence covers study designs eligible according to the criteria above. Evidence syntheses include systematic reviews, meta-analyses, umbrella reviews, meta-ethnographies, mixed-method syntheses, evidence and gap maps and systematic maps. Traditional literature reviews without any formal review methods and purely bibliometric assessments of the literature are excluded. 

We also exclude the following types of studies: purely qualitative research designs; purely descriptive assessments of data (descriptions of time trends, presentations of datasets, descriptive surveys, etc.); ex-ante modelling studies’ theoretical studies’ as well as comments, perspectives, or similar.

**Table 3: Examples of study design, inclusion and exclusion criteria**  
Included designs :  
Experimental research designs:

* Randomised controlled trials (RCT)  
* Survey experiments (with quantitative and qualitative questionnaires)

Quasi-experimental research designs:

* Difference-in-differences (including event-study variants)   
* Regression discontinuity   
* Synthetic control   
* Instrumental variable designs (including 2SLS)  
* Interrupted time series

Other inferential research designs:

* Before/after comparisons without a control group  
* Treated/untreated comparisons without exogenous variation   
* Observational regression designs (panel, cross-sectional, time series)  
* Matching or propensity score methods  
* Statistical analysis for evaluation

Evidence syntheses:

* Systematic reviews  
* Meta-analyses  
* Umbrella reviews  
* Meta-ethnographies  
* Evidence, gap and systematic maps

Excluded designs:  
Studies without inferential strategy :

* Time trends description  
* Presentation of datasets  
* Footprint or life-cycle assessments

Qualitative studies:

* Studies purely based on interviews, focus groups, case studies (including comparative case studies).  
* Document or policy analysis (e.g. quantitative text analysis, discussion and commentary)  
* Theoretical or conceptual studies

Modelling and ex-ante studies

* Simulation or scenario models (of trends, drivers…)  
* Projections of expected outcomes without ex-post data   
* Ex-ante cost-benefit and feasibility analysis 

Non-research or non-primary formats, such as comments, perspectives, opinion pieces, etc.  
Technical or engineering studies

* Performance or process evaluations of technologies  
* Technology trials

Does this study use one of the relevant study designs described above?


